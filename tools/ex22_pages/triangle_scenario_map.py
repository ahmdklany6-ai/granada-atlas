"""Exercise 2.2 · the scenario map for the midterm talk (owner, 4 Dec 2026): the base stays on most of its land; its north-west corner
(the triangle, G['quarter'] of west_design.py) opens to civil planning; a red dashed line is the proposed new edge of the base; a green
line is the park along the Dílar, open to the five towns around. Plan view, north up.
Usage: python3 tools/ex22_pages/triangle_scenario_map.py <A1F.json> data/ex22/frame_NW.json <out.png>   env FONT_DIR
Not part of the site or of the tests."""
import os, sys, json, math
from PIL import Image, ImageDraw
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, linemerge
from pyproj import Transformer
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import west_design as wd
from axo import fnt, mix, polys, lines, RED, RDK, ROSE, BLUSH, INK, WHITE, G1, G2, G3, G4, G5, G6, OLIVE_M, WATER, BLUE_D
A1F, FRAME, OUT = sys.argv[1:4]
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
T4 = Transformer.from_crs(4326, 25830, always_xy=True)
BE = json.load(open(os.path.join(ROOT, 'data/vec/base_edge.json')))['features']
base = [Polygon([T4.transform(*c) for c in f['geometry']['coordinates'][0]]) for f in BE if f['properties'].get('k') == 'base'][0]
towns = [(f['properties']['nm'], Point(T4.transform(*f['geometry']['coordinates']))) for f in BE if f['properties'].get('k') == 'town']
D = wd.load(FRAME); G = wd.design(D)
# the owner's sketch on the PNOA photo (4 Dec 2026), read off it: base NW corner (600, 170) px and south tip (1075, 622) px of the
# photo give an axis-aligned fit (4.85 m/px east, 4.89 m/px north); the lines below are the sketch's, so their position is approximate
U = lambda u, v: (441478.7 + (u - 600) * 4.848, 4110336.2 - (v - 170) * 4.894)
EDGE = LineString([U(958, 60), U(918, 505)])                               # the new edge of the base (red dashes)
_far = LineString([U(-2000, 60), U(-2000, 505)])
TRI = base.intersection(Polygon(list(EDGE.coords) + list(_far.coords)[::-1]))      # the base west of the new edge: opens
TRI = max(polys(TRI), key=lambda q: q.area)
MOVE = box(*U(860, 345), *U(965, 242))                                     # the black box: what moves east
TRAIN = [LineString([U(*p) for p in ((480, 187), (600, 160), (780, 115), (940, 80), (1015, 62))]),
         LineString([U(*p) for p in ((945, 80), (915, 465))]),
         LineString([U(*p) for p in ((915, 465), (960, 508), (1040, 575), (1075, 612), (1050, 652), (1000, 728))])]
X0, Y0, X1, Y1 = unary_union([base] + [p.buffer(450) for _, p in towns]).bounds
W, H, SS = 3840, 2716, 2; MX, MT, MB = 80, 330, 120
s = min((W - 2 * MX) / (X1 - X0), (H - MT - MB) / (Y1 - Y0)); ox = MX + ((W - 2 * MX) - (X1 - X0) * s) / 2; oy = MT
P = lambda x, y: ((ox + (x - X0) * s) * SS, (oy + (Y1 - y) * s) * SS)
FR = box(X0, Y0, X1, Y1)
big = Image.new('RGB', (W * SS, H * SS), WHITE); d = ImageDraw.Draw(big, 'RGBA')
def fill(g, col, out=None, w=1):
    for q in polys(g.intersection(FR)):
        d.polygon([P(*c) for c in q.exterior.coords], fill=col, outline=out, width=w * SS)
        for h in q.interiors: d.polygon([P(*c) for c in h.coords], fill=WHITE)
def stroke(g, col, w, dash=None):
    for l in lines(g.intersection(FR)):
        if not dash: d.line([P(*c) for c in l.coords], fill=col, width=int(w * SS), joint='curve'); continue
        t = 0.0
        while t < l.length:
            a = [l.interpolate(u) for u in (t, min(l.length, t + dash[0]))]; d.line([P(a[0].x, a[0].y), P(a[1].x, a[1].y)], fill=col, width=int(w * SS)); t += sum(dash)
A = json.load(open(A1F))
WID = {'motorway': 28, 'trunk': 22, 'primary': 16, 'secondary': 13, 'tertiary': 11}
fill(base, G1)
for b in A['buildings']:
    for p in b['r']:
        try: g = Polygon(p[0])
        except Exception: continue
        if g.area > 30 and FR.intersects(g): fill(g, G3)
for st in A['streets']:
    if st.get('hw') in WID:
        for l in st['r']:
            if len(l) > 1: stroke(LineString(l), G4, max(2, WID[st['hw']] * s * 0.6))
river = unary_union([LineString(l) for w in A['water'] if w.get('ww') == 'river' for l in w['r'] if len(l) > 1]).intersection(FR)
for w in A['water']:
    if w.get('ww') in ('river', 'stream'):
        for l in w['r']:
            if len(l) > 1: stroke(LineString(l), WATER, 7 if w['ww'] == 'river' else 3)
