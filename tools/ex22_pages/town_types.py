"""Unit 03: the building types of alternative 1 (owner, 28 Dec 2026: not one shape everywhere and not a patio in every building; every area its own identity, as he saw in Adlershof and Wageningen). Metres, schematic, at most 4 floors.
Each type is a group drawn around its own open space, centre (0, 0), long side along x: b = [(polygon, floors)], path = gravel, lawn, glass, water, tree = points."""
import math
from shapely.geometry import box, Polygon, LineString, Point
from shapely.ops import unary_union as U, nearest_points
from shapely.affinity import rotate, translate, scale
R = lambda x, y, a, w, d: translate(rotate(box(-w / 2, -d / 2, w / 2, d / 2), a, origin=(0, 0)), x, y)
def curve(p, w, n=4):
    for _ in range(n): p = [p[0]] + [((1 - t) * a[0] + t * b[0], (1 - t) * a[1] + t * b[1]) for a, b in zip(p, p[1:]) for t in (.25, .75)] + [p[-1]]
    return LineString(p).buffer(w / 2, cap_style=2)
def T(b, **k): return dict(dict(b=b, path=[], lawn=[], glass=[], water=[], tree=[]), **k)
def step(x, y, a, w, d, n=3, s=4): return translate(rotate(U([box(-w / 2 + i * w / n, -d / 2 + (i % 2) * s - s / 2, -w / 2 + (i + 1) * w / n + .01, d / 2 + (i % 2) * s - s / 2) for i in range(n)]), a, origin=(0, 0)), x, y)
def link(p, q): a, b = nearest_points(p, q); return LineString([a, b]).buffer(1.5)
def village(n=6):                                                                                                                 # small houses turned to one another round a gravel square, open stairs between some of them
    h = [(-29, 28, 12), (9, 30, -10), (39, 6, 78), (24, -27, -14), (-12, -29, 10), (-41, -3, 82)] if n == 6 else [(-17, 22, 14), (19, 17, -70), (13, -21, -12), (-21, -14, 76)]
    g = [R(x, y, a, 28, 13) for x, y, a in h]; sq = scale(Point(0, 0).buffer(1), 17, 10) if n == 6 else scale(Point(0, 0).buffer(1), 8, 7)
    p = [curve([(0, 0), (-8, 18), (-12, 44)], 3.5), curve([(5, 0), (26, -8), (50, -26)], 3.5), curve([(-5, 0), (-24, -14), (-38, -40)], 3.5)] if n == 6 else [curve([(0, 0), (2, 16), (4, 34)], 3.2), curve([(0, 0), (-5, -16), (-6, -34)], 3.2)]
    return T([(z, 3) for z in g], path=[sq] + p, glass=[link(g[1], g[2]), link(g[4], g[5])] if n == 6 else [link(g[2], g[3])], tree=[(-6, 6), (8, -5), (20, 12), (-22, 8), (10, 14), (-20, -22)] if n == 6 else [(-3, 8), (6, -6)])
def rows(k=3, w=76): h = 30; ys = [(i - (k - 1) / 2) * h for i in range(k)]; return T([(step((-1) ** i * 4, y, 0, w, 12, 4), 3) for i, y in enumerate(ys)], lawn=[box(-w / 2, y + 9, w / 2, y + h - 9) for y in ys[:-1]], path=[box(w / 2 + 5, ys[0] - 6, w / 2 + 8, ys[-1] + 6)] if k > 1 else [], tree=[(x, y + 15) for y in ys[:-1] for x in range(int(-w / 2) + 8, int(w / 2), 15)])
def green(w=100, d=74):                                                                                                                   # a long garden between two broken rows
    y = d / 2 - 7; m = w / 4 - 2.5; return T([(step(-w / 4, y, 0, 2 * m, 12, 2), 3), (step(w / 4, y, 0, 2 * m, 12, 3), 4), (step(-w / 4, -y, 0, 2 * m, 12, 3), 4), (step(w / 4, -y, 0, 2 * m, 12, 2), 3)], lawn=[scale(Point(0, 0).buffer(1), w / 2 - 7, y - 14)], path=[curve([(-w / 2, 3), (-w / 5, -6), (w / 5, 6), (w / 2, -3)], 3.2)], tree=[(x, s * (y - 17)) for x in range(int(-w / 3), int(w / 3) + 1, 13) for s in (-1, 1)])
def villas(nx=3, ny=2):                                                                                                               # single houses standing free in one garden
    o = [];
    for i in range(nx):
        for j in range(ny): w, d = ((20, 17), (17, 22), (22, 15))[(i + 2 * j) % 3]; o.append((R((i - (nx - 1) / 2) * 36 + (j % 2) * 9 - 4.5 * (ny > 1), (j - (ny - 1) / 2) * 38 + (i % 2) * 5, 0, w, d), 3 + (i + j) % 2))
    return T(o, path=[curve([(-nx * 18 + 4, 0), (-10, 3), (10, -2), (nx * 18 - 4, 1)], 3)] if ny > 1 else [], tree=[((i - (nx - 2) / 2) * 36, (j - .5) * 30) for i in range(nx - 1) for j in range(ny)])
