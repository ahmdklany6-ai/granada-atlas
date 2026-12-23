"""Exercise 2.2 · All the base, steps 5 and 6: blocks and density (owner's go-ahead 22 Dec 2026). Same usage as bone_all_base.py.
Block size is measured (OSM streets + footprints within 900 m of the base): Churriana 171 blocks, median 61 × 113 m; Armilla 269 blocks, 45 × 100 m.
Local streets: evenly spaced lines in a direction field made of the fall of the land and the main streets; the first ones start at the
real streets of Churriana and Armilla that end at the fence. Density: by walk along the final streets; beyond 10 minutes the land stays open."""
from bone_centres import *
from shapely.ops import polygonize, nearest_points
from shapely.strtree import STRtree
from shapely.prepared import prep
FRONT = os.environ.get('FRONT') == '1'                                             # owner, 23 Dec: the Churriana edge becomes a shopping front with a metro in it
_x = list(BASE.exterior.coords); _r = LineString(_x); _a, _b = sorted((_r.project(Point(441482, 4110345)), _r.project(Point(max(WEST.exterior.coords, key=lambda c: c[0] + 3 * c[1])) if HALF else Point(443560, 4110812))))
EDGE = min((substring(_r, _a, _b), LineString(list(substring(_r, _b, _r.length).coords) + list(substring(_r, 0, _a).coords)[1:])), key=lambda l: l.length)
EDGE = EDGE if EDGE.coords[0][0] < EDGE.coords[-1][0] else LineString(list(EDGE.coords)[::-1])
MW_, FD = 24, 42                                                                     # metro street and depth of the front, metres
FLINE = EDGE.simplify(4).parallel_offset(MW_ + FD + 6, 'right'); FLINE = max(lin(FLINE), key=lambda q: q.length).intersection(BASE)
# ---- land that can take blocks
CAMPUS = unary_union([q for q in polys(OLDB) if q.area > 150 and q.distance(Point(443930, 4110250)) < 420]).buffer(45).buffer(-28).intersection(BASE)
WATERG = unary_union([v.buffer(38) for v in VAL] + [CH.buffer(28)]); PARKR = PARK0.buffer(12)
DEV = BASE.buffer(-4).difference(unary_union([WATERG, PARKR, CAMPUS, HILL, RL.buffer(24, cap_style=2)])).buffer(-6).buffer(6); DEV = DEV.difference(EDGE.buffer(MW_ - 6)) if FRONT else DEV; DEV = unary_union([q for q in polys(DEV) if q.area > 6000]); pD = prep(DEV)
FA = [LK[1][2], LK[2][2], LK[5][2]] + [l for l in lin(CH.buffer(28).boundary)]; FB = [LK[0][2], LK[3][2], LK[4][2]] + [l for v in VAL for l in lin(v.buffer(38).boundary)]
mains = (lin(FLINE) if FRONT else []) + [q for *_, q, _k in LK] + [LineString(BASE.exterior.coords)]
SMP = []; ANG = []
for q in mains:
    for d in np.arange(0, q.length, 25):
        a, b = q.interpolate(d).coords[0], q.interpolate(min(d + 8, q.length)).coords[0]; SMP.append(a); ANG.append(math.atan2(b[1] - a[1], b[0] - a[0]))
SMP, ANG = np.array(SMP), np.array(ANG); tS = cKDTree(SMP)
def field(x, y):
    g = grad(x, y); th = math.atan2(-g[0], g[1]); z = .9 * np.exp(4j * th); d, i = tS.query((x, y), k=24); w = 2.6 * np.exp(-(d / 150) ** 2) / 4; z = z + (w * np.exp(4j * ANG[i])).sum(); return np.angle(z) / 4
class Fam:
    def __init__(s, old): s.p = [np.array(q.interpolate(d).coords[0]) for q in old for d in np.arange(0, q.length, 9)]; s.t = cKDTree(s.p); s.new = []; s.old = old
    def d(s, p): return s.t.query(p)[0]
    def add(s, l): s.p += [np.array(l.interpolate(d).coords[0]) for d in np.arange(0, l.length + 4, 9)]; s.t = cKDTree(s.p); s.new.append(l)
