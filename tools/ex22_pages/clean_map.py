"""Exercise 2.2 · A clean A1 map of what is there today (owner, 29 Dec 2026: "a clean map with only the light rail there is, with its
stops, the river, the park above, the fields"). A1 on its side at 1:10,000, EPSG:25830, north up. Everything else is left out, apart
from the base boundary and the buildings in a very pale grey, to find the way (the 2040 houses of west Churriana are drawn like the rest: owner's rule).
Open data of the atlas: OSM land use, parks, rivers, rail; stops of the southern line from metro_south_stops.json.
BW=<dir> (owner, 29 Dec: "in the black and white style of the presentation, with the textures"): the same subjects over the
presentation's plan (base_plan.py: LIGHTER=1 ROADS_BLACK=1 RIVER_TONE=white ROADS_K=.4 RES=.635, its base_plan.png and pnoa_*.png in <dir>),
at 1:7,500, the ground the stored aerial photo covers: fields as lines along the parcel, closer where the photo is darker, orchards
as rows of dots, the park flat green, the river blue, the light rail in its two colours.
NOWORDS=1 leaves out all words and the legend.
usage: BAU=<bau.json> FONT_DIR=<IBM Plex Sans> python3 tools/ex22_pages/clean_map.py <out.html>"""
import os, sys, json, glob, base64
from shapely.geometry import shape, box, Point, LineString, Polygon
from shapely.ops import transform, linemerge, unary_union
from pyproj import Transformer
HERE = os.path.dirname(os.path.abspath(__file__)); VEC = os.path.join(HERE, '..', '..', 'data', 'vec')
T_ = Transformer.from_crs(4326, 25830, always_xy=True).transform; tr = lambda g: transform(T_, shape(g))
W, H = 4205, 2970; k = .5; X0, Y1 = 438560, 4112730; BW = os.environ.get('BW')
if BW: k, X0, Y1 = 5 / 7.5, 440150, 4111890
X1, Y0 = X0 + W / k, Y1 - H / k      # 1 unit = 0.2 mm = 2 m
FR = box(X0, Y0, X1, Y1).buffer(40); PAGE = box(X0, Y0, X1, Y1)
RED, BLUE, WATER, GREEN, OLIVE, INK = '#992B2A', '#4A6B80', '#8FB4C6', '#8E9F52', '#5F6B2E', '#29100C'
PARKG, AQUA = '#7F9440', '#6FAECB'                       # BW map: the owner asked for a flat green park and a marked river (30 Dec)
FIELD, TREES, EDGE, BLD = '#F0E3B4', '#DDD9A6', '#FFFFFF', '#E6E3DF'
load = lambda f: json.load(open(os.path.join(VEC, f)))['features']


def tiles(kind):
    seen = set()
    for f in sorted(glob.glob(os.path.join(VEC, kind, '*_*.json'))):
        for q in json.load(open(f))['features']:
            i = q['properties'].get('id') or json.dumps(q['geometry'])[:300]
            if i in seen: continue
            seen.add(i); g = tr(q['geometry'])
            if g.intersects(FR): yield q['properties'], g


pt = lambda c: ((c[0] - X0) * k, (Y1 - c[1]) * k)


def d(g, tol=.4):
    g = g.simplify(tol).intersection(FR); o = []
    for q in getattr(g, 'geoms', [g]):
        if q.is_empty: continue
        for r in ([q.exterior, *q.interiors] if q.geom_type == 'Polygon' else [q] if q.geom_type == 'LineString' else []):
            o.append('M' + 'L'.join('%.1f %.1f' % pt(c) for c in r.coords) + ('Z' if q.geom_type == 'Polygon' else ''))
    return ''.join(o)


