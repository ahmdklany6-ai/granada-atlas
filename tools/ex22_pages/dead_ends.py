"""Exercise 2.2: where the 13 streets that end at the fence are, and the shortest way to open each one (owner, 23 Dec 2026).
usage: dead_ends.py <step6.html of present_base_map.py> <out dir>. Dead ends: base_edge.json (OSM nodes); streets, buildings: atlas tiles."""
import sys, json, glob, os, re, math
import numpy as np
from shapely.geometry import shape, Point, LineString, Polygon, box
from shapely.ops import transform, unary_union, nearest_points
from pyproj import Transformer
SRC, OUT = sys.argv[1:3]; TR = Transformer.from_crs(4326, 25830, always_xy=True).transform; tr = lambda g: transform(TR, shape(g))
W, H, X0, Y1, K = 4000, 2250, 437600, 4112125, 4000 / 10400; RED, GREEN, BLUE, INK = '#992B2A', '#5F6B2E', '#2F5D7C', '#1E1B1A'
J = json.load(open('tools/ex22_pages/train_route.json')); NB, RP = Polygon(J['new_base']), Polygon(J['river_park']); TRAIN = [LineString(v) for v in J['lines'].values()]
fs = json.load(open('data/vec/base_edge.json'))['features']; base = [tr(f['geometry']) for f in fs if f['properties'].get('k') == 'base'][0]
FREE = base.difference(NB.buffer(1)); FREE = max(getattr(FREE, 'geoms', [FREE]), key=lambda g: g.area)
P = sorted([tr(f['geometry']) for f in fs if f['properties'].get('k') == 'deadend'], key=base.exterior.project); assert len(P) == 13
F = base.buffer(350); ST, B = {}, []
for kind in ('streets', 'buildings'):
    for f in glob.glob('data/vec/%s/*_*.json' % kind):
        x, y = (int(v) * 1000 for v in os.path.basename(f)[:-5].split('_')[:2])
        if box(x, y, x + 1000, y + 1000).intersects(F):
            for q in json.load(open(f))['features']:
                g = tr(q['geometry'])
                if g.intersects(F): ST.update({json.dumps(q['geometry']): (q['properties'], g)}) if kind == 'streets' else B.append(g.buffer(0))
BU = unary_union(B); river = [tr(f['geometry']) for f in json.load(open('data/vec/water.json'))['features'] if f['properties'].get('nm') == 'Río Dílar']
def way(p, goal):
    """the shortest straight line from p to goal that crosses no building; if none, the plain shortest one"""
    a = nearest_points(p, goal)[1]; best = [(LineString([p, a]).intersection(BU).length > 0, p.distance(a), a)]
    for t in np.arange(0, 360, 3):
        h = LineString([p, (p.x + 140 * math.cos(math.radians(t)), p.y + 140 * math.sin(math.radians(t)))]).intersection(goal)
        if not h.is_empty: q = nearest_points(p, h)[1]; best.append((LineString([p, q]).intersection(BU).length > 0, p.distance(q), q))
    bad, d, q = min(best, key=lambda v: v[:2]); return LineString([p, q]), d, bad
road = lambda *n: unary_union([g for q, g in ST.values() if q.get('nm') in n])
SN = road('Carretera de Sierra Nevada')
GOAL = {2: (FREE, 'new neighbourhood', RED), 3: (FREE, 'new neighbourhood', RED), 1: (RP, 'river park', GREEN), 12: (RP, 'river park', GREEN), 13: (RP, 'river park', GREEN), 4: (road('Calle Santa Lucía'), 'Calle Santa Lucía', BLUE), 5: (road('Avenida Diputación'), 'Avenida Diputación', BLUE), **{i: (SN, 'road with the train', BLUE) for i in range(6, 12)}}
ROW = []
for i, p in enumerate(P, 1):
    own = min((v for v in ST.values()), key=lambda v: v[1].distance(p)); nm = own[0].get('nm') or {'path': 'Path', 'footway': 'Footpath', 'service': 'Service lane'}.get(own[0]['hw'], own[0]['hw'])
    l, d, bad = way(p, GOAL[i][0]) if GOAL[i][0].distance(p) > 0 else (None, 0, False)
    ROW.append((i, p, nm, own[1], l, d, bad, *GOAL[i][1:])); print(i, nm, own[0]['hw'], 'to', GOAL[i][1], round(d), 'm', 'BUILDING IN THE WAY %.0f m' % l.intersection(BU).length if bad else '')
