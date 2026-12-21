"""Exercise 2.2 · planning principles of each alternative as SITE DIAGRAMS (owner, 21 Dec 2026: the tutors found the
pictogram sheets of group_icons.py "too AI-looking"). Each principle is drawn on the real planning area, in the same frame:
Churriana's edge on top, the air base and its runway to the east, the river park to the west, the buffer along the fence.
One move per diagram, in the colour of its land use on the maps; everything else stays thin and grey.

Geometry: the planning area, the zones of Alternative 1, the river park and the runway from the land-use tool's export
(alt_landuse.py → zones_alt1.json, EPSG:25830); Churriana's street ends and the boulevard from alt_landuse.py; the
aeronautical height limit from data/ex21 (RD 118/2019 surfaces, our approximation). Shapes for Alternatives 2–4 that are
not in the export (central park, farm school, plaza…) are placed from the alternatives' written programme: schematic.

usage: python3 tools/ex22_pages/principle_diagrams.py <zones_alt1.json> <out dir> <font dir with IBMPlexSans-*.ttf>
writes principles_<n>_<group>.html; render with: node tools/ex22_pages/group_icons_render.js <out dir> principles_
Not part of the site or of the tests."""
import json, os, sys, html
import numpy as np
from PIL import Image
from shapely.geometry import shape, box, LineString, Point, Polygon
from shapely.ops import unary_union
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt

ZJ, OUT, FONTS = sys.argv[1:4]
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
os.makedirs(OUT, exist_ok=True)

# palette (js/palette.js)
RED, CREAM, LIGHTBLUE, CHART, KHAKI, OLIVE, OXBLOOD, BURG, INK = '#992B2A', '#E5E3DA', '#A9C0CB', '#BFB065', '#A49250', '#53461C', '#5A1D22', '#74362D', '#29100C'
PAPER, INK3, REDTINT, BLUEDEEP, BLUEMID, BLUEPALE, KHAKIPALE, STONE = '#F6F5F0', '#6F625B', '#E6CBC3', '#4F6E80', '#7F9DAE', '#C9D8DF', '#D6CDA6', '#D3CFC2'
USE = {'housing': LIGHTBLUE, 'mixed': RED, 'civic': BLUEDEEP, 'square': OXBLOOD, 'work': BURG, 'park': KHAKI, 'agri': CHART, 'river': OLIVE}

# ---------------------------------------------------------------- the site's own frame: u along Churriana's edge, v into the site
NW, NE = np.array([441488.0, 4110347.0]), np.array([443222.17, 4110735.96])
eu = (NE - NW) / np.linalg.norm(NE - NW); ev = np.array([eu[1], -eu[0]])
def to_uv(g):
    from shapely import transform
    return transform(g, lambda c: np.c_[(c - NW) @ eu, (c - NW) @ ev])
xy_uv = lambda x, y: tuple(((np.array([x, y]) - NW) @ eu, (np.array([x, y]) - NW) @ ev))

Z = json.load(open(ZJ))
P = to_uv(shape(Z['planning_area'])).buffer(0)
ZN = {k: to_uv(shape(g)).buffer(0) for k, g in Z['zones'].items()}
OUTS = {k: to_uv(shape(g)).buffer(0) for k, g in Z['outside'].items()}
RWY = to_uv(shape(Z['runway']))
RIVER = ZN['river']; BUFFER = ZN['buffer'].intersection(P)
DEV = P.difference(RIVER).difference(BUFFER).buffer(0)
ENDS_XY = {441594: 4110395, 441800: 4110428, 441971: 4110481, 442111: 4110508, 442314: 4110555, 442473: 4110588,
           442590: 4110614, 442729: 4110646, 442848: 4110667, 442970: 4110694}
ENDS_U = [xy_uv(x, y)[0] for x, y in ENDS_XY.items()]
SPINE_U = xy_uv(442314, 4110555)[0]
BOULEVARD = 520
pts = np.array(P.exterior.coords)
NEC = pts[np.argmax(pts[:, 0])]; STIP = pts[np.argmax(pts[:, 1])]          # north-east corner, south tip (the new base boundary)
FENCE = LineString([NEC, STIP])

