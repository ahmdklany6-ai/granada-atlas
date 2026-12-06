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
from shapely.ops import unary_union, linemerge, nearest_points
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
KEY = {  # id: (label, fill rgb) — the masterplan sheet (alt_masterplan.py) reads the same colours
    'housing':  ('Housing (incl. affordable homes)', (169, 192, 203)),
    'mixed':    ('Mixed use: shops on the ground floor, homes above', (153, 43, 42)),
    'civic':    ('Shared public facilities: education, health, culture, sport', (79, 110, 128)),
    'square':   ('Civic square', (90, 29, 34)),
    'work':     ('Employment, offices + municipal services', (116, 54, 45)),
    'agri':     ('Agriculture + food production', (191, 176, 101)),
    'park':     ('Parks + green spaces', (164, 146, 80)),
    'river':    ('Linear river park (common to all alternatives)', (83, 70, 28)),
    'buffer':   ('Buffer to the base: open, noise-tolerant uses', None),   # hatched
}
# the studio palette (owner, 6 Dec 2026: "use our colour palette in the programme"): red, oxblood, burgundy, khaki, chartreuse,
# olive, deep blue, light blue, dark brown, white — the same values as js/palette.js BASE
KEY_HATCH, KEY_STREETS, RIVER_BLUE, NAVY, CIVIC_INK, METRO_C = (164, 146, 80), (255, 255, 255), (79, 110, 128), (41, 16, 12), (90, 29, 34), (153, 43, 42)
RED, INK, INK2, BLUE = (153, 43, 42), (41, 16, 12), (95, 85, 80), (79, 110, 128)
ROAD, PATH = (41, 16, 12), (83, 70, 28)

# zoning rule of each alternative: block → use, from its position (u along the north edge, v into the site), its distance to
# the new base boundary (dB) and to the alternative's core (dc); in_ow: the block lies in the owner's drawn employment outline
def rule_municipalities(u, v, dB, dc, in_ow):
    if in_ow: return 'work'
    if dB < A['work_d'] and not (A.get('owner_work') and v < BOULEVARD): return 'work'
    if v < A['mixed_v']: return 'mixed'
    return 'civic' if dc < A['core_r'] else 'housing'
def rule_residents(u, v, dB, dc, in_ow):        # a central park on the green link, local facilities round it, workshops by the buffer
    if dB < 260: return 'work'
    if v < A['mixed_v']: return 'mixed'
    if dc < 200: return 'park'
    return 'civic' if dc < 330 else 'housing'
def rule_farmers(u, v, dB, dc, in_ow):          # the land south of the boulevard back to farming; a farming quarter to the north
    if v >= BOULEVARD: return 'agri'
    if v < A['mixed_v']: return 'mixed'
    if dB < 300: return 'work'
    return 'civic' if dc < 230 else 'housing'
def rule_investors(u, v, dB, dc, in_ow):        # a business park by the train, a double row of shops, the legal public reserve
    if dB < 330 and v < 900: return 'work'
    if v < 220: return 'mixed'
    return 'civic' if dc < 175 else 'housing'

