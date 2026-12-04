"""Exercise 2.2 · what the two physical models will look like (owner, 4 Dec 2026: "make a visualisation of how the model will look").
A mock-up, not a design drawing:
  left   the BIG model, 1:10,000 — the air base and the five towns 3D-printed (white; buildings shown ≥ 1 mm high, i.e. ×3), with
         three clear acrylic layers above it on posts: 1 a park over the south of the base, 2 the metro ring and the cross line with
         their stations, 3 new buildings at the stations (all proposals, schematic, ours).
  right  the SMALL model, 1:2,500 — the west corner 3D-printed, with one clear panel standing at its south edge carrying an
         eye-level drawing that sits on the model when seen from the marked eye point (here: the new blocks drawn as red lines).
Usage: python3 tools/ex22_pages/model_mockup.py <A1F.json> data/ex22/frame_NW.json <net.json from five_towns_metro GEOM_OUT> <out.png>
Not part of the site or of the tests."""
import os, sys, json, math, random
import numpy as np
from PIL import Image, ImageDraw
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from pyproj import Transformer
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import west_design as wd, axo
from axo import Axo, fnt, mix, polys, lines, PAPER, RED, RDK, ROSE, BLUSH, INK, DARK, WHITE, G1, G2, G3, G4, G5, G6, LAWN, LAWN_D, OLIVE_M, BLUE_D
A1F, FRAME, NET, OUT = sys.argv[1:5]
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
T = Transformer.from_crs(4326, 25830, always_xy=True)
W, H = 3840, 2160
sheet = Image.new('RGB', (W, H), (238, 236, 232)); sd = ImageDraw.Draw(sheet, 'RGBA')
rng = random.Random(3)

# ================================================================ BIG model
BE = json.load(open(os.path.join(ROOT, 'data/vec/base_edge.json')))['features']
base = [Polygon([T.transform(*c) for c in f['geometry']['coordinates'][0]]) for f in BE if f['properties'].get('k') == 'base'][0]
towns = {f['properties']['nm']: Point(T.transform(*f['geometry']['coordinates'])) for f in BE if f['properties'].get('k') == 'town'}
net = json.load(open(NET))
REG = base.buffer(2100).envelope
x0, y0, x1, y1 = REG.bounds
BW, BH = 2500, 1880
ax = Axo(BW, BH, REG, az=30, el=34, box_px=(470, 520, BW - 60, BH - 120), ss=2, zfit=1900, bg=(238, 236, 232))
SLAB = 300.0                                                       # 3 cm at 1:10,000
# the printed base: a white block
ax.solid(REG, -SLAB, 0, 'ex', detail=False, cast=False)
ax.flush(0.0)
ax.fill(REG, (250, 249, 246))
ax.fill(base, (232, 230, 224), (150, 150, 145), 1.0)
A = json.load(open(A1F))
bl = []
for b in A['buildings']:
    for poly_ in b['r']:
        try: g = Polygon(poly_[0])
        except Exception: continue
        if g.is_valid and g.area > 60 and REG.contains(g.centroid): bl.append((g, b.get('lv') or 1))
for g, lv in bl: ax.solid(g.simplify(1.5), 0, max(10.0, lv * 3.0 * 3), 'ex', detail=False, cast=False)
ax.flush(0.0)
# layers on posts
ZL = [600.0, 1200.0, 1800.0]                                       # 6, 12, 18 cm above the base
corners = list(REG.exterior.coords)[:4]
def sheet_layer(z, alpha=75):
    ax.fill(REG, (215, 232, 240), (110, 140, 155), 2.4, z=z, alpha=alpha)
for (cx, cy) in corners:                                           # posts (drawn behind the sheets: thin)
    pass
# layer 1 · park over the south of the base
park = base.intersection(box(x0, y0, x1, base.centroid.y - 150)).buffer(-40)
sheet_layer(ZL[0]); ax.fill(park, (176, 190, 128), (110, 125, 70), 1.2, z=ZL[0], alpha=215)
pts = []
for q in polys(park):
    bx0, by0, bx1, by1 = q.bounds
    for _ in range(700):
        p = Point(rng.uniform(bx0, bx1), rng.uniform(by0, by1))
        if q.buffer(-30).contains(p): pts.append(p)
