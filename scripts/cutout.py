"""Background removal for collage cutouts.

  python cutout.py <in.jpg> <out.png> [--model birefnet-general-lite|birefnet-portrait] [--box x0,y0,x1,y1]

--box crops the source first (keep only the subject you want). Small holes inside the main
silhouette are filled (real gaps such as between arm and head stay open) and only the largest blob is kept, so the cutout reads as one paper piece.
"""
import argparse

import numpy as np
from PIL import Image, ImageFilter
from rembg import new_session, remove
from scipy import ndimage


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--model", default="birefnet-general-lite")
    ap.add_argument("--box")
    ap.add_argument("--keep-all", action="store_true", help="keep every blob, not just the largest")
    ap.add_argument("--ellipse", action="store_true", help="no segmentation: oval window cut of the (boxed) image")
    ap.add_argument("--sky", action="store_true", help="clouds on blue sky: soft alpha from whiteness")
    a = ap.parse_args()
    im = Image.open(a.src).convert("RGB")
    if a.box:
        im = im.crop(tuple(int(v) for v in a.box.split(",")))
    if a.sky:
        r = np.asarray(im).astype(np.float32)[..., 0] / 255
        m = np.clip((r - .5) / .3, 0, 1)
        alpha = Image.fromarray((m * 255).astype(np.uint8))
        out = im.convert("RGBA")
        out.putalpha(alpha)
        bb = alpha.point(lambda v: 255 if v > 40 else 0).getbbox()
        out.crop(bb).save(a.dst)
        print(a.dst, out.crop(bb).size)
        return
    if a.ellipse:
        yy, xx = np.mgrid[0:im.height, 0:im.width]
        m = ((xx - im.width / 2) / (im.width / 2)) ** 2 + ((yy - im.height / 2) / (im.height / 2)) ** 2 <= .98
    else:
        m = np.asarray(remove(im, session=new_session(a.model)).getchannel("A")) > 120
    holes, n = ndimage.label(ndimage.binary_fill_holes(m) & ~m)
    if n:
        sizes = ndimage.sum(np.ones_like(m), holes, range(1, n + 1))
        small = np.isin(holes, 1 + np.flatnonzero(sizes < m.sum() * .004))
        m = m | small
    if not a.keep_all:
        lab, n = ndimage.label(m)
        if n > 1:
            sizes = ndimage.sum(m, lab, range(1, n + 1))
            m = lab == (int(np.argmax(sizes)) + 1)
    alpha = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8))
    out = im.convert("RGBA")
    out.putalpha(alpha)
    bb = alpha.point(lambda v: 255 if v > 40 else 0).getbbox()
    out.crop(bb).save(a.dst)
    print(a.dst, out.crop(bb).size)


if __name__ == "__main__":
    main()