ALTS = {
    'municipalities': dict(
        n=1, rule=rule_municipalities, house='mid',
        title='ALTERNATIVE 1 · MUNICIPALITIES',
        sub='A shared civic centre for the five towns',
        idea=['The five municipalities pool land and money for what none of them',
              'can build alone: a new school, a health centre, culture and sport.',
              'The civic centre sits farthest from the runway, by the river and',
              'Las Gabias; homes fill the middle; offices and municipal services',
              'take the north-east corner next to the buffer strip.'],
        mp_intro=('The land-use diagram of Alternative 1 drawn as one possible layout: the same streets, zones, river park and buffer, now with '
                  'building footprints, gardens and trees. The five towns share a civic centre round a square, farthest from the runway; '
                  'homes fill the middle; employment and the buffer face the base.'),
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
                   ('park', 'Parks', 'river park along our drawn line (mostly between the fence and the river), a green link from Churriana to the river, two neighbourhood parks')]),
    'residents': dict(
        mp_labels=[('mixed', (700, 36), 36, 0), ('housing', (300, 200), 46, 0), ('park', (905, 560), 40, 0), ('civic', (1009, 900), 36, 0), ('work', (1390, 330), 40, -90), ('work', (1160, 1010), 40, -90)],
        n=2, rule=rule_residents, house='mid', lab_uv={'civic': (1009, 869), 'housing': (280, 120)}, mixed_v=80, parks=2, core_uv=(905, 640),
        title='ALTERNATIVE 2 · RESIDENTS',
        sub='Homes and a central park for the people of the five towns',
        idea=['The residents of the five towns ask for homes they can afford near',
              'their families, everyday services within a short walk and a big park:',
              'a central park on the green link, with a school, a health centre and',
              'a community centre round it; small workshops face the buffer.'],
        mp_intro=('The land-use diagram of Alternative 2 drawn as one possible layout: the same streets, river park and buffer as every '
                  'alternative. A central park on the green link is the heart of the quarter; school, health and community centre stand '
                  'round it; homes of 4–5 floors fill the rest; workshops face the base.'),
        names={'civic': 'LOCAL FACILITIES', 'work': 'WORKSHOPS', 'housing': 'HOUSING', 'mixed': 'MIXED-USE FRONT', 'park': 'CENTRAL PARK', 'square': 'neighbourhood\nsquare'},
        key_names={'civic': 'Local public facilities: school, health, community, sport', 'work': 'Workshops + small business units', 'square': 'Neighbourhood square'},
        short={'civic': 'Local public facilities', 'work': 'Workshops + small business', 'square': 'Neighbourhood square', 'park': 'Central park + parks + green link'},
        square_name='Neighbourhood square', civic_fns=['school', 'sports_ground', 'health', 'community', 'senior', 'youth'],
        work_names=['Workshops + maker spaces', 'Small business units'],
        programme=[('housing', 'Housing', 'affordable rented + cooperative homes, 4–5 floors round shared gardens'),
                   ('park', 'Central park', 'on the green link: lawns, a grove, play areas'),
                   ('civic', 'Local facilities', 'primary + secondary school, health centre, community centre with a library, sports ground, senior and youth centres'),
                   ('square', 'Neighbourhood square', 'market days and cafés at the entrance to the park'),
                   ('mixed', 'Mixed-use front', 'small shops and cafés on the ground floor, homes above, facing Churriana'),
                   ('work', 'Workshops', 'small workshops and business units along the buffer'),
                   ('buffer', 'Buffer', 'open sports fields, solar panels, allotments: no homes, no schools'),
                   ('park', 'River park', 'along our drawn line (mostly between the fence and the river), with the green link and two small parks')]),
    'farmers': dict(
        mp_labels=[('mixed', (700, 36), 36, 0), ('civic', (361, 420), 40, 0), ('housing', (900, 260), 46, 0), ('work', (1330, 200), 36, 0), ('agri', (900, 760), 50, 0)],
        n=3, rule=rule_farmers, house='low', lab_uv={'civic': (361, 401), 'agri': (598, 854)}, mixed_v=80, parks=1, core_uv=(520, 300),
        title='ALTERNATIVE 3 · FARMERS',
        sub='The Vega comes back: farmland, food and a farming quarter',
        idea=['The farmers of the Vega ask to give the land back to farming: all',
              'of the site south of the boulevard becomes irrigated fields and',
              'orchards again; a cooperative and a market hall stand by the train,',
              'a farm school and low-rise homes for farming families by Churriana.'],
        mp_intro=('The land-use diagram of Alternative 3 drawn as one possible layout: the same streets, river park and buffer as every '
                  'alternative. South of the boulevard the land returns to irrigated fields and orchards; to the north a low-rise farming '
                  'quarter, a farm school and an agri-food hub by the train.'),
        names={'civic': 'FARM SCHOOL', 'work': 'AGRI-FOOD HUB', 'housing': 'HOUSING', 'mixed': 'MIXED-USE FRONT', 'agri': 'FARMLAND\nfields + orchards', 'square': 'market\nsquare'},
        key_names={'civic': 'Farm school + local public facilities', 'work': 'Agri-food hub: cooperative, market hall, cold store', 'square': 'Market square',
                   'housing': 'Low-rise housing for farming families'},
        short={'civic': 'Farm school + local facilities', 'work': 'Agri-food hub', 'square': 'Market square', 'agri': 'Farmland: fields + orchards', 'housing': 'Low-rise housing'},
        square_name='Market square', civic_fns=['agschool', 'health', 'community', 'sports_ground'],
        work_names=['Farmers’ cooperative + packing house', 'Farmers’ market hall', 'Cold store + logistics by the train'],
        programme=[('agri', 'Farmland', 'irrigated fields, vegetable plots and orchards; water from the acequias round the site (to be checked)'),
                   ('work', 'Agri-food hub', 'farmers’ cooperative + packing house, cold store, market hall: by the train line, for transport'),
                   ('civic', 'Farm school + local facilities', 'training school with test fields + greenhouses, health centre, community centre'),
                   ('square', 'Market square', 'weekly farmers’ market, cafés'),
                   ('housing', 'Low-rise housing', 'homes with gardens for farming families and farm workers, 2 floors, next to Churriana'),
                   ('mixed', 'Mixed-use front', 'shops for local produce on the ground floor, homes above'),
                   ('buffer', 'Buffer', 'open sports fields, solar panels, allotments: no homes, no schools'),
                   ('park', 'River park', 'along our drawn line (mostly between the fence and the river), with the green link')]),
    'investors': dict(
        mp_labels=[('mixed', (700, 110), 40, 0), ('civic', (330, 420), 40, 0), ('housing', (900, 900), 46, 0), ('work', (1390, 330), 40, -90), ('work', (1230, 800), 40, -90)],
        n=4, rule=rule_investors, house='high', mixed_v=80, parks=2, core_uv=(470, 420),
        title='ALTERNATIVE 4 · INVESTORS',
        sub='A new town quarter by the train: flats, offices and shops',
        idea=['Private investors and developers ask for as much floor area as the',
              'rules allow: a dense quarter of flats, a shopping street facing',
              'Churriana and a business park by the train; public land and parks',
              'only as much as the planning law requires (the shares to be checked).'],
        mp_intro=('The land-use diagram of Alternative 4 drawn as one possible layout: the same streets, river park and buffer as every '
                  'alternative. Courtyard blocks of 6–7 floors, a double row of shops facing Churriana, a business park by the train and '
                  'the public reserve for a school and a health centre.'),
        names={'civic': 'PUBLIC RESERVE', 'work': 'BUSINESS PARK', 'housing': 'HOUSING', 'mixed': 'SHOPPING STREET', 'square': 'central\nplaza'},
        key_names={'civic': 'Public reserve required by law: school, health', 'work': 'Business park: offices, showrooms, light industry',
                   'mixed': 'Shopping street: shops + offices below, flats above', 'square': 'Central plaza', 'housing': 'Housing for sale and rent'},
        short={'civic': 'Public reserve (school, health)', 'work': 'Business park', 'mixed': 'Shopping street: shops below, flats above', 'square': 'Central plaza', 'housing': 'Housing for sale and rent'},
        square_name='Central plaza', civic_fns=['school', 'health', 'sports_hall'],
        work_names=['Office buildings by the train', 'Showrooms + light industry'],
        programme=[('housing', 'Housing for sale and rent', 'courtyard blocks of 6–7 floors; the share of protected housing Andalusian law requires (to be checked)'),
                   ('mixed', 'Shopping street', 'two rows of blocks facing Churriana: shops, cafés and offices on the lower floors, flats above'),
                   ('work', 'Business park', 'offices, showrooms and light industry by the train line and the north-east corner'),
                   ('civic', 'Public reserve', 'a school and a health centre on the land the planning law requires for public use'),
                   ('square', 'Central plaza', 'the head of the shopping street'),
                   ('buffer', 'Buffer', 'open sports fields, solar panels, allotments: no homes, no schools'),
                   ('park', 'Parks', 'river park along our drawn line, the green link and two small parks')]),
}
A = ALTS[ALT]
NM = dict(civic='SHARED CIVIC CENTRE', work='EMPLOYMENT\n+ MUNICIPAL\nSERVICES', housing='HOUSING', mixed='MIXED-USE FRONT', park=None, agri=None, square='civic\nsquare')
NM.update(A.get('names', {}))
NOSPINE = bool(os.environ.get('NOSPINE'))                          # owner, 6 Dec 2026 (Alt 4): no green strip, only a street where the green link was
COMMON = bool(os.environ.get('COMMON'))                            # owner, 6 Dec 2026: one base with only what every alternative shares
if COMMON: NM = {k: '' for k in NM}; NM['mixed'] = 'MIXED-USE FRONT'
for _k, _nm in A.get('key_names', {}).items(): KEY[_k] = (_nm, KEY[_k][1])

# ---------------------------------------------------------------- geometry
g = json.load(open(SCHEME)); P = shape(g['west']).buffer(0); EAST = shape(g['east']); BND = shape(g['boundary'])
BASE = unary_union([P, EAST]).buffer(0.5).buffer(-0.5)
# The line between the planning area and the base that stays is PARALLEL TO THE RUNWAY (owner, Dec 2026). The line traced
# from the owner's map (5.5 deg from grid north) is turned about its midpoint onto the runway's direction (2.3 deg):
# the planning area keeps its size, the north end moves about 54 m west and the south end about 68 m east.
_T0 = Transformer.from_crs(4326, 25830, always_xy=True)
RWY_AXIS = [np.array(_T0.transform(-3.635537, 37.139086)), np.array(_T0.transform(-3.636024, 37.127378))]   # thresholds, RD 118/2019 art. 3
_rd = (RWY_AXIS[1] - RWY_AXIS[0]) / np.linalg.norm(RWY_AXIS[1] - RWY_AXIS[0]); _mid = np.array(BND.interpolate(0.5, normalized=True).coords[0])
_cut = LineString([tuple(_mid - 5000 * _rd), tuple(_mid + 5000 * _rd)]).intersection(BASE)
BND_OWNER, BND = BND, max(getattr(_cut, 'geoms', [_cut]), key=lambda l: l.length)
_n = np.array([_rd[1], -_rd[0]]); _n = _n if (np.array(P.centroid.coords[0]) - _mid) @ _n > 0 else -_n          # towards the planning area
_west = Polygon([tuple(_mid - 5000 * _rd), tuple(_mid + 5000 * _rd), tuple(_mid + 5000 * _rd + 6000 * _n), tuple(_mid - 5000 * _rd + 6000 * _n)])
P, EAST = BASE.intersection(_west).buffer(0), BASE.difference(_west).buffer(0)
RWY_DIST = float(abs((_mid - RWY_AXIS[0]) @ _n))                  # from the runway axis to the new boundary (m), the same all along
NW, NE = np.array([441488.0, 4110347.0]), np.array([443222.17, 4110735.96])   # north edge (fence road) ends on the owner's map
eu = (NE - NW) / np.linalg.norm(NE - NW); ev = np.array([eu[1], -eu[0]])        # along the edge / into the site
uv = lambda q: ((np.array(q) - NW) @ eu, (np.array(q) - NW) @ ev)
xy = lambda u, v: tuple(NW + u * eu + v * ev)
north_edge = LineString([NW, max(BND.coords, key=lambda c: c[1])])              # up to the corner of the new boundary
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
roads, main_lines, main_roads, road_axes = [], [], [], []       # road_axes: (axis, width m, kind) for alt_masterplan.py
for x in ENDS:
    u, _ = uv((x, ENDS_XY[x]))
    ln = LineString([xy(u, -10), xy(u, LONG)])
    if x == SPINE: spine_line = ln; continue
    w = 24 if x in AVENUES else 15
    roads.append(ln.buffer(w / 2, cap_style=2)); road_axes.append((ln, w, 'avenue' if x in AVENUES else 'local'))
    if x in AVENUES: main_lines.append(ln); main_roads.append(roads[-1])