def corners(w=84, d=70): t = 12; a = U([box(-w / 2, d / 2 - t, w / 10, d / 2), box(-w / 2, -d / 8, -w / 2 + t, d / 2)]); b = rotate(a, 180, origin=(0, 0)); return T([(a, 3), (b, 4)], path=[curve([(-w / 2, -d / 2 + 6), (-6, -4), (6, 4), (w / 2, d / 2 - 6)], 3.2)], lawn=[scale(Point(0, 0).buffer(1), w / 4, d / 5)], tree=[(-14, 5), (13, -6), (-4, 9), (4, -10)])
def patio(w=60, d=46, t=11): q = box(-w / 2, -d / 2, w / 2, d / 2); g = q.difference(q.buffer(-t, join_style=2)).difference(box(-3, -d, 3, -d / 2 + t + 1)); return T([(g, 3)], path=[box(-w / 2 + t, -d / 2 + t, w / 2 - t, d / 2 - t)], water=[box(-6, -1.2, 6, 1.2)], tree=[(-11, 0), (11, 0)])
# ---- work
def slab(w=70, d=16, f=4): return T([(box(-w / 2, -d / 2, w / 2, d / 2), f)])
def ell(w=66, d=52, t=15): return T([(U([box(-w / 2, -d / 2, w / 2, -d / 2 + t), box(-w / 2, -d / 2, -w / 2 + t, d / 2)]), 4)], lawn=[box(-w / 2 + t + 4, -d / 2 + t + 4, w / 2 - 3, d / 2 - 3)], tree=[(2, 4), (14, 8), (6, 15)])
def bent(w=84): g = LineString([(-w / 2, 16), (-w / 6, -14), (w / 4, -14), (w / 2, 8)]).buffer(7.5, cap_style=2, join_style=2); return T([(g, 4)], path=[scale(Point(2, 9).buffer(1), 13, 9)], tree=[(-8, 8), (12, 8)])
def fingers(w=92, d=60): t = 14; s = (w - t) / 3; return T([(U([box(-w / 2, -d / 2, w / 2, -d / 2 + 13)] + [box(-w / 2 + i * s, -d / 2, -w / 2 + i * s + t, d / 2 - (i % 2) * 9) for i in range(4)]), 4)], glass=[box(-w / 2 + i * s + t, -d / 2 + 13, -w / 2 + (i + 1) * s, d / 2 - 16) for i in (0, 2)], tree=[(0, 2), (0, 14)])
def aitch(w=64, d=56): return T([(U([box(-w / 2, -d / 2, -w / 2 + 15, d / 2), box(w / 2 - 15, -d / 2 + 8, w / 2, d / 2 + 6), box(-w / 2, -6, w / 2, 6)]), 4)], lawn=[box(-w / 2 + 18, 10, w / 2 - 18, d / 2)], tree=[(-7, 18), (6, 20)])
def courts(w=100, d=74): q = box(-w / 2, -d / 2, w / 2, d / 2); hs = [box(-w / 2 + 14, 6, -8, d / 2 - 14), box(6, -d / 2 + 14, w / 2 - 14, 2), box(12, 16, w / 2 + 1, d / 2 - 14)]; return T([(q.difference(U(hs)).difference(box(-w / 2 - 1, -d / 2 - 1, -w / 2 + 26, -d / 2 + 18)), 4)], lawn=hs[:2], tree=[(-22, 14), (22, -14)])
def hall(w=78, d=52): return T([(box(-w / 2, -d / 2, w / 2, d / 2), 2)], glass=[box(-w / 2 + 6 + i * 14, -d / 2 + 5, -w / 2 + 11 + i * 14, d / 2 - 5) for i in range(5)])
def ribs(w=88, d=58): g = [box(-w / 2 + i * 36, -d / 2 + i * 4, -w / 2 + i * 36 + 14, d / 2 - 6 + i * 3) for i in range(3)]; return T([(z, 3) for z in g], glass=[box(-w / 2 + 14, -4, -w / 2 + 36, 0), box(-w / 2 + 50, -4, -w / 2 + 72, 0)], tree=[(-w / 2 + 25 + 36 * k, y) for k in (0, 1) for y in (-18, 12)])
def bean(w=66):
    p = [((w / 2) * math.cos(t) * (1 + .16 * math.cos(2 * t + .7)), 21 * math.sin(t) * (1 + .24 * math.sin(2 * t))) for t in [i * math.pi / 40 for i in range(80)]]; g = Polygon(p).buffer(0); h = translate(scale(Point(0, 0).buffer(1), 9, 6), -4, 1); return T([(g.difference(h), 4)], glass=[h])
