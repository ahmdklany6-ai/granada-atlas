"""Unit 03, alternative 1 in the plain land-use style (striped blocks, numbered areas, boxed legend; owner, 29 Dec 2026). The plan itself is skeleton_town.py, nothing moves here.
Usage: python3 town_plain.py <geometry pickle of a skeleton_town.py run> <its skeleton_programme.html> <out.html>. One unit = 1 m; the page is 640 x 640 mm, 1:5,000. FONT_DIR as in the other scripts; BUILD=0 leaves the new buildings out."""
import sys, os, re, pickle, math, base64, collections
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union as U, linemerge, substring
from shapely import affinity
G = pickle.load(open(sys.argv[1], 'rb')); SRC = re.split(r'(?=<g id="l\d\d">)', open(sys.argv[2]).read())[1:]
X0, Y1, W = 441290, 4110985, 3200; FR = box(X0, Y1 - W, X0 + W, Y1); BUILD = os.environ.get('BUILD', '1') == '1'
parts = lambda g: [z for z in getattr(g, 'geoms', [g]) if z.geom_type == 'Polygon' and z.area > .5]; lines = lambda g: [z for z in getattr(g, 'geoms', [g]) if z.geom_type == 'LineString' and z.length > .5]
base, ZN, NT, cr, wk, msl, WT = (G[k] for k in ('base', 'ZN', 'NT', 'cr', 'wk', 'msl', 'WT'))
P = lambda c, e='': 'M' + 'L'.join('%.1f %.1f' % (p[0] - X0, Y1 - p[1]) for p in c) + e
PG = lambda gs: ''.join(P(z.exterior.coords, 'Z') + ''.join(P(i.coords, 'Z') for i in z.interiors) for g in gs for z in parts(g))
F = lambda gs, c, x='': '<path d="%s" fill="%s" fill-rule="evenodd" %s/>' % (PG(gs), c, x); L = lambda ls, c, w, x='': '<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linejoin="round" %s/>' % (''.join(P(z.coords) for l in ls for z in lines(l)), c, w, x)
# colours: the look of the reference; the yellow and the orange are ours (University and Schools of the main map)
YEL, YEL2, ORA, RED, INK = '#C9A050', '#E7CF95', '#D98C5F', '#992B2A', '#1E1B1A'; PINK, BRICK, BLUE, PARK, FIELD, BG = '#F1D3CC', '#B65E58', '#A9C0D8', '#B9C07D', '#EDEDD6', '#F6F5F1'; GREEN, WAT = '#4B8B49', '#8DB2D2'
KIND = {'Homes': PINK, 'Homes north': 'url(#hs)', 'Student homes, cafés below': 'url(#ss)', 'Offices, shops below': 'url(#os)', 'Labs': BLUE, 'University': YEL, 'Schools': ORA, 'Hangars and old base, public': YEL2, 'Gardens and green walks': PARK, 'Fields': FIELD}
NAME = {'Homes': ('Homes',), 'Homes north': ('Homes,', 'shops below'), 'Student homes, cafés below': ('Student homes,', 'cafés below'), 'Offices, shops below': ('Offices,', 'shops below'), 'Labs': ('Labs',), 'University': ('University',), 'Schools': ('School',), 'Hangars and old base, public': ('Old base,', 'public'), 'Gardens and green walks': ('Park',)}
o = []; add = lambda n, *s: o.append('<g id="%s">%s</g>' % (n, ''.join(s)))
# ---- around the base, today
hw = lambda ks: [v[1] for v in {id(v): v for v in list(G['AL'].values()) + list(G['ST'].values())}.values() if v[0].get('hw') in ks and v[1].intersects(FR)]; big = hw(('motorway', 'trunk', 'primary', 'secondary', 'motorway_link', 'trunk_link', 'primary_link', 'secondary_link')); mid = hw(('tertiary', 'tertiary_link')); sm = hw(('residential', 'unclassified', 'living_street'))
out = lambda ls: [l.difference(base) for l in ls]
add('Ground', '<rect width="%d" height="%d" fill="%s"/>' % (W, W, BG)); add('Streets_today', L(out(sm), '#D6D4CE', 6), L(out(mid), '#D0CEC8', 9), L(out(big), '#CBC8C1', 15))
near = [g for g in G['bt'] if g.intersects(FR) and not g.centroid.within(base.buffer(3))]; m = re.search(r'translate\(([-\d.]+) ([-\d.]+)\) scale\(([\d.]+)\)', SRC[1]); tx, ty, k = map(float, m.groups())
s0 = re.findall(r'cx="([\d.-]+)" cy="([\d.-]+)"', SRC[48]); QX, QY = float(s0[-1][0]) - G['snap'][-1].x, float(s0[-1][1]) + G['snap'][-1].y; w_ = lambda x, y: (float(x) - QX, QY - float(y))      # drawing units of the main map -> metres on the ground
rd = lambda s, t=lambda a, b: (a, b): [[w_(*t(float(a), float(b))) for a, b in re.findall(r'(-?[\d.]+)[ ,](-?[\d.]+)', q)] for q in re.split('[MZ]', s) if len(q) > 4]; mv = lambda a, b: (tx + k * a, ty + k * b)
h40 = [Polygon(q).buffer(0) for d in re.findall(r' d="([^"]+)"', SRC[1]) for q in rd(d, mv) if len(q) > 2]
add('Buildings_today', F(near, '#E1E0DB')); add('Churriana_houses_2040', F([h for h in h40 if h.intersects(FR) and not h.centroid.within(base)], '#E1E0DB'))
# ---- river, land uses
add('River_park', F([G['RP2'].intersection(FR)], PARK)); riv = [g.intersection(FR) for g in WT]; add('Rio_Dilar', L(riv, WAT, 20))
import random; r_ = random.Random(4); rp = G['RP2'].intersection(FR).difference(U(riv).buffer(16)).buffer(-7); x0, y0, x1, y1 = rp.bounds
add('River_park_trees', *['<circle cx="%.1f" cy="%.1f" r="5.5" fill="#97A25F"/>' % (p.x - X0, Y1 - p.y) for i in range(int((x1 - x0) / 34)) for j in range(int((y1 - y0) / 34)) for p in [Point(x0 + 34 * i + (j % 2) * 17 + r_.uniform(-5, 5), y0 + 34 * j + r_.uniform(-5, 5))] if rp.contains(p)])
STR = {'url(#hs)': (BRICK, '#F3D6CF'), 'url(#ss)': (ORA, '#F6E3D6'), 'url(#os)': (ORA, BLUE)}
def striped(gs, c, w=9.5, wide=13):                                                                                     # real stripes, not a pattern, so the PDF stays sharp
    a, b = STR[c]; g = U(gs); q = g.centroid; t = affinity.rotate(g, -45, origin=q); x0, y0, x1, y1 = t.bounds; s_ = U([box(x0, y, x1, y + w) for y in [y0 + (w + wide) * k for k in range(int((y1 - y0) / (w + wide)) + 1)]]).intersection(t)
    return F([g], a) + F([affinity.rotate(s_, 45, origin=q)], b)