stroke = lambda gs, c, w, x='': '<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linejoin="round" stroke-linecap="round" %s/>' % (''.join(map(d, gs)), c, w, x)
fill = lambda gs, c, x='': '<path d="%s" fill="%s" fill-rule="evenodd" %s/>' % (''.join(map(d, gs)), c, x)
G = lambda n, *a: '<g id="%s">%s</g>' % (n, ''.join(a))
T = lambda x, y, t, s, c=INK, w=600, a='start', x_='': '<text x="%.1f" y="%.1f" font-size="%s" fill="%s" font-weight="%d" text-anchor="%s" stroke="#fff" stroke-width="9" paint-order="stroke" stroke-linejoin="round" %s>%s</text>' % (x, y, s, c, w, a, x_, t)

base = [tr(f['geometry']) for f in load('base_edge.json') if f['properties'].get('k') == 'base'][0]
lu = [(p.get('lu'), g.buffer(0)) for p, g in tiles('landuse')]
fields = [g for u, g in lu if u in ('farmland', 'meadow', 'allotments', 'greenhouse_horticulture', 'plant_nursery')]; trees = [g for u, g in lu if u == 'orchard']
park = unary_union([g.buffer(0) for p, g in tiles('parks') if p.get('id') in ('w607766083', 'w607766057')])      # the two pieces by the river, at the north-west corner of the base
print('park pieces', [round(q.area) for q in getattr(park, 'geoms', [park])], 'inside the base %.0f m2' % park.intersection(base).area)
bld = [g for _, g in tiles('buildings')] + [Polygon(o['r']).buffer(0) for o in json.load(open(os.environ['BAU'])) if len(o['r']) > 3]
riv = {n: linemerge(unary_union([tr(f['geometry']) for f in load('water.json') if f['properties'].get('ww') == 'river' and f['properties'].get('nm') == n])) for n in ('Río Dílar', 'Río Monachil', 'Río Genil')}
L1 = json.load(open(os.path.join(VEC, '..', 'ex21', 'metro_l1.json'))); l1 = linemerge(unary_union([LineString([T_(*c) for c in l]) for l in L1['lines'] if len(l) > 1]))
ext = [tr(f['geometry']) for f in load('south_metro.json') if f['properties']['k'] == 'track'][0]
join = LineString([ext.coords[0], l1.interpolate(l1.project(Point(ext.coords[0]))).coords[0]])
s1 = [(s['name'], Point(T_(*s['lonlat']))) for s in L1['stops']]; s1 = [(n, p) for n, p in s1 if PAGE.buffer(-60).contains(p)]
s2 = [(s['name'], ext.interpolate(ext.project(Point(s['xy'])))) for s in json.load(open(os.path.join(HERE, 'metro_south_stops.json')))['stops']]
km = lambda gs: unary_union(gs).intersection(PAGE).area / 1e6
print('rivers on the page', {n: round(g.intersection(PAGE).length) for n, g in riv.items()}); print('join %.0f m, fields %.2f km2, orchards %.2f km2, park %.3f km2 at %s, stops %d + %d' % (join.length, km(fields), km(trees), park.area / 1e6, [round(v) for v in park.bounds], len(s1), len(s2)))
PL = {'San Cayetano': (6, -32, 'middle'), 'La Paz': (0, 56, 'middle'), 'Churriana de la Vega': (22, -18, 'start'), 'Arabuleila': (0, -30, 'middle'), 'La Gloria': (0, -30, 'middle'), 'Los Chopos': (10, -30, 'middle'), 'Las Gabias': (-30, 12, 'end'),
      'Armilla': (0, 58, 'middle'), 'Fernando de los Ríos': (-26, -10, 'end'), 'Sierra Nevada': (0, 56, 'middle'), 'Parque Tecnológico': (-28, 4, 'end'), 'Dílar': (0, 56, 'middle'), 'Nuevo Los Cármenes': (30, 12, 'start')}


def stop(n, p, c):
    x, y = pt((p.x, p.y)); dx, dy, a = PL.get(n, (28, 10, 'start'))
    return '<circle cx="%.1f" cy="%.1f" r="14" fill="#fff" stroke="%s" stroke-width="7"/>' % (x, y, c) + T(x + dx, y + dy, n, 30, c, 600, a)


