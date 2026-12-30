"""Unit 03, alternative 1 in the plain land-use style (striped blocks, numbered areas, boxed legend; owner, 29 Dec 2026). The plan itself is skeleton_town.py, nothing moves here.
Usage: python3 town_plain.py <geometry pickle of a skeleton_town.py run> <its skeleton_programme.html> <out.html>. One unit = 1 m; the page is 750 x 750 mm, 1:5,000. The streets and the green walks are the drawn arrows of the main map, in its colours (owner). FONT_DIR as in the other scripts; BUILD=0 leaves the new buildings out."""
import sys, os, re, pickle, math, base64, collections
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union as U, linemerge, substring
from shapely import affinity
G = pickle.load(open(sys.argv[1], 'rb')); SRC = re.split(r'(?=<g id="l\d\d">)', open(sys.argv[2]).read())[1:]
s0 = re.findall(r'cx="([\d.-]+)" cy="([\d.-]+)"', SRC[48]); QX, QY = float(s0[-1][0]) - G['snap'][-1].x, float(s0[-1][1]) + G['snap'][-1].y                                      # drawing units of the main map -> metres on the ground
WIDE = os.environ.get('WIDE') == '1'; X0, Y1, W, H = (-2080 - QX, QY + 1465, 8410, 5940) if WIDE else (441015, 4111425, 3750, 3750); FS = 1.15 if WIDE else 1; SLIDE = WIDE and os.environ.get('SLIDE') == '1'; SC = 11 if SLIDE else 10; SCT = '1:%d,000' % SC      # SLIDE: the page of the presentation, 800 x 450 mm, 1:11,000
if SLIDE: X0, Y1, W, H = X0 - 195, Y1 - 770, 8800, 4950
# WIDE: the whole A1 sheet of the main map, 1:10,000; else a square, wide enough for both ends of the main street, 1:5,000
FR = box(X0, Y1 - H, X0 + W, Y1); BUILD = os.environ.get('BUILD', '1') == '1'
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
add('Ground', '<rect width="%d" height="%d" fill="%s"/>' % (W, H, BG)); add('Streets_today', L(out(sm), '#D6D4CE', 6), L(out(mid), '#D0CEC8', 9), L(out(big), '#CBC8C1', 15))
near = [g for g in G['bt'] if g.intersects(FR) and not g.centroid.within(base.buffer(3))]; m = re.search(r'translate\(([-\d.]+) ([-\d.]+)\) scale\(([\d.]+)\)', SRC[1]); tx, ty, k = map(float, m.groups())
w_ = lambda x, y: (float(x) - QX, QY - float(y))      # drawing units of the main map -> metres on the ground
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
car, lane, wat = (list(NT[q].values()) for q in ('car', 'lane', 'water')); old = lambda n, *g: add(n, '<g transform="translate(%.2f %.2f)">%s</g>' % (-QX - X0, Y1 - QY, ''.join(re.sub(r'^<g id="l\d\d">', '<g>', SRC[k_]) for k_ in g)))      # drawn layers of the main map, as they are
old('Brick_lanes', 26); old('Small_streets', 27)
add('Water_canals', L(wat, '#fff', 13), L(wat, WAT, 8.5)); add('Water_pool', F(NT['pond'].values(), WAT, 'stroke="#5E8CB4" stroke-width="4"'))
if BUILD:
    drop = {}; B = [b[0] for b in G['NB']] + [g for g, _ in G['PB']]; add('New_buildings', F(B + [G['BRG']], '#FFFFFF', 'stroke="#5A5450" stroke-width="1.6" stroke-linejoin="round"'))
