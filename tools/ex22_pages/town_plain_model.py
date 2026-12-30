"""The team's own alternative on the big A1 sheet of town_plain.py (WIDE=1: 841 x 594 mm, 1:10,000, the towns, the metro, legend with areas), its streets
as the arrows of that sheet (owner, 30 Dec 2026: "make it big like this, the streets in the style of the big one, change nothing else in the plan").
The plan: ground and old buildings of the Rhino model (model_from_rhino.py). Taken from the team's map, because the model draws them narrower or not at all:
the river park, the farming school's ground, the green in the old base (traced by colour), the 31 numbers, all words, the three stops, the six crossing marks.
The map lies on the model with x = 1.802 px - 1627.5, y = 1231.5 - 1.802 px. The light rail with its stops is the owner's sketch (train_route.json).
Drawing only: arrows run on past the ends of the streets, streets are wider than they are, and the canal beside the main street is moved out from under the arrow.
Usage: FONT_DIR=.. MODEL=model.json MAP=map.png town_plain_model.py GEO_PKL MAIN_MAP_HTML OUT_HTML"""
import os, sys, json
os.environ['WIDE'] = '1'; here = os.path.dirname(os.path.abspath(__file__)); _s = open(here + '/town_plain.py').read(); exec(_s[:_s.index('# ---- river, land uses')])
import numpy as np, cv2, shapely; from shapely.strtree import STRtree
_a = _s.index('def striped('); exec(_s[_a:_s.index('for n, c in KIND.items()')]); T = eval(_s[_s.index('T = lambda x, y, s') + 4:].split('\n')[0])
OX, OY = 443000, 4109700; r = lambda f: [(x + OX, y + OY) for x, y in zip(f[::2], f[1::2])]; M = json.load(open(os.environ['MODEL']))
GR = {k: U([Polygon(r(q[0]), [r(h) for h in q[1:]]).buffer(0) for q in v]) for k, v in M['ground'].items()}; B1 = GR['Base']; px = lambda x, y: (1.802 * x - 1627.5 + OX, 1231.5 - 1.802 * y + OY); LS = lambda *q: LineString([px(*p) for p in q])
src = open(here + '/layers_stack_model.py').read(); i_ = src.index('OLD_USE = {'); exec(src[i_:src.index('ZON = (')])
PARKC, FIELDC, SCH, ORAP, OLDG, SQR, WAT_ = PARK, FIELD, YEL, ORA, YEL2, '#F6DCC4', WAT; STR = {'shop': (BRICK, '#F3D6CF'), 'office': (ORA, BLUE)}      # the colours of the big sheet (owner): schools as its university, market and theatre orange, the old base light yellow
# ---- traced from the map
IM = cv2.imread(os.environ['MAP'])[:, :, ::-1].astype(int); near_c = lambda c, t: (np.abs(IM - np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)])).max(axis=2) <= t).astype(np.uint8)
def trace(mask, win, close, amin):                                                                              # the coloured areas inside a window of the map, words and thin lines closed over
    m = np.zeros_like(mask); x0, y0, x1, y1 = win; m[y0:y1, x0:x1] = mask[y0:y1, x0:x1]; m = cv2.copyMakeBorder(m, 40, 40, 40, 40, cv2.BORDER_CONSTANT); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((close, close), np.uint8)); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    return U([Polygon([px(a - 39.5, b - 39.5) for a, b in q[:, 0]]).buffer(0) for q in cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0] if len(q) > 3 and cv2.contourArea(q) > amin])
