"""Exercise 2.2 · The base stays whole and the city grows round it in rings: the board (owner, 23 Dec 2026), in the language of front_board.py.
Plan geometry: rings_plan.py, saved as a pickle. The section stands on the flight ceiling measured along one real cut; each ring is shown by one
typical building, so distances between the rings are shortened (the real distance to the fence is written under each).
usage: BAU=<json> CEILW=<npz> PLAN=<pickle> [BASE_CUT=<png>] python3 -W ignore tools/ex22_pages/rings_city.py <zones_alt1.json> <present_layers dir> <out dir with base_B.jpg> <font dir>"""
import pickle
import civic_corridor as C
C.MX0, C.MY1, C.MW, C.BAND_Y = 440480, 4111900, 1960, 1960; C.k = 1960 / 5000.; C.pen = C.K.Pen(C.MX0, C.MY1, C.k); C.pt = C.pen.p; C.F = C.pen.fill
from civic_corridor import *
from board_parts import icon, NAMES
from shapely.geometry import Point, LineString, box
import shapely
Z = pickle.load(open(os.environ['PLAN'], 'rb')); R, MET2, ST2, LOOP, PARK, FI, ROAD, AUTO, HULL_ = [Z[q] for q in 'R MET2 ST2 LOOP PARK FI ROAD AUTO HULL_'.split()]
_c = np.load(os.environ['CEILW']); ceil_ = lambda x, y: float(_c['A'][int(round((y - _c['ys'][0]) / 20)), int(round((x - _c['xs'][0]) / 20))])
W, H = 3000, 2876; DK5, HOMEW, GRD, GOLD, GOLDL = '#5E1A22', '#FFFFFF', '#E3DDD3', '#CFA548', '#F0DFB4'; RINGC = {'belt': GOLD, 1: '#E9B9AC', 2: '#C9665C', 3: DK5}; HT = lambda f: 3 * f + 1.5
BASE, BLD = K.BASE, K.BLD; ALLST = ST2 + list(K.STOPS)
# ---------------------------------------------------------------- public places: the belt holds only them, shops and gardens; schools and health also stand inside the rings
used = {}; PL = []
def place(kind, c, rings, amin=2500):
    z = [i for i, r in enumerate(R) if r[1] in rings and i not in used and r[0].area > amin and all(r[0].centroid.distance(q.centroid) > 135 for _, q in PL) and all(r[0].centroid.distance(q) > 95 for q in ALLST)]
    i = min(z, key=lambda i: R[i][0].centroid.distance(Point(c))); used[i] = kind; PL.append((kind, R[i][0]))
