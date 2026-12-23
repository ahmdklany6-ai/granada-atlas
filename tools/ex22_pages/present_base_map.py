"""Exercise 2.2 · The present state as the common base map of all alternatives (owner, 23 Dec 2026: "use this map as the base map; add the whole
metro as it is with the Granada line, the base boundary, the river, the houses marked in blue, the small park"). Redrawn sharp on the
frame of the 16:9 research maps (g2076_map.py): Catastro parcel lines, OSM streets and buildings, 10 m contours (IGN MDT25).
The houses marked in blue are the ones of the 2040 projection in west Churriana (BAU); they are drawn like the others.
The tones of the fields come from the owner's picture of the map, lines and words taken out.
usage: BAU=<bau.json> python3 -W ignore tools/ex22_pages/present_base_map.py <map picture> <dir of Catastro parcel gml tiles> <out dir> <font dir>"""
import os, sys, json, glob, re, base64, io
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from shapely.geometry import shape, box, Point, LineString, Polygon
from shapely.ops import transform, linemerge, unary_union
from pyproj import Transformer
PIC, CP, OUT, FD = sys.argv[1:5]; HERE = os.path.dirname(os.path.abspath(__file__)); VEC = os.path.join(HERE, '..', '..', 'data', 'vec')
T_ = Transformer.from_crs(4326, 25830, always_xy=True).transform; tr = lambda g: transform(T_, shape(g))
X0, Y0, X1, Y1 = 437600, 4106275, 448000, 4112125; W, H = 4000, 2250; k = W / (X1 - X0); FR = box(X0, Y0, X1, Y1).buffer(30)
RED, BLUE, WATER, GREEN, OLIVE, INK, PAPER = '#992B2A', '#4A6B80', '#A9C1CD', '#A9B277', '#5F6B2E', '#4A4744', '#FCFCFB'
load = lambda f: json.load(open(os.path.join(VEC, f)))['features']
def tiles(kind):
    seen = set()
    for f in glob.glob(os.path.join(VEC, kind, '*_*.json')):
        x, y = (int(v) * 1000 for v in os.path.basename(f)[:-5].split('_')[:2])
        if not box(x, y, x + 1000, y + 1000).intersects(FR): continue
        for q in json.load(open(f))['features']:
            i = q['properties'].get('id') or json.dumps(q['geometry'])[:300]
            if i in seen: continue
            seen.add(i); g = tr(q['geometry'])
            if g.intersects(FR): yield q['properties'], g
pt = lambda c: ((c[0] - X0) * k, (Y1 - c[1]) * k)
def d(g, z='', tol=.3):
    g = g.simplify(tol).intersection(FR); o = []
    for q in getattr(g, 'geoms', [g]):
        if q.is_empty: continue
        for r in ([q.exterior, *q.interiors] if q.geom_type == 'Polygon' else [q] if q.geom_type == 'LineString' else []):
            o.append('M' + 'L'.join('%.1f %.1f' % pt(c) for c in r.coords) + ('Z' if q.geom_type == 'Polygon' else ''))
    return ''.join(o)
stroke = lambda gs, c, w, x='': '<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linejoin="round" stroke-linecap="round" %s/>' % (''.join(map(d, gs)), c, w, x)
fill = lambda gs, c, x='': '<path d="%s" fill="%s" fill-rule="evenodd" %s/>' % (''.join(map(d, gs)), c, x)
G = lambda n, *a: '<g id="%s">%s</g>' % (n, ''.join(a))
def tones():
    """the picture without its thin lines, its red outlines and its words"""
    a = np.asarray(Image.open(PIC).convert('RGB').resize((2000, 1125))).astype(float); g = a.min(axis=2); g[(a.max(axis=2) - g) > 14] = 252
    for x, y, x1, y1 in ((0, 622, 580, 660), (1320, 1095, 1990, 1115), (870, 185, 1125, 215), (1295, 243, 1392, 270), (345, 526, 474, 554), (1003, 507, 1164, 526), (936, 953, 1048, 980), (1540, 711, 1650, 738), (1725, 970, 1772, 994), (1975, 715, 2000, 740)): g[y:y1, x:x1] = 252
    g = nd.gaussian_filter(nd.minimum_filter(nd.maximum_filter(g, 7), 7), 1.2); b = io.BytesIO(); Image.fromarray(np.clip(g, 225, 253).astype(np.uint8)).resize((W, H), Image.BICUBIC).save(b, 'JPEG', quality=88); return base64.b64encode(b.getvalue()).decode()