# the aeronautical height limit below 30 m over the site (approximation of RD 118/2019, data/ex21)
e = json.load(open(os.path.join(ROOT, 'data/ex21/easements.json'))); EX0, EY0, EX1, EY1 = e['extent']
ah = np.asarray(Image.open(os.path.join(ROOT, 'data/ex21/allowed_height.png')).convert('RGBA'))
UU, VV = np.meshgrid(np.arange(-200, 2000, 10.0), np.arange(-100, 2000, 10.0))
XX = NW[0] + UU * eu[0] + VV * ev[0]; YY = NW[1] + UU * eu[1] + VV * ev[1]
ci = ((XX - EX0) / (EX1 - EX0) * ah.shape[1]).astype(int).clip(0, ah.shape[1] - 1)
ri = ((EY1 - YY) / (EY1 - EY0) * ah.shape[0]).astype(int).clip(0, ah.shape[0] - 1)
px_ = ah[ri, ci]
LOW = ((px_[..., 3] > 0) & ~((px_[..., 0] == 201) & (px_[..., 1] == 139))).astype(float)     # 'above', 0-15, 15-30 m
cs = plt.contour(UU, VV, LOW, levels=[0.5])
LOWPOLY = unary_union([Polygon(p).buffer(0) for p in cs.allsegs[0] if len(p) > 3]).intersection(P).buffer(0)
plt.close('all')

# ---------------------------------------------------------------- SVG
U0, U1, V0, V1 = -950, 2750, -380, 1960                                     # window in the site frame (m)
W = 470; S = W / (U1 - U0); H = round((V1 - V0) * S)
def p(u, v): return '%.1f,%.1f' % ((u - U0) * S, (v - V0) * S)
def path(g):
    out = []
    for poly in getattr(g, 'geoms', [g]):
        if poly.is_empty: continue
        if poly.geom_type == 'Polygon':
            for ring in [poly.exterior] + list(poly.interiors):
                out.append('M' + ' L'.join(p(*c) for c in ring.coords) + 'Z')
        elif poly.geom_type in ('LineString', 'LinearRing'):
            out.append('M' + ' L'.join(p(*c) for c in poly.coords))
        elif poly.geom_type == 'GeometryCollection':
            out.append(path(poly))
    return ' '.join(out)
def shp(g, fill='none', stroke='none', sw=0, extra=''):
    return '<path d="%s" fill="%s" stroke="%s" stroke-width="%s" fill-rule="evenodd" %s/>' % (path(g), fill, stroke, sw, extra)
def ln(pts_, stroke=INK, sw=1, extra=''):
    return '<polyline points="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round" %s/>' % (
        ' '.join(p(*q) for q in pts_), stroke, sw, extra)
def txt(u, v, s, size=9, fill=INK3, anchor='middle', weight=400, ls=1.2, rot=None, italic=False):
    tr = ' transform="rotate(%s %s)"' % (rot, p(u, v).replace(',', ' ')) if rot is not None else ''
    x, y = p(u, v).split(',')
    return '<text x="%s" y="%s" font-size="%s" fill="%s" text-anchor="%s" font-weight="%s" letter-spacing="%s"%s%s>%s</text>' % (
        x, y, size, fill, anchor, weight, ls, ' font-style="italic"' if italic else '', tr, html.escape(s))
def arrow(a, b, col, sw=1.6, head=7):
    (x0, y0), (x1, y1) = [tuple(map(float, p(*q).split(','))) for q in (a, b)]
    d = np.array([x1 - x0, y1 - y0]); d /= np.linalg.norm(d); n = np.array([-d[1], d[0]])
    h1 = np.array([x1, y1]) - head * d + head * .45 * n; h2 = np.array([x1, y1]) - head * d - head * .45 * n
    return ('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%s"/>' % (x0, y0, *(np.array([x1, y1]) - head * .6 * d), col, sw) +
            '<path d="M%.1f,%.1f L%.1f,%.1f L%.1f,%.1f Z" fill="%s"/>' % (x1, y1, *h1, *h2, col))
