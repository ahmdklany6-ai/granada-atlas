"""Exercise 2.2 · a BASE MAP to draw the programme on (owner, 4 Dec 2026: "give me a map to draw the programme on"), after the owner's
sketch of the scenario: the base keeps running on its east part, a new boundary (red dashes) west of the runway, the land west of it
(the pink triangle) opened to civil planning, a park along the river, the train on the north road and along the river.
The sketch lines are traced from the owner's image (registered on the base's NW corner and S tip, about ± 50–80 m): they are the owner's
proposal, drawn as sketched, not surveyed. The new boundary is snapped to the real fence at both ends; the open area is the base land
west of it (its area computed from the OSM fence).
Ground: PNOA orthophoto (IGN, CC BY 4.0), lightened so pens show; the IGN blurs the military area in the photo itself.
A3 landscape, 1:10,000, 300 dpi (PNG + PDF).
Usage: python3 tools/ex22_pages/triangle_base_map.py <pnoa png (441000,4107300 … 1.5 m/px)> <out dir>   env FONT_DIR
Not part of the site or of the tests."""
import os, sys, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, nearest_points, split
from pyproj import Transformer

PNOA, OUTD = sys.argv[1:3]; os.makedirs(OUTD, exist_ok=True)
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
FD = os.environ.get('FONT_DIR', '')
def fnt(w, s): return ImageFont.truetype(os.path.join(FD, {'b': 'IBMPlexSans-SemiBold.ttf', 'r': 'IBMPlexSans-Regular.ttf'}[w]), int(s))
import subprocess
PAL = json.loads(subprocess.check_output(['node', '-e', "const p=require('./js/palette.js');console.log(JSON.stringify(p))"], cwd=ROOT))
hx = lambda v: tuple(int(v[i:i + 2], 16) for i in (1, 3, 5))
RED, INK, WHITE = (153, 43, 42), (26, 26, 26), (255, 255, 255)
PINK, GREEN, BLUE, G5 = (190, 119, 119), (126, 123, 67), (47, 70, 84), (140, 140, 140)

T4 = Transformer.from_crs(4326, 25830, always_xy=True)
BE = json.load(open(os.path.join(ROOT, 'data/vec/base_edge.json')))['features']
base = Polygon([T4.transform(*c) for c in [f for f in BE if f['properties'].get('k') == 'base'][0]['geometry']['coordinates'][0]])
towns = [(f['properties']['nm'], Point(T4.transform(*f['geometry']['coordinates']))) for f in BE if f['properties'].get('k') == 'town']
SM = json.load(open(os.path.join(ROOT, 'data/vec/south_metro.json')))['features']
track = [LineString([T4.transform(*c) for c in f['geometry']['coordinates']]) for f in SM if f['properties'].get('k') == 'track'][0]
river = []
for n in ('frame_NW', 'frame_W', 'frame_S'):
    for w in json.load(open(os.path.join(ROOT, 'data/ex22/%s.json' % n)))['water']:
        if w.get('nm') == 'Río Dílar':
            for r in w['r']:
                if len(r[0]) > 1: river.append(LineString(r[0]))
river = unary_union(river)

# the owner's sketch, registered: image (u, v) → UTM (NW corner of the base ↔ (603, 170), S tip ↔ (1072, 612), 4.96 m/px)
g = lambda u, v: (441488 + (u - 603) * 4.96, 4110347 - (v - 170) * 4.96)
snap = lambda p: nearest_points(base.exterior, Point(p))[0]
b_top, b_bot = snap(g(958, 80)), snap(g(918, 490))
newb = LineString([b_top, b_bot])
parts = [q for q in split(base, LineString([(b_top.x + (b_top.x - b_bot.x) * 0.05, b_top.y + (b_top.y - b_bot.y) * 0.05),
                                             (b_bot.x - (b_top.x - b_bot.x) * 0.05, b_bot.y - (b_top.y - b_bot.y) * 0.05)])).geoms]
opened = min(parts, key=lambda q: q.centroid.x)                     # the west part
kept = base.difference(opened)
nw = Point(min(base.exterior.coords, key=lambda c: c[0] - c[1]))
s_tip = Point(min(base.exterior.coords, key=lambda c: c[1]))
# the river park: along the river from the NW corner to the S tip, between the fence and the river (+ 25 m beyond it)
sw = LineString([c for c in base.exterior.coords if c[0] - c[1] < 0 or True])
corr = unary_union([base.exterior.buffer(70)]).difference(base).intersection(box(nw.x - 200, s_tip.y - 100, s_tip.x + 150, nw.y + 40))
corr = corr.intersection(Polygon([(nw.x - 300, nw.y + 30), (nw.x + 300, nw.y + 30), (s_tip.x + 250, s_tip.y - 50), (s_tip.x - 300, s_tip.y - 200), (nw.x - 300, nw.y - 600)]))
park = unary_union([corr, river.buffer(25).intersection(box(nw.x - 200, s_tip.y - 100, s_tip.x + 150, nw.y + 40))])
north_train = LineString([g(480, 188), g(600, 160), g(860, 100), g(1015, 62)])
south_train = LineString([g(908, 462), g(960, 515), g(1020, 565), g(1075, 612), g(1040, 670), g(1000, 725)])
shelters = box(*g(860, 345), *g(965, 242)) if False else Polygon([g(860, 242), g(965, 242), g(965, 345), g(860, 345)])