parcels = {}
for f in glob.glob(os.path.join(CP, '*.gml')):
    for i, m in re.findall(r'<cp:CadastralParcel gml:id="([^"]+)"(.*?)</cp:CadastralParcel>', open(f, encoding='latin-1').read(), re.S):
        if i not in parcels: parcels[i] = [LineString(np.array(v.split(), float).reshape(-1, 2)) for v in re.findall(r'<gml:posList[^>]*>([^<]+)<', m)]
parcels = [q for v in parcels.values() for q in v if q.intersects(FR)]
bld = [g for _, g in tiles('buildings')]; bau = [Polygon(o['r']).buffer(0) for o in json.load(open(os.environ['BAU'])) if len(o['r']) > 3]
base = [tr(f['geometry']) for f in load('base_edge.json') if f['properties'].get('k') == 'base'][0]
ibase = base.buffer(-25)
st = [(p, g.difference(ibase)) for p, g in tiles('streets')]; hw = lambda *a: [g for p, g in st if p.get('hw') in a]
riv = [tr(f['geometry']) for f in load('water.json') if f['properties'].get('ww') == 'river' and f['properties'].get('nm') in ('Río Dílar', 'Río Monachil', 'Río Genil')]
park = [g for p, g in tiles('parks') if p.get('id') == 'w607766083'][0]
cont = [g for g in (tr(f['geometry']) for f in load('contours_10m.json')) if g.intersects(FR)]
L1 = json.load(open(os.path.join(VEC, '..', 'ex21', 'metro_l1.json'))); l1 = linemerge(unary_union([LineString([T_(*c) for c in l]) for l in L1['lines'] if len(l) > 1]))
ext = [tr(f['geometry']) for f in load('south_metro.json') if f['properties']['k'] == 'track'][0]
s1 = [(s['name'], Point(T_(*s['lonlat']))) for s in L1['stops']]; s1 = [(n, p) for n, p in s1 if box(X0, Y0, X1, Y1 - 60).contains(p)]
s2 = [(s['name'], ext.interpolate(ext.project(Point(s['xy'])))) for s in json.load(open(os.path.join(HERE, 'metro_south_stops.json')))['stops']]
join = LineString([ext.coords[0], l1.interpolate(l1.project(Point(ext.coords[0]))).coords[0]]); print('gap between the two lines %.0f m; parcels %d, buildings %d, 2040 houses %d, contours %d, park %.0f m2' % (join.length, len(parcels), len(bld), len(bau), len(cont), park.area))
print('2040 houses on buildings of today: %.0f m2' % unary_union(bau).intersection(unary_union([b.buffer(0) for b in bld if b.distance(bau[0]) < 1500])).area)
def T(x, y, t, s, c=INK, a='middle', w=600, sp=0, r=0, halo=7): return '<text x="%.0f" y="%.0f" font-size="%s" fill="%s" text-anchor="%s" font-weight="%d" letter-spacing="%s" stroke="%s" stroke-width="%s" paint-order="stroke" stroke-linejoin="round"%s>%s</text>' % (x, y, s, c, a, w, sp, PAPER, halo, ' transform="rotate(%s %.0f %.0f)"' % (r, x, y) if r else '', t)
PL = {'San Cayetano': (0, -26, 'middle'), 'La Paz': (0, -26, 'middle'), 'Churriana de la Vega': (22, -16, 'start'), 'Arabuleila': (0, -26, 'middle'), 'La Gloria': (20, -14, 'start'), 'Los Chopos': (0, -26, 'middle'), 'Las Gabias': (-26, 8, 'end'),
      'Armilla': (28, 10, 'start'), 'Fernando de los Ríos': (-26, 4, 'end'), 'Sierra Nevada': (0, 44, 'middle'), 'Parque Tecnológico': (-24, -12, 'end'), 'Dílar': (0, 44, 'middle'), 'Nuevo Los Cármenes': (26, 14, 'start')}
