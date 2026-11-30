"""Editorial paper-collage engine.

A Film is a list of Shots rendered back to back on one timeline. A Shot owns a paper
background and layers (paper shapes, photo/sprite cutouts, hand-drawn lines). Layers
animate through tweens on x, y, scale, rot, alpha, draw, flat plus polygon morphs and
recolors. Shots hand off through a Bridge: the exact same shape (points, colour, edge
seed) closes shot N and opens shot N+1, and ambient motion fades to zero at every shot
boundary, so the seam frames match pixel for pixel.
"""
import math
import os

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
N = 256
PAL = {
    "yellow": (224, 165, 44), "cream": (240, 231, 212), "charcoal": (43, 39, 34),
    "red": (164, 70, 42), "amber": (199, 135, 58), "brown": (59, 52, 42),
}
RIM = (250, 246, 236)
HERE = os.path.dirname(os.path.abspath(__file__))
HAND_FONT = os.path.join(HERE, "..", "fonts", "PatrickHand-Regular.ttf")
FONTS = os.path.join(HERE, "..", "fonts")
HEAD_FONT = os.path.join(FONTS, "Anton-Regular.ttf")
ACCENT_FONT = (os.path.join(FONTS, "PlayfairDisplay-Italic[wght].ttf"), "Bold Italic")
SUB_FONT = os.path.join(FONTS, "BeVietnamPro-ExtraBold.ttf")
DISPLAY_FONT = HEAD_FONT
# Social safe area (TikTok / Reels / Shorts UI): keep every text and key subject inside it.
SAFE = (80, 250, 940, 1500)


def rgb(c):
    return np.array(PAL[c] if isinstance(c, str) else c, np.float32)


def _back(p, s=1.25):
    p -= 1
    return p * p * ((s + 1) * p + s) + 1


EASE = {
    "linear": lambda p: p,
    "in": lambda p: p ** 3,
    "out": lambda p: 1 - (1 - p) ** 3,
    "inout": lambda p: 4 * p ** 3 if p < .5 else 1 - (-2 * p + 2) ** 3 / 2,
    "back": _back,
    "step": lambda p: 1.0 if p >= 1 else 0.0,
    "spring": lambda p: 1 - math.exp(-6 * p) * math.cos(9.5 * p),
    "quart": lambda p: 1 - (1 - p) ** 4,
    "smooth": lambda p: p * p * (3 - 2 * p),
    "hl": lambda p: 1 - (1 - p) ** 1.6,
    "whip": lambda p: (.3077 * (p / .25) ** 3) if p < .25 else .3077 + .6923 * (1 - (1 - (p - .25) / .75) ** 4),
    "expo": lambda p: 1 - 2 ** (-10 * p),
}

# ---------------------------------------------------------------- polygons

def resample(pts, n=N):
    """Closed polygon -> n points evenly spaced, clockwise on screen, starting at the top.
    Point lists that already have n points (every shape builder here) pass through unchanged,
    so a builder's own point layout (e.g. rect's equal points per side) survives morphs."""
    p = np.asarray(pts, np.float64)
    if len(p) == n:
        return p
    p2 = np.vstack([p, p[:1]])
    seg = np.hypot(*np.diff(p2, axis=0).T)
    cum = np.concatenate([[0], np.cumsum(seg)])
    s = np.linspace(0, cum[-1], n, endpoint=False)
    q = np.stack([np.interp(s, cum, p2[:, 0]), np.interp(s, cum, p2[:, 1])], 1)
    area = np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1])
    if area < 0:
        q = q[::-1]
    c = q.mean(0)
    ang = np.arctan2(q[:, 1] - c[1], q[:, 0] - c[0])
    i = int(np.argmin(np.abs((ang + math.pi / 2 + math.pi) % (2 * math.pi) - math.pi)))
    return np.roll(q, -i, 0)


def ellipse(cx, cy, rx, ry, rot=0):
    a = np.linspace(0, 2 * np.pi, N, endpoint=False)
    x, y = rx * np.cos(a), ry * np.sin(a)
    r = math.radians(rot)
    return resample(np.stack([cx + x * math.cos(r) - y * math.sin(r), cy + x * math.sin(r) + y * math.cos(r)], 1))


def circle(cx, cy, r):
    return ellipse(cx, cy, r, r)