green = near_c('#B8C07C', 14) | near_c('#97A25F', 14); km_ = green.copy(); yy, xx = np.mgrid[0:1600, 0:1600]
low = yy > np.interp(xx, [0, 60, 90, 210, 262, 1600], [326, 326, 400, 505, 500, 500]); low &= ~((xx > 1180) & (yy < 1100)) & ~((xx < 424) & (yy > 1009))
RP = trace((km_ & low).astype(np.uint8), (0, 320, 1360, 1600), 15, 900).buffer(14).buffer(-20).buffer(6).simplify(2); RP = U(parts(RP) + parts(GR['River park'])).buffer(5).buffer(-5)
RP = U([z for z in parts(RP) if z.area > 3000]); YL = trace(near_c('#EBC75E', 16), (1204, 515, 1500, 1040), 21, 300).intersection(B1.buffer(1)); _w = box(*px(1366, 607), *px(1441, 515)); YL = U([YL.difference(box(*px(1443, 607), *px(1500, 515))), GR['Farming school, land'], GR['Gardens and green walks'].intersection(_w), GR['Test fields'].intersection(_w)]).buffer(7).buffer(-7).intersection(B1).difference(U([GR[k] for k in ('Offices, land', 'New streets', 'Main street')])).simplify(1)
OG = trace(green, (1400, 185, 1520, 300), 3, 40).simplify(1); print('river park m2: model %.0f, map %.0f; school ground m2: model %.0f, map %.0f' % (GR['River park'].area, RP.area, GR['Farming school, land'].area, YL.area))
# ---- the ground of the plan
add('Base_ground', F([B1], '#FFFFFF'), F([box(*px(150, 545), *px(262, 488)).intersection(B1).difference(U([GR['Homes, land'], GR['Fields']]))], PARKC)); add('Old_base_ground', F([GR['Old base, land'].difference(YL)], OLDG)); fld = GR['Fields'].difference(U([RP, YL])); add('Fields', F([fld.buffer(3).intersection(B1)], FIELDC))
GAR = GR['Gardens and green walks'].difference(U([RP, YL])); add('Park_and_gardens', F([GAR, OG], PARKC)); add('River_park', F([RP], PARKC)); riv = [g.intersection(FR) for g in WT]
import random; r_ = random.Random(4); rp = GR['River park'].difference(U(riv).buffer(16)).buffer(-7); x0, y0, x1, y1 = rp.bounds
add('River_park_trees', *['<circle cx="%.1f" cy="%.1f" r="5.5" fill="#97A25F"/>' % (p.x - X0, Y1 - p.y) for i in range(int((x1 - x0) / 34)) for j in range(int((y1 - y0) / 34)) for p in [Point(x0 + 34 * i + (j % 2) * 17 + r_.uniform(-5, 5), y0 + 34 * j + r_.uniform(-5, 5))] if rp.contains(p)]); add('Rio_Dilar', L(riv, WAT_, 20))
add('Homes', F([GR['Homes, land']], PINK)); add('Shops_below_homes_above', striped([GR['Shops and homes, land']], 'shop')); add('Offices_and_public_services', striped([GR['Offices, land']], 'office')); add('Market_and_theatre', F([GR['Public, land']], ORAP)); add('Schools', F([YL], SCH)); add('Square_at_the_north_stop', F([GR['Squares']], SQR))
wt = GR['Water channels and pool']; pool = max(parts(wt), key=lambda p: p.area / p.length); can = wt.difference(pool.buffer(1)).difference(RP); add('Water_canals', F([can.buffer(1.2)], WAT_)); add('Field_lanes', F([GR['Field lanes'].buffer(1).difference(RP)], '#B9AB7C')); add('Water_pool', F([pool], WAT_, 'stroke="#5E8CB4" stroke-width="4"'))
OLDLOOP = [((1384, 535), (1374, 578), (1379, 589), (1398, 597), (1414, 597), (1440, 577)), ((1384, 535), (1390, 527), (1400, 524), (1420, 529), (1432, 528), (1440, 522))]      # the old loop in area 25, on the map only
UC = {'school': SCH, 'public': ORAP, 'work': BLUE}; old_ = collections.defaultdict(list)
for b in M['buildings']:
    if b['k'] == 'old': c = b['p']; n = len(c) // 2 - 1; q = (sum(c[0:2 * n:2]) / n, sum(c[1:2 * n:2]) / n); d_, u = min((math.dist(q, w), u) for u, v in OLD_USE.items() for w in v); assert d_ < 3; old_[u].append(Polygon(r(c)).buffer(0))
