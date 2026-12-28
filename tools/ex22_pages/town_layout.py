"""Unit 03: streets, water and buildings of alternative 1 (owner's notes in the Map Studio, 28 Dec 2026). EPSG:25830, metres; everything schematic.
Learned from Adlershof (small blocks, a lane every 100-150 m, glass labs between solid wings) and Wageningen (a ditch beside every field lane, brick campus street), made the Granada way: patio blocks, arcades, squares, acequias.
The north homes stand at the angle of the three blocks the owner drew, the others with the long side to the south, so that the winter sun gets in; every patio has two gates and every row has gaps, so that the summer wind (ERA5 2015-2024: 74 % of summer daytime hours from the W and NW) blows through.
The gaps are at least 24 m: at noon on 21 December (sun 29.4 degrees high at 37.15 N) a building of 4 floors, 13.2 m, throws a shadow of 23.4 m. Water runs by gravity, checked on MDT25. No building has more than 4 floors."""
import math, os, numpy as np
from shapely.geometry import box, LineString, Point, Polygon
from shapely.ops import unary_union as U, substring, nearest_points
from shapely.affinity import rotate, translate
parts = lambda g: [z for z in getattr(g, 'geoms', [g]) if z.geom_type == 'Polygon' and z.area > 1]
def soft(p):                                                                                                                         # corners rounded, ends kept
    for _ in range(3): p = [p[0]] + [tuple((1 - t) * a[k] + t * b[k] for k in (0, 1)) for a, b in zip(p, p[1:]) for t in (.25, .75)] + [p[-1]]
    return LineString(p)
lines = lambda g: [z for z in getattr(g, 'geoms', [g]) if z.geom_type == 'LineString' and z.length > 12]
FIG = lambda x, y: (438560 + x * 8410 / 6500, 4112450 - y * 8410 / 6500)                                                              # pixel of the picture in the Map Studio (6500 wide) -> metres
DRAWN = [[(3489, 1360), (3507, 1384), (3463, 1430), (3437, 1405)], [(3348, 1533), (3311.5, 1501), (3404.8, 1447), (3426, 1484)], [(3236.5, 1415), (3280, 1451.5), (3222, 1519.5), (3175.3, 1475.7)]]     # the three blocks he drew
NSCH = box(443330, 4110500, 443440, 4110800); ESCH = rotate(box(443852, 4109442, 443998, 4109566), -8)                               # land of the schools
WORDS = [(442085, 4110372, 170, 12.6), (443866, 4109655, 150, 0), (443338, 4110230, 120, 3), (443655, 4109330, 200, -82), (443262, 4109250, 230, -78)]                                               # room for the names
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
def shape_(kind, w, d, dep):
    q = box(-w / 2, -d / 2, w / 2, d / 2); glass = []
    if kind == 'lab':
        g = [box(-w / 2, -d / 2, w / 2, -d / 2 + 14)]; t = 15; k = 3 if w > 70 else 2; st = (w - t) / (k - 1); g += [box(-w / 2 + i * st, -d / 2, -w / 2 + i * st + t, d / 2) for i in range(k)]
        glass = [box(-w / 2 + i * st + t, -d / 2 + 14, -w / 2 + (i + 1) * st, d / 2 - 12) for i in range(k - 1)]; g = U(g)
    elif kind in ('student', 'uni'): g = q.difference(box(-w / 2 + dep, -d / 2 + dep, w / 2 - dep, d / 2 + 1))
    else:
        g = q.difference(q.buffer(-dep, join_style=2)) if min(w, d) > 2 * dep + 11 else q
        if g.area < q.area - 5: g = g.difference(box(-5, -d / 2 - 1, 5, -d / 2 + dep + 1)).difference(box(-5, d / 2 - dep - 1, 5, d / 2 + 1))            # a gate on both sides: the wind goes through the patio
    return g, glass
