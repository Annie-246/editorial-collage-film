"""Render a collage film spec to MP4, stills, or a seam report.

  python render.py film.py -o out.mp4 [--shots 3-5] [--fps 15] [--audio vo.mp3]
  python render.py film.py --stills 1.2,4.0,9.5 --out-dir stills/
  python render.py film.py --seams --out-dir seams/

film.py must define build() -> collage.Film.
"""
import argparse
import importlib.util
import os
import subprocess
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import collage as C  # noqa: E402

_F = None


def _load(path):
    spec = importlib.util.spec_from_file_location("film_spec", path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.dirname(os.path.abspath(path)))
    spec.loader.exec_module(mod)
    return mod.build()


_BLUR = 1


def _init(path, fps, blur=1):
    global _F, _BLUR
    _F = _load(path)
    _F.fps = fps
    _BLUR = blur


def _frame(job):
    """One output frame; with --blur N it averages N sub-frames over half a frame (180-degree shutter)."""
    gi, si, t = job
    sh = _F.shots[si]
    if _BLUR <= 1:
        return sh.render(t, gi).tobytes()
    dt = .5 / _F.fps
    ts = [min(max(t - dt / 2 + dt * k / (_BLUR - 1), 0.0), sh.dur - 1e-3) for k in range(_BLUR)]
    acc = sum(sh.render(u, gi, grain_on=False).astype(np.float32) for u in ts) / _BLUR
    g = sh.grain_mult(gi)
    return np.clip(acc * (g if g is not None else 1), 0, 255).astype(np.uint8).tobytes()