add('Old_base_streets', F([GR['Old base, streets'].buffer(1)], '#BDB8B0'), L([LS(*q) for q in OLDLOOP], '#BDB8B0', 9, 'stroke-linecap="round"')); [add('Old_base_' + u, F(g, UC[u], 'stroke="#8F6C22" stroke-width="1.6"')) for u, g in old_.items()]
add('Base_boundary', '<path d="%s" fill="none" stroke="#6B6560" stroke-width="4.5" stroke-dasharray="22 13"/>' % P(B1.exterior.coords, 'Z'))
# ---- streets, in the style of the main map
RED_, DRK_, OLV_, NAVY_ = '#992B2A', '#74362D', '#53461C', '#1B3557'; RC = 'stroke-linecap="round"'
def arrow(l, c, w, hd, ends=(1, 1), x=''):                                                                      # shaft and open heads, as arrow lines of the main map
    s = L([l], c, w, RC + ' ' + x); q = list(l.coords)
    for (a, b), e in zip(((q[1], q[0]), (q[-2], q[-1])), ends):
        if e: t = math.atan2(b[1] - a[1], b[0] - a[0]); s += L([LineString([(b[0] - hd * math.cos(t + k), b[1] - hd * math.sin(t + k)) for k in (.62,)] + [b] + [(b[0] - hd * math.cos(t - .62), b[1] - hd * math.sin(t - .62))])], c, w * .95, RC)
    return s
far = lambda a, b, d: (b[0] + (b[0] - a[0]) * d / math.dist(a, b), b[1] + (b[1] - a[1]) * d / math.dist(a, b))
ln_, st_ = GR['Lanes for people and bikes'], GR['New streets']; add('Lanes_for_people_and_bikes', F([ln_.buffer(3)], '#FBF6EA'), F([ln_.buffer(.4)], '#B8674A')); add('Small_streets', F([st_.buffer(5.5)], '#FBF6EA'), F([st_.buffer(1.75)], DRK_))
J = json.load(open(here + '/train_route.json')); TR = [LineString(J['lines'][k]) for k in ('west', 'east', 'south')]; add('Light_rail', L(TR, NAVY_, 15, RC + ' stroke-dasharray="1 40"')); old = lambda n, *g: add(n, '<g transform="translate(%.2f %.2f)">%s</g>' % (-QX - X0, Y1 - QY, ''.join(re.sub(r'^<g id="l\d\d">', '<g>', SRC[k_]) for k_ in g)))
old('Metro_today', 22); old('New_metro_line', 23)
GW = GR['Green walk']; loop = Polygon(max(parts(GW), key=lambda p: p.area).exterior).buffer(-6).buffer(3.3); loop = max(parts(loop), key=lambda p: p.area).exterior
def mid(x_, y_):                                                                                                # the middle of the walk near a place of the map
    a, b = px(x_, y_); c = GW.intersection(LineString([(a - 25, b), (a + 25, b)])); c = min(lines(c), key=lambda z: z.distance(Point(a, b))); return c.centroid.coords[0]
