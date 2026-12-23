"""Exercise 2.2 · The whole base as one board, laid out like the half-base board of front_board.py (owner, 23 Dec 2026).
The plan is step 2 of the adopted design (steps_board.py): the west half as it is, the land east of the fence added, the train, blocks closed from above.
The principles are those of the half base, with the ones that change when the base leaves. Section 2 is measured on the plan along one line.
usage: like steps_board.py (HALF=1, CEIL, EASTP, BAU, BASE_CUT) python3 -W ignore tools/ex22_pages/all_board.py <zones> <present_layers dir> <out dir with base_B.jpg> <font dir>"""
from steps_board import *
import steps_board as Q, front_board as P, civic_corridor as C
W, H = P.W, P.H; A_ = K.BASE
s = list(Q.map2) + P.s[P.LEG0:P.LEG1]
s.append(T(60, 84, 'ALL THE BASE', 27, OXBLOOD, 'start', 700, 6) + T(56, 176, 'THE METRO FRONT', 92, OXBLOOD, 'start', 700, -1.5)); s += P.s[P.MAP1 + 1:P.MARK_EL]
# ---------------------------------------------------------------- school and health from every block of homes, both halves (640 m straight is about 10 minutes on foot)
homes = [r[0] for r in B.R if r[1] in (2, 3, 4, 5, 6)] + [r[0] for r in ER if r[1] in (2, 3, 4, 5)]
def near_(kinds): g = unary_union([q for k_, q in list(P.PL) + pub2 if k_ in kinds]); return 100 * sum(q.area for q in homes if q.centroid.distance(g) <= 640) / sum(q.area for q in homes)
nh, ns = near_(('health', 'hospital')), near_(('school',)); print('whole base, homes near health %.0f %%, school %.0f %%' % (nh, ns)); assert ns > 95        # the south-east corner is farther from a health centre, so the board speaks of the school only
# ---------------------------------------------------------------- where the sections are cut
YC = 4110200; cut_ = LineString([(443300, YC), (443700, YC)])
def span(gs): return sorted((z.bounds[0], z.bounds[2]) for g in gs for i in [g.intersection(cut_)] for z in getattr(i, 'geoms', [i]) if z.length > 3)
fx_ = K.FENCE.intersection(cut_).x; wk_ = [z for z in span([r[0] for r in B.R if r[1] == 7])][-1]; ea_ = span([r[0] for r in ER if r[1] in (2, 3, 4, 5)]); rw_ = span([Q.RW])[0]
kind = lambda z: next(r[1] for r in ER if r[0].distance(Point(sum(z) / 2, YC)) < 1); x0_ = wk_[0]; b1, b2 = [z for z in ea_ if z[1] < rw_[0]][-2:]; b3 = [z for z in ea_ if z[0] > rw_[1]][0]
print('cut: work', [round(v - x0_) for v in wk_], 'train and hill to', round(fx_ - x0_), 'blocks', [(round(a - x0_), round(b - x0_), kind((a, b))) for a, b in (b1, b2, b3)], 'runway', [round(v - x0_) for v in rw_])
s.append(P.mark(P.m0, P.nv, 105, '1') + P.mark(((x0_ + b3[1]) / 2, YC), (1, 0), (b3[1] - x0_) / 2 + 26, '2') + P.mark(B.M4.interpolate(.74, normalized=True).coords[0], (1, -.05), 84, 'A', False) + P.mark((443010, 4110020), (1, 0), 55, 'B', False) + P.mark(B.LK[5][2].interpolate(620).coords[0], (.55, .83), 95, 'C', False))
# ---------------------------------------------------------------- the principles
LX = P.LX; s.append(T(LX, 84, 'BUILDING PRINCIPLES', 27, OXBLOOD, 'start', 700, 6))
class Oa(P.Ob):
    def p(o, c): u, v = c[0] - 441400, 4110850 - c[1]; return o.x + u * .108 + (2800 - v) * .02, o.y + v * .061 + u * .0055
