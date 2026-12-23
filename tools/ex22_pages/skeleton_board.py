"""Exercise 2.2 · URBAN SKELETON (שלד עירוני) board for the three alternatives (owner, 22 Dec 2026).
Layout chosen by the owner from Sasaki examples: one large map of the shared skeleton around the base (the city's green-blue
system, movement, centres and edges, as in Minsk Forest City's "connection to the existing natural system"), then the three
alternatives' skeletons as three small maps side by side (as in Changchun's three framework maps). Our own composition and
the atlas palette.
Real geometry: base, planning area, runway, Río Dílar, Genil, Monachil, streets, buildings, farmland, parks, town cores, the
planned metro L1 extension (data/vec, zones_alt1.json). The design lines (the town loop, the half, the berm, the belt, the
bike ring, the new metro routes, the green spine) are our planning hypothesis.

usage: [DARK=1] python3 tools/ex22_pages/skeleton_board.py <zones_alt1.json> <out dir> <font dir>
render: node tools/ex22_pages/group_icons_render.js <out dir> skel_
Not part of the site or of the tests."""
import os, sys, json, glob, math, html
import numpy as np
from shapely.geometry import shape, box, LineString, Point, Polygon, MultiPolygon
from shapely.ops import unary_union, substring

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'principles_base_stays.py'), encoding='utf-8').read()
_top = _src.split('# ---------------------------------------------------------------- svg helpers')[0]
__file__ = os.path.join(HERE, 'principles_base_stays.py')
exec(_top)                                                     # base, planning area, the half, train, park, front … (real site)
DARK = bool(os.environ.get('DARK'))
GREEN, GREEN2 = '#7E8B4A', '#97A15A'
W, H = 1600, 1400
BG = PAPER
FAB = '#DAD3C8'                                                # the built fabric
VEGA = '#E7E2CC'                                               # farmland and orchards
e = html.escape


def Tx(x, y, s, size=16, fill=INK, anchor='start', weight=700, ls=1.5, extra=''):
    return '<text x="%.1f" y="%.1f" font-size="%s" fill="%s" text-anchor="%s" font-weight="%s" letter-spacing="%s" %s>%s</text>' % (
        x, y, size, fill, anchor, weight, ls, extra, e(s))


class Frame:
    """a map window (EPSG:25830) drawn into a box on the board, north up"""
    def __init__(self, win, x, y, w):
        self.win = win; self.x, self.y = x, y
        x0, y0, x1, y1 = win.bounds; self.k = w / (x1 - x0); self.w, self.h = w, (y1 - y0) * self.k
        self.id = 'c%d' % id(self)

    def p(self, c):
        x0, y0, x1, y1 = self.win.bounds
        return self.x + (c[0] - x0) * self.k, self.y + (y1 - c[1]) * self.k

    def d(self, g, simp=0):
        from shapely import make_valid
        g = make_valid(g).intersection(self.win.buffer(200)) if not g.is_empty else g
        if simp: g = g.simplify(simp)
        out = []
        for q in getattr(g, 'geoms', [g]):
            if q.is_empty: continue
            if q.geom_type == 'Polygon':
                for r in [q.exterior] + list(q.interiors):
                    out.append('M' + 'L'.join('%.1f,%.1f' % self.p(c) for c in r.coords) + 'Z')
            elif q.geom_type in ('LineString', 'LinearRing'):
                out.append('M' + 'L'.join('%.1f,%.1f' % self.p(c) for c in q.coords))
            elif q.geom_type.startswith('Multi') or q.geom_type == 'GeometryCollection':
                out.append(self.d(q))
        return ''.join(out)

    def fill(self, g, col, op=1, simp=0, stroke='none', sw=0):
        return '<path d="%s" fill="%s" fill-opacity="%s" stroke="%s" stroke-width="%s" fill-rule="evenodd"/>' % (self.d(g, simp), col, op, stroke, sw)

    def line(self, g, col, sw, dash=None, op=1, cap='round'):
        return '<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-opacity="%s" stroke-linecap="%s" stroke-linejoin="round"%s/>' % (
            self.d(g), col, sw, op, cap, ' stroke-dasharray="%s"' % dash if dash else '')

    def open(self):
        return '<clipPath id="%s"><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f"/></clipPath><g clip-path="url(#%s)">' % (
            self.id, self.x, self.y, self.w, self.h, self.id)