# ---- the sheet: A3 landscape 420 × 297 mm at 300 dpi, map 1:10,000
DPI = 300; MM = DPI / 25.4; SW_, SH_ = int(420 * MM), int(297 * MM)
SCALE = 10000; mpp = SCALE / 1000 / MM                                 # metres per pixel
mx0, my0 = int(12 * MM), int(12 * MM); MW, MH = int(273 * MM), int(273 * MM)
cx, cy = 442480, 4109640
X0, X1 = cx - MW * mpp / 2, cx + MW * mpp / 2; Y0, Y1 = cy - MH * mpp / 2, cy + MH * mpp / 2
P = lambda x, y: (mx0 + (x - X0) / mpp, my0 + (Y1 - y) / mpp)
sheet = Image.new('RGB', (SW_, SH_), WHITE)
ph = Image.open(PNOA).convert('L')                                     # 441000, 4107300 … 1.5 m/px
px0, py0 = (X0 - 441000) / 1.5, (4111750 - Y1) / 1.5
crop = ph.crop((int(px0), int(py0), int(px0 + MW * mpp / 1.5), int(py0 + MH * mpp / 1.5))).resize((MW, MH), Image.LANCZOS)
crop = ImageEnhance.Contrast(crop).enhance(0.75)
crop = Image.blend(crop.convert('RGB'), Image.new('RGB', crop.size, WHITE), 0.55)
sheet.paste(crop, (mx0, my0))
d = ImageDraw.Draw(sheet, 'RGBA')
lw = lambda mm: max(1, int(round(mm * MM)))
def poly(gm, fill=None, outline=None, w=0.4):
    for q in (gm.geoms if hasattr(gm, 'geoms') else [gm]):
        if q.geom_type == 'Polygon' and not q.is_empty: d.polygon([P(*c) for c in q.exterior.coords], fill=fill, outline=outline, width=lw(w) if outline else 0)
def line(gm, col, w, dash=None, dot=False):
    for l in (gm.geoms if hasattr(gm, 'geoms') else [gm]):
        if l.geom_type != 'LineString': continue
        if dot:
            for t in np.arange(0, l.length, dot):
                p = l.interpolate(t); x, y = P(p.x, p.y); r = w * MM / 2; d.ellipse([x - r, y - r, x + r, y + r], fill=col)
        elif dash:
            on, off = dash; t = 0.0
            while t < l.length:
                a, b = l.interpolate(t), l.interpolate(min(l.length, t + on)); d.line([P(a.x, a.y), P(b.x, b.y)], fill=col, width=lw(w)); t += on + off
        else: d.line([P(*c) for c in l.coords], fill=col, width=lw(w), joint='curve')
poly(park, fill=GREEN + (95,))
poly(kept, fill=(60, 60, 60, 40))
poly(opened, fill=PINK + (40,))
line(opened.exterior, PINK, 0.9)
line(base.exterior.difference(opened.buffer(1)), INK, 0.35)
line(newb, RED, 1.2, dash=(55, 35))
line(north_train, BLUE, 1.3, dot=28)
line(south_train, BLUE, 1.3, dot=28)
poly(shelters, outline=INK + (255,), w=0.4)
# labels on the map
def lab(x, y, t, size, col=INK, w='b', anchor='mm'):
    d.text(P(x, y), t, font=fnt(w, size), fill=col, anchor=anchor, stroke_width=5, stroke_fill=WHITE)
c = opened.representative_point(); A = opened.area
lab(c.x - 120, c.y + 120, 'OPEN TO CIVIL PLANNING', 40, PINK)
lab(c.x - 120, c.y + 40, f"{round(A, -3):,.0f} m²", 34, PINK, 'r')
k = kept.intersection(box(X0 + 200, Y0 + 200, X1 - 300, Y1 - 300)).centroid; lab(k.x, k.y - 300, 'ARMILLA AIR BASE · stays', 34, INK)
m = newb.interpolate(0.35, normalized=True); lab(m.x + 40, m.y, 'NEW BOUNDARY', 30, RED, anchor='lm')
pk = park.representative_point(); pp = LineString([nw, s_tip]).interpolate(0.55, normalized=True)
lab(pp.x - 230, pp.y - 130, 'RIVER PARK', 32, GREEN); lab(pp.x - 230, pp.y - 200, 'Río Dílar', 26, BLUE, 'r')
sh = shelters.centroid; lab(sh.x - 330, sh.y + 40, 'shelters (to move east)', 24, INK, 'r')
for nm, p in towns:
    if X0 + 150 < p.x < X1 - 150 and Y0 + 100 < p.y < Y1 - 100: lab(p.x, p.y, nm.upper(), 34, INK)
