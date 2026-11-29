"""Presentation · a magnifier on the 16:9 close-up of Granada (owner, 29 Nov 2026, with a sketch: "zoom on the Albaicín and the Alhambra
with a circle, as we did before"): a small circle round the Albaicín and the Alhambra, the two outer tangent lines, and a large
circle in the empty hills east of the city with the same place enlarged — buildings white with a dark edge, streets, the Darro,
the Albaicín outlined in the studio red, the Alhambra as a red dot with its name. Drawn from the OSM tiles (vectors, sharp at any
enlargement) over the plan itself enlarged and faded (for the ground only).
Usage: python3 tools/ex22_pages/zoom_circle.py <frame.json> <plan.png> <out.png>
  the plan is granada_zoom.py's close-up already carrying the Albaicín line and the Alhambra dot (district_outline.py).
  env CENTER (lon,lat of the small circle; default between the Albaicín and the Alhambra), R_M (its radius, m; default 850),
  MAG (default 3.2), BIG (x,y of the large circle as shares of the picture; default 0.785,0.40), FONT_DIR,
  GROUND (the plan without names or red lines, for the enlarged ground), ALH (lon,lat of the Alhambra dot), ALH_DOT=0 (no dot, the name stays where it was), ALH_NAME=0 (no name).
  env BIG_R (radius of the large circle as a share of the picture height; sets the enlargement instead of MAG),
  FLOORS=1 (owner, 29 Nov, Map Studio note: "use the building-heights layer"): buildings inside the large circle filled by their
  floor band as in the atlas (OSM building:levels; classes and colours from js/palette.js `band`), buildings without a floor count
  hatched as "not recorded", with a small key under the circle. FLOORS_IN=albaicin (owner, 29 Nov: "keep the layer only inside the
  Albaicín"): only the buildings whose centre lies inside the Albaicín outline are coloured; the others stay white.
Not part of the site or of the tests."""
import os, sys, json, glob, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import shape, Point
from shapely import transform as st_
from pyproj import Transformer
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _bw
Image.MAX_IMAGE_PIXELS = None