add('Old_base_buildings', F(G['HG'], YEL, 'stroke="#8F6C22" stroke-width="1.6"'))
add('Base_boundary', '<path d="%s" fill="none" stroke="#6B6560" stroke-width="4.5" stroke-dasharray="22 13"/>' % P(base.exterior.coords, 'Z'))
# ---- rails
dd = lambda i: [LineString(q) for d in re.findall(r' d="([^"]+)"', SRC[i]) for q in rd(d) if len(q) > 1]; train = dd(45) + dd(46); MSF = msl.intersection(FR); train = [t.difference(msl.buffer(3)) for t in train]
met = {i: [LineString(q) for d in re.findall(r'<path d="([^"]+)"', SRC[i]) for q in rd(d, mv) if len(q) > 1] for i in (22, 23)}; NAVY = '#1D3A5F'
if WIDE: old('New_train', 45, 46); old('Metro_today', 22); old('New_metro_line', 23)
else: add('New_metro_line', L([l for v in met.values() for l in v], '#fff', 17), L([l for v in met.values() for l in v], NAVY, 11)); add('New_train', L(train, '#fff', 17), L(train, INK, 11))
old('Green_walks', 40); old('Cross_streets', 39); old('Main_street', 44); old('Train_on_the_main_street', 47)
cir = lambda p, r, c, w: '<circle cx="%.1f" cy="%.1f" r="%s" fill="#fff" stroke="%s" stroke-width="%s"/>' % (p[0] - X0, Y1 - p[1], r, c, w); ms_ = [w_(*mv(float(a), float(b))) for a, b in re.findall(r'cx="([\d.-]+)" cy="([\d.-]+)"', SRC[23])]
ts = [w_(a, b) for a, b in s0]; snap = G['snap']; ts = [q for q in ts if min(p.distance(Point(q)) for p in snap) > 5]; add('Stops', *([] if WIDE else [cir(q, 10, NAVY, 5) for q in ms_]), *[cir(q, 24, '#1B3557', 11) if WIDE else cir(q, 11, INK, 5) for q in ts], *[cir((p.x, p.y), 24, '#1B3557', 11) for p in snap])
# ---- numbers and words
T = lambda x, y, s, f, w=500, a='middle', c=INK, h=1: '<text x="%.1f" y="%.1f" font-size="%s" font-weight="%d" text-anchor="%s" fill="%s"%s>%s</text>' % (x, y, f, w, a, c, ' stroke="#fff" stroke-width="8" stroke-linejoin="round" paint-order="stroke"' if h else '', s)
cut = U([msl.buffer(22)] + [l.buffer(9) for l in cr] + [l.buffer(6) for l in wk]); lanes_ = U([l.buffer(6) for l in lane]); A = []      # an area = what lies between the big streets and the green walks
for n in NAME:
    for z in parts(ZN[n][1].difference(U([cut, lanes_]) if n == 'Homes north' else cut)):
        if z.buffer({'Schools': -8, 'Labs': -27}.get(n, -20)).area > (150 if n != 'Gardens and green walks' else 3000): A.append((n, z))
A.sort(key=lambda t: (round((Y1 + (770 if SLIDE else 0) - t[1].centroid.y) / 130), t[1].centroid.x)); wd = []; taken = [box(p.x - 30, p.y - 26, p.x + 235, p.y + 22) for p in snap] + [box(w_(a, b)[0] - 20, w_(a, b)[1] - 20, w_(a, b)[0] + 20, w_(a, b)[1] + 20) for a, b in s0]; BB = U(B + [G['BRG']] + G['HG']) if BUILD else U(G['HG']); avoid = U([msl.buffer(36)] + [l.buffer(12) for l in cr] + [l.buffer(5) for l in wk + wat])
for i, (n, z) in enumerate(A):                                                                                     # each name goes where it covers the fewest buildings and lines
    t = NAME[n]; hw_ = max(len(q) for q in t) * 6.6 * FS + 4; up, dn = 30 * FS, 8 + 28 * FS * len(t); best = None; x0, y0, x1, y1 = z.bounds; C = z.centroid
    for a in range(int(x0), int(x1), 9):
        for b in range(int(y0), int(y1), 9):
            if not z.contains(Point(a, b)): continue
            q = box(a - hw_, b - dn, a + hw_, b + up); c_ = q.difference(z).area * 1.5 + q.intersection(BB).area + 4 * q.intersection(avoid).area + 40 * sum(q.intersection(k_).area for k_ in taken) + 7 * math.hypot(a - C.x, b - C.y)
            if best is None or c_ < best[0]: best = (c_, a, b, q)
    _, a, b, q = best; taken.append(q); x, y = a - X0, Y1 - b; wd.append(T(x, y, i + 1, 33 * FS, 700) + ''.join(T(x, y + (30 + 28 * j) * FS, v, 26 * FS) for j, v in enumerate(t)))
