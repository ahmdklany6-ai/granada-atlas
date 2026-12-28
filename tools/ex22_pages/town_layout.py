"""Unit 03: streets, water and buildings of alternative 1 (owner's notes in the Map Studio, 28 Dec 2026). EPSG:25830, metres; everything schematic.
Learned from Adlershof (small blocks, a lane every 100-150 m, glass labs between solid wings) and Wageningen (a ditch beside every field lane, brick campus street), made the Granada way: patio blocks, arcades, squares, acequias.
The north homes stand at the angle of the three blocks the owner drew, the others with the long side to the south, so that the winter sun gets in; the rows and houses leave gaps, so that the summer wind (ERA5 2015-2024: 74 % of summer daytime hours from the W and NW) blows through.
The gaps are at least 24 m: at noon on 21 December (sun 29.4 degrees high at 37.15 N) a building of 4 floors, 13.2 m, throws a shadow of 23.4 m. Water runs by gravity, checked on MDT25. No building has more than 4 floors."""
import math, os, numpy as np
from shapely.geometry import box, LineString, Point, Polygon
from shapely.ops import unary_union as U, substring, nearest_points
from shapely.affinity import rotate, translate
import town_types as TT
parts = lambda g: [z for z in getattr(g, 'geoms', [g]) if z.geom_type == 'Polygon' and z.area > 1]
def soft(p):                                                                                                                         # corners rounded, ends kept
    for _ in range(3): p = [p[0]] + [tuple((1 - t) * a[k] + t * b[k] for k in (0, 1)) for a, b in zip(p, p[1:]) for t in (.25, .75)] + [p[-1]]
    return LineString(p)
lines = lambda g: [z for z in getattr(g, 'geoms', [g]) if z.geom_type == 'LineString' and z.length > 12]
FIG = lambda x, y: (438560 + x * 8410 / 6500, 4112450 - y * 8410 / 6500)                                                              # pixel of the picture in the Map Studio (6500 wide) -> metres
DRAWN = [[(3489, 1360), (3507, 1384), (3463, 1430), (3437, 1405)], [(3348, 1533), (3311.5, 1501), (3404.8, 1447), (3426, 1484)], [(3236.5, 1415), (3280, 1451.5), (3222, 1519.5), (3175.3, 1475.7)]]     # the three blocks he drew
NSCH = box(443330, 4110500, 443440, 4110800); ESCH = rotate(box(443852, 4109442, 443998, 4109566), -8)                               # land of the schools
WORDS = [(443866, 4109655, 150, 0), (443338, 4110230, 120, 3), (443655, 4109330, 200, -82), (443262, 4109250, 230, -78)]                                               # room for the names
def dem(root):
    D = np.fromfile(os.path.join(root, 'data/terrain/dem_mdt25.bin'), '<i2').reshape(801, 801).astype(float); ox, oy, px, py = 435617.97455, 4123740.60597, 24.99529, 24.986007
    def z(x, y):
        c, r = (x - ox) / px - .5, (oy - y) / py - .5; i, j = int(r), int(c); a, b = r - i, c - j; return D[i, j] * (1 - a) * (1 - b) + D[i, j + 1] * (1 - a) * b + D[i + 1, j] * a * (1 - b) + D[i + 1, j + 1] * a * b
    return z