for p in pts[:260]: ax.d.ellipse([*(np.array(ax.P(p.x, p.y, ZL[0])) - 5), *(np.array(ax.P(p.x, p.y, ZL[0])) + 5)], fill=(110, 128, 68, 230))
# layer 2 · the metro
sheet_layer(ZL[1])
ax.stroke(LineString(net['metro']), RDK, 3.2, ZL[1])
for l in net['L1']:
    if len(l) > 1: ax.stroke(LineString(l), INK, 3.0, ZL[1])
for l in net['ring']: ax.stroke(LineString(l), RED, 4.0, ZL[1])
ax.stroke(LineString(net['cross']), RED, 4.0, ZL[1], (40, 25))
for x, y in net['stations'] + net['exist']:
    X, Y = ax.P(x, y, ZL[1]); r = 9 * ax.ss; ax.d.ellipse([X - r, Y - r, X + r, Y + r], fill=WHITE, outline=RED + (255,), width=3 * ax.ss)
for x, y in net['stations'] + net['exist']:
    q = Point(x, y).buffer(500); ax.fill(q, BLUSH, None, 1, z=ZL[1], alpha=60)
# layer 3 · new buildings at the stations (schematic blocks)
sheet_layer(ZL[2])
blocks = []
for i, (x, y) in enumerate(net['stations'] + [net['mid']]):
    for k in range(5):
        a = rng.uniform(0, 2 * math.pi); r = rng.uniform(80, 300); c = (x + r * math.cos(a), y + r * math.sin(a))
        g = box(c[0] - 35, c[1] - 22, c[0] + 35, c[1] + 22)
        if not any(g.intersects(o) for o, _ in blocks): blocks.append((g, rng.choice([60, 90, 120, 150])))
for g, h in blocks: ax.solid(g, ZL[2], ZL[2] + h, 'home', detail=False, cast=False)
ax.flush(0.0)
# posts at the four corners, from the base to the top sheet
for (cx, cy) in corners:
    a, b = ax.P(cx, cy, -SLAB * 0.2), ax.P(cx, cy, ZL[2] + 60)
    ax.d.line([a, b], fill=(120, 120, 118, 255), width=4 * ax.ss); ax.d.ellipse([b[0] - 7 * ax.ss, b[1] - 7 * ax.ss, b[0] + 7 * ax.ss, b[1] + 7 * ax.ss], fill=(120, 120, 118, 255))
big = ax.finish(); bd = ax.df
for nm, p in towns.items():
    X, Y = ax.Pf(p.x, p.y, 15); bd.text((X, Y), nm.upper(), font=fnt('b', 22), fill=INK, anchor='mm', stroke_width=4, stroke_fill=WHITE)
def tagL(z, t1, t2, col):
    X, Y = ax.Pf(x0, y1 - (y1 - y0) * 0.1, z); X += 0; bd.line([(X, Y), (X - 40, Y)], fill=col, width=3)
    bd.text((X - 50, Y - 4), t1, font=fnt('b', 30), fill=col, anchor='rs'); bd.text((X - 50, Y + 30), t2, font=fnt('r', 22), fill=G6, anchor='rs')
tagL(ZL[2], '3 · NEW BUILDINGS', 'blocks at the stations', RED)
tagL(ZL[1], '2 · METRO RING + CROSS LINE', 'stations · 500 m walks', RED)
tagL(ZL[0], '1 · PARK OVER THE SOUTH', 'green layer', OLIVE_M)
tagL(-150, 'BASE · TODAY', '3D-printed, white', INK)
sheet.paste(big, (20, 140))

