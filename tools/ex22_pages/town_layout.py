"""Unit 03: streets, water and buildings of alternative 1 (owner's notes in the Map Studio, 28 Dec 2026). EPSG:25830, metres; everything schematic.
Learned from Adlershof (small blocks, a lane every 100-150 m, glass labs between solid wings) and Wageningen (a ditch beside every field lane, brick campus street), made the Granada way: patio blocks, arcades, squares, acequias.
The north homes stand at the angle of the three blocks the owner drew, the others with the long side to the south, so that the winter sun gets in; the rows and houses leave gaps, so that the summer wind (ERA5 2015-2024: 74 % of summer daytime hours from the W and NW) blows through.
The gaps are at least 24 m: at noon on 21 December (sun 29.4 degrees high at 37.15 N) a building of 4 floors, 13.2 m, throws a shadow of 23.4 m. Water runs by gravity, checked on MDT25. No building has more than 4 floors."""
import math, os, numpy as np
from shapely.geometry import box, LineString, Point, Polygon
from shapely.ops import unary_union as U, substring, nearest_points
from shapely.affinity import rotate, translate, scale
import town_types as TT
parts = lambda g: [z for z in getattr(g, 'geoms', [g]) if z.geom_type == 'Polygon' and z.area > 1]
def curve(*c, n=24):                                                                                                                 # Bezier through its first and last point
    m = len(c) - 1; return [tuple(sum(math.comb(m, i) * (1 - t) ** (m - i) * t ** i * c[i][k] for i in range(m + 1)) for k in (0, 1)) for t in [j / n for j in range(n + 1)]]
def fillet(p, d):                                                                                                                    # corner i of a line made round, d metres back on each side
    o = []
    for i, c in enumerate(p):
        if i not in d: o.append(c); continue
        f = lambda q: (lambda L: (c[0] + (q[0] - c[0]) * min(1, d[i] / L), c[1] + (q[1] - c[1]) * min(1, d[i] / L)))(math.dist(c, q)); o += curve(f(p[i - 1]), c, f(p[i + 1]), n=10)
    return o
def soft(p):                                                                                                                         # corners rounded, ends kept
    for _ in range(3): p = [p[0]] + [tuple((1 - t) * a[k] + t * b[k] for k in (0, 1)) for a, b in zip(p, p[1:]) for t in (.25, .75)] + [p[-1]]
    return LineString(p)
lines = lambda g: [z for z in getattr(g, 'geoms', [g]) if z.geom_type == 'LineString' and z.length > 12]
FIG = lambda x, y: (438560 + x * 8410 / 6500, 4112450 - y * 8410 / 6500)                                                              # pixel of the picture in the Map Studio (6500 wide) -> metres
DRAWN = [[(3489, 1360), (3507, 1384), (3463, 1430), (3437, 1405)], [(3348, 1533), (3311.5, 1501), (3404.8, 1447), (3426, 1484)], [(3236.5, 1415), (3280, 1451.5), (3222, 1519.5), (3175.3, 1475.7)]]     # the three blocks he drew
NSCH = box(443330, 4110500, 443440, 4110800); ESCH = rotate(box(443852, 4109442, 443998, 4109566), -8)                               # land of the schools
DRAWN8 = [                                                                                                                            # the buildings he drew on version 7 (picture pixels, straightened): (use, corners)
    ('uni', [(3654, 2579), (3715, 2563), (3739, 2623), (3687, 2656)]), ('uni', [(3584, 2632), (3630, 2634), (3633, 2670), (3586, 2673)]), ('uni', [(3582, 2437), (3706, 2445), (3714, 2526), (3576, 2517)]), ('uni', [(3661, 2329), (3681, 2325), (3700, 2424), (3668, 2426)]),
    ('office', [(3822, 2447), (3884, 2471), (3835, 2535), (3814, 2520)]), ('office', [(3915, 2476), (3978, 2463), (3996, 2516), (3987, 2539), (3919, 2498)]), ('office', [(3839, 2098), (3904, 2101), (3904, 2179), (3890, 2191)]), ('office', [(3904, 2587), (3923, 2566), (3955, 2556), (3986, 2584), (3984, 2628), (3925, 2637)]),
    ('lab', [(3690, 1568), (3698, 1553), (3710, 1549), (3742, 1549), (3780, 1557), (3785, 1567), (3785, 1594), (3780, 1608), (3747, 1615), (3723, 1615), (3700, 1609), (3691, 1589)]), ('lab', [(3642, 1634), (3704, 1636), (3725, 1643), (3736, 1660), (3723, 1695), (3640, 1688)]), ('lab', [(3784, 1652), (3804, 1665), (3810, 1689), (3806, 1729), (3759, 1738), (3746, 1682)]),
    ('office', [(3751, 1320), (3782, 1311), (3839, 1317), (3836, 1369), (3772, 1378)]), ('lab', [(3559, 1340), (3599, 1350), (3592, 1383), (3559, 1380)]), ('office', [(3865, 1646), (3913, 1654), (3903, 1710), (3862, 1707)])]
