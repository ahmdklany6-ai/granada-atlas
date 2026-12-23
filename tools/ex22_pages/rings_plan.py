"""Exercise 2.2 · The base stays whole and the city grows around it in rings (owner, 22–23 Dec 2026): the plan geometry of rings_city.py.
Agreed rules: a belt around the base with only public places, shops and parks; the further out, the higher, always under the flight
ceiling (flight_ceiling.py, RD 118/2019, approximate); metro above and right of the base; a bike ring; river and park.
Method: ring streets are parallels of the base outline, cross streets stand square to it (blocks about 60 × 100 m, as measured in the towns);
only land without buildings; only within a walk of a metro stop; green fingers of fields keep the towns apart; the new metro is the cheapest
path close to the belt that touches no building.
env CEILW = npz of flight_ceiling.py for 440000,4106000,446600,4112600"""
from skeleton_45 import *
import numpy as np, shapely
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.ndimage import gaussian_filter1d
from shapely.ops import substring
_c = np.load(os.environ['CEILW']); ceil_ = lambda x, y: float(_c['A'][int(round((y - _c['ys'][0]) / 20)), int(round((x - _c['xs'][0]) / 20))])
HULL_ = BASE.convex_hull.buffer(-60).buffer(60); RING = lambda d: LineString(HULL_.buffer(d, 64).exterior.coords)
FAR = box(440500, 4106850, 445500, 4111900)
MAJ = [(p, l) for p, g in load('streets_major.json') for l in lin(g.intersection(FAR))]; HW = lambda p: str(p.get('hw') or p.get('highway') or p.get('k') or '')
AUTO = unary_union([l for p, l in MAJ if HW(p).startswith(('motorway', 'trunk'))]); ROAD = unary_union([l for p, l in MAJ if not HW(p).startswith(('motorway', 'trunk'))])
TWN = unary_union([q for q in polys(BLD.difference(BASE).buffer(26).buffer(-14)) if q.area > 2500]); PARK = DIL.buffer(120).intersection(HULL_.buffer(330)).union(DIL.buffer(70)).difference(BASE)
FREE = HULL_.buffer(960).intersection(FAR).difference(unary_union([BASE.buffer(4), TWN.buffer(8), AUTO.buffer(45), PARK])).buffer(-20).buffer(20)
import time; _t0 = time.time(); tick = lambda n: print("   %s %.0f s" % (n, time.time() - _t0))
# ---- the new metro: from San Cayetano down the right side, round the south tip and along the belt to Los Chopos
CS = 10; gx = np.arange(440600, 445200, CS); gy = np.arange(4107300, 4111200, CS); GX, GY = np.meshgrid(gx, gy); nx = len(gx)
dist = shapely.distance(HULL_, shapely.points(GX, GY)); _B = BLD.difference(BASE); _pr = lambda g: (shapely.prepare(g), g)[1]; _b2, _b4, _b9, _rd = [_pr(_B.buffer(v)) for v in (2, 4, 9)] + [_pr(ROAD.buffer(9))]; onroad = shapely.contains_xy(_rd, GX, GY); bad = shapely.contains_xy(BASE.buffer(1), GX, GY) | shapely.contains_xy(_b4, GX, GY) | shapely.contains_xy(_b9, GX, GY) & ~onroad; wat = shapely.contains_xy(DIL.buffer(12), GX, GY)
D0 = 262; cost = 1 + np.minimum(np.abs(dist - D0) / 55, 6) * np.where(GX > 443850, .12, 1) + 25 * wat; cost = np.where(onroad, np.minimum(cost, 2.5), cost); cost[wat & (GX < 441900)] = 400; cost[bad] = 15; cost[shapely.contains_xy(BASE.buffer(1), GX, GY)] = 400; cost[shapely.contains_xy(_b4, GX, GY)] = 4000; idx = np.arange(cost.size).reshape(cost.shape); ii, jj, ww = [], [], []
for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1), (1, 2), (2, 1), (1, -2), (2, -1)):
    a = idx[:cost.shape[0] - dy, max(0, -dx):cost.shape[1] - max(0, dx)]; b = idx[dy:, max(0, dx):cost.shape[1] - max(0, -dx)]; ii.append(a.ravel()); jj.append(b.ravel()); ww.append(((cost.ravel()[a] + cost.ravel()[b]) / 2 * math.hypot(dx, dy)).ravel())