edge = unary_union([g for q, g in ST.values() if q.get('hw') in ('primary', 'secondary') and g.distance(FREE) < 45]); T_ = {}
for q, g in ST.values():
    if q.get('hw') in ('residential', 'tertiary', 'unclassified', 'living_street') and g.length > 15:
        for c in (g.coords[0], g.coords[-1]):
            if edge.distance(Point(c)) < 1 and FREE.distance(Point(c)) < 60: T_.setdefault(q.get('nm'), Point(c))
print(len(T_), 'streets of the town reach the edge road of the opened part:', sorted(T_, key=lambda n: T_[n].x) if None not in T_ else T_)
esc = lambda s: s.replace('&', '&amp;')
def text(x, y, t, s, c=INK, a='start', halo=8): return '<text x="%.1f" y="%.1f" font-size="%s" fill="%s" text-anchor="%s" font-weight="600" stroke="#FCFCFB" stroke-width="%s" paint-order="stroke" stroke-linejoin="round">%s</text>' % (x, y, s, c, a, halo, esc(t))
def badge(x, y, i, c, r=27): return '<circle cx="%.1f" cy="%.1f" r="%s" fill="%s" stroke="#fff" stroke-width="5"/><text x="%.1f" y="%.1f" font-size="%.0f" fill="#fff" text-anchor="middle" font-weight="600">%d</text>' % (x, y, r, c, x, y + r * .4, r * 1.12, i)
# ---- the map
h = open(SRC).read(); pt = lambda p: ((p.x - X0) * K, (Y1 - p.y) * K); g = []
OFF = {1: (-75, 45), 2: (-30, -72), 3: (58, -34), 4: (22, 82), 5: (85, 0), 6: (100, -78), 7: (125, -28), 8: (112, 26), 9: (140, 80), 10: (122, 134), 11: (92, 188), 12: (85, 40), 13: (-6, -84)}
pos = {}
for i, p, nm, own, l, d, bad, to, c in ROW:
    x, y = pt(p); pos[i] = (x + OFF[i][0], y + OFF[i][1])
if True:                                                                          # 6 to 11 in one straight column
    cx = pt(P[6])[0] + 120; y0 = pt(P[5])[1] - 60
    for n, i in enumerate(range(6, 12)): pos[i] = (cx, y0 + n * 62)
