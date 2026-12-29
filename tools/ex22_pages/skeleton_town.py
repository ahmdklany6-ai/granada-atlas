"""Unit 03, the map of alternative 1 with streets, water, buildings, schools (owner's notes, 28 Dec 2026; geometry in town_layout.py). Everything of skeleton_greenhouses.py stays, in the same graphic language. Same arguments."""
import os, sys
_d = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _d)
_h = open(os.path.join(_d, 'skeleton_greenhouses.py')).read(); assert _h.rstrip().endswith('exec(_g)'); exec(_h.rstrip()[:-len('exec(_g)')])
assert _g.count('exec(_m)') == 1
if os.environ.get('SOUTH', '1') == '1':                                                                                            # the greenhouses stand by the labs and the university, in the two strips the owner drew (29 Dec 2026): (bottom, top, how many), between the field lanes
    _i, _j = _g.index('GH = _tn('), _g.index("print('greenhouses'"); _g = _g[:_i] + """_gs = ((4109500, 4109648, 6), (4109294, 4109402, 4), (4109205, 4109268, 2)); GH = U([box(443086, a, 443156, b) for a, b, n in _gs]); GL = [box(443092, y - 6.5, 443150, y + 6.5) for a, b, n in _gs for k in range(n) for y in [a + (b - a) * (k + .5) / n]]; assert ZN['Fields'][1].buffer(.5).contains(GH)
""" + _g[_j:]
    assert _g.count('F5(GH, GHB)') == 1; _g = _g.replace('F5(GH, GHB)', '*[F5(z, GHB) for z in parts(GH)]')
