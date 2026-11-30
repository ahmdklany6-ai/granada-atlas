"""Presentation · a 16:9 close-up of the north of Granada (Zona Norte: Almanjáyar, Cartuja, La Paz, Rey Badis…) on the drawn plan
(owner, 30 Nov 2026: "zoom in on the north, get the flood layer and put it on, with information; and if you can, a map showing that
their electricity goes off"). No scale bar, no north arrow; key bottom left.
Modes: flood  official flood-prone areas (MITECO SNCZI, WFS agua:Zi_laminas_q10/q100/q500, downloaded 30 Nov 2026) and the ARPSI
              reaches (areas of significant potential flood risk), in the studio red ramp (frequent = darkest);
       power  the areas reported with chronic power cuts (POWER=<geojson> written from the research report) — only what sources say.
Usage: python3 tools/ex22_pages/norte_map.py <mode> <A1F frame.json> <plan with labels.png> <flood dir> <out.png>
  env FONT_DIR, FADE (default 0.5), FRAME (default 442000,4115250,450000,4119750), POWER.
Not part of the site or of the tests."""
import os, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import shape, box
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _bw
Image.MAX_IMAGE_PIXELS = None
MODE, A1F, PLAN, FL, OUT = sys.argv[1:6]
FD = os.environ.get('FONT_DIR', '')
fnt = lambda w, p: ImageFont.truetype(os.path.join(FD, {'b': 'IBMPlexSans-SemiBold.ttf', 'r': 'IBMPlexSans-Regular.ttf'}[w]) if FD else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', int(p))
hexrgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
WATER = (79, 110, 128)
RED = hexrgb(_bw._P['red']); INK = (26, 26, 26); GREY = (90, 90, 90); WHITE = (255, 255, 255)
AX0, AY0, AX1, AY1 = json.load(open(A1F))['frame']
FX0, FY0, FX1, FY1 = map(float, os.environ.get('FRAME', '442000,4115250,450000,4119750').split(','))
pl = Image.open(PLAN).convert('L'); AR = (AX1 - AX0) / pl.width
c = pl.crop((round((FX0 - AX0) / AR), round((AY1 - FY1) / AR), round((FX1 - AX0) / AR), round((AY1 - FY0) / AR)))
W, H = c.size; RES = (FX1 - FX0) / W; k = W / 3840 * 1.0
base = 255 - (255 - np.asarray(c, np.float32)) * float(os.environ.get('FADE', 0.5))
im = Image.fromarray(base.astype(np.uint8)).convert('RGB'); d = ImageDraw.Draw(im)
px = lambda x, y: ((x - FX0) / RES, (FY1 - y) / RES)
FR = box(FX0, FY0, FX1, FY1)
polys = lambda g: [g] if g.geom_type == 'Polygon' else [q for q in getattr(g, 'geoms', []) if q.geom_type == 'Polygon']
tint = lambda a: tuple(int(255 - (255 - v) * a) for v in RED)


def fill(geoms, col, outline=None, ow=3):
    global d
    m = Image.new('L', (W, H), 0); md = ImageDraw.Draw(m)
    for g in geoms:
        for q in polys(g):
            md.polygon([px(x, y) for x, y in q.exterior.coords], fill=255)
            for h_ in q.interiors: md.polygon([px(x, y) for x, y in h_.coords], fill=0)
    lay = Image.new('RGB', (W, H), col); im.paste(lay, (0, 0), m.point(lambda v: int(v * 0.85))); d = ImageDraw.Draw(im)
    if outline:
        for g in geoms:
            for q in polys(g): d.line([px(x, y) for x, y in q.exterior.coords], fill=outline, width=max(1, int(ow * k)), joint='curve')


def lab(x, y, t, size, fill_=INK, w='b', anchor='lm', halo=7):
    d.text((x, y), t, font=fnt(w, size * k), fill=fill_, anchor=anchor, stroke_width=int(halo * k), stroke_fill=WHITE)


key = []; SRC = 'Plan: OSM, IGN MDT25 & PNOA'
if MODE == 'flood':
    G_ = lambda n: [shape(f['geometry']).intersection(FR) for f in json.load(open(os.path.join(FL, n + '.json')))['features'] if f.get('geometry')]
    for n, a in (('q500', 0.25), ('q100', 0.55), ('q10', 1.0)): fill([g for g in G_(n) if not g.is_empty], tint(a))
    ar = [g for g in G_('arpsi') if not g.is_empty]
    for g in ar:
        for ln in ([g] if g.geom_type in ('LineString', 'Polygon') else list(getattr(g, 'geoms', []))):
            cs = ln.exterior.coords if ln.geom_type == 'Polygon' else ln.coords
            d.line([px(x, y) for x, y in cs], fill=WATER, width=int(7 * k), joint='curve')
    rivers = {}
    for f in json.load(open(os.path.join(FL, 'q100.json')))['features']:
        g = shape(f['geometry']).intersection(FR)
        if not g.is_empty and g.area > 20000: rivers[f['properties'].get('rio')] = g
    for nm, g in rivers.items():
        p_ = g.representative_point(); x, y = px(p_.x, p_.y); lab(x, y, (nm or '').split(';')[0].upper(), 26, INK, 'b', 'mm')
    key = [('c', tint(1.0), 'Flood-prone area, 10-year flood (10 % chance every year)'),
           ('c', tint(0.55), 'Flood-prone area, 100-year flood (1 % a year)'),
           ('c', tint(0.25), 'Flood-prone area, 500-year flood (0.2 % a year)'),
           ('l', WATER, 'ARPSI: river reach of significant potential flood risk (EU Floods Directive)'),
           ('', None, 'Modelled flood extents of the national flood-zone map (SNCZI, MITECO); approval dates vary by study. Not observed floods.')]
    SRC += ' · flood zones: MITECO, SNCZI (WFS agua:Zi_laminas_q10/q100/q500, Zi_arpsi), downloaded 30 Nov 2026'
if MODE == 'power':
    P = json.load(open(os.environ['POWER']))
    for f in P['features']:
        g = shape(f['geometry']); st = f['properties'].get('style', 'area')
        if g.geom_type in ('Polygon', 'MultiPolygon'): fill([g.intersection(FR)], tint(0.85 if st == 'area' else 0.45), outline=RED, ow=4)
        elif g.geom_type in ('LineString', 'MultiLineString'):
            for ln in ([g] if g.geom_type == 'LineString' else list(g.geoms)): d.line([px(x, y) for x, y in ln.coords], fill=RED, width=int(14 * k), joint='curve')
        if f['properties'].get('label'):
            p_ = g.representative_point(); x, y = px(p_.x, p_.y); lab(x, y, f['properties']['label'], 26, INK, 'b', 'mm')
    key = [tuple(e) for e in P.get('key', [])]; SRC += ' · ' + P.get('source', '')
# the Distrito Norte (OSM) as a black line, its barrios named
from pyproj import Transformer as _T
from shapely import transform as _st
_t = _T.from_crs(4326, 25830, always_xy=True); _to = lambda g: _st(g, lambda c_: np.column_stack(_t.transform(c_[:, 0], c_[:, 1])))
ADM = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'vec', 'admin.json')))['features']
NB = ('Almanjáyar', 'Cartuja', 'La Paz', 'Rey Badis', 'Joaquina Eguaras', 'Casería de Montijo', 'Parque Nueva Granada')
for f in ADM:
    pr = f['properties']
    if pr.get('kind') == 'distrito' and pr.get('name') == 'Norte':
        for q in polys(_to(shape(f['geometry'])).buffer(0)):
            pts = [px(x, y) for x, y in q.exterior.coords]
            for i in range(0, len(pts) - 1):
                if i % 2 == 0: d.line([pts[i], pts[i + 1]], fill=INK, width=int(5 * k))
            d.line(pts, fill=INK, width=int(3 * k))
