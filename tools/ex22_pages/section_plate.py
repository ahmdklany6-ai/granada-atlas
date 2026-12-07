"""Exercise 2.2 · a thin printed SECTION PLATE for the small 1:2500 model (owner, 7 Dec 2026: "a piece that runs parallel to the
drawing, like the line I drew, for every alternative; I want to print it in 3D as a thin layer").

The plate is the section of the model along an east-west line (parallel to the engraved panel): the printed slab, the existing
buildings the line cuts (today + 2040, as on the model) and the alternative's new buildings (alt_masterplan.py NEWNET=1 DUMP_SOL),
with the same vertical exaggeration as the model. New buildings stand 1 mm proud of the plate (towards the viewer, south) so they
read apart from the existing ones. Open passages under a building (z0 > 0) stay open in the plate.

Usage: python3 tools/ex22_pages/section_plate.py data/ex22/frame_NW.json <sol.json> <occluders.json> <out dir> <name>
  env MODEL=x0,y0,x1,y1 (m) · SECT_Y (northing of the line, m) · SCALE 2500 · SLAB 6 · VEXAG 1.5 · THICK 2 (mm) · PROUD 1 (mm)
Writes <out>/section_<name>.stl (model coordinates in mm: x east from the model's west edge, y north, z up; it stands where the
line is) and <out>/section_<name>.png (the profile, new buildings in red). Not part of the site or of the tests."""
import os, sys, json, struct
import numpy as np
import shapely
from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import west_design as wd

FRAME, SOL, OCCF, OUTD, NAME = sys.argv[1:6]
SCALE = float(os.environ.get('SCALE', 2500)); SLAB = float(os.environ.get('SLAB', 6)); VEX = float(os.environ.get('VEXAG', 1.5))
THICK = float(os.environ.get('THICK', 2.0)); PROUD = float(os.environ.get('PROUD', 1.0))
X0, Y0, X1, Y1 = map(float, os.environ.get('MODEL', '441015,4109650,442265,4110900').split(','))
SY = float(os.environ.get('SECT_Y', 4110205)); LINE = LineString([(X0, SY), (X1, SY)])
mmx = lambda x: (x - X0) * 1000 / SCALE; hz = lambda h: SLAB + h * 1000 / SCALE * VEX; W = mmx(X1)

def cut(rings):
    """(ring, z0, z1) in metres → profile rectangles (x mm, z mm) where the line crosses the footprint"""
    out = []
    for r, z0, z1 in rings:
        p = Polygon(r).buffer(0)
        if p.is_empty or not p.intersects(LINE): continue
        for s in getattr(p.intersection(LINE), 'geoms', [p.intersection(LINE)]):
            if s.geom_type != 'LineString' or s.length < 0.5: continue
            xs = [c[0] for c in s.coords]
            out.append(box(mmx(min(xs)), hz(z0) if z0 > 0.1 else SLAB - 0.01, mmx(max(xs)), hz(z1)))
    return out