def dot(u, v, r=3.2, fill=INK, stroke='none'):
    x, y = p(u, v).split(','); return '<circle cx="%s" cy="%s" r="%s" fill="%s" stroke="%s" stroke-width="1.2"/>' % (x, y, r, fill, stroke)

HID = iter(range(10 ** 6))
def hatch(g, col, step=5, ang=45, sw=1, op=1):
    i = next(HID)
    return ('<defs><pattern id="h%d" patternUnits="userSpaceOnUse" width="%s" height="%s" patternTransform="rotate(%s)">'
            '<line x1="0" y1="0" x2="0" y2="%s" stroke="%s" stroke-width="%s" opacity="%s"/></pattern></defs>' % (i, step, step, ang, step, col, sw, op) +
            shp(g, 'url(#h%d)' % i))

BASE_POLY = Polygon([tuple(NEC), (NEC[0] + 60, V0), (U1, V0), (U1, V1), (STIP[0] + 40, V1), tuple(STIP)])
CHURR = box(U0, V0, NEC[0] + 30, -16)
def context(show_buffer=True):
    s = [shp(CHURR, CREAM)]
    for u in ENDS_U:                                                         # Churriana's street ends at the edge
        s.append(ln([(u, -16), (u - 60, V0)], '#CFC9BB', 1))
    for v in (-120, -250):
        s.append(ln([(U0, v + 40), (NEC[0], v)], '#CFC9BB', 1))
    s.append(shp(BASE_POLY, '#ECEAE3'))
    s.append(ln(list(RWY.coords), '#B9B2A6', 6))
    s.append(ln(list(RWY.coords), '#ECEAE3', 1, 'stroke-dasharray="6 6"'))
    s.append(shp(RIVER.union(OUTS.get('river', Polygon())), '#E3E6DA'))
    if show_buffer: s.append(hatch(BUFFER, '#B9B2A6', 5, 45, .8))
    s.append(shp(P, 'none', INK, 1.2))
    s.append(ln([tuple(NEC), tuple(STIP)], INK, 1.2, 'stroke-dasharray="1 3"'))   # the fence on the new boundary
    s.append(txt(-420, -230, 'CHURRIANA DE LA VEGA', 8.5, INK3, ls=1.6))
    s.append(txt(-700, 780, 'LAS GABIAS', 8.5, INK3, ls=1.6))
    s.append(txt(2330, 1180, 'AIR BASE', 8.5, INK3, ls=1.6))
    s.append(txt(2200, -260, 'ARMILLA ↗', 8.5, INK3, ls=1.6))
    s.append(txt(720, 1900, 'ALHENDÍN ↓', 8.5, INK3, ls=1.6))
    return ''.join(s)
def train(col=INK3, sw=1.4):
    return ln([(U0, -26), (0, -14), (NEC[0] - 60, -14), (NEC[0] + 300, -200), (U1, -330)], col, sw, 'stroke-dasharray="7 3"')
def scale():
    return ln([(2150, 1860), (2650, 1860)], INK, 1.2) + txt(2400, 1840, '500 m', 7.5, INK, ls=.4)

dev_band = lambda v0, v1, u0=-500, u1=2600: DEV.intersection(box(u0, v0, u1, v1)).buffer(0)
CORE_R = Point(905, 640)
def walk_circle(c, r, col):
    x, y = p(*c).split(','); return '<circle cx="%s" cy="%s" r="%.1f" fill="none" stroke="%s" stroke-width="1.2" stroke-dasharray="3 3"/>' % (x, y, r * S, col)