GG = coo_matrix((np.concatenate(ww), (np.concatenate(ii), np.concatenate(jj))), shape=(cost.size,) * 2).tocsr(); node = lambda p: idx[int(round((p[1] - gy[0]) / CS)), int(round((p[0] - gx[0]) / CS))]
def path(a, b):
    _, pr = dijkstra(GG, directed=False, indices=node(a), return_predecessors=True); k = node(b); o = [k]
    while o[-1] != node(a): o.append(pr[o[-1]])
    return [(GX.ravel()[i], GY.ravel()[i]) for i in o[::-1]]
def path_smooth(c, sg=7):
    l = LineString(c); n = int(l.length / 10); p = np.array([l.interpolate(t, normalized=True).coords[0] for t in np.linspace(0, 1, n)]); q = np.c_[gaussian_filter1d(p[:, 0], sg, mode='nearest'), gaussian_filter1d(p[:, 1], sg, mode='nearest')]; q[0], q[-1] = p[0], p[-1]; return LineString(q)
J0 = L1.interpolate(L1.project(Point(444250, 4110985))); END_ = min(STOPS, key=lambda q: q.x); via = [(J0.x, J0.y), tuple(shapely.shortest_line(ROAD, Point(444110, 4109900)).coords[0]), (443790, 4107960), (442450, 4108950), (441410, 4109850), (441060, 4110110), (END_.x, END_.y)]
pc = [];
for a, b in zip(via, via[1:]): pc += path(a, b)[(1 if pc else 0):]
for sg in (9, 6, 4, 2.5, 1.5, 1):
    MET2 = path_smooth(pc, sg); hit = BLD.intersection(MET2.buffer(4)).area
    if hit < 1: break
def push(l, g, d0):
    """slide a line sideways until it keeps d0 metres from every building; in a narrow street it ends in the middle"""
    p = np.array(LineString(l).segmentize(6).coords); tr = shapely.STRtree(g); best = (9e9, p)
    for it in range(260):
        P_ = shapely.points(p); mv = np.zeros_like(p); w = np.zeros(len(p)); a, b = tr.query(P_, predicate='dwithin', distance=d0)
        sl = shapely.get_coordinates(shapely.shortest_line(np.array(g, dtype=object)[b], P_[a])).reshape(-1, 2, 2); v = sl[:, 1] - sl[:, 0]; d = np.hypot(*v.T); ok = d > .01
        bad_ = (np.maximum(0, d0 - .4 - d) ** 2).sum()
        if bad_ < best[0]: best = (bad_, p.copy())
        if bad_ == 0: break
        np.add.at(mv, a[ok], (v[ok] / d[ok][:, None]) * (d0 + .2 - d[ok])[:, None] * .5); q = p + mv; f = .12 if it < 200 else 0; q[1:-1] = (1 - f) * q[1:-1] + f * (q[:-2] + q[2:]) / 2; q[0], q[-1] = p[0], p[-1]; p = q
    return LineString(best[1])