def along(l, xy, s, name, size, c, off):
    """a name along the river, written left to right"""
    from shapely.ops import substring
    l = max(getattr(l, 'geoms', [l]), key=lambda q: q.length); m = l.project(Point(xy)); q = substring(l, m - s, m + s).simplify(60); c_ = list(q.coords)
    if c_[0][0] > c_[-1][0]: c_ = c_[::-1]
    i = 'r_' + name.split()[-1].lower()
    return '<path id="%s" d="M%s" fill="none"/><text font-size="%d" fill="%s" font-weight="600" letter-spacing="5" text-anchor="middle" dy="%d" stroke="#fff" stroke-width="9" paint-order="stroke"><textPath href="#%s" startOffset="50%%">%s</textPath></text>' % (i, 'L'.join('%.1f %.1f' % pt(v) for v in c_), size, c, off, i, name)


px, py = pt((441330, 4110440)); bx, by = pt((443050, 4109650))
if BW: PL['Sierra Nevada'] = (-24, 34, 'end')
# the runway 18/36: axis from OSM way 405879626 (1,300 m, its ends = the thresholds of RD 118/2019); width drawn 30 m, not given in OSM
RUNWAY = LineString([(443555.3, 4110490.8), (443503.3, 4109192.3)]); RWC = '#3A3735'
runway = lambda: G('Runway', fill([RUNWAY.buffer(30 / 2 + 5, cap_style=2)], '#fff'), fill([RUNWAY.buffer(30 / 2, cap_style=2)], RWC), stroke([RUNWAY], '#fff', 2.4, 'stroke-dasharray="20 14" style="stroke-linecap:butt"'))
svg = [G('Fields', fill(fields, FIELD, 'stroke="%s" stroke-width="1.6"' % EDGE)), G('Orchards', fill(trees, TREES, 'stroke="%s" stroke-width="1.6"' % EDGE)), G('Buildings', fill(bld, BLD)),
       G('River', stroke(riv.values(), WATER, 13)), G('Park', fill([park], GREEN)), G('Base_boundary', stroke([base], INK, 5)),
       runway(), G('Light_rail', stroke([l1, ext, join], '#fff', 19), stroke([l1], BLUE, 10), stroke([ext, join], RED, 10)),
       G('Stops', *[stop(n, p, RED) for n, p in s2], *[stop(n, p, BLUE) for n, p in s1]),
       G('Names', T(bx, by, 'Armilla air base', 40, INK, 600, 'middle'), along(riv['Río Dílar'], (442240, 4109230), 420, 'Río Dílar', 34, '#4C7F98', 52), along(riv['Río Monachil'] if riv['Río Monachil'].intersection(PAGE).length > 1500 else riv['Río Genil'], (446560, 4111860), 260, 'Río Monachil' if riv['Río Monachil'].intersection(PAGE).length > 1500 else 'Río Genil', 34, '#4C7F98', -18))]
