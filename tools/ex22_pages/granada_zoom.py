"""Presentation · a 16:9 close-up of Granada cut from the A1 plan (owner, 29 Nov 2026, with a screenshot: "give me these as 16:9, zoomed
on Granada like this; don't write the names of the towns below and don't put a scale bar").
Frame: from Maracena / Vegas del Genil in the west to Pinos Genil in the east, Churriana–Armilla at the bottom edge (EPSG:25830,
16:9, see FRAME below). The plan is cropped at its own 2.1165 m per pixel and only "GRANADA" is written on it; no other names,
no scale bar, no north arrow.
Usage: python3 tools/ex22_pages/granada_zoom.py <A1 frame.json> <full-page plan.png> <out dir>
  env FADE (0..1, default 1): the plan lightened, as a background.
  writes <out>/zoom_plan.png (the crop at the plan's pixels, GRANADA on it), <out>/zoom_plan_nolabel.png and <out>/zoom.json (its
  frame, the shape base_plan.py / district_outline.py read: {"frame": [x0, y0, x1, y1]}). env FONT_DIR.
Not part of the site or of the tests."""
import os, sys, json
from PIL import Image, ImageDraw, ImageFont
from pyproj import Transformer
Image.MAX_IMAGE_PIXELS = None

A1F, PLAN, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
FD = os.environ.get('FONT_DIR', '')
T = Transformer.from_crs(4326, 25830, always_xy=True)
AX0, AY0, AX1, AY1 = json.load(open(A1F))['frame']
im = Image.open(PLAN).convert('RGB'); RES = (AX1 - AX0) / im.width
# the owner's screenshot: about lon −3.697 … −3.503 at the city's latitude, the city centre a little above the middle
x0, _ = T.transform(-3.697, 37.177); x1, _ = T.transform(-3.503, 37.177); _, yc = T.transform(-3.60, 37.1765)
W = round((x1 - x0) / RES); H = round(W * 9 / 16); x1 = x0 + W * RES
y1 = yc + 0.47 * H * RES; y0 = y1 - H * RES
c = im.crop((round((x0 - AX0) / RES), round((AY1 - y1) / RES), round((x0 - AX0) / RES) + W, round((AY1 - y1) / RES) + H))
FADE = float(os.environ.get('FADE', 1))           # owner, 29 Nov: "give the map an opacity": < 1 lightens the plan (1 = as drawn)
if FADE < 1:
    import numpy as np
    c = Image.fromarray((255 - (255 - np.asarray(c, np.float32)) * FADE).astype(np.uint8))
c.save(os.path.join(OUT, 'zoom_plan_nolabel.png'), optimize=True)
d = ImageDraw.Draw(c); k = 2.1167 / RES
f = ImageFont.truetype(os.path.join(FD, 'IBMPlexSans-SemiBold.ttf') if FD else '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', int(110 * k))
gx, gy = T.transform(-3.5986, 37.1773); X, Y = (gx - x0) / RES, (y1 - gy) / RES
t = 'GRANADA'; sp = 10 * k; w = sum(d.textlength(ch, font=f) for ch in t) + sp * (len(t) - 1); xx = X - w / 2
for ch in t:
    d.text((xx, Y), ch, font=f, fill=(26, 26, 26), anchor='lm', stroke_width=int(6 * k), stroke_fill=(255, 255, 255)); xx += d.textlength(ch, font=f) + sp
c.save(os.path.join(OUT, 'zoom_plan.png'), optimize=True)
json.dump(dict(frame=[x0, y0, x1, y1]), open(os.path.join(OUT, 'zoom.json'), 'w'))
print('zoom frame', [round(v, 1) for v in (x0, y0, x1, y1)], '| %.1f x %.1f km' % ((x1 - x0) / 1000, (y1 - y0) / 1000), '| px', c.size)