MET2 = push(MET2, polys(_B), 4.8); hit = BLD.intersection(MET2.buffer(4)).area
[print('  hit at', [round(v) for v in g.centroid.coords[0]], round(g.area)) for g in polys(BLD.intersection(MET2.buffer(4)))]; print('new metro %.0f m, smoothing %s, houses hit %.0f m2, inside the base %.0f m' % (MET2.length, sg, hit, MET2.intersection(BASE).length))
tick(' cells b')
# ---- cells between ring streets and cross streets
RD = [(192, 246, 'belt'), (276, 372, 1), (382, 440, 1), (462, 556, 2), (566, 662, 2), (676, 772, 3), (782, 878, 3)]; REF = RING(480); CELL = []
def ray(s): q = REF.interpolate(s % REF.length); n = shapely.shortest_line(HULL_, q).coords[0]; u = np.array([q.x - n[0], q.y - n[1]]); return np.array(n), u / np.linalg.norm(u)
N_ = int(REF.length / 66); SS = [REF.length * i / N_ for i in range(N_ + 1)]
# green fingers: fields that reach the park, one between every two towns
fing = [S((442290, 4109200), (442060, 4108800), (441800, 4108330)), S((443330, 4108300), (443170, 4107900), (443080, 4107500)), S((444000, 4109330), (444420, 4109230), (444760, 4109020))]
FI = unary_union([q.buffer(62) for q in fing]); STR = unary_union([BLD.difference(BASE).buffer(7), ROAD.buffer(9), AUTO.buffer(45), MET2.buffer(12), FI])
for a, b, r in RD:
    for i in range(N_):
        for (s0, s1) in ([(SS[i], SS[i + 1])] if np.linalg.norm((ray(SS[i])[0] + ray(SS[i])[1] * b) - (ray(SS[i + 1])[0] + ray(SS[i + 1])[1] * b)) < 104 else [(SS[i], (SS[i] + SS[i + 1]) / 2), ((SS[i] + SS[i + 1]) / 2, SS[i + 1])]):
            t = [ray(s0 + (s1 - s0) * k / 4) for k in range(5)]; w = 9 if i % 5 == 0 else 5
            p = Polygon([n + u * a for n, u in t] + [n + u * b for n, u in t[::-1]])
            if not p.is_valid or p.area < 900: continue
            q = p.intersection(FREE).difference(STR)
            if q.is_empty: continue
            q = big(q).buffer(-w, join_style=2); q = big(q).buffer(-3).buffer(3) if not q.is_empty else q
            if q.is_empty or q.area < 1300 or 4 * math.pi * q.area / q.length ** 2 < .42: continue
            CELL.append([q if q.geom_type == 'Polygon' else big(q), r, i])
tick(' stops, ')
# ---- stops, about every 700 m where people will live or a town is near
def stops():
    o = []; pop = [(c[0].centroid, c[0].area) for c in CELL]
    _bl = polys(BLD); _bc = np.array([(q.centroid.x, q.centroid.y) for q in _bl]); _ba = np.array([q.area for q in _bl]); ds = np.arange(150, MET2.length - 120, 25); near_ = lambda q: _ba[np.hypot(_bc[:, 0] - q.x, _bc[:, 1] - q.y) < 420].sum(); sc = np.array([sum(a for p, a in pop if p.distance(MET2.interpolate(d)) < 420) + .5 * near_(MET2.interpolate(d)) for d in ds])
    for k in np.argsort(-sc):
        if sc[k] > 45000 and all(abs(ds[k] - z) > 640 for z in o) and all(MET2.interpolate(ds[k]).distance(q) > 380 for q in STOPS): o.append(float(ds[k]))
    for _ in range(3):                                                         # no long gap where a town lives beside the line
        z = [0] + sorted(o) + [MET2.length]
        for a, b in zip(z, z[1:]):
            if b - a > 1150:
                c = [q for q in range(len(ds)) if a + 480 < ds[q] < b - 480 and all(MET2.interpolate(ds[q]).distance(w) > 330 for w in STOPS)]
                if c: o.append(float(ds[max(c, key=lambda q: sc[q])])); break
    return sorted(o)
