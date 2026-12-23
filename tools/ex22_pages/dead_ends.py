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