V10 = os.environ.get('SOUTH', '1') == '1'                                                                                               # 0 = version 8
DRAWN10 = [('uni', [(443300, 4109117), (443362, 4109148), (443400, 4109056), (443333, 4109021)]), ('office', [(443621, 4109097), (443640, 4109130), (443698, 4109130), (443708, 4109057), (443650, 4109049)]),
           ('uni', [(443255, 4109093), (443259, 4108994)] + (lambda l: [l.interpolate(k / 20, True).coords[0] for k in range(21)])(soft([(443227.0, 4108993.3), (443217.2, 4108997.2), (443206.9, 4109007.0), (443197.6, 4109021.6), (443191.2, 4109040.1), (443188.8, 4109065.5), (443188.8, 4109098.7), (443193.7, 4109113.3), (443201.0, 4109127.0)])))]   # two more shapes he drew, on version 9 (metres)
DRAWN16 = [                                                                                                                           # 13 more he drew on version 16 (picture pixels, as drawn), the school as one block, and the round corner of the university
    ('office', [(3694, 2087), (3795, 2091), (3789, 2191), (3712, 2186)]), ('office', [(3717, 2201), (3787, 2202), (3778, 2341), (3748, 2347)]), ('office', [(3840, 2097), (3902, 2101), (3898, 2194), (3834, 2192)]), ('office', [(3913, 2285), (3953, 2299), (3960, 2443), (3906, 2438)]),
    ('office', [(3823, 2447), (3888, 2452), (3884, 2540), (3819, 2537)]), ('office', [(3907, 2566), (3973, 2564), (3981, 2634), (3916, 2638)]), ('office', [(3909, 2459), (3978, 2458), (3987, 2477), (3992, 2500), (3993, 2521), (3985, 2539), (3979, 2545), (3907, 2541)]),
    ('lab', [(3697, 1553), (3779, 1536), (3794, 1601), (3710, 1617)]), ('lab', [(3643, 1633), (3747, 1641), (3724, 1694), (3639, 1687)]), ('lab', [(3784, 1650), (3816, 1677), (3791, 1735), (3750, 1702)]),
    ('office', [(3874, 1510), (3924, 1495), (3925, 1555), (3884, 1562)]), ('office', [(3881, 1420), (3929, 1411), (3928, 1474), (3880, 1478)]), ('office', [(3751, 1320), (3838, 1295), (3836, 1369), (3772, 1377)])]
DRAWN17 = [                                                                                                                           # drawn on version 17; they take the place of older ones. The round building of the university, crossed out, goes
    ('lab', [(3610, 1332), (3679, 1320), (3676, 1447), (3604, 1464)]), ('lab', [(3559, 1340), (3602, 1336), (3592, 1383), (3558, 1379)]), ('office', [(3749, 1301), (3837, 1280), (3837, 1369), (3772, 1377)]), ('office', [(3746, 1801), (3808, 1788), (3808, 1847), (3746, 1845)]),
    ('office', [(3767, 1863), (3808, 1866), (3802, 1947), (3762, 1945)]), ('office', [(3847, 1999), (3907, 1986), (3905, 2042), (3844, 2041)]), ('office', [(3909, 2459), (3979, 2459), (3978, 2544), (3907, 2541)]), ('uni', [(3585, 2566), (3638, 2559), (3656, 2661), (3608, 2671)])]