def _lum(rgb):
    c = np.asarray(rgb, np.float32) / 255
    c = np.where(c <= .03928, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    return c @ np.array([.2126, .7152, .0722], np.float32)


def lint_text(film):
    """Render each text layer once it is fully in, with and without it; compare its colour to the
    pixels it covers (worst-case percentile). Fails when contrast < 3:1."""
    bad = 0
    for si, sh in enumerate(film.shots):
        for L in sh.layers:
            if getattr(L, "text_color", None) is None:
                continue
            ends = [k[1] for k in L.tr.get("alpha", [])] + [k[1] for k in L.tr.get("scale", [])]
            t = min(max(ends + [L.t_on]) + .1, sh.dur - .2, L.t_off - .05)
            on = sh.render(t, grain_on=False).astype(np.float32)
            keep = L.t_off
            L.t_off = -1
            off = sh.render(t, grain_on=False).astype(np.float32)
            L.t_off = keep
            m = np.abs(on - off).max(2) > 40
            if m.sum() < 50:
                continue
            bg = _lum(off[m])
            tl = float(_lum(L.text_color))
            worst = np.percentile(bg, 5) if tl > .5 else np.percentile(bg, 95)
            hi, lo = max(tl, worst), min(tl, worst)
            ratio = (hi + .05) / (lo + .05)
            ok = ratio >= 3
            bad += not ok
            ys, xs = np.nonzero(m)
            x0, y0, x1, y1 = C.SAFE
            inside = xs.min() >= x0 and xs.max() <= x1 and ys.min() >= y0 and ys.max() <= y1
            bad += not inside
            print(f"shot {si + 1} text at ({int(xs.mean())},{int(ys.mean())}) t={t:.2f}: contrast {ratio:.1f}:1 {'OK' if ok else 'LOW - move it to a flat area or change colour'}"
                  f"{'' if inside else f'; OUTSIDE social safe area x{x0}-{x1} y{y0}-{y1} (box {xs.min()},{ys.min()}-{xs.max()},{ys.max()})'}")
    print("text contrast + safe area:", "all OK" if not bad else f"{bad} problems")
    return 1 if bad else 0


def _parse_range(s, n):
    if not s:
        return list(range(n))
    a, _, b = s.partition("-")
    return list(range(int(a) - 1, int(b or a)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("film")
    ap.add_argument("-o", "--out")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--shots", help="1-based range, e.g. 3-5")
    ap.add_argument("--audio")
    ap.add_argument("--stills", help="comma list of global seconds")
    ap.add_argument("--seams", action="store_true", help="diff each seam, including last shot -> first (loop)")
    ap.add_argument("--sheet", help="comma list of in-shot fractions, e.g. .3,.65,.92 -> one contact sheet row per shot")
    ap.add_argument("--out-dir", default=".")
    ap.add_argument("--lint", action="store_true", help="check every text layer's contrast against what sits behind it (WCAG >= 3:1)")
    ap.add_argument("--blur", type=int, default=1, help="motion-blur sub-frames per frame (3 is a good final value)")
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    a = ap.parse_args()

    film = _load(a.film)
    film.fps = a.fps
    os.makedirs(a.out_dir, exist_ok=True)

    if a.lint:
        sys.exit(lint_text(film))
    if a.seams:
        worst = 0.0
        n = len(film.shots)
        for i in range(n):
            s0, s1 = film.shots[i], film.shots[(i + 1) % n]
            last = s0.render((int(round(s0.dur * a.fps)) - 1) / a.fps, grain_on=False).astype(np.float32)
            first = s1.render(0.0, grain_on=False).astype(np.float32)
            d = np.abs(last - first).mean()
            p99 = np.percentile(np.abs(last - first).max(2), 99)
            worst = max(worst, d)
            pair = np.concatenate([last, first], 1).astype(np.uint8)
            Image.fromarray(pair).resize((1080, 960)).save(os.path.join(a.out_dir, f"seam_{i + 1:02d}_{(i + 1) % n + 1:02d}.jpg"), quality=85)
            print(f"seam {i + 1}->{(i + 1) % n + 1}: mean abs diff {d:.2f}/255, p99 {p99:.0f}/255 {'OK' if d < 2 else 'MISMATCH'}")
        print(f"worst mean diff {worst:.2f}")
        return

    starts = film.starts()
    if a.sheet:
        fr = [float(v) for v in a.sheet.split(",")]
        cw, chh = 216, 384
        sheet = Image.new("RGB", (cw * len(fr), chh * len(film.shots)), "black")
        for i, sh in enumerate(film.shots):
            for j, u in enumerate(fr):
                im = Image.fromarray(sh.render(u * sh.dur, 0)).resize((cw, chh))
                sheet.paste(im, (j * cw, i * chh))
        rows = 5
        for k in range(0, len(film.shots), rows):
            p = os.path.join(a.out_dir, f"sheet_{k // rows + 1}.jpg")
            sheet.crop((0, k * chh, cw * len(fr), min(len(film.shots), k + rows) * chh)).save(p, quality=85)
            print(p)
        return
    if a.stills:
        for ts in a.stills.split(","):
            t = float(ts)
            si = max(i for i, s in enumerate(starts) if s <= t + 1e-9)
            img = film.shots[si].render(t - starts[si], int(t * a.fps))
            p = os.path.join(a.out_dir, f"still_{t:06.2f}.png")
            Image.fromarray(img).save(p)
            print(p)
        return

    sel = set(_parse_range(a.shots, len(film.shots)))
    jobs = [(gi, si, t) for gi, (si, t) in enumerate(film.index()) if si in sel]
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{C.W}x{C.H}",
           "-r", str(a.fps), "-i", "-"]
    if a.audio:
        off = starts[min(sel)]
        cmd += ["-ss", f"{off:.3f}", "-i", a.audio, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "22", "-preset", "medium", "-movflags", "+faststart", a.out]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(a.workers, initializer=_init, initargs=(a.film, a.fps, a.blur)) as pool:
        for k, buf in enumerate(pool.imap(_frame, jobs, chunksize=4)):
            ff.stdin.write(buf)
            if k % (a.fps * 5) == 0:
                print(f"{k}/{len(jobs)}", flush=True)
    ff.stdin.close()
    sys.exit(ff.wait())


if __name__ == "__main__":
    main()