for f in ADM:
    pr = f['properties']
    if pr.get('kind') == 'barrio' and pr.get('name') in NB:
        c_ = _to(shape(f['geometry'])).buffer(0).representative_point(); x, y = px(c_.x, c_.y)
        if 0 < x < W and 0 < y < H: lab(x, y, pr['name'].upper(), 28, INK, 'b', 'mm', halo=8)
key.append(('ld', INK, 'Distrito Norte (OSM boundary)'))
INFO = []
if MODE == 'flood':   # the numbers behind the picture, computed here from the same layers
    from shapely.ops import unary_union as _uu
    norte = [_to(shape(f['geometry'])).buffer(0) for f in ADM if f['properties'].get('kind') == 'distrito' and f['properties'].get('name') == 'Norte'][0]
    zs = {n: _uu([shape(f['geometry']).buffer(0) for f in json.load(open(os.path.join(FL, n + '.json')))['features']]) for n in ('q10', 'q100', 'q500')}
    ha = {n: norte.intersection(g).area / 1e4 for n, g in zs.items()}
    ap = {f['properties']['codigo_sub']: f['properties'] for f in json.load(open(os.path.join(FL, 'arpsi.json')))['features']}
    m_ = ap.get('ES050_APSFR_GE002-01', {}); b_ = ap.get('ES050_APSFR_GE014-02', {})
    _yn = lambda v: {'SI': 'yes', 'NO': 'no'}.get(str(v).upper(), 'not stated')
    _mon = lambda v: (['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'][int(v[5:7]) - 1] + ' ' + v[:4]) if v else 'not stated'
    INFO = [('h', 'WHAT THE OFFICIAL FLOOD MAP SAYS'),
            ('t', 'The Zona Norte itself is almost outside the modelled flood zones:'),
            ('t', 'of its %.1f km², %.1f ha lie in the 100-year zone and %.1f ha in the 500-year' % (norte.area / 1e6, ha['q100'], ha['q500'])),
            ('t', 'zone — narrow edges of Almanjáyar and Casería de Montijo.'),
            ('t', ''),
            ('t', 'The risk is on the plain to the west and north (Juncaril, Morcillo):'),
            ('t', 'ARPSI "%s", %.1f km: %d historical floods recorded, the last in %s;' % (m_.get('nombre_sub', 'Maracena'), m_.get('longitud_s', 0), m_.get('num_inun', 0), _mon(m_.get('fecha_ulti')))),
            ('t', 'consequences for health: %s, for the economy: %s.' % (_yn(m_.get('cons_salud')), _yn(m_.get('cons_econo')))),
            ('t', ''),
            ('t', 'Río Beiro, %.1f km through Granada: ARPSI (with the Genil, %d floods recorded).' % (b_.get('longitud_s', 0), b_.get('num_inun', 0)))]