CROSS = [A['mixed_v'], 220, 360, 520, 665, 810, 955, 1100, 1245, 1390, 1535, 1680]
BOULEVARD = 520
for v in CROSS:
    ln = LineString([xy(-400, v), xy(LONG, v)])
    w = 30 if v == BOULEVARD else 14
    roads.append(ln.buffer(w / 2, cap_style=2)); road_axes.append((ln, w, 'boulevard' if v == BOULEVARD else 'local'))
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
roads.append(service.buffer(10, cap_style=2)); main_lines.append(service); main_roads.append(roads[-1]); road_axes.append((service, 20, 'service'))
# Train line (owner's sketch, Dec 2026: "like the dotted blue line"): along the north edge, with a branch that turns south just
# inside the new base boundary and then follows the river out to the south-east (that part: the owner's traced line, +-15 m).
# Inside the planning area the street on the north edge is widened by a reserve for the track; west of the river and east of
# the new boundary the line stays on the existing road (no demolition in Las Gabias, no land of the base that stays).
# Schematic: no stations are fixed yet.
RAIL_V, RAIL_T, RAIL_W, ROAD_V = 7.0, 36.0, 12.0, -13.0             # m inside the north edge · m inside the base boundary · reserve width · the road's axis
rail_strip = LineString([xy(0, RAIL_V), xy(LONG, RAIL_V)]).buffer(RAIL_W / 2, cap_style=2)
roads.append(rail_strip); main_roads.append(rail_strip)
def smooth_open(c, n=3):
    c = [tuple(q) for q in c]
    for _ in range(n): c = [c[0]] + sum(([(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]), (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])] for a, b in zip(c, c[1:])), []) + [c[-1]]
    return c
_uc = float(uv(max(BND.coords, key=lambda c: c[1]))[0])               # the corner of the new boundary on the north edge
# East of the corner the same road carries the first stretch of the planned southern metro extension (OSM, data/vec/south_metro.json)
# from today's terminus, Armilla station: the line joins it there instead of ending nowhere.
_sm = json.load(open(os.path.join(ROOT, 'data/vec/south_metro.json')))['features']
_tm = [_T0.transform(*q[:2]) for f in _sm if f['properties'].get('k') == 'track' for q in f['geometry']['coordinates']]
_metro = [q for q in _tm if uv(q)[0] > _uc + 380 and abs(uv(q)[1]) < 30]            # station → the road north of the fence
METRO_NOW = next(_T0.transform(*f['geometry']['coordinates'][:2]) for f in _sm if f['properties'].get('k') == 'station_now')
rail_north = LineString(smooth_open([xy(u, v) for u, v in ((-1500, -22), (-420, -21), (-140, -17), (-85, -17), (-30, -9), (30, RAIL_V), (120, RAIL_V),
    (_uc - 180, RAIL_V), (_uc - 120, RAIL_V), (_uc - 65, -6), (_uc - 12, ROAD_V), (_uc + 80, ROAD_V), (_uc + 300, ROAD_V))] + _metro[::-1]))
_bn, _bs = (np.array(c) for c in sorted(BND.coords, key=lambda c: -c[1])); _td = (_bs - _bn) / np.linalg.norm(_bs - _bn)
_tn = np.array([_td[1], -_td[0]]); _tn = _tn if P.contains(Point(*(_bn + 300 * _td + 30 * _tn))) else -_tn
_o = NW + ROAD_V * ev; _a = _bn + RAIL_T * _tn
_jn = _o + np.linalg.solve(np.array([[eu[0], -_td[0]], [eu[1], -_td[1]]]), _a - _o)[0] * eu            # the branch line produced to the road
_P0, _P2 = np.array(xy(_uc - 6, ROAD_V)), _jn + 55 * _td                                                # the turn-out: from the east, into the branch
_arc = [tuple((1 - t) ** 2 * _P0 + 2 * t * (1 - t) * _jn + t ** 2 * _P2) for t in np.linspace(0, 1, 11)]
# South of the planning area the owner's traced line lies on the river itself for long stretches (a sketch, +-15 m): there
# the track is drawn in the strip between the river and the fence of the base that stays, RAIL_F outside the fence. The gap
# between the south tip of the base and the river is only about 21 m wide, so the track tapers from RAIL_T to RAIL_F before
# the tip and turns round it on a RAIL_R curve (a light-rail radius: schematic, to be engineered).
RAIL_F, RAIL_R = 12.0, 40.0
_riv = unary_union([LineString(r) for w in json.load(open(A1F))['water'] if w['ww'] == 'river' for r in w['r'] if len(r) > 1])
_off = EAST.buffer(-(RAIL_R - RAIL_F)).buffer(RAIL_R, 32).buffer(25, 32).buffer(-25, 32).exterior
_s0 = _off.project(Point(*_bs)); _dir = 1 if _off.interpolate((_s0 + 150) % _off.length).x > _off.interpolate((_s0 - 150) % _off.length).x else -1
_strip = []
for _t in np.arange(-70, 1500, 6):
    _q = _off.interpolate((_s0 + _dir * _t) % _off.length)
    if _t > 60 and (_q.distance(_riv) > 75 or _q.y < 4108190): break
    _ar, _af = nearest_points(_q, _riv)[1], nearest_points(_q, EAST.exterior)[1]; _w = _ar.distance(_af)
    if _q.distance(_ar) < 9 and _w > 1:                               # where the strip narrows: 9 m from the river, or its middle
        _k = max(0.5, 9 / _w) if _w >= 15 else 0.5; _q = Point(_ar.x + (_af.x - _ar.x) * _k, _ar.y + (_af.y - _ar.y) * _k)
    _strip.append((_q.x, _q.y))
_strip = [tuple(np.mean(_strip[i - 3:i + 4], axis=0)) if 30 <= i < len(_strip) - 3 else _strip[i] for i in range(len(_strip))]   # past the tip: eased
_S = _a + (float(np.linalg.norm(_bs - _bn)) - 215) * _td
_tail = [tuple(c) for c in g['train_branch']['coordinates'] if c[1] < 4108100]
rail_branch = LineString(_arc[:-1] + smooth_open([_arc[-1], tuple(_S - 60 * _td), tuple(_S), _strip[0], _strip[1]]) + _strip[2:-1] + smooth_open([_strip[-1]] + _tail))
spine = spine_line.buffer(32, cap_style=2)
ROADS = unary_union(roads).intersection(dev.buffer(1)).buffer(0)
blocks_src = dev.difference(ROADS).difference(spine).buffer(0)
blocks = [b for b in getattr(blocks_src, 'geoms', [blocks_src]) if b.area > 300]
sliv = [b for b in blocks if b.area < 2500 or b.buffer(-12).is_empty]
blocks = [b for b in blocks if not (b.area < 2500 or b.buffer(-12).is_empty)]
MAIN = unary_union(main_roads).intersection(dev.buffer(1)).buffer(0)
LAND = dev.difference(MAIN).difference(spine).buffer(0)          # land for the zones: all but main roads + the green link