def trace(p0, fam, vert, dt):
    out = []; g = grad(*p0); g = -g / (np.linalg.norm(g) + 1e-9); ax = g if vert else np.array([g[1], -g[0]]); th0 = field(*p0); c0 = [np.array([math.cos(th0 + i * math.pi / 2), math.sin(th0 + i * math.pi / 2)]) for i in range(2)]; ax = max(c0, key=lambda q: abs(q @ ax))
    for sg in (1, -1):
        x, y = p0; u = ax * sg; pts = []
        for k in range(420):
            th = field(x, y); c = [np.array([math.cos(th + i * math.pi / 2), math.sin(th + i * math.pi / 2)]) for i in range(4)]; v = max(c, key=lambda q: q @ u)
            if v @ u < .6: break
            x, y = x + v[0] * 8, y + v[1] * 8; u = v
            if not BXG.contains(Point(x, y)) or not pD.contains(Point(x, y)):
                pts.append((x + v[0] * 14, y + v[1] * 14)); break
            if fam.d((x, y)) < dt: break
            pts.append((x, y))
        out.append(pts)
    c = out[1][::-1] + [tuple(p0)] + out[0]; return LineString(c) if len(c) > 9 else None
def fill(fam, vert, sep, seeds):
    q = [(p, True) for p in seeds]
    k = 0
    def side(l, d):
        a, b = np.array(l.interpolate(d).coords[0]), np.array(l.interpolate(min(d + 6, l.length)).coords[0]); u = b - a; m = np.linalg.norm(u)
        return [] if m < 1e-6 else [tuple(a + s * sep * np.array([-u[1], u[0]]) / m) for s in (1, -1)]
    q += [(z, False) for l in fam.old for d in np.arange(0, l.length, 30) for z in side(l, d)]
    while k < len(q):
        p, real = q[k]; k += 1
        if not pD.contains(Point(p)) or fam.d(p) < sep * (.55 if real else .96): continue
        l = trace(p, fam, vert, sep * .5)
        if l is None or l.length < 70: continue
        fam.add(l); q += [(z, False) for d in np.arange(0, l.length, 30) for z in side(l, d)]
        if k >= len(q): break
val = lambda D_: [v for v in (D_.values() if isinstance(D_, dict) else D_) if isinstance(v, (int, float))]
NGV, EGV = val(NG) + [643, 323, 1078, 1197, 1338, 1397], val(EG)          # real streets of the towns at the fence, metres along it
assert len(NGV) > 12 and len(EGV) > 2
B_, A_ = Fam(FB), Fam(FA)
GR = [(x, y) for x in range(441400, 444250, 40) for y in range(4108050, 4110850, 40) if pD.contains(Point(x, y))]
fill(B_, True, 62, [N(d, 14) for d in sorted(set(NGV))]); fill(A_, False, 112, [E(d, 14) for d in EGV] + [(q[0] - 170, q[1]) for q in DE[4:8] + DE[9:12]])
fill(B_, True, 62, []); fill(B_, True, 62, GR); fill(A_, False, 112, GR)
cut = [l for l in A_.new + B_.new]
lines = unary_union([l for l in cut] + mains[:-1] + OPEN + [LineString(q.exterior.coords) for q in polys(DEV)] + [LineString(r.coords) for q in polys(DEV) for r in q.interiors])
F = [q for q in polygonize(lines) if DEV.contains(q.representative_point())]
def merge(F, amin):
    F = list(F)
    while True:
        i = min(range(len(F)), key=lambda k: min(F[k].area, 6e3 * (4 * math.pi * F[k].area / F[k].length ** 2) + 1200)); q = F[i]
        if q.area > amin and 4 * math.pi * q.area / q.length ** 2 > .3 or len(F) < 3: return F
        best, bl = None, 12
        for j, r in enumerate(F):
            if j != i and r.distance(q) < .5 and r.area + q.area < 15000:
                sh = r.buffer(.6).intersection(q.boundary); w = sh.length
                if any(m.buffer(4).intersection(sh).length > .5 * w for m in mains[:-1]): continue
                if w > bl: best, bl = j, w
        if best is None: F.pop(i); continue
        F[best] = F[best].union(q).buffer(.4).buffer(-.4); F.pop(i)