w1, w2, w3 = [LineString([mid(*p) for p in q]) for q in (((604, 185), (598, 330), (583, 640), (577, 780)), ((908, 262), (900, 500), (884, 900), (877, 1085)), ((1273, 912), (1270, 1010)))]; w4 = LS((1350, 1031), (1428, 1033)); w0 = LS((22, 172), (24, 230), (34, 305), (50, 345))
w1 = LineString([far(w1.coords[1], w1.coords[0], 45)] + list(w1.coords)[1:-1] + [far(w1.coords[-2], w1.coords[-1], 28)]); w2 = LineString([far(w2.coords[1], w2.coords[0], 20)] + list(w2.coords)[1:-1] + [far(w2.coords[-2], w2.coords[-1], 55)])
DW = 'stroke-dasharray="40 34"'; add('Bikes_and_walking', L([LineString(loop.coords)], OLV_, 8, RC + ' ' + DW), L([w3, w4, w0], OLV_, 8, RC + ' ' + DW), arrow(w1, OLV_, 10, 60, x=DW), arrow(w2, OLV_, 10, 60, x=DW))
CS = GR['Cross streets']; smooth_ = lambda q, k=4: q if not k else smooth_([q[0]] + [(a[0] * u + b[0] * v, a[1] * u + b[1] * v) for a, b in zip(q, q[1:]) for u, v in ((.75, .25), (.25, .75))] + [q[-1]], k - 1)
def cmid(l, step=15):                                                                                           # a rough line from the map, moved onto the middle of the street in the model
    o_ = []
    for d in np.arange(0, l.length, step):
        a, b = l.interpolate(max(0, d - 4)), l.interpolate(min(l.length, d + 4)); p = l.interpolate(d); t = math.dist((a.x, a.y), (b.x, b.y)); nx, ny = -(b.y - a.y) / t, (b.x - a.x) / t; c = lines(LineString([(p.x - 22 * nx, p.y - 22 * ny), (p.x + 22 * nx, p.y + 22 * ny)]).intersection(CS))
        c = [z for z in c if z.length < 17]
        if c: o_.append(min(c, key=lambda z: z.distance(p)).centroid.coords[0])
    return LineString(o_).simplify(1)
c1 = cmid(LS((172, 562), (215, 522), (262, 491), (300, 479), (340, 476), (600, 486), (1210, 511), (1370, 516), (1515, 513))); c2 = cmid(LS((1036, 118), (1220, 125), (1385, 130), (1442, 127))); c3 = LineString(smooth_([px(*p) for p in ((51, 338), (52, 400), (72, 445), (178, 509), (218, 519))], 4))
c1 = LineString([far(c1.coords[1], c1.coords[0], 40)] + list(c1.coords) + [far(c1.coords[-2], c1.coords[-1], 110)]); q_ = c2.coords; c2 = LineString([px(1024, 62), px(1031, 100), px(1034, 117)] + list(q_)[1:] + [far(q_[-2], q_[-1], 60)]); c3 = LineString([px(51, 322)] + list(c3.coords)[1:])
for n_, l in (('through', c1), ('north', c2), ('west', c3)): print('cross street', n_, '%.0f m, farthest from the model\'s street %.1f m' % (l.intersection(B1).length, max(CS.distance(Point(p)) for p in l.intersection(CS.envelope.buffer(-5)).coords) if l.intersection(CS.envelope.buffer(-5)).geom_type == 'LineString' else -1))
add('Cross_streets', arrow(c1, DRK_, 15, 78), arrow(c2, DRK_, 15, 78), arrow(c3, DRK_, 15, 52, (1, 0)))
marks = [(1030, 98), (752, 159), (602, 192), (361, 247), (208, 281), (34, 320)]; mk = ''
for a, b in marks:
    p = Point(px(a, b)); l = TR[0]; d = l.project(p); q, q2 = l.interpolate(d - 5), l.interpolate(d + 5); t = math.atan2(q2.y - q.y, q2.x - q.x); c = l.interpolate(d); mk += L([LineString([(c.x + e * math.cos(t) - s_ * 24 * math.sin(t), c.y + e * math.sin(t) + s_ * 24 * math.cos(t)) for s_ in (-1, 1)]) for e in (-15, 0, 15)], RED_, 7)
def middle(g, step=20):
    x0, y0, x1, y1 = g.bounds; o_ = []
    for y in np.arange(y1 - 1, y0, -step):
        c = lines(g.intersection(LineString([(x0 - 9, y), (x1 + 9, y)])))
        if c: o_.append(max(c, key=lambda z: z.length).centroid.coords[0])
    return LineString(o_)