SCH17 = [(3692, 1313), (3737, 1303), (3758, 1423), (3697, 1437)]
CORNER8 = (3764, 1929), (3764, 1945), (3799, 1946)                                                                                    # and one corner to make square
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
    car['field street'] = LineString(fillet([(443330, 4108860), (443176, 4108985), (443176, 4110420)], {1: 90} if V10 else {}))
    car['east street'] = soft([(443726, 4109021), (443785, 4109200), (443742, 4109420), (443738, 4109610), (443800, 4109760), (443812, 4109953)])
    car['student street'] = LineString([(443952, 4109021), (443908, 4108700), (443862, 4108420), (443800, 4108150)])
    car['dead end 8'] = LineString([(443934, 4108890), (443968, 4108885)]); car['dead end 10'] = LineString([(443914, 4108745), (443942, 4108747)])
    lane = {}                                                                                                                       # brick, no cars
    for k, y in enumerate((4109160, 4109290, 4109610, 4109745, 4110045, 4110335)):
        a, b = mx(y, -330), mx(y, 210); lane['b%d' % k] = LineString([(max(443176, a[0]), y + 18), (b[0], y - 12)])
    for k, (x, y) in enumerate(((441964, 4110465), (442215, 4110524), (442471, 4110600))):
        t = np.dot(np.array([x, y]) - P0, u); lane['n%d' % k] = LineString([(x, y), edge(t, -7)])
    lane['e0'] = LineString([(443775, 4109185), (443986, 4109169)] if V10 else [(443770, 4109185), (443993, 4109102)]); lane['e1'] = LineString([(443740, 4109372), (444035, 4109352)])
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
    if V10:                                                                                                                          # owner, 29 Dec 2026: channel 3 goes; channel 2 waters the east park and comes back to channel 1 beside the cross street, so no water stands still
        c1 = cross[1]; x0 = lambda q: q[0]; t = [q for q in max(lines(c1.parallel_offset(17, 'right')), key=lambda z: z.length).coords]; t = LineString(sorted(t)); far = t.intersection(LineString([(443770, 4109700), (443770, 4110100)])); j = t.intersection(W[1]); j = min(getattr(j, 'geoms', [j]), key=lambda q: -q.x) if not j.is_empty else nearest_points(W[1], t)[0]
        W[2] = LineString(list(soft([st[1], (443712, 4109060), (443755, 4109200), (443706, 4109420), (443706, 4109610), (443765, 4109760), (far.x, far.y)]).coords) + list(substring(t, t.project(j), t.project(far)).coords)[::-1][1:]); W[2] = LineString(list(W[2].coords)[:-1] + [(j.x, j.y)]); W = {1: W[1], 2: W[2], 3: W[4]}; pond = {1: pond[1]}
    sq = [translate(rotate(box(-30, -32, 30, 32), -3.4), *mx(y, 52)) for y in (4109120, 4109770, 4110392)]                           # squares at the three stops
    return dict(car=car, lane=lane, field=fl, water=W, pond=pond, squares=sq)