STEP = int(os.environ.get('STEP', 0))                                            # 1 to 6: the maps one after the other (owner, 23 Dec): pale map, base divided, train, river, river and park, the park goes on along the river
if os.environ.get('TRAIN') and STEP not in (1, 2):                               # the Armilla stop moves to the start of the new train (owner, 23 Dec); the red line goes on to it
    from shapely.ops import substring
    s1 = [(n, q) for n, q in s1 if n != 'Armilla']; ARM = min((Point(q) for q in json.load(open(os.environ['TRAIN']))['stops']), key=l1.distance)
    m_ = max(getattr(l1, 'geoms', [l1]), key=lambda q: q.length); a_ = m_.project(ARM); e_ = m_.project(Point(ext.coords[0])); print('Armilla stop moved %.0f m along the line, stop to line %.0f m' % (abs(a_ - e_), m_.distance(ARM)))
    ext = LineString([*list(ext.coords)[::-1], *substring(m_, e_, a_).coords]); l1 = substring(m_, a_, m_.length if e_ < a_ else 0)
NEW, NEWT = RED, RED                                               # the new line (southern extension), and its words
def stop(n, p, c=BLUE, ct=BLUE): x, y = pt((p.x, p.y)); dx, dy, a = PL[n]; return '<circle cx="%.1f" cy="%.1f" r="12" fill="#fff" stroke="%s" stroke-width="6"/>' % (x, y, c) + T(x + dx, y + dy, n, 24, ct, a, 600)
MAJ = {'motorway': 7.5, 'trunk': 7, 'primary': 6, 'secondary': 6, 'tertiary': 4.5}; ST = '#A5A3A0'
top = max((c for l in getattr(l1, 'geoms', [l1]) for c in l.coords if c[1] <= Y1 - 10 and c[0] > 446900), key=lambda c: c[1]); tx, ty = pt(top)
px, py = pt(park.representative_point().coords[0]); bx, by = pt((443050, 4109850))
town = [(990, 'CHURRIANA DE LA VEGA', 1835, 505), (0, 'ARMILLA', 2686, 540), (0, 'LAS GABIAS', 818, 1092), (0, 'ALHENDÍN', 1985, 1946), (0, 'OGÍJARES', 3190, 1462)]
FADE = float(os.environ.get('FADE', .45))                                       # opacity of the background: land, streets, buildings (owner, 23 Dec)
svg = ['<g id="Background" opacity="%s">' % FADE, G('Tones', '<image href="data:image/jpeg;base64,%s" width="%d" height="%d"/>' % (tones(), W, H)), G('Contours', stroke(cont, '#DDDBD8', 1)), G('Parcels', stroke(parcels, '#D3D1CE', .9)),
       G('Base_inside', fill([base.buffer(-4)], '#FFFFFF')), G('Paths', stroke(hw('footway', 'path', 'track', 'cycleway', 'pedestrian', 'steps'), '#CFCDCA', 1)), G('Small_streets', stroke(hw('residential', 'living_street', 'unclassified', 'service'), '#BDBBB8', 1.8)),
       G('Main_streets', *[stroke(hw(q, q + '_link'), ST, w) for q, w in reversed(MAJ.items())]),
       G('Buildings', fill(bld, '#D2CFCB')), G('Houses_2040', fill(bau, '#D2CFCB')), '</g>', G('River', stroke(riv, WATER, 11)), G('Park', fill([park], GREEN, 'stroke="%s" stroke-width="2.5"' % OLIVE)),
       G('Base_boundary', stroke([base], '#2B2725', 6)), G('Metro', stroke([l1, ext, join], PAPER, 17), stroke([ext, join], NEW, 9), stroke([l1], BLUE, 9)),
       G('Names', *[T(x, y, n, 38, '#8A8784', sp=3, halo=10) for _, n, x, y in town], '' if os.environ.get('TRAIN') else T(bx, by, 'ARMILLA AIR BASE', 30, '#2B2725', sp=5), T(*[v + e for v, e in zip(pt((442240, 4109230)), (0, 0))], 'RÍO DÍLAR', 26, '#5F8496', sp=4, r=42),
         '<path d="M%.0f %.0fL%.0f %.0f" stroke="%s" stroke-width="2.5"/>' % (px, py, px - 62, py + 8, OLIVE), T(px - 70, py + 16, 'PARK', 26, OLIVE, 'end', sp=2)),
       G('Stations', *[stop(n, p, NEW, NEWT) for n, p in s2], *[stop(n, p) for n, p in s1], T(2700, 205, 'GRANADA LINE', 28, BLUE, sp=3), T(1880, 205, 'NEW LINE', 28, NEWT, sp=3), T(tx - 22, ty + 34, 'TO GRANADA', 26, BLUE, 'end', sp=2))]