F = merge(F, 2300)
def split(q):                                                                         # a face left too big is cut across its long side, square to the lines around it
    if q.area < 11500: return [q]
    m = list(q.minimum_rotated_rectangle.exterior.coords); e = [(math.dist(m[i], m[i + 1]), i) for i in (0, 1)]; ln, i = max(e); th = field(q.centroid.x, q.centroid.y); u = np.array(m[i + 1]) - np.array(m[i]); u /= np.linalg.norm(u)
    v = max((np.array([math.cos(th + k * math.pi / 2), math.sin(th + k * math.pi / 2)]) for k in range(4)), key=lambda z: abs(z @ np.array([-u[1], u[0]]))); c = np.array([q.centroid.x, q.centroid.y])
    from shapely.ops import split as cut_
    g = [z for z in cut_(q, LineString([c - v * 900, c + v * 900])).geoms if z.area > 1]
    return [y for z in g for y in split(z)] if len(g) > 1 else [q]
F = merge([z for q in F for z in split(q)], 1900); MAINB = unary_union([q.buffer(11) for *_, q, k in LK if k == 'c'] + [q.buffer(17) for q in MAIN]); SQU = unary_union(SQ)
YARD = unary_union([q for q in polys(KEPTB) if q.centroid.y > 4110120]).convex_hull                # the old base buildings keep their own yards
BL = []
for q in F:
    r = q.buffer(-6, join_style=2).difference(MAINB).difference(SQU.buffer(4)); r = max(polys(r), key=lambda z: z.area) if not r.is_empty else r
    r = r.buffer(-5).buffer(5)
    if not r.is_empty and r.area > 900 and not YARD.contains(r.centroid): BL.append((q, max(polys(r), key=lambda z: z.area)))
# ---- walk on the final streets
net = unary_union([q.boundary for q, _ in BL] + mains[:-1] + OPEN + MAIN + VAL + [CH]); PP, EE = [], []
for l in lin(net):
    n = max(2, int(l.length / 12) + 1); i0 = len(PP); PP += [l.interpolate(t, normalized=True).coords[0] for t in np.linspace(0, 1, n)]; EE += [(i0 + k, i0 + k + 1, l.length / (n - 1)) for k in range(n - 1)]
PP = np.array(PP); tp = cKDTree(PP); EE += [(i, j, max(.01, float(np.hypot(*(PP[i] - PP[j]))))) for i, j in tp.query_pairs(3)]; EE = np.array(EE)
G2 = coo_matrix((EE[:, 2], (EE[:, 0].astype(int), EE[:, 1].astype(int))), shape=(len(PP),) * 2).tocsr()
def wk(src): return dijkstra(G2, directed=False, indices=[i for i, p in enumerate(PP) if src.distance(Point(p)) < 7], min_only=True)
w1, w2 = wk(MAINU), np.minimum(wk(C12), wk(C34)); OLD = unary_union([q for q in polys(NEARB) if q.distance(BASE) < 220 and not BASE.buffer(-5).contains(q.centroid)]); PK = PARK0
R = []
# Principles agreed for "the base stays" (rings board, planning principles): higher only away from the fence, always under the flight ceiling
# (flight_ceiling.py); work stands behind the hill and homes on the quiet side; where the ceiling is too low for homes: gardens and sport.
HT = {6: 13.5, 5: 16.5, 4: 13.5, 3: 10.5, 2: 7.5, 7: 7.5, 9: 7.5}
if HALF:
    _c = np.load(os.environ['CEIL']); _ix = lambda x, y: (int(round((y - _c['ys'][0]) / 20)), int(round((x - _c['xs'][0]) / 20)))
    ceil_ = lambda x, y: float(_c['A'][_ix(x, y)]); ceilb = lambda b: min(ceil_(*p) for p in list(b.exterior.coords) + [b.centroid.coords[0]])