# ---------------------------------------------------------------- zoning rules (the alternative's programme)
core = Point(xy(*A['core_uv'])) if 'core_uv' in A else Point(A['core'])
OW = Polygon(A['owner_work']).buffer(0) if A.get('owner_work') else None
OWg = OW.intersection(LAND).buffer(0) if OW else Polygon()
cls = {}
for i, b in enumerate(blocks):
    c = b.representative_point(); u, v = uv((c.x, c.y)); dB = BND.distance(c)
    cls[i] = A['rule'](u, v, dB, core.distance(c), bool(OW and b.intersection(OW).area > 0.5 * b.area))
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
ORDER = ['square', 'park', 'civic', 'mixed', 'work', 'housing', 'agri']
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
    if piece.buffer(2).intersection(zone[best]).area > 0:
        z = unary_union([zone[best], piece]).buffer(0.01).buffer(-0.01)
        if z.area < zone[best].area + piece.area - 50: z = unary_union([zone[best], piece.buffer(0.02)]).buffer(0)   # GEOS dropped a part: plain union
        zone[best] = z
for q in parts_(LAND.difference(taken).buffer(-0.05).buffer(0.05)):
    if q.area > 5: give(q)
for k in ORDER:                                                    # tiny bits cut off by the owner's outline
    keep, loose = [], []
    for q in parts_(zone[k]): (loose if q.area < 2000 and k not in ('square', 'park') else keep).append(q)
    zone[k] = unary_union(keep) if keep else Polygon()
    for q in loose: give(q)

# OWNERZ=1 (farmers): the owner's programme changes drawn on the Alt 3 base (6 Dec 2026) — the housing blocks become public
# facilities, a school and a park; the farming families live in houses among the fields (the farmland, hatched)
OWNERZ = bool(os.environ.get('OWNERZ')) and ALT == 'farmers'
FARMH, SCHOOLS = Polygon(), Polygon()
if OWNERZ:
    PU = lambda pts: Polygon([xy(u, v) for u, v in pts])
    _pub = PU([(887, 97), (1386, 107), (1378, 195), (1266, 203), (1261, 508), (895, 494), (890, 345)])
    _sch = unary_union([PU([(642, 69), (829, 98), (807, 233), (638, 192)]).buffer(25), PU([(674, 340), (814, 374), (778, 536), (660, 508)]).buffer(25)])
    _prk = PU([(-24, 66), (108, 66), (279, 200), (306, 423), (275, 493), (87, 294), (-37, 124)]).buffer(30)
    FARMH = PU([(269, 520), (1422, 531), (1141, 1544), (958, 1493)]).buffer(60)
    _h = zone['housing']
    SCHOOLS = _h.intersection(_sch).buffer(0)
    _to_civ = unary_union([_h.intersection(_pub), SCHOOLS]).buffer(0); _to_prk = _h.intersection(_prk).difference(_to_civ).buffer(0)
    zone['civic'] = unary_union([zone['civic'], _to_civ]).buffer(0); zone['park'] = unary_union([zone['park'], _to_prk]).buffer(0)
    zone['housing'] = _h.difference(_to_civ).difference(_to_prk).buffer(0)
    for q in parts_(zone['housing']):                              # what is left of the housing joins its neighbour
        zone['housing'] = zone['housing'].difference(q).buffer(0); give(q)
    FARMH = FARMH.intersection(zone['agri']).buffer(0)
    _nsq = zone['work'].intersection(PU([(1320, 268), (1475, 268), (1475, 400), (1320, 400)])).buffer(0)   # the market square moves to the agri-food hub
    if _nsq.area > 5000:
        zone['civic'] = unary_union([zone['civic'], zone['square']]).buffer(0); zone['work'] = zone['work'].difference(_nsq).buffer(0); zone['square'] = _nsq

# ---------------------------------------------------------------- areas (km², share of the planning area)
tot = P.area
NOSCHOOL = bool(os.environ.get('NOSCHOOL'))                        # owner, 6 Dec 2026: the Las Gabias school plot left out of a sheet
SCHOOL = Polygon([(441303, 4110537), (441371, 4110541), (441363, 4110352), (441330, 4110345), (441303, 4110360)])  # PNOA aerial, ±3 m
geo = {k: zone.get(k, Polygon()) for k in KEY}
geo['river'] = river_park; geo['buffer'] = buffer_zone
if not NOSPINE: geo['park'] = unary_union([geo['park'], spine.intersection(dev)])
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
for nm, a in ((('02_Industrial_zone', 0.5), ('03_Parks', 0.6), ('05_Streets', 1)) if os.environ.get('CLEAN') else (('02_Industrial_zone', 0.5), ('03_Parks', 0.6), ('05_Streets', 1), ('06_Buildings_today', 1), ('07_Buildings_by_2040', 1), ('08_Metro', 0.8))):   # CLEAN: the street network round the site, no houses
    im = Image.open(os.path.join(LD, nm + '.png')); s0 = (fx1 - fx0) / im.width
    c = im.crop((round((X0 - fx0) / s0), round((fy1 - Y1) / s0), round((X1 - fx0) / s0), round((fy1 - Y0) / s0))).resize((MS, MS), Image.LANCZOS)
    del im
    rgb = np.asarray(c.convert('RGBA'), float); al = rgb[..., 3:] / 255 * a
    gry = rgb[..., :3].mean(2, keepdims=True)
    if nm.startswith('0') and 'Buildings' in nm: rgb[..., :3] = 112 + gry / 255 * 96   # buildings: the existing situation, clearly drawn
    elif nm == '05_Streets' and os.environ.get('CLEAN'): rgb[..., :3] = 150 - gry / 255 * 0; al = np.minimum(al * 1.6, 1)   # CLEAN: the streets round the site, clearly drawn
    elif nm != '08_Metro': rgb[..., :3] = 150 + gry / 255 * 100                          # the rest: quiet grey, lifted towards white
    base_ = np.asarray(ctx, float); base_[..., :3] = base_[..., :3] * (1 - al) + rgb[..., :3] * al
    ctx = Image.fromarray(base_.clip(0, 255).astype('uint8'))
if os.environ.get('FADE'):                                         # owner, 6 Dec 2026: the surrounding map faded so the programme stands out
    _f = float(os.environ['FADE']); ctx = Image.blend(ctx.convert('RGBA'), Image.new('RGBA', ctx.size, (255, 255, 255, 255)), _f)
M = ctx
dr = ImageDraw.Draw(M, 'RGBA')
# water from the 1:2500 data
d = json.load(open(A1F))
for w in d['water']:
    for r in w['r']:
        L = LineString(r) if len(r) > 1 else None
        if L is None or not L.intersects(box(X0, Y0, X1, Y1)): continue
        pts = [tp(q) for q in r]
        if w['ww'] in ('river', 'canal'): dr.line(pts, fill=RIVER_BLUE, width=8, joint='curve')
        elif w['ww'] is None and len(r) > 3 and r[0] == r[-1]: dr.polygon(pts, fill=(176, 202, 216))
        elif w['ww'] in ('stream',): dr.line(pts, fill=(150, 190, 222), width=3)