inb = lambda g_: g_.intersection(A_.buffer(60)); PALE = '#E6DFD5'; WH = unary_union([BU[2], BU[3], BU[4], BU[5]]); SQS = U(list(B.SQ) + [E_['SQ'][0], E_['SQ'][2]])
LAY = [('METRO AND SHOPS', 'on the edge of Churriana', SHOPC, lambda o: o.fill(BU[6], SHOPC) + P.LAY0[0][3](o)),
       ('THE STREETS GO ON', 'from Churriana to Armilla', '#D98F77', lambda o: ''.join(o.line(q, '#D98F77', 26) for *_, q, k_ in list(B.LK) + list(ELK) if k_ == 'c') + ''.join(o.line(q, '#D98F77', 13) for q in B.OPEN if q.distance(B.BASE) < 5) + o.fill(SQS, RED)),
       ('TWO HIGH CENTRES', '5 floors, 2 to 4 around', DK5, lambda o: P.hts(o) + o.fill(EU[2], '#E9B9AC') + o.fill(EU[3], '#D0806F') + o.fill(EU[4], '#A83E38') + o.fill(EU[5], DK5)),
       ('THE PARK GOES ON', 'river, hill and old runway', LAWNC, lambda o: o.fill(inb(unary_union([P.G5, Q.chg])), '#A9B277') + o.fill(B.OPENL, FLD) + o.fill(E_['OPENL'], FLD) + o.fill(Q.RW, '#7F8F45') + o.fill(B.HILL, '#97A15A') + ''.join(o.line(v, MET, 12) for v in list(B.VAL) + [B.CH, E_['CH'].intersection(K_), inb(K.RIV)])),
       ('OLD BUILDINGS LIVE', 'museum, library, town offices', GOLD, lambda o: o.fill(WH, PALE) + o.fill(EH, PALE) + o.fill(EU[5], PALE) + o.fill(E_['OLDB'], GOLD)),
       ('DAILY LIFE NEARBY', 'a school in 10 min from home', GOLD, lambda o: o.fill(P.PUBS, GOLD) + o.fill(U([q for _, q in pub2]), GOLD) + o.fill(SQS, RED))]
for i, (n, sub, c, f) in enumerate(LAY):
    y = 116 + i * 232; o = Oa(LX + 4, y); s.append(o.fill(translate(A_, 20, -50), INK, .13) + o.fill(A_, '#FFFFFF') + f(o) + o.fill(A_, 'none', 1, OXBLOOD, 12))
    if i: s.append(line([(LX + 380, y - 20), (LX + 640, y - 20)], '#CFC8BE', 1.6, '2 7'))
    x = LX + 392; s.append(rect(x, y + 52, 30, 30, c) + T(x + 44, y + 75, n, 20, INK, 'start', 700, 1.4) + T(x + 44, y + 100, sub, 17, INK3, 'start', 500, 0))