def net(A, main, cross, walks, hang, base, river):
    bx = list(base.exterior.coords); u = np.array([math.cos(math.radians(12.1)), math.sin(math.radians(12.1))]); n = np.array([-u[1], u[0]]); P0 = np.array([441503.5, 4110156.6])
    edge = lambda s, t: tuple(P0 + u * s + n * t)                                                                                    # s along the south side of the north homes, t to the north
    cl = lambda l, g=base: max(lines(l.intersection(g)), key=lambda z: z.length); hn = P0; mx = lambda y, off=0: (443454.62 + (y - 4109035.54) * .0600 + off, y)
    river_ = U(river); RV = [l for l in lines(river_.intersection(base.buffer(420)))] or river; car = {}
    car['homes street'] = LineString([(441669, 4110402), edge(200, -7), LineString([edge(20, -7), edge(1800, -7)]).intersection(LineString(cross[0].coords[:])).coords[0]])      # along the fields: the homes look at them
    car['office street'] = LineString([(mx(4109036, 138)), mx(4110560, 104), (443664, 4110690)])
    car['armilla street'] = LineString([(443570, 4110706), (443790, 4110682), (444011, 4110640), (444030, 4110612)])
    car['field street'] = LineString([(443330, 4108860), (443176, 4108985), (443176, 4110420)])
    car['east street'] = soft([(443726, 4109021), (443785, 4109200), (443742, 4109420), (443738, 4109610), (443800, 4109760), (443812, 4109953)])
    car['student street'] = LineString([(443952, 4109021), (443908, 4108700), (443862, 4108420), (443800, 4108150)])
    car['dead end 8'] = LineString([(443934, 4108890), (443968, 4108885)]); car['dead end 10'] = LineString([(443914, 4108745), (443942, 4108747)])
    lane = {}                                                                                                                       # brick, no cars
    for k, y in enumerate((4109160, 4109290, 4109610, 4109745, 4110045, 4110335)):
        a, b = mx(y, -330), mx(y, 210); lane['b%d' % k] = LineString([(max(443176, a[0]), y + 18), (b[0], y - 12)])
    for k, (x, y) in enumerate(((441964, 4110465), (442215, 4110524), (442471, 4110600))):
        t = np.dot(np.array([x, y]) - P0, u); lane['n%d' % k] = LineString([(x, y), edge(t, -7)])
    lane['e0'] = LineString([(443770, 4109185), (443993, 4109102)]); lane['e1'] = LineString([(443740, 4109372), (444035, 4109352)])
    fl = {}; F = A['Fields'].buffer(3)                                                                                              # field lanes, each with a ditch
    for k, s in enumerate((230, 520, 800, 1290)):
        a, b = np.array(edge(s, -7)), np.array(edge(s, -7)) - n * 2600; fl['f%d' % k] = LineString([a, b])
    fl['g0'] = LineString([edge(60, -480), edge(1700, -480)]); fl['g1'] = LineString([edge(500, -820), edge(1750, -820)]); fl['g2'] = LineString([(442500, 4109180), (443176, 4109290)]); fl['h0'] = LineString([(443250, 4108690), (443880, 4108690)]); fl['h1'] = LineString([(443480, 4108460), (443800, 4108460)])
    keep = base.difference(U([z for z in parts(A['Homes'])] + [A['Homes north']])); fl = {k: LineString(max(lines(v.intersection(keep.intersection(F.union(A['Gardens and green walks'])).buffer(1))), key=lambda z: z.length).coords) for k, v in fl.items()}
    W = {}; near = lambda p: nearest_points(river_, Point(p))[0].coords[0]; S = min(bx, key=lambda p: p[1])
    w1, w2, w3 = walks[0], walks[1], walks[2]; off = lambda l, d: l.parallel_offset(abs(d), 'left' if d > 0 else 'right')
    st = [(443708, 4108300), (443790, 4108960), (443470, 4109012)]; part = lambda l, a, b: substring(l, *sorted((l.project(Point(a)), l.project(Point(b)))))
    a1 = off(w1, 15); p1 = [q for q in a1.coords]; p1 = sorted(p1, key=lambda q: q[1]); q1 = LineString(p1); y1 = q1.interpolate(q1.project(Point(443282, 4109800))).coords[0]
    a2 = off(w2, -15); c2 = list(a2.coords); c2 = c2 if c2[0][0] > c2[-1][0] else c2[::-1]
    s1 = LineString([edge(0, -22), edge(1800, -22)]).intersection(a2).coords[0]; W[1] = LineString([near(S), S, *st, p1[0], y1, *[q for q in c2 if q[0] < y1[0] - 60 and q[1] < s1[1]], s1])
    W[2] = soft([st[1], (443712, 4109060), (443755, 4109200), (443706, 4109420), (443706, 4109610), (443778, 4109760), (443784, 4109960), (443750, 4110090), (443727, 4110170), (443732, 4110240), (443755, 4110470), (443690, 4110512), (443560, 4110490), (443440, 4110480), (443330, 4110515)])
    a3 = off(w3, 15); c3 = sorted(a3.coords, key=lambda q: -q[0]); W[3] = LineString([q1.interpolate(q1.project(Point(c3[0]))).coords[0], *c3, near(c3[-1])])
    W[4] = LineString([s1, edge(150, -22), near(edge(-60, 30))])
    pond = {1: rotate(box(-34, -20, 34, 20), 12.6), 2: rotate(box(-38, -20, 38, 20), 12.6)}; pond = {k: translate(g, *W[k].coords[-1]) for k, g in pond.items()}
    sq = [translate(rotate(box(-30, -32, 30, 32), -3.4), *mx(y, 52)) for y in (4109120, 4109770, 4110392)]                           # squares at the three stops
    return dict(car=car, lane=lane, field=fl, water=W, pond=pond, squares=sq)
