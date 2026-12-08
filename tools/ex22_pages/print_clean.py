"""Exercise 2.2 · make the red one-layer prints of panel_section.py PRINTABLE WITH A 0.2 MM NOZZLE (owner, 8 Dec 2026: a test print
came out with blobs at the windows — "there are mistakes in the model, fix them", "I want to print them with a 0.2 nozzle").

Why it failed: two windows side by side left a slit of 0.2–0.27 mm between their frames, a window's top left a strip of the same
width under the next floor line, and tree crowns had specks of hole and lines that just touch. A nozzle cannot draw that.
What this does to each STL (its top face is read back as polygons, the result is written as a new one-layer STL, same place,
same thickness, never wider than the original):
  · sections: the slits between neighbouring windows are closed (a closing that acts across x only — the frames of two windows
    become one mullion; the strips above the windows stay);
  · every gap narrower than 0.26 mm is closed; then every edge is pulled in by 0.05 mm, so 0.42–0.5 mm lines become 0.32–0.4 mm
    and every gap that is left is at least 0.36 mm;
  · holes narrower than 0.3 mm or smaller than 0.25 mm² are filled (small tree crowns of the perspective become solid);
  · pinches (two lines just touching) are made into a solid joint.
Check after: no line and no gap under 0.3 mm (a few corner points excepted); each section half stays one piece; every mesh
edge is shared by exactly two triangles.
Usage: python3 tools/ex22_pages/print_clean.py <in.stl> <out.stl>   ("section" in the name → the window rule)
Not part of the site or of the tests."""
import os, sys, struct
import numpy as np
import shapely
from shapely import affinity
from shapely.geometry import Polygon, box
from shapely.ops import unary_union


def polys(g): return [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and not q.is_empty]


def load(path):
    """the STL's top face, as polygons"""
    d = np.frombuffer(open(path, 'rb').read()[84:], dtype=np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]))['v'].reshape(-1, 3, 3)
    zt = d[:, :, 2].max(); t = d[(abs(d[:, :, 2] - zt) < 1e-4).all(1)]
    return unary_union(shapely.polygons(t[:, :, :2].astype(float))).buffer(0.001).buffer(-0.001), zt


def keep_holes(g, area=0.0):
    return unary_union([Polygon(q.exterior, [h for h in q.interiors if not Polygon(h).buffer(-0.15).is_empty and Polygon(h).area > area])
                        for q in polys(g)])


def clean(g, close=0.13, xclose=0.0):
    if xclose:                                            # across x only: stretch y, close, stretch back
        k = 5.0; t = affinity.scale(g, 1, k, origin=(0, 0))
        g = affinity.scale(t.buffer(xclose, join_style=1).buffer(-xclose, join_style=1), 1, 1 / k, origin=(0, 0)).buffer(0)
    g = g.buffer(close, join_style=1).buffer(-close, join_style=1)
    g = g.buffer(-0.05, join_style=2, mitre_limit=2)
    g = keep_holes(g, 0.25)
    for _ in range(2):                                    # pinches: a solid joint, and no new narrow gap beside it
        thin = [q for q in polys(g.difference(g.buffer(-0.147).buffer(0.147, join_style=2))) if q.area > 0.005]
        if not thin: break
        g = unary_union([g] + [q.buffer(0.14) for q in thin])
        g = keep_holes(g.buffer(0.15, join_style=1).buffer(-0.15, join_style=1))
    return g.simplify(0.003)


def write(path, g, PT, name='granada-atlas red print (0.2 mm nozzle)'):
    T = []
    for q in polys(g):
        q = shapely.geometry.polygon.orient(q)            # outer ring counter-clockwise, holes clockwise: side walls face out
        for t in shapely.constrained_delaunay_triangles(q).geoms:
            a, b, c = [np.array(v) for v in t.exterior.coords[:3]]
            if (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) < 0: b, c = c, b
            T += [((a[0], a[1], PT), (b[0], b[1], PT), (c[0], c[1], PT)), ((a[0], a[1], 0), (c[0], c[1], 0), (b[0], b[1], 0))]
        for rr in [q.exterior] + list(q.interiors):
            cs = list(rr.coords)
            for (ax, ay), (bx, by) in zip(cs, cs[1:]):
                T += [((ax, ay, 0), (bx, by, 0), (bx, by, PT)), ((ax, ay, 0), (bx, by, PT), (ax, ay, PT))]
    with open(path, 'wb') as fh:
        fh.write(name.encode().ljust(80, b' ')); fh.write(struct.pack('<I', len(T)))
        for a, b, c in T:
            a, b, c = np.array(a), np.array(b), np.array(c); n = np.cross(b - a, c - a); l = np.linalg.norm(n) or 1
            fh.write(struct.pack('<12fH', *(n / l), *a, *b, *c, 0))
    return len(T)


if __name__ == '__main__':
    src, dst = sys.argv[1:3]
    g, PT = load(src); g = g.simplify(0.005); b0 = g.bounds
    sect = 'section' in os.path.basename(src)
    g = clean(g, 0.13, 0.2 if sect else 0.0).intersection(box(*b0))
    g = shapely.set_precision(g, 0.001)                  # on a 1 µm grid: no near-duplicate points, a closed mesh for the slicer
    n = write(dst, g, PT)
    thin = [q for q in polys(g.difference(g.buffer(-0.147).buffer(0.147, join_style=2))) if q.area > 0.005]
    gap = [q for q in polys(g.buffer(0.147, join_style=2).buffer(-0.147, join_style=2).difference(g)) if q.area > 0.005]
    print('%s: %d pieces, lines < 0.3 mm: %d, gaps < 0.3 mm: %d, %d triangles' % (dst, len(polys(g)), len(thin), len(gap), n))
