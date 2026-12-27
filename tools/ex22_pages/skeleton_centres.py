"""Unit 03, alternative 3 of the whole base (owner, 27 Dec 2026: another alternative, changes only by a logic). Streets, river park, train and stops are those of skeleton_streets.py. The uses follow rules:
work and shops only round the three stops; homes go on from the neighbourhood next to them, and stop at Camino de Churriana so that the fields reach the river park and the town; the university stands between the third stop and the fields, labs on the field side of Camino de Gabia, student homes across the street;
gardens round the old base and from the stop to the river; all the rest stays fields. Same arguments as skeleton_programme_v4.py. Also writes areas.json for the walking distances."""
import os
_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'skeleton_streets.py')).read()
def _r(a, b):
    global _s
    assert _s.count(a) == 1, (_s.count(a), a); _s = _s.replace(a, b)
_r("for z in FC: G_.setdefault(use(z), []).append(z)\n", r"""gb = lambda x: 800 + (x - 1164.7) * (.572 if x > 1164.7 else .4792); left = base.difference(YB); G_['Hangars and old base, public'] = [YB]
ORDER = [('Offices, shops below', [(mx(442) - 42, 442), (mx(442) + 42, 442), (mx(538) + 42, 538), (mx(538) - 42, 538)]), ('Offices, shops below', [(mx(586) - 42, 586), (mx(586) + 42, 586), (1213, 684), (1129.6, 671)]),
    ('Offices, shops below', [(1167.4, 743.5), (1240, 758.6), (1232, gb(1232)), (1164.7, 800)]), ('University', [(1092.2, 665), (1171.7, 677.6), (1164.7, 800), (1111, 774)]),
    ('Labs', [(1111, 774), (950, gb(950)), (968, gb(950) - 50), (1102, 722)]), ('Student homes, cafés below', [(1196, gb(1196)), (1300, gb(1300)), (1300, 965), (1180, 905)]),
    ('Homes north', [(811.2, 380), (1049, 380), (1049, 418), (1057.2, NEDGE(1057.2) + 47), (811.9, NEDGE(811.9) + 47)]), ('Homes north', [(1042, 380), (mx(380), 380), (mx(677), 677.6), (1092.2, 665), (1049, 418)]),
    ('Homes', [(mx(380), 380), (1340, 380), (1299.4, 436.4), (1279, 438), (1182.2, 490)]), ('Homes', [(1171.7, 677.6), (1340, 704.2), (1300, 900), (1164.7, 800)]), ('Gardens and green walks', [(1182.2, 490), (1279, 438), (1340, 430), (1340, 704.2), (1171.7, 677.6)])]
for k, p in ORDER: z = PG_(*p).buffer(0).intersection(left); G_.setdefault(k, []).append(z); left = left.difference(z)
G_['Fields'] = [left]
""")
_r("print('left over m2'", "json.dump({k: g.__geo_interface__ for k, g in nz.items()}, open(sys.argv[2] + '/areas.json', 'w')); print('left over m2'")
_r("PL = U([plate(900, 476, 215, 78, -12.8), plate(1240, 910, 395, 64, -82), plate(1193, 715, 225, 66, 93)])", "PL = U([plate(925, 470, 215, 78, -12.8), plate(1097, 500, 215, 74, 0), plate(1229, 890, 345, 60, 0), plate(1206, 516, 215, 66, 0), plate(1200, 632, 225, 62, 93), plate(1203, 776, 215, 66, 0)])")
_r("'Churriana, along labs and fields'", "'Churriana, between homes and fields'")
a = _s.index("(('Fields', 925, 575, 84)"); b = _s.index("('Fields', 1190, 900, 48))") + len("('Fields', 1190, 900, 48))")
_s = _s[:a] + "(('Fields', 885, 595, 84), ('Homes', 925, 470, 54, -12.8), ('Homes', 1097, 500, 54), ('Homes', 1255, 735, 48), ('Homes', 1240, 425, 46), ('River road', 905, 790, 48, 48), ('Student homes', 1229, 890, 40), ('Offices', 1206, 516, 46), ('Offices', 1200, 632, 46, 93), ('Offices', 1203, 776, 46), ('Labs', 1040, 716, 48), ('Old base', 1275, 545, 50), ('Garden', 1250, 650, 46), ('University', 1140, 698, 35), ('Fields', 1234, 962, 40))" + _s[b:]
exec(_s)