s += P.s[P.RX_EL:P.SEC2_EL]                                                   # the shopping front, the street sections and section 1 are the same
# ---------------------------------------------------------------- section 2: work, train, hill park, two blocks of the new centre, runway walk
G2, Y2 = 2424, 2116; s.append(line([(60, Y2), (W - 60, Y2)], RED, 3) + '<circle cx="75" cy="%d" r="17" fill="%s"/>' % (Y2 + 44, INK) + T(75, Y2 + 52, '2', 21, PAPER, 'middle', 700, 0) + T(108, Y2 + 54, 'THE HILL JOINS TWO NEIGHBOURHOODS', 27, OXBLOOD, 'start', 700, 6))
r_ = lambda v: round(v - x0_); w1 = r_(wk_[1]); fe = r_(fx_); t0 = fe - HLW - TRK; (a1, z1), (a2, z2), (a3, z3), (p0, p1) = [(r_(a), r_(b)) for a, b in (b1, b2, b3, rw_)]; f1, f2, f3 = (kind(z) for z in (b1, b2, b3)); assert t0 - w1 == STR
n_ = (W - 120) / z3; X_ = lambda a: 60 + a * n_; pq = P.pp * n_ / P.m * 1.12; ROOF = {5: DK5, 4: '#8A8178', 3: '#8A8178', 2: '#B5ADA3'}
bld = lambda a, b, fl, roof, k_=0, sh=False: C.house(X_(a), G2, b - a, fl, roof, n_, pq, k_, shops=sh)
who = lambda a, **q: person(X_(a), G2, pq, **q)
s.append(bld(0, w1, 2, WORKC, 1) + bld(a1, z1, f1, ROOF[f1], 2) + bld(a2, z2, f2, ROOF[f2], 1, f2 == 5) + bld(a3, z3, f3, ROOF[f3], 3))
hx = lambda a: t0 + TRK + a * HLW / 62
s.append(poly([(X_(hx(a)), G2 - z * n_) for a, z in zip(Q.HX, Q.HY)], '#A4A765') + tram_g(X_(t0 + 3), G2, n_, BLUEDEEP) + tram_g(X_(t0 + 7), G2, n_, BLUEDEEP))
s += [vtree(X_(hx(a)), G2 - Q.hb(a) * n_ + 2, z * n_, i) for i, (a, z) in enumerate(((4, 6), (11, 6.2), (18, 5.6), (46, 5.6), (54, 5.9)))] + [shrub(X_(hx(a)), G2 - Q.hb(a) * n_ + 2, 22, i) for i, a in enumerate((21.5, 25, 38.5, 42))]
s.append(cyclist(X_(hx(28)), G2 - Q.hb(28) * n_, pq, frame=INK, top=RED) + person(X_(hx(31.2)), G2 - Q.hb(31.2) * n_, pq, top=BLUEDEEP, skin=3) + person(X_(hx(32.8)), G2 - Q.hb(32.8) * n_, pq, top=CHART, hs='long', dress=True, skin=1) + stroller(X_(hx(35.4)), G2 - Q.hb(35.4) * n_, pq, True, top=OXBLOOD, skin=2))
for a, wd, i in ((w1, STR, 0), (fe, a1 - fe, 1), (z1, a2 - z1, 2)): s.append(vtree(X_(a + 1.7), G2, 5.4 * n_, i) + who(a + 3, flip=i == 1, top=(CHART, RED, BLUEDEEP)[i], skin=2 + i % 2, hs='long') + car_f(X_(a + wd - (5.6 if wd > 11 else 3)), G2, n_, (BLUEDEEP, CHART, RED)[i]) + (car_f(X_(a + wd - 2.6), G2, n_, (RED, INK3, CHART)[i]) if wd > 11 else ''))
# the walk on the old runway, with the shops on one side and homes on the other
s.append(rect(X_(p0), G2 - 4, (p1 - p0) * n_, 6, '#A4A765') + ''.join(vtree(X_(p0 + a), G2, 6.6 * n_, i) for i, a in enumerate((4, 30))) + cyclist(X_(p0 + 9.6), G2, pq, frame=INK, top=BLUEDEEP) + who(p0 + 13.4, top=RED, hs='long', dress=True, skin=1) + who(p0 + 15, top=CHART, skin=3) + dog(X_(p0 + 17), G2, pq * 1.1, True) + stroller(X_(p0 + 22), G2, pq, False, top=OXBLOOD, skin=2) + cyclist(X_(p0 + 25.6), G2, pq, frame=INK, top=CHART))
s.append(who(z2 + 2.2, top=OXBLOOD, skin=4, hs='bun') + who(z2 + 3.8, flip=True, top=CHART, skin=0) + vtree(X_(z2 + 7), G2, 5.6 * n_, 2) + who(z2 + 10.4, top=BLUEDEEP, skin=2, hs='long', dress=True) + child(X_(z2 + 11.6), G2, pq, top=RED, skin=2))
s.append(child(X_(p1 + 2.6), G2, pq, top=CHART, skin=4) + child(X_(p1 + 4), G2, pq, top=RED, skin=2, flip=True) + vtree(X_(p1 + 7), G2, 5.6 * n_, 1) + who(p1 + 10.6, flip=True, top=RED, skin=1, hs='bun'))
s.append(line([(60, G2), (W - 60, G2)], INK, 3.4, cap='butt'))
for a, b, k_ in ((w1, t0, 'walk'), (t0, t0 + TRK, 'rail'), (t0 + TRK, fe, 'green'), (fe, a1, 'walk'), (z1, a2, 'walk'), (z2, p0, 'walk'), (p0, p1, 'green'), (p1, a3, 'walk')): s.append(rect(X_(a), G2 + 6, (b - a) * n_, 30, SWC[k_]) + T(X_((a + b) / 2), G2 + 28, '%d m' % (b - a), 19, INK, 'middle', 700, 0))
s += [T(X_(a), G2 + 66, t_, 20, INK, 'middle', 700, 2) for a, t_ in ((w1 / 2, 'WORK'), (t0 + TRK / 2, 'TRAIN'), (t0 + TRK + HLW / 2, 'HILL PARK'), ((a1 + z1) / 2, 'HOMES, %d FLOORS' % f1), ((a2 + z2) / 2, 'SHOPS, HOMES ABOVE' if f2 == 5 else 'HOMES, %d FLOORS' % f2), ((p0 + p1) / 2, 'RUNWAY WALK'), ((a3 + z3) / 2, 'HOMES'))]
SVG = ''.join(s); HEAD = 'width="%d" height="%d" viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg"' % (W, H, W, H)
open(os.path.join(OUT, 'all.svg'), 'w').write('<svg %s xmlns:xlink="http://www.w3.org/1999/xlink" style="font-family:\'IBM Plex Sans\',sans-serif">%s</svg>' % (HEAD, SVG.replace('<image href', '<image xlink:href').replace('<textPath href', '<textPath xlink:href')))
open(os.path.join(OUT, 'all.html'), 'w').write('<!doctype html><html><head><meta charset="utf-8"><style>%s*{margin:0;padding:0}body{width:%dpx;height:%dpx;overflow:hidden}@page{size:%dpx %dpx;margin:0}</style></head><body><svg %s style="font-family:Plex,sans-serif;display:block">%s</svg></body></html>' % (CSS, W, H, W, H, HEAD, SVG))