print([(i - len(taken) + len(A) + 1, j - len(taken) + len(A) + 1, round(a.intersection(b).area)) for i, a in enumerate(taken) for j, b in enumerate(taken[:i]) if a.intersection(b).area > 1]); print(len(A), 'areas', collections.Counter(n for n, z in A), 'names over each other m2', round(sum(a.intersection(b).area for i, a in enumerate(taken) for b in taken[:i])))
add('Numbers_and_names', *wd); FC = fl.representative_point()
add('Words', T(442620 - X0, Y1 - 4109425 - (430 if WIDE else 0), 'Fields', 72 if WIDE else 36, 600), *[T(p.x - X0 + 46, Y1 - p.y + 9, s, 25, 600, 'start') for p, s in zip(snap, ('North stop', 'Centre stop', 'South stop'))], *[T(x, y, s, 26, 500, 'middle', '#7D7972') for x, y, s in (() if WIDE else ((1155, 655, 'Churriana'), (3215, 530, 'Armilla'), (565, 2110, 'Las Gabias'), (3285, 2220, 'Ogíjares'), (2015, 3520, 'Alhendín')))], *[T(float(a) - QX - X0, float(b) + Y1 - QY, s, 80, 400, 'middle', '#9A958A') for a, b, s in re.findall(r'<text x="([\d.-]+)" y="([\d.-]+)"[^>]*fill="#9A958A"[^>]*>([^<]+)', SRC[49]) if WIDE], T(442540 - X0, Y1 - 4108605, 'Río Dílar', 44 if WIDE else 26, 500, 'middle', '#4F789C'), T(443420 - X0, Y1 - 4108085, 'River park', 44 if WIDE else 26, 600, 'middle', '#3F7A3E'))
# ---- legend
K = [('b', PINK, 'Homes'), ('b', 'url(#hs)', 'Homes, shops below'), ('b', 'url(#ss)', 'Student homes, cafés below'), ('b', 'url(#os)', 'Offices, shops below'), ('b', BLUE, 'Labs'), ('b', YEL, 'University'), ('b', ORA, 'Schools'), ('b', YEL2, 'Old base, public'), ('b', PARK, 'Park, river park'), ('b', FIELD, 'Fields'), ('b', '#CFE0E8', 'Greenhouses'), ('b', '#F6DCC4', 'Square')] + ([('n', '#fff', 'New buildings')] if BUILD else []) + \
    [('m', '', 'Main street with train'), ('c', '', 'Cross street'), ('g', '', 'Green walk'), ('s', '', 'New street'), ('l', '', 'Brick lane, no cars'), ('f', '', 'Field lane'), ('t', '', 'New train along the edge'), ('v', '', 'New metro line'), ('w', '', 'Water canal and pool'), ('d', '', 'Base boundary')]
if WIDE:                                                                                                          # two columns, with the areas
    tot = sum(g.area for c, g in ZN.values()); ar_ = {'Homes': 'Homes', 'Homes, shops below': 'Homes north', 'Student homes, cafés below': 'Student homes, cafés below', 'Offices, shops below': 'Offices, shops below', 'Labs': 'Labs', 'University': 'University', 'Schools': 'Schools', 'Old base, public': 'Hangars and old base, public', 'Park': 'Gardens and green walks', 'Fields': 'Fields'}
    K = [(a, b, 'Park' if t == 'Park, river park' else 'New train' if a == 't' else t) for a, b, t in K]; K.insert([k_[2] for k_ in K].index('Fields') + 1, ('z', '', 'The base')); K.insert([k_[2] for k_ in K].index('The base') + 1, ('b', PARK, 'River park, outside the base')); K.insert([k_[0] for k_ in K].index('t') + 1, ('y', '', 'Metro today'))
    AT = {t: (ZN[n][1].area, ZN[n][1].area / tot) for t, n in ar_.items()}; AT['The base'] = (tot, None); AT['River park, outside the base'] = (G['RP2'].area, None); AT['Greenhouses'] = (G['GH'].area, None); print('base km2 %.2f' % (tot / 1e6), {t: round(v[0] / 1e6, 2) for t, v in AT.items()})