# ================================================================ SMALL model
D = wd.load(FRAME); G = wd.design(D)
FR = D['FR']; fx0, fy0, fx1, fy1 = FR.bounds
SW, SH_ = 1250, 1880
ax2 = Axo(SW, SH_, FR, az=30, el=30, box_px=(40, 420, SW - 40, SH_ - 120), ss=2, zfit=380, bg=(238, 236, 232))
SL2 = 75.0                                                         # 3 cm at 1:2,500
ax2.solid(FR, -SL2, 0, 'ex', detail=False, cast=False); ax2.flush(0.0)
ax2.fill(FR, (250, 249, 246)); ax2.fill(D['base'].intersection(FR), (232, 230, 224))
for p in [G['station_sq'], G['school_plot'], G['quarter']] + list(G['lots']): ax2.fill(p, (240, 222, 218))
for g, b in D['blds']: ax2.solid(g, 0, (b.get('lv') or 1) * 3.0 * 1.5, 'ex', detail=False, cast=True)
fen = D['fence'].intersection(FR)
for l in lines(fen): ax2.stroke(l, INK, 1.4, 4)
ax2.flush(0.18)
# the drawing on the panel: the new blocks of the corner as red lines (seen from the eye point they sit on the model)
for b in G['corner_blocks'][:60]:
    q = b['g'].minimum_rotated_rectangle; h = b['fl'] * 3.0 * 1.5
    cs = list(q.exterior.coords)
    for a_, b_ in zip(cs, cs[1:]):
        ax2.d.line([ax2.P(*a_, h), ax2.P(*b_, h)], fill=RED + (230,), width=2 * ax2.ss)
        ax2.d.line([ax2.P(*a_, 0), ax2.P(*a_, h)], fill=RED + (200,), width=2 * ax2.ss)
# the clear panel standing on the south edge
PH = 420.0
pan = [ax2.P(fx0, fy0, 0), ax2.P(fx1, fy0, 0), ax2.P(fx1, fy0, PH), ax2.P(fx0, fy0, PH)]
ax2.d.polygon(pan, fill=(215, 232, 238, 70), outline=(120, 150, 165, 255), width=3 * ax2.ss)
ax2.d.polygon([ax2.P(fx0, fy0 - 25, 0), ax2.P(fx1, fy0 - 25, 0), ax2.P(fx1, fy0 - 25, 18), ax2.P(fx0, fy0 - 25, 18)], fill=(200, 185, 160, 255))   # the slot strip
small = ax2.finish(); s2 = ax2.df
X, Y = ax2.Pf(fx0 + (fx1 - fx0) * 0.25, fy0, PH)
s2.text((X, Y - 14), 'CLEAR PANEL · EYE-LEVEL DRAWING', font=fnt('b', 26), fill=BLUE_D, anchor='ls')
X, Y = ax2.Pf(fx0 + (fx1 - fx0) * 0.5, fy0 - 400, 30)
s2.ellipse([X - 16, Y - 16, X + 16, Y + 16], fill=INK); s2.text((X - 26, Y + 8), 'EYE POINT · look from here', font=fnt('b', 24), fill=INK, anchor='rm')
c = G['quarter'].centroid; X, Y = ax2.Pf(c.x, c.y, 60); s2.text((X, Y - 120), 'the drawing sits on the base corner', font=fnt('r', 24), fill=RED, anchor='mm', stroke_width=4, stroke_fill=WHITE)
sheet.paste(small, (W - SW - 40, 140))

# ================================================================ sheet
sd = ImageDraw.Draw(sheet, 'RGBA')
sd.text((70, 110), 'TWO MODELS', font=fnt('b', 92), fill=RED, anchor='ls')
sd.text((74, 166), 'Mock-up · left: the whole base and the five towns, layers above · right: the west corner, a panel at the side', font=fnt('r', 32), fill=G6, anchor='ls')
sd.text((80, 300), 'BIG MODEL · 1:10,000 · ≈ 70 × 60 cm', font=fnt('b', 36), fill=INK, anchor='ls')
sd.text((80, 344), 'clear acrylic layers slide in from the side, ≈ 6 cm apart', font=fnt('r', 26), fill=G6, anchor='ls')
sd.text((W - SW, 300), 'SMALL MODEL · 1:2,500 · ≈ 60 × 64 cm', font=fnt('b', 36), fill=INK, anchor='ls')
sd.text((W - SW, 344), 'one panel per group slides into the slot', font=fnt('r', 26), fill=G6, anchor='ls')
sd.text((70, H - 30), 'Mock-up, schematic, ours · base and buildings: OSM / Catastro · metro: OSM + our proposal · building heights on the big model drawn ×3 (as printed, ≥ 1 mm) · proposals on the layers schematic',
        font=fnt('r', 22), fill=G5, anchor='ls')
sheet.save(OUT, optimize=True); print('written', OUT, len(bl), 'buildings')