for q, b in BL:
    ii = tp.query_ball_point((b.centroid.x, b.centroid.y), 95); ii = [i for i in ii if b.distance(Point(PP[i])) < 14] or [tp.query((b.centroid.x, b.centroid.y))[1]]
    a, c = w1[ii].min(), w2[ii].min(); f_ = 5 if a < 70 else 4 if a < 230 or c < 60 else 3 if a < 560 or c < 330 else 2
    if min(a, c) > 800: f_ = 0
    if f_ and b.distance(PK) < 95: f_ = min(f_, 2)
    if f_ and b.distance(OLD) < 75 and b.distance(MAINU) > 60: f_ = min(f_, 3 if b.centroid.y > 4109700 else 2)
    if FRONT and b.centroid.distance(EDGE) < MW_ + FD - 4: f_ = 6
    if HALF:
        h_ = ceilb(b) - 1
        while f_ in (5, 4, 3, 2) and HT[f_] > h_: f_ -= 1
        if f_ == 6 and HT[6] > h_: f_ = 1
        if f_ and f_ != 6 and b.distance(HILL) < (22 if b.centroid.y > 4109300 else 45): f_ = 7 if h_ >= HT[7] else 1
        if f_ == 1: f_ = 8
    R.append([b, f_, a, c])
# public blocks: a school beside each daily place and by the market, on whole blocks
def pub(c, amin): z = [r for r in R if r[1] and amin < r[0].area < 1.9 * amin and r[1] not in (5, 6, 7, 8)]; r = min(z, key=lambda r: r[0].distance(c)); r[1] = 9; return r[0]
PUB = [pub(C12, 5200), pub(C34, 5200), pub(Point(442420 if HALF else 443900 if EAST else 443330, 4109800 if EAST else 4110060), 5200)]
if HALF:
    bad = [r for r in R if r[1] in HT and HT[r[1]] > ceilb(r[0]) - 1]; print('blocks over the flight ceiling', len(bad), 'work', sum(r[1] == 7 for r in R), 'gardens and sport', sum(r[1] == 8 for r in R), round(sum(r[0].area for r in R if r[1] == 8)), 'm2; homes closest to the fence %.0f m' % min(r[0].distance(K.FENCE) for r in R if r[1] in (2, 3, 4, 5))); assert not bad
COV = {**({6: .50} if FRONT else {}), 5: .50, 4: .45, 3: .42, 2: .28}; T_ = {}
for f_ in (6, 5, 4, 3, 2, 0, 9): z = [r[0].area for r in R if r[1] == f_]; T_[f_] = (len(z), sum(z)); print('floors', f_, 'blocks', len(z), 'area m2', round(sum(z)))
hom = {f_: T_[f_][1] * COV[f_] * {6: 3, 5: 4}.get(f_, f_) / 120 for f_ in COV}; print('homes', {k: round(v) for k, v in hom.items()}, round(sum(hom.values())))
mr = []
for q, b in BL:
    c = list(q.minimum_rotated_rectangle.exterior.coords); mr.append(sorted([math.dist(c[0], c[1]), math.dist(c[1], c[2])]))
mr = np.array(mr); print('our blocks', len(BL), 'median', np.median(mr, axis=0).round(), 'q25', np.percentile(mr, 25, axis=0).round(), 'q75', np.percentile(mr, 75, axis=0).round(), 'base share blocks %.2f' % (sum(b.area for _, b in BL) / BASE.area))
OPENL = unary_union([q.buffer(1) for (q, b), r_ in zip(BL, R) if r_[1] == 0]).difference(unary_union([r_[0].buffer(7) for r_ in R if r_[1]])).buffer(-8).buffer(4); OPENL = unary_union([q for q in polys(OPENL) if q.area > 1500])
print('open land', round(OPENL.area), 'inside 10 min', round(100 * sum(r_[0].area for r_ in R if r_[1]) / sum(r_[0].area for r_ in R)))
# dead ends: each one must reach a street of the plan
SN = unary_union([q.boundary for q, _ in BL] + mains[:-1])
for i, q in enumerate(DE, 1):
    if HALF and i > 3 or EAST and i < 4: continue
    l = min(OPEN + [z for *_, z, _k in LK], key=lambda z: z.distance(Point(q))); assert l.distance(Point(q)) < 7 and l.distance(SN) < 1, i