def arrow_head(x, y, ang, col, s=9):
    a = math.radians(ang)
    pts = [(x + s * math.cos(a), y + s * math.sin(a)), (x + s * .8 * math.cos(a + 2.5), y + s * .8 * math.sin(a + 2.5)),
           (x + s * .8 * math.cos(a - 2.5), y + s * .8 * math.sin(a - 2.5))]
    return '<path d="M%s Z" fill="%s"/>' % (' L'.join('%.1f,%.1f' % q for q in pts), col)


def arrow_along(F, line, col, sw, at=1.0):
    """an arrowhead at the end of a line (map coordinates)"""
    c = np.array(line.coords); a, b = F.p(c[-2]), F.p(c[-1])
    return arrow_head(b[0], b[1], math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), col, sw * 2.6)


def glow(F, pt, r, col=CHART):
    x, y = F.p(pt)
    return ('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="url(#glow)"/>' % (x, y, r) +
            '<circle cx="%.1f" cy="%.1f" r="5" fill="%s" stroke="%s" stroke-width="2"/>' % (x, y, PAPER, INK))


def smooth_closed(pts, n=300):
    from scipy.interpolate import splprep, splev
    a = np.array(pts + pts[:1], float)
    tck, _ = splprep([a[:, 0], a[:, 1]], s=0, per=True)
    return LineString(np.array(splev(np.linspace(0, 1, n), tck)).T)


def smooth_open(pts, n=200):
    from scipy.interpolate import make_interp_spline
    a = np.array(pts, float); u = np.r_[0, np.cumsum(np.hypot(*np.diff(a, axis=0).T))]; u /= u[-1]
    return LineString(make_interp_spline(u, a, k=min(3, len(a) - 1))(np.linspace(0, 1, n)))


# ---------------------------------------------------------------- data (real)
REG = box(437700, 4106300, 446700, 4112400)                    # the large map: the base and its five towns
JW = box(440500, 4107750, 444600, 4111350)                     # the three small maps: the base and its edges
BIG = REG.buffer(300)
def loadw(fn, pred=lambda p: True, win=BIG):
    out = []
    for f in json.load(open(fn)).get('features', []):
        if not pred(f['properties']): continue
        g = transform(T, shape(f['geometry']))
        if g.intersects(win): out.append((f['properties'], g))
    return out
BLD = unary_union([g.buffer(0) for _, g in loadw(os.path.join(VEC, 'buildings_lite.json'))]).simplify(1.5).buffer(0)
if os.environ.get("BAU"): BLD = BLD.union(unary_union([Polygon(o["r"]).buffer(0) for o in __import__("json").load(open(os.environ["BAU"])) if len(o["r"]) > 3]))      # the 2040 houses count as present state (owner)
LU = loadw(os.path.join(VEC, 'landuse_overview.json'))
FARM = unary_union([g.buffer(0) for p, g in LU if p['lu'] in ('farmland', 'orchard', 'meadow', 'greenfield')])
GREENS = unary_union([g.buffer(0) for p, g in LU if p['lu'] in ('forest', 'grass', 'recreation_ground')] +
                     [g.buffer(0) for fn in glob.glob(os.path.join(VEC, 'parks', '*.json')) for _, g in loadw(fn)])
WAT = loadw(os.path.join(VEC, 'water.json'), lambda p: p.get('nm') in ('Río Dílar', 'Río Genil', 'Río. Genil', 'Río Monachil'))
RIVERS = {}
for p, g in WAT:
    RIVERS.setdefault(p['nm'].replace('Río. ', 'Río '), []).append(g)
