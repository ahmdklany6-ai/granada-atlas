"""Exercise 2.2 · the west corner as a 3D-PRINTED BASE for the physical model (owner, 4 Dec 2026: "I want to print a 3D model, it is the
base"). Binary STL in millimetres: a flat slab, every Catastro building of data/ex22/frame_NW.json extruded to its floors × 3 m (true
scale, no exaggeration, at least MIN_H mm so it prints), the base's fence as a thin wall, the metro extension as a low ridge, and the
pieces the five plans use (empty plots, school plot, station plot, base corner) as shallow recesses so the transparent drawings can
be read against them. The ground is flat: the area is the Vega, ≈ 20 m of relief over 1.6 km (≈ 3–4 mm at 1:5000), left out.
Writes one STL for the whole piece and, with TILES=2, 2 × 2 tiles that fit a 220 mm bed.
Usage: python3 tools/ex22_pages/print_base_stl.py data/ex22/frame_NW.json <out dir>   env SCALE (default 5000), TILES (default 2)
Not part of the site or of the tests."""
import os, sys, math, struct
import numpy as np
import shapely
from shapely.geometry import Polygon, box, LineString
from shapely.ops import unary_union
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import west_design as wd

FRAME, OUTD = sys.argv[1:3]
SCALE = float(os.environ.get('SCALE', 5000)); TILES = int(os.environ.get('TILES', 2))
SLAB, RECESS, MIN_H, FENCE_H, FENCE_W, RAIL_H, RAIL_W = float(os.environ.get('SLAB', 3.0)), 0.6, 0.6, 1.2, 0.8, 0.5, 1.0     # mm
D = wd.load(FRAME); G = wd.design(D)
X0, Y0, X1, Y1 = D['FR'].bounds
mm = lambda v: v * 1000.0 / SCALE
to_mm = lambda x, y: (mm(x - X0), mm(y - Y0))
os.makedirs(OUTD, exist_ok=True)

def tri_poly(q):
    """triangles (n, 3, 2) of a polygon (constrained Delaunay, holes respected)"""
    t = shapely.constrained_delaunay_triangles(q)
    return [np.array(g.exterior.coords[:3]) for g in t.geoms]

def prism(q, z0, z1):
    """closed prism over polygon q (mm coordinates) from z0 to z1"""
    out = []
    for t in tri_poly(q):
        a, b, c = t
        if (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) < 0: b, c = c, b     # counter-clockwise: top faces up
        out.append(((a[0], a[1], z1), (b[0], b[1], z1), (c[0], c[1], z1)))
        out.append(((a[0], a[1], z0), (c[0], c[1], z0), (b[0], b[1], z0)))
    for ring in [q.exterior] + list(q.interiors):
        cs = list(ring.coords)
        ccw = ring.is_ccw if ring is q.exterior else not ring.is_ccw
        for (ax, ay), (bx, by) in zip(cs, cs[1:]):
            if not ccw: (ax, ay), (bx, by) = (bx, by), (ax, ay)
            out.append(((ax, ay, z0), (bx, by, z0), (bx, by, z1))); out.append(((ax, ay, z0), (bx, by, z1), (ax, ay, z1)))
    return out

def mmpoly(g):
    return shapely.affinity.affine_transform(g, [1000 / SCALE, 0, 0, 1000 / SCALE, -X0 * 1000 / SCALE, -Y0 * 1000 / SCALE])
import shapely.affinity
def polys(g): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and not q.is_empty]

# what the plans use: recessed into the slab top
PIECES = unary_union([G['station_sq'], G['school_plot'], G['quarter']] + list(G['lots']))
pieces_mm = mmpoly(PIECES.buffer(0)).simplify(0.05)
W, H = mm(X1 - X0), mm(Y1 - Y0)
slab_top = box(0, 0, W, H).difference(pieces_mm)
# optional slot for the engraved panel (panel_engrave.py): SLOT=northing,easting0,easting1 (metres) — a groove 3.4 mm wide
SLOT = None
if os.environ.get('SLOT'):
    sy, sx0, sx1 = map(float, os.environ['SLOT'].split(','))
    (ax_, ay_), (bx_, _) = to_mm(sx0, sy), to_mm(sx1, sy); SLOT = box(ax_ - 2, ay_ - 1.7, bx_ + 2, ay_ + 1.7)
    slab_top = slab_top.difference(SLOT)

def build(clip):
    """triangles for the part of the model inside clip (mm box)"""
    T = []
    if SLOT is None:
        for q in polys(box(0, 0, W, H).intersection(clip)): T += prism(q, 0, SLAB - RECESS)
    else:
        for q in polys(box(0, 0, W, H).intersection(clip)): T += prism(q, 0, 1.0)
        for q in polys(box(0, 0, W, H).difference(SLOT).intersection(clip)): T += prism(q, 1.0, SLAB - RECESS)
    for q in polys(slab_top.intersection(clip)): T += prism(q, SLAB - RECESS, SLAB)
    for g, b in D['blds']:
        q0 = mmpoly(g).buffer(0).simplify(0.08)
        h = max(MIN_H, mm((b.get('lv') or 1) * 3.0))
        for q in polys(q0.intersection(clip)):
            if q.area < 0.15: continue
            T += prism(q, SLAB - 0.01, SLAB + h)
    fen = mmpoly(D['fence'].intersection(D['FR'])).buffer(FENCE_W / 2, cap_style=2)
    for q in polys(fen.intersection(clip)): T += prism(q, SLAB - 0.01, SLAB + FENCE_H)
    rail = mmpoly(D['track'].intersection(D['FR'])).buffer(RAIL_W / 2, cap_style=2)
    for q in polys(rail.intersection(clip)): T += prism(q, SLAB - 0.01, SLAB + RAIL_H)
    return T

def write_stl(path, T):
    with open(path, 'wb') as f:
        f.write(b'granada-atlas west corner base'.ljust(80, b' ')); f.write(struct.pack('<I', len(T)))
        for a, b, c in T:
            a, b, c = np.array(a), np.array(b), np.array(c); n = np.cross(b - a, c - a); l = np.linalg.norm(n) or 1
            f.write(struct.pack('<12fH', *(n / l), *a, *b, *c, 0))
    print('written', path, len(T), 'triangles')

write_stl(os.path.join(OUTD, 'west_corner_base_1-%d_%dx%dmm.stl' % (SCALE, round(W), round(H))), build(box(0, 0, W, H)))
if TILES > 1:
    for i in range(TILES):
        for j in range(TILES):
            clip = box(W * i / TILES, H * j / TILES, W * (i + 1) / TILES, H * (j + 1) / TILES)
            write_stl(os.path.join(OUTD, 'tile_%s%d.stl' % ('ABCD'[i], j + 1)), build(clip))
print('size %.0f x %.0f mm, slab %.1f mm, buildings up to %.1f mm' % (W, H, SLAB, SLAB + max(mm((b.get('lv') or 1) * 3) for _, b in D['blds'])))