B0 = ('belt',)
for kind, c in (('hospital', (441560, 4109850)), ('market', (441930, 4109520)), ('library', (442160, 4109330)), ('town', (442480, 4109050)), ('museum', (442700, 4108860)), ('sport', (442960, 4108640)), ('community', (443380, 4108210)), ('elderly', (444280, 4109800))): place(kind, c, B0, 1500)
for c in ((441330, 4109330), (441900, 4109150), (442360, 4108500), (442900, 4108230), (443600, 4107720), (444420, 4108950), (441330, 4110950)): place('school', c, (1, 2))
for c in ((441560, 4109180), (442560, 4108420), (443650, 4107600), (444560, 4108800), (441180, 4111080)): place('health', c, (1, 2))
for c in ((441700, 4109400), (442700, 4108620), (443420, 4107850), (444320, 4108700)): place('nursery', c, (1,))
place('fire', (442100, 4109050), (2,)); place('sport', (444640, 4108600), (3,)); place('community', (441000, 4110980), (2, 3)); place('elderly', (442250, 4108800), (1,))
nr = sorted((round(a[1].centroid.distance(b[1].centroid)), a[0], b[0]) for i, a in enumerate(PL) for b in PL[:i])[:3]; print('closest icons', nr); assert nr[0][0] > 95
hm = [r for i, r in enumerate(R) if r[1] != 'belt' and i not in used]; A_ = sum(r[0].area for r in hm)
near = lambda kinds, d: round(100 * sum(r[0].area for r in hm if min(r[0].centroid.distance(q) for k_, q in PL if k_ in kinds) <= d) / A_)
print('homes within 10 min walk (640 m straight, about 800 m of streets): health %d %%, school %d %%; metro %d %%' % (near(('health', 'hospital'), 640), near(('school',), 640), round(100 * sum(r[0].area for r in hm if min(r[0].centroid.distance(q) for q in ALLST) <= 640) / A_)))
print('homes, estimate %d; blocks %d; new blocks on houses %.0f m2' % (sum(r[0].area * .42 * r[2] / 120 for r in hm), len(R), unary_union([r[0] for r in R]).intersection(BLD).area)); assert unary_union([r[0] for r in R]).intersection(BLD).area < 1
assert all(HT(r[2]) <= min(ceil_(*c) for c in list(r[0].exterior.coords)[::3]) - 1 for r in R)
def blk(q, f): return (q, Polygon()) if q.area < 2300 else ring_block(q, 13 if f > 3 else 11)
belt = [(i, r) for i, r in enumerate(R) if r[1] == 'belt' and i not in used]; shops = [r[0] for n, (i, r) in enumerate(belt) if n % 3 < 2]; gard = [r[0] for n, (i, r) in enumerate(belt) if n % 3 == 2]
VOL = {f: [blk(r[0], f) for r in hm if r[2] == f] for f in range(2, 8)}; BU = {f: U([a for a, _ in v]) for f, v in VOL.items() if v}; YD = U([b for v in VOL.values() for _, b in v if not b.is_empty])
by = {r_: U([r[0] for r in hm if r[1] == r_]) for r_ in (1, 2, 3)}; SH = U([blk(q, 2)[0] for q in shops]); GA_ = U(gard); PB = U([blk(q, 6)[0] for _, q in PL]); PLOT = U([q for _, q in PL])
ALLB = unary_union([r[0] for r in R]); GR = ALLB.buffer(17).buffer(-6); ringst = lambda d: LineString(HULL_.buffer(d, 64).exterior.coords)
# ---------------------------------------------------------------- the map
path_ = lambda l: K.S(*[l.interpolate(q, normalized=True).coords[0] for q in np.linspace(0, 1, 6)])
s = [rect(0, 0, W, H, GROUND)]; m_ = ['<image href="data:image/jpeg;base64,%s" x="0" y="0" width="%d" height="%d"/>' % (raster(), MW, BAND_Y)]
WI = box(MX0, MY1 - MW / k, MX0 + MW / k, MY1); cl_ = lambda g: g.intersection(WI)
m_ += [F(cl_(FI), '#E2E9C6') + plan_trees(cl_(FI), 52, 7), F(cl_(PARK), LAWNC) + plan_trees(cl_(PARK).difference(K.DIL.buffer(22)), 42, 4) + pen.line(cl_(K.DIL), PAPER, 40) + pen.line(cl_(K.DIL), LIGHTBLUE, 27)]
m_ += [F(BASE, '#ECE8E0') + F(K.RWY.buffer(22, cap_style=2) if K.RWY.geom_type != 'Polygon' else K.RWY, '#D2CCC3') + F(BLD.intersection(BASE), '#C4BCB2')]
m_ += [F(GR, GRD) + F(YD, '#DADFBE')]
for f in sorted(BU): q = BU[f]; h_ = 1.6 + f * 1.35; m_.append(F(translate(q, h_ / k * .55, -h_ / k * .55), INK, .2) + F(q, {2: '#FFFFFF', 3: '#FFFFFF', 4: '#FBF9F5'}.get(f, '#F3EFE8')))
m_ += [F(GA_, '#CDD79B') + plan_trees(GA_.buffer(-3), 22, 11) + shadow(SH, 6) + F(SH, SHOPC) + F(PLOT, GOLDL) + shadow(PB, 6) + F(PB, GOLD)]
sal = lambda g, w: ''.join(line([pt(c) for c in z.coords], '#E3A58E', w) for z in lin(g) if z.length > 60)
free_ = ALLB.buffer(-1); ST_ = {d: cl_(ringst(d).intersection(GR.buffer(22)).difference(free_)) for d in (451, 671)}
road_ = cl_(ROAD.intersection(ALLB.buffer(420)).difference(BASE.buffer(4))); m_ += [sal(road_, 3.4), sal(ST_[451], 5), sal(ST_[671], 3)]
fp = [pt(c) for c in BASE.exterior.coords]; m_ += [line(fp, INK, 2.4) + line(fp, INK, 7, '0.1 17'), line([pt(c) for c in LOOP.simplify(2).coords], RED, 3.4, '10 7', 'butt')]
m_ += [rail(LineString(cl_(K.L1).coords) if K.L1.intersection(WI).geom_type == 'LineString' else K.L1) + rail(MET2, new=True)] + [stop((q.x, q.y)) for q in K.STOPS] + [stop(K.ARM)] + [stop((q.x, q.y), 13) for q in ST2]
m_ += [icon(k_, *pt((q.centroid.x, q.centroid.y)), 17) for k_, q in PL]
b_ = pt((442850, 4109900)); m_.append(T(b_[0], b_[1], 'AIR BASE STAYS', 26, OXBLOOD, 'middle', 700, 6))
for n, c in (('CHURRIANA', (442650, 4111620)), ('ARMILLA', (444560, 4110700)), ('LAS GABIAS', (440800, 4109930)), ('ALHENDÍN', (442560, 4107330)), ('OGÍJARES', (445040, 4107790))): m_.append(T(*pt(c), n, 21, OXBLOOD, 'middle', 700, 3, (GROUND, 8)))
rp = max(lin(LOOP.buffer(44).exterior.intersection(PARK).intersection(box(441900, 4108250, 443300, 4109620)).difference(HULL_.buffer(8))), key=lambda q: q.length); rp = rp if rp.coords[0][0] < rp.coords[-1][0] else LineString(list(rp.coords)[::-1]); rp = path_(rp); m_.append(on_line([pt(c) for c in rp.coords], 'RIVER PARK', '#3F4A1E', 20, 7, 7, '50%', (LAWNC, 9)))
MT = 215; s.append('<svg x="40" y="%d" width="%d" height="%d" viewBox="0 0 %d %d">%s</svg>' % (MT, MW, MW, MW, MW, ''.join(m_)))
s.append(T(60, 84, 'THE BASE STAYS', 27, OXBLOOD, 'start', 700, 6) + T(56, 176, 'THE RINGS', 92, OXBLOOD, 'start', 700, -1.5))
y = MT + MW - 40; sb = lambda m: 80 + m * k; s.append(rect(60, y - 60, 560, 86, GROUND, 'opacity=".88" rx="8"') + ''.join(rect(sb(a), y, (b - a) * k, 9, c, 'stroke="%s" stroke-width="1.6"' % INK) for a, b, c in ((0, 250, INK), (250, 500, PAPER), (500, 1000, INK))) + ''.join(T(sb(q), y - 12, t, 18, INK, 'middle', 600, 0) for q, t in ((0, '0'), (250, '250'), (500, '500'), (1000, '1,000 m'))) + '<g transform="translate(%.0f %d)"><circle r="21" fill="none" stroke="%s" stroke-width="2.4"/><path d="M0,-32 L8,6 L0,1 L-8,6 Z" fill="%s"/></g>' % (sb(1000) + 80, y - 12, INK, INK) + T(sb(1000) + 118, y - 5, 'N', 17, INK, 'middle', 700, 0))
# ---------------------------------------------------------------- principles
LX = 2060; s.append(T(LX, 84, 'BUILDING PRINCIPLES', 27, OXBLOOD, 'start', 700, 6))
class Mi:
    def __init__(o, x, y): o.x, o.y, o.k = x, y, .1
    def p(o, c): u, v = c[0] - 440500, 4111700 - c[1]; return o.x + u * .078 + (4800 - v) * .008, o.y + v * .052 + u * .003
    d, fill, line = K.Pen.d, K.Pen.fill, K.Pen.line