for i, p, nm, own, l, d, bad, to, c in ROW: x, y = pt(p); u, v = pos[i]; g.append('<path d="M%.1f %.1fL%.1f %.1f" stroke="%s" stroke-width="3.5"/>' % (x, y, u, v, c))
for i, p, nm, own, l, d, bad, to, c in ROW: x, y = pt(p); g.append('<circle cx="%.1f" cy="%.1f" r="9" fill="#fff" stroke="%s" stroke-width="6"/>' % (x, y, c) + badge(*pos[i], i, c))
for n, (c, t) in enumerate(((RED, 'Opens into the new neighbourhood'), (GREEN, 'Joins the river park'), (BLUE, 'Joins the road beside the base'))): g.append('<circle cx="120" cy="%d" r="19" fill="%s"/>' % (1980 + n * 62, c) + text(158, 1992 + n * 62, t, 34))
k = h.rindex('</svg>'); open(os.path.join(OUT, 'dead_map.html'), 'w').write(h[:k] + '<g id="Dead_ends">' + ''.join(g) + '</g>' + h[k:])
# ---- each one close up
font = re.search(r'@font-face\{.*?\)\}', h, re.S).group(0); CW, CH, GX, GY, X, Y = 744, 640, 30, 74, 80, 60; R = 3.1; o = []
wid = {'motorway': 16, 'primary': 12, 'secondary': 10, 'tertiary': 8, 'residential': 6, 'unclassified': 6, 'living_street': 6, 'service': 4}
for i, p, nm, own, l, d, bad, to, c in ROW:
    n = i - 1; ox, oy = X + (n % 5) * (CW + GX), Y + (n // 5) * (CH + GY); m = l.centroid if l is not None else p; q = lambda a, b: (ox + CW / 2 + (a - m.x) * R, oy + 280 - (b - m.y) * R); V = box(m.x - 130, m.y - 100, m.x + 130, m.y + 100)
    def dd(gm):
        gm = gm.intersection(V); s = ''
        for z in getattr(gm, 'geoms', [gm]):
            if z.is_empty or z.geom_type == 'Point': continue
            rs = [z.exterior, *z.interiors] if z.geom_type == 'Polygon' else [z]
            for r in rs: s += 'M' + 'L'.join('%.1f %.1f' % q(*v[:2]) for v in r.coords) + ('Z' if z.geom_type == 'Polygon' else '')
        return s
    ln = lambda gm, col, w, ex='': '<path d="%s" fill="none" stroke="%s" stroke-width="%s" %s/>' % (dd(gm), col, w, ex)
    s = '<rect x="%d" y="%d" width="%d" height="560" fill="#FCFCFB"/>' % (ox, oy, CW)
    for gm, col in ((FREE, '#F4E4E0'), (NB, '#E6E2DA'), (RP, '#C3CD8F')): s += '<path d="%s" fill="%s"/>' % (dd(gm), col)
    s += '<path d="%s" fill="#CFCBC5" fill-rule="evenodd"/>' % dd(BU)
    near = [(a, z) for a, z in ST.values() if z.intersects(V)]
    for a, z in near: s += ln(z, '#D9D6D1', (wid.get(a['hw'], 2) + 1.6) * R)
    for a, z in near: s += ln(z, '#FFFFFF', wid.get(a['hw'], 2) * R)
    s += ''.join(ln(z, '#3FA7D0', 12) for z in river) + ''.join(ln(z, BLUE, 7, 'stroke-dasharray="26 13"') for z in TRAIN) + ln(base.exterior, INK, 5) + ln(own, c, 13, 'stroke-linejoin="round"')
    if l is not None: s += ln(l, c, 9, 'stroke-dasharray="7 9"')
    x, y = q(p.x, p.y); s += '<path d="M%.1f %.1fl34 34m0 -34l-34 34" stroke="#fff" stroke-width="18"/><path d="M%.1f %.1fl34 34m0 -34l-34 34" stroke="%s" stroke-width="9"/>' % (x - 17, y - 17, x - 17, y - 17, c)
    o.append('<g id="Dead_end_%d" clip-path="url(#c%d)">%s</g><clipPath id="c%d"><rect x="%d" y="%d" width="%d" height="560"/></clipPath>' % (i, i, s, i, ox, oy, CW) + badge(ox + 44, oy + 44, i, c, 31) + text(ox, oy + 602, nm.split(' (')[0], 33, INK, halo=0) + text(ox, oy + 640, ('%.0f m to the ' % d if to[:5] not in ('Calle', 'Aveni') else '%.0f m to ' % d) + to + (', a building in the way' if bad else '') if l is not None else 'Already in the ' + to, 28, c, halo=0))
ox, oy = X + 3 * (CW + GX), Y + 2 * (CH + GY)
leg = [('<path d="M0 0h70" stroke="%s" stroke-width="13"/>' % RED, 'The street today'), ('<path d="M18 -17l34 34m0 -34l-34 34" stroke="%s" stroke-width="9"/>' % RED, 'Where it stops'), ('<path d="M0 0h70" stroke="%s" stroke-width="9" stroke-dasharray="7 9"/>' % RED, 'Shortest way to open it'), ('<path d="M0 0h70" stroke="%s" stroke-width="5"/>' % INK, 'Base boundary today'), ('<path d="M0 0h70" stroke="%s" stroke-width="7" stroke-dasharray="26 13"/>' % BLUE, 'New train'), ('<rect y="-20" width="70" height="40" fill="#F4E4E0"/>', 'New neighbourhood'), ('<rect y="-20" width="70" height="40" fill="#E6E2DA"/>', 'Base that stays'), ('<rect y="-20" width="70" height="40" fill="#C3CD8F"/>', 'River park')]
o += ['<g transform="translate(%d %d)">%s%s</g>' % (ox + 40, oy + 50 + n * 64, a, text(100, 12, t, 34, halo=0)) for n, (a, t) in enumerate(leg)] + ['<path d="M%d %dh%.0f" stroke="%s" stroke-width="6"/>' % (ox + 760, oy + 50, 100 * R, INK) + text(ox + 760, oy + 100, '100 m', 32, halo=0)]
open(os.path.join(OUT, 'dead_zoom.html'), 'w').write('<!doctype html><html><head><meta charset="utf-8"><style>%s*{margin:0}body{width:%dpx;height:%dpx;overflow:hidden}@page{size:%dpx %dpx;margin:0}</style></head><body><svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" style="font-family:Plex,sans-serif;display:block"><rect width="100%%" height="100%%" fill="#fff"/>%s</svg></body></html>' % (font, W, H, W, H, W, H, W, H, ''.join(o)))
# ---- how to open them (owner, 23 Dec): what is a car street stays a car street, what is a walk stays a walk; a proposal, on the streets of today
near_ = lambda p, g: tuple(nearest_points(p, g)[1].coords[0]); xy = lambda i: tuple(P[i - 1].coords[0]); CAR, WALK = RED, '#4F7A28'
USE = [g for q, g in ST.values() if q['hw'] == 'cycleway' and g.distance(base.exterior) < 45 or (q.get('nm') or '').startswith('Carril Bici Peatonal')]; bike = lambda i: unary_union([g for g in USE if g.distance(P[i - 1]) > 1 and not g.equals(ROW[i - 1][3])])
spine = LineString(J['lines']['spine']); STOP = min((Point(p) for p in J['stops'] if spine.distance(Point(p)) < 5), key=lambda p: abs(spine.project(p) - 945)); MEET = (442649, 4109926)
trk = max((g for q, g in ST.values() if g.distance(Point(MEET)) < 3 and g.distance(Point(441772, 4110400)) < 6), key=lambda g: g.length); tc = list(trk.coords); tc = tc if Point(tc[0]).distance(Point(441772, 4110400)) < 6 else tc[::-1]
chi, dal = road('Camino Chirivi'), road('Calle Dalias'); c0 = min((c for g in getattr(chi, 'geoms', [chi]) for c in g.coords), key=lambda c: c[1]); d0 = min((c for g in getattr(dal, 'geoms', [dal]) for c in g.coords), key=lambda c: c[1])
yed, nic = road('Calle Yedras'), road('Calle Nicaragua')
NEW = {2: [LineString([xy(2), near_(P[1], chi)]), LineString([c0, (c0[0] + 6, c0[1] - 34), *[c for c in tc if c[0] > c0[0] + 25]])], 3: [LineString([d0, (d0[0] + 14, d0[1] - 60), MEET])], 7: [way(P[6], yed)[0]], 8: [LineString([xy(8), xy(9)])], 10: [way(P[9], nic)[0]], 11: [way(P[10], nic)[0]],
       4: [LineString([xy(4), near_(P[3], bike(4))])], 5: [LineString([xy(5), near_(P[4], bike(5))])], 6: [LineString([xy(6), near_(P[5], bike(6))])], 12: [LineString([xy(12), near_(P[11], bike(12))])]}
NEW['stop'] = [LineString([MEET, STOP.coords[0]])]
e_ = base.exterior; a_, b_ = e_.project(P[12]), e_.project(P[0]); ring = [e_.interpolate(t) for t in np.arange(a_, e_.length + b_, 25).tolist() if True] if a_ > b_ else []
ring = [e_.interpolate(t % e_.length) for t in np.arange(a_, e_.length + b_ - 95, 25)]; off = base.buffer(14, join_style=1).exterior; rv = LineString([off.interpolate(off.project(q)) for q in ring]).simplify(5)
NEW[1] = [LineString([xy(13), *rv.coords, xy(1)])]
old_ = unary_union([g for q, g in ST.values() if q['hw'] in ('cycleway', 'path', 'footway', 'track') and g.distance(NEW[1][0]) < 40]); print('river walk %.0f m, of it %.0f m with a path of today within 15 m' % (NEW[1][0].length, NEW[1][0].intersection(old_.buffer(15)).length))
for k_, v in NEW.items(): print('open', k_, 'new %.0f m' % sum(z.length for z in v), 'in buildings %.0f m' % sum(z.intersection(BU).length for z in v))
print('river walk inside the river park %.0f %%' % (100 * NEW[1][0].intersection(RP.buffer(3)).length / NEW[1][0].length), 'cars new outside base %.0f m' % sum(z.difference(base).length for k_ in (2, 3, 7, 8, 10, 11) for z in NEW[k_]))
WAY9 = [g for q, g in ST.values() if q['hw'] == 'service' and g.distance(P[8]) < 1]; CARS = (2, 3, 7, 8, 9, 10, 11); own = {i: o_ for i, p, nm, o_, *_ in ROW}
D_ = lambda g, f: 'M' + 'L'.join('%.1f %.1f' % f(*c[:2]) for c in g.coords)
S_ = lambda g, f, c, w, x='': '<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linejoin="round" %s/>' % (D_(g, f), c, w, x)
f = lambda a, b: ((a - X0) * K, (Y1 - b) * K); g = [S_(z, f, '#fff', 11) + S_(z, f, WALK, 5) for z in USE]
isc = lambda k_: k_ in CARS or k_ == 'stop'
for k_ in sorted(NEW, key=isc):
    for z in NEW[k_]: g.append(S_(z, f, '#fff', 20 if isc(k_) else 15) + S_(z, f, CAR if isc(k_) else WALK, 12 if isc(k_) else 7, '' if isc(k_) else 'stroke-dasharray="4 9"'))
cut = h.index('<g id="New_train"') if '<g id="New_train"' in h else k; h = re.sub(r'<text x="1800" y="800"([^>]*)font-size="30"([^>]*)>NEW NEIGHBOURHOOD</text>', lambda z: ''.join('<text x="1992" y="%d"%sfont-size="26"%s>%s</text>' % (y, *z.groups(), w) for y, w in ((966, 'NEW'), (998, 'NEIGHBOURHOOD'))), h); cut = h.index('<g id="New_train"') if '<g id="New_train"' in h else h.rindex('</svg>'); m1 = h[:cut] + '<g id="Opened_streets">' + ''.join(g) + '</g>' + h[cut:]; k2 = m1.rindex('</svg>'); g = []
for i, p, *_ in ROW: x, y = pt(p); g.append('<path d="M%.1f %.1fL%.1f %.1f" stroke="%s" stroke-width="3.5"/>' % (x, y, *pos[i], CAR if i in CARS else WALK))
for i, p, *_ in ROW: x, y = pt(p); c = CAR if i in CARS else WALK; g.append('<circle cx="%.1f" cy="%.1f" r="9" fill="#fff" stroke="%s" stroke-width="6"/>' % (x, y, c) + badge(*pos[i], i, c))
for n, (a, t) in enumerate((('<path d="M0 0h70" stroke="%s" stroke-width="12"/>' % CAR, 'New street for cars'), ('<path d="M0 0h70" stroke="%s" stroke-width="7" stroke-dasharray="4 9"/>' % WALK, 'New walk and bike path'), ('<path d="M0 0h70" stroke="%s" stroke-width="5"/>' % WALK, 'Bike path there today'))): g.append('<g transform="translate(100 %d)">%s%s</g>' % (1980 + n * 62, a, text(100, 12, t, 34)))
open(os.path.join(OUT, 'dead_openmap.html'), 'w').write(m1[:k2] + ''.join(g) + m1[k2:])
PAN = [((2,), (441795, 4110425), 'Through Camino Chirivi to the old base track'), ((3,), (442500, 4110600), 'Through Calle Dalias, no house goes'), ((7, 8, 9), (443985, 4108935), 'Joined, out at the roundabout of today'), ((10, 11), (443955, 4108705), 'Both out through Calle Nicaragua'),
       ((1,), (441410, 4110340), 'On along the river, to 13'), ((4,), (443600, 4110835), 'To the bike path'), ((5,), (444165, 4110205), 'To the bike path'), ((6,), (443980, 4109100), 'To the bike path'), ((12,), (443795, 4108125), 'To the bike path'), ((13,), (443625, 4108385), 'On along the river, to 1')]
o = []
def panel(ox, oy, w, hh, wm, ids, ctr, cap):
    R = w / wm; q = lambda a, b: (ox + w / 2 + (a - ctr[0]) * R, oy + hh / 2 - (b - ctr[1]) * R); V = box(ctr[0] - wm / 2 - 5, ctr[1] - hh / R / 2 - 5, ctr[0] + wm / 2 + 5, ctr[1] + hh / R / 2 + 5)
    def dd(gm):
        gm = gm.intersection(V); s = ''
        for z in getattr(gm, 'geoms', [gm]):
            if z.is_empty or z.geom_type == 'Point': continue
            for r in ([z.exterior, *z.interiors] if z.geom_type == 'Polygon' else [z]): s += 'M' + 'L'.join('%.1f %.1f' % q(*v[:2]) for v in r.coords) + ('Z' if z.geom_type == 'Polygon' else '')
        return s
    ln = lambda gm, col, wd, ex='': '<path d="%s" fill="none" stroke="%s" stroke-width="%.1f" stroke-linejoin="round" %s/>' % (dd(gm), col, wd, ex)
    s = '<rect x="%d" y="%d" width="%d" height="%d" fill="#FCFCFB"/>' % (ox, oy, w, hh) + ''.join('<path d="%s" fill="%s"/>' % (dd(gm), col) for gm, col in ((FREE, '#F4E4E0'), (NB, '#E6E2DA'), (RP, '#D3DBA8'))) + '<path d="%s" fill="#CFCBC5" fill-rule="evenodd"/>' % dd(BU)
    near = [(a, z) for a, z in ST.values() if z.intersects(V)]
    for a, z in near: s += ln(z, '#D9D6D1', (wid.get(a['hw'], 2) + 1.6) * R)
    for a, z in near: s += ln(z, '#FFFFFF', wid.get(a['hw'], 2) * R)
    s += ''.join(ln(z, '#3FA7D0', 12) for z in river) + ln(base.exterior, INK, 4) + ''.join(ln(z, WALK, 5) for z in USE) + ''.join(ln(z, BLUE, 7, 'stroke-dasharray="26 13"') for z in TRAIN)
    for i in range(1, 14):
        if P[i - 1].within(V): s += ln(own[i], '#8C8884', 8 if i in CARS else 6)
    for k_ in sorted(NEW, key=isc):
        for z in NEW[k_]: s += ln(z, '#fff', 25 if isc(k_) else 18) + ln(z, CAR if isc(k_) else WALK, 16 if isc(k_) else 9, '' if isc(k_) else 'stroke-dasharray="6 11"')
    b = ''
    for i in ids: x, y = q(*xy(i)); b += '<path d="M%.1f %.1fl26 26m0 -26l-26 26" stroke="#fff" stroke-width="16"/><path d="M%.1f %.1fl26 26m0 -26l-26 26" stroke="%s" stroke-width="7"/>' % (x - 13, y - 13, x - 13, y - 13, INK) + badge(x + 48, y - 30, i, CAR if i in CARS else WALK, 28)
    cid = 'p%d' % ids[0]; o.append('<clipPath id="%s"><rect x="%d" y="%d" width="%d" height="%d"/></clipPath><g clip-path="url(#%s)">%s%s</g>' % (cid, ox, oy, w, hh, cid, s, b) + text(ox, oy + hh + 48, cap, 34, halo=0) + '<path d="M%.1f %dh%.1f" stroke="%s" stroke-width="6"/>' % (ox + w - 50 * R - 16, oy + hh - 20, 50 * R, INK) + text(ox + w - 25 * R - 16, oy + hh - 34, '50 m', 26, INK, 'middle'))
o.append(text(80, 104, 'CARS', 46, CAR, halo=0) + text(80, 1264, 'WALK AND BIKE', 46, WALK, halo=0))
for n, (ids, c, cap) in enumerate(PAN[:4]): panel(80 + n * 970, 140, 930, 900, 300 if 7 in ids else 250, ids, c, cap)
for n, (ids, c, cap) in enumerate(PAN[4:]): panel(80 + n * 646, 1300, 610, 640, 180, ids, c, cap)
lg = ((0, '<path d="M0 0h70" stroke="%s" stroke-width="16"/>' % CAR, 'New street for cars'), (480, '<path d="M0 0h70" stroke="%s" stroke-width="9" stroke-dasharray="6 11"/>' % WALK, 'New walk and bike path'), (1010, '<path d="M0 0h70" stroke="%s" stroke-width="5"/>' % WALK, 'Bike path there today'), (1500, '<path d="M0 0h70" stroke="#8C8884" stroke-width="8"/>', 'The closed street today'), (2030, '<path d="M22 -13l26 26m0 -26l-26 26" stroke="%s" stroke-width="7"/>' % INK, 'Where it stops today'), (2520, '<path d="M0 0h70" stroke="%s" stroke-width="7" stroke-dasharray="26 13"/>' % BLUE, 'New train'), (2860, '<path d="M0 0h70" stroke="%s" stroke-width="4"/>' % INK, 'Base boundary today'))
o += ['<g transform="translate(%d 2150)">%s%s</g>' % (80 + x, a, text(92, 12, t, 32, halo=0)) for x, a, t in lg]
open(os.path.join(OUT, 'dead_openzoom.html'), 'w').write('<!doctype html><html><head><meta charset="utf-8"><style>%s*{margin:0}body{width:%dpx;height:%dpx;overflow:hidden}@page{size:%dpx %dpx;margin:0}</style></head><body><svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" style="font-family:Plex,sans-serif;display:block"><rect width="100%%" height="100%%" fill="#fff"/>%s</svg></body></html>' % (font, W, H, W, H, W, H, W, H, ''.join(o)))
# ---- the short version (owner, 23 Dec): open only what opens now, one street of each group; the rest waits for the whole-base alternative
NOW, LATER = (1, 2, 4, 13), (5, 7); GREY = '#A5A19C'; g = [S_(z, f, '#fff', 11) + S_(z, f, WALK, 5) for z in USE]
for k_ in (1, 4, 2, 'stop'):
    for z in NEW[k_]: g.append(S_(z, f, '#fff', 20 if isc(k_) else 15) + S_(z, f, CAR if isc(k_) else WALK, 12 if isc(k_) else 7, '' if isc(k_) else 'stroke-dasharray="4 9"'))
m1 = h[:cut] + '<g id="Opened_now">' + ''.join(g) + '</g>' + h[cut:]; k2 = m1.rindex('</svg>'); g = []
pos[7] = (pt(P[6])[0] + 105, pt(P[6])[1])
for i, p, *_ in ROW:
    x, y = pt(p); c = CAR if i in CARS else WALK
    if i not in NOW + LATER: g.append('<path d="M%.1f %.1fl16 16m0 -16l-16 16" stroke="#fff" stroke-width="11"/><path d="M%.1f %.1fl16 16m0 -16l-16 16" stroke="%s" stroke-width="5"/>' % (x - 8, y - 8, x - 8, y - 8, '#7D7974'))
for i, p, *_ in ROW:
    x, y = pt(p); c = CAR if i in CARS else WALK
    if i in NOW + LATER:
        u, v = pos[i]; g.append('<path d="M%.1f %.1fL%.1f %.1f" stroke="%s" stroke-width="3.5"/><circle cx="%.1f" cy="%.1f" r="9" fill="#fff" stroke="%s" stroke-width="6"/>' % (x, y, u, v, c, x, y, c))
        g.append(badge(u, v, i, c) if i in NOW else '<circle cx="%.1f" cy="%.1f" r="25" fill="#fff" stroke="%s" stroke-width="5" stroke-dasharray="9 6"/><text x="%.1f" y="%.1f" font-size="30" fill="%s" text-anchor="middle" font-weight="600">%d</text>' % (u, v, c, u, v + 11, c, i))
for n, (a, t) in enumerate((('<path d="M0 0h70" stroke="%s" stroke-width="12"/>' % CAR, 'Opens now, cars'), ('<path d="M0 0h70" stroke="%s" stroke-width="7" stroke-dasharray="4 9"/>' % WALK, 'Opens now, walk and bike'), ('<path d="M0 0h70" stroke="%s" stroke-width="5"/>' % WALK, 'Bike path there today'), ('<circle cx="35" r="20" fill="#fff" stroke="%s" stroke-width="5" stroke-dasharray="9 6"/>' % INK, 'Opens with the whole base'), ('<path d="M27 -8l16 16m0 -16l-16 16" stroke="#7D7974" stroke-width="5"/>', 'Stays closed'))): g.append('<g transform="translate(100 %d)">%s%s</g>' % (1860 + n * 62, a, text(100, 12, t, 34)))
open(os.path.join(OUT, 'dead_short.html'), 'w').write(m1[:k2] + ''.join(g) + m1[k2:])