ms = middle(GR['Main street'].buffer(1.5)); jx = Point(J['lines']['south'][0]); m1 = substring(ms, 0, ms.project(jx)); STP = [lines_.coords[0] for lines_ in [m1.intersection(LineString([(OX, OY + y), (OX + 1300, OY + y)])) for y in (774, 81, -612)]]
q_ = list(m1.simplify(.6).coords); _u, _v = m1.interpolate(400).coords[0], m1.interpolate(40).coords[0]; ms_ = LineString([far(_u, _v, 460)] + [q for q in q_[1:-1] if q[1] < _v[1]] + [TR[2].interpolate(230).coords[0]]); MW = 50
side = [z for z in parts(can) if z.distance(m1) < 22 and z.length > 900]; sl = substring(m1, m1.project(Point(px(1200, 520))), m1.project(Point(px(1188, 1024)))).parallel_offset(MW / 2 + 9, 'right'); print('canals beside the main street', len(side), 'moved to %.0f m from its middle' % (MW / 2 + 9)); add('Canal_beside_the_main_street', L([sl], WAT_, 12))
br = LineString([px(1350, 1566), px(1318, 1604)]); add('Bridge_of_today', *[L([br.parallel_offset(o_, 'left')], w, k) for o_, w, k in ((MW / 2 + 7, '#1E1B1A', 5), (-MW / 2 - 7, '#1E1B1A', 5))])
add('Main_street', arrow(ms_, RED_, MW, 165)); add('Train_on_the_main_street', L([substring(ms_, 460, ms_.length - 250)], '#fff', 12, RC + ' stroke-dasharray="1 40"')); add('Street_crosses_the_train', mk)
cir = lambda p, r, c, w: '<circle cx="%.1f" cy="%.1f" r="%s" fill="#fff" stroke="%s" stroke-width="%s"/>' % (p[0] - X0, Y1 - p[1], r, c, w); OST = [q for q in J['stops'] if min(l.distance(Point(q)) for l in TR) < 12]; add('Stops', *[cir(q, 24, NAVY_, 11) for q in OST], *[cir(q, 24, NAVY_, 11) for q in STP])
# ---- numbers and words, where the map has them
AR_ = [(1149, 82, 's'), (1304, 88, 'o'), (678, 192, 's'), (834, 177, 's'), (990, 162, 's'), (1146, 168, 'o'), (1263, 160, 'Theatre'), (220, 288, 's'), (362, 287, 's'), (518, 271, 's'), (674, 287, 'h'), (829, 293, 'h'), (985, 299, 'h'), (1140, 296, 'o'), (1256, 331, 'Market'), (202, 397, 'h'), (358, 401, 'h'), (513, 409, 'h'), (669, 415, 'Park'), (824, 421, 'h'), (979, 427, 'h'), (1135, 424, 'o'), (1283, 439, 'o'), (1286, 559, 'o'), (1439, 608, 'f'), (1281, 687, 'o'), (1428, 684, 'f'), (1275, 815, 'o'), (1392, 820, 'f'), (1270, 943, 'f'), (1387, 948, 'f')]
WD = {'s': ('Shops below,', 'homes above'), 'o': ('Offices,', 'public services'), 'h': ('Homes',), 'f': ('Farming', 'school')}; at = lambda x_, y_: (px(x_, y_)[0] - X0, Y1 - px(x_, y_)[1]); wd = []
for i, (a, b, k) in enumerate(AR_, 1): x, y = at(a, b); wd.append(T('%.1f' and x, y + 11, i, 32, 700) + ''.join(T(x, y + 40 + 27 * j, v, 26) for j, v in enumerate(WD.get(k, (k,)))))
for a, b, *t in ((1372, 243, 'Sports', 'hall'), (1433, 291, 'School'), (1471, 350, 'Town services'), (1466, 403, 'Clinic'), (1352, 349, 'Library', 'and hall'), (1405, 422, 'Workshops'), (1472, 537, 'Farming', 'school')): x, y = at(a, b); wd += [T(x, y + 27 * j, v, 24, 600) for j, v in enumerate(t)]
add('Numbers_and_names', *wd); w = lambda a, b, t, f, wt=600, c=INK, an='middle': T(*at(a, b), t, f, wt, an, c)
add('Words', w(793, 794, 'Fields', 72), w(1266, 238, 'Square', 26, 500), *[T(p[0] - X0 + 40, Y1 - p[1] + 9, t, 25, 600, 'start') for p, t in zip(STP, ('North stop', 'Centre stop', 'River stop'))], w(1168, 752, 'Main street and train', 25, 600, RED_, 'end'), w(1295, 1068, 'Water pool', 25, 600, '#33618A'), w(600, 1195, 'Río Dílar', 44, 500, '#4F789C'), w(1090, 1450, 'River park', 44, 600, '#3F7A3E'),
    *[T(float(a) + 2080, float(b) + 1465, t, 80, 400, 'middle', '#9A958A') for a, b, t in re.findall(r'<text x="([\d.-]+)" y="([\d.-]+)"[^>]*fill="#9A958A"[^>]*>([^<]+)', SRC[49])])