# ---------------------------------------------------------------- board
COL = {6: ('4 floors, shops below', '#BC4B40'), 5: ('5 floors, shops below', '#5E1A22'), 4: ('4 floors', '#A63A36'), 3: ('3 floors', '#D3938B'), 2: ('2 floors', '#EFD5CB'), 9: ('School or nursery', '#C9A24B'), 0: ('Open fields', '#DDE7C4'), 7: ('Work', '#8FA9B5'), 8: ('Gardens and sport', '#C5D08F')}
PAPER = '#FBFAF6'
def draw(pen):
    o = [pen.fill(BASE, PAPER, 1), pen.fill(PARK0.intersection(BXG), '#C9DBA6')] + [pen.fill(v.buffer(34), '#C9DBA6') for v in VAL] + [pen.fill(CH.buffer(24), '#C9DBA6'), pen.fill(OPENL, COL[0][1])]
    o += [pen.fill(OLDB, '#4A4340')] + [pen.fill(b, COL[f_][1]) for b, f_, *_ in R if f_]
    o += [pen.line(v, '#6FA6B8', 8) for v in VAL] + [pen.line(CH, '#4A8FA6', 14), pen.line(RIV.intersection(BXG), '#4A8FA6', 24)]
    for l, st, off in [(CH, 26, 17)] + [(v, 30, 23) for v in VAL]:
        for k_, d in enumerate(np.arange(16, l.length, st)):
            a, b = np.array(l.interpolate(d).coords[0]), np.array(l.interpolate(min(d + 5, l.length)).coords[0]); u = (b - a) / (np.linalg.norm(b - a) + 1e-9); o.append(pen.dot(tuple(a + np.array([-u[1], u[0]]) * off * (-1) ** k_), 9, OLIVE))
    o += [pen.line(z, '#A39A92', 30) for *_, q, k in LK if k == 'c' for z in lin(q.difference(BASE.union(PARK0)))]
    o += [pen.line(q, '#FFFFFF', 20 if k == 'c' else 13) for *_, q, k in LK] + [pen.line(q, '#FFFFFF', 13) for q in OPEN]
    o += [pen.line(LK[4][2], RED, 8, '26 18'), pen.line(LK[5][2], RED, 6, '22 16')] + [pen.fill(q, '#FFFFFF') + pen.line(LineString(q.exterior.coords), RED, 9) for q in SQ]
    o += [pen.line(LineString(BASE.exterior.coords), GREY, 6, '26 20'), pen.line(LINKP, RED, 12, '18 12'), pen.line(L1, '#FFFFFF', 24), pen.line(L1, INK, 12)] + [pen.dot((q.x, q.y), 27, '#FFFFFF', INK, 12) for q in STOPS]
    return o
def crop3(x0, y0, x1, y1, w):
    f = w / (x1 - x0); pen = Pen(x0, y1, f); return pen, ['<image href="base_B.jpg" x="%.1f" y="%.1f" width="%.1f" height="%.1f"/>' % ((wx0 - x0) * f, (y1 - wy1) * f, (wx1 - wx0) * f, (wy1 - wy0) * f)] + draw(pen), f, (y1 - y0) * f