_g = _g.replace('exec(_m)', r'''
if os.environ.get('SOUTH', '1') == '1':                                                                                               # draft (owner, 29 Dec 2026): the main street goes down to the bridge that is there today at the south tip; the green walk takes the old line to the river
    _q("ms = LineString([g_((msx_(258), 258)), g_((1164, 812)), g_((988, 1062))]); br = g_((1096, 909.5))", """ms = LineString([g_((msx_(258), 258)), g_((1164, 812))] + _sb + [(443712, 4108014), (443565, 4107805)]); br = _sb[-1]; tail = [q for q in tail if px_(q)[1] > 1050]""")
    _q("KEY = [", """_sb = [(443490, 4108935), (443560, 4108760), (443618, 4108600), (443680, 4108415), (443745, 4108225), (443787, 4108100)]; _ml = LineString([(443455, 4109036)] + _sb); _pk = Polygon([(443737, 4108875), (443663, 4108780), (443598, 4108846), (443584, 4108880), (443680, 4108958), (443698, 4108955)]).buffer(9).difference(_ml.buffer(24))                 # the park in the south field, as he drew it; it takes the place of the green square
_gs = parts(ZN['Gardens and green walks'][1]); _sq = [z for z in _gs if z.centroid.distance(Point(443627, 4108747)) < 40]; assert len(_sq) == 1; print('park m2 %.0f instead of %.0f' % (_pk.area, _sq[0].area))
ZN['Gardens and green walks'] = (ZN['Gardens and green walks'][0], U([z for z in _gs if z is not _sq[0]] + [_pk])); ZN['Fields'] = (ZN['Fields'][0], U([ZN['Fields'][1], _sq[0].difference(_ml.buffer(.1))]).buffer(.05).buffer(-.05).difference(_pk))
KEY = [""")
    _q("msl = ms\n", """cr[1] = LN(*TL.curve((770, 456), (788, 632), (1000, 656.7), (1174, 611.8)), (1336, 570))   # one soft sloping line through the fields; the north street keeps its square corner (owner, 29 Dec 2026)
wk.append(LineString(list(smooth([(443662, 4109017), (443659, 4108910), (443659, 4108819), (443674, 4108780), (443710, 4108721), (443750, 4108678), (443804, 4108633)], 3).coords)))
msl = LineString(TL.fillet(list(ms.coords), {1: 150, len(ms.coords) - 3: 75}))
""")
    _q("((1166, 818), (1200, 836), (1207, 880), (1201, 930), (1205, 972))", "((1160, 818), (1128, 863), (1100, 902))")
_q("KEY = [", """import town_layout as TL
_p = U([ZN['Labs'][1].intersection(TL.NSCH), ZN['Homes'][1].intersection(TL.ESCH)]); ZN['Labs'] = (ZN['Labs'][0], ZN['Labs'][1].difference(_p)); ZN['Homes'] = (ZN['Homes'][0], ZN['Homes'][1].difference(_p)); ZN['Schools'] = ('#D9A9A0', _p)
KEY = [""")
_q("('University', 'University', '#C9A050', None)]", "('University', 'University', '#C9A050', None), ('Schools', 'Schools', '#D98C5F', None)]")
_q("('Labs', 1135, 508, 48, -12.8)", "('Labs', 1136.3, 527.9, 44, 3), ('School', 1149, 444, 34, -12.8), ('School', 1279, 717, 34, 0)")
_q("('Homes', 862, 484, 54, -12.8)", "('Homes', 845.4, 533.2, 48, -12.1)")
_q("('Student homes', 1252, 905", "('Student homes', 1284, 952" if os.environ.get('SOUTH', '1') == '1' else "('Student homes', 1222, 907")
_q("('Offices', 1208, 745, 50, 78)", "('Offices', 1211.7, 742.0, 46, 82)"); _q("('University', 1121, 771, 44, 77)", "('University', 1118.2, 761.0, 42, 78)")
_q("('Homes', 1275, 700, 48, -81)", "('Homes', 1261.8, 664.7, 44, 0)")
_q("add(W_, 'Names', *[TX(*a)", "add(W_, 'Names', *[TX(*a).replace('<text ', '<text paint-order=\"stroke\" stroke=\"#FFFFFF\" stroke-width=\"10\" stroke-linejoin=\"round\" ')")
_q("add(A, 'Cross streets'", """AR = {k: v[1] for k, v in ZN.items()}; NT = TL.net(AR, msl, cr, wk, HG, base, [g for g in river]); GR_, PB = TL.build(AR, msl, cr, wk, HG, base, NT); NB = [(g, k, n_) for k, n_, q in GR_ for g, f_ in q['b']]; GLS = [g for k, n_, q in GR_ for g in q['glass']]; BRG, BRP, BRC = TL.bridge(wk[0]); BRP = BRP.difference(U([b[0] for b in NB] + [l.buffer(10) for l in list(NT['car'].values())]).buffer(4)); print('on columns m2 %.0f' % BRG.area, 'columns', len(BRC), 'over other buildings m2 %.0f' % BRG.intersection(U([b[0] for b in NB])).area, 'streets m2 %.0f' % BRG.intersection(U([l.buffer(5) for l in NT['car'].values()] + [msl.buffer(20)])).area)
_z = TL.dem('.'); import numpy as np
for k, l in NT['water'].items():
    h = [_z(*l.interpolate(t).coords[0]) for t in np.arange(0, l.length, 20)] + [_z(*l.coords[-1])]; bed = np.minimum.accumulate(np.array(h)); print('water', k, 'length %.0f m' % l.length, 'from %.1f to %.1f m' % (h[0], h[-1]), 'deepest cut %.1f m' % (np.array(h) - bed).max(), 'over old buildings m2 %.0f' % l.buffer(3).intersection(U(HG)).area)
print('streets km %.1f' % (sum(l.length for l in NT['car'].values()) / 1000), 'lanes km %.1f' % (sum(l.length for l in NT['lane'].values()) / 1000), 'field lanes km %.1f' % (sum(l.length for l in NT['field'].values()) / 1000), 'streets over old buildings', {k: round(l.buffer(5).intersection(U(HG)).area) for k, l in NT['car'].items() if l.buffer(5).intersects(U(HG))})
print('buildings', {k: (sum(1 for b in NB if b[1] == k), round(sum(b[0].area for b in NB if b[1] == k))) for k in sorted({b[1] for b in NB})}); from collections import Counter; print('types', dict(Counter((k, n_) for k, n_, q in GR_))); _bu = [b[0] for b in NB] + [g for g, _ in PB]; print('overlap m2 %.0f' % (sum(g.area for g in _bu) - U(_bu).area))
BC = {'office': '#2F536A', 'home': '#A5604F', 'lab': '#4F7F98', 'student': '#7E3A2C', 'uni': '#8A6418'}; OBC = BC; WH = os.environ.get('COLOUR') != '1'; BFL = lambda k: '#FFFFFF' if WH else OBC[k]; BLN = lambda k: OBC[k] if WH else SOFT; BRK = '#B8674A'; SOFT = '#FBF6EA'; FLN = '#A09A5C'
def trees(ls, off, gap, r, no): return [q for l in ls for sd in (-off, off) for t in np.arange(gap / 2, l.length, gap) for a, b in [(l.interpolate(t), l.interpolate(min(l.length, t + 1)))] if a.distance(b) > .5 for q in [Point(a.x - (b.y - a.y) / a.distance(b) * sd, a.y + (b.x - a.x) / a.distance(b) * sd)] if not no.intersects(q)]
_no = U([g.buffer(4) for g in _bu] + [l.buffer(6) for l in list(NT['car'].values()) + list(cr)] + [l.buffer(4) for l in list(NT['lane'].values()) + list(NT['field'].values()) + list(NT['water'].values())] + [msl.buffer(26)] + HG)
TR = trees([msl.intersection(base)], 33, 24, 5, _no) + trees(NT['car'].values(), 11, 27, 4, _no); print('trees', len(TR))
add(A, 'Field lanes', L5(list(NT['field'].values()), FLN, 6)); add(A, 'Squares', *[F5(g, SOFT, BRK, 4) for g in NT['squares']]); add(A, 'Brick lanes', L5(list(NT['lane'].values()), SOFT, 12), L5(list(NT['lane'].values()), BRK, 7)); add(A, 'New streets', L5(list(NT['car'].values()), SOFT, 19), L5(list(NT['car'].values()), '#74362D', 9))
add(A, 'Water', L5(list(NT['water'].values()), SOFT, 17), L5(list(NT['water'].values()), RVR, 11), *[F5(p, RVR, SOFT, 4) for p in NT['pond'].values()])
add(A, 'Trees', *['<circle cx="%.0f" cy="%.0f" r="5" fill="#6F7F3C"/>' % q5(p.x, p.y) for p in TR]); add(A, 'Old buildings that stay', *[F5(z, '#FFFFFF' if WH else '#A67C2E', *(('#A67C2E', 3) if WH else ())) for g in HG for z in parts(g)])
add(A, 'Lawns', *[F5(g, '#B4BA7C') for k, n_, q in GR_ for g in q['lawn']]); add(A, 'Paths and small squares', *[F5(g, SOFT) for k, n_, q in GR_ for g in q['path']]); add(A, 'Small pools', *[F5(g, RVR) for k, n_, q in GR_ for g in q['water']]); add(A, 'Trees between the houses', *['<circle cx="%.0f" cy="%.0f" r="4" fill="#6F7F3C"/>' % q5(*t_) for k, n_, q in GR_ for t_ in q['tree']])
add(A, 'New buildings', *[F5(U([g.buffer(.02, join_style=2) for g, f_ in q['b']]) if n_ in (*TL.TT.BIG, 'drawn') else g_, BFL(k), BLN(k), 3) for k, n_, q in GR_ for g_ in ([None] if n_ in (*TL.TT.BIG, 'drawn') else [g for g, f_ in q['b']])]); add(A, 'Glass between the labs', *[F5(g, '#DCEBEE', '#4F7F98', 2) for g in ([] if WH else GLS)]); add(A, 'Schools, buildings', *[F5(g, '#FFFFFF' if WH else '#A64B22', '#A64B22' if WH else SOFT, 3) for g, n in PB]); add(A, 'Brick ground under the building', F5(BRP, '#D9A58C', BRK, 4))
add(A, 'Cross streets'""")
_q("add(A, 'Main street'", """add(A, 'Building on columns', F5(BRG, BFL('lab'), BLN('lab'), 4), '' if BRC else '' if WH else ''.join('<circle cx="%.0f" cy="%.0f" r="3.4" fill="%s"/>' % (*q5(*[(1 - t) * a_ + t * b_ for a_, b_ in zip(*[[(BRG.exterior.coords[i][k] * (1 - v) + BRG.exterior.coords[j][k] * v) for k in (0, 1)] for i, j in ((0, 3), (1, 2))])]), SOFT) for t in (.08, .25, .42, .58, .75, .92) for v in (.22, .78)))
_num = lambda n, t: (lambda p: '<circle cx="%.0f" cy="%.0f" r="30" fill="#fff" stroke="%s" stroke-width="7"/><text x="%.0f" y="%.0f" font-size="42" font-weight="600" text-anchor="middle" fill="#3F7088">%d</text>' % (*p, RVR, p[0], p[1] + 15, n))(q5(*NT['water'][n].interpolate(.13 if n == 1 and TL.V10 else t, True).coords[0]))
add(A, 'Water direction', L5([LineString([(c.x - 9 * ux - 7 * uy * s, c.y - 9 * uy + 7 * ux * s) for s in (1,)] + [(c.x + 5 * ux, c.y + 5 * uy)] + [(c.x - 9 * ux + 7 * uy, c.y - 9 * uy - 7 * ux)]) for l in NT['water'].values() for t in np.arange(70, l.length - 30, 130) for c, e in [(l.interpolate(t), l.interpolate(t + 6))] for ux, uy in [((e.x - c.x) / 6, (e.y - c.y) / 6)]], '#1B3557', 4))
add(A, 'Water numbers', *[_num(n, t) for n, t in (((1, .20), (2, .30), (3, .60)) if TL.V10 else ((1, .20), (2, .30), (3, .62), (4, .60)))])
add(A, 'Main street'""")
_q("(ln(DRK, 7), 'Base boundary')", "(ln(DRK, 7), 'Base boundary'), (ln('#74362D', 11), 'New street'), (ln('#B8674A', 9), 'Brick lane, no cars'), (ln('#A09A5C', 8), 'Field lane'), (ln(RVR, 12), 'Water channel, 1 to 3')")
_q("(ah('#74362D', 8), 'Cross street')", "(ah('#74362D', 8), 'Cross street')")
exec(_m)''')
exec(_g)
