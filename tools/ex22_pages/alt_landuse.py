"""Exercise 2.2 · programmatic land-use diagram of one planning ALTERNATIVE on the owner's planning area
(the base land west of the new boundary; owner's map, Dec 2026). One script and one colour key for every
alternative, so the alternatives can be compared on the same base, frame and boundaries.

What it draws (a diagram, not a design): street axes continuing Churriana's grid, land-use blocks as flat
colour, the river park, the buffer to the base, foot + cycle links, and the aeronautical height limit
(RD 118/2019 surfaces, approximated in data/ex21/allowed_height.png). Every share is a PLANNING HYPOTHESIS.

usage: python3 alt_landuse.py <alternative> <scheme geojson.json> <A1F.json> <flat 1:2500 jpg> <out dir>
  alternative: municipalities      env FONT_DIR (IBM Plex Sans ttf folder)
Not part of the site or of the tests."""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps
from scipy import ndimage
from shapely.geometry import shape, LineString, Point, Polygon, MultiPolygon, box
from shapely.ops import unary_union, linemerge
from shapely import contains_xy
from pyproj import Transformer

ALT, SCHEME, A1F, FLAT, OUT = sys.argv[1:6]
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
os.makedirs(OUT, exist_ok=True)
Image.MAX_IMAGE_PIXELS = None
FD = os.environ.get('FONT_DIR', '')
def F(sz, w='r'):
    nm = {'r': 'IBMPlexSans-Regular.ttf', 'm': 'IBMPlexSans-Medium.ttf', 'b': 'IBMPlexSans-SemiBold.ttf', 'B': 'IBMPlexSans-Bold.ttf'}[w]
    for n in (nm, 'IBMPlexSans-SemiBold.ttf', 'IBMPlexSans-Regular.ttf'):
        p = os.path.join(FD, n)
        if os.path.exists(p): return ImageFont.truetype(p, int(sz))
    return ImageFont.load_default()

# ---------------------------------------------------------------- one colour key for every alternative
KEY = {  # id: (label, fill rgb)
    'housing':  ('Housing (incl. affordable homes)', (242, 214, 128)),
    'mixed':    ('Mixed use: shops on the ground floor, homes above', (214, 118, 102)),
    'civic':    ('Shared public facilities: education, health, culture, sport', (154, 128, 190)),
    'square':   ('Civic square', (233, 222, 200)),
    'work':     ('Employment, offices + municipal services', (120, 160, 188)),
    'agri':     ('Agriculture + food production', (196, 205, 140)),
    'park':     ('Parks + green spaces', (156, 190, 120)),
    'river':    ('Linear river park (common to all alternatives)', (120, 168, 104)),
    'buffer':   ('Buffer to the base: open, noise-tolerant uses', None),   # hatched
}
RED, INK, INK2, BLUE = (153, 43, 42), (41, 16, 12), (95, 85, 80), (37, 99, 214)
ROAD, PATH = (70, 66, 64), (60, 120, 60)

ALTS = {
    'municipalities': dict(
        title='ALTERNATIVE 1 · MUNICIPALITIES',
        sub='A shared civic centre for the five towns',
        idea=['The five municipalities pool land and money for what none of them',
              'can build alone: a new school, a health centre, culture and sport.',
              'Homes and services sit farthest from the runway; offices and',
              'municipal services take the north-east corner and the buffer strip.'],
        core=(441930, 4109930), core_r=470, work_d=340, mixed_v=80, parks=2,
        # employment north of the boulevard: one piece, the outline the owner drew in Map Studio (Dec 2026)
        owner_work=[(443061.3, 4110699.2), (442860.2, 4110650.7), (442906.9, 4110442.4), (442910.4, 4110429.8), (442793.7, 4110404.7),
                    (442849.4, 4110133.4), (443009.2, 4110171.2), (443034.4, 4110383.1), (443014.6, 4110456.7), (443041.6, 4110483.7)],
        programme=[('civic', 'New school', 'on the vacant plot in Las Gabias by the river park: it frees land in the centre for more public uses'),
                   ('civic', 'Shared civic centre', 'health centre, library + culture hall, indoor sports hall + pool, vocational training, youth + senior centres'),
                   ('work', 'Employment strip', 'small offices + workshops, municipal depot, recycling point, fire + emergency station'),
                   ('housing', 'Housing', 'mainly affordable homes for young couples and families; the protected-housing quota of Andalusian law to be checked'),
                   ('mixed', 'Mixed-use front', 'shops and cafés on the ground floor, homes above, facing Churriana'),
                   ('buffer', 'Buffer', 'open sports fields, solar panels, allotments: no homes, no schools'),
                   ('park', 'Parks', 'river park along the owner’s line (mostly between the fence and the river), a green link from Churriana to the river, two neighbourhood parks')]),
}
A = ALTS[ALT]