svg.append(G('Runway_name', T(*pt((443495, 4109960)), 'Runway', 32, INK, 600, 'end')))
svg.append(G('Park_name', T(px, py + 12, 'Park', 32, '#46501F', 600, 'end')))
if BW:
    import math, numpy as np
    from io import BytesIO
    from PIL import Image
    from shapely import contains_xy
    Image.MAX_IMAGE_PIXELS = None; PH = np.asarray(Image.open(glob.glob(os.path.join(BW, 'pnoa_*.png'))[0]).convert('L').resize((1261, 891), Image.BOX), float); PH = np.clip((PH - np.percentile(PH, 2)) / np.ptp(np.percentile(PH, [2, 98])), 0, 1)
    b_ = BytesIO(); Image.open(os.path.join(BW, 'base_plan.png')).convert('L').save(b_, 'JPEG', quality=90)

    def axis(g):
        c = list(g.minimum_rotated_rectangle.exterior.coords); e = [(c[i + 1][0] - c[i][0], c[i + 1][1] - c[i][1]) for i in (0, 1)]; u = max(e, key=lambda v: math.hypot(*v)); n = math.hypot(*u); return u[0] / n, u[1] / n

    def polys(gs):
        for g in gs:
            for q in getattr(g.intersection(PAGE.buffer(5)), 'geoms', [g.intersection(PAGE.buffer(5))]):
                if q.geom_type == 'Polygon' and q.area > 150: yield q

    def lines(q):
        ux, uy = axis(q); c = q.centroid; x_, y_ = min(max(int((c.x - X0) / 5), 0), 1260), min(max(int((Y1 - c.y) / 5), 0), 890); gap = 5 + 7 * PH[y_, x_]; R = math.hypot(q.bounds[2] - q.bounds[0], q.bounds[3] - q.bounds[1]) / 2 + 2; inn = q.buffer(-1.5)
        for s_ in np.arange(-R, R, gap):
            seg = LineString([(c.x - uy * s_ - ux * R, c.y + ux * s_ - uy * R), (c.x - uy * s_ + ux * R, c.y + ux * s_ + uy * R)]).intersection(inn)
            for z in getattr(seg, 'geoms', [seg]):
                if z.geom_type == 'LineString' and z.length > 3: (x1, y1), (x2, y2) = pt(z.coords[0]), pt(z.coords[-1]); yield 'M%.1f %.1fL%.1f %.1f' % (x1, y1, x2, y2)

    def dots(q, gap):
        ux, uy = axis(q); c = q.centroid; R = math.hypot(q.bounds[2] - q.bounds[0], q.bounds[3] - q.bounds[1]) / 2 + 2; a, b = np.meshgrid(np.arange(-R, R, gap), np.arange(-R, R, gap)); x, y = c.x + ux * a - uy * b, c.y + uy * a + ux * b
        m = contains_xy(q.buffer(-2), x, y); return ''.join('M%.1f %.1fh0' % pt(v) for v in zip(x[m], y[m]))
    fp, tp = list(polys(fields)), list(polys(trees)); K = '#1E1B1A'; edge = lambda gs: stroke(gs, K, .9, 'stroke-opacity=".55"')
    par = unary_union([park]).buffer(0); rv = [q.intersection(PAGE.buffer(40)) for q in riv.values() if q.intersects(PAGE)]
    svg = [G('Plan', '<image href="data:image/jpeg;base64,%s" width="%d" height="%d" preserveAspectRatio="none"/>' % (base64.b64encode(b_.getvalue()).decode(), W, H)),
           G('Fields', '<path d="%s" stroke="%s" stroke-width=".9" stroke-opacity=".5" fill="none"/>' % (''.join(v for q in fp for v in lines(q)), K), edge(fp)),
           G('Orchards', '<path d="%s" stroke="%s" stroke-width="3.6" stroke-opacity=".62" stroke-linecap="round" fill="none"/>' % (''.join(dots(q, 9) for q in tp), K), edge(tp)),
           G('River', stroke(rv, '#fff', 30), stroke(rv, AQUA, 21)),
           G('Park', stroke([par], '#fff', 6), fill([par], PARKG)),
           G('Base_boundary', stroke([base], K, 7)), runway(), G('Light_rail', stroke([l1, ext, join], '#fff', 24), stroke([l1], BLUE, 13), stroke([ext, join], RED, 13)), *[q.replace('#4C7F98', '#2F7398').replace('#46501F', '#56682A') for q in svg[8:]]]