def build(A, main, cross, walks, hang, base, NT):
    """Every area its own type (town_types.py). Returns the groups [(kind, name of the type, group)] and the schools."""
    from shapely.prepared import prep
    hard = U([main.buffer(20, cap_style=2)] + [c.buffer(11) for c in cross] + [l.buffer(9, cap_style=2) for l in NT['car'].values()] + [l.buffer(6, cap_style=2) for l in NT['lane'].values()] + [w.buffer(8) for w in walks] + [w.buffer(5) for w in NT['water'].values()] + [h.buffer(12) for h in hang] + [s.buffer(4) for s in NT['squares']] + [p.buffer(6) for p in NT['pond'].values()] + [bridge0(walks[0])[k].buffer(8) for k in (0, 1)] + [translate(rotate(box(-w / 2, -22, w / 2, 22), a), x, y) for x, y, w, a in WORDS])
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
    # the middle and the university (owner, 28 Dec 2026): big closed blocks, every one its own shape (TT.BIG); the fingers of version 6 are in the git history
    seen = {}
    def chunks(z, kind, a, i, gap=20, most=99):
        P = rotate(z.buffer(-3).difference(hard).difference(U(done).buffer(gap) if done else Point(0, 0).buffer(.1)), -a, origin=(0, 0)); ms = rotate(main, -a, origin=(0, 0)); names = list(TT.BIG); n = 0; used = seen.setdefault(kind, {})
        while n < most:
            hit = None; ps = [q for q in parts(P) if q.area > 1900]
            for A0 in (6500, 4800, 3400, 2500, 1900):                                                                                  # the largest size that still fits, the next shape of the list first
                for nm in sorted(names[i % 7:] + names[:i % 7], key=lambda q: used.get(q, 0)):
                    for w, d in sorted(((w, d) for w in range(125, 47, -8) for d in range(125, 47, -8) if max(w, d) / min(w, d) < 1.75), key=lambda t: -t[0] * t[1]):
                        t = TT.BIG[nm](w, d); g = U([q for q, _ in t['b']])
                        if not A0 <= g.area <= 9500: continue
                        for q in ps:
                            x0, y0, x1, y1 = q.bounds
                            if x1 - x0 < w or y1 - y0 < d or q.area < g.area: continue
                            pq = prep(q); hs = [(x, y) for x in np.arange(x0 + w / 2, x1 - w / 2 + .1, 5) for y in np.arange(y0 + d / 2, y1 - d / 2 + .1, 5) if pq.covers(translate(g, x, y))]
                            if hs: x, y = min(hs, key=lambda h: (round(translate(g, *h).distance(ms) / 6), h[0])); hit = (nm, t, g, x, y); break
                        if hit: break
                    if hit: break
                if hit: break
            if not hit: break
            nm, t, g, x, y = hit; used[nm] = used.get(nm, 0) + 1; p = rotate(Point(x, y), a, origin=(0, 0)); place(kind, nm, t, a, p.x, p.y); P = P.difference(translate(g, x, y).buffer(gap)); i = names.index(nm) + 1; n += 1
        return i
    i = 0
    for z in sorted(cells(parts(A['Offices, shops below']), cut), key=lambda z: z.centroid.y): i = chunks(z, 'office', 86.6, i)
    i = 2
    for z in sorted(cells(parts(A['Labs']), cut), key=lambda z: z.centroid.y): i = chunks(z, 'lab', 86.6, i)
    i = 0
    for z in sorted(cells(parts(A['University']), cut), key=lambda z: z.centroid.y): fill(z, 'uni', -10, [('pond house', TT.pondhouse(), 0)] if i == 0 else [('crescent', TT.crescent(50, 14), 0)], 18, most=1); i = chunks(z, 'uni', -10, i)
    # version 8: his own shapes take the place of the blocks under them; the two brick lanes he crossed out leave the university
    uz = U(parts(A['University']))
    for k_, l in list(NT['lane'].items()):
        if l.intersection(uz).length > 30: NT['lane'][k_] = (lambda d: max(getattr(d, 'geoms', [d]), key=lambda q: q.length))(l.difference(uz.buffer(2))); print('lane', k_, 'cut from %.0f to %.0f m' % (l.length, NT['lane'][k_].length))
    free = U([main.buffer(20, cap_style=2)] + [c.buffer(9) for c in cross] + [l.buffer(8, cap_style=2) for l in NT['car'].values()] + [l.buffer(5, cap_style=2) for l in NT['lane'].values()] + [w.buffer(5) for w in walks] + [w.buffer(4) for w in NT['water'].values()] + [q.buffer(2) for q in NT['squares']])
    mine = [(k_, Polygon([FIG(*c) for c in p_]).buffer(0)) for k_, p_ in DRAWN8]; new = [(k_, Polygon(p_)) for k_, p_ in DRAWN10] if V10 else []; _pg = lambda L: [(k_, Polygon([FIG(*c) for c in p_])) for k_, p_ in L]; d17 = _pg(DRAWN17) if V10 else []; d16 = [m for m in _pg(DRAWN16) if not any(m[1].intersection(n).area > .2 * m[1].area for _, n in d17)] + d17 if V10 else []; new = [m for m in new if not any(m[1].intersection(n).area > .2 * m[1].area for _, n in d16)] + d16; mine = [m for m in mine if not any(m[1].intersection(n).area > .2 * m[1].area for _, n in new)] + new; whole = lambda q: U([g.buffer(.02, join_style=2) for g, _ in q['b']]); c3 = Polygon([FIG(*c) for c in CORNER8]); keep = []
    for k_, nm, q in out:
        g = whole(q)
        if V10 and nm == 'crescent': continue
        if k_ in ('office', 'lab', 'uni') and any(g.intersection(m).area > .2 * g.area for _, m in mine): print('replaced', k_, nm, round(g.area)); continue
        if k_ == 'office' and g.distance(c3) < 3 and nm != 'corner': g = max(parts(g.union(c3.buffer(1.5, join_style=2)).buffer(6, join_style=2).buffer(-6, join_style=2).difference(free)), key=lambda z: z.area); q = TT.T([(g, 4)]); nm = 'drawn'; print('corner', round(g.area))
        if V10 and k_ in ('office', 'lab', 'uni') and nm in TT.BIG:                                                                  # plain blocks: no small teeth, one height
            bf = lambda z, d: z.buffer(d, join_style=2); g = bf(bf(bf(g, 7), -14), 7); g = max(parts(g.difference(free)), key=lambda z: z.area); q = {**TT.T([(g, round(sum(z.area * f for z, f in q['b']) / sum(z.area for z, f in q['b'])))]), 'tree': q['tree']}
        keep.append((k_, nm, q))
    for n_, (k_, nm, q) in enumerate(keep if V10 else []):                                                                               # blocks still with teeth become the plain rectangle around them
        g = whole(q)
        if k_ not in ('office', 'lab', 'uni') or nm in ('crescent', 'pond house') or len(g.simplify(1).exterior.coords) < 9: continue
        r = g.minimum_rotated_rectangle; z = U(parts(A[{'office': 'Offices, shops below', 'lab': 'Labs', 'uni': 'University'}[k_]])).buffer(1)
        if g.area < .68 * r.area: print('teeth stay', k_, nm, round(g.area / r.area, 2)); continue
        h = max(parts(r.intersection(z).difference(free).difference(U([whole(o[2]) for m_, o in enumerate(keep) if m_ != n_] + [m for _, m in mine]).buffer(10, join_style=2))), key=lambda t: t.area).simplify(1.5)
        print('plain', k_, nm, round(g.area), 'to', round(h.area), 'corners', len(h.exterior.coords) - 1); keep[n_] = (k_, nm, {**TT.T([(h, max(f for _, f in q['b']))]), 'tree': q['tree']})
    rest = U([whole(q) for _, _, q in keep]).buffer(10)
    for k_, m in mine:
        g = max(parts(m.difference(free).difference(rest)), key=lambda z: z.area); h = scale(g, .62, .62, origin=(g.centroid.x, g.centroid.y)); r = g.minimum_rotated_rectangle.exterior.coords; thin = min(math.dist(r[0], r[1]), math.dist(r[1], r[2])) < 62
        print('drawn', k_, 'asked m2', round(m.area), 'built', round(g.area)); keep.append((k_, 'drawn', TT.T([(g, 4)] if V10 or thin or not g.contains(h) else [(g.difference(h), 3), (h, 4)])))
    out = keep; pub = []
    for n, x, y, a, t in (('School', 443385, 4110668, 12.6, TT.aitch(60, 50)), ('School', 443922, 4109516, -8, TT.ell(72, 58, 14))): q = TT.T([(Polygon([FIG(*c) for c in SCH17]).difference(free), 2)]) if V10 and y > 4110000 else TT.put(t, a, x, y); pub.append((U([g for g, _ in q['b']]), n)); print(n, 'over streets m2 %.0f' % pub[-1][0].intersection(hard).area)
    return out, pub