def build(A, main, cross, walks, hang, base, NT):
    hard = U([main.buffer(20, cap_style=2)] + [c.buffer(12) for c in cross] + [l.buffer(10, cap_style=2) for l in NT['car'].values()] + [l.buffer(6, cap_style=2) for l in NT['lane'].values()] + [w.buffer(9) for w in walks] + [w.buffer(5) for w in NT['water'].values()] + [h.buffer(12) for h in hang] + [s.buffer(4) for s in NT['squares']] + [p.buffer(6) for p in NT['pond'].values()] + [bridge(walks[0])[k].buffer(8) for k in (0, 1)])
    hard = U([hard] + [translate(rotate(box(-w / 2, -22, w / 2, 22), a), x, y) for x, y, w, a in WORDS]); out = []; done = []; glass = []; PUB = []
    def put(kind, x, y, ang, w, d, dep):
        g, gl = shape_(kind, w, d, dep); f = lambda s: translate(rotate(s, ang, origin=(0, 0)), x, y); out.append((f(g), kind, w, d)); glass.extend(f(z) for z in gl)
    def fill(z, ang, sizes, gap, kind, dep, edge=5, step=5):
        free = z.buffer(-edge).difference(hard); c = z.centroid; fr = rotate(free, -ang, origin=c)
        for w, d in sizes:
            x0, y0, x1, y1 = fr.bounds
            for y in np.arange(y0 + d / 2, y1 - d / 2 + 1, step):
                for x in np.arange(x0 + w / 2, x1 - w / 2 + 1, step):
                    if not fr.covers(box(x - w / 2, y - d / 2, x + w / 2, y + d / 2)): continue
                    r = rotate(box(x - w / 2, y - d / 2, x + w / 2, y + d / 2), ang, origin=c)
                    if any(r.distance(o) < gap for o in done if abs(o.centroid.x - r.centroid.x) < 190): continue
                    done.append(r); p = r.centroid; put(kind, p.x, p.y, ang, w, d, dep)
    for k, D in enumerate(DRAWN):                                                                                                    # his own blocks first, squared
        r = Polygon([FIG(*p) for p in D]).minimum_rotated_rectangle; c = list(r.exterior.coords); e = sorted(((math.dist(c[i], c[i + 1]), i) for i in range(4)), reverse=True)[0][1]; a = math.degrees(math.atan2(c[e + 1][1] - c[e][1], c[e + 1][0] - c[e][0])) % 180; w, d = sorted((math.dist(c[0], c[1]), math.dist(c[1], c[2])), reverse=True)
        r = r if not r.intersects(hard) else r; print('drawn block', k, 'angle %.0f' % a, '%.0f x %.0f m' % (w, d), 'on a street, m2 %.0f' % r.intersection(hard).area); done.append(r); put('home', r.centroid.x, r.centroid.y, a, w, d, 12)
    fill(A['Homes north'], 40, ((96, 56), (74, 50), (52, 40)), 27, 'home', 12)
    ob = [z for z in parts(A['Offices, shops below'])]; mA = 86.6
    for z in ob: fill(z, mA, ((104, 84), (92, 62), (72, 50), (50, 40)), 24, 'office', 15, 3)
    for z in parts(A['Labs']): fill(z, mA + 90 if z.centroid.x < 443560 else mA - 90, ((84, 74), (72, 58), (52, 46)), 24, 'lab', 15)
    for z in parts(A['University']): fill(z, mA + 0, ((110, 88), (84, 62), (60, 44)), 26, 'uni', 16)
    for z in parts(A['Homes']): fill(z, -14 if z.centroid.y > 4110350 else 9, ((92, 54), (70, 48), (48, 38)), 27, 'home', 12)
    for z in parts(A['Student homes, cafés below']): fill(z, 12, ((96, 46), (72, 44), (50, 40)), 27, 'student', 12)
    PUB += [('School', 443385, 4110668, 12.6, 78, 62), ('School', 443922, 4109516, -8, 74, 62)]
    pub = []
    for n, x, y, a, w, d in PUB: g, _ = shape_('home', w, d, 13 if w > 60 else 11); pub.append((translate(rotate(g, a, origin=(0, 0)), x, y), n)); print(n, 'over streets m2 %.0f' % pub[-1][0].intersection(hard).area, 'over buildings %.0f' % sum(pub[-1][0].intersection(o).area for o in done))
    return out, glass, pub
def bridge(walk):                                                                                                                    # the building on columns over the green walk, where he put the pin
    x, y = FIG(3632.6, 1913.5); p = walk.interpolate(walk.project(Point(x, y))); q = walk.interpolate(walk.project(Point(x, y)) + 5); a = math.degrees(math.atan2(q.y - p.y, q.x - p.x)); f = lambda w, d: translate(rotate(box(-d / 2, -w / 2, d / 2, w / 2), a, origin=(0, 0)), p.x, p.y)
    return f(118, 24), f(80, 104)