tot = sum(hom.values()); s = [tx(60, 118, 'All the base', 84, INK, 700, ls=-1.5), tx(60, 168, 'Taller near the main street, lower near the river and the houses next door', 32, RED, 600)]
pen, o, f, H = crop3(*BX, 1880)
o += [lb(pen, LP.coords[0], 'La Paz', 0, -26, 'middle'), lb(pen, SC.coords[0], 'San Cayetano', 20, -22), lb(pen, (442380, 4109190), 'Río Dílar', 0, 0, 'end', BLUE, 27), lb(pen, (441585, 4110130), 'Open fields', 0, 0, 'start', '#5F7436', 27, 700), lb(pen, (444188, 4109139), 'Santa María|school', 18, 0), lb(pen, (444010, 4108876), 'Buganvillas|park', 26, 6), lb(pen, (444300, 4110348), 'Las Corrías|square', 14, -4), lb(pen, (442522, 4110850), 'Ermita square', 0, -24, 'middle'), lb(pen, (441410, 4110375), 'Las Gabias', -12, -26, 'middle')]
o.append('<path d="M40,%.0fh%.1f" stroke="%s" stroke-width="7"/>' % (H - 40, 500 * f, INK) + tx(40, H - 56, '500 m', 24, INK, 600)); s.append('<svg x="60" y="215" width="1880" height="%.0f">' % H + ''.join(o) + '</svg>')
cx = 2030; pen, o, f, H2 = crop3(442960, 4109960, 443860, 4110760, 910)
o.append(lb(pen, (443240, 4110236), 'Market square', 0, 66, 'middle', RED, 25, 700)); o.append('<path d="M24,%.0fh%.1f" stroke="%s" stroke-width="7"/>' % (H2 - 24, 100 * f, INK) + tx(24, H2 - 40, '100 m', 24, INK, 600)); s.append('<svg x="%d" y="215" width="910" height="%.0f">' % (cx, H2) + ''.join(o) + '</svg>')
# block size, all at one scale
y = 215 + H2 + 60; s.append(tx(cx, y, 'Block size, taken from the towns', 36, RED, 700)); med = np.median(mr, axis=0); xx, sc = cx, 1.75
for t, (a, b), c in (('Churriana', (61, 113), '#CFC9C0'), ('Armilla', (45, 100), '#CFC9C0'), ('The new base', tuple(med), COL[4][1])):
    s.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="5" fill="%s"/>' % (xx, y + 32 + (113 - b) * sc, a * sc, b * sc, c)); s.append(tx(xx + a * sc + 16, y + 32 + 113 * sc - 40, t, 25, INK, 600) + tx(xx + a * sc + 16, y + 32 + 113 * sc - 8, '%d × %d m' % (round(a), round(b)), 25, '#4D3D37', 400)); xx += a * sc + 200
# block types, plan
y4 = y + 32 + 113 * sc + 76; s.append(tx(cx, y4, 'Four blocks, about %s homes' % format(int(round(tot, -3)), ','), 36, RED, 700)); xx = cx; sc = 1.95; bw, bh = 62, 105
def rects(k):
    if k == 5: return [(0, 0, 62, 13), (0, 92, 62, 13), (0, 13, 13, 79), (49, 13, 13, 79)]
    if k == 4: return [(0, 0, 13, 105), (49, 0, 13, 48), (49, 57, 13, 48), (13, 0, 36, 12)]
    if k == 3: return [(4, 2 + i * 23, 54, 10) for i in range(5)][:5]
    return [(5 + 31 * i, 4 + 17 * j, 21, 9) for i in range(2) for j in range(6)]
for k in (5, 4, 3, 2):
    s.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="4" fill="#EDF1DF"/>' % (xx, y4 + 30, bw * sc, bh * sc)); s += ['<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (xx + a * sc, y4 + 30 + b * sc, c * sc, d * sc, COL[k][1] if k > 2 else '#DDAFA2') for a, b, c, d in rects(k)]
    s.append(tx(xx, y4 + 30 + bh * sc + 36, '%d floors' % k, 25, INK, 600) + tx(xx, y4 + 30 + bh * sc + 68, '%s homes' % format(int(round(hom[k], -2)), ','), 25, '#4D3D37', 400)); xx += 236