def grid(region, col='#FFFFFF', sw=1.2, cross=(220, 360, 520, 665, 810, 955, 1100, 1245, 1390, 1535, 1680)):
    s = []
    for u in ENDS_U:
        g = LineString([(u, -10), (u + 40, 2000)]).intersection(region)
        if not g.is_empty: s.append(shp(g, 'none', col, sw))
    for v in cross:
        g = LineString([(-500, v), (2600, v)]).intersection(region)
        if not g.is_empty: s.append(shp(g, 'none', col, sw))
    return ''.join(s)
def blocks(region, size=70, gap=26, col=LIGHTBLUE, court=True, stroke=None):
    s = []
    for u in np.arange(-100, 2000, size + gap):
        for v in np.arange(10, 1900, size + gap):
            b = box(u, v, u + size, v + size)
            if region.contains(b.centroid) and b.intersection(region).area > .6 * b.area:
                g = b.intersection(region)
                if court: g = g.difference(box(u + size * .3, v + size * .3, u + size * .7, v + size * .7))
                s.append(shp(g, col, stroke or 'none', .6))
    return ''.join(s)

# ---------------------------------------------------------------- the four alternatives
civic1 = ZN['civic'].union(ZN['square']).intersection(P).buffer(1).buffer(-1).union(OUTS.get('civic', Polygon()))
cen1 = civic1.centroid
d_rwy = cen1.distance(RWY)
TOWNS = {'Churriana': (300, -300), 'Las Gabias': (-850, 620), 'Alhendín': (520, 1950), 'Armilla': (2050, -360), 'Ogíjares': (2700, 1500)}
CENTRAL_PARK = DEV.intersection(box(SPINE_U - 120, 380, SPINE_U + 150, 940)).buffer(0)
SQUARE2 = box(SPINE_U - 45, 300, SPINE_U + 55, 375)
WORK_STRIP = P.intersection(BUFFER.buffer(95)).difference(BUFFER).difference(RIVER).buffer(0)
FARM = dev_band(BOULEVARD + 15, 2000)
HUB = DEV.intersection(box(1180, 20, 2000, 470)).buffer(0)
SCHOOL3 = DEV.intersection(box(350, 170, 640, 470)).buffer(0)
HOMES3 = dev_band(135, BOULEVARD - 15).difference(SCHOOL3.buffer(20)).difference(HUB.buffer(20)).buffer(0)
FRONT = ZN['mixed'].intersection(P)
SQUARE3 = box(700, 140, 800, 215)
BUSINESS = ZN['work'].intersection(P).union(HUB).buffer(0)
RESERVE4 = DEV.intersection(box(380, 330, 600, 520)).buffer(0)
PLAZA4 = box(250, 135, 360, 215)
HOUSING4 = DEV.difference(BUSINESS.buffer(15)).difference(RESERVE4.buffer(15)).difference(box(-500, -20, 2600, 230)).buffer(0)

def alt1(i):
    s = [context()]
    if i == 0:
        s.append(shp(civic1, BLUEDEEP))
        for nm, (u, v) in TOWNS.items():
            s.append(arrow((cen1.x + (u - cen1.x) * .55, cen1.y + (v - cen1.y) * .55), (cen1.x + (u - cen1.x) * .12, cen1.y + (v - cen1.y) * .12), RED, 1.3))
    if i == 1:
        s += [shp(civic1, BLUEDEEP), shp(ZN['work'].intersection(P), '#C9B8B3')]
        q = RWY.interpolate(RWY.project(cen1)); s.append(arrow((cen1.x, cen1.y), (q.x, q.y), RED, 1.2))
        s.append(txt((cen1.x + q.x) / 2, (cen1.y + q.y) / 2 + 95, '≈ %.1f km to the runway' % (d_rwy / 1000), 8.5, RED, weight=600, ls=.3))
    if i == 2: s += [shp(ZN['housing'], LIGHTBLUE), grid(ZN['housing'])]
    if i == 3: s += [shp(ZN['work'].intersection(P), BURG), hatch(BUFFER, BURG, 5, 45, .8)]
    if i == 4:
        s.append(train(RED, 1.6))
        for u in ENDS_U: s.append(ln([(u, -16), (u + 14, 520)], RED, 1.3))
        s.append(ln([(-850, 640), (-60, 560), (SPINE_U, BOULEVARD), (NEC[0] - 200, BOULEVARD + 30)], RED, 1.6, 'stroke-dasharray="4 3"'))
        s.append(ln([(400, 1100), (520, 1950)], RED, 1.6, 'stroke-dasharray="4 3"'))
    if i == 5:
        s += [shp(RIVER.union(OUTS.get('river', Polygon())), KHAKI), shp(ZN['park'], KHAKI)]
    return ''.join(s)