# legend, scale and north on a white strip in the corner
lx, ly = 90, H - 90; rows = [('l', RED, 'Light rail, southern line and stops'), ('l', BLUE, 'Light rail, line 1 and stops'), ('w', AQUA, 'River'), ('b', PARKG, 'Park'), ('f', INK, 'Fields'), ('t', INK, 'Orchards'), ('o', INK, 'Air base'), ('y', RWC, 'Runway')] if BW else [('l', RED, 'Light rail, southern line and stops'), ('l', BLUE, 'Light rail, line 1 and stops'), ('r', WATER, 'River'), ('b', GREEN, 'Park'), ('b', FIELD, 'Fields'), ('b', TREES, 'Orchards'), ('o', INK, 'Air base'), ('y', RWC, 'Runway')]
top = ly - 62 * len(rows) - 100; leg = '<rect x="-20" y="%d" width="780" height="%d" fill="#fff"/>' % (top - 30, H - top + 90)
for i, (t, c, n) in enumerate(rows):
    y = top + 40 + 62 * i
    leg += {'l': '<path d="M%d %dh90" stroke="%s" stroke-width="10"/><circle cx="%d" cy="%d" r="13" fill="#fff" stroke="%s" stroke-width="7"/>' % (lx, y, c, lx + 45, y, c), 'r': '<path d="M%d %dh90" stroke="%s" stroke-width="13"/>' % (lx, y, c),
            'w': '<path d="M%d %dh90" stroke="%s" stroke-width="21"/>' % (lx, y, c),
            'f': '<path d="%s" stroke="%s" stroke-width="1.4"/><rect x="%d" y="%d" width="88" height="36" fill="none" stroke="%s" stroke-width="1.6"/>' % (''.join('M%d %dh88' % (lx + 1, y - 12 + 6 * j_) for j_ in range(5)), c, lx + 1, y - 18, c),
            't': '<path d="%s" stroke="%s" stroke-width="4" stroke-linecap="round"/><rect x="%d" y="%d" width="88" height="36" fill="none" stroke="%s" stroke-width="1.6"/>' % (''.join('M%d %dh0' % (lx + 8 + 9 * i_, y - 10 + 10 * j_) for i_ in range(9) for j_ in range(3)), c, lx + 1, y - 18, c),
            'y': '<rect x="%d" y="%d" width="90" height="20" fill="%s"/><path d="M%d %dh74" stroke="#fff" stroke-width="2.4" stroke-dasharray="20 7"/>' % (lx, y - 10, c, lx + 8, y),
            'b': '<rect x="%d" y="%d" width="90" height="38" fill="%s"/>' % (lx, y - 19, c), 'o': '<rect x="%d" y="%d" width="86" height="34" fill="none" stroke="%s" stroke-width="5"/>' % (lx + 2, y - 17, c)}[t] + T(lx + 120, y + 11, n, 32, INK, 400)
sy = ly - 10; leg += '<path d="M%d %dv14h%dv-14M%d %dv14" fill="none" stroke="%s" stroke-width="4"/>' % (lx, sy, 1000 * k, lx + 500 * k, sy, INK) + T(lx, sy + 52, '0', 28, INK, 400) + T(lx + 500 * k, sy + 52, '500 m', 28, INK, 400, 'middle') + T(lx + 1000 * k, sy + 52, '1 km', 28, INK, 400, 'middle')
leg += '<path d="M%d %dv-70m-16 24l16-26l16 26" fill="none" stroke="%s" stroke-width="5"/>' % (lx + 1000 * k + 60 + 50, sy + 14, INK) + T(lx + 1000 * k + 110, sy + 52, 'N', 28, INK, 600, 'middle')
if BW: leg = leg.replace('width="780"', 'width="960"', 1)
svg.append(G('Legend', leg))
if os.environ.get('NOWORDS'):                       # the same map without a single word or legend
    import re; svg = [re.sub(r'<text.*?</text>', '', q) for q in svg[:-1] if not q.startswith('<g id="Names"')]
FONT = ''.join('@font-face{font-family:Plex;font-weight:%d;src:url(data:font/ttf;base64,%s)}' % (w, base64.b64encode(open(os.path.join(os.environ['FONT_DIR'], f), 'rb').read()).decode()) for w, f in ((400, 'IBMPlexSans-Regular.ttf'), (600, 'IBMPlexSans-SemiBold.ttf')))
open(sys.argv[1], 'w').write('<!doctype html><meta charset="utf-8"><style>%s*{margin:0}@page{size:841mm 594mm;margin:0}svg{display:block;font-family:Plex}</style><svg xmlns="http://www.w3.org/2000/svg" width="841mm" height="593.9mm" viewBox="0 0 %d %d"><rect width="%d" height="%d" fill="#fff"/>%s</svg>' % (FONT, W, H, W, H, ''.join(svg)))
