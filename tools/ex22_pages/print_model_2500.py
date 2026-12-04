"""Exercise 2.2 · the SMALL physical model at 1:2,500, 3D-printable (owner, 4 Dec 2026: "give me a 3D model to print, the 1:2500 model,
with a place for the perspective panel — see how wide it is — a channel it slides into; details: streets, fields, roads, trees").
State drawn: "business as usual 2040" (every empty plot built as the plan in force allows; west_plan.py full, BASELINE=1, DUMP_SOLIDS)
or today (no EXTRA). Levels, in mm above the print bed:
  0 … BASE         the block
  BASE - 0.6       streets and roads (sunk), river (sunk 1.0)
  BASE             blocks of land
  BASE + 0.25      farm furrows (fields), parks raised 0.3 with paths left flat
  buildings        Catastro floors × 3 m (true scale) + the projected houses; trees: 1.8 mm discs on 1.2 mm stems… printed as
                   small octagonal columns (crown Ø 2 mm, 2.4 mm high) — schematic, in parks and along main roads
  SLOT             a channel for the engraved panel: PANEL_T + 0.4 mm wide, SLOT_D deep, PANEL_W + 4 mm long, across the open land
                   south of the base corner (the line used by panel_engrave.py)
Writes the whole model and TILES × TILES tiles (default 3 → ≈ 200 × 213 mm each).
Usage: python3 tools/ex22_pages/print_model_2500.py data/ex22/frame_NW.json <out dir> [extra_solids.json]
  env PANEL_T (3.0) PANEL_Y (4110060) PANEL_X0 (441280) PANEL_X1 (442030) SLOT_D (3.0) BASE (6.0) TILES (3)
Not part of the site or of the tests."""
import os, sys, math, struct, json, random
import numpy as np
import shapely
import shapely.affinity
from shapely.geometry import Polygon, box, LineString, Point
from shapely.ops import unary_union
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import west_design as wd

FRAME, OUTD = sys.argv[1:3]; EXTRA = sys.argv[3] if len(sys.argv) > 3 else None
SCALE = 2500.0; k = 1000.0 / SCALE
BASE = float(os.environ.get('BASE', 6.0)); PANEL_T = float(os.environ.get('PANEL_T', 3.0)); SLOT_D = float(os.environ.get('SLOT_D', 3.0))
PY, PX0, PX1 = (float(os.environ.get(v, d)) for v, d in (('PANEL_Y', 4110060), ('PANEL_X0', 441280), ('PANEL_X1', 442030)))
TILES = int(os.environ.get('TILES', 3))
VEX = float(os.environ.get('VEXAG', 1.0))           # vertical exaggeration of buildings (same for old and new), e.g. 1.5
D = wd.load(FRAME); X0, Y0, X1, Y1 = D['FR'].bounds
if os.environ.get('SIZE_MM'):                       # owner, 4 Dec 2026: a 50 cm square model for a Bambu A1 (256 mm bed → 2 × 2 tiles)
    side = float(os.environ['SIZE_MM']) * SCALE / 1000.0; cxm, cym = float(os.environ.get('CX', (X0 + X1) / 2)), float(os.environ.get('CY', (Y0 + Y1) / 2))
    X0, Y0, X1, Y1 = cxm - side / 2, cym - side / 2, cxm + side / 2, cym + side / 2
W, H = (X1 - X0) * k, (Y1 - Y0) * k
M = lambda g: shapely.affinity.affine_transform(g, [k, 0, 0, k, -X0 * k, -Y0 * k])
def polys(g): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and not q.is_empty and q.area > 0.02]

def prism(q, z0, z1):
    out = []
    for t in shapely.constrained_delaunay_triangles(q).geoms:
        a, b, c = np.array(t.exterior.coords[:3])
        if (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) < 0: b, c = c, b
        out += [((a[0], a[1], z1), (b[0], b[1], z1), (c[0], c[1], z1)), ((a[0], a[1], z0), (c[0], c[1], z0), (b[0], b[1], z0))]
    for i, ring in enumerate([q.exterior] + list(q.interiors)):
        cs = list(ring.coords); ccw = ring.is_ccw if i == 0 else not ring.is_ccw
        for (ax_, ay_), (bx, by) in zip(cs, cs[1:]):
            if not ccw: (ax_, ay_), (bx, by) = (bx, by), (ax_, ay_)
            out += [((ax_, ay_, z0), (bx, by, z0), (bx, by, z1)), ((ax_, ay_, z0), (bx, by, z1), (ax_, ay_, z1))]
    return out