# the air base that stays (east): quiet grey, red fence, runway axis between its thresholds (RD 118/2019 art. 3)
fill(dr, EAST, (228, 226, 222, 255))
T = Transformer.from_crs(4326, 25830, always_xy=True)
RWY = [T.transform(-3.635537, 37.139086), T.transform(-3.636024, 37.127378)]
# ---- site
SITE = Image.new('RGBA', (MS, MS), (0, 0, 0, 0)); ds = ImageDraw.Draw(SITE, 'RGBA')
fill(ds, P, (250, 249, 246, 255))
# buffer: pale green with diagonal hatch
fill(ds, buffer_zone, (255, 255, 255, 255))
hat = Image.new('L', (MS, MS), 0); dh = ImageDraw.Draw(hat)
for k in range(-MS, MS, 16): dh.line([(k, MS), (k + MS, 0)], fill=255, width=3)
bm = Image.new('L', (MS, MS), 0); fill(ImageDraw.Draw(bm), buffer_zone, 255)
SITE.paste(KEY_HATCH + (255,), (0, 0), Image.fromarray(np.minimum(np.asarray(hat), np.asarray(bm))))
fill(ds, river_out, KEY['river'][1] + (255,))                     # river park between the fence and the river
DRAWBASE = bool(os.environ.get('DRAWBASE'))                       # programme base for drawing the streets on: zones without streets
if DRAWBASE:
    _done = unary_union([river_park, buffer_zone] + ([] if NOSPINE else [spine.intersection(dev)]))
    fill(ds, unary_union([river_park] + ([] if NOSPINE else [spine.intersection(dev)])), KEY['river'][1] + (255,))
    if NOSPINE:                                                    # the green link's land joins the zones on either side
        _sp = spine.intersection(dev)
        for k in ('mixed', 'square', 'civic', 'work', 'housing', 'park'):
            if zone[k].is_empty: continue
            _g = _sp.intersection(zone[k].buffer(45, join_style=2)); zone[k] = unary_union([zone[k], _g]).buffer(0); _sp = _sp.difference(_g)
    else: fill(ds, spine.intersection(dev), KEY['park'][1] + (255,))
    if COMMON: zone['mixed'] = Polygon([xy(-60, -30), xy(1800, -30), xy(1800, 66), xy(-60, 66)]).intersection(dev).difference(spine).buffer(0)   # the front along the whole north edge
    for k in (('mixed',) if COMMON else ('square', 'civic', 'park', 'mixed', 'work', 'housing', 'agri')):
        if zone[k].is_empty: continue
        g_ = zone[k].buffer(16, join_style=2, mitre_limit=3).intersection(dev).difference(_done).buffer(0)
        fill(ds, g_, KEY[k][1] + (255,)); _done = unary_union([_done, g_])
    for _k in ('park', 'square'):                                  # a zone round the square or a park leaves it as a hole: fill it again
        if not zone[_k].is_empty and not COMMON: fill(ds, zone[_k].buffer(16, join_style=2, mitre_limit=3).intersection(dev).difference(Polygon() if NOSPINE else spine.intersection(dev)), KEY[_k][1] + (255,))
    if OWNERZ and not FARMH.is_empty:                              # farmers' houses among the fields: light-blue hatch on the farmland
        fm = Image.new('L', (MS, MS), 0); fill(ImageDraw.Draw(fm), FARMH.buffer(16, join_style=2).intersection(dev).difference(spine.buffer(32)), 255)
        h2 = Image.new('L', (MS, MS), 0); d2 = ImageDraw.Draw(h2)
        for k in range(-MS, MS, 30): d2.line([(k, 0), (k + MS, MS)], fill=255, width=9)
        SITE.paste(KEY['housing'][1] + (255,), (0, 0), Image.fromarray(np.minimum(np.asarray(h2), np.asarray(fm))))
for k in ('river', 'park', 'housing', 'mixed', 'civic', 'square', 'work', 'agri'):
    if geo[k].is_empty or DRAWBASE: continue
    fill(ds, geo[k], KEY[k][1] + (255,))
if not NOSCHOOL: fill(ds, SCHOOL, KEY['civic'][1] + (255,), CIVIC_INK + (255,), 6)
# zone edges: thin white, one outline per piece
for k in (() if DRAWBASE else ('park', 'housing', 'mixed', 'civic', 'square', 'work')):
    for ext, holes in rings(geo[k]):
        for r in [ext] + holes: ds.line(r + [r[0]], fill=(255, 255, 255, 255), width=4, joint='curve')
M = Image.alpha_composite(M, SITE); dr = ImageDraw.Draw(M, 'RGBA')
for w in d['water']:                                               # the river stays visible through its park
    if w['ww'] not in ('river', 'canal', 'stream'): continue
    for r in w['r']:
        if len(r) > 1 and LineString(r).intersects(river_all.buffer(10)):
            dr.line([tp(q) for q in r], fill=RIVER_BLUE if w['ww'] != 'stream' else (150, 190, 222), width=8 if w['ww'] != 'stream' else 3, joint='curve')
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
for ln in ([] if DRAWBASE else main_lines): line(ln.intersection(dev.buffer(2)), ROAD, 6)
CLEAN = bool(os.environ.get('CLEAN'))                             # programme only: no streets, no paths (owner, 6 Dec 2026)
if not CLEAN: line(north_edge, ROAD, 7)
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
if not CLEAN:
    dotted(rp_line, PATH)
    dotted(spine_line.intersection(P), PATH)
    dotted(inside_offset(BND, BUF_W * 0.5).intersection(P), PATH)
# train line (owner's sketch): navy dots; the turn-out starts where it leaves the main line
for ln in (rail_north, rail_branch):
    for l in getattr(ln.intersection(box(X0, Y0, X1, Y1)), 'geoms', [ln.intersection(box(X0, Y0, X1, Y1))]):
        for t in np.arange(8, l.length, 17.0):
            q = l.interpolate(float(t)); x, y = tp((q.x, q.y))
            if ln is rail_branch and q.distance(rail_north) < 12: continue
            dr.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(255, 255, 255)); dr.ellipse((x - 6, y - 6, x + 6, y + 6), fill=NAVY)