f_k = fnt('r', 30 * k); x0 = 70 * k; y = H - 70 * k - 52 * k * len(key)
for sym, col, t in key:
    cy = y + 26 * k
    if sym == 'c': d.rectangle([x0, cy - 18 * k, x0 + 90 * k, cy + 18 * k], fill=tuple(col), outline=RED, width=max(1, int(3 * k)))
    elif sym == 'l': d.line([(x0, cy), (x0 + 90 * k, cy)], fill=tuple(col), width=int(7 * k))
    elif sym == 'ld':
        for xx in range(int(x0), int(x0 + 90 * k), int(24 * k)): d.line([(xx, cy), (min(xx + 14 * k, x0 + 90 * k), cy)], fill=tuple(col), width=int(5 * k))
    d.text((x0 + 120 * k, cy), t, font=f_k if sym else fnt('r', 26 * k), fill=INK if sym else GREY, anchor='lm', stroke_width=int(7 * k), stroke_fill=WHITE); y += 52 * k
yy = 70 * k; xi = W - 70 * k
for kind, t in INFO:   # the information block, top right on the empty hills, right-aligned to the edge
    if kind == 'h': d.text((xi, yy), t, font=fnt('b', 30 * k), fill=RED, anchor='rm', stroke_width=int(7 * k), stroke_fill=WHITE); yy += 58 * k
    else: d.text((xi, yy), t, font=fnt('r', 28 * k), fill=INK, anchor='rm', stroke_width=int(7 * k), stroke_fill=WHITE); yy += (42 if t else 22) * k
d.text((W - 60 * k, H - 40 * k), SRC, font=fnt('r', 22 * k), fill=GREY, anchor='rm', stroke_width=int(6 * k), stroke_fill=WHITE)
im.resize((3840, 2160), Image.LANCZOS).save(OUT, optimize=True); print('written', OUT, '| frame px', W, H)
