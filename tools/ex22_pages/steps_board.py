"""Exercise 2.2 · Half the base is the beginning, later the whole base goes (owner's idea, 23 Dec 2026): one design in two steps.
Step 1 is the board of front_board.py with HALF=1, unchanged. Step 2 adds the land east of the fence (bone_blocks.py with HALF=2, saved by DUMP):
the streets go on through the fence, the noise hill becomes the park in the middle, the runway a long walk, the old base buildings stay in use.
Checked here: no block, street or public place of step 1 is touched by step 2, and every main street of step 1 that ended at the fence goes on.
usage: HALF=1 CEIL=<npz> EASTP=<pickle> [BASE_CUT=<png>] python3 -W ignore tools/ex22_pages/steps_board.py <zones_alt1.json> <present_layers dir> <out dir with base_B.jpg> <font dir>"""
import pickle
from front_board import *
import front_board as P
E_ = pickle.load(open(os.environ['EASTP'], 'rb')); ER = E_['R']; ELK = E_['LK']; K_ = K.KEEP
one = unary_union([r[0] for r in B.R]); two = unary_union([r[0] for r in ER]); assert one.intersection(two).area < 1
cross = unary_union([q.buffer(5) for *_, q, _k in ELK]); hitb = one.intersection(cross).area; print('step 1 blocks under step 2 streets %.0f m2' % hitb); assert hitb < 60
for i, j in ((1, 1), (2, 2), (5, 5)): d = ELK[j][2].distance(Point(B.LK[i][2].coords[-1])); print('street', i, 'goes on, gap %.1f m' % d); assert d < 8
print('old buildings hit', round(two.intersection(E_['OLDB']).area)); assert two.intersection(E_['OLDB']).area < 5
W, H = 3000, 2790
# ---------------------------------------------------------------- the plan of step 2
map1 = P.s[:P.LEG0] + P.s[P.LEG1:P.MAP1]
skip = {P.BASE_EL, P.FENCE_EL, P.NAME_EL}; map2 = [q for i, q in enumerate(P.s[:P.MAP1]) if not (P.LEG0 <= i < P.LEG1 or i in skip)]
pub2 = []; use2 = set()
def pl(kind, c, amin=3400):
    i = min((i for i, r in enumerate(ER) if r[1] in (2, 3, 4) and i not in use2 and r[0].area > amin and all(r[0].centroid.distance(z.centroid) > 125 for _, z in pub2)), key=lambda i: ER[i][0].centroid.distance(Point(c))); use2.add(i); pub2.append((kind, ER[i][0]))
for q in E_['PUB'][1:]: pub2.append(('school', q))
first = E_['PUB'][0]; pub2.append(('nursery', first))
pl('health', (443800, 4110060)); pl('community', (443960, 4109280)); pl('school', (443880, 4110680)); pl('sport', (443560, 4108880)); pl('nursery', (443720, 4108700)); pl('elderly', (443600, 4109560))
for i in use2: ER[i][1] = 9
OB2 = lambda x, y: min(polys(E_['OLDB']), key=lambda q: q.centroid.distance(Point(x, y))).centroid
ic2 = [(k_, q.centroid) for k_, q in pub2] + [('museum', OB2(443846, 4110485)), ('library', OB2(443810, 4110294)), ('town', OB2(443990, 4110200)), ('market', Point(E_['SQ'][0].centroid))]
nr = sorted((round(a[1].distance(b[1])), a[0], b[0]) for i, a in enumerate(ic2) for b in ic2[:i])[:3]; print('closest icons, step 2', nr); assert nr[0][0] > 95
EB = {k_: [blocks(r[0], k_) for r in ER if r[1] == k_] for k_ in (5, 4, 3, 2)}; EU = {k_: U([a for a, _ in v]) for k_, v in EB.items()}; EY = U([b for v in EB.values() for _, b in v if not b.is_empty])
EH = unary_union([EU[2], EU[3], EU[4]]); EP = U([blocks(q, 6)[0] for _, q in pub2]); land = K_.buffer(3).difference(B.PARK0.buffer(1)).difference(B.HILL)
RW = B.RL.buffer(17, cap_style=2).intersection(K_); chg = E_['CH'].buffer(26).intersection(K_.buffer(4))
o = [F(land, GRD), F(chg, LAWNC), F(E_['OPENL'], FLD), F(RW, '#B9C48A'), pen.line(E_['CH'].intersection(K_.buffer(6)), LIGHTBLUE, 17)]
yardg = K_.difference(unary_union([r[0].buffer(9) for r in ER] + [E_['OLDB'].buffer(5), RW.buffer(6), chg, B.PARK0] + [q.buffer(9) for *_, q, _k in ELK] + [q.buffer(4) for q in E_['SQ']])).buffer(-9).buffer(9); o += [F(yardg, '#CDD79B') + plan_trees(yardg.buffer(-6), 30, 21)]
o += [F(EY, '#DADFBE') + F(translate(EH, 4, -4), INK, .16) + F(EH, HOMEW) + F(U([q for _, q in pub2]), GOLDL) + shadow(EP, 6) + F(EP, GOLD) + shadow(E_['OLDB'], 5) + F(E_['OLDB'], GOLD) + shadow(EU[5], 7) + F(EU[5], DK5)]
for l, st_, of in ((B.RL, 26, 13), (E_['CH'].intersection(K_), 30, 17)):
    for l_ in lin(l):
        for i, d in enumerate(np.arange(10, l_.length, st_)):
            for sg in (-1, 1): a, b = np.array(l_.interpolate(d).coords[0]), np.array(l_.interpolate(min(d + 5, l_.length)).coords[0]); u = (b - a) / (np.linalg.norm(b - a) + 1e-9); x, y = pt(a + np.array([-u[1], u[0]]) * of * sg); o.append('<circle cx="%.1f" cy="%.1f" r="4.4" fill="%s"/>' % (x, y, TREEC))