x, y = tp(METRO_NOW); dr.ellipse((x - 15, y - 15, x + 15, y + 15), fill=(255, 255, 255), outline=NAVY, width=6)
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
lab((METRO_NOW[0] - 10, METRO_NOW[1] - 62), 'Armilla station\n(metro today)', 24, 'b', NAVY)
lab((441140, 4110150), 'LAS GABIAS', 42, 'b', (90, 80, 76), (246, 246, 244))
lab((442560, 4107930), 'ALHENDÍN  ↓', 42, 'b', (90, 80, 76), (246, 246, 244))
lab((444330, 4108450), 'OGÍJARES  →', 40, 'b', (90, 80, 76), (246, 246, 244))
if not NOSCHOOL: sc = SCHOOL.centroid; a0, a1 = tp((441205, 4110640)), tp((sc.x - 20, sc.y + 40)); dr.line([a0, a1], fill=CIVIC_INK, width=4); dr.ellipse((a1[0] - 7, a1[1] - 7, a1[0] + 7, a1[1] + 7), fill=CIVIC_INK)
if not NOSCHOOL: lab((441150, 4110690), 'NEW SCHOOL\nvacant plot today\n≈ %s m²' % format(round(SCHOOL.area, -3), ',.0f'), 28, 'B', CIVIC_INK)
cc = unary_union([geo['civic'], geo['square']]).centroid
_cv = unary_union([geo['civic'], geo['square']]); _cp = max(getattr(_cv, 'geoms', [_cv]), key=lambda p: p.area)
_cc = cc if A['n'] == 1 else _cp.representative_point()
LU = A.get('lab_uv', {})
if 'civic' in LU: _cc = Point(xy(*LU['civic']))
lab((_cc.x, _cc.y + 20), NM['civic'], 38 if A['n'] == 1 else 32, 'B', CIVIC_INK)
def biggest(gm): return max(getattr(gm, 'geoms', [gm]), key=lambda p: p.area)
if NM['park'] and not zone['park'].is_empty: _pp = biggest(zone['park']).representative_point(); lab((_pp.x, _pp.y), NM['park'], 30, 'B', (52, 96, 44))
if NM['agri'] and not geo['agri'].is_empty: _ap = Point(xy(*LU['agri'])) if 'agri' in LU else biggest(geo['agri']).representative_point(); lab((_ap.x, _ap.y), NM['agri'], 32, 'B', (96, 92, 40))
sq = geo['square'].representative_point(); lab((sq.x, sq.y), NM['square'], 26, 'b', (96, 28, 44))
wk = (OWg if not OWg.is_empty else biggest(geo['work'])).representative_point(); lab((wk.x + 8, wk.y), NM['work'], 26, 'B', (30, 62, 88))
hs = geo['housing']
if not hs.is_empty: hp = Point(xy(*LU['housing'])) if 'housing' in LU else max(getattr(hs, 'geoms', [hs]), key=lambda p: p.area).representative_point(); lab((hp.x, hp.y), NM['housing'], 34, 'B', (128, 84, 30))
if OWNERZ:
    for q in parts_(SCHOOLS):
        if q.area > 3000: c_ = q.representative_point(); lab((c_.x, c_.y), 'SCHOOL', 26, 'B', CIVIC_INK)
    _pb = Point(xy(1080, 300)); lab((_pb.x, _pb.y), 'PUBLIC\nFACILITIES', 32, 'B', CIVIC_INK)
    _fh = Point(xy(1060, 1000)); lab((_fh.x, _fh.y), "FARMERS' HOUSES\namong the fields", 30, 'B', (40, 70, 90))