FRm = box(0, 0, W, H)
# ---- the panel channel
sx0, sy = (PX0 - X0) * k, (PY - Y0) * k; sx1 = (PX1 - X0) * k
SLOT = box(sx0 - 2, sy - (PANEL_T + 0.4) / 2, sx1 + 2, sy + (PANEL_T + 0.4) / 2)
KEEP_OUT = SLOT.buffer(1.0)
# ---- ground: streets, water sunk; land at BASE
WID = dict(wd.WID)
streets = unary_union([M(g.buffer(WID.get(s.get('hw'), 6) / 2, cap_style=2)) for g, s in D['streets'] if s.get('hw') not in ('footway', 'path', 'track', 'steps', 'cycleway')]).intersection(FRm)
paths = unary_union([M(g.buffer(1.6, cap_style=2)) for g, s in D['streets'] if s.get('hw') in ('footway', 'path', 'track', 'cycleway', 'steps')]).intersection(FRm)
water = unary_union([M(g.buffer({'river': 4.0, 'stream': 1.6}.get(w.get('ww'), 1.0), cap_style=2)) for g, w in D['water']]).intersection(FRm)
land = FRm.difference(streets).difference(water).difference(SLOT)
parks = unary_union([M(g) for g, nm in D['parks']]).intersection(land).difference(paths)
fields = unary_union([M(g) for g, lu in D['landuse'] if lu in ('farmland', 'orchard', 'meadow')]).intersection(land).difference(parks.buffer(0.5))
orchards = unary_union([M(g) for g, lu in D['landuse'] if lu == 'orchard']).intersection(land)

def build(clip):
    T = []
    cl = lambda g: g.intersection(clip)
    for q in polys(cl(FRm.difference(SLOT))): T += prism(q, 0, BASE - 1.0)                     # the block (under everything)
    for q in polys(cl(SLOT)): T += prism(q, 0, BASE - SLOT_D)                                  # the channel floor
    for q in polys(cl(water)): T += prism(q, BASE - 1.0, BASE - 1.0 + 0.001) if False else []
    for q in polys(cl(streets.difference(water).difference(SLOT))): T += prism(q, BASE - 1.0, BASE - 0.6)
    for q in polys(cl(land)): T += prism(q, BASE - 1.0, BASE)
    for q in polys(cl(parks)): T += prism(q, BASE - 0.01, BASE + 0.3)
    # furrows on the fields: ridges 0.5 mm wide every 2.4 mm (6 m), along each field's long side
    for f in polys(cl(fields)):
        if f.area < 20: continue
        ang = wd.main_angle(f); c = f.centroid; R = math.hypot(*np.subtract(f.bounds[2:], f.bounds[:2]))
        ux, uy = math.cos(ang), math.sin(ang)
        for t in np.arange(-R, R, 2.4):
            l = LineString([(c.x - uy * t - ux * R, c.y + ux * t - uy * R), (c.x - uy * t + ux * R, c.y + ux * t + uy * R)]).intersection(f.buffer(-0.6))
            for seg in (l.geoms if hasattr(l, 'geoms') else [l]):
                if seg.geom_type == 'LineString' and seg.length > 2:
                    for q in polys(seg.buffer(0.25, cap_style=2)): T += prism(q, BASE - 0.01, BASE + 0.25)
    # buildings (Catastro) and the projected houses
    for g, b in D['blds']:
        for q in polys(cl(M(g).buffer(0).simplify(0.1)).difference(KEEP_OUT)):
            if q.area > 0.3: T += prism(q, BASE - 0.01, BASE + max(0.8, (b.get('lv') or 1) * 3.0 * k * VEX))
    if EXTRA:
        for s in json.load(open(EXTRA)):
            for q in polys(cl(M(Polygon(s['r'])).buffer(0)).difference(KEEP_OUT)):
                if q.area > 0.3: T += prism(q, BASE - 0.01, BASE + s['z1'] * k * VEX)
    # trees: parks, orchards, and every 12 m along secondary / tertiary roads (schematic)
    for x, y in ([] if NO_TREES else TREES):
        if clip.contains(Point(x, y)):
            T += prism(Point(x, y).buffer(0.95, 3), BASE - 0.01, BASE + 2.4)
    # the base's fence (thin wall) and the metro (low ridge)
    for q in polys(cl(M(D['fence'].intersection(D['FR'])).buffer(0.3, cap_style=2)).difference(KEEP_OUT)): T += prism(q, BASE - 0.01, BASE + 1.0)
    for q in polys(cl(M(D['track'].intersection(D['FR'])).buffer(0.8, cap_style=2))): T += prism(q, BASE - 0.61, BASE + 0.4)
    return T