RIVERS = {k: unary_union(v) for k, v in RIVERS.items()}
ROADS = loadw(os.path.join(VEC, 'streets_major.json'), lambda p: p.get('hw') in ('motorway', 'trunk', 'primary', 'secondary'))
MOTOR = unary_union([g for p, g in ROADS if p['hw'] in ('motorway', 'trunk')])
MAJOR = unary_union([g for p, g in ROADS if p['hw'] in ('primary', 'secondary')])
CORES = {f['properties']['nm']: transform(T, shape(f['geometry'])) for f in json.load(open(os.path.join(VEC, 'tour_towns.json')))['features']}
CC = {k: v.centroid for k, v in CORES.items()}
BC = BASE.centroid
INBASE = [g for g in getattr(BLD.intersection(BASE), 'geoms', [BLD.intersection(BASE)]) if g.area > 150]
OLD = unary_union(INBASE).centroid                             # where the base's own buildings stand

# ---------------------------------------------------------------- the shared skeleton (planning hypothesis)
order = sorted(CC, key=lambda k: math.atan2(CC[k].y - BC.y, CC[k].x - BC.x))
LOOP = smooth_closed([(CC[k].x + (CC[k].x - BC.x) * -.12, CC[k].y + (CC[k].y - BC.y) * -.12) for k in order])
DIL_IN = RIVERS['Río Dílar'].intersection(REG)
# green fingers: from the vega and the rivers into the base land (arrows, as in the Minsk diagram)
FINGERS = [smooth_open([(439300, 4108300), (440300, 4108700), (441250, 4109150)]),
           smooth_open([(440000, 4110900), (440800, 4110500), (441500, 4110050)]),
           smooth_open([(442900, 4106900), (442900, 4107500), (442800, 4108050)])]


# ---------------------------------------------------------------- the board
s = ['<defs><radialGradient id="glow"><stop offset="0" stop-color="%s" stop-opacity=".85"/><stop offset="1" stop-color="%s" stop-opacity="0"/></radialGradient>'
     '<pattern id="hatch" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="7" height="7" fill="%s"/>'
     '<path d="M0,0 V7" stroke="%s" stroke-width="2.2" stroke-opacity=".55"/></pattern></defs>' % (CHART, CHART, REDTINT, OXBLOOD)]
s.append('<rect width="%d" height="%d" fill="%s"/>' % (W, H, BG))
s.append(Tx(60, 66, 'THE THREE ALTERNATIVES · WHAT HOLDS THE CITY TOGETHER', 14, RED, 'start', 700, 2.4))
s.append(Tx(56, 128, 'URBAN SKELETON', 60, OXBLOOD, 'start', 700, 0))
s.append('<text x="1540" y="128" font-size="44" fill="%s" font-weight="600" style="font-family:PlexHe" direction="rtl" text-anchor="start">%s</text>' % (OXBLOOD, 'שלד עירוני'))
s.append(Tx(60, 162, 'movement · green & blue · centres · edges', 16, INK3, 'start', 500, .6))