# ---- areas: every piece of the base counted with the nearest use, the main street with the blocks along it (as layers_stack_model.py), on the ground as drawn here
Z = {'Homes': GR['Homes, land'], 'Shops below, homes above': GR['Shops and homes, land'], 'Offices and public services': GR['Offices, land'], 'Market, theatre, sport, library': GR['Public, land'], 'Schools': YL, 'Old base': GR['Old base, land'].difference(YL), 'Park': U([GAR, RP.intersection(B1)]), 'Fields': fld}
x0, y0, x1, y1 = B1.bounds; xs, ys = np.meshgrid(np.arange(x0 + 1, x1, 2), np.arange(y0 + 1, y1, 2)); pt = shapely.points(xs.ravel(), ys.ravel()); shapely.prepare(B1); pt = pt[shapely.contains(B1, pt)]; gs = [(p, k) for k in Z for p in parts(Z[k])]
near_ = lambda gs, pt: np.array([k for p, k in gs])[STRtree([p for p, k in gs]).nearest(pt)]; own = near_(gs, pt); MS_ = GR['Main street']; shapely.prepare(MS_); on = shapely.contains(MS_, pt); wd_ = lambda p: min(math.dist(*c) for c in zip(p.minimum_rotated_rectangle.exterior.coords[:2], p.minimum_rotated_rectangle.exterior.coords[1:3]))
own[on] = near_([(p, k) for p, k in gs if not (k == 'Park' and p.distance(MS_) < 1 and wd_(p) < 16)], pt[on]); tot = B1.area; AT = {k: (float((own == k).mean()) * tot, float((own == k).mean())) for k in Z}; AT['The base'] = (tot, None); AT['River park, outside the base'] = (RP.difference(B1).area, None); print({k: round(v[0] / 1e6, 3) for k, v in AT.items()}); assert not B1.is_empty and abs(sum(v[0] for k, v in AT.items() if v[1]) - tot) < 1
# ---- legend
K = [('b', PINK, 'Homes'), ('b', 'shop', 'Shops below, homes above'), ('b', 'office', 'Offices and public services'), ('b', ORAP, 'Market, theatre, sport, library'), ('b', SCH, 'Schools'), ('b', OLDG, 'Old base'), ('b', PARKC, 'Park'), ('b', FIELDC, 'Fields'), ('z', '', 'The base'), ('b', PARKC, 'River park, outside the base'), ('b', BLUE, 'Offices, workshops'), ('b', SQR, 'Square'),
     ('m', '', 'Main street with rail'), ('c', '', 'Cross street'), ('s', '', 'Small street'), ('l', '', 'Lane for people and bikes'), ('g', '', 'Bikes and walking, no cars'), ('f', '', 'Field lane'), ('t', '', 'Light rail along the edge'), ('y', '', 'Metro today'), ('v', '', 'New metro line'), ('w', '', 'Water canal and pool'), ('x', '', 'Street crosses the train here'), ('h', '', 'The bridge of today, used by the train'), ('d', '', 'Base boundary')]
