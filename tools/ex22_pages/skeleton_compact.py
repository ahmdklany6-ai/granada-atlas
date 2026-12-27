"""Unit 03, alternative 4 of the whole base (owner, 27 Dec 2026: the compact one). Build less: everything new stands between Calle Toril, Camino de Gabia and the east side, near the three stops; all the west and the south stay fields.
Streets, river park, train and stops are those of skeleton_streets.py, but Camino de Churriana (4) goes on as a walk, so no road cuts the fields. Same arguments as skeleton_programme_v4.py. Also writes areas.json for the walking distances."""
import os
_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'skeleton_streets.py')).read()
def _r(a, b, n=1):
    global _s
    assert _s.count(a) == n, (_s.count(a), a); _s = _s.replace(a, b)
_r("for z in FC: G_.setdefault(use(z), []).append(z)\n", r"""gb = lambda x: 800 + (x - 1164.7) * (.572 if x > 1164.7 else .4792); left = base.difference(YB); G_['Hangars and old base, public'] = [YB]
ORDER = [('Offices, shops below', [(mx(442) - 42, 442), (mx(442) + 42, 442), (mx(538) + 42, 538), (mx(538) - 42, 538)]), ('Offices, shops below', [(mx(586) - 42, 586), (mx(586) + 42, 586), (1213, 684), (1129.6, 671)]),
    ('Offices, shops below', [(1167.4, 743.5), (1240, 758.6), (1232, gb(1232)), (1164.7, 800)]), ('University', [(1092.2, 665), (1171.7, 677.6), (1164.7, 800), (1111, 774)]),
    ('Student homes, cafés below', [(1171.7, 677.6), (1244, 689), (1240, 758.6), (1167.4, 743.5)]), ('Homes north', [(1042, 380), (mx(380), 380), (1182.2, 490), (1072, 550), (1049, 418)]),
    ('Labs', [(1072, 550), (1182.2, 490), (mx(677), 677.6), (1092.2, 665)]), ('Homes', [(mx(380), 380), (1340, 380), (1299.4, 436.4), (1279, 438), (1182.2, 490)]),
    ('Homes', [(1171.7, 677.6), (1340, 704.2), (1300, gb(1300)), (1164.7, 800)]), ('Gardens and green walks', [(1182.2, 490), (1279, 438), (1340, 430), (1340, 704.2), (1171.7, 677.6)])]
for k, p in ORDER: z = PG_(*p).buffer(0).intersection(left); G_.setdefault(k, []).append(z); left = left.difference(z)
G_['Fields'] = [left]
""")
_r("print('left over m2'", "json.dump({k: g.__geo_interface__ for k, g in nz.items()}, open(sys.argv[2] + '/areas.json', 'w')); print('left over m2'")
_r("cr = [LN(*p) for _, p in STREETS[1:]]; wk = [LN(*p) for _, p in WALKS]", "cr = [LN(*p) for n, p in STREETS[1:] if n != 'Camino de Churriana']; wk = [LN(*p) for _, p in WALKS] + [LN(*STREETS[3][1])]")
_r("[n for n, _ in STREETS[1:]]", "[n for n, _ in STREETS[1:] if n != 'Camino de Churriana']"); _r("[n for n, _ in WALKS]", "[n for n, _ in WALKS] + ['Camino de Churriana']"); _r("'#74362D' if i < 7 else OLV", "'#74362D' if i < 7 and i != 3 else OLV", 2)
_r("PL = U([plate(900, 476, 215, 78, -12.8), plate(1240, 910, 395, 64, -82), plate(1193, 715, 225, 66, 93)])", "PL = U([plate(1097, 470, 215, 74, 0), plate(1207, 718, 255, 62, 0), plate(1206, 516, 215, 66, 0), plate(1200, 632, 225, 62, 93), plate(1203, 776, 215, 66, 0)])")
_r("'Churriana, along labs and fields'", "'Churriana, the edge between town and fields'"); _r("'Churriana centre to the road to Las Gabias'", "'walk through the fields to the road to Las Gabias'")
a = _s.index("(('Fields', 925, 575, 84)"); b = _s.index("('Fields', 1190, 900, 48))") + len("('Fields', 1190, 900, 48))")
_s = _s[:a] + "(('Fields', 890, 575, 100), ('Homes', 1097, 470, 54), ('Homes', 1262, 812, 44, -81), ('Homes', 1240, 425, 46), ('River road', 905, 790, 48, 48), ('Students', 1207, 718, 42), ('Offices', 1206, 516, 46), ('Offices', 1200, 632, 46, 93), ('Offices', 1203, 776, 46), ('Labs', 1107, 600, 48), ('Old base', 1275, 545, 50), ('Garden', 1250, 650, 46), ('University', 1140, 698, 35), ('Fields', 1218, 900, 54))" + _s[b:]
exec(_s)