def alt2(i):
    s = [context()]
    if i == 0: s += [shp(DEV.difference(CENTRAL_PARK).difference(WORK_STRIP), LIGHTBLUE), grid(DEV.difference(CENTRAL_PARK))]
    if i == 1:
        s += [shp(CENTRAL_PARK, KHAKIPALE), walk_circle((CENTRAL_PARK.centroid.x, CENTRAL_PARK.centroid.y), 500, RED)]
        for (du, dv) in ((-190, -150), (210, -60), (-200, 230), (230, 330), (20, 420)):
            s.append(dot(CENTRAL_PARK.centroid.x + du, CENTRAL_PARK.centroid.y + dv, 5, BLUEDEEP))
        s.append(txt(CENTRAL_PARK.centroid.x, CENTRAL_PARK.centroid.y + 560, 'r = 500 m', 8, RED, weight=600, ls=.3))
    if i == 2: s += [shp(CENTRAL_PARK, KHAKI), ln([(SPINE_U, -10), (SPINE_U + 60, 1400)], KHAKI, 3)]
    if i == 3:
        s += [shp(DEV, '#EEF2F4'), grid(DEV, '#B9C6CE', 1)]
        for u in ENDS_U[:-1]:
            g = LineString([(u + 70, 0), (u + 110, 1800)]).intersection(DEV)
            if not g.is_empty: s.append(shp(g, 'none', RED, 1.6, 'stroke-dasharray="2 3"'))
    if i == 4: s += [shp(DEV.difference(WORK_STRIP), '#EEF2F4'), shp(WORK_STRIP, BURG)]
    if i == 5: s += [shp(CENTRAL_PARK, KHAKIPALE), shp(SQUARE2, OXBLOOD)]
    return ''.join(s)

def alt3(i):
    s = [context()]
    if i == 0: s += [shp(FARM, '#EFEBD3'), hatch(FARM, CHART, 6, 75, 2.2)]
    if i == 1:
        s += [shp(FARM, '#EFEBD3')]
        for v in (700, 950, 1200, 1450):
            g = LineString([(-300, v - 60), (2000, v + 60)]).intersection(FARM.buffer(1))
            if not g.is_empty: s.append(shp(g, 'none', BLUEDEEP, 1.6, 'stroke-dasharray="5 3"'))
        s.append(txt(-260, 1120, 'acequias', 8, BLUEDEEP, 'end', 600, .3, italic=True))
        s.append(txt(-260, 1235, '(to be checked)', 7.5, BLUEDEEP, 'end', 400, .3))
    if i == 2:
        s += [train(RED, 1.8), shp(HUB, BURG), hatch(FARM, CHART, 6, 75, 1.4, .6)]
        s.append(arrow((900, 1200), (1300, 520), BURG, 1.4))
    if i == 3: s += [shp(SCHOOL3, BLUEDEEP), hatch(FARM.intersection(box(200, 520, 800, 900)), CHART, 6, 75, 2)]
    if i == 4: s += [shp(HOMES3, LIGHTBLUE), hatch(FARM, CHART, 6, 75, 1.4, .6), grid(HOMES3)]
    if i == 5: s += [shp(FRONT, RED), shp(SQUARE3, OXBLOOD)]
    return ''.join(s)