rg = random.Random(5); TREES = []
NO_TREES = os.environ.get('TREES', '0') != '1'          # owner, 4 Dec 2026: no trees
occupied = unary_union([M(g) for g, b in D['blds']])
for g in polys(parks) + polys(orchards):
    bx0, by0, bx1, by1 = g.bounds
    for _ in range(int(g.area / 9)):
        p = Point(rg.uniform(bx0, bx1), rg.uniform(by0, by1))
        if g.buffer(-1.2).contains(p) and not KEEP_OUT.contains(p) and all(math.hypot(p.x - a, p.y - b) > 2.6 for a, b in TREES[-60:]): TREES.append((p.x, p.y))
for g, s in D['streets']:
    if s.get('hw') in ('secondary', 'tertiary'):
        l = M(g)
        for side in (1, -1):
            try: off = l.parallel_offset(WID.get(s['hw'], 10) / 2 * k + 1.2, 'left' if side > 0 else 'right')
            except Exception: continue
            for seg in (off.geoms if hasattr(off, 'geoms') else [off]):
                for t in np.arange(2, seg.length, 4.8):
                    p = seg.interpolate(t)
                    if FRm.contains(p) and not occupied.buffer(0.6).contains(p) and not streets.contains(p) and not KEEP_OUT.contains(p): TREES.append((p.x, p.y))

def write_stl(path, T):
    with open(path, 'wb') as f:
        f.write(b'granada-atlas west corner 1:2500'.ljust(80, b' ')); f.write(struct.pack('<I', len(T)))
        for a, b, c in T:
            a, b, c = np.array(a), np.array(b), np.array(c); n = np.cross(b - a, c - a); l = np.linalg.norm(n) or 1
            f.write(struct.pack('<12fH', *(n / l), *a, *b, *c, 0))
    print('written', os.path.basename(path), len(T), 'triangles')

os.makedirs(OUTD, exist_ok=True)
tag = ('bau2040' if EXTRA else 'today') + ('_%dmm' % round(W) if os.environ.get('SIZE_MM') else '') + ('_h%.1fx' % VEX if VEX != 1 else '')
write_stl(os.path.join(OUTD, 'west_corner_1-2500_%s_%dx%dmm.stl' % (tag, round(W), round(H))), build(FRm))
for i in range(TILES):
    for j in range(TILES):
        write_stl(os.path.join(OUTD, '%s_tile_%s%d.stl' % (tag, 'ABCDE'[i], j + 1)), build(box(W * i / TILES, H * j / TILES, W * (i + 1) / TILES, H * (j + 1) / TILES)))
print('model %.0f x %.0f mm · block %.1f mm · channel %.1f mm wide, %.1f mm deep, %.0f mm long, its centre line %.1f mm from the south edge, from %.1f to %.1f mm from the west edge · %d trees'
      % (W, H, BASE, PANEL_T + 0.4, SLOT_D, sx1 - sx0 + 4, sy, sx0 - 2, sx1 + 2, len(TREES)))