for n, c in KIND.items(): add(re.sub(r'\W+', '_', n), striped([ZN[n][1]], c) if c in STR else F([ZN[n][1]], c, 'stroke="%s" stroke-width=".8"' % c))
fs = NT['car']['field street']; uy = min(parts(ZN['University'][1]), key=lambda z: -z.area).bounds[1]; q_ = [c for c in fs.coords if c[1] > uy - 5]; thin = [Polygon(q_ + [(x - 22, y) for x, y in q_[::-1]]).buffer(0).difference(U([ZN['Homes north'][1]] + [g for n in ('Gardens and green walks',) for g in parts(ZN[n][1]) if g.buffer(-13).area > 2000]))]; add('Field_edge', F([U(thin + [fs.buffer(6).intersection(base)])], FIELD, 'stroke="%s" stroke-width="1.5"' % FIELD) if thin else ''); print('edge strips', [round(z.area) for z in thin])
fl = ZN['Fields'][1]; f0 = NT['field']['f1']; a = math.degrees(math.atan2(f0.coords[-1][1] - f0.coords[0][1], f0.coords[-1][0] - f0.coords[0][0])); c = base.centroid; hold = U([l.buffer(16) for l in list(NT['field'].values()) + cr + wk])
rows = [affinity.rotate(LineString([(c.x - 2600, c.y + d), (c.x + 2600, c.y + d)]), a, origin=c).intersection(fl).difference(hold) for d in range(-2400, 2400, 58)]; add('Field_rows', L(rows, '#D3CDA2', 1.8)); add('Field_lanes', L(NT['field'].values(), '#B9AB7C', 5))
add('Greenhouses', F(G['GL'], '#CFE0E8', 'stroke="#7FA6BF" stroke-width="2"'))
add('Squares', F(NT['squares'] + ([G['BRP']] if BUILD else []), '#F6DCC4'))
# ---- streets, water, walks
car, lane, wat = (list(NT[q].values()) for q in ('car', 'lane', 'water')); add('Lanes_no_cars', F([U([l.buffer(4) for l in lane]).intersection(base)], '#fff')); add('Small_streets', F([U([l.buffer(7) for l in car]).intersection(base)], '#fff'))
add('Water_canals', L(wat, '#fff', 13), L(wat, WAT, 8.5)); add('Water_pool', F(NT['pond'].values(), WAT, 'stroke="#5E8CB4" stroke-width="4"'))
add('Bikes_and_walking', L(wk, GREEN, 8, 'stroke-linecap="round"'))
if BUILD:
    drop = {}; B = [b[0] for b in G['NB']] + [g for g, _ in G['PB']]; add('New_buildings', F(B + [G['BRG']], '#FFFFFF', 'stroke="#5A5450" stroke-width="1.6" stroke-linejoin="round"'))