SP = [k_[0] in 'mcgslftyvwd' for k_ in K].index(True); lx, lh = 48, 57; ly = (0 if WIDE else H - 48 - len(K) * lh - 44); s = '<rect x="%d" y="%d" width="%d" height="%d" fill="#fff" stroke="%s" stroke-width="2.5"/>' % (lx, ly, 1330 if WIDE else 640, (SP if WIDE else len(K)) * lh + 44, INK)
for i, (k_, c, t) in enumerate(K):
    x, y = lx + 40, ly + 52 + i * lh
    if WIDE and i >= SP: x, y = lx + 850, ly + 52 + (i - SP) * lh
    ar = lambda c, w, x_='': '<path d="M%d %dh45" stroke="%s" stroke-width="%s" %s/><path d="M%d %dl14 12l-14 12" fill="none" stroke="%s" stroke-width="%s"/>' % (x, y, c, w, x_, x + 32, y - 12, c, w * .9); ln = lambda c, w, x_='': '<path d="M%d %dh46" stroke="%s" stroke-width="%s" %s/>' % (x, y, c, w, x_)
    s += {'b': (striped([box(x + X0, Y1 - y - 14, x + 46 + X0, Y1 - y + 14)], c, 5, 6.5) if c in STR else '') + '<rect x="%d" y="%d" width="46" height="28" fill="%s" stroke="%s" stroke-width="2"/>' % (x, y - 14, 'none' if c in STR else c, INK), 'n': '<rect x="%d" y="%d" width="46" height="28" fill="#fff" stroke="#5A5450" stroke-width="2"/>' % (x, y - 14), 'm': ar(RED, 12), 'c': ar('#74362D', 6), 'g': ar('#53461C', 4.5, 'stroke-dasharray="11 7"'), 's': ln('#74362D', 9), 'l': ln('#B8674A', 7), 'f': ln('#B9AB7C', 6), 't': ln('#1B3557', 7, 'stroke-dasharray="1 11" stroke-linecap="round"') if WIDE else ln(INK, 11), 'v': ln(NAVY, 11), 'y': ln('#161616', 11), 'z': '', 'w': ln(WAT, 11), 'd': ln('#6B6560', 5, 'stroke-dasharray="16 8"')}[k_] + T(x + 66, y + 11, t, 32, 600 if k_ == 'z' else 400, 'start', INK, 0)
    if WIDE and t in AT: s += T(x + 660, y + 11, '%.2f km²' % (AT[t][0] / 1e6), 32, 600 if k_ == 'z' else 400, 'end', INK, 0) + (T(x + 770, y + 11, '%.0f%%' % (100 * AT[t][1]), 32, 400, 'end', INK, 0) if AT[t][1] else '')
if WIDE: s = '<g transform="translate(80 %d) scale(1.5)">%s</g>' % (H - 120 - 1.5 * (SP * lh + 44), s)
add('Legend', s); SB, kz = (1000, 1.9) if WIDE else (500, 1); sx, sy = W - 60 * kz, H - (90 if WIDE else 60) * kz; add('Scale', '<path d="M%d %dv-14M%d %dv-14M%d %dh-%d" stroke="%s" stroke-width="4"/>' % (sx, sy, sx - SB, sy, sx, sy, SB, INK), T(sx - SB / 2, sy - 16 * kz, '1 km' if WIDE else '500 m', 26 * kz, 500), '<g transform="translate(%.0f %.0f) scale(%s)">%s<path d="M0 0v-52M0 -52l-12 16M0 -52l12 16" fill="none" stroke="%s" stroke-width="4"/></g>' % (sx - SB - 40 * kz, sy, kz, T(0, -62, 'N', 26, 600), INK), T(sx - SB / 2, sy + 28 * kz, SCT, 22 * kz, 400) if WIDE else '')
ff = ''.join("@font-face{font-family:Plex;font-weight:%d;src:url(data:font/ttf;base64,%s)}" % (w, base64.b64encode(open('%s/IBMPlexSans-%s.ttf' % (os.environ['FONT_DIR'], n), 'rb').read()).decode()) for w, n in ((400, 'Regular'), (500, 'Medium'), (600, 'SemiBold')))
open(sys.argv[3], 'w').write('<!doctype html><meta charset="utf-8"><style>%s@page{size:%smm %smm;margin:0}body{margin:0}svg{display:block;width:%smm;height:%smm;font-family:Plex}</style><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d">%s</svg>' % (ff, *([W / (SC if WIDE else 5), H / (SC if WIDE else 5)] * 2), W, H, ''.join(o)))