MW_ = box(440600, 4107050, 445300, 4111600); GH = '#E3DBD1'; ghost = lambda o: o.fill(U([by[1], by[2], by[3]]), GH); tb = BLD.difference(BASE).intersection(MW_).buffer(9).buffer(-6).simplify(6)
town = lambda o: o.fill(U([q for q in polys(tb) if q.area > 500]), '#D9D3CA')
MI = [('THE BELT', 'shops, public places, gardens', lambda o: ghost(o) + o.fill(U([r[0].buffer(9) for r in R if r[1] == 'belt']), '#CF9A35')),
      ('FARTHER IS HIGHER', '2, 3, 4, then 6 floors', lambda o: o.fill(by[1], RINGC[1]) + o.fill(by[2], RINGC[2]) + o.fill(by[3], RINGC[3])),
      ('METRO ROUND THE BASE', '%d new stations, one full ring' % len(ST2), lambda o: ghost(o) + o.line(K.L1.intersection(MW_), '#9FB3BF', 30) + o.line(MET2, MET, 34) + ''.join('<circle cx="%.1f" cy="%.1f" r="5.4" fill="%s" stroke="%s" stroke-width="3"/>' % (*o.p((q.x, q.y)), PAPER, MET) for q in ST2)),
      ('ONE BIKE LOOP', '%.1f km round the fence' % (LOOP.length / 1000), lambda o: ghost(o) + o.line(LOOP, RED, 40)),
      ('RIVER AND FIELDS', 'green fingers between towns', lambda o: ghost(o) + o.fill(PARK.intersection(MW_), '#A9B277') + o.fill(FI, '#BFCB8A') + o.line(K.DIL.intersection(MW_), MET, 22)),
      ('DAILY LIFE NEARBY', 'school and health in 10 min', lambda o: ghost(o) + ''.join('<circle cx="%.1f" cy="%.1f" r="6.5" fill="%s"/>' % (*o.p((q.centroid.x, q.centroid.y)), RED if k_ in ('health', 'hospital') else '#CF9A35') for k_, q in PL if k_ in ('health', 'hospital', 'school')))]