SP = 12; lx, lh, x2, wbox = 48, 57, 930, 1610; ly = 0; rows_ = max(SP, len(K) - SP); s = '<rect x="%d" y="0" width="%d" height="%d" fill="#fff" stroke="%s" stroke-width="2.5"/>' % (lx, wbox, rows_ * lh + 44, INK)
for i, (k_, c, t) in enumerate(K):
    x, y = (lx + 40, 52 + i * lh) if i < SP else (lx + x2, 52 + (i - SP) * lh); ln = lambda c, w, x_='': '<path d="M%d %dh46" stroke="%s" stroke-width="%s" %s/>' % (x, y, c, w, x_); ar = lambda c, w, x_='': ln(c, w, x_) + '<path d="M%d %dl14 12l-14 12" fill="none" stroke="%s" stroke-width="%s"/>' % (x + 32, y - 12, c, w * .9)
    s += {'b': (striped([box(x + X0, Y1 - y - 14, x + 46 + X0, Y1 - y + 14)], c, 5, 6.5) if c in STR else '') + '<rect x="%d" y="%d" width="46" height="28" fill="%s" stroke="%s" stroke-width="2"/>' % (x, y - 14, 'none' if c in STR else c, INK), 'z': '', 'm': ar(RED_, 14) + ln('#fff', 3.5, 'stroke-dasharray=".1 9" stroke-linecap="round"'), 'c': ar(DRK_, 6), 's': ln(DRK_, 7), 'l': ln('#B8674A', 5), 'g': ar(OLV_, 4.5, 'stroke-dasharray="11 7"'), 'f': ln('#B9AB7C', 5), 't': ln(NAVY_, 7, 'stroke-dasharray="1 11" stroke-linecap="round"'), 'y': ln('#161616', 11), 'v': ln(NAVY_, 11), 'w': ln(WAT_, 11), 'x': '<path d="M%d %dv28m13 -28v28m13 -28v28" stroke="%s" stroke-width="6"/>' % (x + 10, y - 14, RED_), 'h': '<path d="M%d %dh46m-46 16h46" stroke="%s" stroke-width="4"/>' % (x, y - 8, INK), 'd': ln('#6B6560', 5, 'stroke-dasharray="16 8"')}[k_] + T(x + 66, y + 11, t, 32, 600 if k_ == 'z' else 400, 'start', INK, 0)
    if t in AT and i < SP: s += T(x + 710, y + 11, '%.2f km²' % (AT[t][0] / 1e6), 32, 600 if k_ == 'z' else 400, 'end', INK, 0) + (T(x + 820, y + 11, '%.0f%%' % (100 * AT[t][1]), 32, 400, 'end', INK, 0) if AT[t][1] else '')
kl = 1.38; add('Legend', '<g transform="translate(80 %.0f) scale(%s)">%s</g>' % (H - 120 - kl * (rows_ * lh + 44), kl, s)); SB, kz = 1000, 1.9; sx, sy = W - 60 * kz, H - 90 * kz
add('Scale', '<path d="M%d %dv-14M%d %dv-14M%d %dh-%d" stroke="%s" stroke-width="4"/>' % (sx, sy, sx - SB, sy, sx, sy, SB, INK), T(sx - SB / 2, sy - 16 * kz, '1 km', 26 * kz, 500), '<g transform="translate(%.0f %.0f) scale(%s)">%s<path d="M0 0v-52M0 -52l-12 16M0 -52l12 16" fill="none" stroke="%s" stroke-width="4"/></g>' % (sx - SB - 40 * kz, sy, kz, T(0, -62, 'N', 26, 600), INK), T(sx - SB / 2, sy + 28 * kz, '1:10,000', 22 * kz, 400))
exec(_s[_s.index("ff = ''.join("):])