mp = north_edge.interpolate(0.42, normalized=True); mv = xy(uv((mp.x, mp.y))[0], 38); lab(mv, NM['mixed'], 27, 'B', (130, 56, 26))
rp = river_edge.interpolate(0.52, normalized=True); lab((rp.x - 95, rp.y - 75), 'LINEAR RIVER PARK', 30, 'B', (52, 96, 44))
sp_ = spine_line.interpolate(0.36, normalized=True)
if not NOSPINE: lab((sp_.x + 8, sp_.y), 'green\nlink', 26, 'b', (52, 96, 44))
bz = BND.interpolate(0.55, normalized=True); lab((bz.x - 86, bz.y), 'BUFFER', 30, 'B', (60, 96, 50))
tl = north_edge.interpolate(0.63, normalized=True); lab(xy(uv((tl.x, tl.y))[0], -38), 'train', 26, 'b', NAVY)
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
if DRAWBASE:                                                       # the list of things to build: where? how? (owner, 6 Dec 2026)
    ar = lambda k: geo[k].area / 1e6
    HOMES = {'municipalities': '≈ 5,100', 'residents': '≈ 7,000', 'farmers': '≈ 2,000', 'investors': '≈ 13,100'}[ALT]
    FLO = {'low': '2 floors', 'mid': '4–5 floors', 'high': '6–7 floors'}[A['house']]
    own = {'municipalities': [
               ('housing', 'Housing', '%.2f km² · %s · %s homes (estimate)' % (ar('housing'), FLO, HOMES)),
               ('mixed', 'Mixed-use front: shops below, homes above', '%.2f km²' % ar('mixed')),
               ('civic', 'Civic centre: library + culture hall, health centre, sports hall + pool, sports ground + track, training centre, youth + senior centres', '%.2f km²' % ar('civic')),
               ('square', 'Civic square', '%.3f km²' % ar('square')),
               ('work', 'Employment + municipal services: fire station, municipal depot, recycling point, offices + workshop halls', '%.2f km²' % ar('work')),
               ('park', 'Neighbourhood parks (2)', '%.2f km² with the green link' % ar('park'))],
           'residents': [
               ('housing', 'Housing: affordable rented + cooperative', '%.2f km² · %s · %s homes (estimate)' % (ar('housing'), FLO, HOMES)),
               ('park', 'Central park on the green link', 'with 2 small parks: %.2f km²' % ar('park')),
               ('civic', 'School: primary + secondary', ''), ('civic', 'Health centre', ''), ('civic', 'Community centre + library', ''),
               ('civic', 'Sports ground', ''), ('civic', 'Senior centre + youth centre', ''),
               ('square', 'Neighbourhood square', '%.3f km²' % ar('square')),
               ('mixed', 'Mixed-use front: small shops + cafés, homes above', '%.2f km²' % ar('mixed')),
               ('work', 'Workshops + small business units', '%.2f km²' % ar('work'))],
           'farmers': [
               ('agri', "Farmland with farmers' houses among the fields", '%.2f km² · houses on the farm plots, number to decide · acequias + farm tracks (to be checked)' % ar('agri')),
               ('work', 'Agri-food hub: cooperative + packing house, market hall, cold store by the train', '%.2f km²' % ar('work')),
               ('civic', 'Public facilities (the former housing blocks): health centre, community centre, sports ground', ''),
               ('civic', 'Farm school + school: greenhouses, test fields, classrooms', '%.2f km² of public land in all' % ar('civic')),
               ('square', 'Market square (weekly farmers’ market)', '%.3f km²' % ar('square')),
               ('mixed', 'Mixed-use front: shops for local produce, homes above', '%.2f km²' % ar('mixed')),
               ('park', 'Park by the gate to the river', '%.2f km² with the green link' % ar('park'))] if OWNERZ else [
               ('agri', 'Farmland: irrigated fields, vegetable plots, orchards', '%.2f km² · acequias + farm tracks (to be checked)' % ar('agri')),
               ('work', 'Agri-food hub: cooperative + packing house, market hall, cold store by the train', '%.2f km²' % ar('work')),
               ('civic', 'Farm school: greenhouses + test fields', ''), ('civic', 'Health centre + community centre', ''), ('civic', 'Sports ground', ''),
               ('square', 'Market square (weekly farmers’ market)', '%.3f km²' % ar('square')),
               ('housing', 'Low-rise housing for farming families', '%.2f km² · %s · %s homes (estimate)' % (ar('housing'), FLO, HOMES)),
               ('mixed', 'Mixed-use front: shops for local produce, homes above', '%.2f km²' % ar('mixed')),
               ('park', 'Neighbourhood park', '')],
           'investors': [
               ('housing', 'Housing for sale and rent: courtyard blocks', '%.2f km² · %s · %s homes with the shopping street (estimate)' % (ar('housing'), FLO, HOMES)),
               ('mixed', 'Shopping street: two rows, shops + offices below, flats above', '%.2f km²' % ar('mixed')),
               ('work', 'Business park: offices by the train, showrooms + light industry', '%.2f km²' % ar('work')),
               ('civic', 'Public reserve: school, health centre, sports hall (legal shares to check)', '%.2f km²' % ar('civic')),
               ('square', 'Central plaza', '%.3f km²' % ar('square')),
               ('park', 'Small parks (2)', '%.2f km²' % ar('park') + ('' if NOSPINE else ' with the green link'))]}[ALT]
    common = [('streets', 'STREETS: main streets + local streets — please draw them on the map', 'from Churriana’s grid? widths?'),
              ('path', 'Foot + cycle links between the towns', ''),
              ('river', 'Linear river park + river path', '%.2f km² inside + %.2f km² outside the base' % (geo['river'].area / 1e6, river_out.area / 1e6)),
              ('buffer', 'Buffer to the base: sports fields, allotments, solar field', '%.2f km²' % (buffer_zone.area / 1e6)),
              ('train', 'Train line + stations', 'stations: where? replaces or adds to the metro?'),
              ('fence', 'New base fence on the new boundary; shelters + apron moved east', '')]
    if not NOSPINE: common.insert(2, ('park', 'Green link from Churriana to the river', 'drawn ≈ 64 m wide'))
    if not NOSCHOOL: common.insert(6, ('civic', 'New school on the vacant plot in Las Gabias', '≈ %s m²' % format(round(SCHOOL.area, -2), ',.0f')))
    D.text((px, y - 6), 'COMMON BASE · ALL ALTERNATIVES' if COMMON else A['title'], font=F(64, 'B'), fill=RED); y += 92
    D.text((px, y), 'What every alternative keeps' if COMMON else 'Programme base · draw the streets on the map', font=F(40, 'b'), fill=INK); y += 62
    for s_ in (('The river park, the green link, the buffer, the train with its stations and the',
                'new fence stay the same in all four alternatives; only the white land changes.',
                'Areas measured on the plan. A planning hypothesis — not a design.') if COMMON else
               ('The zones are drawn WITHOUT streets: draw the main and local streets on the map,',
               'then write for each item WHERE it goes and HOW it should look. Areas measured on',
               'the land-use diagram; homes are estimates. A planning hypothesis — not a design.')):
        D.text((px, y), s_, font=F(28), fill=INK2); y += 38
    y += 20
    def wrapw(t, f, w):
        out, cur = [], ''
        for wd in t.split():
            tt = (cur + ' ' + wd).strip()
            if D.textlength(tt, font=f) <= w or not cur: cur = tt
            else: out.append(cur); cur = wd
        return out + [cur]
    def block(head, items, n0):
        global y
        D.line((px, y, px + pw, y), fill=(200, 196, 188), width=2); y += 22
        D.text((px, y), head, font=F(30, 'b'), fill=INK2); y += 50
        for j, (zk, name, size) in enumerate(items):
            n = n0 + j; r = 21
            col = {'streets': (255, 255, 255), 'path': PATH, 'buffer': (255, 255, 255), 'train': NAVY, 'fence': CIVIC_INK}.get(zk) or KEY[zk][1]
            h_ = 38 * len(wrapw(name, F(29, 'b'), pw - 64)) + (36 if size else 0) + 50          # the row, tinted in its zone's colour
            tint = tuple(int(c_ * 0.30 + 255 * 0.70) for c_ in (col if zk not in ('buffer', 'streets') else (KEY_HATCH if zk == 'buffer' else (200, 196, 188))))
            D.rectangle((px - 22, y - 10, px + pw, y + h_), fill=tint)
            D.rectangle((px - 22, y - 10, px - 8, y + h_), fill=col if zk not in ('buffer', 'streets') else (KEY_HATCH if zk == 'buffer' else INK))
            D.ellipse((px, y, px + 2 * r, y + 2 * r), outline=INK if zk != 'buffer' else KEY_HATCH, width=3, fill=col)
            lum = 0.3 * col[0] + 0.59 * col[1] + 0.11 * col[2]
            D.text((px + r, y + r), str(n), font=F(24, 'b'), fill=INK if lum > 140 else (255, 255, 255), anchor='mm')
            for k_, s_ in enumerate(wrapw(name, F(29, 'b'), pw - 64)): D.text((px + 62, y + 2 + k_ * 38), s_, font=F(29, 'b'), fill=INK)
            y += 38 * len(wrapw(name, F(29, 'b'), pw - 64))
            if size: D.text((px + 62, y + 2), size, font=F(26), fill=INK2); y += 36
            D.text((px + 62, y + 6), 'where:', font=F(25), fill=(150, 146, 140)); D.line((px + 160, y + 34, px + pw * 0.52, y + 34), fill=(190, 186, 180), width=2)
            D.text((px + pw * 0.55, y + 6), 'how:', font=F(25), fill=(150, 146, 140)); D.line((px + pw * 0.55 + 74, y + 34, px + pw, y + 34), fill=(190, 186, 180), width=2)
            y += 66
        return n0 + len(items)
    if COMMON:
        common.insert(5, ('mixed', 'Mixed-use front along the train', 'in every alternative; its shops and uses differ'))
        block('IN EVERY ALTERNATIVE', common, 1)
        y += 20; D.text((px, y), 'The white land is decided by each alternative (housing, public facilities,', font=F(28), fill=INK2); y += 38
        D.text((px, y), 'farmland, work, parks).', font=F(28), fill=INK2); y += 38
    else:
        n_ = block('THIS ALTERNATIVE', own, 1)
        block('COMMON TO EVERY ALTERNATIVE', common, n_)
    print('panel bottom', y, 'of', SH)
    os.makedirs(OUT, exist_ok=True); out = os.path.join(OUT, 'common_programme_base.png' if COMMON else f'alt{A["n"]}_{ALT}_programme_base.png'); sheet.save(out, dpi=(300, 300)); print('wrote', out); sys.exit(0)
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
        name = 'Main roads + train reserve (local streets inside each zone)'
    elif k == 'buffer':
        D.rectangle((px, y + 4, px + sw_, y + 44), fill=(255, 255, 255), outline=KEY_HATCH, width=2)
        for t_ in range(-44, sw_, 12): D.line((max(px, px + t_), y + 44 - max(0, -t_), min(px + sw_, px + t_ + 40), y + 4 + max(0, t_ + 40 - sw_)), fill=KEY_HATCH, width=3)
        name = KEY[k][0]
    else:
        D.rectangle((px, y + 4, px + sw_, y + 44), fill=KEY[k][1], outline=(255, 255, 255)); name = KEY[k][0]
    D.text((px + sw_ + 26, y + 2), name, font=F(29), fill=INK)
    D.text((px + pw - 330, y + 2), '%.2f' % (a / 1e6), font=F(29, 'm'), fill=INK, anchor='ra')
    D.text((px + pw, y + 2), '%d %%' % round(a / tot * 100), font=F(29, 'm'), fill=INK, anchor='ra'); y += 55