def alt4(i):
    s = [context()]
    if i == 0: s += [train(RED, 1.8), blocks(HOUSING4, 70, 24, LIGHTBLUE)]
    if i == 1:
        for v0 in (10, 125):
            s.append(blocks(DEV.intersection(box(-200, v0, 2000, v0 + 85)), 80, 18, RED, False))
    if i == 2: s += [train(RED, 1.8), shp(BUSINESS, BURG)]
    if i == 3:
        s.append(blocks(HOUSING4.difference(LOWPOLY), 70, 24, BLUEDEEP))
        s.append(blocks(HOUSING4.intersection(LOWPOLY), 70, 24, BLUEPALE))
        s.append(shp(LOWPOLY, 'none', RED, 1.2, 'stroke-dasharray="3 3"'))
        c = LOWPOLY.representative_point()
        s.append(txt(c.x, c.y, 'limit < 30 m', 8, RED, weight=600, ls=.3))
    if i == 4: s += [blocks(HOUSING4, 70, 24, '#E1E6E9'), shp(RESERVE4, BLUEDEEP)]
    if i == 5: s += [blocks(DEV.intersection(box(-200, 10, 2000, 210)), 80, 18, '#E6CBC3', False), shp(PLAZA4, OXBLOOD)]
    return ''.join(s)

GROUPS = [
    ('1_municipalities', 'Alternative 1 · Municipalities', 'A shared civic centre for the five towns', alt1, [
        ('Share what no town can build alone', 'The five municipalities pool land and money for a school, a health centre, culture and sport.'),
        ('Public buildings far from the runway', 'The civic centre stands by the river and Las Gabias; offices and the buffer face the base.'),
        ('Affordable homes for young families', 'Mainly affordable homes; the protected-housing quota of Andalusian law to be checked.'),
        ('Local jobs and municipal services', 'Offices, workshops, a depot, a recycling point and a fire station in the north-east corner, against the buffer.'),
        ('Link the five towns', "The metro along the edge, Churriana's streets continued into the site, paths to Las Gabias and Alhendín."),
        ('Green for all five towns', 'A river park, a green link from Churriana to the river and two neighbourhood parks.')]),
    ('2_residents', 'Alternative 2 · Residents', 'Homes and a central park for the people of the five towns', alt2, [
        ('Homes people can afford', 'Rented and cooperative homes of 4–5 floors round shared gardens, near their families.'),
        ('Everyday services within a short walk', 'School, health centre, community centre and sports round the park, within 500 m.'),
        ('A big park at the heart', 'A central park on the green link: lawns, a grove, play areas.'),
        ('Streets for people', "Car-free lanes between Churriana's streets: a block can be crossed on foot about every 150 m."),
        ('Work close to home', 'Small workshops and business units along the buffer, between the homes and the base.'),
        ('A place to meet', 'A neighbourhood square with market days and cafés at the entrance to the park.')]),
    ('3_farmers', 'Alternative 3 · Farmers', 'The Vega comes back: farmland, food and a farming quarter', alt3, [
        ('Give the land back to farming', 'All of the site south of the boulevard becomes irrigated fields and orchards again.'),
        ('Water from the acequias', 'Fields watered from the irrigation channels round the site (to be checked).'),
        ('From field to market by train', 'Cooperative, packing house, cold store and market hall by the train line.'),
        ('Learn farming here', 'A farm school with test fields and greenhouses, with a health and a community centre.'),
        ('Live next to the fields', 'Two-floor homes with gardens for farming families, between Churriana and the fields.'),
        ('Sell local', "A weekly farmers' market on the market square; shops for local produce along Churriana."),]),
    ('4_investors', 'Alternative 4 · Investors', 'A new town quarter by the train: flats, offices and shops', alt4, [
        ('A dense quarter by the train', 'Courtyard blocks of 6–7 floors with flats for sale and rent near the train.'),
        ('A shopping street facing Churriana', 'Two rows of blocks: shops, cafés and offices below, flats above.'),
        ('Offices where the access is', 'A business park of offices, showrooms and light industry by the train line.'),
        ('As much floor area as the rules allow', 'Taller blocks where the flight limit allows; lower ones under the limit of 30 m (our approximation, to be checked).'),
        ('Public land as the law requires', 'A school and a health centre on the land the planning law reserves (shares to be checked).'),
        ('A central plaza', 'A plaza at the head of the shopping street.')]),
]