lab(*g(560, 230), 'LAS GABIAS (Los Llanos)', 26, INK, 'r')
# everything outside the map frame back to paper
for r in [(0, 0, SW_, my0), (0, 0, mx0, SH_), (0, my0 + MH, SW_, SH_), (mx0 + MW, 0, SW_, SH_)]: d.rectangle(r, fill=WHITE)
# frame, ticks every 500 m (UTM 30N)
d.rectangle([mx0, my0, mx0 + MW, my0 + MH], outline=INK, width=lw(0.35))
for x in range(int(X0 // 500 + 1) * 500, int(X1), 500):
    X, _ = P(x, Y1); d.line([(X, my0), (X, my0 + lw(2))], fill=INK, width=lw(0.25)); d.line([(X, my0 + MH), (X, my0 + MH - lw(2))], fill=INK, width=lw(0.25))
for y in range(int(Y0 // 500 + 1) * 500, int(Y1), 500):
    _, Y = P(X0, y); d.line([(mx0, Y), (mx0 + lw(2), Y)], fill=INK, width=lw(0.25)); d.line([(mx0 + MW, Y), (mx0 + MW - lw(2), Y)], fill=INK, width=lw(0.25))
# side panel
RX = mx0 + MW + int(12 * MM); y = my0 + int(8 * MM)
d.text((RX, y), 'THE OPEN TRIANGLE', font=fnt('b', 64), fill=RED, anchor='ls'); y += int(10 * MM)
d.text((RX, y), 'Base map for the programme', font=fnt('r', 38), fill=INK, anchor='ls'); y += int(14 * MM)
def key(kind, t):
    global y
    if kind == 'tri': d.rectangle([RX, y - 40, RX + 90, y], fill=PINK + (70,), outline=PINK, width=lw(0.9))
    elif kind == 'red': [d.line([(RX + i * 34, y - 20), (RX + i * 34 + 22, y - 20)], fill=RED, width=lw(1.2)) for i in range(3)]
    elif kind == 'park': d.rectangle([RX, y - 40, RX + 90, y], fill=GREEN + (110,))
    elif kind == 'train': [d.ellipse([RX + i * 24, y - 28, RX + i * 24 + 15, y - 13], fill=BLUE) for i in range(4)]
    elif kind == 'base': d.rectangle([RX, y - 40, RX + 90, y], fill=(60, 60, 60, 60), outline=INK, width=lw(0.35))
    d.text((RX + 120, y - 6), t, font=fnt('r', 34), fill=INK, anchor='ls'); y += int(9 * MM)
key('tri', 'open to civil planning'); key('red', 'new base boundary'); key('park', 'river park'); key('train', 'train'); key('base', 'base · stays')
y += int(6 * MM)
for t in [f'Open area: {round(A, -3):,.0f} m²', f'Base today: {round(base.area, -3):,.0f} m²',
          f'New boundary: {round(newb.length, -1):,.0f} m', 'Scale 1:10,000 on A3']:
    d.text((RX, y), t, font=fnt('r', 34), fill=INK, anchor='ls'); y += int(7 * MM)
# scale bar + north
y += int(8 * MM); seg = 250 / mpp
for i in range(4):
    d.rectangle([RX + i * seg, y - 18, RX + (i + 1) * seg, y], fill=INK if i % 2 == 0 else WHITE, outline=INK, width=2)
for i, t in enumerate(['0', '250', '500', '750', '1000 m']): d.text((RX + i * seg, y + 40), t, font=fnt('r', 28), fill=INK, anchor='ms')
nx, ny = SW_ - int(22 * MM), y - int(4 * MM)
d.polygon([(nx, ny - 110), (nx - 34, ny), (nx, ny - 26), (nx + 34, ny)], fill=INK); d.text((nx, ny - 130), 'N', font=fnt('b', 40), fill=INK, anchor='ms')
y = SH_ - int(26 * MM)
for t in ['Lines of the new boundary, park and train: the owner\'s sketch,', 'registered on the base fence (± 50–80 m), not surveyed.',
          'Fence: OpenStreetMap · Photo: PNOA, IGN (CC BY 4.0);', 'the IGN blurs the military area in the photo.', 'UTM 30N (EPSG:25830), ticks every 500 m.']:
    d.text((RX, y), t, font=fnt('r', 26), fill=G5, anchor='ls'); y += int(4.6 * MM)
sheet.save(os.path.join(OUTD, 'open_triangle_base_A3.png'), dpi=(DPI, DPI))
sheet.save(os.path.join(OUTD, 'open_triangle_base_A3.pdf'), resolution=DPI)
print('open area %.0f m² · base %.0f m² · new boundary %.0f m · map %.0f–%.0f, %.0f–%.0f' % (A, base.area, newb.length, X0, X1, Y0, Y1))