y5 = y4 + 30 + bh * sc + 68; print('bottom', y5)
# section: from the market square to the river, heights ×7 over the DEM ground
A0, Z0 = (443395, 4110345), nearest_points(RIV, Point(442440, 4109560))[0].coords[0]; q = L(A0, Z0); fx = 910 / (q.length + 40); fy = fx * 7; low = min(h(*q.interpolate(d).coords[0]) for d in np.arange(0, q.length, 10)) - 2; by = 1972
gy_ = lambda d: by - (h(*q.interpolate(d).coords[0]) - low) * fy; ds = np.linspace(0, q.length, 90); s.append(tx(cx, y5 + 64, 'From the main street to the river', 36, RED, 700)); bars = []
for b, f_, *_ in R:
    x_ = q.intersection(b)
    if x_.is_empty or x_.length < 14: continue
    dd = sorted(q.project(Point(c)) for g in getattr(x_, 'geoms', [x_]) for c in g.coords); a_, z_ = dd[0], dd[-1]
    if f_ in (2, 3, 4, 5):
        wd = 13 if f_ > 2 else 9; ps = np.arange(a_, z_ - wd + .1, max(wd + 9, (z_ - a_ - wd) / max(1, round((z_ - a_ - wd) / 30))))
        for p_ in ps: bars.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (cx + p_ * fx, gy_(p_ + wd / 2) - f_ * 3.2 * fy, wd * fx, f_ * 3.2 * fy + 4, COL[f_][1] if f_ > 2 else '#DDAFA2'))
s += bars; s.append('<path d="M%s L%.1f,%.1f L%d,%.1f Z" fill="#EFE6DA"/><path d="M%s" fill="none" stroke="%s" stroke-width="4"/>' % ((' L'.join('%.1f,%.1f' % (cx + d * fx, gy_(d)) for d in ds), cx + q.length * fx, by, cx, by, ' L'.join('%.1f,%.1f' % (cx + d * fx, gy_(d)) for d in ds), INK)))
for v in VAL + [None]:
    x_ = q.intersection(v) if v is not None else Point(Z0)
    if x_.is_empty: continue
    d = q.project(x_.centroid); offs = (-26, -11, 11, 26) if v is not None else (-95, -75, -55, -35, -18)
    s += ['<circle cx="%.1f" cy="%.1f" r="11" fill="%s"/><path d="M%.1f,%.1fv12" stroke="%s" stroke-width="3"/>' % (cx + (d + z) * fx, gy_(min(q.length, max(0, d + z))) - 20, OLIVE, cx + (d + z) * fx, gy_(min(q.length, max(0, d + z))) - 12, OLIVE) for z in offs]
    s.append('<path d="M%.1f,%.1fh%.1f" stroke="%s" stroke-width="9"/>' % (cx + d * fx - 7, gy_(d) + 1, 14, '#4A8FA6'))
s += [tx(cx, by + 34, 'Main street', 23, INK, 600), tx(cx + 455, by + 34, 'heights ×7', 23, GREY, 400, 'middle'), tx(cx + q.length * fx, by + 34, 'Río Dílar', 23, BLUE, 600, 'end')]
lx, ly = 60, 2056
for k in (5, 4, 3, 2, 9, 0): s.append('<rect x="%d" y="%d" width="40" height="26" rx="4" fill="%s"/>' % (lx, ly - 22, COL[k][1]) + tx(lx + 54, ly, COL[k][0], 25, '#4D3D37', 400)); lx += 54 + len(COL[k][0]) * 13.2 + 46
s.append('<rect x="%d" y="%d" width="40" height="26" rx="4" fill="#4A4340"/>' % (lx, ly - 22) + tx(lx + 54, ly, 'Old base building, kept', 25, '#4D3D37', 400)); lx += 390
s.append('<path d="M%d,%dh50" stroke="%s" stroke-width="5" stroke-dasharray="14 9"/>' % (lx, ly - 9, RED) + tx(lx + 64, ly, 'Walk and bike', 25, '#4D3D37', 400))
open(os.path.join(OUTD, 'blocks.html'), 'w').write(page(3000, 2090, ''.join(s)))

if os.environ.get('DUMP'):                                                          # the geometry of this run, for steps_board.py
    import pickle; pickle.dump(dict(R=R, LK=LK, CH=CH, OPEN=OPEN, SQ=SQ, OLDB=OLDB, C24=C24, C12=C12, C34=C34, PUB=PUB, BASE=BASE, OPENL=OPENL, homes=sum(hom.values()), PP=PP), open(os.environ['DUMP'], 'wb'))