if os.environ.get('TRAIN'):                                                      # the owner's new train route (23 Dec) over the whole map at low opacity, as in the owner's picture
    R_ = json.load(open(os.environ['TRAIN']))
    def soft(l, m=45):
        """corners turned into curves, m metres before and after"""
        c = [np.array(q) for q in l]; o = [c[0]]
        for a, b, e in zip(c, c[1:], c[2:]):
            u, v = min(m, np.hypot(*(b - a)) / 2) * (a - b) / np.hypot(*(a - b)), min(m, np.hypot(*(e - b)) / 2) * (e - b) / np.hypot(*(e - b)); o += [(1 - t_) ** 2 * (b + u) + 2 * t_ * (1 - t_) * b + t_ ** 2 * (b + v) for t_ in np.linspace(0, 1, 9)]
        return LineString(o + [c[-1]])
    if STEP in (1, 2): ARM = Point(l1.coords[0])
    NBASE = Polygon(R_['new_base']); LN = [soft(q, 14 if n == 'east' else 45) for n, q in R_['lines'].items()]; NB = '#2F5D7C'
    svg = [G('Present_state', '<g opacity="%s">' % os.environ.get('PALE', '.45'), *svg, '</g>'), G('New_base_boundary', fill([NBASE], '#EDEAE4'), '<g opacity=".6">%s</g>' % fill([b for b in bld if b.intersects(NBASE)], '#C9C6C2'), stroke([NBASE], '#1E1B1A', 7, 'stroke-dasharray="24 13" style="stroke-linecap:butt"')), G('New_train', stroke(LN, '#FFFFFF', 21), *[stroke([q], NB, 12, 'stroke-dasharray="30 15" style="stroke-linecap:butt"') for q in LN]),
           G('New_stations', *['<circle cx="%.1f" cy="%.1f" r="15" fill="#fff" stroke="%s" stroke-width="7.5"/>' % (*pt(q), NB) for q in R_['stops']], T(pt(ARM.coords[0])[0] + 30, pt(ARM.coords[0])[1] + 16, 'Armilla', 26, NB, 'start'), T(1790, 760, 'NEW TRAIN', 34, NB, sp=4), T(2352, 1010, 'AIR BASE', 28, '#1E1B1A', sp=4), T(2352, 1048, 'NEW BOUNDARY', 21, '#1E1B1A', sp=2))]
