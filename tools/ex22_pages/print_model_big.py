"""Exercise 2.2 · the BIG physical model, 3D-printable: the Armilla air base and the five towns at 1:10,000 (owner, 4 Dec 2026:
"now make the big model"). Binary STL (mm) for a Bambu A1 (256 mm bed): a block, every OSM building (floors × 3 m, exaggerated
VEXAG times, at least MIN_H so it prints), main roads sunk, the Dílar and streams sunk, the base raised a little with its fence
as a wall, the metro extension as a ridge, and four holes at the corners for the posts that carry the acrylic layers.
Usage: python3 tools/ex22_pages/print_model_big.py <A1F.json> <out dir>   env VEXAG (3) TILES_X (3) TILES_Y (3) POST_D (6.4)
Not part of the site or of the tests."""
import os, sys, json, math, struct
import numpy as np
import shapely, shapely.affinity
from shapely.geometry import Polygon, LineString, box, Point
from shapely.ops import unary_union
from pyproj import Transformer
A1F, OUTD = sys.argv[1:3]
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
SCALE = 10000.0; k = 1000.0 / SCALE
VEX = float(os.environ.get('VEXAG', 3.0)); MIN_H = 0.8; BASE = 5.0; POST_D = float(os.environ.get('POST_D', 6.4))
TX, TY = int(os.environ.get('TILES_X', 3)), int(os.environ.get('TILES_Y', 3))
T4 = Transformer.from_crs(4326, 25830, always_xy=True)
BE = json.load(open(os.path.join(ROOT, 'data/vec/base_edge.json')))['features']
base = [Polygon([T4.transform(*c) for c in f['geometry']['coordinates'][0]]) for f in BE if f['properties'].get('k') == 'base'][0]
towns = [Point(T4.transform(*f['geometry']['coordinates'])) for f in BE if f['properties'].get('k') == 'town']
SM = json.load(open(os.path.join(ROOT, 'data/vec/south_metro.json')))['features']
metro = [LineString([T4.transform(*c) for c in f['geometry']['coordinates']]) for f in SM if f['properties'].get('k') == 'track'][0]
# the frame: the five town centres and the base, 700 m around
X0, Y0, X1, Y1 = unary_union([base] + [p.buffer(700) for p in towns]).bounds
W, H = (X1 - X0) * k, (Y1 - Y0) * k
M = lambda g: shapely.affinity.affine_transform(g, [k, 0, 0, k, -X0 * k, -Y0 * k])
FR = box(X0, Y0, X1, Y1); FRm = box(0, 0, W, H)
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
A = json.load(open(A1F))
WID = {'motorway': 28, 'trunk': 22, 'primary': 16, 'secondary': 13, 'tertiary': 11}
roads = unary_union([M(LineString(l).buffer(WID[s['hw']] / 2, cap_style=2)) for s in A['streets'] if s.get('hw') in WID for l in s['r'] if len(l) > 1 and FR.intersects(LineString(l))]).intersection(FRm)
water = unary_union([M(LineString(l).buffer({'river': 12, 'stream': 5}.get(w.get('ww'), 3), cap_style=2)) for w in A['water'] if w.get('ww') in ('river', 'stream') for l in w['r'] if len(l) > 1 and FR.intersects(LineString(l))]).intersection(FRm)
POSTS = [Point(x, y).buffer(POST_D / 2, 24) for x, y in ((12, 12), (W - 12, 12), (W - 12, H - 12), (12, H - 12))]
HOLES = unary_union(POSTS)
basem = M(base)
land = FRm.difference(roads).difference(water).difference(HOLES)
blds = []
for b in A['buildings']:
    for p in b['r']:
        try: g = Polygon(p[0])
        except Exception: continue
        if g.area < 40 or not FR.contains(g.centroid): continue
        blds.append((M(g).simplify(0.15), max(MIN_H, (b.get('lv') or 1) * 3.0 * k * VEX)))
def build(clip):
    T = []
    for q in polys(FRm.difference(HOLES).intersection(clip)): T += prism(q, 0, BASE - 0.8)
    for q in polys(roads.difference(water).difference(HOLES).intersection(clip)): T += prism(q, BASE - 0.8, BASE - 0.4)
    for q in polys(land.intersection(clip)): T += prism(q, BASE - 0.8, BASE)
    for q in polys(basem.intersection(land).intersection(clip)): T += prism(q, BASE - 0.01, BASE + 0.4)          # the base: a raised plate
    for q in polys(basem.exterior.buffer(0.35, cap_style=2).intersection(clip)): T += prism(q, BASE - 0.01, BASE + 1.6)   # its fence
    for q in polys(M(metro).buffer(0.6, cap_style=2).intersection(clip)): T += prism(q, BASE - 0.41, BASE + 0.6)
    for g, h in blds:
        for q in polys(g.intersection(clip)):
            if q.area > 0.05: T += prism(q, BASE - 0.01, BASE + h)
    return T
def write_stl(path, T):
    with open(path, 'wb') as f:
        f.write(b'granada-atlas base and five towns 1:10000'.ljust(80, b' ')); f.write(struct.pack('<I', len(T)))
        for a, b, c in T:
            a, b, c = np.array(a), np.array(b), np.array(c); n = np.cross(b - a, c - a); l = np.linalg.norm(n) or 1
            f.write(struct.pack('<12fH', *(n / l), *a, *b, *c, 0))
    print('written', os.path.basename(path), len(T))
os.makedirs(OUTD, exist_ok=True)
write_stl(os.path.join(OUTD, 'base_and_five_towns_1-10000_%dx%dmm.stl' % (round(W), round(H))), build(FRm))
for i in range(TX):
    for j in range(TY):
        write_stl(os.path.join(OUTD, 'big_tile_%s%d.stl' % ('ABCD'[i], j + 1)), build(box(W * i / TX, H * j / TY, W * (i + 1) / TX, H * (j + 1) / TY)))
print('model %.0f x %.0f mm · tiles %.0f x %.0f mm · %d buildings · heights x%.1f · post holes D%.1f mm at 12 mm from the corners' % (W, H, W / TX, H / TY, len(blds), VEX, POST_D))
