"""Presentation · Granada's two main rivers, the Genil and the Darro, marked in the studio red on the faded 16:9 close-up
(owner, 29 Nov 2026: "remove the city's edge, give the map an opacity and mark the two big main rivers of Granada").
Rivers from OpenStreetMap (data/vec/water.json, ways named "Río Genil" / "Río Darro", waterway river / flowline). The Darro
runs under vaulted streets from Plaza Nueva to the Genil (covered in the 19th–20th c.); that stretch, west of Plaza Nueva's
longitude (env COVER_LON, default −3.5945), is drawn dashed and named in a one-line key bottom-left (env KEY=0: no key).
Usage: python3 tools/ex22_pages/river_mark.py <frame.json> <plan.png> <out.png>
  env LABELS="GENIL:lon,lat;DARRO:lon,lat" (where each name is written; empty = no names), FONT_DIR, LINE_W (default 1),
  CITY_AT=lon,lat (where GRANADA is centred; default granada_zoom.py's place), CITY=1: the plan has no names (granada_zoom.py's zoom_plan_nolabel.png) and GRANADA is written last, over the rivers,
  where granada_zoom.py writes it.
Not part of the site or of the tests."""
import os, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import shape
from shapely import transform as st_
from pyproj import Transformer
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _bw
Image.MAX_IMAGE_PIXELS = None

FRM, SRC, OUT = sys.argv[1:4]
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
X0, Y0, X1, Y1 = json.load(open(FRM))['frame']
im = Image.open(SRC).convert('RGB'); W, H = im.size; RES = (X1 - X0) / W; k = 2.1167 / RES
T = Transformer.from_crs(4326, 25830, always_xy=True)
to = lambda g: st_(g, lambda c: np.column_stack(T.transform(c[:, 0], c[:, 1])))
RED = tuple(int(_bw._P['red'][i:i + 2], 16) for i in (1, 3, 5)); WHITE = (255, 255, 255)
px = lambda x, y: ((x - X0) / RES, (Y1 - y) / RES)
LW = float(os.environ.get('LINE_W', 1))
d = ImageDraw.Draw(im); n = {}
CE, _ = T.transform(float(os.environ.get('COVER_LON', -3.5945)), 37.177)


def dashed(pts, w):
    L = 0
    for a, b in zip(pts, pts[1:]):
        s = np.hypot(b[0] - a[0], b[1] - a[1]); m = max(1, int(s / (6 * k)))
        for i in range(m):
            p = (a[0] + (b[0] - a[0]) * i / m, a[1] + (b[1] - a[1]) * i / m); q = (a[0] + (b[0] - a[0]) * (i + 1) / m, a[1] + (b[1] - a[1]) * (i + 1) / m)
            if int(L / (34 * k)) % 2 == 0: d.line([p, q], fill=RED, width=w)
            L += s / m
for ft in json.load(open(os.path.join(ROOT, 'data', 'vec', 'water.json')))['features']:
    nm = (ft['properties'].get('nm') or '').replace('Río. ', 'Río ')
    ww = ft['properties'].get('ww')
    if nm not in ('Río Genil', 'Río Darro') or ww not in ('river', 'flowline'): continue
    g = to(shape(ft['geometry'])); pts = [px(*c) for c in g.coords]
    w = int((16 if nm == 'Río Genil' else 11) * k * LW); n[nm] = n.get(nm, 0) + g.length
    cov = [nm == 'Río Darro' and x < CE for x, _ in g.coords]   # under the streets
    runs = []
    for p, c in zip(pts, cov):
        if not runs or runs[-1][0] != c: runs.append([c, [runs[-1][1][-1]] if runs else []])
        runs[-1][1].append(p)
    for c, rp in runs:
        if len(rp) < 2: continue
        if c or ww == 'flowline': dashed(rp, w)
        else: d.line(rp, fill=WHITE, width=w + int(8 * k), joint='curve'); d.line(rp, fill=RED, width=w, joint='curve')
FD = os.environ.get('FONT_DIR', '')
f = ImageFont.truetype(os.path.join(FD, 'IBMPlexSans-SemiBold.ttf') if FD else '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', int(62 * k * LW))
for item in [s for s in os.environ.get('LABELS', '').split(';') if s]:
    t, ll = item.split(':'); X, Y = px(*T.transform(*map(float, ll.split(','))))
    sp = 8 * k * LW; w = sum(d.textlength(c, font=f) for c in t) + sp * (len(t) - 1); xx = X - w / 2
    for c in t: d.text((xx, Y), c, font=f, fill=RED, anchor='lm', stroke_width=int(8 * k * LW), stroke_fill=WHITE); xx += d.textlength(c, font=f) + sp
if os.environ.get('CITY') == '1':
    fc = ImageFont.truetype(os.path.join(FD, 'IBMPlexSans-SemiBold.ttf') if FD else '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', int(110 * k))
    X, Y = px(*T.transform(*map(float, os.environ.get('CITY_AT', '-3.5986,37.1773').split(',')))); t = 'GRANADA'; sp = 10 * k; w = sum(d.textlength(c, font=fc) for c in t) + sp * (len(t) - 1); xx = X - w / 2
    for c in t: d.text((xx, Y), c, font=fc, fill=(26, 26, 26), anchor='lm', stroke_width=int(10 * k), stroke_fill=WHITE); xx += d.textlength(c, font=fc) + sp
if os.environ.get('KEY', '1') != '0':   # one line bottom-left: what the dashed stretch is
    fk = ImageFont.truetype(os.path.join(FD, 'IBMPlexSans-Regular.ttf') if FD else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', int(46 * k))
    x0, y0 = 90 * k, H - 90 * k; dashed([(x0, y0), (x0 + 150 * k, y0)], int(11 * k * LW))
    d.text((x0 + 180 * k, y0), 'Río Darro under the streets (vaulted)', font=fk, fill=(60, 60, 60), anchor='lm', stroke_width=int(5 * k), stroke_fill=WHITE)
im.save(OUT, optimize=True)
print('written', OUT, '|', ', '.join('%s %.1f km drawn' % (a, b / 1000) for a, b in n.items()))