if STEP:
    frm = lambda n, *q: G(*q) if STEP >= n else ''
    old, div, rail, stn = svg[0], svg[1], svg[2], svg[3]; FREE = base.difference(NBASE.buffer(1)); FREE = max(getattr(FREE, 'geoms', [FREE]), key=lambda q: q.area)
    dil = [tr(f['geometry']) for f in load('water.json') if f['properties'].get('nm') == 'Río Dílar']; RP = Polygon(R_['river_park']); AQ = '#3FA7D0'
    if STEP > 3: old = old.replace('RÍO DÍLAR</text>', '</text>')
    stn = G('New_stations', *['<circle cx="%.1f" cy="%.1f" r="15" fill="#fff" stroke="%s" stroke-width="7.5"/>' % (*pt(q), NB) for q in R_['stops']], T(pt(ARM.coords[0])[0] + 30, pt(ARM.coords[0])[1] + 16, 'Armilla', 26, NB, 'start'), T(2270, 1770, 'NEW TRAIN', 34, NB, 'start', sp=4)) if STEP > 2 else ''
    print('step', STEP, 'opened %.0f m2, stays %.0f m2, river park %.0f m2' % (FREE.area, NBASE.area, RP.area))
    svg = [old, T(bx, by, 'ARMILLA AIR BASE', 30, '#2B2725', sp=5) if STEP == 1 else '',
           frm(2, 'Opened_part', fill([FREE], '#F4E4E0')), div if STEP > 1 else '', frm(2, 'Opened_edge', stroke([FREE], RED if STEP == 2 else '#B98A84', 7 if STEP == 2 else 4)),
           frm(6, 'River_park', fill([RP], '#C3CD8F', 'stroke="%s" stroke-width="3"' % OLIVE)), frm(5, 'Park', fill([park], '#93A34B', 'stroke="%s" stroke-width="4"' % OLIVE)), frm(4, 'River', stroke(dil, '#FFFFFF', 22 if STEP < 6 else 0), stroke(dil, AQ, 13)),
           rail if STEP > 2 else '', stn,
           G('Names_new', *([T(2352, 1010, 'AIR BASE', 28, '#1E1B1A', sp=4), T(2352, 1048, 'NEW BOUNDARY', 21, '#1E1B1A', sp=2)] if STEP > 1 else []), T(1800, 800, 'NEW NEIGHBOURHOOD', 30, RED, sp=4) if STEP > 1 else '', T(1800, 842, '%.2f km²' % (FREE.area / 1e6), 26, RED, sp=1) if STEP == 2 else '', T(2352, 1086, '%.2f km²' % (NBASE.area / 1e6), 24, '#1E1B1A', sp=1) if STEP == 2 else '',
             T(*pt((442240, 4109230)), 'RÍO DÍLAR', 32, '#2280A8', sp=5, r=42) if STEP in (4, 5) else '', T(px - 70, py + 16, 'PARK', 32, OLIVE, 'end', sp=3) if STEP == 5 else '', T(*[v + e for v, e in zip(pt((442240, 4109230)), (-22, 22))], 'RIVER PARK', 38, OLIVE, sp=5, r=42) if STEP == 6 else '')]
FONT = ''.join("@font-face{font-family:Plex;font-weight:%d;src:url(data:font/ttf;base64,%s)}" % (w, base64.b64encode(open(os.path.join(FD, f), 'rb').read()).decode()) for w, f in ((600, 'IBMPlexSans-SemiBold.ttf'),))
HEAD = 'xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d"' % (W, H, W, H); B = '<rect width="%d" height="%d" fill="%s"/>' % (W, H, PAPER) + ''.join(svg)
open(os.path.join(OUT, 'step%d.html' % STEP if STEP else 'present_map.html'), 'w').write('<!doctype html><html><head><meta charset="utf-8"><style>%s*{margin:0;padding:0}body{width:%dpx;height:%dpx;overflow:hidden}@page{size:%dpx %dpx;margin:0}</style></head><body><svg %s style="font-family:Plex,sans-serif;display:block">%s</svg></body></html>' % (FONT, W, H, W, H, HEAD, B))