BR18 = [(3583, 1847), (3730, 1818), (3742, 1857), (3675, 1869), (3676, 1911), (3590, 1929)]                                          # the building on columns as he drew it on version 18: over the green walk and the brick lane
def bridge(walk):                                                                                                                    # the building, the brick ground under it, its columns (a grid of about 14 m, schematic)
    if not V10: return (*bridge0(walk), [])
    g = Polygon([FIG(*c) for c in BR18]); c = g.exterior.coords; a = math.degrees(math.atan2(c[1][1] - c[0][1], c[1][0] - c[0][0])); r = rotate(g, -a, origin=c[0]); x0, y0, x1, y1 = r.bounds; n = lambda d: max(1, round(d / 14)); q = r.buffer(-3, join_style=2); nx, ny = n(x1 - x0 - 8), n(y1 - y0 - 8)
    return g, g.buffer(9, join_style=2), [p for i in range(nx + 1) for j in range(ny + 1) for p in [rotate(Point(x0 + 4 + (x1 - x0 - 8) * i / nx, y0 + 4 + (y1 - y0 - 8) * j / ny), a, origin=c[0])] if g.buffer(-3, join_style=2).contains(p)]
def bridge0(walk):                                                                                                                    # the building on columns over the green walk, where he put the pin
    x, y = FIG(3632.6, 1913.5); p = walk.interpolate(walk.project(Point(x, y))); q = walk.interpolate(walk.project(Point(x, y)) + 5); a = math.degrees(math.atan2(q.y - p.y, q.x - p.x)); f = lambda w, d: translate(rotate(box(-d / 2, -w / 2, d / 2, w / 2), a, origin=(0, 0)), p.x, p.y)
    return f(118, 24), f(80, 104)