add('Old_base_buildings', F(G['HG'], YEL, 'stroke="#8F6C22" stroke-width="1.6"'))
add('Base_boundary', '<path d="%s" fill="none" stroke="#6B6560" stroke-width="4.5" stroke-dasharray="22 13"/>' % P(base.exterior.coords, 'Z'))
case = lambda ls: L(ls, INK, 23, 'stroke-linecap="square"') + L(ls, '#fff', 18, 'stroke-linecap="square"') + L(ls, '#6E6A66', 14, 'stroke-linecap="square"') + L(ls, '#E9E6E0', 1.8, 'stroke-dasharray="9 7"'); add('Cross_streets', case(cr))
# ---- rails
dd = lambda i: [LineString(q) for d in re.findall(r' d="([^"]+)"', SRC[i]) for q in rd(d) if len(q) > 1]; train = dd(45) + dd(46); MSF = msl.intersection(FR); train = [t.difference(msl.buffer(3)) for t in train]
met = {i: [LineString(q) for d in re.findall(r'<path d="([^"]+)"', SRC[i]) for q in rd(d, mv) if len(q) > 1] for i in (22, 23)}; NAVY = '#1D3A5F'
add('New_metro_line', L([l for v in met.values() for l in v], '#fff', 17), L([l for v in met.values() for l in v], NAVY, 11)); add('New_train', L(train, '#fff', 17), L(train, INK, 11))
add('Main_street_with_train', L([msl], RED, 40), L([msl], '#fff', 34), L([msl], RED, 28), L([msl], '#fff', 2.4, 'stroke-dasharray="13 9"'))
bars = []; TR_ = U([l for t in train for l in lines(t)])
for l in cr:
    x = l.intersection(TR_)
    for p in getattr(x, 'geoms', [x]):
        if p.geom_type == 'Point' and p.within(FR): d = l.project(p); u, v = l.interpolate(max(0, d - 6)), l.interpolate(min(l.length, d + 6)); t = math.atan2(v.y - u.y, v.x - u.x); bars += [LineString([(p.x - s * math.sin(t) - 20 * math.cos(t), p.y + s * math.cos(t) - 20 * math.sin(t)), (p.x - s * math.sin(t) + 20 * math.cos(t), p.y + s * math.cos(t) + 20 * math.sin(t))]) for s in (-18, -9, 0, 9, 18)]