def context(F, farm=True):
    o = [F.open(), '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (F.x, F.y, F.w, F.h, PAPER)]
    if farm: o.append(F.fill(FARM, VEGA, 1, 4))
    o.append(F.fill(GREENS, GREEN2, .45, 3))
    o.append(F.fill(BLD, FAB, 1))
    o.append(F.line(MAJOR, '#B9AFA4', 1.1))
    o.append(F.line(MOTOR, '#A0958A', 2.6))
    return ''.join(o)


def rivers(F, park=True, sw=3):
    o = []
    for nm, g in RIVERS.items():
        if park: o.append(F.line(g, GREEN, 18 if nm == 'Río Dílar' else 12, None, .55))
        o.append(F.line(g, LIGHTBLUE, sw + 1.5) + F.line(g, BLUEDEEP, .8, None, .6))
    return ''.join(o)


# ---- 1. the large map (A)
FA = Frame(REG, 60, 190, 980)
s.append(context(FA))
s.append(rivers(FA, True, 3))
s.append(FA.fill(BASE, 'url(#hatch)', 1, 0, OXBLOOD, 2))
for fg in FINGERS:
    s.append(FA.line(fg, GREEN, 9, None, .9) + arrow_along(FA, fg, GREEN, 7))
s.append(FA.line(TRACK, PAPER, 9) + FA.line(TRACK, BLUEDEEP, 5))
for nm, g in STN.items():
    x, y = FA.p(g.coords[0]); s.append('<circle cx="%.1f" cy="%.1f" r="6" fill="%s" stroke="%s" stroke-width="2.5"/>' % (x, y, PAPER, BLUEDEEP))
s.append(FA.line(LOOP, RED, 5))
for f in (.1, .35, .6, .85):
    a, b = LOOP.interpolate(f, normalized=True), LOOP.interpolate(f + .01, normalized=True)
    (x0, y0), (x1, y1) = FA.p(a.coords[0]), FA.p(b.coords[0])
    s.append(arrow_head(x1, y1, math.degrees(math.atan2(y1 - y0, x1 - x0)), RED, 13))
for k, c in CC.items():
    s.append(glow(FA, c.coords[0], 46))
s.append('</g>')
s.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="none" stroke="%s" stroke-width="1.5"/>' % (FA.x, FA.y, FA.w, FA.h, INK))
NAMEOFF = {'Armilla': (12, -14, 'start'), 'Churriana de la Vega': (0, -22, 'middle'), 'Las Gabias': (-14, 26, 'end'),
           'Alhendín': (14, 26, 'start'), 'Ogíjares': (14, -14, 'start')}
for k, c in CC.items():
    x, y = FA.p(c.coords[0]); dx, dy, an = NAMEOFF.get(k, (12, -12, 'start'))
    s.append(Tx(x + dx, y + dy, k.upper(), 14, INK, an, 700, 1.4, 'paint-order="stroke" stroke="%s" stroke-width="4"' % PAPER))
x, y = FA.p(BC.coords[0]); s.append(Tx(x, y + 5, 'THE AIR BASE', 15, OXBLOOD, 'middle', 700, 2, 'paint-order="stroke" stroke="%s" stroke-width="4"' % REDTINT))
x, y = FA.p(DIL_IN.interpolate(.22, normalized=True).coords[0])
s.append(Tx(x - 8, y, 'RÍO DÍLAR', 13, BLUEDEEP, 'end', 700, 2, 'paint-order="stroke" stroke="%s" stroke-width="4"' % PAPER))
gen = RIVERS.get('Río Genil')
if gen is not None and not gen.intersection(REG).is_empty:
    x, y = FA.p(gen.intersection(REG).representative_point().coords[0])
    s.append(Tx(x, y - 10, 'RÍO GENIL', 13, BLUEDEEP, 'middle', 700, 2, 'paint-order="stroke" stroke="%s" stroke-width="4"' % PAPER))
x, y = FA.p(TRACK.interpolate(.55, normalized=True).coords[0])
s.append(Tx(x, y - 14, 'METRO L1 · PLANNED', 12, BLUEDEEP, 'middle', 700, 1.6, 'paint-order="stroke" stroke="%s" stroke-width="4"' % PAPER))
x, y = FA.p(LOOP.interpolate(.73, normalized=True).coords[0])
x, y = min(FA.p(c) for c in LOOP.coords)
s.append(Tx(x - 10, y + 40, 'TOWN LOOP', 14, RED, 'end', 700, 2, 'paint-order="stroke" stroke="%s" stroke-width="4"' % PAPER))
mx = MOTOR.intersection(REG)
if not mx.is_empty:
    seg = max(getattr(mx, 'geoms', [mx]), key=lambda g: g.length)
    x, y = FA.p(seg.interpolate(.5, normalized=True).coords[0])
    s.append(Tx(x - 10, y, 'MOTORWAY · EDGE', 11, INK3, 'end', 700, 1.4, 'paint-order="stroke" stroke="%s" stroke-width="4"' % PAPER))
# north arrow + scale bar
nx, ny = FA.x + FA.w - 34, FA.y + 40
s.append('<path d="M%.1f,%.1f l9,24 l-9,-6 l-9,6 Z" fill="%s"/>' % (nx, ny - 18, INK) + Tx(nx, ny - 24, 'N', 13, INK, 'middle'))
sb = 1000 * FA.k; sx, sy = FA.x + 24, FA.y + FA.h - 26
s.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%d" fill="%s" fill-opacity=".85"/>' % (sx - 8, sy - 22, sb + 50, 34, PAPER))
s.append('<path d="M%.1f,%.1f h%.1f" stroke="%s" stroke-width="4"/>' % (sx, sy, sb, INK) + Tx(sx + sb + 8, sy + 5, '1 km', 12, INK, 'start', 600, .4))

# ---- the four layers (legend + what they mean), right of the large map
LX, LY = 1090, 210
s.append(Tx(LX, LY, 'THE SHARED SKELETON', 18, OXBLOOD, 'start', 700, 2))
s.append(Tx(LX, LY + 24, 'what all three alternatives build on', 13, INK3, 'start', 500, .4))
def key(y, sym, n, title, l1, l2):
    return (sym + '<circle cx="%d" cy="%d" r="13" fill="%s"/>' % (LX + 13, y - 6, RED) + Tx(LX + 13, y - 1, str(n), 14, PAPER, 'middle', 700, 0) +
            Tx(LX + 40, y, title, 16, INK, 'start', 700, 1.4) + Tx(LX + 40, y + 22, l1, 13, INK3, 'start', 500, .2) + Tx(LX + 40, y + 40, l2, 13, INK3, 'start', 500, .2))
SY = LY + 82
sym = lambda y, body: '<g transform="translate(%d %d)">%s</g>' % (LX + 400, y - 12, body)
s.append(key(SY, sym(SY, '<path d="M0,6 H70" stroke="%s" stroke-width="5"/><path d="M0,22 H70" stroke="%s" stroke-width="5"/>' % (RED, BLUEDEEP)),
             1, 'MOVEMENT', 'a loop that links the five towns,', 'the metro L1 extension, the main roads'))
SY += 92
s.append(key(SY, sym(SY, '<path d="M0,14 H70" stroke="%s" stroke-width="16" stroke-opacity=".55"/><path d="M0,14 H70" stroke="%s" stroke-width="4"/>' % (GREEN, LIGHTBLUE)),
             2, 'GREEN & BLUE', 'the Dílar and Genil with their parks;', 'green fingers from the vega into the base'))
SY += 92
s.append(key(SY, sym(SY, '<circle cx="35" cy="14" r="20" fill="url(#glow)"/><circle cx="35" cy="14" r="5" fill="%s" stroke="%s" stroke-width="2"/>' % (PAPER, INK)),
             3, 'CENTRES', 'the five town cores; new centres', 'grow at the stops and on the edge'))
SY += 92
s.append(key(SY, sym(SY, '<rect x="0" y="0" width="70" height="28" fill="url(#hatch)" stroke="%s" stroke-width="2"/>' % OXBLOOD),
             4, 'EDGES', 'the base fence and the motorway:', 'each alternative answers them differently'))
SY += 70
s.append('<path d="M%d,%d H1540" stroke="%s" stroke-width="1"/>' % (LX, SY, INK3))
for i, (a, b) in enumerate((('farmland & orchards (vega)', VEGA), ('built fabric', FAB), ('parks', GREEN2))):
    y = SY + 30 + i * 26
    s.append('<rect x="%d" y="%d" width="26" height="16" fill="%s"%s/>' % (LX, y - 13, b, ' fill-opacity=".6"' if b == GREEN2 else '') + Tx(LX + 38, y, a, 13, INK, 'start', 500, .2))

# ---- 2. the three alternatives (J)
PW, GAP, PY = 470, 35, int(FA.y + FA.h + 96)
s.append(Tx(60, PY - 50, 'THE SKELETON OF EACH ALTERNATIVE', 18, OXBLOOD, 'start', 700, 2))
s.append('<path d="M60,%d H1540" stroke="%s" stroke-width="1"/>' % (PY - 34, INK3))
PANELS = []
for i in range(3):
    PANELS.append(Frame(JW, 60 + i * (PW + GAP), PY, PW))


def stations_at(F, pts, col=BLUEDEEP):
    return ''.join('<circle cx="%.1f" cy="%.1f" r="5.5" fill="%s" stroke="%s" stroke-width="2.5"/>' % (*F.p(p.coords[0]), PAPER, col) for p in pts)


def small_glow(F, pts):
    return ''.join('<circle cx="%.1f" cy="%.1f" r="26" fill="url(#glow)"/>' % F.p(p.coords[0]) for p in pts)


# 1 · the base stays, we take half the land
F = PANELS[0]; o = [context(F)]
o.append(F.fill(BASE, 'url(#hatch)', 1, 0, OXBLOOD, 2) + F.fill(OURS, PAPER, 1))
o.append(F.fill(PARK, GREEN, .8) + rivers(F, False, 2.5))
o.append(F.fill(BERM, OLIVE, .85))
o.append(F.fill(FRONT, RED, .9))
o.append(small_glow(F, STATIONS[:2]))
o.append(F.line(TRAIN, BLUEDEEP, 4) + F.line(TO_GABIAS, BLUEDEEP, 4, '7 5') + F.line(L1_EAST, BLUEDEEP, 4))
o.append(stations_at(F, STATIONS))
o.append(F.line(FENCE, OXBLOOD, 3, '8 5'))
for f in (.25, .55, .85):                                      # Churriana's streets carry on into the half
    a = np.array(FRONT_LINE.interpolate(f, normalized=True).coords[0]); ln = LineString([a + v * 0 for v in [1]] + [tuple(a - np.array([0.13, 1]) * 260)])
    ln = LineString([tuple(a + np.array([0.05, 1]) * 120), tuple(a - np.array([0.13, 1]) * 260)])
    o.append(F.line(ln, RED, 3) + arrow_along(F, ln, RED, 3))
o.append('</g>')
PANELS[0].body = ''.join(o)

# 2 · all the base
F = PANELS[1]; o = [context(F)]
o.append(F.fill(BASE, PAPER, 1))
DPARK = RIVERS['Río Dílar'].buffer(110).intersection(BASE.buffer(500))
o.append(F.fill(DPARK, GREEN, .8) + rivers(F, False, 2.5))
SPINE_G = RWY.buffer(55, cap_style=1)
o.append(F.fill(SPINE_G, GREEN, .9))
for fg in FINGERS[:2]:
    fg2 = LineString(fg.coords).intersection(JW)
    if not fg2.is_empty: o.append(F.line(fg2, GREEN, 7, None, .9) + arrow_along(F, fg2, GREEN, 6))
# the metro: from the planned L1 along Churriana's edge, then south through the middle of the new neighbourhood to Las Gabias
mid = np.array(BASE.centroid.coords[0])
M2 = smooth_open([tuple(j), tuple(NEC + np.array([-40, -25])), (mid[0] - 300, mid[1] + 600), (mid[0] - 250, mid[1] - 200),
                  (mid[0] - 120, BASE.bounds[1] + 380), (mid[0] - 60, BASE.bounds[1] - 400)])
CEN2 = [M2.interpolate(f, normalized=True) for f in (.3, .55, .78)]
o.append(small_glow(F, CEN2 + [OLD]))
o.append(F.line(M2, BLUEDEEP, 4) + F.line(L1_EAST, BLUEDEEP, 4) + stations_at(F, CEN2))
o.append('<rect x="%.1f" y="%.1f" width="14" height="14" fill="%s" stroke="%s" stroke-width="2.5"/>' % (*(np.array(F.p(OLD.coords[0])) - 7), BURG, PAPER))
o.append(F.line(BASE.exterior, OXBLOOD, 1.5, '2 5', .7))
o.append('</g>')
PANELS[1].body = ''.join(o)

# 3 · rings: the base stays, a belt and a bike ring around it
F = PANELS[2]; o = [context(F)]
BELT = BASE.buffer(220).difference(BASE)
RING = BASE.buffer(430).exterior
o.append(F.line(BASE.buffer(900).exterior, INK3, 1, '4 5') + F.line(BASE.buffer(1400).exterior, INK3, 1, '4 5'))
o.append(F.fill(BELT, RED, .22) + F.fill(BASE, 'url(#hatch)', 1, 0, OXBLOOD, 2))
o.append(F.fill(RIVERS['Río Dílar'].buffer(110).intersection(BASE.buffer(1200)).difference(BASE.buffer(150)), GREEN, .8) + rivers(F, False, 2.5))
o.append(F.line(RING, PAPER, 7) + F.line(RING, CHART, 3.5, '9 6'))
ARC = BASE.buffer(120).exterior
MA = ARC.difference(RIVERS['Río Dílar'].buffer(330))
MA = max(getattr(MA, 'geoms', [MA]), key=lambda g: g.length)
CEN3 = [MA.interpolate(f, normalized=True) for f in (.3, .7)] + [ARC.interpolate(ARC.project(Point(441300, 4108900)))]
o.append(small_glow(F, CEN3))
o.append(F.line(MA, BLUEDEEP, 4) + F.line(L1_EAST, BLUEDEEP, 4) + stations_at(F, CEN3[:2]))
o.append('</g>')
PANELS[2].body = ''.join(o)

TITLES = [('1', 'THE BASE STAYS · WE TAKE HALF', ('metro on the new edge, a green hill', 'between train and base, the river park,', 'a shopping front on Churriana')),
          ('2', 'ALL THE BASE', ('the runway becomes a green spine,', 'the metro runs through the middle,', 'old base buildings kept as centres')),
          ('3', 'RINGS AROUND THE BASE', ('the base stays; a public belt hugs', 'the fence, a bike ring around it, the', 'metro on the belt, building grows outward'))]
for F, (n, t, lines) in zip(PANELS, TITLES):
    s.append(F.body)
    s.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="none" stroke="%s" stroke-width="1.5"/>' % (F.x, F.y, F.w, F.h, INK))
    s.append('<circle cx="%.1f" cy="%d" r="15" fill="%s"/>' % (F.x + 15, PY - 2 + F.h + 34, RED) + Tx(F.x + 15, PY - 2 + F.h + 40, n, 16, PAPER, 'middle', 700, 0))
    s.append(Tx(F.x + 42, PY + F.h + 38, t, 17, INK, 'start', 700, 1.6))
    for i, l in enumerate(lines):
        s.append(Tx(F.x + 42, PY + F.h + 62 + i * 19, l, 13, INK3, 'start', 500, .2))
H = int(PY + PANELS[0].h + 130)

HEF = os.environ.get('HE_FONT', '')
FONT_CSS = ("@font-face{font-family:PlexHe;src:url('file://%s') format('woff')}" % HEF if HEF else '') + ''.join("@font-face{font-family:Plex;src:url('file://%s') format('truetype');font-weight:%d}" % (os.path.join(FONTS, f), w)
                   for f, w in (('IBMPlexSans-Regular.ttf', 400), ('IBMPlexSans-Medium.ttf', 500), ('IBMPlexSans-SemiBold.ttf', 600), ('IBMPlexSans-SemiBold.ttf', 700)))
s[1] = '<rect width="%d" height="%d" fill="%s"/>' % (W, H, BG)
svg = '<svg width="%d" height="%d" viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg" style="font-family:Plex,sans-serif">%s</svg>' % (W, H, W, H, ''.join(s))
NAME = 'skel_board'
open(os.path.join(OUT, NAME + '.html'), 'w', encoding='utf-8').write(
    '<!doctype html><html><head><meta charset="utf-8"><style>%s*{margin:0;padding:0}body{width:%dpx;height:%dpx;overflow:hidden}</style></head><body>%s</body></html>' % (FONT_CSS, W, H, svg))
print(NAME + '.html', W, H)