# ---------------------------------------------------------------- geometry
g = json.load(open(SCHEME)); P = shape(g['west']).buffer(0); EAST = shape(g['east']); BND = shape(g['boundary'])
BASE = unary_union([P, EAST]).buffer(0.5).buffer(-0.5)
NW, NE = np.array([441488.0, 4110347.0]), np.array([443222.17, 4110735.96])   # north edge (fence road) ends
eu = (NE - NW) / np.linalg.norm(NE - NW); ev = np.array([eu[1], -eu[0]])        # along the edge / into the site
uv = lambda q: ((np.array(q) - NW) @ eu, (np.array(q) - NW) @ ev)
xy = lambda u, v: tuple(NW + u * eu + v * ev)
north_edge = LineString([NW, NE])
edge = P.exterior
river_edge = edge.difference(north_edge.buffer(12)).difference(BND.buffer(12))
river_edge = max(getattr(river_edge, 'geoms', [river_edge]), key=lambda l: l.length)

BUF_W = 135
# linear river park (common to all alternatives): the boundary the owner drew in Map Studio (Dec 2026), from the
# river to just inside the fence, smoothed into an organic edge. Most of it lies between the fence and the river.
OWNER_PARK = [(441459.2, 4110336.4), (441464.6, 4110230.4), (441489.7, 4110142.4), (441653.2, 4110038.3), (441735.8, 4109984.4),
    (441802.3, 4109943.1), (441906.4, 4109873.0), (442041.1, 4109761.7), (442314.1, 4109601.8), (442542.2, 4109380.9),
    (442684.1, 4109188.7), (442773.9, 4109037.8), (442815.3, 4109037.8), (442865.5, 4109009.1), (443023.6, 4108919.3),
    (443050.5, 4108874.4), (443029.0, 4108829.5), (442957.1, 4108876.2), (442932.0, 4108903.1), (442862.0, 4108912.1),
    (442842.2, 4108928.3), (442835.0, 4108967.8), (442820.6, 4108987.5), (442748.8, 4108989.3), (442712.9, 4109001.9),
    (442691.3, 4109070.2), (442642.8, 4109111.5), (442599.7, 4109192.3), (442535.1, 4109291.1), (442452.4, 4109364.7),
    (442420.1, 4109393.5), (442344.7, 4109470.7), (442274.6, 4109521.0), (442195.6, 4109592.8), (442093.2, 4109637.7),
    (442037.5, 4109668.3), (441976.5, 4109707.8), (441865.1, 4109810.1), (441710.6, 4109926.9), (441577.7, 4110027.5),
    (441450.2, 4110122.7), (441421.5, 4110214.3), (441416.1, 4110275.3), (441398.1, 4110307.7), (441398.1, 4110340.0)]
OWNER_PARK_N = [(441435.8, 4110650.7), (441437.6, 4110584.3), (441437.6, 4110503.4), (441452.0, 4110415.4), (441450.2, 4110375.9),
    (441416.1, 4110356.2), (441387.4, 4110358.0), (441387.4, 4110379.5), (441389.1, 4110437.0), (441396.3, 4110517.8),
    (441407.1, 4110589.7)]   # riverside strip north of the fence road, drawn by the owner as park too