add('Crossings', L(bars, '#fff', 8), L(bars, RED, 4.6)); print('crossings', len(bars) // 5)
cir = lambda p, r, c, w: '<circle cx="%.1f" cy="%.1f" r="%s" fill="#fff" stroke="%s" stroke-width="%s"/>' % (p[0] - X0, Y1 - p[1], r, c, w); ms_ = [w_(*mv(float(a), float(b))) for a, b in re.findall(r'cx="([\d.-]+)" cy="([\d.-]+)"', SRC[23])]
ts = [w_(a, b) for a, b in s0]; snap = G['snap']; ts = [q for q in ts if min(p.distance(Point(q)) for p in snap) > 5]; add('Stops', *[cir(q, 10, NAVY, 5) for q in ms_], *[cir(q, 11, INK, 5) for q in ts], *[cir((p.x, p.y), 15, RED, 6) for p in snap])
# ---- numbers and words
T = lambda x, y, s, f, w=500, a='middle', c=INK, h=1: '<text x="%.1f" y="%.1f" font-size="%s" font-weight="%d" text-anchor="%s" fill="%s"%s>%s</text>' % (x, y, f, w, a, c, ' stroke="#fff" stroke-width="8" stroke-linejoin="round" paint-order="stroke"' if h else '', s)
cut = U([msl.buffer(22)] + [l.buffer(9) for l in cr] + [l.buffer(6) for l in wk]); lanes_ = U([l.buffer(6) for l in lane]); A = []      # an area = what lies between the big streets and the green walks
for n in NAME:
    for z in parts(ZN[n][1].difference(U([cut, lanes_]) if n == 'Homes north' else cut)):
        if z.buffer({'Schools': -8, 'Labs': -27}.get(n, -20)).area > (150 if n != 'Gardens and green walks' else 3000): A.append((n, z))
A.sort(key=lambda t: (round((Y1 - t[1].centroid.y) / 130), t[1].centroid.x)); wd = []; taken = [box(p.x - 24, p.y - 22, p.x + 215, p.y + 22) for p in snap] + [box(w_(a, b)[0] - 20, w_(a, b)[1] - 20, w_(a, b)[0] + 20, w_(a, b)[1] + 20) for a, b in s0]; BB = U(B + [G['BRG']] + G['HG']) if BUILD else U(G['HG']); avoid = U([msl.buffer(24)] + [l.buffer(12) for l in cr] + [l.buffer(5) for l in wk + wat])
for i, (n, z) in enumerate(A):                                                                                     # each name goes where it covers the fewest buildings and lines
    t = NAME[n]; hw_ = max(len(q) for q in t) * 6.6 + 4; up, dn = 30, 8 + 28 * len(t); best = None; x0, y0, x1, y1 = z.bounds; C = z.centroid
    for a in range(int(x0), int(x1), 9):
        for b in range(int(y0), int(y1), 9):
            if not z.contains(Point(a, b)): continue
            q = box(a - hw_, b - dn, a + hw_, b + up); c_ = q.difference(z).area * 1.5 + q.intersection(BB).area + 4 * q.intersection(avoid).area + 40 * sum(q.intersection(k_).area for k_ in taken) + 7 * math.hypot(a - C.x, b - C.y)
            if best is None or c_ < best[0]: best = (c_, a, b, q)
    _, a, b, q = best; taken.append(q); x, y = a - X0, Y1 - b; wd.append(T(x, y, i + 1, 33, 700) + ''.join(T(x, y + 30 + 28 * j, v, 26) for j, v in enumerate(t)))
print([(i - len(taken) + len(A) + 1, j - len(taken) + len(A) + 1, round(a.intersection(b).area)) for i, a in enumerate(taken) for j, b in enumerate(taken[:i]) if a.intersection(b).area > 1]); print(len(A), 'areas', collections.Counter(n for n, z in A), 'names over each other m2', round(sum(a.intersection(b).area for i, a in enumerate(taken) for b in taken[:i])))
add('Numbers_and_names', *wd); FC = fl.representative_point()
add('Words', T(1330, 1560, 'Fields', 36, 600), *[T(p.x - X0 + 34, Y1 - p.y + 9, s, 25, 600, 'start') for p, s in zip(snap, ('North stop', 'Centre stop', 'South stop'))], *[T(x, y, s, 26, 500, 'middle', '#7D7972') for x, y, s in ((880, 215, 'Churriana'), (2940, 90, 'Armilla'), (290, 1670, 'Las Gabias'), (3010, 1780, 'Ogíjares'), (1740, 3080, 'Alhendín'))], T(1250, 2380, 'Río Dílar', 26, 500, 'middle', '#4F789C'), T(2130, 2900, 'River park', 26, 600, 'middle', '#3F7A3E'))
# ---- legend
K = [('b', PINK, 'Homes'), ('b', 'url(#hs)', 'Homes, shops below'), ('b', 'url(#ss)', 'Student homes, cafés below'), ('b', 'url(#os)', 'Offices, shops below'), ('b', BLUE, 'Labs'), ('b', YEL, 'University'), ('b', ORA, 'Schools'), ('b', YEL2, 'Old base, public'), ('b', PARK, 'Park, river park'), ('b', FIELD, 'Fields'), ('b', '#CFE0E8', 'Greenhouses'), ('b', '#F6DCC4', 'Square')] + ([('n', '#fff', 'New buildings')] if BUILD else []) + \
    [('m', '', 'Main street with train'), ('c', '', 'Cross street'), ('t', '', 'New train along the edge'), ('v', '', 'New metro line'), ('s', '', 'Small streets, lanes'), ('g', '', 'Bikes and walking, no cars'), ('w', '', 'Water canal and pool'), ('d', '', 'Base boundary'), ('x', '', 'Street crosses the train')]
lx, lh = 48, 57; ly = W - 48 - len(K) * lh - 44; s = '<rect x="%d" y="%d" width="640" height="%d" fill="#fff" stroke="%s" stroke-width="2.5"/>' % (lx, ly, len(K) * lh + 44, INK)
for i, (k_, c, t) in enumerate(K):
    x, y = lx + 40, ly + 52 + i * lh; ln = lambda c, w, x_='': '<path d="M%d %dh46" stroke="%s" stroke-width="%s" %s/>' % (x, y, c, w, x_)
    s += {'b': (striped([box(x + X0, Y1 - y - 14, x + 46 + X0, Y1 - y + 14)], c, 5, 6.5) if c in STR else '') + '<rect x="%d" y="%d" width="46" height="28" fill="%s" stroke="%s" stroke-width="2"/>' % (x, y - 14, 'none' if c in STR else c, INK), 'n': '<rect x="%d" y="%d" width="46" height="28" fill="#fff" stroke="#5A5450" stroke-width="2"/>' % (x, y - 14), 'm': ln(RED, 14) + ln('#fff', 2, 'stroke-dasharray="8 6"'), 'c': ln(INK, 18) + ln('#fff', 14) + ln('#6E6A66', 10) + ln('#E9E6E0', 1.6, 'stroke-dasharray="6 5"'), 't': ln(INK, 11), 'v': ln(NAVY, 11),
          's': '<rect x="%d" y="%d" width="46" height="11" fill="#fff" stroke="#8A8580" stroke-width="1.6"/>' % (x, y - 5), 'g': ln(GREEN, 9), 'w': ln(WAT, 11), 'd': ln('#6B6560', 5, 'stroke-dasharray="16 8"'), 'x': ''.join('<path d="M%d %dv28" stroke="%s" stroke-width="5"/>' % (x + 3 + 10 * j, y - 14, RED) for j in range(5))}[k_] + T(x + 66, y + 11, t, 32, 400, 'start', INK, 0)
add('Legend', s); sx, sy = W - 60, W - 60; add('Scale', '<path d="M%d %dv-14M%d %dv-14M%d %dh-500" stroke="%s" stroke-width="4"/>' % (sx, sy, sx - 500, sy, sx, sy, INK), T(sx - 250, sy - 16, '500 m', 26, 500), T(sx - 540, sy - 62, 'N', 26, 600), '<path d="M%d %dv-52M%d %dl-12 16M%d %dl12 16" fill="none" stroke="%s" stroke-width="4"/>' % (sx - 540, sy, sx - 540, sy - 52, sx - 540, sy - 52, INK))
ff = ''.join("@font-face{font-family:Plex;font-weight:%d;src:url(data:font/ttf;base64,%s)}" % (w, base64.b64encode(open('%s/IBMPlexSans-%s.ttf' % (os.environ['FONT_DIR'], n), 'rb').read()).decode()) for w, n in ((400, 'Regular'), (500, 'Medium'), (600, 'SemiBold')))
open(sys.argv[3], 'w').write('<!doctype html><meta charset="utf-8"><style>%s@page{size:640mm 640mm;margin:0}body{margin:0}svg{display:block;width:640mm;height:640mm;font-family:Plex}</style><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d">%s</svg>' % (ff, W, W, ''.join(o)))