fill(TRI, ROSE + (235,))
newedge = EDGE.intersection(base)
stroke(base.exterior, INK, 3)
for q in polys(MOVE): d.polygon([P(*c) for c in q.exterior.coords], outline=INK, width=4 * SS)
stroke(newedge, WHITE, 11); stroke(newedge, RED, 7, (28, 18))
# the river park: the Dílar from where it leaves the towns' edge to past the triangle (within 1.6 km of the base), drawn beside it
park = river.intersection(base.buffer(1600))
park = max(lines(linemerge(park) if park.geom_type == 'MultiLineString' else park), key=lambda l: l.length)
stroke(park, (126, 150, 80, 110), 44); stroke(park, (96, 128, 52), 12)
for l in TRAIN:
    for t in range(0, int(l.length), 34):
        q = l.interpolate(t); x, y = P(q.x, q.y); r = 7 * SS; d.ellipse([x - r, y - r, x + r, y + r], fill=BLUE_D)
img = big.resize((W, H), Image.LANCZOS); d = ImageDraw.Draw(img, 'RGBA'); Pf = lambda x, y: (ox + (x - X0) * s, oy + (Y1 - y) * s)
for nm, p in towns:
    x, y = Pf(p.x, p.y); d.text((x, y), nm.upper(), font=fnt('b', 42), fill=INK, anchor='mm', stroke_width=7, stroke_fill=WHITE)
c = base.difference(TRI).difference(MOVE.buffer(150)).representative_point(); x, y = Pf(c.x + 150, c.y - 500); d.text((x, y), 'ARMILLA AIR BASE', font=fnt('b', 46), fill=G6, anchor='mm')
d.text((x, y + 56), 'stays in use', font=fnt('r', 34), fill=G6, anchor='mm')
c = TRI.representative_point(); x, y = Pf(c.x, c.y); c = TRI.centroid; x, y = Pf(c.x - 250, c.y + 150); d.text((x, y), '≈ %s m²' % f"{round(TRI.area, -4):,.0f}", font=fnt('b', 40), fill=RDK, anchor='mm', stroke_width=5, stroke_fill=WHITE)
c = MOVE.centroid; x, y = Pf(c.x, c.y); d.line([(x + 60, y + 50), (x + 190, y + 50)], fill=INK, width=6); d.polygon([(x + 205, y + 50), (x + 180, y + 36), (x + 180, y + 64)], fill=INK)
d.text((80, 140), 'THE BASE STAYS — ITS WEST OPENS', font=fnt('b', 96), fill=RED, anchor='ls')
d.text((82, 205), 'Armilla air base, south of Granada · scenario for the studio', font=fnt('r', 38), fill=G6, anchor='ls')
kx, ky = W - 1060, 70
for kind, t in (('tri', 'opens to civil planning'), ('edge', 'proposed new edge of the base'), ('train', 'train (proposed)'), ('park', 'river park, open to the five towns'), ('move', 'military buildings, move east'), ('base', 'base, stays in use')):
    if kind == 'tri': d.rectangle([kx, ky, kx + 60, ky + 34], fill=ROSE)
    elif kind == 'edge':
        for i in range(3): d.line([(kx + i * 24, ky + 17), (kx + i * 24 + 14, ky + 17)], fill=RED, width=7)
    elif kind == 'train':
        for i in range(4): d.ellipse([kx + i * 17, ky + 10, kx + i * 17 + 14, ky + 24], fill=BLUE_D)
    elif kind == 'move': d.rectangle([kx, ky, kx + 60, ky + 34], outline=INK, width=4)
    elif kind == 'park': d.line([(kx, ky + 17), (kx + 60, ky + 17)], fill=(96, 128, 52), width=12)
    else: d.rectangle([kx, ky, kx + 60, ky + 34], fill=G1, outline=INK, width=3)
    d.text((kx + 84, ky + 17), t, font=fnt('r', 34), fill=INK, anchor='lm'); ky += 58
# scale bar and north
L = 1000 * s; bx, by = 80, H - 60
d.rectangle([bx, by - 14, bx + L / 2, by], fill=INK); d.rectangle([bx + L / 2, by - 14, bx + L, by], outline=INK, width=3)
for t, xx in (('0', bx), ('500', bx + L / 2), ('1,000 m', bx + L)): d.text((xx, by - 24), t, font=fnt('r', 28), fill=INK, anchor='ms')
nx, ny = bx + L + 120, by - 40; d.polygon([(nx, ny - 50), (nx - 18, ny), (nx + 18, ny)], fill=INK); d.text((nx, ny + 30), 'N', font=fnt('b', 30), fill=INK, anchor='mm')
d.text((W - 80, H - 46), 'Base outline, buildings, roads, river: OpenStreetMap · triangle, new edge, train, park: our sketch, positions approximate', font=fnt('r', 26), fill=G5, anchor='rs')
img.save(OUT, optimize=True); print('written', OUT, round(TRI.area), 'm2 · park line %.0f m' % park.length)
