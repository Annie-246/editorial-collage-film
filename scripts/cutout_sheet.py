"""Contact sheet of every cutout as it will print: python cutout_sheet.py <assets/cut> [print|color]"""
import sys, glob, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import collage as C
from PIL import Image
D = sys.argv[1]
LOOK = sys.argv[2] if len(sys.argv) > 2 else 'print'
fs = sorted(glob.glob(os.path.join(D, '*.png')))
cells = []
for f in fs:
    sp = C.photo_sprite(f, 520, look=LOOK, **({'rim': 0, 'misreg': None, 'contrast': 1.12} if LOOK == 'color' else {}))
    a = sp[..., 3:4]
    im = (np.full(sp.shape[:2] + (3,), C.PAL['yellow'], np.float32) * (1 - a) + sp[..., :3] * a).clip(0, 255).astype(np.uint8)
    t = Image.fromarray(im); t.thumbnail((420, 560)); cells.append((os.path.basename(f), t))
cols = 5
sheet = Image.new('RGB', (cols * 430, ((len(cells) + cols - 1) // cols) * 580), (240, 231, 212))
from PIL import ImageDraw
d = ImageDraw.Draw(sheet)
for i, (n, t) in enumerate(cells):
    x, y = (i % cols) * 430, (i // cols) * 580
    sheet.paste(t, (x + 5, y + 5)); d.text((x + 8, y + 565), n, fill=(0, 0, 0))
sheet.save(os.path.join(D, '_sheet.jpg'), quality=85)
print(os.path.join(D, '_sheet.jpg'))