FONT_CSS = ''.join("@font-face{font-family:Plex;src:url('file://%s') format('truetype');font-weight:%d}" % (os.path.join(FONTS, f), w)
                   for f, w in (('IBMPlexSans-Regular.ttf', 400), ('IBMPlexSans-Medium.ttf', 500), ('IBMPlexSans-SemiBold.ttf', 600)))
CSS = FONT_CSS + """
*{margin:0;padding:0;box-sizing:border-box}
body{width:1600px;height:1000px;background:#FFFFFF;font-family:Plex,sans-serif;color:%s;padding:46px 60px 0}
.head{display:flex;align-items:baseline;gap:22px;border-bottom:1.5px solid %s;padding-bottom:12px}
.k{font-size:15px;font-weight:600;letter-spacing:2.2px;color:%s;text-transform:uppercase}
h1{font-size:30px;font-weight:600;letter-spacing:-.2px}
.sub{font-size:16px;color:%s;margin-left:auto}
.grid{display:grid;grid-template-columns:repeat(3,470px);column-gap:35px;row-gap:22px;margin-top:22px}
.cell svg{display:block;width:470px;height:%dpx;font-family:Plex,sans-serif}
.cap{display:grid;grid-template-columns:34px 1fr;margin-top:8px}
.n{font-size:13px;font-weight:600;color:%s;padding-top:2px}
.t{font-size:16px;font-weight:600}
.l{font-size:12.5px;color:%s;line-height:1.35;margin-top:2px}
.foot{position:absolute;left:60px;right:60px;bottom:22px;font-size:11px;color:%s;display:flex;gap:26px;align-items:center}
.sw{display:inline-block;width:18px;height:10px;vertical-align:-1px;margin-right:6px}
""" % (INK, INK, RED, INK3, H, RED, INK3, INK3)

for gkey, title, sub, fn, items in GROUPS:
    cells = []
    for i, (t, l) in enumerate(items):
        svg = '<svg viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg">%s%s</svg>' % (W, H, fn(i), scale())
        cells.append('<div class="cell">%s<div class="cap"><div class="n">%02d</div><div><div class="t">%s</div><div class="l">%s</div></div></div></div>'
                     % (svg, i + 1, html.escape(t), html.escape(l)))
    foot = ('<span><span class="sw" style="border:1.2px solid %s"></span>planning area</span>'
            '<span><span class="sw" style="background:repeating-linear-gradient(45deg,#B9B2A6 0 1px,#fff 1px 4px)"></span>buffer to the base (every alternative)</span>'
            '<span><span class="sw" style="background:#ECEAE3"></span>air base · runway</span>'
            '<span><span class="sw" style="border-top:1.6px dashed %s;height:0"></span>metro L1 (southern extension)</span>'
            '<span style="margin-left:auto">Planning hypothesis — schematic diagrams, not a design. Shapes of Alt. 2–4 placed from the written programme.</span>') % (INK, INK3)
    doc = ('<!doctype html><html><head><meta charset="utf-8"><style>%s</style></head><body>'
           '<div class="head"><div class="k">%s</div><h1>Planning principles</h1><div class="sub">%s</div></div>'
           '<div class="grid">%s</div><div class="foot">%s</div></body></html>') % (CSS, html.escape(title), html.escape(sub), ''.join(cells), foot)
    open(os.path.join(OUT, 'principles_%s.html' % gkey), 'w', encoding='utf-8').write(doc)
    print(gkey)
print('civic centre to runway %.0f m; height limit < 30 m over %.2f km2 of the site' % (d_rwy, LOWPOLY.area / 1e6))