gone = unary_union([B.PARK0.buffer(-3)]); vis = lambda q: lin(q.difference(gone).difference(E_['OLDB'].buffer(2)))
for *_, q, k_ in ELK: o += [line([pt(c) for c in z.coords], '#E3A58E', 6) for z in vis(q)] if k_ == 'c' else []
for i in (0, 5): o += [line([pt(c) for c in z.coords], RED, 2.6, '9 7', 'butt') for z in lin(ELK[i][2])]
o += [line([pt(c) for c in z.coords], '#E3A58E', 4) for q in E_['OPEN'] for z in vis(q.intersection(K_.buffer(20))) if z.length > 12]
o += [F(q, PAPER) + pen.line(LineString(q.exterior.coords), RED, 10) for q in (E_['SQ'][0], E_['SQ'][2])] + [icon(k_, *pt((q.x, q.y))) for k_, q in ic2]
ne_ = box(443470, 4110700, 443700, 4111400); o.insert(-len(ic2) - 2, ''.join(rail(z, new=True) for z in lin(NEW.intersection(ne_))) + stop((P.SC_.x, P.SC_.y)) + P.TR_); map2 += o   # the metro and its station stay above the new streets
s = [rect(0, 0, W, H, GROUND)]; MH = 1400; TOP = 205
for i, (x, m_) in enumerate(((30, map1), (1570, map2))): s.append('<svg x="%d" y="%d" width="%d" height="%d" viewBox="0 130 %d %d">%s</svg>' % (x, TOP, MW, MH, MW, MH, ''.join(m_)))
s.append(T(60, 84, 'ONE DESIGN, TWO STEPS', 27, OXBLOOD, 'start', 700, 6) + T(56, 176, 'HALF NOW, ALL LATER', 92, OXBLOOD, 'start', 700, -1.5))
num = lambda x, y, n, t, sub: '<circle cx="%d" cy="%d" r="30" fill="%s"/>' % (x + 30, y, RED) + T(x + 30, y + 13, n, 37, PAPER, 'middle', 700, 0) + T(x + 78, y - 2, t, 30, OXBLOOD, 'start', 700, 4) + T(x + 78, y + 28, sub, 21, INK3, 'start', 500, 0)
s += [num(60, 268, '1', 'THE BASE STAYS', 'we build the west half'), num(1600, 268, '2', 'THE BASE LEAVES', 'the same streets go on'), line([(1500, 250), (1500, 1590)], '#CFC8BE', 1.6, '2 7')]
sb = lambda m: 60 + m * k; y = 1572; s.append(''.join(rect(sb(a), y, (b - a) * k, 9, c, 'stroke="%s" stroke-width="1.6"' % INK) for a, b, c in ((0, 250, INK), (250, 500, PAPER), (500, 1000, INK))) + ''.join(T(sb(m_), y - 12, t, 18, INK, 'middle', 600, 0) for m_, t in ((0, '0'), (250, '250'), (500, '500'), (1000, '1,000 m'))) + '<g transform="translate(%.0f %d)"><circle r="21" fill="none" stroke="%s" stroke-width="2.4"/><path d="M0,-32 L8,6 L0,1 L-8,6 Z" fill="%s"/></g>' % (sb(1000) + 90, y - 4, INK, INK) + T(sb(1000) + 90, y - 42, 'N', 17, INK, 'middle', 700, 0))
# legend beside the maps, in the empty south-west of each
s.append(''.join(icon(k_, 78 + (i // 6) * 228, 1262 + (i % 6) * 40, 15) + T(106 + (i // 6) * 228, 1268 + (i % 6) * 40, n, 18, INK, 'start', 500, 0, (GROUND, 6)) for i, (k_, n) in enumerate(NAMES.items())))
for i, (n, c, d) in enumerate((('Metro, south extension', MET, 0), ('New metro and train', MET, 1), ('Shopping front', SHOPC, 2), ('Main street', DK5, 2), ('Homes', HOMEW, 2), ('Work', WORKC, 2), ('Public places', GOLD, 2), ('Gardens and sport', '#CDD79B', 2))):
    x, y = 1600 + (i // 4) * 290, 1452 + (i % 4) * 36; s.append((rect(x + 20, y - 9, 26, 18, c, 'stroke="%s" stroke-width="1.4"' % INK3) if d == 2 else line([(x, y), (x + 64, y)], c, 9, '19 10' if d else '', 'butt') + ('' if d else line([(x + 4, y), (x + 64, y)], PAPER, 3.4, '1 11'))) + T(x + 78, y + 6, n, 18, INK, 'start', 600, 0, (GROUND, 6)))
# ---------------------------------------------------------------- what happens to each part
class Mi(Ob):
    def p(o, c): u, v = c[0] - 441400, 4110850 - c[1]; return o.x + u * .098 + (2800 - v) * .018, o.y + v * .054 + u * .005
A_ = K.BASE; Y1 = 1660; s.append(line([(60, Y1 - 28), (W - 60, Y1 - 28)], RED, 3)); s1 = lambda o, c: o.fill(BU[2], c) + o.fill(BU[3], c) + o.fill(BU[4], c) + o.fill(BU[5], c) + o.fill(BU[6], SHOPC); fence = K.FENCE.intersection(K.BASE); hl_ = '#8E9A50'
MI = [('NOTHING IS LOST', 'step 1 stays as it is', lambda o: s1(o, '#C9A79C')),
      ('STREETS GO ON', 'through the fence to Armilla', lambda o: ''.join(o.line(q, '#CFC8BE', 24) for *_, q, k_ in B.LK if k_ == 'c') + ''.join(o.line(q.intersection(A_), RED, 34) for *_, q, k_ in ELK if k_ == 'c')),
      ('THE HILL IS A PARK', 'the green middle of the city', lambda o: o.fill(BU[2], '#E9E3DA') + o.fill(BU[3], '#E9E3DA') + o.fill(EH, '#E9E3DA') + o.fill(B.HILL, hl_)),
      ('THE RUNWAY IS A WALK', 'from the metro to the river', lambda o: o.fill(EH, '#E9E3DA') + o.fill(B.RL.buffer(34, cap_style=2), hl_) + o.line(ELK[0][2].intersection(A_), RED, 12)),
      ('OLD BUILDINGS LIVE', 'museum, library, town offices', lambda o: o.fill(EH, '#E9E3DA') + o.fill(E_['OLDB'], GOLD)),
      ('NEW HOMES JOIN', 'around a second main street', lambda o: s1(o, '#E3DBD1') + o.fill(EH, '#D0806F') + o.fill(EU[5], DK5))]
for i, (n, sub, f) in enumerate(MI):
    x = 60 + i * 484; o = Mi(x + 40, Y1 + 8); s.append(o.fill(translate(A_, 20, -50), INK, .13) + o.fill(A_, '#FFFFFF') + f(o) + o.fill(A_, 'none', 1, OXBLOOD, 12) + (o.line(fence, INK, 9, '36 26') if i in (0, 1) else '') + T(x, Y1 + 214, n, 21, INK, 'start', 700, 1.4) + T(x, Y1 + 241, sub, 18, INK3, 'start', 500, 0))
# ---------------------------------------------------------------- the same cut, twice
f0 = K.FENCE.interpolate(K.FENCE.project(Point(443380, 4108880))); n_ = 14.2; X_ = lambda a: 60 + a * n_; m = 31.6; pq = m * 1.72 / 100 * n_ / m * 1.12
e_ = [0]
for w_ in (11, 12, 24, STR, TRK + HLW): e_.append(e_[-1] + w_)
FX = e_[-1]; cl = lambda a: B.ceil_(f0.x - (FX - a), f0.y); END = (W - 120) / n_
def house(a, w, fl, roof, G2, k_=0):
    h_ = fl * 3.2 + .9; o = [rect(X_(a), G2 - h_ * n_, w * n_, h_ * n_, '#EFE3DC'), rect(X_(a) - 4, G2 - h_ * n_ - 3, w * n_ + 8, 8, roof)]
    for z in range(fl):
        y0 = G2 - (z * 3.2 + .3) * n_; o.append(rect(X_(a), y0 - 3.1 * n_, w * n_, 3.5, OXBLOOD) if z < fl - 1 else '')
        for j, wx in enumerate(np.linspace(a + 1.6, a + w - 3.0, 3 if w < 20 else 6)): o.append(rect(X_(wx), y0 - 2.5 * n_, 1.4 * n_, 1.7 * n_, LIGHTBLUE) if (j + z + k_) % 3 else person(X_(wx + .7), y0, pq, j % 2 == 0, 'stand', top=(RED, BLUEDEEP, CHART)[(j + z) % 3], skin=(j + 2 * z + k_) % 5, hs=('long', 'short', 'bun')[(j + z) % 3]))
    return ''.join(o)
def street(a, G2, i): return vtree(X_(a + 1.6), G2, 5.4 * n_, i) + person(X_(a + 2.6), G2, pq, i % 2 == 1, top=(CHART, RED, BLUEDEEP)[i % 3], skin=2 + i % 2, hs='long') + car_f(X_(a + 5.6), G2, n_, BLUEDEEP if i % 2 else CHART) + car_f(X_(a + 8.4), G2, n_, RED)
HP = [(0, 0), (5, .45), (14, 1.9), (23, 3.9), (31, 4.6), (39, 4), (49, 1.8), (57, .4), (62, 0)]; hc = list(K.S(*[(a * 10, z * 10) for a, z in HP]).coords); HX, HY = [c[0] / 10 for c in hc], [max(0, c[1] / 10) for c in hc]; hb = lambda a: float(np.interp(a, HX, HY)); h0 = e_[4]; hx = lambda a: h0 + TRK + a * HLW / 62
for step, Y0, G2 in ((1, 1946, 2262), (2, 2360, 2680)):
    s.append(line([(60, Y0), (W - 60, Y0)], RED, 3) + '<circle cx="78" cy="%d" r="20" fill="%s"/>' % (Y0 + 46, RED) + T(78, Y0 + 55, str(step), 25, PAPER, 'middle', 700, 0) + T(114, Y0 + 55, ('THE HILL STOPS THE NOISE', 'THE HILL JOINS TWO NEIGHBOURHOODS')[step - 1], 27, OXBLOOD, 'start', 700, 6))
    s.append(house(0, 11, 2, '#B5ADA3', G2, 2) + street(e_[1], G2, 0) + house(e_[2], 24, 2, WORKC, G2, 1) + street(e_[3], G2, 1))
    s.append(poly([(X_(hx(a)), G2 - z * n_) for a, z in zip(HX, HY)], '#A4A765'))
    s.append(tram_g(X_(h0 + 3), G2, n_, BLUEDEEP) + tram_g(X_(h0 + 7), G2, n_, BLUEDEEP))
    for i, (a, z) in enumerate(((4, 4.6), (11, 4.8), (18, 4.2), (46, 4.2), (54, 4.5))): s.append(vtree(X_(hx(a)), G2 - hb(a) * n_ + 2, (z + 1.4 * (step == 2)) * n_, i)); assert step == 2 or hb(a) + z < cl(hx(a))
    s += [shrub(X_(hx(a)), G2 - hb(a) * n_ + 2, 24, i) for i, a in enumerate((21.5, 25, 38.5, 42))]
    s.append(cyclist(X_(hx(28.6)), G2 - hb(28.6) * n_, pq, frame=INK, top=RED) + person(X_(hx(31.4)), G2 - hb(31.4) * n_, pq, top=BLUEDEEP, skin=3) + person(X_(hx(32.6)), G2 - hb(32.6) * n_, pq, top=CHART, hs='long', dress=True, skin=1) + stroller(X_(hx(35)), G2 - hb(35) * n_, pq, True, top=OXBLOOD, skin=2))
    lab_ = [(5.5, 'HOMES'), (e_[2] + 12, 'WORK'), (h0 + 5, 'TRAIN'), (hx(31), 'GREEN HILL' if step == 1 else 'HILL PARK')]; dm = [(e_[1], e_[2], 'walk', '12 m'), (e_[3], e_[4], 'walk', '12 m'), (e_[4], e_[4] + TRK, 'rail', '%d m' % TRK), (e_[4] + TRK, e_[5], 'green', '%d m' % HLW)]
    if step == 1:
        cp = [(a, cl(a)) for a in range(0, int(FX) + 1, 11)]; s.append(line([(X_(a), G2 - v * n_) for a, v in cp], BLUEDEEP, 3, '13 9', 'butt') + T(X_(e_[2] + 12), G2 - cl(e_[2] + 12) * n_ - 14, 'FLIGHT CEILING', 19, BLUEDEEP, 'middle', 700, 2))
        for i in range(3): x = X_(FX + .5) + i * 11; s.append(line([(x, G2), (x, G2 - 3 * n_), (x - 6, G2 - 3.5 * n_)], RED, 3))
        if os.environ.get('BASE_CUT'):
            im = Image.open(os.environ['BASE_CUT']); b = io.BytesIO(); im.save(b, 'PNG'); w = 20 * n_; x = X_(FX + 46); h = w * im.height / im.width; s.append('<image href="data:image/png;base64,%s" x="%.1f" y="%.1f" width="%.1f" height="%.1f"/>' % (base64.b64encode(b.getvalue()).decode(), x, G2 - h + 2, w, h))
        s.append(rect(X_(FX + 4), G2, (END - FX - 4) * n_, 9, '#B9B1A7')); lab_ += [(FX + 1.4, 'FENCE'), (FX + 55, 'AIR BASE')]
    else:
        q0 = FX; s.append(street(q0, G2, 2) + house(q0 + 12, 12, 3, '#8A8178', G2, 0) + vtree(X_(q0 + 28), G2, 6 * n_, 1) + child(X_(q0 + 31), G2, pq, top=RED, skin=2) + child(X_(q0 + 32.4), G2, pq, top=CHART, skin=4, flip=True) + person(X_(q0 + 34.4), G2, pq, top=BLUEDEEP, skin=1, hs='bun') + house(q0 + 38, 12, 3, '#8A8178', G2, 1))
        r0 = q0 + 50; s.append(rect(X_(r0), G2 - 4, (END - r0) * n_, 6, '#A4A765') + ''.join(vtree(X_(r0 + a), G2, 6.6 * n_, i) for i, a in enumerate((4.5, 17.5, 27))) + cyclist(X_(r0 + 9), G2, pq, frame=INK, top=BLUEDEEP) + person(X_(r0 + 12.4), G2, pq, top=RED, hs='long', dress=True, skin=1) + person(X_(r0 + 13.6), G2, pq, top=CHART, skin=3) + dog(X_(r0 + 15.4), G2, pq * 1.1, True) + stroller(X_(r0 + 23), G2, pq, False, top=OXBLOOD, skin=2)) if END - r0 > 20 else None
        lab_ += [(q0 + 31, 'NEW HOMES, 3 FLOORS'), ((r0 + END) / 2, 'RUNWAY WALK')]; dm += [(q0, q0 + 12, 'walk', '12 m')]
    s.append(line([(60, G2), (W - 60, G2)], INK, 3.4, cap='butt') + ''.join(rect(X_(a), G2 + 6, (b - a) * n_, 28, SWC[k_]) + T(X_((a + b) / 2), G2 + 27, t_, 18, INK, 'middle', 700, 0) for a, b, k_, t_ in dm) + ''.join(T(X_(a), G2 + 62, t_, 20, INK, 'middle', 700, 2) for a, t_ in lab_))
SVG = ''.join(s); open(os.path.join(OUT, 'steps.svg'), 'w').write('<svg width="%d" height="%d" viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" style="font-family:\'IBM Plex Sans\',sans-serif">%s</svg>' % (W, H, W, H, SVG.replace('<image href', '<image xlink:href').replace('<textPath href', '<textPath xlink:href')))
open(os.path.join(OUT, 'steps.html'), 'w').write('<!doctype html><html><head><meta charset="utf-8"><style>%s*{margin:0;padding:0}body{width:%dpx;height:%dpx;overflow:hidden}@page{size:%dpx %dpx;margin:0}</style></head><body><svg width="%d" height="%d" viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg" style="font-family:Plex,sans-serif;display:block">%s</svg></body></html>' % (CSS, W, H, W, H, W, H, W, H, SVG))
print('homes, estimate: step 1 %d, step 2 adds %d' % (round(sum(B.hom.values())), round(E_['homes'])))