FRM, SRC, OUT = sys.argv[1:4]
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
FD = os.environ.get('FONT_DIR', '')
X0, Y0, X1, Y1 = json.load(open(FRM))['frame']
im = Image.open(SRC).convert('RGB'); W, H = im.size; RES = (X1 - X0) / W; k = 2.1167 / RES
T = Transformer.from_crs(4326, 25830, always_xy=True)
to = lambda g: st_(g, lambda c: np.column_stack(T.transform(c[:, 0], c[:, 1])))
RED = tuple(int(_bw._P['red'][i:i + 2], 16) for i in (1, 3, 5)); INK = (26, 26, 26); WHITE = (255, 255, 255)
lon, lat = map(float, os.environ.get('CENTER', '-3.5905,37.1785').split(','))
CX, CY = T.transform(lon, lat); R_M = float(os.environ.get('R_M', 850)); MAG = float(os.environ.get('MAG', 3.2))
bx_, by_ = map(float, os.environ.get('BIG', '0.785,0.40').split(','))
px = lambda x, y: ((x - X0) / RES, (Y1 - y) / RES)
sx, sy = px(CX, CY); sr = R_M / RES
if os.environ.get('BIG_R'): MAG = float(os.environ['BIG_R']) * H / sr
BX, BY = bx_ * W, by_ * H; BR = sr * MAG; s2 = MAG / RES
q = lambda x, y: (BX + (x - CX) * s2, BY - (y - CY) * s2)
fnt = lambda w, p: ImageFont.truetype(os.path.join(FD, {'b': 'IBMPlexSans-SemiBold.ttf', 'r': 'IBMPlexSans-Regular.ttf'}[w]) if FD else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', int(p))

# ---- the inside of the large circle
area = Point(CX, CY).buffer(R_M * 1.08)
GR = Image.open(os.environ['GROUND']).convert('RGB') if os.environ.get('GROUND') else im   # the ground without names or red lines
g0 = GR.crop((int(sx - sr * 1.1), int(sy - sr * 1.1), int(sx + sr * 1.1), int(sy + sr * 1.1))).convert('L')
g0 = g0.resize((int(g0.width * MAG), int(g0.height * MAG)), Image.LANCZOS)
g0 = Image.fromarray((255 - (255 - np.asarray(g0, np.float32)) * 0.35).astype(np.uint8)).convert('RGB')   # the ground, faded
L = Image.new('RGB', (W, H), WHITE); L.paste(g0, (int(BX - g0.width / 2), int(BY - g0.height / 2))); d = ImageDraw.Draw(L)
tile = lambda f: tuple(int(v) * 1000 for v in os.path.basename(f)[:-5].split('_'))
near = lambda f: abs(tile(f)[0] + 500 - CX) < 2200 and abs(tile(f)[1] + 500 - CY) < 2200
geoms = lambda g: [g] if g.geom_type in ('Polygon', 'LineString') else list(getattr(g, 'geoms', []))
SW = {'motorway': 9, 'trunk': 9, 'primary': 8, 'secondary': 7, 'tertiary': 6, 'residential': 4, 'living_street': 4, 'unclassified': 4, 'pedestrian': 4}
for f in [f for f in glob.glob(os.path.join(ROOT, 'data', 'vec', 'streets', '*_*.json')) if near(f)]:
    for ft in json.load(open(f))['features']:
        g = to(shape(ft['geometry']))
        if not g.intersects(area): continue
        w = SW.get(ft['properties'].get('hw'), 2) * k
        for ln in geoms(g): d.line([q(*c) for c in ln.coords], fill=(40, 40, 40) if w > 5 * k else (110, 110, 110), width=max(1, int(w)), joint='curve')
for ft in json.load(open(os.path.join(ROOT, 'data', 'vec', 'water.json')))['features']:
    if (ft['properties'].get('nm') or '') not in ('Río Darro', 'Río Genil') or ft['geometry']['type'] not in ('LineString', 'MultiLineString'): continue
    g = to(shape(ft['geometry']))
    if not g.intersects(area): continue
    for ln in geoms(g):
        pts = [q(*c) for c in ln.coords]; d.line(pts, fill=(90, 90, 90), width=int(22 * k), joint='curve'); d.line(pts, fill=WHITE, width=int(16 * k), joint='curve')
FLOORS = os.environ.get('FLOORS') == '1'
hexrgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
BAND = {k: hexrgb(v) for k, v in _bw._P['band'].items()}                     # '1-2', '3-4', '5-8', '9+', no_data — as the atlas map
band = lambda lv: 'no_data' if not isinstance(lv, (int, float)) or lv <= 0 else '1-2' if lv <= 2 else '3-4' if lv <= 4 else '5-8' if lv <= 8 else '9+'
admin = json.load(open(os.path.join(ROOT, 'data', 'vec', 'admin.json')))['features']
alb = to(shape([f for f in admin if f['properties'].get('name') == 'Albaicín' and f['properties'].get('kind') == 'barrio'][0]['geometry'])).buffer(0)
INSIDE = alb if os.environ.get('FLOORS_IN') == 'albaicin' else None
unk = Image.new('L', (W, H), 0); du = ImageDraw.Draw(unk); seen = {}
for f in [f for f in glob.glob(os.path.join(ROOT, 'data', 'vec', 'buildings', '*_*.json')) if near(f)]:
    for ft in json.load(open(f))['features']:
        g = to(shape(ft['geometry']))
        if not g.intersects(area): continue
        b = band(ft['properties'].get('lv')) if FLOORS and (INSIDE is None or INSIDE.contains(g.representative_point())) else None
        for p in geoms(g):
            if p.geom_type != 'Polygon': continue
            pts = [q(*c) for c in p.exterior.coords]
            if b:
                seen[b] = seen.get(b, 0) + 1
                d.polygon(pts, fill=BAND[b], outline=(90, 90, 90))
                if b == 'no_data': du.polygon(pts, fill=255)
            else: d.polygon(pts, fill=WHITE, outline=(45, 45, 45))
if FLOORS:   # buildings without a floor count: hatched, never shown as a value
    hatch = Image.new('RGB', (W, H), WHITE); dh = ImageDraw.Draw(hatch); stp = int(14 * k * MAG / 3.2)
    for x in range(-H, W, stp): dh.line([(x, H), (x + H, 0)], fill=(150, 150, 150), width=max(1, int(2 * k)))
    L.paste(hatch, (0, 0), unk); d = ImageDraw.Draw(L)
    print('buildings by floor band inside the circle:', seen)
for p in geoms(alb):
    pts = [q(*c) for c in p.exterior.coords]
    if FLOORS: d.line(pts + [pts[1]], fill=WHITE, width=int(22 * k), joint='curve')   # a white casing keeps the line off the red buildings
    d.line(pts + [pts[1]], fill=RED, width=int(12 * k), joint='curve')
ax, ay = q(*T.transform(*map(float, os.environ.get('ALH', '-3.5895,37.1765').split(',')))); r = 26 * k   # ALH: where the Alhambra dot sits
if os.environ.get('ALH_DOT', '1') != '0': d.ellipse([ax - r, ay - r, ax + r, ay + r], fill=RED, outline=WHITE, width=int(6 * k))   # ALH_DOT=0: the name only (owner, 29 Nov), in the same place


def spaced(dr, x, y, s, f, fill, sp, halo, anchor='l'):
    w = sum(dr.textlength(c, font=f) for c in s) + sp * (len(s) - 1); cx = x - w / 2 if anchor == 'm' else x
    for c in s: dr.text((cx, y), c, font=f, fill=fill, anchor='lm', stroke_width=halo, stroke_fill=WHITE); cx += dr.textlength(c, font=f) + sp


if os.environ.get('ALH_NAME', '1') != '0': spaced(d, ax + r + 22 * k, ay, 'ALHAMBRA', fnt('b', 100 * k), RED, 6 * k, int(10 * k))
lx, ly = q(*T.transform(-3.5915, 37.1835)); spaced(d, lx, ly, 'ALBAICÍN', fnt('b', 100 * k), RED, 6 * k, int(10 * k), 'm')
mask = Image.new('L', (W, H), 0); ImageDraw.Draw(mask).ellipse([BX - BR, BY - BR, BX + BR, BY + BR], fill=255)

# ---- tangent lines, the inset, both circles
d0 = ImageDraw.Draw(im)
dx, dy = BX - sx, BY - sy; dist = math.hypot(dx, dy); a = math.atan2(dy, dx); b = math.acos((BR - sr) / dist)
for sg in (1, -1):
    t = a + sg * b
    d0.line([(sx - sr * math.cos(t), sy - sr * math.sin(t)), (BX - BR * math.cos(t), BY - BR * math.sin(t))], fill=INK, width=int(5 * k))
im.paste(L, (0, 0), mask); d0 = ImageDraw.Draw(im)
d0.ellipse([BX - BR, BY - BR, BX + BR, BY + BR], outline=INK, width=int(8 * k))
d0.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], outline=INK, width=int(6 * k))
if FLOORS:   # the key under the large circle: the same classes as the buildings above
    fk = fnt('r', 46 * k); fb = fnt('b', 46 * k); bw, bh, gap = 70 * k, 40 * k, 34 * k
    ents = [(BAND[b], t) for b, t in (('1-2', '1–2'), ('3-4', '3–4'), ('5-8', '5–8'), ('9+', '9+')) if seen.get(b)] + ([(None, 'not recorded')] if seen.get('no_data') else [])   # only classes on the map
    head = 'FLOORS (OSM)'; wid = d0.textlength(head, font=fb) + gap + sum(bw + 12 * k + d0.textlength(t, font=fk) + gap for _, t in ents) - gap
    x = BX - wid / 2; y = BY + BR + 95 * k
    d0.text((x, y), head, font=fb, fill=INK, anchor='lm'); x += d0.textlength(head, font=fb) + gap
    for c, t in ents:
        box = [x, y - bh / 2, x + bw, y + bh / 2]
        if c: d0.rectangle(box, fill=c, outline=(90, 90, 90), width=max(1, int(2 * k)))
        else:
            d0.rectangle(box, fill=WHITE); st_h = int(12 * k)
            for xx in range(int(box[0]) - int(bh), int(box[2]), st_h):
                a0, a1 = max(xx, box[0]), min(xx + bh, box[2])
                if a1 > a0: d0.line([(a0, box[3] - (a0 - xx)), (a1, box[3] - (a1 - xx))], fill=(150, 150, 150), width=max(1, int(2 * k)))
            d0.rectangle(box, outline=(90, 90, 90), width=max(1, int(2 * k)))
        x += bw + 12 * k; d0.text((x, y), t, font=fk, fill=INK, anchor='lm'); x += d0.textlength(t, font=fk) + gap
im.save(OUT, optimize=True)
print('written', OUT, im.size, '| small circle r %.0f m, ×%.1f' % (R_M, MAG))