def rect(x0, y0, x1, y1):
    """Equal point count per side (not per arc length) so rect-to-rect morphs keep their corners.
    Starts at the top middle and runs clockwise on screen, like every other shape here."""
    k = N // 4
    mx = (x0 + x1) / 2

    def seg(a, b, n):
        u = np.linspace(0, 1, n, endpoint=False)[:, None]
        return np.asarray(a) + (np.asarray(b) - np.asarray(a)) * u

    return np.vstack([seg((mx, y0), (x1, y0), k // 2), seg((x1, y0), (x1, y1), k), seg((x1, y1), (x0, y1), k),
                      seg((x0, y1), (x0, y0), k), seg((x0, y0), (mx, y0), k - k // 2)]).astype(np.float64)


def field():
    """Full-frame sheet; its edges sit off screen."""
    return rect(-80, -80, W + 80, H + 80)


def arch(cx, bottom, w, h):
    r = w / 2
    a = np.linspace(math.pi, 2 * math.pi, 64)
    top = np.stack([cx + r * np.cos(a), bottom - h + r + r * np.sin(a)], 1)
    return resample(np.vstack([[(cx - r, bottom)], top, [(cx + r, bottom)]]))


def semicircle(cx, cy, r, up=True):
    a = np.linspace(math.pi, 2 * math.pi, 96) if up else np.linspace(0, math.pi, 96)
    return resample(np.stack([cx + r * np.cos(a), cy + r * np.sin(a)], 1))


def blob(cx, cy, r, seed=0, amt=.16):
    g = np.random.default_rng(seed)
    a = np.linspace(0, 2 * np.pi, N, endpoint=False)
    rr = r * (1 + sum(amt / k * g.uniform(.5, 1) * np.sin(k * a + g.uniform(0, 6.28)) for k in (2, 3, 5)))
    return resample(np.stack([cx + rr * np.cos(a), cy + rr * np.sin(a)], 1))


def star(cx, cy, r1, r2, k=14, rot=-90):
    a = np.radians(rot) + np.arange(2 * k) * math.pi / k
    r = np.where(np.arange(2 * k) % 2 == 0, r1, r2)
    return resample(np.stack([cx + r * np.cos(a), cy + r * np.sin(a)], 1))


def ribbon(path, w0, w1=None):
    """Thick tapered band along a polyline (steam, roast curves, streams)."""
    p = spline(path)
    w1 = w0 if w1 is None else w1
    d = np.gradient(p, axis=0)
    nrm = np.stack([-d[:, 1], d[:, 0]], 1) / (np.hypot(d[:, 0], d[:, 1])[:, None] + 1e-6)
    w = np.linspace(w0, w1, len(p))[:, None] / 2
    return resample(np.vstack([p + nrm * w, (p - nrm * w)[::-1]]))


def poly(pts):
    return resample(pts)


def spline(pts, per=20):
    """Catmull-Rom through the given points (open curve)."""
    p = np.asarray(pts, np.float64)
    if len(p) < 3:
        return np.vstack([p[0] + (p[-1] - p[0]) * t for t in np.linspace(0, 1, per)])
    q = np.vstack([p[0], p, p[-1]])
    out = []
    for i in range(1, len(q) - 2):
        p0, p1, p2, p3 = q[i - 1], q[i], q[i + 1], q[i + 2]
        for t in np.linspace(0, 1, per, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(p[-1])
    return np.array(out)


def _edge_noise(seed, amp):
    g = np.random.default_rng(seed)
    a = np.linspace(0, 2 * np.pi, N, endpoint=False)
    n = sum(g.uniform(.2, 1) / k ** .7 * np.sin(k * a + g.uniform(0, 6.28)) for k in range(3, 48, 3))
    n = n / (np.abs(n).max() + 1e-6) + g.uniform(-.35, .35, N)
    return n * amp


def _normals(p):
    d = np.roll(p, -1, 0) - np.roll(p, 1, 0)
    n = np.stack([d[:, 1], -d[:, 0]], 1)
    return n / (np.hypot(n[:, 0], n[:, 1])[:, None] + 1e-6)

# ---------------------------------------------------------------- textures

_C = {}


def paper_mult():
    if "pm" not in _C:
        g = np.random.default_rng(7)
        low = cv2.GaussianBlur(g.standard_normal((H // 8, W // 8)).astype(np.float32), (0, 0), 5)
        low = cv2.resize(low / (np.abs(low).max() + 1e-6), (W, H))
        fib = np.zeros((H, W), np.float32)
        for _ in range(3000):
            x, y, a, ln = g.integers(0, W), g.integers(0, H), g.uniform(0, math.pi), g.uniform(6, 30)
            cv2.line(fib, (int(x), int(y)), (int(x + ln * math.cos(a)), int(y + ln * math.sin(a))),
                     float(g.choice([-1, 1]) * g.uniform(.3, 1)), 1, cv2.LINE_AA)
        fine = g.standard_normal((H, W)).astype(np.float32)
        _C["pm"] = (1 + .035 * low + .03 * fib + .018 * fine)[..., None]
    return _C["pm"]


def paper(color):
    key = ("paper", tuple(rgb(color)))
    if key not in _C:
        _C[key] = np.clip(rgb(color) * paper_mult(), 0, 255).astype(np.float32)
    return _C[key]


def grain(i):
    if "grain" not in _C:
        g = np.random.default_rng(11)
        gs = []
        for _ in range(4):
            n = cv2.GaussianBlur(g.standard_normal((H, W)).astype(np.float32), (0, 0), .7)
            specks = (g.random((H, W)) > .99985).astype(np.float32)
            specks = cv2.GaussianBlur(specks, (0, 0), 1.0) * -4
            gs.append((n * .05 + specks)[..., None])
        _C["grain"] = gs
    return _C["grain"][(i // 2) % 4]


def dots(cell=9):
    key = ("dots", cell)
    if key not in _C:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.hypot((xx % cell) - cell / 2, (yy % cell) - cell / 2)
        _C[key] = np.clip(cell * .36 - d + .5, 0, 1)
    return _C[key]

# ---------------------------------------------------------------- sprites

def _halftone(gray, cell=7):
    h, w = gray.shape
    out = np.ones((h, w), np.float32)
    small = np.clip(np.nan_to_num(cv2.resize(gray, (max(1, w // cell), max(1, h // cell)), interpolation=cv2.INTER_AREA)), 0, 1)
    for j in range(small.shape[0]):
        for i in range(small.shape[1]):
            r = (1 - small[j, i]) ** .6 * cell * .62
            if r > .6:
                cv2.circle(out, (int(i * cell + cell / 2), int(j * cell + cell / 2)), int(round(r)), 0.0, -1, cv2.LINE_AA)
    return out


def _paperize(rgba, rim, seed, misreg="amber"):
    """Add hand-cut paper rim, offset print plate and soft shadow to an RGBA float array."""
    pad = rim + 24
    rgba = np.pad(rgba, ((pad, pad), (pad, pad), (0, 0)))
    a = rgba[..., 3]
    g = np.random.default_rng(seed)
    out = np.zeros_like(rgba)
    if rim:
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * rim + 1, 2 * rim + 1))
        grow = cv2.dilate((a > .5).astype(np.uint8), k).astype(np.float32)
        wob = cv2.GaussianBlur(g.standard_normal(a.shape).astype(np.float32), (0, 0), 6)
        grow = cv2.GaussianBlur(grow, (0, 0), 3) + wob * .25
        ra = np.clip((grow - .5) * 6, 0, 1)
    else:
        ra = a
    sh = cv2.GaussianBlur(np.roll(np.roll(ra, 9, 0), 6, 1), (0, 0), 7) * .3
    out[..., :3] = rgb("brown")
    out[..., 3] = sh
    def over(dst, col, al):
        dst[..., :3] = dst[..., :3] * (1 - al[..., None]) + col * al[..., None]
        dst[..., 3] = dst[..., 3] * (1 - al) + al
    rimc = np.array(RIM, np.float32) * paper_mult()[:ra.shape[0], :ra.shape[1]] if ra.shape[0] <= H and ra.shape[1] <= W else np.array(RIM, np.float32)
    over(out, np.minimum(rimc, 255), ra)
    if misreg:
        ma = np.roll(np.roll(a, 4, 0), -5, 1) * .32
        over(out, rgb(misreg), ma)
    out[..., :3] = out[..., :3] * (1 - a[..., None]) + rgba[..., :3] * a[..., None]
    out[..., 3] = np.maximum(out[..., 3], a)
    return out


def _grade(rgb01, a, seed, sat=.9, contrast=1.12):
    """Real-colour photo graded toward a warm, slightly faded print so mixed stock sources sit together."""
    lum = (rgb01 * (.299, .587, .114)).sum(2, keepdims=True)
    c = lum + (rgb01 - lum) * sat
    c = np.clip(.5 + (c - .5) * contrast, 0, 1)
    c = c * (1.03, 1.0, .9) + (.035, .025, .01)
    c = c + np.random.default_rng(seed).normal(0, .018, c.shape[:2])[..., None]
    return np.clip(c, 0, 1) * 255


def photo_sprite(path, h, tone=("charcoal", "cream"), halftone=.5, contrast=1.35, rim=10, flip=False, seed=0, misreg="amber", look="print", sat=.9):
    """Cutout PNG -> sprite. look="print": warm-monochrome photocopy with halftone and paper rim.
    look="color": real colours, warm vintage grade, soft shadow (photomontage)."""
    im = Image.open(path).convert("RGBA")
    bb = im.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
    im = im.crop(bb)
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    im = im.resize((max(1, round(im.width * h / im.height)), int(h)), Image.LANCZOS)
    arr = np.asarray(im).astype(np.float32) / 255
    a = arr[..., 3]
    if look == "color":
        return _paperize(np.dstack([_grade(arr[..., :3], a, seed, sat, contrast), a]), rim, seed, misreg)
    gray = cv2.cvtColor((arr[..., :3] * 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32) / 255
    sel = gray[a > .5] if (a > .5).any() else gray.ravel()
    lo, hi = np.percentile(sel, 3), np.percentile(sel, 97)
    gray = np.clip((gray - lo) / (hi - lo + 1e-6), 0, 1)
    gray = np.clip(.5 + (gray - .5) * contrast, 0, 1)
    gray = gray * gray * (3 - 2 * gray)
    if halftone:
        ht = _halftone(gray)
        gray = gray * (1 - halftone) + np.minimum(gray, ht) * halftone
    gray = np.clip(gray + np.random.default_rng(seed).normal(0, .035, gray.shape), 0, 1)
    dark, light = rgb(tone[0]), rgb(tone[1])
    col = dark + (light - dark) * gray[..., None]
    return _paperize(np.dstack([col, a]), rim, seed, misreg)


def _font(font, size):
    if isinstance(font, tuple):
        f = ImageFont.truetype(font[0], size)
        f.set_variation_by_name(font[1])
        return f
    return ImageFont.truetype(font or HAND_FONT, size)


def strip_sprite(text, size, color="charcoal", paper="cream", font=None, seed=0, pad=(.32, .18)):
    """Text printed on a hand-torn paper strip with a soft shadow (collage label)."""
    f = _font(font or HEAD_FONT, size)
    l, t, r, b = f.getbbox(text)
    px, py = int(size * pad[0]), int(size * pad[1])
    w, h = r - l + 2 * px, b - t + 2 * py
    g = np.random.default_rng(seed)
    m = np.zeros((h, w), np.float32)
    top = py * .25 + cv2.GaussianBlur(g.normal(0, 1, (1, w)).astype(np.float32), (0, 0), 3)[0] * py * .25
    bot = h - py * .25 + cv2.GaussianBlur(g.normal(0, 1, (1, w)).astype(np.float32), (0, 0), 3)[0] * py * .25
    yy = np.arange(h)[:, None]
    m[:] = ((yy > top[None, :]) & (yy < bot[None, :])).astype(np.float32)
    ends = np.clip(np.minimum(np.arange(w), w - 1 - np.arange(w)) / max(2, px * .15) + g.normal(0, .25, w), 0, 1)
    m *= ends[None, :]
    col = np.broadcast_to(rgb(paper), (h, w, 3)).astype(np.float32)
    col = col * paper_mult()[:h, :w] if h <= H and w <= W else col
    ink = Image.new("L", (w, h), 0)
    ImageDraw.Draw(ink).text((px - l, py - t), text, font=f, fill=255)
    ia = np.asarray(ink).astype(np.float32)[..., None] / 255
    col = col * (1 - ia) + rgb(color) * ia
    return _paperize(np.dstack([col, m]).astype(np.float32), 0, seed, misreg=None)


def text_sprite(text, size, color="charcoal", font=None, rim=0, seed=0, bar=None, pad=.35):
    """Text as a sprite; `bar` = colour of a flat label bar behind it (Vox caption style)."""
    f = _font(font, size)
    if bar is not None:
        l, t, r, b = f.getbbox(text)
        p = int(size * pad)
        w, h = r - l + 2 * p, b - t + 2 * p
        im = Image.new("RGBA", (w, h), tuple(int(v) for v in rgb(bar)) + (255,))
        ImageDraw.Draw(im).text((p - l, p - t), text, font=f, fill=tuple(int(v) for v in rgb(color)) + (255,))
        return np.asarray(im).astype(np.float32) / np.array([1, 1, 1, 255], np.float32)
    l, t, r, b = f.getbbox(text)
    im = Image.new("L", (r - l + 8, b - t + 8), 0)
    ImageDraw.Draw(im).text((4 - l, 4 - t), text, font=f, fill=255)
    a = np.asarray(im).astype(np.float32) / 255
    rgba = np.dstack([np.broadcast_to(rgb(color), a.shape + (3,)), a]).astype(np.float32)
    return _paperize(rgba, rim, seed, misreg=None) if rim else rgba


def bean_sprite(length, color="brown", seed=0, rim=0):
    w, h = int(length * .72) + 8, int(length) + 8
    a = np.zeros((h, w), np.float32)
    cv2.ellipse(a, (w // 2, h // 2), (w // 2 - 4, h // 2 - 4), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
    c = np.broadcast_to(rgb(color), (h, w, 3)).copy()
    yy = np.linspace(-1, 1, h)[:, None]
    xx = np.linspace(-1, 1, w)[None, :]
    c *= (1.15 - .35 * np.hypot(xx + .3, yy + .3))[..., None]
    crease = np.zeros((h, w), np.float32)
    pts = np.array([(w / 2 + math.sin(t * 3) * w * .08, h * (.12 + .76 * t)) for t in np.linspace(0, 1, 20)], np.int32)
    cv2.polylines(crease, [pts], False, 1.0, max(2, int(length * .06)), cv2.LINE_AA)
    c = c * (1 - crease[..., None] * .7) + rgb("cream") * crease[..., None] * .15
    return _paperize(np.dstack([c, a]).astype(np.float32), rim, seed, misreg=None)

# ---------------------------------------------------------------- layers

class Layer:
    DEFAULTS = dict(x=0.0, y=0.0, scale=1.0, rot=0.0, alpha=1.0, draw=1.0, flat=0.0, blur=0.0)

    def __init__(self, shot, z, depth=1.0, step=True, seed=0):
        self.shot, self.z, self.depth, self.step, self.seed = shot, z, depth, step, seed
        self.tr = {}
        self.bobs = []
        self.t_on, self.t_off = 0.0, 1e9
        self.mask = None

    def to(self, prop, t0, t1, v, ease="inout", v0=None):
        lst = self.tr.setdefault(prop, [])
        a = v0 if v0 is not None else (lst[-1][3] if lst else self.DEFAULTS[prop])
        lst.append((t0, max(t1, t0 + 1e-3), a, v, ease))
        lst.sort(key=lambda k: k[0])
        return self

    def set(self, prop, v):
        return self.to(prop, 0, 0, v, "step", v0=v)

    def val(self, prop, t):
        lst = self.tr.get(prop)
        v = self.DEFAULTS[prop] if not lst else lst[0][2]
        for t0, t1, a, b, e in lst or ():
            if t >= t1:
                v = b
            elif t >= t0:
                v = a + (b - a) * EASE[e]((t - t0) / (t1 - t0))
        for p, amp, per, ph in self.bobs:
            if p == prop:
                v += amp * math.sin(2 * math.pi * t / per + ph) * self.shot.env(t)
        return v

    def bob(self, prop, amp, period, phase=0.0):
        """Periodic ambient drift, faded out at shot boundaries."""
        self.bobs.append((prop, amp, period, phase))
        return self

    def clip(self, shape):
        """Only show this layer inside `shape` (a Shape layer, which may itself animate)."""
        self.mask = shape
        return self

    def on(self, t0=0.0, t1=1e9):
        self.t_on, self.t_off = t0, t1
        return self

    # -- motion vocabulary
    OFF = {"left": (-1, 0), "right": (1, 0), "top": (0, -1), "bottom": (0, 1),
           "tl": (-1, -1), "tr": (1, -1), "bl": (-1, 1), "br": (1, 1)}

    def enter(self, side, t0, dur=.7, dist=2000, ease="back"):
        dx, dy = self.OFF[side]
        self.to("x", t0, t0 + dur, 0, ease, v0=dx * dist)
        self.to("y", t0, t0 + dur, 0, ease, v0=dy * dist)
        return self

    def exit(self, side, t0, dur=.6, dist=2000, ease="in"):
        dx, dy = self.OFF[side]
        self.to("x", t0, t0 + dur, self._end("x") + dx * dist, ease)
        self.to("y", t0, t0 + dur, self._end("y") + dy * dist, ease)
        return self

    def stamp(self, t0, dur=.35):
        self.to("scale", t0, t0 + dur, 1.0, "back", v0=1.7)
        self.to("alpha", t0, t0 + dur * .4, 1.0, "out", v0=0.0)
        return self

    def pop(self, t0, dur=.45):
        return self.to("scale", t0, t0 + dur, 1.0, "back", v0=0.0)

    def appear(self, t0, settle=.83, s0=1.10):
        """Vox item pop: hard cut in at 110%, ease to 100% (smoothstep), no overshoot."""
        self.to("alpha", t0, t0 + 1e-3, 1.0, "step", v0=0.0)
        return self.to("scale", t0, t0 + settle, 1.0, "smooth", v0=s0)

    def drop(self, t0, s0=1.10, r0=-2.0, settle=.4):
        """Stop-motion object drop: lands at 110% and -2 deg, settles flat."""
        self.to("alpha", t0, t0 + 1e-3, 1.0, "step", v0=0.0)
        self.to("rot", t0, t0 + settle, 0.0, "inout", v0=r0)
        return self.to("scale", t0, t0 + settle, 1.0, "inout", v0=s0)

    def label_in(self, t0, dur=.37, blur=6.0):
        """Caption entrance: opacity smoothstep plus de-blur, no translate or scale."""
        self.to("alpha", t0, t0 + dur, 1.0, "smooth", v0=0.0)
        return self.to("blur", t0, t0 + dur, 0.0, "smooth", v0=blur)

    def fade(self, t0, dur, v):
        return self.to("alpha", t0, t0 + dur, v, "inout")

    def drawon(self, t0, dur=.6):
        return self.to("draw", t0, t0 + dur, 1.0, "out", v0=0.0)

    def _end(self, prop):
        lst = self.tr.get(prop)
        return lst[-1][3] if lst else self.DEFAULTS[prop]


class Shape(Layer):
    """Paper cut: polygon with torn edge noise, optional paper rim, shadow and dot fill."""

    def __init__(self, shot, pts, color, z=0, rim=0, shadow=True, rough=3.0, seed=0, depth=1.0, pattern=None, step=True, blend=None):
        super().__init__(shot, z, depth, step, seed)
        self.blend = blend
        self.geo = [(0, 0, resample(pts), resample(pts), "step")]
        self.cols = [(0, 0, rgb(color), rgb(color), "step")]
        self.rim, self.shadow, self.pattern = rim, shadow, pattern
        self.noise = _edge_noise(seed, rough)
        self.rimnoise = _edge_noise(seed + 99, rough * .8 + 1.5)
        self.anchor = self.geo[0][2].mean(0)

    def morph(self, t0, t1, pts, ease="inout"):
        self.geo.append((t0, t1, self.geo[-1][3], resample(pts), ease))
        return self

    def recolor(self, t0, t1, color, ease="inout"):
        self.cols.append((t0, t1, self.cols[-1][3], rgb(color), ease))
        return self

    @staticmethod
    def _track(lst, t):
        v = lst[0][2]
        for t0, t1, a, b, e in lst:
            if t >= t1:
                v = b
            elif t >= t0:
                v = a + (b - a) * EASE[e]((t - t0) / (t1 - t0))
        return v

    def points(self, t):
        return self._track(self.geo, t)

    def color(self, t):
        return self._track(self.cols, t)


class Sprite(Layer):
    def __init__(self, shot, build, cx, cy, z=0, depth=1.0, step=True, seed=0):
        super().__init__(shot, z, depth, step, seed)
        self.build, self.anchor = build, np.array([cx, cy], np.float64)
        self.flat_color = rgb("charcoal")
        self.text_color = None
        self._img = {}

    def img(self, m=1.0):
        """Sprite pixels built at m x its nominal size (builders that take m re-render sharp when the
        camera zooms in; others are scaled)."""
        if m not in self._img:
            try:
                self._img[m] = self.build(m)
            except TypeError:
                self._img[m] = self.build()
        return self._img[m]

    def flatten(self, t0, t1, color="charcoal"):
        """Drain the print into a flat colour silhouette (paper rim included)."""
        self.flat_color = rgb(color)
        return self.to("flat", t0, t1, 1.0, "inout")

    def contour(self, t=None):
        """Outline of the sprite (rim included) in frame coords at time t, for morph handoffs."""
        a = (self.img()[..., 3] > .5).astype(np.uint8)
        cs, _ = cv2.findContours(a, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        c = max(cs, key=cv2.contourArea)[:, 0, :].astype(np.float64)
        h, w = a.shape
        t = 1e9 if t is None else t
        s, r = self.val("scale", t), math.radians(self.val("rot", t))
        c = (c - (w / 2, h / 2)) * s
        c = np.stack([c[:, 0] * math.cos(r) - c[:, 1] * math.sin(r), c[:, 0] * math.sin(r) + c[:, 1] * math.cos(r)], 1)
        return resample(c + self.anchor + (self.val("x", t), self.val("y", t)))


class Line(Layer):
    def __init__(self, shot, pts, color="charcoal", width=6, dash=0, arrow=0, closed=False, z=0, wobble=1.2, smooth=True, seed=0, depth=1.0, step=True):
        super().__init__(shot, z, depth, step, seed)
        p = np.asarray(pts, np.float64)
        if closed:
            p = np.vstack([p, p[:1]])
        p = spline(p) if smooth else p
        if wobble:
            g = np.random.default_rng(seed)
            n = np.cumsum(g.normal(0, wobble * .35, (len(p), 2)), 0)
            p = p + cv2.GaussianBlur(n.astype(np.float32), (1, 0), 3).reshape(-1, 2) * .6
        self.path, self.color, self.width, self.dash, self.arrow = p, rgb(color), width, dash, arrow
        self.anchor = p.mean(0)


def ring_lines(shot, cx, cy, r0, gap, n, color="charcoal", width=4, squash=1.0, z=0, seed=0, broken=True):
    """Concentric hand-drawn arcs reading as fingerprint / contour rings."""
    g = np.random.default_rng(seed)
    out = []
    for k in range(n):
        r = r0 + k * gap
        a0 = g.uniform(0, 2 * math.pi)
        span = 2 * math.pi * (g.uniform(.72, .95) if broken else 1.0)
        a = np.linspace(a0, a0 + span, 60)
        pts = np.stack([cx + r * np.cos(a), cy + r * squash * np.sin(a)], 1)
        out.append(shot.add(Line(shot, pts, color, width, z=z, seed=seed + k, smooth=False, wobble=.8)))
    return out

# ---------------------------------------------------------------- shot / film

class Bridge:
    """The shape that ends one shot and starts the next. Same points, colour, edge seed."""

    def __init__(self, pts, color, rim=0, shadow=False, rough=3.0, seed=1):
        self.pts, self.color, self.rim, self.shadow, self.rough, self.seed = resample(pts), color, rim, shadow, rough, seed


class Shot:
    def __init__(self, film, dur, bg, push=.035, jitter=1.6, ramp=.45, stepfps=12, camera="breathe"):
        """stepfps: stop-motion rate for layers (0 = smooth every frame).
        camera: "breathe" (push in and back out inside the shot), "drift" (constant push-in that
        never stops; bridge layers are kept out of the camera so seams still match) or "path":
        layers live on one big world board and `shot.cam` is keyframed like a layer
        (x, y = offset of the screen centre from (540, 960); scale = zoom; rot = degrees).
        Layer depth is parallax: 1 = on the board, <1 = farther (moves/zooms less), 0 = screen-fixed."""
        self.film, self.dur, self.bg, self.push, self.jitter, self.ramp = film, dur, bg, push, jitter, ramp
        self.stepfps, self.camera = stepfps, camera
        self.layers = []
        self.cam = Layer(self, 0, depth=0.0, step=False)

    def env(self, t):
        """Ambient envelope: 0 at both seams, 1 in between."""
        return max(0.0, min(1.0, t / self.ramp, (self.dur - t) / self.ramp)) ** 1.5

    def add(self, layer):
        self.layers.append(layer)
        return layer

    def shape(self, pts, color, **kw):
        return self.add(Shape(self, pts, color, **kw))

    def photo(self, path, cx, cy, h, z=0, depth=1.0, step=True, **kw):
        seed = kw.pop("seed", len(self.layers))
        if kw.get("look") == "color":
            kw.setdefault("rim", 0)
            kw.setdefault("misreg", None)
            kw.setdefault("contrast", 1.12)
        return self.add(Sprite(self, lambda m=1.0: photo_sprite(path, h * m, seed=seed, **kw), cx, cy, z=z, depth=depth, step=step, seed=seed))

    def sprite(self, build, cx, cy, z=0, depth=1.0, step=True, seed=None):
        return self.add(Sprite(self, build, cx, cy, z=z, depth=depth, step=step, seed=len(self.layers) if seed is None else seed))

    def text(self, s, cx, cy, size, color="charcoal", z=0, rim=0, font=None, **kw):
        lay = self.sprite(lambda m=1.0: text_sprite(s, int(size * m), color, font=font, rim=rim), cx, cy, z=z, **kw)
        lay.text_color = rgb(color)
        return lay

    def title(self, lines, x, y, size, color="cream", z=20, align="left", lead=.92, font=DISPLAY_FONT, step=False):
        """Big display type split into one sprite per word, so words can appear on their spoken beat.
        lines: list of strings; (x, y) = top-left (align="left"), top-centre ("center") or top-right ("right")."""
        f = _font(font, size)
        words = []
        for i, line in enumerate(lines):
            parts = line.split()
            widths = [f.getbbox(w)[2] - f.getbbox(w)[0] for w in parts]
            space = f.getbbox(" ")[2] or size * .25
            total = sum(widths) + space * (len(parts) - 1)
            cx = x if align == "left" else x - total / 2 if align == "center" else x - total
            cy = y + i * size * lead + size * .5
            for w, wd in zip(parts, widths):
                wl = self.sprite(lambda m=1.0, w=w: text_sprite(w, int(size * m), color, font=font), cx + wd / 2, cy, z=z, step=step)
                wl.text_color = rgb(color)
                words.append(wl)
                cx += wd + space
        return words

    def strip(self, text, cx, cy, size, color="charcoal", paper="cream", z=20, rot=0.0, font=None, seed=None):
        """Headline on a torn paper strip (text colour checked against the strip by --lint)."""
        sd = len(self.layers) if seed is None else seed
        lay = self.sprite(lambda m=1.0: strip_sprite(text, int(size * m), color, paper, font=font, seed=sd), cx, cy, z=z, step=False, seed=sd)
        lay.text_color = rgb(color)
        return lay.set("rot", rot) if rot else lay

    def accent(self, text, cx, cy, size, color="red", z=21, rot=0.0, font=ACCENT_FONT):
        """Expressive italic serif word (one per frame) that overlaps the headline strip."""
        lay = self.text(text, cx, cy, size, color, z=z, font=font, step=False)
        return lay.set("rot", rot) if rot else lay

    def highlight(self, x0, y0, x1, y1, t0, dur, color="yellow", z=15, alpha=.75):
        """Highlighter swipe: multiply bar whose front moves left to right on twos (shot stepfps)."""
        h = self.shape(rect(x0, y0, x0 + 2, y1), color, z=z, shadow=False, rough=2.5, blend="multiply")
        h.set("alpha", 0).to("alpha", t0, t0 + 1e-3, alpha, "step")
        return h.morph(t0, t0 + dur, rect(x0, y0, x1, y1), "hl")

    def bean(self, cx, cy, length, color="brown", z=0, **kw):
        sd = kw.pop("seed", len(self.layers))
        return self.sprite(lambda: bean_sprite(length, color, sd), cx, cy, z=z, seed=sd, **kw)

    def line(self, pts, color="charcoal", width=6, **kw):
        kw.setdefault("seed", len(self.layers))
        return self.add(Line(self, pts, color, width, **kw))

    def rings(self, cx, cy, r0, gap, n, **kw):
        return ring_lines(self, cx, cy, r0, gap, n, **kw)

    def morph_in(self, b, to_pts, to_color, t0, t1, z=0, ease="inout"):
        """Open the shot on bridge b, then morph it into this shot's shape."""
        lay = self.shape(b.pts, b.color, z=z, rim=b.rim, shadow=b.shadow, rough=b.rough, seed=b.seed)
        lay.depth = 0.0 if self.camera == "drift" else lay.depth
        lay.morph(t0, t1, to_pts, ease)
        if to_color != b.color:
            lay.recolor(t0, t1, to_color, ease)
        return lay

    def morph_out(self, b, from_pts, from_color, t0, t1, z=90, ease="inout"):
        """Grow a shape out of this shot's content and land exactly on bridge b."""
        lay = self.shape(from_pts, from_color, z=z, rim=b.rim, shadow=b.shadow, rough=b.rough, seed=b.seed)
        lay.depth = 0.0 if self.camera == "drift" else lay.depth
        lay.on(t0)
        lay.morph(t0, t1, b.pts, ease)
        if from_color != b.color:
            lay.recolor(t0, t1, b.color, ease)
        return lay

    def travel(self, t0, t1, x=None, y=None, dip=.84, tilt=1.5):
        """camera="path": glide the camera to board offset (x, y) on an S-curve, pulling out to `dip`
        zoom at mid-move and tilting `tilt` degrees, so scene changes read as one continuous move."""
        mid = (t0 + t1) / 2
        if x is not None:
            self.cam.to("x", t0, t1, x, "inout")
        if y is not None:
            self.cam.to("y", t0, t1, y, "inout")
        z = self.cam._end("scale")
        self.cam.to("scale", t0, mid, z * dip, "inout").to("scale", mid, t1, z, "inout")
        self.cam.to("rot", t0, mid, tilt, "inout").to("rot", mid, t1, 0.0, "inout")
        return self.cam

    def breathe(self, amp=5.0, rot=.6, skip=()):
        """Give every sprite and shape a slow, out-of-phase float so nothing sits dead still."""
        g = np.random.default_rng(len(self.layers) + 17)
        for l in self.layers:
            if l in skip or l.depth == 0 or isinstance(l, Line):
                continue
            l.bob("y", amp * g.uniform(.6, 1.2), g.uniform(2.6, 4.2), g.uniform(0, 6.28))
            l.bob("rot", rot * g.uniform(.5, 1.2), g.uniform(3.0, 5.0), g.uniform(0, 6.28))

    def clear_out(self, t0, dur=.8, keep=()):
        """Fade every layer except `keep` so only the bridge is left at the seam."""
        for l in self.layers:
            if l not in keep:
                l.fade(t0, dur, 0.0)

    # ---- rendering
    def _cam(self, t):
        u = t / self.dur
        if self.camera == "drift":
            return 1 + self.push * u
        return 1 + self.push * math.sin(math.pi * u)

    def _jit(self, layer, t):
        if not self.jitter or not layer.step or not self.stepfps:
            return 0.0, 0.0, 0.0
        k = int(t * 12)
        g = np.random.default_rng(layer.seed * 7919 + k * 31 + 5)
        e = self.env(t) * self.jitter
        return g.uniform(-e, e), g.uniform(-e, e), g.uniform(-.25, .25) * e

    def _place(self, L, t, zc0):
        tl = math.floor(t * self.stepfps) / self.stepfps if (L.step and self.stepfps) else t
        jx, jy, jr = self._jit(L, t)
        ctr = np.array([W / 2, H / 2])
        world = L.anchor + (L.val("x", tl) + jx, L.val("y", tl) + jy)
        if self.camera == "path":
            off = np.array([self.cam.val("x", t), self.cam.val("y", t)])
            zl = self.cam.val("scale", t) ** L.depth
            r = self.cam.val("rot", t) * L.depth
            rel = world - (ctr + off * L.depth)
            a = math.radians(r)
            rel = np.array([rel[0] * math.cos(a) - rel[1] * math.sin(a), rel[0] * math.sin(a) + rel[1] * math.cos(a)])
            return tl, ctr + rel * zl, L.val("scale", tl) * zl, L.val("rot", tl) + jr + r
        zc = 1 + (zc0 - 1) * L.depth
        pos = ctr + (world - ctr) * zc
        return tl, pos, L.val("scale", tl) * zc, L.val("rot", tl) + jr

    def render(self, t, frame_idx=0, grain_on=True):
        fr = paper(self.bg).copy()
        zc0 = self._cam(t)
        for L in sorted(self.layers, key=lambda l: l.z):
            if not (L.t_on <= t < L.t_off):
                continue
            tl, pos, sc, rot = self._place(L, t, zc0)
            a = L.val("alpha", tl)
            if a <= .003:
                continue
            dst = fr.copy() if L.mask is not None else fr
            if isinstance(L, Shape):
                _draw_shape(dst, L, tl, pos, sc, rot, a)
            elif isinstance(L, Sprite):
                _draw_sprite(dst, L, tl, pos, sc, rot, a)
            else:
                _draw_line(dst, L, tl, pos, sc, rot, a)
            if L.mask is not None:
                M = L.mask
                mtl, mpos, msc, mrot = self._place(M, t, zc0)
                base = M.points(mtl)
                p = _xf(base + _normals(base) * M.noise[:, None], M.anchor, mpos, msc, mrot)
                m = _fill(p, (0, 0, W, H))[..., None]
                fr *= 1 - m
                fr += dst * m
        g = self.grain_mult(frame_idx) if grain_on else None
        if g is not None:
            fr *= g
        return np.clip(fr, 0, 255).astype(np.uint8)

    def grain_mult(self, frame_idx):
        mode = self.film.grain
        if mode == "off":
            return None
        return 1 + grain(0 if mode == "static" else frame_idx)


def _xf(pts, anchor, pos, sc, rot):
    r = math.radians(rot)
    p = (pts - anchor) * sc
    return np.stack([p[:, 0] * math.cos(r) - p[:, 1] * math.sin(r), p[:, 0] * math.sin(r) + p[:, 1] * math.cos(r)], 1) + pos


def _bbox(p, pad):
    x0, y0 = np.floor(p.min(0) - pad).astype(int)
    x1, y1 = np.ceil(p.max(0) + pad).astype(int)
    return max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)


def _fill(p, box):
    x0, y0, x1, y1 = box
    m = np.zeros((y1 - y0, x1 - x0), np.uint8)
    cv2.fillPoly(m, [np.round((p - (x0, y0)) * 16).astype(np.int32)], 255, cv2.LINE_AA, shift=4)
    return m.astype(np.float32) / 255


def _over(fr, box, col, a):
    x0, y0, x1, y1 = box
    sub = fr[y0:y1, x0:x1]
    sub *= 1 - a[..., None]
    sub += col * a[..., None]


def _draw_shape(fr, L, t, pos, sc, rot, alpha):
    base = L.points(t)
    nrm = _normals(base)
    p = _xf(base + nrm * L.noise[:, None], L.anchor, pos, sc, rot)
    pr = _xf(base + nrm * (L.rim + L.rimnoise[:, None]), L.anchor, pos, sc, rot) if L.rim else p
    box = _bbox(pr, 30)
    if box[2] <= box[0] or box[3] <= box[1]:
        return
    x0, y0, x1, y1 = box
    col = L.color(t)
    if L.shadow:
        sh = cv2.GaussianBlur(_fill(pr + (7, 10), box), (0, 0), 6) * .26 * alpha
        _over(fr, box, rgb("brown"), sh)
    if L.rim:
        _over(fr, box, np.array(RIM, np.float32) * paper_mult()[y0:y1, x0:x1], _fill(pr, box) * alpha)
    m = _fill(p, box) * alpha
    if L.pattern == "dots":
        m *= dots()[y0:y1, x0:x1]
    ink = col * paper_mult()[y0:y1, x0:x1]
    if L.blend == "multiply":
        ink = fr[y0:y1, x0:x1] * ink / 255
    _over(fr, box, ink, m)


def _draw_sprite(fr, L, t, pos, sc, rot, alpha):
    m = 1.0 if sc <= 1.25 else min(8.0, 1.5 ** math.ceil(math.log(sc) / math.log(1.5)))
    img = L.img(m)
    if m != 1.0 and img.shape[0] > L.img(1.0).shape[0] * 1.2:
        sc /= m
    else:
        img = L.img(1.0)
    h, w = img.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h / 2), -rot, sc)
    M[:, 2] += pos - (w / 2, h / 2)
    corners = np.array([[0, 0, 1], [w, 0, 1], [0, h, 1], [w, h, 1]], np.float64) @ M.T
    box = _bbox(corners, 2)
    x0, y0, x1, y1 = box
    if x1 <= x0 or y1 <= y0:
        return
    M2 = M.copy()
    M2[:, 2] -= (x0, y0)
    warped = cv2.warpAffine(img, M2, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    bl = L.val("blur", t)
    if bl > .3:
        warped = cv2.GaussianBlur(warped, (0, 0), bl)
    col = warped[..., :3]
    f = L.val("flat", t)
    if f > 0:
        col = col * (1 - f) + L.flat_color * f
    _over(fr, box, col, warped[..., 3] * alpha)


def _draw_line(fr, L, t, pos, sc, rot, alpha):
    p = _xf(L.path, L.anchor, pos, sc, rot)
    d = L.val("draw", t)
    if d <= 0:
        return
    seg = np.hypot(*np.diff(p, axis=0).T)
    cum = np.concatenate([[0], np.cumsum(seg)])
    keep = cum <= d * cum[-1]
    q = p[keep]
    if len(q) < 2:
        return
    box = _bbox(q, L.width + 30)
    x0, y0, x1, y1 = box
    if x1 <= x0 or y1 <= y0:
        return
    m = np.zeros((y1 - y0, x1 - x0), np.uint8)
    w = max(1, int(round(L.width * sc)))
    qi = np.round((q - (x0, y0)) * 16).astype(np.int32)
    if L.dash:
        cl = cum[keep]
        on = ((cl // L.dash) % 2 == 0)
        for i in range(len(qi) - 1):
            if on[i]:
                cv2.line(m, tuple(qi[i]), tuple(qi[i + 1]), 255, w, cv2.LINE_AA, shift=4)
    else:
        cv2.polylines(m, [qi], False, 255, w, cv2.LINE_AA, shift=4)
    if L.arrow and d >= .999:
        tip, back = q[-1], q[max(0, len(q) - 8)]
        ang = math.atan2(tip[1] - back[1], tip[0] - back[0])
        for s in (-1, 1):
            e = tip - L.arrow * np.array([math.cos(ang + s * .5), math.sin(ang + s * .5)])
            cv2.line(m, tuple(np.round((tip - (x0, y0)) * 16).astype(int)), tuple(np.round((e - (x0, y0)) * 16).astype(int)), 255, w, cv2.LINE_AA, shift=4)
    _over(fr, box, L.color, m.astype(np.float32) / 255 * alpha)


class Film:
    def __init__(self, fps=30, grain="anim"):
        """grain: "anim" (flickers, print look), "static" (fixed paper tooth, Vox look) or "off"."""
        self.fps, self.shots, self.grain = fps, [], grain

    def shot(self, dur, bg="cream", **kw):
        s = Shot(self, dur, bg, **kw)
        self.shots.append(s)
        return s

    def index(self):
        out = []
        for i, s in enumerate(self.shots):
            n = int(round(s.dur * self.fps))
            out += [(i, f / self.fps) for f in range(n)]
        return out

    def starts(self):
        t, out = 0.0, []
        for s in self.shots:
            out.append(t)
            t += int(round(s.dur * self.fps)) / self.fps
        return out
