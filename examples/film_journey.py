"""Montage test v5: continuous camera journey + editorial type (Anton strips + Playfair italic accent),
every text and key subject inside the social safe area."""
import math
import os
import sys

sys.path.insert(0, os.path.expanduser("~/.claude/skills/editorial-collage-film/scripts"))
import collage as C  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
F = 1 / 30
B, CC = 2100, 4200  # world y offsets of scene B and scene C


def P(key):
    return os.path.join(HERE, "assets", "cut", f"{key}.png")


def photo(s, key, cx, cy, h, z, **kw):
    return s.photo(P(key), cx, cy, h, z=z, look="color", step=False, **kw)


def build():
    f = C.Film(grain="static")
    s = f.shot(16.5, "yellow", stepfps=0, jitter=0, camera="path")
    cam = s.cam

    s.shape(C.rect(-500, -700, 1580, 2180), "yellow", z=-10, rough=7, seed=1)
    s.shape(C.rect(-500, 2020, 1580, 4320), "red", z=-9, rough=9, rim=12, seed=2)
    s.shape(C.rect(-500, 4150, 1580, 6800), "cream", z=-8, rough=9, rim=12, seed=3)

    cam.set("y", -70).set("scale", 1.07)
    cam.to("y", 0, 4.2, 0, "linear").to("scale", 0, 4.2, 1.0, "linear")
    s.travel(4.2, 5.35, y=B)
    cam.to("y", 5.35, 9.6, B + 60, "linear").to("scale", 5.35, 9.6, 1.04, "linear")
    s.travel(9.6, 10.75, y=CC, tilt=-1.5)
    cam.to("y", 10.75, 16.5, CC + 50, "linear").to("scale", 10.75, 16.5, 1.05, "linear")

    # A — "Một câu hỏi tưởng chừng rất dễ..."
    photo(s, "cloud1", 300, 760, 380, 1, depth=.75, seed=11).appear(.1)
    s.strip("MỘT CÂU HỎI", 450, 400, 118, "charcoal", "cream", rot=-2.5).appear(.5, settle=.5)
    s.accent("rất dễ?", 430, 610, 200, "red", rot=-4).appear(.9, settle=.6)
    photo(s, "cup", 540, 1500, 1150, 4, seed=14).drop(.15)
    coffee = s.shape(C.ellipse(535, 1304, 345, 200), "brown", z=5, seed=15, shadow=False, rough=0)
    coffee.set("alpha", 0)
    hand = photo(s, "milkhand", 930, 540, 480, 8, depth=1.12, seed=16)
    hand.to("x", 1.2, 1.7, 0, "whip", v0=760).to("rot", 1.55, 1.85, -5, "smooth")
    stream = s.shape(C.ribbon([(941, 766), (938, 778)], 20, 18), "cream", z=7, seed=17, shadow=False, rough=1)
    stream.set("alpha", 0).to("alpha", 1.8, 1.81, 1.0, "step")
    stream.morph(1.8, 2.05, C.ribbon([(941, 766), (770, 1030), (562, 1252)], 20, 15), "quart")
    stream.morph(3.2, 3.45, C.ribbon([(562, 1235), (562, 1248), (562, 1252)], 6, 4), "quart").to("alpha", 3.45, 3.46, 0.0, "step")
    q = s.text("?", 545, 1300, 330, "cream", z=6, font="C:/Windows/Fonts/georgiaz.ttf").clip(coffee)
    q.label_in(2.15, dur=.8, blur=14).to("scale", 2.15, 2.95, 1.0, "smooth", v0=.75)

    # B — "...không trả lời được, hoặc chỉ ... rất chung chung"
    mega = photo(s, "megaphone", 380, B + 1330, 800, 5, seed=31, flip=True)
    mega.bob("x", 3, .14)
    bell = (860, B + 1170)
    grid = [(x, B + y) for y in (700, 870, 1040) for x in (580, 720, 860)]
    for k, (x, y) in enumerate(grid):
        t0 = 5.0 + k * 4 * F
        c = photo(s, "papercup", x, y, 150, 6 + k * .01, seed=40 + k)
        c.set("alpha", 0).to("alpha", t0, t0 + 1e-3, 1.0, "step")
        c.to("x", t0, t0 + .5, 0, "quart", v0=bell[0] - x).to("y", t0, t0 + .5, 0, "expo", v0=bell[1] - y)
        c.to("scale", t0, t0 + .5, 1.0, "quart", v0=.35).to("rot", t0, t0 + .6, 0.0, "smooth", v0=(k * 47) % 70 - 35)
    s.strip("CÂU TRẢ LỜI", 430, B + 390, 110, "cream", "charcoal", rot=2).appear(6.9, settle=.5)
    s.accent("chung chung", 480, B + 560, 128, "cream", rot=-3).appear(7.3, settle=.6)

    # C — "...cái gì cũng muốn nó trở nên nổi bật"
    s.strip("CÁI GÌ CŨNG", 520, CC + 410, 110, "charcoal", "yellow", rot=-2).appear(12.4, settle=.5)
    s.accent("nổi bật", 560, CC + 610, 200, "red", rot=-3).appear(12.75, settle=.6)
    photo(s, "phin", 540, CC + 1500, 600, 6, seed=72).drop(10.3)
    for k, key in enumerate(["croissant", "teapot", "armchair", "lamp", "plant"]):
        a = math.radians(200 + 35 * k)
        x, y = 540 + 400 * math.cos(a), CC + 1230 + 400 * math.sin(a)
        t0 = 10.85 + k * 7 * F
        s.shape(C.circle(x, y, 115), "yellow", z=2, seed=80 + k, shadow=False, rough=1.5).appear(t0)
        photo(s, key, x, y, 210, 4 + k * .01, seed=73 + k).appear(t0)
    s.strip("CÒN CÀ PHÊ?", 540, CC + 1190, 56, "cream", "red", z=9).label_in(13.8)
    return f