def crescent(r=64, t=15, a=62): p = [(r * math.sin(math.radians(k)), r * math.cos(math.radians(k)) - r * .82) for k in range(-a, a + 1, 4)]; return T([(LineString(p).buffer(t / 2, cap_style=2), 3)], lawn=[scale(Point(0, -20).buffer(1), 26, 11)], tree=[(-12, -20), (0, -16), (12, -20)])
def square(w=54): q = rotate(box(-w / 2, -w / 2, w / 2, w / 2), 33, origin=(0, 0)); h = rotate(box(-10, -13, 10, 13), 33, origin=(0, 0)); return T([(q.difference(h), 4)], glass=[h])
def five(r=31): q = Polygon([(r * math.cos(math.radians(k)) * 1.08, r * math.sin(math.radians(k))) for k in (100, 168, 238, 306, 18)]); h = scale(q, .34, .34, origin=(0, 0)); return T([(q.difference(h), 4)], glass=[h])
def pondhouse(w=70, d=66): g = U([box(-w / 2, d / 2 - 15, w / 2 + 6, d / 2), Polygon([(-w / 2, d / 2), (-w / 2 + 15, d / 2), (-w / 2 + 20, -d / 2), (-w / 2 + 5, -d / 2)]), Polygon([(w / 2 - 15, d / 2), (w / 2, d / 2), (w / 2 - 5, -d / 2), (w / 2 - 20, -d / 2)])]); return T([(g, 4)], water=[box(-w / 2 + 25, -d / 2 + 6, w / 2 - 25, d / 2 - 21)])
# ---- big closed blocks for the middle and the university (owner, 28 Dec 2026, after his aerial of Wageningen: some buildings huge, 70 to 125 m, each its own shape, not all thin and small). (w, d) is the room; parts of one building touch, 2 to 4 floors
def _parts(ps, w, d):                                                                                                                # [(points in 0..1 or (x0, y0, x1, y1), floors)], a later part takes its place out of the earlier ones
    o = []
    for q, f in ps:
        g = box(*q) if len(q) == 4 and not isinstance(q[0], tuple) else Polygon(q)
        o = [(a.difference(g), n) for a, n in o] + [(g, f)]
    return T([(translate(scale(a, w, d, origin=(0, 0)), -w / 2, -d / 2), n) for a, n in o if a.area > 1e-4])
BIG = dict(
    pentagon=lambda w, d: _parts([([(.16, 0), (.70, 0), (1, .40), (.62, 1), (0, .72)], 3), ([(.24, .12), (.62, .12), (.80, .40), (.57, .80), (.17, .62)], 4)], w, d),
    kite=lambda w, d: _parts([([(.10, .10), (.80, 0), (1, .24), (.92, .86), (.70, 1), (.16, .94), (0, .70)], 4), ([(.34, .32), (.70, .28), (.66, .72), (.30, .68)], 3)], w, d),
    plinth=lambda w, d: _parts([((0, 0, 1, 1), 2), ((.07, .10, .52, .90), 4), ((.72, .10, .93, .55), 3)], w, d),
    ell=lambda w, d: _parts([([(0, 0), (1, 0), (1, .50), (.52, .50), (.52, 1), (0, 1)], 4), ((.52, .06, .92, .42), 3)], w, d),
    cluster=lambda w, d: _parts([((.08, .06, .94, .90), 2), ((0, .52, .46, 1), 4), ((.56, .62, 1, .94), 3), ((.50, 0, .88, .36), 4), ((.02, .14, .30, .42), 3)], w, d),
    twin=lambda w, d: _parts([((0, 0, .90, .47), 3), ((.10, .47, 1, 1), 4)], w, d),
    wedge=lambda w, d: _parts([([(0, .12), (.78, 0), (1, .34), (1, 1), (.22, 1), (0, .78)], 4), ([(.40, .56), (1, .56), (1, 1), (.40, 1)], 2)], w, d))
def put(t, a, x, y):
    f = lambda g: translate(rotate(g, a, origin=(0, 0)), x, y); return dict(b=[(f(g), n) for g, n in t['b']], tree=[(p.x, p.y) for p in (f(Point(*q)) for q in t['tree'])], **{k: [f(g) for g in t[k]] for k in ('path', 'lawn', 'glass', 'water')})
def big(t, k):                                                                                                                       # the same group, k times larger
    f = lambda g: scale(g, k, k, origin=(0, 0)); return dict(b=[(f(g), n) for g, n in t['b']], tree=[(x * k, y * k) for x, y in t['tree']], **{q: [f(g) for g in t[q]] for q in ('path', 'lawn', 'glass', 'water')})