SD = stops(); ST2 = [MET2.interpolate(d) for d in SD]; ALLST = ST2 + list(STOPS); print('new stops', len(SD), [round(b - a) for a, b in zip(SD, SD[1:])])
tick('lambda')
HTF = lambda f: 3 * f + 1.5; out = []; R = []
for q, r, i in CELL:
    d = min(q.centroid.distance(z) for z in ALLST)
    if d > 640: out.append(q); continue                                          # further than about 10 minutes: the fields stay
    h_ = min(ceil_(*c) for c in list(q.exterior.coords)[::3]) - 1; f = {'belt': 2, 1: 3, 2: 4, 3: 6}[r]
    while f > 1 and HTF(f) > h_: f -= 1
    if f < 2: out.append(q); continue
    R.append([q, r, f, d])
grp = polys(unary_union([x[0].buffer(24) for x in R])); keep = [g for g in grp if sum(g.contains(x[0].centroid) for x in R) >= 9 and not (g.centroid.x < 441000 and g.centroid.y < 4110650)]; R = [x for x in R if any(g.contains(x[0].centroid) for g in keep)]
for r in ('belt', 1, 2, 3): z = [x for x in R if x[1] == r]; print('ring', r, 'blocks', len(z), 'floors', {f: sum(x[2] == f for x in z) for f in range(2, 8)}, 'ceiling lowest %.0f m' % min([min(ceil_(*c) for c in list(x[0].exterior.coords)[::3]) for x in z] or [0]))
assert all(HTF(x[2]) <= min(ceil_(*c) for c in list(x[0].exterior.coords)[::3]) - 1 for x in R); assert unary_union([x[0] for x in R]).intersection(BLD).area < 300, unary_union([x[0] for x in R]).intersection(BLD).area
print('built land %.2f km2 of %.2f km2 free, homes about %d' % (sum(x[0].area for x in R) / 1e6, FREE.area / 1e6, sum(x[0].area * .42 * x[2] / 120 for x in R if x[1] != 'belt')))
tick(' one bik')
# ---- one bike loop round the whole base, on the street by the fence and through the river park
cost = 1 + np.minimum(np.abs(dist - 16) / 25, 8) + 60 * wat; cost[bad & ~shapely.contains_xy(BASE.buffer(-1), GX, GY) & ~shapely.contains_xy(_b2, GX, GY)] = 6; cost[shapely.contains_xy(BASE.buffer(2), GX, GY) | shapely.contains_xy(_b2, GX, GY)] = 5000
ww = []
for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1), (1, 2), (2, 1), (1, -2), (2, -1)):
    a = idx[:cost.shape[0] - dy, max(0, -dx):cost.shape[1] - max(0, dx)]; b = idx[dy:, max(0, dx):cost.shape[1] - max(0, -dx)]; ww.append(((cost.ravel()[a] + cost.ravel()[b]) / 2 * math.hypot(dx, dy)).ravel())
GG = coo_matrix((np.concatenate(ww), (np.concatenate(ii), np.concatenate(jj))), shape=(cost.size,) * 2).tocsr()
_ex = LineString(BASE.exterior.coords); ok_ = cost < 20; oy, ox = np.nonzero(ok_); fr_ = np.c_[gx[ox], gy[oy]]; lp = [tuple(fr_[np.argmin(np.hypot(*(fr_ - np.array(c)).T))]) for c in ((441800, 4110432), (443300, 4110790), (444130, 4110300), (444010, 4109300), (443830, 4108120), (442700, 4109020), (441460, 4110260))]; lp.append(lp[0]); lc = []
for a, b in zip(lp, lp[1:]): lc += path(a, b)[(1 if lc else 0):]
LOOP = push(path_smooth(lc, .8), polys(_B) + polys(BASE.buffer(-1)), 2.4); print('bike loop %.0f m, houses hit %.0f m2, inside the base %.0f m' % (LOOP.length, BLD.difference(BASE).intersection(LOOP.buffer(1.5)).area, LOOP.intersection(BASE.buffer(-1)).length))