D = wd.load(FRAME)
old = [(list(q.exterior.coords), 0.0, (b.get('lv') or 1) * 3.0) for g, b in D['blds'] for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon']
old += [(o['r'], 0.0, o['z1']) for o in json.load(open(OCCF))]
new = [(s['r'], s.get('z0', 0.0), s['z1']) for s in json.load(open(SOL)) if 'r' in s and 'tree' not in s and not s.get('flat')]
DEPTH = float(os.environ.get('DEPTH', 60)); TDEP = float(os.environ.get('TREE_DEPTH', 35))
BAND = box(X0, SY, X1, SY + DEPTH)
def elev(rings):
    """what stands up to DEPTH m behind the line (north), seen from the south: its outline in elevation"""
    out = []
    for r, z0, z1 in rings:
        p = Polygon(r).buffer(0)
        if p.is_empty or not p.intersects(BAND): continue
        for q in getattr(p.intersection(BAND), 'geoms', [p.intersection(BAND)]):
            if q.geom_type == 'Polygon' and q.area > 2:
                b = q.bounds; out.append(box(mmx(b[0]), hz(z0) if z0 > 0.1 else SLAB - 0.01, mmx(b[2]), hz(z1)))
    return out
def tree(x, h, r):
    """a tree in elevation: a thin trunk under a lobed crown"""
    from shapely.geometry import Point
    rc = max(0.9, r * 1000 / SCALE * 1.35); zt = max(hz(h), SLAB + 2.2 * rc + 1.2); zc = zt - rc * 0.95
    lobes = [(-0.45, 0, 0.62), (0.45, 0, 0.62), (0, 0.38, 0.6), (-0.25, -0.3, 0.5), (0.27, -0.28, 0.5)]
    crown = unary_union([Point(x + dx * rc, zc + dz * rc).buffer(rr * rc, 12) for dx, dz, rr in lobes])
    return unary_union([crown, box(x - 0.32, SLAB - 0.01, x + 0.32, zc)])
P_old = unary_union([box(0, 0, W, SLAB)] + cut(old)).buffer(0)
P_new = unary_union(cut(new)).buffer(0)
P_old = P_old.difference(P_new.buffer(0.01)).buffer(0)     # where a new building stands, the plate shows the new one
TREES = [t for t in json.load(open(SOL)) if 'tree' in t and SY <= t['tree'][1] <= SY + TDEP and X0 + 5 < t['tree'][0] < X1 - 5]
P_tree = unary_union([tree(mmx(t['tree'][0]), t['h'], t['r']) for t in TREES]).buffer(0) if TREES else Polygon()
P_tree = P_tree.difference(unary_union([P_old, P_new]).buffer(0.2)).buffer(0)
E_new = unary_union(elev(new)).buffer(0)
E_old = unary_union(elev(old)).buffer(0)
E_new = E_new.difference(unary_union([P_old, P_new, P_tree]).buffer(0.01)).buffer(0)
E_old = E_old.difference(unary_union([P_old, P_new, P_tree, E_new]).buffer(0.01)).buffer(0)
# floor lines on the new buildings: grooves 0.35 mm high in their proud front, one every floor (3 m)
FLH = 3.0 * 1000 / SCALE * VEX; GROOVE = []
if not P_new.is_empty:
    zz = SLAB + FLH
    while zz < P_new.bounds[3] - 0.5: GROOVE.append(box(-1, zz - 0.175, W + 1, zz + 0.175)); zz += FLH
P_new_front = P_new.difference(unary_union(GROOVE)).buffer(0) if GROOVE else P_new

def polys(g): return [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and q.area > 0.01]
def plate(q, y0, y1):
    """extrude the profile polygon q (x, z) between y0 and y1 → triangles (x, y, z), outward normals"""
    out = []
    for t in shapely.constrained_delaunay_triangles(q).geoms:
        a, b, c = np.array(t.exterior.coords[:3])
        if (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) < 0: b, c = c, b      # ccw in (x, z)
        out += [((a[0], y0, a[1]), (b[0], y0, b[1]), (c[0], y0, c[1])), ((a[0], y1, a[1]), (c[0], y1, c[1]), (b[0], y1, b[1]))]
    for i, ring in enumerate([q.exterior] + list(q.interiors)):
        cs = list(ring.coords); ccw = ring.is_ccw if i == 0 else not ring.is_ccw
        for (ax, az), (bx, bz) in zip(cs, cs[1:]):
            if not ccw: (ax, az), (bx, bz) = (bx, bz), (ax, az)
            out += [((ax, y0, az), (bx, y1, bz), (bx, y0, bz)), ((ax, y0, az), (ax, y1, az), (bx, y1, bz))]
    return out

yl = (SY - Y0) * 1000 / SCALE                                     # the line, in model mm: the plate is centred on it
T = []
for q in polys(P_old): T += plate(q, yl - THICK / 2, yl + THICK / 2)                  # the cut: slab and existing buildings
for q in polys(P_new): T += plate(q, yl - THICK / 2, yl + THICK / 2)                  # the cut: new buildings…
for q in polys(P_new_front): T += plate(q, yl - THICK / 2 - PROUD, yl - THICK / 2 + 0.01)   # …1 mm proud, with floor lines
for q in polys(P_tree): T += plate(q, yl - THICK / 2, yl + THICK / 2)                 # trees just behind the line
for q in polys(unary_union([E_old, E_new])): T += plate(q, yl, yl + THICK / 2)        # what stands behind: 1 mm back from the cut
os.makedirs(OUTD, exist_ok=True)
with open(os.path.join(OUTD, 'section_%s.stl' % NAME), 'wb') as f:
    f.write(('granada-atlas section plate %s' % NAME).encode().ljust(80, b' ')); f.write(struct.pack('<I', len(T)))
    for a, b, c in T:
        a, b, c = np.array(a), np.array(b), np.array(c); n = np.cross(b - a, c - a); l = np.linalg.norm(n) or 1
        f.write(struct.pack('<12fH', *(n / l), *a, *b, *c, 0))
zmax = max(g.bounds[3] for g in (P_old, P_new, P_tree, E_old, E_new) if not g.is_empty)
K = 6; im = Image.new('RGB', (int(W * K) + 40, int((zmax + 6) * K) + 40), (250, 250, 248)); d = ImageDraw.Draw(im)
P = lambda c: (20 + c[0] * K, 20 + (zmax + 6 - c[1]) * K)
for g, col in ((E_old, (222, 222, 218)), (E_new, (214, 160, 156)), (P_old, (190, 190, 185)), (P_tree, (120, 130, 110)), (P_new, (120, 30, 30)), (P_new_front, (153, 43, 42))):
    for q in polys(g):
        d.polygon([P(c) for c in q.exterior.coords], fill=col)
        for h in q.interiors: d.polygon([P(c) for c in h.coords], fill=(250, 250, 248))
im.save(os.path.join(OUTD, 'section_%s.png' % NAME))
print('section %s: %.0f x %.1f mm (plate %.0f mm thick, new buildings %.0f mm proud) at northing %.0f · %d triangles · new %.0f mm2 · %d trees'
      % (NAME, W, zmax, THICK, PROUD, SY, len(T), P_new.area, len(TREES)))