def build(A, main, cross, walks, hang, base, NT):
    """Every area its own type (town_types.py). Returns the groups [(kind, name of the type, group)] and the schools."""
    from shapely.prepared import prep
    hard = U([main.buffer(20, cap_style=2)] + [c.buffer(11) for c in cross] + [l.buffer(9, cap_style=2) for l in NT['car'].values()] + [l.buffer(6, cap_style=2) for l in NT['lane'].values()] + [w.buffer(8) for w in walks] + [w.buffer(5) for w in NT['water'].values()] + [h.buffer(12) for h in hang] + [s.buffer(4) for s in NT['squares']] + [p.buffer(6) for p in NT['pond'].values()] + [bridge(walks[0])[k].buffer(8) for k in (0, 1)] + [translate(rotate(box(-w / 2, -22, w / 2, 22), a), x, y) for x, y, w, a in WORDS])
    out = []; done = []; cnt = {}; TOP = {'five': 1, 'square': 1, 'bean': 2, 'crescent': 1, 'pond house': 1, 'courts': 2}                    # the special ones stay special
    foot = lambda t: U([g for g, _ in t['b']]).convex_hull
    def place(kind, name, t, a, x, y): q = TT.put(t, a, x, y); out.append((kind, name, q)); done.append(foot(q))
    def fill(z, kind, a, seq, gap, step=6, most=99):
        """The types of seq in turn, each at the first place where it fits; a type that fits nowhere leaves the list."""
        fr = z.buffer(-3).difference(hard); pf = prep(fr); seq = [q for q in seq if cnt.get(q[0], 0) < TOP.get(q[0], 99)]; k = 0; n = 0
        while seq and n < most:
            nm, t, da = seq[k % len(seq)]; h = rotate(foot(t), a + da, origin=(0, 0)); x0, y0, x1, y1 = fr.bounds; hx0, hy0, hx1, hy1 = h.bounds; hit = None
            c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a)); D = math.hypot(x1 - x0, y1 - y0) / 2; mx, my = (x0 + x1) / 2, (y0 + y1) / 2; near = [d for d in done if d.distance(z) < 90]
            for u in np.arange(-D, D, step):
                for v in np.arange(-D, D, step):
                    x, y = mx + u * c - v * s_, my + u * s_ + v * c
                    if x + hx0 < x0 or x + hx1 > x1 or y + hy0 < y0 or y + hy1 > y1: continue
                    g = translate(h, x, y)
                    if pf.covers(g) and all(g.distance(d) >= gap for d in near): hit = (x, y); break
                if hit: break
            if hit: place(kind, nm, t, a + da, *hit); n += 1; cnt[nm] = cnt.get(nm, 0) + 1; k = k % len(seq); k = k if cnt[nm] >= TOP.get(nm, 99) and (seq.pop(k), 1) else k + 1
            else: seq.pop(k % len(seq))
    V, W = (lambda n: TT.big(TT.village(n), 1.27)), (lambda *q: TT.big(TT.villas(*q), 1.3))
    cells = lambda zs, cut: sorted([q for z in zs for q in parts(z.difference(cut)) if q.area > 1500], key=lambda q: q.centroid.x)
    cut = U([l.buffer(5) for l in list(NT['car'].values()) + list(NT['lane'].values()) + list(cross) + list(walks)] + [main.buffer(19)])
    v6, v4, r3, r2, r1, g1, w32, w22, w2, w1, co, pa = ('village', V(6), 0), ('village', V(4), 0), ('rows', TT.big(TT.rows(3), 1.2), 0), ('rows', TT.big(TT.rows(2, 64), 1.2), 0), ('rows', TT.big(TT.rows(1, 56), 1.2), 0), ('green', TT.big(TT.green(92, 62), 1.2), 0), ('villas', W(3, 2), 0), ('villas', W(2, 2), 0), ('villas', W(2, 1), 0), ('villas', W(1, 1), 0), ('corners', TT.big(TT.corners(), 1.15), 0), ('patio', TT.patio(), 0)
    turn = lambda t, a: (t[0], t[1], a)
    # the north homes, in order (owner, 28 Dec 2026: two types only): two garden rows along the train, two staggered lines of free houses along the fields, a walk between, all parallel to the field street, evenly spaced between the lanes
    P0 = (441503.5, 4110156.6); un = lambda g: translate(rotate(g, -12.1, origin=P0), -P0[0], -P0[1]); Z = un(U(parts(A['Homes north']))); FR = un(U(parts(A['Homes north'])).buffer(-2).difference(hard))
    def runs(z, t, d, least):
        x0, _, x1, _ = z.bounds; bad = box(x0, t - d / 2, x1, t + d / 2).difference(FR.intersection(z)); iv = sorted((q.bounds[0], q.bounds[2]) for q in parts(bad)); a = x0; o = []
        for p, q in iv + [(x1, x1)]:
            if p - a >= least: o.append((a, p))
            a = max(a, q)
        return o
    for z in cells(parts(U(parts(A['Homes north']))), cut):
        z = un(z); c = z.centroid.x; col = [(q.bounds[1], q.bounds[3]) for q in parts(FR.intersection(z).intersection(box(c - 15, -50, c + 15, 400)))]
        if not col: continue
        top = max(q[1] for q in col) - 14; low = min(q[0] for q in col) + 13; two = top - 40 - low - 46 > 40; x0, x1 = z.bounds[0], z.bounds[2]
        for t, kind in ((top, 'rows'), (top - 40, 'rows'), (low, 'villas')) + (((low + 46, 'stagger'),) if two else ()):
            w, d, gap = (66, 17, 16) if kind == 'rows' else (25, 21, 25)
            for a, b in runs(z, t, d, 40 if kind == 'rows' else 25):
                n = max(1, round((b - a + gap) / (w + gap))); L = (b - a - (n - 1) * gap) / n if kind == 'rows' else w; st = (b - a - n * L) / max(1, n - 1) if n > 1 else 0
                if n > 1 and st < 14: n -= 1; st = (b - a - n * L) / max(1, n - 1) if n > 1 else 0
                for i in range(n):
                    x = a + L / 2 + i * (L + st) if n > 1 else (a + b) / 2
                    g = TT.T([(TT.step(0, 0, 0, L, 13, max(2, round(L / 22)), 4), 4 if t == top else 3)]) if kind == 'rows' else TT.slab(w, d, 3)
                    if kind == 'stagger' and i == n - 1: continue
                    if kind == 'stagger': x += (w + st) / 2
                    if kind == 'rows' and t == top - 40: g['path'] = [box(-L / 2 - 8, -22, L / 2 + 8, -18.5)]
                    if kind == 'rows' and t == top: g['lawn'] = [box(-L / 2, -29, L / 2, -11)]; g['tree'] = [(q, -20) for q in np.arange(-L / 2 + 9, L / 2 - 5, 16)]
                    p = Point(x, t); p = rotate(translate(p, *P0), 12.1, origin=P0); place('home', 'rows' if kind == 'rows' else 'villas', g, 12.1, p.x, p.y)
    E_ = [z for z in cells(parts(A['Homes']), cut)]; ne = [z for z in E_ if z.centroid.y > 4110350]; ee = sorted([z for z in E_ if z.centroid.y <= 4110350], key=lambda z: -z.centroid.y)
    for i, z in enumerate(ne): fill(z, 'home', -13, ([co, r1, w2, w1], [w22, w2, w1], [r2, r1])[i % 3], 23)
    for i, z in enumerate(ee): q = ([g1, co, r2, w2, w1], [w22, w2, w1], [r3, r2, r1, w1], [v4, w1])[i % 4]; print('east cell', i, round(z.area), q[0][0]); fill(z, 'home', 8, q, 23)
    for z in parts(A['Student homes, caf\u00e9s below']): fill(z, 'student', 10, [v6, v4, ('village', TT.put(V(4), 180, 0, 0), 0), ('house', TT.slab(36, 16, 3), 15), ('house', TT.slab(36, 16, 3), -20)], 17)
    # the middle (owner, 28 Dec 2026: huge solid buildings, nothing open inside, like fingers): every finger is one closed block, from the street to the far side of its plot, side by side
    def thick(z, kind, a, i, gap=20):
        P = rotate(z.buffer(-3).difference(hard).difference(U(done).buffer(gap) if done else Point(0, 0).buffer(.1)), -a, origin=(0, 0))
        def slot(x, w):                                                                                                                   # the longest free length of a finger of width w that starts at x
            iv = sorted((b.bounds[1], b.bounds[3]) for b in parts(box(x, y0, x + w, y1).difference(q.buffer(.05)))); e_ = y0; o = (0, 0)
            for p_, q_ in iv + [(y1, y1)]: o = max(o, (p_ - e_, e_)); e_ = max(e_, q_)
            return o
        for q in sorted([q for q in parts(P) if q.area > 1400], key=lambda q: -q.area):
            x0, y0, x1, y1 = q.bounds; xs = np.arange(x0, x1, 2); best = {}                                                              # best row of fingers along the plot: most floor area
            tab = {(k, w): slot(x, w) for k, x in enumerate(xs) for w in (34, 42, 50) if x + w <= x1}; f = [(0, None)] * (len(xs) + 60)
            for k in range(len(xs) - 1, -1, -1):
                f[k] = (f[k + 1][0], None)
                for w in (34, 42, 50):
                    n, y = tab.get((k, w), (0, 0))
                    if n >= max(38, w * .95) and n * w > 1950: f[k] = max(f[k], (min(n, 150) * w - 250 + f[k + (w + gap) // 2][0], (w, n, y)), key=lambda t: t[0])
            k = 0
            while k < len(xs):
                if not f[k][1]: k += 1; continue
                w, n, y = f[k][1]; m = 2 if n > 165 else 1; h = (n - gap * (m - 1)) / m
                for b in range(m): place(kind, 'finger', TT.T([(box(xs[k], y + b * (h + gap), xs[k] + w, y + b * (h + gap) + h), 4)]), a, 0, 0)
                k += (w + gap) // 2
    for i, z in enumerate(sorted(cells(parts(A['Offices, shops below']), cut), key=lambda z: z.centroid.y)): thick(z, 'office', 86.6, i)
    for i, z in enumerate(sorted(cells(parts(A['Labs']), cut), key=lambda z: z.centroid.y)): thick(z, 'lab', 86.6, i)
    U_ = [('pond house', TT.pondhouse(), 0), ('square', TT.square(), 0), ('five', TT.five(), 0), ('crescent', TT.crescent(50, 14), 0), ('slab', TT.slab(60, 15), 90)]
    for i, z in enumerate(sorted(cells(parts(A['University']), cut), key=lambda z: z.centroid.y)): fill(z, 'uni', -10, U_[i % 4:4] + U_[:i % 4] + U_[4:] + [('ell', TT.ell(62, 48), 0), ('aitch', TT.aitch(58, 50), 0)], 18)
    pub = []
    for n, x, y, a, t in (('School', 443385, 4110668, 12.6, TT.aitch(60, 50)), ('School', 443922, 4109516, -8, TT.ell(72, 58, 14))): q = TT.put(t, a, x, y); pub.append((U([g for g, _ in q['b']]), n)); print(n, 'over streets m2 %.0f' % pub[-1][0].intersection(hard).area)
    return out, pub
def bridge(walk):                                                                                                                    # the building on columns over the green walk, where he put the pin
    x, y = FIG(3632.6, 1913.5); p = walk.interpolate(walk.project(Point(x, y))); q = walk.interpolate(walk.project(Point(x, y)) + 5); a = math.degrees(math.atan2(q.y - p.y, q.x - p.x)); f = lambda w, d: translate(rotate(box(-d / 2, -w / 2, d / 2, w / 2), a, origin=(0, 0)), p.x, p.y)
    return f(118, 24), f(80, 104)