D.line((px, y + 4, px + pw, y + 4), fill=INK, width=2); y += 18
D.text((px, y), 'Planning area (our boundary)', font=F(30, 'b'), fill=INK)
D.text((px + pw - 330, y), '%.2f' % (tot / 1e6), font=F(30, 'b'), fill=INK, anchor='ra'); D.text((px + pw, y), '100 %', font=F(30, 'b'), fill=INK, anchor='ra'); y += 58
D.rectangle((px, y + 4, px + sw_, y + 44), fill=KEY['river'][1], outline=(255, 255, 255))
D.text((px + sw_ + 26, y + 2), '+ River park between the fence and the river (outside the base)', font=F(29), fill=INK)
D.text((px + pw - 330, y + 2), '%.2f' % (river_out.area / 1e6), font=F(29, 'm'), fill=INK, anchor='ra'); D.text((px + pw, y + 2), 'extra', font=F(29, 'm'), fill=INK, anchor='ra'); y += 54
D.rectangle((px, y + 4, px + sw_, y + 44), fill=KEY['civic'][1], outline=CIVIC_INK, width=4)
D.text((px + sw_ + 26, y + 2), '+ New school on a vacant plot in Las Gabias (outside the base)', font=F(29), fill=INK)
D.text((px + pw - 330, y + 2), '%.3f' % (SCHOOL.area / 1e6), font=F(29, 'm'), fill=INK, anchor='ra'); D.text((px + pw, y + 2), 'extra', font=F(29, 'm'), fill=INK, anchor='ra'); y += 54
pub = geo['civic'].area + geo['square'].area + SCHOOL.area
D.text((px, y + 2), 'Public land for the five towns in total (centre + square + school)', font=F(29, 'b'), fill=CIVIC_INK)
D.text((px + pw - 330, y + 2), '%.2f' % (pub / 1e6), font=F(29, 'b'), fill=CIVIC_INK, anchor='ra'); y += 74
# line symbols
for sym, txt in (('bld', 'Buildings: the existing situation (today + planned to 2040)'), ('blue', 'Planning area (open to civil use in this scenario)'), ('red', 'Air base that stays active (fence)'),
                 ('rwy', 'Runway axis between its thresholds (RD 118/2019)'), ('path', 'Foot + cycle links between the towns'),
                 ('train', 'Train line: our sketch (schematic, no stations fixed)'), ('metro', 'Planned metro extension (route in OpenStreetMap)'), ('river', 'Río Dílar'),
                 ('low', 'Aircraft height limit under 30 m above ground')):
    yy = y + 24
    if sym == 'bld': [D.rectangle((px + i * 23, yy - 12, px + i * 23 + 17, yy + 12), fill=(200, 198, 192), outline=(152, 148, 142), width=2) for i in range(3)]
    if sym == 'blue': D.line((px, yy, px + sw_, yy), fill=BLUE, width=8)
    if sym == 'red': D.line((px, yy, px + sw_, yy), fill=RED, width=8)
    if sym == 'rwy': [D.line((px + i * 24, yy, px + i * 24 + 14, yy), fill=(96, 92, 90), width=9) for i in range(3)]
    if sym == 'path': [D.ellipse((px + 6 + i * 18 - 5, yy - 5, px + 6 + i * 18 + 5, yy + 5), fill=PATH) for i in range(4)]
    if sym == 'train': [D.ellipse((px + 8 + i * 24 - 7, yy - 7, px + 8 + i * 24 + 7, yy + 7), fill=NAVY) for i in range(3)]
    if sym == 'river': D.line((px, yy, px + sw_, yy), fill=RIVER_BLUE, width=8)
    if sym == 'metro': D.line((px, yy, px + sw_, yy), fill=METRO_C, width=4)
    if sym == 'low': [D.line((px + i * 18, yy, px + i * 18 + 9, yy), fill=(110, 40, 36), width=4) for i in range(4)]
    D.text((px + sw_ + 26, y + 2), txt, font=F(29), fill=INK); y += 49
y += 26; D.line((px, y, px + pw, y), fill=(200, 196, 188), width=2); y += 30
D.text((px, y), 'PLANNING HYPOTHESIS — NOT A DESIGN', font=F(30, 'b'), fill=RED); y += 50
notes = ['Shares, positions and street lines are assumptions for discussion,',
         'measured on this diagram. No home, school or health centre here is',
         'cleared yet: Defence safety zones (a 300 m band in the 1981 BOE —',
         'still in force? to confirm), helicopter noise and the RD 118/2019',
         'height limits must be checked.',
         'Height limit drawn from our approximation of the RD 118/2019',
         'surfaces (data/ex21), not the legal value.',
         '',
         'Common to all alternatives: river park, streets continuing',
         'Churriana’s grid, foot + cycle links between the towns, a buffer to',
         'the base, ecological continuity from the town to the river.',
         '',
         'Each use is drawn as whole zones (gross areas, local streets inside).',
         ('River park and north-east employment: outlines drawn by us' if A['n'] == 1 else 'River park: outline drawn by us in Map Studio (Dec 2026),'),
         ('in Map Studio (Dec 2026); the park edge smoothed along the river.' if A['n'] == 1 else 'its edge smoothed along the river.'),
         '',
         'New base boundary: parallel to the runway axis, %d m from it (Dec' % round(RWY_DIST),
         '2026): the traced line turned about its midpoint, same area.',
         'Train line: our sketch, schematic; no stations fixed yet;',
         'drawn from today’s metro terminus (Armilla station).',
         'Shelters + apron in the planning area today: moved east (our scheme).',
         '',
         'Base: own 1:2500 base (OSM contributors, ODbL; IGN, CC BY 4.0).',
         'Planning boundary: our map, ±15 m. School plot: vacant on the',
         'PNOA aerial and in OSM + Catastro (traced ±3 m); ownership + zoning to check.',
         'EPSG:25830.']
for s in notes: D.text((px, y), s, font=F(26), fill=INK2); y += 34 if s else 18
y += 18; D.line((px, y, px + pw, y), fill=(200, 196, 188), width=2); y += 30
D.text((px, y), 'PROGRAMME (hypothesis)', font=F(30, 'b'), fill=INK2); y += 52
for k, h, t_ in A['programme']:
    if KEY[k][1]: D.rectangle((px, y + 8, px + 26, y + 34), fill=KEY[k][1])
    else: D.rectangle((px, y + 8, px + 26, y + 34), fill=(255, 255, 255), outline=KEY_HATCH, width=2)
    D.text((px + 44, y), h, font=F(28, 'b'), fill=INK); hw = D.textlength(h + '  ', font=F(28, 'b'))
    words = t_.split(); line_, xw, first = '', px + 44 + hw, True
    for wd in words:
        test = (line_ + ' ' + wd).strip()
        if D.textlength(test, font=F(27)) > (px + pw) - xw:
            D.text((xw, y + 1), line_, font=F(27), fill=INK2); y += 38; line_, xw = wd, px + 44
        else: line_ = test
    D.text((xw, y + 1), line_, font=F(27), fill=INK2); y += 50
rw = LineString(RWY); dmin = BND.distance(rw); dcc = unary_union([geo['civic'], geo['square']]).distance(rw)
y += 6; D.text((px, y), 'Runway axis → planning boundary %d m · → nearest civic block ≈ %d m · height limit < 30 m on %.2f km² of the site' % (round(RWY_DIST), round(dcc, -1), lowA / 1e6), font=F(25), fill=INK2); y += 40
print('panel bottom', y, 'of', SH)
os.makedirs(OUT, exist_ok=True)
out = os.path.join(OUT, f'alt{A["n"]}_{ALT}_landuse.png')
sheet.save(out, dpi=(300, 300), optimize=True)
json.dump({'alt': ALT, 'crs': 'EPSG:25830', 'planning_area_km2': round(tot / 1e6, 3),
           'uses_km2': {k: round(a / 1e6, 3) for k, a in rows}, 'height_limit_lt30m_km2': round(lowA / 1e6, 3),
           'river_park_outside_km2': round(river_out.area / 1e6, 3), 'school_km2': round(SCHOOL.area / 1e6, 3),
           'map_frame': [X0, Y0, X1, Y1], 'map_px': [MX, MY, MS]}, open(out.replace('.png', '.json'), 'w'), indent=1)
print('wrote', out)