def chaikin(pts, n=3):
    pts = list(pts)
    for _ in range(n):
        q = []
        for a, b in zip(pts, pts[1:] + pts[:1]):
            q += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]), (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        pts = q
    return pts
river_all = unary_union([Polygon(chaikin(OWNER_PARK)).buffer(0), Polygon(chaikin(OWNER_PARK_N)).buffer(0)]).difference(EAST).buffer(0)
river_park = river_all.intersection(P).buffer(0)                 # counted in the planning area
river_out = river_all.difference(P).buffer(0)                    # between the fence and the river: outside the base
buffer_zone = P.intersection(BND.buffer(BUF_W)).difference(river_park).buffer(0)
dev = P.difference(river_park).difference(buffer_zone).buffer(0)

# streets: continue Churriana's streets (their ends on the fence road, OSM) straight into the site
ENDS = [441594, 441800, 441971, 442111, 442314, 442473, 442590, 442729, 442848, 442970]
ENDS_XY = {441594: 4110395, 441800: 4110428, 441971: 4110481, 442111: 4110508, 442314: 4110555, 442473: 4110588,
           442590: 4110614, 442729: 4110646, 442848: 4110667, 442970: 4110694}
AVENUES = {441971, 442590}               # continue the two tertiary roads
SPINE = 442314                           # this one becomes a green link to the river
LONG = 2600
roads, main_lines, main_roads = [], [], []
for x in ENDS:
    u, _ = uv((x, ENDS_XY[x]))
    ln = LineString([xy(u, -10), xy(u, LONG)])
    if x == SPINE: spine_line = ln; continue
    w = 24 if x in AVENUES else 15
    roads.append(ln.buffer(w / 2, cap_style=2))
    if x in AVENUES: main_lines.append(ln); main_roads.append(roads[-1])
CROSS = [A['mixed_v'], 220, 360, 520, 665, 810, 955, 1100, 1245, 1390, 1535, 1680]
BOULEVARD = 520
for v in CROSS:
    ln = LineString([xy(-400, v), xy(LONG, v)])
    w = 30 if v == BOULEVARD else 14
    roads.append(ln.buffer(w / 2, cap_style=2))
    if v == BOULEVARD: main_lines.append(ln); main_roads.append(roads[-1])
# service road along the inner edge of the buffer: fence road (north) to the Alhendin road (south tip)
def inside_offset(ln, d):
    for side in ('left', 'right'):
        o = ln.parallel_offset(d, side)
        if P.contains(o.interpolate(0.5, normalized=True)): return o
    return ln.parallel_offset(d, 'left')
def ext(ln, k=400):
    c = list(ln.coords); a, b = np.array(c[0]), np.array(c[-1]); t = (b - a) / np.linalg.norm(b - a)
    return LineString([tuple(a - k * t), tuple(b + k * t)])
service = ext(inside_offset(BND, BUF_W + 10))
roads.append(service.buffer(10, cap_style=2)); main_lines.append(service); main_roads.append(roads[-1])
spine = spine_line.buffer(32, cap_style=2)
ROADS = unary_union(roads).intersection(dev.buffer(1)).buffer(0)
blocks_src = dev.difference(ROADS).difference(spine).buffer(0)
blocks = [b for b in getattr(blocks_src, 'geoms', [blocks_src]) if b.area > 300]
sliv = [b for b in blocks if b.area < 2500 or b.buffer(-12).is_empty]
blocks = [b for b in blocks if not (b.area < 2500 or b.buffer(-12).is_empty)]
MAIN = unary_union(main_roads).intersection(dev.buffer(1)).buffer(0)
LAND = dev.difference(MAIN).difference(spine).buffer(0)          # land for the zones: all but main roads + the green link

# ---------------------------------------------------------------- zoning rules (the alternative's programme)
core = Point(A['core'])
OW = Polygon(A['owner_work']).buffer(0) if A.get('owner_work') else None
OWg = OW.intersection(LAND).buffer(0) if OW else Polygon()
cls = {}
for i, b in enumerate(blocks):
    c = b.representative_point(); u, v = uv((c.x, c.y)); dB = BND.distance(c)
    if OW and b.intersection(OW).area > 0.5 * b.area: cls[i] = 'work'
    elif dB < A['work_d'] and not (OW and v < BOULEVARD): cls[i] = 'work'
    elif v < A['mixed_v']: cls[i] = 'mixed'
    elif core.distance(c) < A['core_r']: cls[i] = 'civic'
    else: cls[i] = 'housing'
# civic square: the civic block nearest the core
ci = min((i for i in cls if cls[i] == 'civic'), key=lambda i: blocks[i].distance(core))
cls[ci] = 'square'
# neighbourhood parks: housing blocks nearest the centres of the housing area
H = [i for i in cls if cls[i] == 'housing']
if H:
    hc = unary_union([blocks[i] for i in H])
    parts = sorted(getattr(hc, 'geoms', [hc]), key=lambda p: -p.area)
    seeds = [hc.centroid]
    hb = hc.bounds
    seeds = [Point(hb[0] + (hb[2] - hb[0]) * f, hb[1] + (hb[3] - hb[1]) * f2) for f, f2 in ((0.3, 0.55), (0.72, 0.4))][:A['parks']]
    for s in seeds:
        j = min(H, key=lambda i: blocks[i].centroid.distance(s)); cls[j] = 'park'

# ---------------------------------------------------------------- zones: each use as whole pieces, not blocks (owner, Dec 2026)
# local streets (14-15 m) are taken into the zones on either side; main roads and the green link stay open
parts_ = lambda g: [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and not q.is_empty]
ORDER = ['square', 'park', 'civic', 'mixed', 'work', 'housing']
src = {k: [blocks[i] for i in cls if cls[i] == k] for k in ORDER}
for b in sliv:                                                     # leftover slivers join the nearest block's use
    j = min(cls, key=lambda i: blocks[i].distance(b)); src[cls[j]].append(b)
zone, taken = {}, OWg
for k in ORDER:
    g = unary_union(src[k]).buffer(8.5, join_style=2, mitre_limit=3).intersection(LAND).difference(taken).buffer(0) if src[k] else Polygon()
    if k == 'work': g = unary_union([g, OWg]).buffer(0)
    zone[k] = g; taken = unary_union([taken, g])
def give(piece):                                                   # a loose piece joins the zone it shares most edge with
    best = max(ORDER, key=lambda k: piece.buffer(2).intersection(zone[k]).area if not zone[k].is_empty else 0)
    if piece.buffer(2).intersection(zone[best]).area > 0: zone[best] = unary_union([zone[best], piece]).buffer(0.01).buffer(-0.01)
for q in parts_(LAND.difference(taken).buffer(-0.05).buffer(0.05)):
    if q.area > 5: give(q)
for k in ORDER:                                                    # tiny bits cut off by the owner's outline
    keep, loose = [], []
    for q in parts_(zone[k]): (loose if q.area < 2000 and k not in ('square', 'park') else keep).append(q)
    zone[k] = unary_union(keep) if keep else Polygon()
    for q in loose: give(q)

# ---------------------------------------------------------------- areas (km², share of the planning area)
tot = P.area
SCHOOL = Polygon([(441303, 4110537), (441371, 4110541), (441363, 4110352), (441330, 4110345), (441303, 4110360)])  # PNOA aerial, ±3 m
geo = {k: zone.get(k, Polygon()) for k in KEY}
geo['river'] = river_park; geo['buffer'] = buffer_zone
geo['park'] = unary_union([geo['park'], spine.intersection(dev)])
streets_area = tot - sum(gm.area for gm in geo.values() if not gm.is_empty)
rows = [(k, geo[k].area) for k in ('housing', 'mixed', 'civic', 'square', 'work', 'agri', 'park', 'river', 'buffer') if not geo[k].is_empty and geo[k].area > 1]
rows.append(('streets', streets_area))
for k, a in rows: print('%-8s %6.3f km2 %5.1f %%' % (k, a / 1e6, a / tot * 100))
print('planning area %.3f km2' % (tot / 1e6))

# ---------------------------------------------------------------- sheet (A3 landscape, 300 dpi)
SW, SH = 4961, 3508
sheet = Image.new('RGB', (SW, SH), (255, 255, 255))
MX, MY, MS = 110, 110, 3290                              # map square on the sheet
X0, Y0 = 440980, 4107760; MPP = 3500 / MS; X1, Y1 = X0 + 3500, Y0 + 3500
def tp(q): return ((q[0] - X0) / MPP, (Y1 - q[1]) / MPP)
def rings(gm):
    for p in getattr(gm, 'geoms', [gm]):
        if p.is_empty or p.geom_type != 'Polygon': continue
        yield [tp(q) for q in p.exterior.coords], [[tp(q) for q in h.coords] for h in p.interiors]
def fill(dr, gm, col, outline=None, w=1):
    for ext, holes in rings(gm):
        dr.polygon(ext, fill=col, outline=outline, width=w)
        for h in holes: dr.polygon(h, fill=(255, 255, 255, 0) if len(col) == 4 else None)
# context: the 1:2500 base, grey and light
fx0, fy1, fx1 = 439800, 4112200, 446800
LD = os.path.join(os.path.dirname(FLAT), 'layers_png')       # base_psd_2500.py layers; town names + air base left out
ctx = Image.new('RGBA', (MS, MS), (247, 246, 243, 255))
for nm, a in (('02_Industrial_zone', 0.5), ('03_Parks', 0.6), ('05_Streets', 1), ('06_Buildings_today', 1), ('07_Buildings_by_2040', 1), ('08_Metro', 0.8)):
    im = Image.open(os.path.join(LD, nm + '.png')); s0 = (fx1 - fx0) / im.width
    c = im.crop((round((X0 - fx0) / s0), round((fy1 - Y1) / s0), round((X1 - fx0) / s0), round((fy1 - Y0) / s0))).resize((MS, MS), Image.LANCZOS)
    del im
    rgb = np.asarray(c.convert('RGBA'), float); al = rgb[..., 3:] / 255 * a
    gry = rgb[..., :3].mean(2, keepdims=True)
    if nm.startswith('0') and 'Buildings' in nm: rgb[..., :3] = 112 + gry / 255 * 96   # buildings: the existing situation, clearly drawn
    elif nm != '08_Metro': rgb[..., :3] = 150 + gry / 255 * 100                          # the rest: quiet grey, lifted towards white
    base_ = np.asarray(ctx, float); base_[..., :3] = base_[..., :3] * (1 - al) + rgb[..., :3] * al
    ctx = Image.fromarray(base_.clip(0, 255).astype('uint8'))
M = ctx
dr = ImageDraw.Draw(M, 'RGBA')
# water from the 1:2500 data
d = json.load(open(A1F))
for w in d['water']:
    for r in w['r']:
        L = LineString(r) if len(r) > 1 else None
        if L is None or not L.intersects(box(X0, Y0, X1, Y1)): continue
        pts = [tp(q) for q in r]
        if w['ww'] in ('river', 'canal'): dr.line(pts, fill=(140, 178, 200), width=5)
        elif w['ww'] is None and len(r) > 3 and r[0] == r[-1]: dr.polygon(pts, fill=(176, 202, 216))
        elif w['ww'] in ('stream',): dr.line(pts, fill=(160, 190, 206), width=3)
# the air base that stays (east): quiet grey, red fence, runway axis between its thresholds (RD 118/2019 art. 3)
fill(dr, EAST, (228, 226, 222, 255))
T = Transformer.from_crs(4326, 25830, always_xy=True)
RWY = [T.transform(-3.635537, 37.139086), T.transform(-3.636024, 37.127378)]
# ---- site
SITE = Image.new('RGBA', (MS, MS), (0, 0, 0, 0)); ds = ImageDraw.Draw(SITE, 'RGBA')
fill(ds, P, (250, 249, 246, 255))
# buffer: pale green with diagonal hatch
fill(ds, buffer_zone, (226, 234, 214, 255))
hat = Image.new('L', (MS, MS), 0); dh = ImageDraw.Draw(hat)
for k in range(-MS, MS, 16): dh.line([(k, MS), (k + MS, 0)], fill=255, width=3)
bm = Image.new('L', (MS, MS), 0); fill(ImageDraw.Draw(bm), buffer_zone, 255)
SITE.paste((120, 158, 96, 255), (0, 0), Image.fromarray(np.minimum(np.asarray(hat), np.asarray(bm))))
fill(ds, river_out, KEY['river'][1] + (255,))                     # river park between the fence and the river
for k in ('river', 'park', 'housing', 'mixed', 'civic', 'square', 'work', 'agri'):
    if geo[k].is_empty: continue
    fill(ds, geo[k], KEY[k][1] + (255,))
fill(ds, SCHOOL, KEY['civic'][1] + (255,), (70, 46, 112, 255), 6)
# zone edges: thin white, one outline per piece
for k in ('park', 'housing', 'mixed', 'civic', 'square', 'work'):
    for ext, holes in rings(geo[k]):
        for r in [ext] + holes: ds.line(r + [r[0]], fill=(255, 255, 255, 255), width=4, joint='curve')
M = Image.alpha_composite(M, SITE); dr = ImageDraw.Draw(M, 'RGBA')
for w in d['water']:                                               # the river stays visible through its park
    if w['ww'] not in ('river', 'canal', 'stream'): continue
    for r in w['r']:
        if len(r) > 1 and LineString(r).intersects(river_all.buffer(10)):
            dr.line([tp(q) for q in r], fill=(140, 178, 200), width=5 if w['ww'] != 'stream' else 3, joint='curve')
# aeronautical height limit under 30 m over the site (RD 118/2019 surfaces, approximated): dotted outline
e = json.load(open(os.path.join(ROOT, 'data/ex21/easements.json'))); EX0, EY0, EX1, EY1 = e['extent']
ah = np.asarray(Image.open(os.path.join(ROOT, 'data/ex21/allowed_height.png')).convert('RGBA'))
xs = X0 + (np.arange(MS) + .5) * MPP; ys = Y1 - (np.arange(MS) + .5) * MPP
ci_ = ((xs - EX0) / (EX1 - EX0) * ah.shape[1]).astype(int).clip(0, ah.shape[1] - 1)
ri_ = ((EY1 - ys) / (EY1 - EY0) * ah.shape[0]).astype(int).clip(0, ah.shape[0] - 1)
A30 = ah[ri_][:, ci_]
low = (A30[..., 3] > 0) & ~((A30[..., 0] == 201) & (A30[..., 1] == 139))     # classes 'above', 0-15, 15-30 m
XX, YY = np.meshgrid(xs, ys); inP = contains_xy(P, XX, YY)
low = ndimage.binary_opening(low & inP, iterations=3)
lowA = low.sum() * MPP * MPP
edge_px = low & ~ndimage.binary_erosion(low, iterations=3)
ov = np.zeros((MS, MS, 4), np.uint8); ov[low] = (153, 43, 42, 34)
edge_px = low & ~ndimage.binary_erosion(low, iterations=4); yy, xx = np.nonzero(edge_px)
keep = ((xx + yy) // 14) % 2 == 0
ov[yy[keep], xx[keep]] = (130, 36, 34, 255)
M = Image.alpha_composite(M, Image.fromarray(ov)); dr = ImageDraw.Draw(M, 'RGBA')
print('height limit < 30 m over %.3f km2 of the site' % (lowA / 1e6))
# main roads (dark), the fence road on the north edge, foot + cycle paths (dotted green)
def line(ln, col, w):
    for l in getattr(ln, 'geoms', [ln]):
        if l.length > 0: dr.line([tp(q) for q in l.coords], fill=col, width=w, joint='curve')
for ln in main_lines: line(ln.intersection(dev.buffer(2)), ROAD, 6)
line(north_edge, ROAD, 7)
def dotted(ln, col, r=4, step=20):
    for l in getattr(ln, 'geoms', [ln]):
        for t in np.arange(0, l.length, step * MPP):
            p = l.interpolate(t); x, y = tp((p.x, p.y)); dr.ellipse((x - r, y - r, x + r, y + r), fill=col)
def outside_offset(ln, d):
    for side in ('left', 'right'):
        o = ln.parallel_offset(d, side)
        if not P.buffer(1).contains(o.interpolate(0.5, normalized=True)): return o
rp_line = outside_offset(river_edge, 14)
rp_line = max(getattr(rp_line, 'geoms', [rp_line]), key=lambda l: l.length)
rp_line = LineString(chaikin(list(rp_line.simplify(6).coords), 3)[1:-1]).intersection(river_all.buffer(-3))
dotted(rp_line, PATH)
dotted(spine_line.intersection(P), PATH)
dotted(inside_offset(BND, BUF_W * 0.5).intersection(P), PATH)
# base fence (red) + runway + planning boundary (blue, the owner's convention)
for ext, _ in rings(EAST): dr.line(ext + [ext[0]], fill=RED, width=9, joint='curve')
a, b = tp(RWY[0]), tp(RWY[1]); n = 22
for k in range(n):
    if k % 2: continue
    p0 = (a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n); p1 = (a[0] + (b[0] - a[0]) * (k + 1) / n, a[1] + (b[1] - a[1]) * (k + 1) / n)
    dr.line([p0, p1], fill=(96, 92, 90), width=10)
for ext, _ in rings(P): dr.line(ext + [ext[0]], fill=BLUE, width=8, joint='curve')

# ---------------------------------------------------------------- map labels
def lab(q, txt, sz=34, w='b', col=INK, halo=(255, 255, 255), anchor='mm', sp=4):
    x, y = tp(q) if q[0] > 1e5 else q
    dr.multiline_text((x, y), txt, font=F(sz, w), fill=col, anchor=anchor, align='center', stroke_width=max(3, sz // 7), stroke_fill=halo, spacing=sp)
def towns(q, txt, arrow=None):
    lab(q, txt, 40, 'b', (90, 80, 76), (246, 246, 244))
lab((443650, 4109400), 'ARMILLA\nAIR BASE\n(stays active)', 40, 'b', RED, (232, 230, 226))
lab((RWY[1][0] + 95, RWY[1][1] + 60), 'runway', 26, 'm', (96, 92, 90), (232, 230, 226))
lab((442350, 4111050), 'CHURRIANA DE LA VEGA', 42, 'b', (90, 80, 76), (246, 246, 244))
lab((443900, 4111060), 'ARMILLA', 42, 'b', (90, 80, 76), (246, 246, 244))
lab((441140, 4110150), 'LAS GABIAS', 42, 'b', (90, 80, 76), (246, 246, 244))
lab((442560, 4107930), 'ALHENDÍN  ↓', 42, 'b', (90, 80, 76), (246, 246, 244))
lab((444330, 4108450), 'OGÍJARES  →', 40, 'b', (90, 80, 76), (246, 246, 244))
sc = SCHOOL.centroid; a0, a1 = tp((441205, 4110640)), tp((sc.x - 20, sc.y + 40)); dr.line([a0, a1], fill=(70, 46, 112), width=4); dr.ellipse((a1[0] - 7, a1[1] - 7, a1[0] + 7, a1[1] + 7), fill=(70, 46, 112))
lab((441150, 4110690), 'NEW SCHOOL\nvacant plot today\n≈ %s m²' % format(round(SCHOOL.area, -3), ',.0f'), 28, 'B', (70, 46, 112))
cc = unary_union([geo['civic'], geo['square']]).centroid
lab((cc.x, cc.y + 20), 'SHARED CIVIC CENTRE', 38, 'B', (60, 40, 96))
sq = geo['square'].representative_point(); lab((sq.x, sq.y), 'civic\nsquare', 26, 'b', (60, 40, 96))
wk = (OWg if not OWg.is_empty else geo['work']).representative_point(); lab((wk.x + 8, wk.y), 'EMPLOYMENT\n+ MUNICIPAL\nSERVICES', 26, 'B', (30, 62, 88))
hs = geo['housing']; hp = max(getattr(hs, 'geoms', [hs]), key=lambda p: p.area).representative_point(); lab((hp.x, hp.y), 'HOUSING', 34, 'B', (110, 84, 20))
mp = north_edge.interpolate(0.42, normalized=True); mv = xy(uv((mp.x, mp.y))[0], 38); lab(mv, 'MIXED-USE FRONT', 27, 'B', (120, 40, 30))
rp = river_edge.interpolate(0.52, normalized=True); lab((rp.x - 95, rp.y - 75), 'LINEAR RIVER PARK', 30, 'B', (52, 96, 44))
sp_ = spine_line.interpolate(0.36, normalized=True); lab((sp_.x + 8, sp_.y), 'green\nlink', 26, 'b', (52, 96, 44))
bz = BND.interpolate(0.55, normalized=True); lab((bz.x - 70, bz.y), 'BUFFER', 30, 'B', (60, 96, 50))
ly_, lx_ = ndimage.center_of_mass(low); lab((lx_ - 175, ly_ + 40), 'aircraft height\nlimit < 30 m\n(approach, runway 36)', 24, 'b', (130, 36, 34))
lab((441640, 4110120), 'gate to\nthe river', 24, 'b', (52, 96, 44))
# frame + north + scale on the map
dr.rectangle((0, 0, MS - 1, MS - 1), outline=(60, 60, 60), width=3)
nx, ny = MS - 90, 110
dr.polygon([(nx, ny - 64), (nx - 26, ny + 14), (nx, ny - 4), (nx + 26, ny + 14)], fill=INK); lab((nx, ny + 52), 'N', 36, 'b')
sx, sy = 80, MS - 90
for i in range(5): dr.rectangle((sx + i * 100 / MPP, sy, sx + (i + 1) * 100 / MPP, sy + 18), fill=INK if i % 2 == 0 else (255, 255, 255), outline=INK, width=2)
for v, t_ in ((0, '0'), (250, '250'), (500, '500 m')): dr.text((sx + v / MPP, sy - 12), t_, font=F(26, 'm'), fill=INK, anchor='mb')
sheet.paste(M.convert('RGB'), (MX, MY))

# ---------------------------------------------------------------- side panel
D = ImageDraw.Draw(sheet); px = MX + MS + 110; pw = SW - px - 110; y = MY
D.text((px, y), A['title'], font=F(64, 'B'), fill=RED); y += 92
D.text((px, y), A['sub'], font=F(46, 'm'), fill=INK); y += 78
D.text((px, y), 'Programmatic land-use diagram · Armilla air base, west part', font=F(30), fill=INK2); y += 64
for s in A['idea']: D.text((px, y), s, font=F(30), fill=INK); y += 42
y += 34; D.line((px, y, px + pw, y), fill=(200, 196, 188), width=2); y += 34
D.text((px, y), 'LAND USE', font=F(30, 'b'), fill=INK2); D.text((px + pw - 330, y), 'km²', font=F(30, 'b'), fill=INK2, anchor='ra'); D.text((px + pw, y), 'share', font=F(30, 'b'), fill=INK2, anchor='ra'); y += 56
sw_ = 66
for k, a in rows:
    if k == 'streets':
        D.line((px, y + 22, px + sw_, y + 22), fill=ROAD, width=6); D.line((px, y + 38, px + sw_, y + 38), fill=(255, 255, 255), width=1)
        D.rectangle((px, y + 4, px + sw_, y + 44), outline=(190, 186, 180), width=2)
        name = 'Main roads (local streets are counted inside each zone)'
    elif k == 'buffer':
        D.rectangle((px, y + 4, px + sw_, y + 44), fill=(226, 234, 214), outline=(120, 158, 96), width=2)
        for t_ in range(-44, sw_, 12): D.line((max(px, px + t_), y + 44 - max(0, -t_), min(px + sw_, px + t_ + 40), y + 4 + max(0, t_ + 40 - sw_)), fill=(120, 158, 96), width=3)
        name = KEY[k][0]
    else:
        D.rectangle((px, y + 4, px + sw_, y + 44), fill=KEY[k][1], outline=(255, 255, 255)); name = KEY[k][0]
    D.text((px + sw_ + 26, y + 2), name, font=F(29), fill=INK)
    D.text((px + pw - 330, y + 2), '%.2f' % (a / 1e6), font=F(29, 'm'), fill=INK, anchor='ra')
    D.text((px + pw, y + 2), '%d %%' % round(a / tot * 100), font=F(29, 'm'), fill=INK, anchor='ra'); y += 60
D.line((px, y + 4, px + pw, y + 4), fill=INK, width=2); y += 18
D.text((px, y), 'Planning area (owner’s boundary)', font=F(30, 'b'), fill=INK)
D.text((px + pw - 330, y), '%.2f' % (tot / 1e6), font=F(30, 'b'), fill=INK, anchor='ra'); D.text((px + pw, y), '100 %', font=F(30, 'b'), fill=INK, anchor='ra'); y += 58
D.rectangle((px, y + 4, px + sw_, y + 44), fill=KEY['river'][1], outline=(255, 255, 255))
D.text((px + sw_ + 26, y + 2), '+ River park between the fence and the river (outside the base)', font=F(29), fill=INK)
D.text((px + pw - 330, y + 2), '%.2f' % (river_out.area / 1e6), font=F(29, 'm'), fill=INK, anchor='ra'); D.text((px + pw, y + 2), 'extra', font=F(29, 'm'), fill=INK, anchor='ra'); y += 54
D.rectangle((px, y + 4, px + sw_, y + 44), fill=KEY['civic'][1], outline=(70, 46, 112), width=4)
D.text((px + sw_ + 26, y + 2), '+ New school on a vacant plot in Las Gabias (outside the base)', font=F(29), fill=INK)
D.text((px + pw - 330, y + 2), '%.3f' % (SCHOOL.area / 1e6), font=F(29, 'm'), fill=INK, anchor='ra'); D.text((px + pw, y + 2), 'extra', font=F(29, 'm'), fill=INK, anchor='ra'); y += 54
pub = geo['civic'].area + geo['square'].area + SCHOOL.area
D.text((px, y + 2), 'Public land for the five towns in total (centre + square + school)', font=F(29, 'b'), fill=(70, 46, 112))
D.text((px + pw - 330, y + 2), '%.2f' % (pub / 1e6), font=F(29, 'b'), fill=(70, 46, 112), anchor='ra'); y += 74
# line symbols
for sym, txt in (('bld', 'Buildings: the existing situation (today + planned to 2040)'), ('blue', 'Planning area (open to civil use in this scenario)'), ('red', 'Air base that stays active (fence)'),
                 ('rwy', 'Runway axis between its thresholds (RD 118/2019)'), ('path', 'Foot + cycle links between the towns'),
                 ('low', 'Aircraft height limit under 30 m above ground')):
    yy = y + 24
    if sym == 'bld': [D.rectangle((px + i * 23, yy - 12, px + i * 23 + 17, yy + 12), fill=(200, 198, 192), outline=(152, 148, 142), width=2) for i in range(3)]
    if sym == 'blue': D.line((px, yy, px + sw_, yy), fill=BLUE, width=8)
    if sym == 'red': D.line((px, yy, px + sw_, yy), fill=RED, width=8)
    if sym == 'rwy': [D.line((px + i * 24, yy, px + i * 24 + 14, yy), fill=(96, 92, 90), width=9) for i in range(3)]
    if sym == 'path': [D.ellipse((px + 6 + i * 18 - 5, yy - 5, px + 6 + i * 18 + 5, yy + 5), fill=PATH) for i in range(4)]
    if sym == 'low': [D.line((px + i * 18, yy, px + i * 18 + 9, yy), fill=(110, 40, 36), width=4) for i in range(4)]
    D.text((px + sw_ + 26, y + 2), txt, font=F(29), fill=INK); y += 54
y += 26; D.line((px, y, px + pw, y), fill=(200, 196, 188), width=2); y += 30
D.text((px, y), 'PLANNING HYPOTHESIS — NOT A DESIGN', font=F(30, 'b'), fill=RED); y += 50
notes = ['Shares, positions and street lines are assumptions for discussion,',
         'measured on this diagram. Homes, schools and health are placed',
         'farthest from the runway, but none is cleared yet: Defence safety',
         'zones (a 300 m band in the 1981 BOE — still in force? to confirm),',
         'helicopter noise and the RD 118/2019 height limits must be checked.',
         'Height limit drawn from our approximation of the RD 118/2019',
         'surfaces (data/ex21), not the legal value.',
         '',
         'Common to all alternatives: river park, streets continuing',
         'Churriana’s grid, foot + cycle links between the towns, a buffer to',
         'the base, ecological continuity from the town to the river.',
         '',
         'Each use is drawn as whole zones (gross areas, local streets inside).',
         'River park and north-east employment: outlines drawn by the owner',
         'in Map Studio (Dec 2026); the park edge smoothed along the river.',
         '',
         'Base: own 1:2500 base (OSM contributors, ODbL; IGN, CC BY 4.0).',
         'Planning boundary: owner’s map, ±15 m. School plot: vacant on the',
         'PNOA aerial and in OSM + Catastro (traced ±3 m); ownership + zoning to check.',
         'EPSG:25830.']
for s in notes: D.text((px, y), s, font=F(26), fill=INK2 if s else INK2); y += 38
y += 18; D.line((px, y, px + pw, y), fill=(200, 196, 188), width=2); y += 30
D.text((px, y), 'PROGRAMME (hypothesis)', font=F(30, 'b'), fill=INK2); y += 52
for k, h, t_ in A['programme']:
    if KEY[k][1]: D.rectangle((px, y + 8, px + 26, y + 34), fill=KEY[k][1])
    else: D.rectangle((px, y + 8, px + 26, y + 34), fill=(226, 234, 214), outline=(120, 158, 96), width=2)
    D.text((px + 44, y), h, font=F(28, 'b'), fill=INK); hw = D.textlength(h + '  ', font=F(28, 'b'))
    words = t_.split(); line_, xw, first = '', px + 44 + hw, True
    for wd in words:
        test = (line_ + ' ' + wd).strip()
        if D.textlength(test, font=F(27)) > (px + pw) - xw:
            D.text((xw, y + 1), line_, font=F(27), fill=INK2); y += 38; line_, xw = wd, px + 44
        else: line_ = test
    D.text((xw, y + 1), line_, font=F(27), fill=INK2); y += 50
rw = LineString(RWY); dmin = BND.distance(rw); dcc = unary_union([geo['civic'], geo['square']]).distance(rw)
y += 6; D.text((px, y), 'Runway axis → planning boundary ≈ %d m · → nearest civic block ≈ %d m · height limit < 30 m on %.2f km² of the site' % (round(dmin, -1), round(dcc, -1), lowA / 1e6), font=F(25), fill=INK2); y += 40
print('panel bottom', y, 'of', SH)
os.makedirs(OUT, exist_ok=True)
out = os.path.join(OUT, f'alt1_{ALT}_landuse.png')
sheet.save(out, dpi=(300, 300), optimize=True)
json.dump({'alt': ALT, 'crs': 'EPSG:25830', 'planning_area_km2': round(tot / 1e6, 3),
           'uses_km2': {k: round(a / 1e6, 3) for k, a in rows}, 'height_limit_lt30m_km2': round(lowA / 1e6, 3),
           'river_park_outside_km2': round(river_out.area / 1e6, 3), 'school_km2': round(SCHOOL.area / 1e6, 3),
           'map_frame': [X0, Y0, X1, Y1], 'map_px': [MX, MY, MS]}, open(out.replace('.png', '.json'), 'w'), indent=1)
print('wrote', out)
