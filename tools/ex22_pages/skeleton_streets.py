"""Unit 03, alternative 2 of the whole base: the towns' own streets go on (owner, 27 Dec 2026). Every street starts at a street of today that stops at the base and keeps its direction; the river park and the train
with its stops stay where they were. The areas are what these streets cut out. Same arguments and drawing as skeleton_programme_v4.py. Street ends, names, directions: OSM tiles of the atlas; 1931: IGN MTN50 first edition.
Also writes streets.json (the lines in EPSG:25830) for the overlay on the 1931 map."""
import os
_m = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'skeleton_mixed.py')).read(); _m = _m[:_m.rindex('exec(_m)')]; exec(_m)
def _q(a, b):
    global _m
    assert _m.count(a) == 1, (_m.count(a), a); _m = _m.replace(a, b)
_q("_n = [z for z in parts(ZN['Homes'][1])", r"""from shapely.ops import polygonize
mx = lambda y: 1188 - (y - 388) * 24 / 424                                                                            # the main street of alternative 1, with the train
STREETS = [('Calle Pío Baroja', [(1183.5, 388), (1188, 388), (1164, 812), (1098.8, 905.5)]), ('Camino de Gabia', [(1280, 866), (1164.7, 800), (742, 597.5)]), ('Calle Toril', [(1049, 418), (1111, 774)]),
    ('Camino de Churriana', [(811.2, 468), (815.5, 632.8)]), ('Calle Vigo', [(1299.4, 436.4), (1279, 438), (1182.2, 490), (1072, 550)]), ('Calle Chile', [(1309.7, 699.4), (1171.7, 677.6), (1092.2, 665)]), ('Calle Uruguay', [(1294.6, 770), (1167.4, 743.5)])]
WALKS = [('Paseo de la Ermita', [(958.3, 435.4), (1163, 798)]), ('Calle Los Pinos', [(1331.4, 506.8), (1324, 494), (1260, 496), (1184, 489)])]
NEDGE = lambda x: 500.2 - (x - 696.2) * .2246; cut = [LN(*p) for _, p in STREETS] + [LN((640, NEDGE(640) + 47), (1062, NEDGE(1062) + 47)), LN((mx(380) - 34, 380), (mx(677) - 34, 677)), LN((mx(380) + 34, 380), (mx(800) + 34, 806)), LN((1255, 640), (1238, 800), (1215, 985))]
YB = U([z for z in parts(ZN['Hangars and old base, public'][1])]); from shapely.ops import unary_union as UU
def lng(l, d=40): c = list(l.coords); e = lambda p, q: (p[0] + (p[0] - q[0]) * d / math.dist(p, q), p[1] + (p[1] - q[1]) * d / math.dist(p, q)); return LineString([e(c[0], c[1])] + c[1:-1] + [e(c[-1], c[-2])])         # a little longer, so the lines meet; loose ends fall away
bl = UU([base.boundary, YB.boundary] + [lng(l) for l in cut]); FC = [z for z in polygonize(bl) if z.representative_point().within(base)]
def use(z):
    p = z.representative_point(); x, y = (p.x - VX) / PXM, (VY - p.y) / PXM; gab = 800 + (x - 1164.7) * (.572 if x > 1164.7 else .4792); tor = 1049 + (y - 418) * .1742; al = 490 - (min(x, 1279) - 1182) * .537
    if p.within(YB): return 'Hangars and old base, public'
    ee = 1255 - (y - 640) * .106 if y < 800 else 1238 - (y - 800) * .124
    if y > gab: return 'Student homes, cafés below' if x > ee else 'Fields'
    if x < tor: return 'Homes north' if y < NEDGE(x) + 47 else 'Fields'
    if x < mx(y): return 'University' if y > 665 + (x - 1092) * .158 else 'Offices, shops below' if x > mx(y) - 34 else 'Labs'
    if x < mx(y) + 34: return 'Offices, shops below'
    if y < al: return 'Homes'
    return 'Homes' if x > ee and y > 625 else 'Gardens and green walks'
G_ = {}
for z in FC: G_.setdefault(use(z), []).append(z)
wk_ = U([LN(*WALKS[0][1]).buffer(9 * PXM), LN((1072, 550), (1111, 774)).buffer(7 * PXM)]).intersection(U(G_['Fields'])); G_['Gardens and green walks'].append(wk_)
sq = Point(*g_((1164, 806))).buffer(150).intersection(base)                                                             # the square at the third stop, where three streets meet
nz = {k: U(v).buffer(.05).buffer(-.05) for k, v in G_.items()}; nz['Fields'] = nz['Fields'].difference(wk_); pk = PG_((1093.8, 829), (1166, 806), (1200, 826), (1180, 880), (1096, 911), (1040, 850)).intersection(nz['Fields']); nz['Fields'] = nz['Fields'].difference(pk); nz['Gardens and green walks'] = nz['Gardens and green walks'].union(pk)
print('left over m2', round(base.difference(U(list(nz.values()))).area)); ZN = {k: (ZN.get(k, ZN['Homes'])[0], g) for k, g in nz.items()}
_n = [z for z in ()""")
_q("""ZN['Homes north'] = (ZN['Homes'][0], U(_n)); ZN['Homes'] = (ZN['Homes'][0], U([z for z in parts(ZN['Homes'][1]) if z not in _n]))""", "pass")
_q("if (VY - z.centroid.y) / PXM < 560 and (z.centroid.x - VX) / PXM < 1190]", "]")
_q("PL = U([plate(862, 484, 215, 78, -12.8), plate(1252, 905, 395, 64, -81), plate(1208, 745, 225, 74, 78)])", "PL = U([plate(900, 476, 215, 78, -12.8), plate(1240, 910, 395, 64, -82), plate(1193, 715, 225, 66, 93)])")
# ---- the streets
a = _m.index("cr = [LN("); b = _m.index("msl = ms\n"); _m = _m[:a] + r"""cr = [LN(*p) for _, p in STREETS[1:]]; wk = [LN(*p) for _, p in WALKS]; ms = LN(*STREETS[0][1][1:])
def near_(nm, d=60): return [g for p, g in ST.values() if p.get('nm') == nm and g.distance(base) < 950]
def joined(gs, l):                                                                                                    # only the pieces that hang together with our street, not others of the same name
    on, new = [], [g for g in gs if g.distance(l) < 45]
    while new: on += new; new = [g for g in gs if g not in on and min(g.distance(k) for k in on) < 25]
    return on
OLD = [(n, joined(near_(n), LN(*p))) for n, p in STREETS + WALKS]; [print('street today', n, len(g), 'gap to our line m', round(min(k.distance(LN(*p)) for k in g))) for (n, g), (_, p) in zip(OLD, STREETS + WALKS)]
add(A, 'Streets of today that go on', *[one(L5(g, '#fff', 34), L5(g, '#D8892F', 22)) for _, g in OLD + [('', near_('Circunvalación Las Gabias - Alhendín'))]]); LAY[-1]['names'] = [n for n, _ in OLD] + ['River road']
""" + _m[b:]
_q("*[pen(l, '#74362D', 15, 78, i < 2) for i, l in enumerate(cr)]", "*[one(L5([l], '#fff', 34), L5([l], '#74362D', 22)) for l in cr]")
_q("*[pen(l, OLV, 10, 60, False, 'stroke-dasharray=\"40 34\"') for l in wk]", "*[L5([l], OLV, 10, 'stroke-dasharray=\"40 34\"') for l in wk]")
_q("add(A, 'Main street', pen(msl, STR, 58, 170, True))", "add(A, 'Main street', L5([msl], '#fff', 68) + L5([msl], STR, 54))")
_q("W_ = '5 Words'", r"""json.dump({n: [g_(q) for q in p] for n, p in STREETS + WALKS}, open(sys.argv[2] + '/streets.json', 'w'))
W_ = '5 Words'
def num(i, x, y, c): X, Y = q5(*g_((x, y))); return '<g><circle cx="%.0f" cy="%.0f" r="52" fill="%s" stroke="#fff" stroke-width="10"/><text x="%.0f" y="%.0f" font-size="66" font-weight="600" fill="#fff" text-anchor="middle">%d</text></g>' % (X, Y, c, X, Y + 23, i)
NP = [(1163, 340), (1330, 918), (1036, 366), (822, 398), (1322, 414), (1352, 702), (1332, 778), (950, 384), (1382, 514)]
add(W_, 'Street numbers', *[num(i + 1, x, y, STR if i == 0 else '#74362D' if i < 7 else OLV) for i, (x, y) in enumerate(NP)]); LAY[-1]['names'] = ['Number %d' % i for i in range(1, 10)]""")
a = _m.index("add(W_, 'Names', *[TX(*a) for a in ("); b = _m.index("    *[TX(s, x, y, f, 0, '#9A958A', 400)"); _m = _m[:a] + """add(W_, 'Names', *[TX(*a) for a in (('Fields', 925, 575, 84), ('Homes', 900, 476, 54, -12.8), ('Homes', 1268, 728, 42, -81), ('Homes', 1240, 425, 46), ('River road', 905, 790, 48, 48), ('Student homes', 1240, 910, 44, -82), ('Offices', 1193, 715, 50, 93), ('Labs', 1105, 590, 48), ('Old base', 1275, 545, 50), ('University', 1140, 698, 35), ('Fields', 1190, 900, 48))],
""" + _m[b:]
_q("('Churriana', 905, 340, 80)", "('Churriana', 935, 325, 80)")
_q("add(W_, 'Key', s)", r"""lx, ly = vx + 130, vy + 210; sl = '<rect x="%.0f" y="%.0f" width="2050" height="1330" fill="#fff" filter="url(#bl)"/>' % (lx - 330, ly - 260) + T(lx, ly, 'Where each street comes from', 58, 600)
for i, (n, w) in enumerate((('Calle Pío Baroja', 'Churriana to the river road, with the train'), ('Camino de Gabia', 'Ogíjares to Las Gabias, over the river'), ('Calle Toril', 'Churriana, along labs and fields'), ('Camino de Churriana', 'Churriana centre to the road to Las Gabias'), ('Calle Vigo', 'Armilla to the first stop'), ('Calle Chile', 'the east side to the middle stop'), ('Calle Uruguay', 'the east side to the main street'), ('Paseo de la Ermita', 'walk through the fields to the third stop'), ('Calle Los Pinos', 'walk through the old base to the first stop'))):
    y = ly + 110 + i * 92; sl += '<g><circle cx="%.0f" cy="%.0f" r="34" fill="%s"/>' % (lx + 34, y - 15, STR if i == 0 else '#74362D' if i < 7 else OLV) + T(lx + 34, y, str(i + 1), 44, 600, 'middle', '#fff') + T(lx + 100, y, n, 46, 600) + T(lx + 690, y, w, 46) + '</g>'
add(W_, 'Street list', sl); LAY[-1]['names'] = ['White behind the list', 'Title'] + [n for n, _ in STREETS + WALKS]
add(W_, 'Key', s)""")
_q("(ah('#74362D', 8), 'Cross street'), (ah(OLV, 6, 'stroke-dasharray=\"20 14\"'), 'Green walk')", "(ln('#74362D', 18), 'New street'), (ln('#D8892F', 18), 'Street today'), (ln(OLV, 8, 'stroke-dasharray=\"20 14\"'), 'Walk')")
_q("(ah(STR, 18), 'Main street')", "(ln(STR, 34), 'Main street')")
_q("add(A, 'Train stops'", "for l in LAY: l.update(names=[n for n, _ in STREETS[1:]] if l['name'] == 'Cross streets' else [n for n, _ in WALKS]) if l['name'] in ('Cross streets', 'Green walks') else 0\nadd(A, 'Train stops'")
exec(_m)