for i, (n, sub, f) in enumerate(MI):
    x, y = LX + (i % 2) * 455, 118 + (i // 2) * 372; o = Mi(x + 2, y); s.append(town(o) + o.fill(translate(BASE, 25, -60), INK, .13) + o.fill(BASE, '#FFFFFF') + f(o) + o.fill(BASE, 'none', 1, OXBLOOD, 16) + T(x, y + 288, n, 21, INK, 'start', 700, 1.4) + T(x, y + 314, sub, 18, INK3, 'start', 500, 0))
    if i % 2 == 0 and i: s.append(line([(LX, y - 6), (W - 60, y - 6)], '#CFC8BE', 1.6, '2 7'))
# ---------------------------------------------------------------- key
y = 1262; s.append(line([(LX, y - 34), (W - 60, y - 34)], RED, 3) + T(LX, y + 14, 'PUBLIC PLACES', 21, OXBLOOD, 'start', 700, 3)); kinds = [q for q in NAMES if q in {k_ for k_, _ in PL}]
s.append(''.join(icon(k_, LX + 20 + (i % 3) * 300, y + 56 + (i // 3) * 46, 18) + T(LX + 50 + (i % 3) * 300, y + 63 + (i // 3) * 46, NAMES[k_], 20, INK, 'start', 500, 0) for i, k_ in enumerate(kinds)))
y = 1514; key = (('Metro, south extension', MET, 0), ('New metro line', MET, 1), ('Bike loop', RED, 3), ('Main streets', '#E3A58E', 4), ('Homes', HOMEW, 2), ('Shops', SHOPC, 2), ('Gardens', '#CDD79B', 2), ('Public places', GOLD, 2))
for i, (n, c, d) in enumerate(key):
    x, yy_ = LX + (i % 2) * 455, y + (i // 2) * 38; s.append((rect(x + 20, yy_ - 10, 28, 20, c, 'stroke="%s" stroke-width="1.4"' % INK3) if d == 2 else line([(x, yy_), (x + 66, yy_)], c, {3: 3.4, 4: 6}.get(d, 9), {1: '19 10', 3: '10 7'}.get(d, ''), 'butt') + (line([(x + 4, yy_), (x + 66, yy_)], PAPER, 3.4, '1 11') if d == 0 else '')) + T(x + 82, yy_ + 7, n, 20, INK, 'start', 600, 0))
# ---------------------------------------------------------------- two street sections
M = 19.6; pp = M * 1.72 / 100; Y0 = 1704; s.append(line([(LX, Y0 - 16), (W - 60, Y0 - 16)], RED, 3) + T(LX, Y0 + 30, 'THE BELT STREET', 21, OXBLOOD, 'start', 700, 3)); G = 2076; RXW = W - 60 - LX; g = lambda a: LX + a * M    # park 9 · bikes 3 · walk 5 · shops 2 floors 12 · walk 4 · metro 7 · walk 4
tot = RXW / M; w_ = [('green', 7.5), ('bike', 3), ('walk', 4.5), ('b', 11), ('walk', 4), ('rail', 7), ('walk', 4)]; e_ = [0]
for _, v in w_: e_.append(e_[-1] + v)
HB = tot - e_[-1]
s.append(vtree(g(2), G, 6.6 * M, 0) + vtree(g(5.8), G, 5.8 * M, 1) + bench(g(3.4), G, pp) + child(g(4.4), G, pp, top=RED, skin=2) + cyclist(g(e_[1] + 1.6), G, pp, frame=INK, top=RED) + person(g(e_[2] + 1.2), G, pp, top=CHART, skin=3, hs='long', dress=True) + person(g(e_[2] + 2.5), G, pp, True, top=BLUEDEEP, skin=1, bag=RED))
s.append(house(g(e_[3]), G, 11, 2, SHOPC, M, pp, 1, shops=True))
s.append(vtree(g(e_[4] + .9), G, 5.6 * M, 2) + person(g(e_[4] + 2.8), G, pp, top=KHAKI, skin=4) + tram_g(g(e_[5] + 1.8), G, M) + tram_g(g(e_[5] + 5.2), G, M) + line([(g(e_[5]), G - 4.75 * M), (g(e_[6]), G - 4.75 * M)], INK3, 1.4) + person(g(e_[6] + 1.2), G, pp, top=RED, hs='long', skin=0) + vtree(g(e_[6] + 2.9), G, 5.4 * M, 0))
s.append(rect(g(e_[-1]), G - 10.5 * M, HB * M, 10.5 * M, '#EFE3DC') + rect(g(e_[-1]) - 4, G - 10.5 * M - 3, HB * M + 4, 8, '#8A8178') + ''.join(rect(g(e_[-1] + .9), G - (z * 3 + 2.4) * M, 1.5 * M, 1.6 * M, LIGHTBLUE) + rect(g(e_[-1]), G - (z * 3 + 3.2) * M, HB * M, 3, OXBLOOD) for z in range(3)))
s.append(line([(LX, G), (W - 60, G)], INK, 3, cap='butt') + ''.join(rect(g(e_[i]), G + 6, v * M, 26, SWC[kd]) + T(g(e_[i] + v / 2), G + 25, ('%g m' % v), 16, INK, 'middle', 700, 0) for i, (kd, v) in enumerate(w_) if kd != 'b'))
s.append(''.join(T(g(a), G + 58, t, 17, INK, 'middle', 700, .8) for a, t in ((e_[1] / 2, 'PARK'), (e_[1] + 1.5, 'BIKES'), (e_[3] + 5.5, 'SHOPS'), (e_[5] + 3.5, 'METRO'), (e_[-1] + HB / 2 - .3, 'HOMES'))))
# ---------------------------------------------------------------- the big cut: from the base to the town, under the ceiling
YB = 2222; G2 = 2756; s.append(line([(60, YB), (W - 60, YB)], RED, 3) + T(60, YB + 52, 'THE FARTHER FROM THE BASE, THE HIGHER WE BUILD', 27, OXBLOOD, 'start', 700, 6))
f0 = np.array(shapely.shortest_line(HULL_, Point(442850, 4108286)).coords[0]); f1 = np.array((442850, 4108286)); u_ = (f1 - f0) / np.linalg.norm(f1 - f0)
real = lambda d: ceil_(*(f0 + u_ * d)); print('ceiling along the cut', [(d, round(real(d))) for d in range(0, 1001, 100)])
seg = [('base', 32), ('fence', 2), ('park', 34), ('belt', 13), ('metro', 15), ('r1', 13), ('st', 12), ('r2', 14), ('bike', 14), ('r3', 16), ('field', 22), ('town', 9)]; tot = sum(v for _, v in seg); n_ = (W - 120) / tot; X_ = lambda a: 60 + a * n_; pq = n_ * 1.72 / 100; e = {}; a = 0
for q, v in seg: e[q] = a; a += v
at = lambda q, d=0: X_(e[q] + d)
if os.environ.get('BASE_CUT'):
    im = Image.open(os.environ['BASE_CUT']); b = io.BytesIO(); im.save(b, 'PNG'); w = 27 * n_; h = w * im.height / im.width; s.append('<image href="data:image/png;base64,%s" x="%.1f" y="%.1f" width="%.1f" height="%.1f"/>' % (base64.b64encode(b.getvalue()).decode(), at('base', 1), G2 - h + 2, w, h))
for i in range(3): x = at('fence', .6) + i * 11; s.append(line([(x, G2), (x, G2 - 3 * n_), (x + 6, G2 - 3.5 * n_)], RED, 3))
rv = [(9, 0), (10, -.9), (13.5, -1.3), (17, -.9), (18, 0)]; P0 = e['park']
s.append(poly([(X_(P0 + a), G2 - z * n_) for a, z in rv], LIGHTBLUE)); s += [vtree(X_(P0 + a), G2, h * n_, i) for i, (a, h) in enumerate(((3, 6), (7, 5), (19.8, 6.8), (31.5, 6)))]
s.append(cyclist(X_(P0 + 22.2), G2, pq, frame=INK, top=RED) + person(X_(P0 + 25), G2, pq, top=BLUEDEEP, skin=3) + person(X_(P0 + 26.2), G2, pq, top=CHART, hs='long', dress=True, skin=1) + stroller(X_(P0 + 28), G2, pq, True, top=OXBLOOD, skin=2) + child(X_(P0 + 29.4), G2, pq, top=RED, skin=4) + shrub(X_(P0 + 5), G2, 26, 0))
s.append(house(at('belt'), G2, 13, 2, SHOPC, n_, pq, 2, shops=True) + vtree(at('metro', 1.5), G2, 6 * n_, 1) + person(at('metro', 3), G2, pq, top=RED, hs='long') + tram_g(at('metro', 5.6), G2, n_) + tram_g(at('metro', 9.2), G2, n_) + person(at('metro', 11.8), G2, pq, True, top=BLUEDEEP, skin=2) + vtree(at('metro', 13.4), G2, 6 * n_, 2))
s.append(house(at('r1'), G2, 13, 3, '#8A8178', n_, pq, 0) + vtree(at('st', 1.6), G2, 5.6 * n_, 0) + car_f(at('st', 5), G2, n_, BLUEDEEP) + car_f(at('st', 7.9), G2, n_, RED) + person(at('st', 10.6), G2, pq, top=CHART, skin=1) + house(at('r2'), G2, 14, 4, '#8A8178', n_, pq, 1))
s.append(vtree(at('bike', 1.6), G2, 6.2 * n_, 2) + cyclist(at('bike', 4.4), G2, pq, frame=INK, top=BLUEDEEP) + cyclist(at('bike', 7), G2, pq, frame=RED, top=CHART, skin=3) + dog(at('bike', 9.4), G2, pq * 1.1) + person(at('bike', 10.2), G2, pq, top=RED, hs='bun', skin=2) + vtree(at('bike', 12.4), G2, 6 * n_, 0))
s.append(house(at('r3'), G2, 16, 6, DK5, n_, pq, 0) + rect(at('field', 1), G2 - 3, 20 * n_, 6, '#A4A765') + ''.join(vtree(at('field', a), G2, h * n_, i) for i, (a, h) in enumerate(((3.4, 5.6), (9, 6.4), (18.5, 5.8)))) + person(at('field', 6), G2, pq, top=KHAKI, skin=5) + person(at('field', 12.4), G2, pq, top=BLUEDEEP, hs='long', skin=0) + child(at('field', 13.6), G2, pq, top=RED, skin=1) + ''.join(shrub(at('field', 15 + i * .9), G2, 17, 0) for i in range(3)) + house(at('town'), G2, 9, 2, '#B5ADA3', n_, pq, 1))
DR = [('fence', 1, 0), ('belt', 6, 219), ('r1', 6.5, 324), ('r2', 7, 509), ('r3', 8, 777), ('town', 8, 1000)]; cp = [(e[q] + a, real(d)) for q, a, d in DR]; print('ceiling drawn', [(q[0], round(c[1])) for q, c in zip(DR, cp)])
TOPH = 31
for (q, a, d), fl_ in zip(DR[1:5], (2, 3, 4, 6)): assert HT(fl_) < real(d) - 1
s.append(line([(at('bike', 7), YB + 90), (at('bike', 7), YB + 90)], INK, .1))
if min(v for _, v in cp) < TOPH:
    q = [(a, min(v, TOPH + 4)) for a, v in cp]; s.append(line([(X_(a), G2 - v * n_) for a, v in q if v <= TOPH + 1], BLUEDEEP, 3, '13 9', 'butt') + on_line([(X_(a), G2 - v * n_) for a, v in cp[:3]], 'FLIGHT CEILING', BLUEDEEP, 19, -13, 2, '40%'))
s.append(line([(60, G2), (X_(P0 + 9), G2)], INK, 3.4, cap='butt') + line([(X_(P0 + 18), G2), (W - 60, G2)], INK, 3.4, cap='butt') + line([(X_(P0 + a), G2 - z * n_) for a, z in rv], INK, 3.4))
for q, a, t, sub in (('base', 14, 'AIR BASE', 'stays'), ('park', 17, 'RIVER PARK', 'walk and bike loop'), ('belt', 6.5, 'THE BELT, 2 FLOORS', '190–250 m'), ('metro', 7.5, 'METRO', '262 m'), ('r1', 6.5, 'RING 1, 3 FLOORS', '280–440 m'), ('r2', 7, 'RING 2, 4 FLOORS', '460–660 m'), ('r3', 8, 'RING 3, 6 FLOORS', '680–880 m'), ('field', 11, 'FIELDS', 'stay open'), ('town', 4, 'TOWN', 'today')): s.append(T(at(q, a), G2 + 40, t, 20, INK, 'middle', 700, 1.4) + T(at(q, a), G2 + 68, sub, 18, INK3, 'middle', 500, 0))
SVG = ''.join(s); open(os.path.join(OUT, 'rings.svg'), 'w').write('<svg width="%d" height="%d" viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" style="font-family:\'IBM Plex Sans\',sans-serif">%s</svg>' % (W, H, W, H, SVG.replace('<image href', '<image xlink:href').replace('<textPath href', '<textPath xlink:href')))
open(os.path.join(OUT, 'rings.html'), 'w').write('<!doctype html><html><head><meta charset="utf-8"><style>%s*{margin:0;padding:0}body{width:%dpx;height:%dpx;overflow:hidden}@page{size:%dpx %dpx;margin:0}</style></head><body><svg width="%d" height="%d" viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg" style="font-family:Plex,sans-serif;display:block">%s</svg></body></html>' % (CSS, W, H, W, H, W, H, W, H, SVG))
