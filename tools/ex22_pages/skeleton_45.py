"""Exercise 2.2 · 45 urban-skeleton alternatives (owner, 22 Dec 2026): 15 for each planning-principles board —
  A the base stays, we take half · B all the base · C the base stays, rings around it.
The owner drew the first one by hand on the present-state map and gave the meaning of every colour; the same meanings are kept:
rose = car streets, purple = walking only, yellow = shops, lavender = public buildings round them, blue = the commercial front,
teal = offices and workplaces by the metro, light green = the hill, green = river park, red = metro (dashed = new).
The principles of each board stay in every alternative (river park, shopping front, metro, hill and fence / green spine on the old
runway and kept buildings / belt, bike ring, low to high); only the skeleton between them changes. New metro lines join the five
towns in all of them. Everything new is our planning hypothesis; base, river, streets, buildings, L1 and its seven stops are the
present state (present_layers.py). The fence, metro and strips of A are read off the owner's drawing.

usage: python3 -W ignore tools/ex22_pages/skeleton_45.py <zones_alt1.json> <present_layers out dir> <out dir> <font dir>
writes base.jpg, A01.html … C15.html, board_A/B/C.html and overlay/A01.svg … (same artboard as armilla_present.ai: paste in place)
Not part of the site or of the tests."""
import os, sys, json, math, random
import numpy as np
from shapely.geometry import shape, box, Point, LineString, Polygon, MultiLineString
from shapely.ops import transform, unary_union, substring
from shapely.affinity import rotate, scale, translate
from pyproj import Transformer
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); VEC = os.path.join(ROOT, 'data', 'vec')
ZONES, PRES, OUT, FONTS = sys.argv[1:5]; os.makedirs(os.path.join(OUT, 'overlay'), exist_ok=True)
T = Transformer.from_crs(4326, 25830, always_xy=True).transform
def load(fn): return [(f['properties'], transform(T, shape(f['geometry']))) for f in json.load(open(os.path.join(VEC, fn)))['features']]
X0, Y0, X1, Y1 = 440250, 4106530, 446350, 4112050                # everything we may need
WINS = {'A': (440560, 4106660, 445860, 4111610), 'B': (440560, 4106660, 445860, 4111610), 'C': (440330, 4106650, 446030, 4112050)}   # the window of each set
FX, FY, FW, FH = 437995, 4106430, 8410, 5940                     # the A1 sheet of present_layers.py
WIN = box(X0, Y0, X1, Y1)

INK, RED, CAR, WALK = '#29100C', '#992B2A', '#C2706C', '#9A5CC2'
SHOP, CIVIC, FRONTC, WORK, HILL = '#F6D66B', '#B7AEE0', '#9CC7EC', '#6F9C95', '#C6E3AE'
LAWN, TREE, TREE2, WATER, BIKE = '#CFE3B4', '#6E9A56', '#93B877', '#5E9FB8', '#5C8A3C'
HOMES = ('#EDB48F', '#F4CDB2', '#FAE5D6'); BAND = ('#FBE3D3', '#F2BF9F', '#E0926C')

# ---------------------------------------------------------------- present state
U = lambda gs: unary_union([g.buffer(0) if 'Polygon' in g.geom_type else g for g in gs if not isinstance(g, str)]) if gs else Polygon()
def cached(n, make):                                             # the slow unions, kept beside the output
    p = os.path.join(OUT, n + ".wkb"); from shapely import wkb
    if not os.path.exists(p): open(p, "wb").write(wkb.dumps(make()))
    return wkb.loads(open(p, "rb").read())
BASE = [g for p, g in load('base_edge.json') if p['k'] == 'base'][0].buffer(0)
RWY = shape(json.load(open(ZONES))['runway']); RL = LineString([RWY.coords[0], RWY.coords[-1]])
SM = load('south_metro.json'); L1 = [g for p, g in SM if p['k'] == 'track'][0]
STOPS = [L1.interpolate(L1.project(Point(s['xy']))) for s in json.load(open(os.path.join(HERE, 'metro_south_stops.json')))['stops']]
DIL = unary_union([g for p, g in load('water.json') if p.get('nm') == 'Río Dílar'])
from shapely.ops import linemerge
DIL = linemerge(DIL) if DIL.geom_type != 'LineString' else DIL
DIL = max(getattr(DIL, 'geoms', [DIL]), key=lambda g: g.length)
BLD = cached('BLD', lambda: unary_union([g.buffer(0) for _, g in load('buildings_lite.json') if g.intersects(WIN)]))
# houses the plans in force allow on Churriana's empty plots (projection to 2040); the owner counts them as present state and wants them on every map
BAU = [q for q in (Polygon(o['r']).buffer(0) for o in json.load(open(os.environ['BAU'])) if len(o['r']) > 3) if not q.is_empty and q.intersection(BASE).area < 1] if os.environ.get('BAU') else []
if BAU: BLD = unary_union([BLD] + BAU)
ROADS = cached('ROADS', lambda: unary_union([g for p, g in load('streets_major.json') if g.intersects(WIN)]))
TOWN = {'ARMILLA': (444620, 4111250), 'CHURRIANA': (442500, 4111500), 'LAS GABIAS': (441060, 4109840), 'ALHENDÍN': (442720, 4107180), 'OGÍJARES': (445440, 4108170)}
ARM, CHU, GAB, ALH, OGI = (444285, 4110991), (442924, 4111157), (440878, 4110287), (442875, 4106830), (445420, 4108420)
NW, N0, STIP = (441488, 4110347), (443554, 4110811), (443782, 4108124)
polys = lambda g: [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and not q.is_empty] if g.geom_type != 'GeometryCollection' else [q for h in g.geoms for q in polys(h)]
lin = lambda g: [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'LineString' and q.length > 1] if g.geom_type != 'GeometryCollection' else [q for h in g.geoms for q in lin(h)]
big = lambda g: max(polys(g), key=lambda q: q.area)


def S(*pts, n=90):
    """a smooth line through the points"""
    from scipy.interpolate import PchipInterpolator, make_interp_spline
    a = np.array(pts, float)
    if len(a) == 2: return LineString(a)
    u = np.r_[0, np.cumsum(np.hypot(*np.diff(a, axis=0).T) ** .5)]; f = make_interp_spline(u, a, k=2 if len(a) == 3 else 3, bc_type=None if len(a) == 3 else 'natural')
    return LineString(f(np.linspace(0, u[-1], n)))
L = lambda *p: LineString(p)
def at(c, r, deg): return c[0] + r * math.cos(math.radians(deg)), c[1] + r * math.sin(math.radians(deg))
disc = lambda c, r: Point(c).buffer(r, 48)
ring = lambda c, r: LineString(Point(c).buffer(r, 48).exterior.coords)
def ell(c, a, b, deg=0): return rotate(scale(Point(c).buffer(1, 48), a, b), deg, origin=c)
def sq(c, a, b, deg=0): return rotate(box(c[0] - a, c[1] - b, c[0] + a, c[1] + b), deg, origin=c)
def grid(c, deg, sx, sy, n=22):
    g = [L((c[0] + i * sx, c[1] - 4000), (c[0] + i * sx, c[1] + 4000)) for i in range(-n, n + 1)] + [L((c[0] - 4000, c[1] + i * sy), (c[0] + 4000, c[1] + i * sy)) for i in range(-n, n + 1)]
    return rotate(MultiLineString(g), deg, origin=c)
def polar(c, dr=115, n=18, off=0):
    o = [ring(c, r) for r in range(dr * 2, 3400, dr)]
    for k, (a, b) in enumerate(((0, 700), (700, 1400), (1400, 3400))):
        m = n * 2 ** k; o += [L(at(c, a, off + 360 / m * i), at(c, b, off + 360 / m * i)) for i in range(m)]
    return MultiLineString(o)
def near(cs, make):
    """a fabric of its own round each centre"""
    o = []
    for c in cs:
        cell = box(c[0] - 4000, c[1] - 4000, c[0] + 4000, c[1] + 4000)
        for q in cs:
            if q == c: continue
            m = ((c[0] + q[0]) / 2, (c[1] + q[1]) / 2); d = math.degrees(math.atan2(q[1] - c[1], q[0] - c[0]))
            cell = cell.intersection(rotate(box(m[0] - 9000, m[1] - 9000, m[0], m[1] + 9000), d, origin=m))
        o += lin(make(c).intersection(cell)) + lin(cell.exterior.intersection(WIN))
    return MultiLineString(o)
def arc(c, r, a, b, n=40): return LineString([at(c, r, a + (b - a) * i / n) for i in range(n + 1)])


# ---------------------------------------------------------------- the fixed parts of the three boards
def px(ix, iy): return 440878 + (ix - 352) * 4.687, 4110287 - (iy - 385) * 4.69      # the owner's drawing → metres
FT, FB = px(907, 279), px(892, 760); FENCE = L((FT[0] + 2, FT[1] + 200), (FB[0] - 4, FB[1] - 200))
WEST = big(BASE.intersection(Polygon([(440000, 4106000), (440000, 4112000), FENCE.coords[0], FENCE.coords[-1], (FB[0] - 40, 4106000)])))
KEEP = big(BASE.difference(WEST.buffer(.5)))
strip = lambda a, b: WEST.intersection(FENCE.buffer(b, cap_style=2).difference(FENCE.buffer(a, cap_style=2)))
FL = L((N0[0] - 60, N0[1] + 5), (443378, 4110742), (443350, 4108590))                  # metro along the fence
NE = L(NW, N0)
RIV = substring(DIL, *sorted((DIL.project(Point(441400, 4110850)), DIL.project(Point(443820, 4107980)))))
EDGE_R = L(*[c for c in BASE.exterior.coords][:0] or [(0, 0), (1, 1)])
PARK0 = big(RIV.buffer(95).difference(BLD.buffer(12)).buffer(-14).buffer(14))
def under(site, x):
    q = site.intersection(L((x, 4100000), (x, 4120000))); return q.bounds[1], q.bounds[3]
def frame(site, xa, xb):
    def P(u, v):
        x = xa + (xb - xa) * u; lo, hi = under(site, min(max(x, xa + 4), xb - 4)); return x, hi + (lo - hi) * v
    return P
PA, PB0 = frame(WEST, 441500, 443400), frame(BASE, 441500, 444140)
def PB(u, v):
    if u <= .84: return PB0(u, v)
    a = PB0(.84, v); f = (u - .84) / .16; b = (444020 - 185 * v, 4110665 - 2380 * v); return a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
HULL = BASE.convex_hull; HC = (HULL.centroid.x, HULL.centroid.y)
def arcline(d):
    """round the base at d metres, from the river in the north-west over the north and east to the south tip"""
    e = LineString(HULL.buffer(d, 32).exterior.coords); a, b = e.project(Point(at(NW, d, 170))), e.project(Point(at(STIP, d, -45))); n = 240
    if b < a: b += e.length
    pts = [e.interpolate((a + (b - a) * i / n) % e.length) for i in range(n + 1)]; q = LineString(pts)
    if q.centroid.x < HC[0] - 200 or q.length < 3500:
        a, b = a + e.length if a < b else a, b; pts = [e.interpolate((a + (b - a) * i / n) % e.length) for i in range(n + 1)]; q = LineString(pts)
    return q
ARC = {}
def R(t, d):
    d = max(d, 1); ARC.setdefault(d, arcline(d)); return ARC[d].interpolate(t, normalized=True).coords[0]
def RA(t0, t1, d): R(.5, d); return substring(ARC[max(d, 1)], t0, t1, normalized=True)
_r = [tuple(c) for c in RL.coords]; _r = sorted(_r, key=lambda c: -c[1])
_u = np.subtract(_r[1], _r[0]) / RL.length
SPL = L(tuple(np.array(_r[0]) - _u * 230), tuple(np.array(_r[1]) + _u * 330)); SPINE = SPL.buffer(62, cap_style=1).intersection(BASE)
KEPTB = unary_union([q for q in polys(BLD.intersection(BASE)) if q.area > 350 and q.distance(Point(443930, 4110150)) < 420]); KC = (443905, 4110190)
BB = {'east': S(ARM, (444330, 4110500), (444170, 4109700), (443960, 4108500), (443800, 4108020)), }

# metro networks: every one reaches the five towns
SE = (443830, 4108000)
M_USER = [FL, S((443350, 4108590), (443270, 4108200), (443060, 4107500), ALH), S(ARM, (444300, 4110400), (444130, 4109400), (443960, 4108500), SE, (443400, 4107500), ALH), S(SE, (444500, 4108060), OGI)]
M_LOOP = [FL, S((443350, 4108590), (443270, 4108200), (443060, 4107500), ALH), S(ALH, (443700, 4107100), (444700, 4107500), OGI), S(OGI, (445650, 4109300), (445200, 4110400), ARM)]
M_RING = [FL, S((443350, 4108590), (443270, 4108200), (443060, 4107500), ALH), S(GAB, (440900, 4109300), (441300, 4108000), ALH), S(ALH, (443700, 4107100), (444700, 4107500), OGI), S(OGI, (445650, 4109300), (445200, 4110400), ARM)]
M_Y = [FL, S((443350, 4108590), (443450, 4108300), SE, (444600, 4108000), OGI), S((443450, 4108300), (443200, 4107500), ALH), S(OGI, (445300, 4109500), ARM)]
M_RIVER = [FL, S(GAB, (441250, 4110080), (441750, 4109780), (442450, 4109240), (443000, 4108700), (443480, 4108250), SE, (444600, 4107960), OGI), S((443480, 4108250), (443200, 4107500), ALH), S(OGI, (445300, 4109500), ARM)]


class D:
    """one alternative"""
    def __init__(s, name, **k):
        s.name = name; s.centres = []; s.cars = []; s.walks = []; s.greens = []; s.works = []; s.fine = None; s.metro = M_USER; s.stops = []; s.stars = []
        s.arrows = []; s.shops = []; s.civics = []; s.region = None; s.bikes = []; s.homes = []; s.__dict__.update(k)


def curve(a, b, k):
    """from a to b, bowed to one side by k of its length"""
    m = ((a[0] + b[0]) / 2 - (b[1] - a[1]) * k, (a[1] + b[1]) / 2 + (b[0] - a[0]) * k); return S(a, m, b)
A, B, C = [], [], []
P = PA
FA = math.degrees(math.atan2(N0[1] - NW[1], N0[0] - NW[0]))                 # Churriana's edge
gate = lambda P, *us: [L(np.add(P(u, 0), (-20, 260)), np.add(P(u, 0), (0, 40))) for u in us]     # Churriana's streets carry on

# ================================================================ A · half the base
c = px(680, 427)
A.append(D('The sun', shops=[disc(c, 200)], civics=[disc(c, 394)], cars=[curve(c, P(0, .1), .12), curve(c, P(.27, 0), .05), curve(c, P(.62, 0), -.1), curve(c, P(.97, .01), -.14), L(c, P(1, .52)), L(c, P(1, .93)), curve(c, P(.13, 1), -.05)],
      walks=[curve(c, P(0, .8), .08), L(c, P(.42, 0)), L(c, P(.8, 0)), curve(c, P(1, .22), .07), curve(c, P(1, .72), -.12), L(c, P(.5, 1)), ring(c, 640)], fine=polar(c, 120, 16), stars=[c], arrows=gate(P, .27, .62)))
c1, c2 = P(.33, .40), P(.80, .36)
A.append(D('Two hearts', shops=[disc(c1, 215), disc(c2, 90)], civics=[disc(c2, 260), disc(c1, 300)], cars=[ring(c1, 430), ring(c2, 430), curve(P(.05, 0), P(.02, .9), .1), L(at(c1, 430, 100), P(.28, 0)), L(at(c2, 430, 100), P(.75, 0)), L(at(c2, 430, -70), P(.9, 1))],
      walks=[curve(c1, c2, .12), curve(c1, c2, -.12), L(c1, P(.3, 1)), L(c2, P(.62, 1)), L(c2, P(1, .36)), L(c1, P(0, .4)), L(c2, P(1, .8))], fine=near([c1, c2], lambda c: polar(c, 118, 14)), stars=[c1, c2], metro=M_LOOP, arrows=gate(P, .28, .75)))
cs = [P(.835, v) for v in (.13, .43, .74)]
A.append(D('String of pearls', shops=[disc(q, 95) for q in cs], civics=[disc(q, 205) for q in cs], cars=[L(q, (q[0] + 400, q[1])) for q in cs] + [curve(cs[0], P(.03, .08), .07), curve(cs[1], P(.18, .98), .09), curve(cs[2], P(.56, 1), .05), S(P(.82, 0), *cs, P(.84, .97))],
      walks=[curve(cs[0], P(.08, .8), .1), curve(cs[1], P(.40, 1), .06), S(P(.62, 0), P(.6, .4), P(.62, 1)), S(P(.34, 0), P(.34, .5), P(.33, 1))], fine=grid(P(.5, .4), 1.5, 128, 96), stars=cs, metro=M_USER, arrows=gate(P, .34, .62, .86)))
c = P(.52, .10)
fing = [Polygon([P(u - .05, 1.02), P(u + .06, 1.02), P(u + .035 + d, v), P(u - .005 + d, v)]).buffer(-20).buffer(35) for u, d, v in ((.17, .03, .35), (.38, .05, .36), (.60, .05, .34), (.80, .03, .32))]
A.append(D('Green fingers', greens=fing, shops=[ell(c, 330, 95, FA)], civics=[ell(P(.52, .17), 560, 215, FA)], cars=[S(P(0, .28), P(.3, .24), P(.6, .24), P(1, .22)), S(P(.08, .3), P(.05, .7), P(.06, 1)), S(P(.31, .25), P(.28, .6), P(.27, .98)), S(P(.52, .25), P(.51, .6), P(.49, .98)), S(P(.75, .24), P(.71, .6), P(.70, .98)), S(P(.93, .23), P(.92, .6), P(.92, .95))],
      walks=[S(P(.2, .3), P(.18, .6), P(.17, 1)), S(P(.43, .3), P(.40, .6), P(.38, 1)), S(P(.65, .3), P(.62, .6), P(.60, 1)), S(P(.84, .3), P(.82, .6), P(.80, 1)), S(P(.03, .62), P(.4, .62), P(.7, .6), P(1, .58))], fine=grid(c, 4, 118, 92), stars=[c], metro=M_RIVER, arrows=gate(P, .31, .52, .75)))
ld = [.10, .26, .42, .58, .74, .90]
A.append(D('The ladder', shops=[S(P(.06, .34), P(.5, .30), P(.94, .24)).buffer(52, cap_style=1)], civics=[S(P(.02, .34), P(.5, .30), P(.98, .24)).buffer(140, cap_style=2)], cars=[L(np.add(P(u, 0), (0, 0)), P(u - .02, .99)) for u in ld],
      walks=[S(P(.02, .34), P(.5, .30), P(1, .24)), S(P(.12, .68), P(.5, .62), P(1, .48)), S(P(.4, .9), P(.65, .85), P(1, .74))] + [L(P(u + .08, 0), P(u + .065, .97)) for u in ld[:-1]], fine=grid(P(.5, .3), 2, 105, 84), stars=[P(.42, .31)], metro=M_LOOP, arrows=gate(P, *ld)))
c = P(.55, .36); gc = [rotate(Point(c[0] + i * 330, c[1] + j * 330), FA, origin=c) for i in range(-4, 5) for j in range(-6, 5)]
gc = [q.coords[0] for q in gc if WEST.buffer(-130).contains(q)]
A.append(D('Superblocks', shops=[sq(c, 165, 165, FA)] + [disc(q, 42) for q in gc if Point(q).distance(Point(c)) > 250], civics=[sq(c, 330, 330, FA)] + [disc(q, 85) for q in gc if Point(q).distance(Point(c)) > 480], cars=lin(rotate(MultiLineString([L((c[0] + (i + .5) * 330, c[1] - 3000), (c[0] + (i + .5) * 330, c[1] + 3000)) for i in range(-5, 5)] + [L((c[0] - 3000, c[1] + (i + .5) * 330), (c[0] + 3000, c[1] + (i + .5) * 330)) for i in range(-7, 5)]), FA, origin=c)),
      walks=[rotate(L((c[0] - 2500, c[1] + i * 660), (c[0] + 2500, c[1] + i * 660)), FA, origin=c) for i in (-2, -1, 0, 1)] + [rotate(L((c[0] + i * 660, c[1] - 2500), (c[0] + i * 660, c[1] + 2500)), FA, origin=c) for i in (-2, -1, 0, 1)], fine=translate(grid(c, FA, 110, 110), 0, 0), stars=[c], metro=M_RING))
c = P(.52, .42); sp_ = lambda f, a=30, b=1040, m=2.6: LineString([at(c, a + (b - a) * i / 300, f - 360 * m * i / 300) for i in range(301)]); spi = sp_(150)
A.append(D('The spiral', shops=[substring(spi, 0, .26, normalized=True).buffer(62)], civics=[substring(spi, .27, .56, normalized=True).buffer(80)], cars=[spi], walks=[L(at(c, 60, a), at(c, 2600, a)) for a in (165, 105, 45, -15, -62, -120)], fine=MultiLineString([sp_(150 + 90 * k, 30, 2600, 2.6 * 2570 / 1010) for k in (1, 2, 3)] + [sp_(150, 30, 2600, 2.6 * 2570 / 1010)] + [L(at(c, x, a), at(c, y, a)) for x, y, m in ((0, 330, 12), (330, 800, 24), (800, 2600, 48)) for a in np.arange(0, 360, 360 / m)]), stars=[c], metro=M_Y, arrows=gate(P, .33, .72)))
c = P(.90, .075)
A.append(D('The fan', shops=[disc(c, 270).difference(disc(c, 90)), disc(c, 60)], civics=[disc(c, 480)], cars=[S(c, at(c, 900, a), at(c, 2600, a + 3)) for a in (194, 211, 228, 246, 262)] + [arc(c, 860, 188, 272)], walks=[S(c, at(c, 900, a), at(c, 2600, a + 3)) for a in (202.5, 219.5, 237, 254)] + [arc(c, 480, 185, 275), arc(c, 1300, 188, 268), arc(c, 1740, 188, 262)], fine=polar(c, 122, 24), stars=[c], metro=M_USER, arrows=gate(P, .3, .6)))
edge = LineString([P(u, 1) for u in np.linspace(.0, 1, 60)]).simplify(40)
off = lambda d: S(*[tuple(np.add(P(u, 1), np.array([.62, .78]) * d)) for u in np.linspace(-.02, 1, 7)])
A.append(D('River terraces', shops=[substring(off(760), .30, .62, normalized=True).buffer(80)], civics=[substring(off(760), .2, .72, normalized=True).buffer(170)], cars=[off(300), off(760), off(1230), S(P(.12, 0), P(.17, .6), P(.2, 1)), S(P(.5, 0), P(.55, .5), P(.56, .97))], walks=[off(140), off(530), off(1000), off(1500), S(P(.3, 0), P(.36, .5), P(.38, 1)), S(P(.72, 0), P(.76, .5), P(.78, 1))],
      fine=MultiLineString([off(d) for d in range(120, 2400, 105)] + [translate(L((0, 0), (1900, 2390)), 439900 + i * 150, 4108000 + (0 if i < 0 else 0)) for i in range(0, 28)]), stars=[off(760).interpolate(.46, normalized=True).coords[0]], metro=M_RIVER, arrows=gate(P, .12, .5)))
c = P(.5, .44)
A.append(D('Car-free island', shops=[sq(c, 150, 150, 45)], civics=[disc(c, 470).difference(disc(c, 300))], greens=[disc(c, 300).difference(sq(c, 175, 175, 45))], cars=[ring(c, 520), L(at(c, 520, 165), P(0, .3)), L(at(c, 520, 100), P(.4, 0)), L(at(c, 520, 40), P(.93, 0)), L(at(c, 520, -20), P(1, .6)), L(at(c, 520, -60), P(.9, .97)), L(at(c, 520, -130), at(c, 900, -130))], walks=[L(at(c, 520, a), at(c, 520, a + 180)) for a in (0, 30, 60, 90, 120, 150)] + [L(at(c, 520, 70), P(.62, 0)), L(at(c, 520, -40), P(1, .86)), L(at(c, 520, 200), P(.05, 1)), ring(c, 300)], fine=polar(c, 125, 18), stars=[c], metro=M_RING, arrows=gate(P, .4, .62)))
wv = S(P(-.02, .5), P(.16, .22), P(.36, .62), P(.58, .22), P(.76, .58), P(1.02, .30), n=160); wc = [P(.19, .55), P(.365, .30), P(.58, .55), P(.765, .26)]
A.append(D('The wave', shops=[disc(wc[1], 130), disc(wc[2], 130)], civics=[disc(wc[1], 235), disc(wc[2], 235)], greens=[disc(wc[0], 150), disc(wc[3], 190)], cars=[wv, S(P(.76, .58), P(.86, .75), P(.95, .97)), S(P(.36, .62), P(.4, .8), P(.42, 1)), S(P(.58, .22), P(.6, .1), P(.6, 0)), S(P(.16, .22), P(.17, .1), P(.18, 0))], walks=[translate(wv, 40, -330), translate(wv, -20, 250), L(P(.365, 0), P(.36, 1)), L(P(.765, 0), P(.76, 1)), S(P(.58, .3), P(.57, .7), P(.55, 1))], fine=MultiLineString([translate(wv, 0, d) for d in range(-2200, 1300, 105)] + [L(P(u, -.2), P(u, 1.1)) for u in np.arange(.03, 1, .062)]), stars=wc[1:3], metro=M_LOOP, arrows=gate(P, .18, .6)))
c = P(.56, .38); qs = [P(.30, .33), P(.80, .17), P(.40, .78), P(.82, .62)]
A.append(D('The cross', shops=[S(P(.30, .43), c, P(.82, .32)).buffer(48), L(at(c, 330, 92), at(c, 420, -88)).buffer(48)], civics=[sq(c, 300, 300, FA)], greens=[sq(q, 85, 65, FA) for q in qs], cars=[S(P(0, .5), P(.3, .43), c, P(.82, .32), P(1.02, .29)), S(P(.55, -.05), c, P(.56, 1.05))], walks=[ring(q, 210) for q in qs] + [L(qs[0], P(.25, 0)), L(qs[1], P(.8, 0)), L(qs[2], P(.42, 1)), L(qs[3], P(.86, 1)), L(qs[0], qs[2]), L(qs[1], qs[3]), L(qs[3], P(1, .6)), L(qs[1], P(1, .12))], fine=grid(c, FA, 122, 98), stars=[c], metro=M_Y, arrows=gate(P, .25, .55, .8)))
c = P(.55, .42); cp = ell(c, 520, 300, -38)
A.append(D('Central park', greens=[cp], shops=[ell(P(.62, .10), 330, 75, FA), disc(P(.93, .5), 80)], civics=[ell(c, 660, 430, -38).difference(cp.buffer(18))], cars=[LineString(ell(c, 690, 462, -38).exterior.coords), L(P(.12, 0), P(.27, .5)), L(P(.62, 0), P(.62, .1)), L(P(1, .3), P(.85, .32)), L(P(.90, .97), P(.80, .66)), S(P(.27, .5), P(.2, .75), P(.16, 1))], walks=[L(at(c, 700, a), at(c, 700, a + 180)) for a in (20, 80, 140)] + [L(P(.36, 0), c), L(c, P(.52, 1)), S(c, P(.85, .75), P(1, .92))], fine=polar(c, 122, 18, 9), stars=[P(.62, .10)], metro=M_RIVER, arrows=gate(P, .12, .36, .62)))
rib = S(P(.0, .12), P(.3, .30), P(.62, .46), P(.97, .88)); rp = lambda t: rib.interpolate(t, normalized=True).coords[0]
veN = [curve(rp(t), P(u, 0), .10) for t, u in ((.10, .20), (.26, .40), (.42, .60), (.58, .80), (.74, .97))]; veS = [curve(rp(t), P(u, 1), -.10) for t, u in ((.16, .16), (.34, .36), (.52, .54), (.70, .72))]
A.append(D('The leaf', shops=[substring(rib, .28, .62, normalized=True).buffer(62)], civics=[substring(rib, .2, .72, normalized=True).buffer(165)], cars=veN[::1] + veS, walks=[rib, translate(rib, 150, 330), translate(rib, -110, -260)], fine=MultiLineString([translate(rib, d * .35, d) for d in range(-1500, 1500, 100)] + [translate(curve(P(.3, .3), P(.5, 0), .1), i * 130, -i * 95) for i in range(-9, 14)] + [translate(curve(P(.3, .3), P(.3, 1), -.1), i * 130, -i * 95) for i in range(-9, 14)]), stars=[rp(.45)], metro=M_USER, arrows=gate(P, .2, .6)))
vs = [(P(.17, .38), 270), (P(.44, .30), 330), (P(.80, .17), 300), (P(.62, .68), 280), (P(.86, .60), 235)]
A.append(D('Five villages', homes=[disc(q, r) for q, r in vs], greens=['REST'], shops=[disc(q, r * .24) for q, r in vs], civics=[disc(q, r * .48) for q, r in vs], cars=[S(P(0, .1), vs[0][0], vs[1][0], vs[2][0], P(1, .1)), S(vs[1][0], vs[3][0], vs[4][0], P(1, .65)), S(vs[2][0], P(.85, .4), vs[4][0])], walks=[ring(q, r) for q, r in vs] + [curve(vs[0][0], vs[3][0], -.12), L(vs[1][0], P(.42, 0)), L(vs[2][0], P(.78, 0)), L(vs[3][0], P(.6, 1)), L(vs[0][0], P(.16, 1)), L(vs[4][0], P(.9, 1))], fine=near([q for q, _ in vs], lambda c: polar(c, 62, 12)), stars=[q for q, _ in vs], metro=M_RING, arrows=gate(P, .42, .78)))

# ================================================================ B · all the base
P = PB; J1 = (443610, 4110850)
def star(c, *k): return [S(J1, ((J1[0] + c[0]) / 2 + 80, (J1[1] + c[1]) / 2), c), S(c, ((c[0] + 443300) / 2 - 60, 4108700), (443130, 4107800), ALH), S(GAB, (441250, 4110080), ((441250 + c[0]) / 2, (4110060 + c[1]) / 2), c), S(c, (444000, 4109100), (444600, 4108700), OGI)]
def thru(c, loop=True): return [S(J1, ((J1[0] + c[0]) / 2 + 60, (J1[1] + c[1]) / 2), c, ((c[0] + 443300) / 2, 4108800), (443180, 4107900), ALH)] + ([S(ALH, (443700, 4107100), (444700, 4107500), OGI), S(OGI, (445650, 4109300), (445200, 4110400), ARM)] if loop else [])
def ringb(): return [S(J1, P(.70, .22), P(.45, .28), P(.30, .55), P(.45, .92), P(.68, .84), P(.80, .5), P(.82, .2), J1), S(P(.55, .97), (443000, 4107900), ALH), S(P(.80, .5), (444500, 4109100), OGI), S(GAB, (441300, 4110080), P(.22, .55), P(.30, .55))]
EA = lambda v: P(.97, v)
c = P(.52, .42)
B.append(D('The big sun', shops=[disc(c, 230)], civics=[disc(c, 450)], cars=[curve(c, q, k) for q, k in ((P(.0, .2), .08), (P(.36, 0), .05), (P(.74, 0), -.06), (EA(.30), .05), (EA(.62), .05), (P(.86, .96), -.05), (P(.52, 1), .05), (P(.22, 1), -.06))] + [ring(c, 900)], walks=[L(c, q) for q in (P(.18, 0), P(.55, 0), P(.93, .06), EA(.46), P(.70, .97), P(.36, 1), P(.08, .9))] + [ring(c, 620), ring(c, 1250)], fine=polar(c, 125, 20), stars=[c], metro=star(c), arrows=gate(P, .18, .36, .55)))
c1, c2 = P(.50, .45), P(.90, .55)
B.append(D('Runway park city', greens=[SPL.buffer(125)], shops=[L(P(.70, .16), P(.66, .72)).buffer(44), disc(c2, 70)], civics=[L(P(.70, .1), P(.66, .8)).buffer(120, cap_style=2), disc(c2, 150)], cars=[S(P(.04, 0), P(.35, .12), P(.62, .12), P(1, .12)), S(P(.1, .95), P(.35, .5), P(.66, .42), P(1, .45)), S(P(.4, 1), P(.5, .75), P(.66, .7), P(1, .75)), S(P(.60, 0), P(.57, .5), P(.55, 1)), S(P(.915, .05), P(.90, .5), P(.89, .97))], walks=[L(P(.70, .05), P(.66, .92)), L(P(.845, .03), P(.80, .95)), S(P(.02, .5), P(.35, .3), P(.66, .27), P(1, .28)), S(P(.28, 1), P(.45, .62), P(.66, .56), P(1, .6)), L(P(.32, 0), P(.30, 1))], fine=grid(c1, 2, 126, 98), stars=[P(.68, .42), c2], metro=thru(P(.60, .5))))
g5 = [P(.03, .4), P(.42, .04), P(.90, .07), P(.94, .88), P(.50, .95)]; c = P(.52, .45)
B.append(D('Five gates', shops=[disc(c, 170)] + [disc(q, 75) for q in g5], civics=[disc(c, 330)] + [disc(q, 165) for q in g5], cars=[curve(c, q, .04) for q in g5] + [curve(g5[i], g5[(i + 1) % 5], .10) for i in range(5)], walks=[curve(g5[i], g5[(i + 2) % 5], .05) for i in range(5)] + [ring(c, 520)], fine=near([c] + g5, lambda q: polar(q, 122, 14)), stars=[c] + g5, metro=star(c)))
c = P(.50, .45); pk = ell(c, 620, 470, 20)
B.append(D('Park in the ring', greens=[pk], civics=[ell(c, 800, 650, 20).difference(pk.buffer(16))], shops=[arc(c, 640, 60, 150).buffer(60).difference(pk.buffer(16)), arc(c, 640, -80, -20).buffer(60).difference(pk.buffer(16))], cars=[LineString(ell(c, 830, 680, 20).exterior.coords)] + [L(at(c, 800, a), at(c, 2600, a)) for a in (172, 130, 95, 48, 12, -28, -62, -100)], walks=[L(at(c, 740, a), at(c, 740, a + 180)) for a in (0, 60, 120)] + [L(at(c, 800, a), at(c, 2400, a)) for a in (150, 112, 70, 30, -8, -45, -80)] + [LineString(ell(c, 1200, 1050, 20).exterior.coords)], fine=polar(c, 122, 20, 6), stars=[at(c, 690, 105), at(c, 690, -50)], metro=ringb()))
c = P(.76, .42); ew = S(P(-.02, .5), P(.3, .45), P(.55, .42), c, P(1.02, .42))
B.append(D('Green cross', greens=[ew.buffer(80)], shops=[ell(P(.655, .30), 120, 190, 0), ell(P(.655, .60), 120, 170, 0)], civics=[disc(c, 520).difference(ew.buffer(95)).difference(SPINE.buffer(12))], cars=[translate(ew, 0, 330), translate(ew, 0, -330), L(P(.56, 0), P(.52, 1)), L(P(.93, .02), P(.90, .97)), L(P(.22, 0), P(.2, 1))], walks=[ew, L(P(.39, 0), P(.36, 1)), translate(ew, 0, 620), translate(ew, 0, -700), ring(c, 520)], fine=grid(c, 3, 120, 100), stars=[c], metro=thru(P(.62, .45))))
c1, c2 = P(.33, .40), P(.70, .62)
B.append(D('Twin towns', shops=[disc(c1, 200), disc(c2, 200)], civics=[disc(c1, 380), disc(c2, 380)], greens=[S(P(.56, -.02), P(.50, .4), P(.40, 1.02)).buffer(85)], cars=[ring(c1, 560), ring(c2, 560), S(c1, P(.5, .55), c2), L(at(c1, 560, 80), P(.36, 0)), L(at(c1, 560, 170), P(0, .3)), L(at(c1, 560, -90), P(.32, 1)), L(at(c2, 560, 75), P(.76, 0)), L(at(c2, 560, 10), EA(.6)), L(at(c2, 560, -60), P(.84, 1))], walks=[L(at(c1, 560, a), at(c1, 560, a + 180)) for a in (15, 75, 135)] + [L(at(c2, 560, a), at(c2, 560, a + 180)) for a in (45, 105, 165)] + [S(P(.56, 0), P(.50, .4), P(.40, 1)), L(at(c2, 560, 45), P(.95, .12))], fine=near([c1, c2], lambda q: polar(q, 124, 16)), stars=[c1, c2], metro=[S(J1, P(.76, .2), c2, (443330, 4108300), (443130, 4107700), ALH), S(GAB, (441300, 4110080), c1, P(.5, .55), c2, (444450, 4108900), OGI)]))
c = P(.50, .40); W = 400
gc = [rotate(Point(c[0] + i * W, c[1] + j * W), FA, origin=c).coords[0] for i in range(-5, 7) for j in range(-6, 5)]; gc = [q for q in gc if BASE.buffer(-150).contains(Point(q)) and SPINE.distance(Point(q)) > 90]
B.append(D('Superblocks', shops=[sq(c, W / 2, W / 2, FA)] + [disc(q, 46) for q in gc if math.dist(q, c) > 250], civics=[sq(c, W * 1.0, W * 1.0, FA)] + [disc(q, 95) for q in gc if math.dist(q, c) > 580], cars=lin(rotate(MultiLineString([L((c[0] + (i + .5) * W, c[1] - 4000), (c[0] + (i + .5) * W, c[1] + 4000)) for i in range(-6, 7)] + [L((c[0] - 4000, c[1] + (i + .5) * W), (c[0] + 4000, c[1] + (i + .5) * W)) for i in range(-7, 5)]), FA, origin=c)), walks=[rotate(L((c[0] - 4000, c[1] + i * W), (c[0] + 4000, c[1] + i * W)), FA, origin=c) for i in (-4, -2, 0, 1)] + [rotate(L((c[0] + i * W, c[1] - 4000), (c[0] + i * W, c[1] + 4000)), FA, origin=c) for i in (-2, 0, 2)], fine=grid(c, FA, W / 3, W / 3), stars=[c], metro=star(c)))
ml = S(P(.90, 0), P(.62, .20), P(.45, .42), P(.48, .72), P(.66, .97)); mp = lambda t: ml.interpolate(t, normalized=True).coords[0]
B.append(D('Metro city', shops=[ml.buffer(58, cap_style=2)], civics=[ml.buffer(150, cap_style=2)], cars=[ml.parallel_offset(230, 'left'), ml.parallel_offset(330, 'right')] + [L(mp(t), q) for t, q in ((.25, P(.45, 0)), (.40, P(.02, .5)), (.62, P(.2, 1)), (.45, EA(.4)), (.72, EA(.7)))], walks=[ml.parallel_offset(640, 'right')] + [L(mp(t), q) for t, q in ((.33, P(.22, 0)), (.52, P(.08, 1)), (.75, P(.36, 1)), (.33, EA(.25)), (.58, EA(.56)))], fine=MultiLineString([q for d in range(100, 1700, 104) for s in ('left', 'right') for q in lin(ml.parallel_offset(d, s))] + [L(mp(t), tuple(np.add(mp(t), np.array([math.cos(a), math.sin(a)]) * (k if k * math.cos(a) < 0 else k * .34)))) for t in np.arange(.03, 1, .045) for k in (-1700, 1700) for a in [math.atan2(*(np.subtract(mp(t + .01), mp(t - .01)))[::-1]) + math.pi / 2]] + [L(P(u, -.1), P(u, 1)) for u in (.72, .78, .84, .90, .95)]), stars=[mp(.3), mp(.52), mp(.78)], metro=[S(J1, *[mp(t) for t in (.2, .4, .6, .8)], (443250, 4108100), ALH), S(GAB, (441300, 4110080), P(.2, .5), mp(.5), P(.8, .6), (444500, 4108900), OGI)]))
nk = LineString(ell(P(.50, .42), 840, 560, -28).exterior.coords); nc = [nk.interpolate(t / 8, normalized=True).coords[0] for t in range(8)]
B.append(D('The necklace', shops=[disc(q, 95) for q in nc], civics=[disc(q, 190) for q in nc[::2]], works=[disc(q, 190) for q in nc[1::2]], greens=[disc(P(.50, .45), 260)], cars=[nk] + [L(q, at(P(.50, .45), 2600, math.degrees(math.atan2(q[1] - P(.50, .45)[1], q[0] - P(.50, .45)[0])))) for q in nc], walks=[curve(nc[i], nc[(i + 3) % 8], .12) for i in range(8)], fine=polar(P(.50, .45), 124, 16), stars=nc[::2], metro=ringb()))
c = P(.76, .45)
B.append(D('Terminal avenue', shops=[SPL.buffer(150).difference(SPL.buffer(72)).intersection(BASE)], civics=[SPL.buffer(265).difference(SPL.buffer(158)).intersection(BASE)], cars=[L(P(u, 0), P(u - .02, 1)) for u in (.14, .36, .56, .93)] + [S(P(0, .16), P(.4, .14), P(1, .12)), S(P(.12, .9), P(.45, .55), P(1, .5)), S(P(.42, .95), P(.6, .82), P(1, .8))], walks=[SPL.parallel_offset(110, 'left'), SPL.parallel_offset(110, 'right'), S(P(.03, .55), P(.45, .34), P(1, .30)), S(P(.27, 1), P(.5, .72), P(1, .66)), L(P(.25, 0), P(.23, 1)), L(P(.46, 0), P(.44, 1))], fine=grid(c, 3, 112, 90), stars=[SPL.interpolate(t, normalized=True).coords[0] for t in (.12, .5, .88)], metro=thru(P(.60, .5))))
wg = [ell(P(.40, .30), 700, 400, 12), ell(P(.52, .74), 560, 270, -40), ell(P(.90, .27), 170, 430, 6), ell(P(.90, .70), 130, 330, 6)]; body = L(P(.735, .0), P(.715, .95))
c1, c2 = P(.50, .30), P(.905, .30)
B.append(D('The butterfly', shops=[ell(P(.40, .30), 230, 120, 12), ell(P(.52, .74), 190, 90, -40)], civics=[ell(P(.40, .30), 434, 248, 12), ell(P(.52, .74), 347, 167, -40)], cars=[LineString(q.exterior.coords) for q in wg] + [body, L(P(.715, .5), P(1, .5)), S(P(.03, .62), P(.4, .56), P(.72, .5))], walks=[LineString(scale(q, .62, .62).exterior.coords) for q in wg[:2]] + [L(P(.40, 0), P(.37, 1)), L(P(.20, 0), P(.18, 1)), L(P(.57, 0), P(.54, 1))], fine=near([P(.42, .3), P(.54, .76), P(.9, .4)], lambda q: polar(q, 118, 16)), stars=[P(.40, .30), P(.52, .74)], metro=[S(J1, P(.72, .3), P(.66, .72), (443250, 4108100), ALH), S(GAB, (441300, 4110080), P(.3, .42), P(.70, .5), P(.95, .5), (444600, 4109000), OGI)]))
c = P(.56, .46)
B.append(D('Spider web', shops=[disc(c, 150)], civics=[disc(c, 330)], cars=[Polygon([at(c, r, a) for a in range(10, 370, 40)]).exterior for r in (560, 1150)] + [L(c, at(c, 2600, a)) for a in range(10, 370, 80)], walks=[Polygon([at(c, r, a) for a in range(10, 370, 40)]).exterior for r in (330, 850, 1450)] + [L(c, at(c, 2600, a)) for a in range(50, 370, 80)], fine=MultiLineString([L(*[at(c, r, a) for a in range(10, 371, 40)]) for r in range(230, 3000, 115)] + [L(at(c, 330, a), at(c, 3000, a)) for a in range(10, 370, 10)]), stars=[c], metro=star(c)))
fg = [S(P(u, 1.02), P(u + .08, .6), P(u + .2 + i * .02, .22 + .02 * i)).buffer(62) for i, u in enumerate((.13, .30, .47, .62))]
c = P(.62, .10)
B.append(D('Green fingers', greens=fg, shops=[ell(P(.45, .10), 480, 80, FA)], civics=[ell(P(.45, .12), 760, 190, FA)], cars=[S(P(0, .25), P(.4, .22), P(.75, .16), P(1, .14))] + [S(P(u, 1), P(u + .09, .6), P(u + .19, .21)) for u in (.05, .22, .39, .55)] + [S(P(.93, .1), P(.91, .5), P(.88, .97)), S(P(.76, .97), P(.74, .5), P(.79, .16))], walks=[S(P(u, 1), P(u + .08, .6), P(u + .2, .22)) for u in (.13, .30, .47, .62)] + [S(P(.06, .75), P(.4, .55), P(.7, .5), P(1, .45)), S(P(.35, .85), P(.6, .75), P(1, .72))], fine=MultiLineString([S(P(u, 1.1), P(u + .085, .6), P(u + .195, .2), P(u + .22, -.05)) for u in np.arange(-.3, .95, .058)] + [S(P(-.02, v + .12), P(.4, v + .02), P(1.02, v - .06)) for v in np.arange(.02, 1.2, .062)]), stars=[P(.45, .10), KC], metro=[S(J1, P(.70, .24), P(.35, .27), (441300, 4110050), GAB), S(P(.70, .24), P(.70, .6), (443330, 4108300), (443100, 4107600), ALH), S(P(.70, .5), (444400, 4109100), OGI)]))
c = KC
B.append(D('The old base heart', shops=[disc(c, 260).difference(KEPTB.buffer(12)).intersection(BASE)], civics=[disc(c, 450)], cars=[S(c, at(c, 1100, a), at(c, 2900, a + 6)) for a in (176, 194, 212, 232, 252)] + [arc(c, 1000, 165, 268), arc(c, 1900, 172, 246)], walks=[S(c, at(c, 1100, a), at(c, 2900, a + 6)) for a in (185, 203, 222, 242, 262)] + [arc(c, 650, 160, 275), arc(c, 1450, 168, 255), arc(c, 2250, 175, 232)], fine=polar(c, 124, 28), stars=[c], metro=[S(ARM, (444150, 4110650), c, P(.70, .55), (443330, 4108300), (443100, 4107600), ALH), S(GAB, (441300, 4110060), P(.35, .42), P(.70, .30), c), S(c, (444600, 4109700), OGI)]))
vs = [(P(.13, .35), 270), (P(.36, .25), 340), (P(.60, .18), 290), (P(.38, .72), 270), (P(.60, .62), 340), (P(.885, .56), 180)]
B.append(D('Six villages', homes=[disc(q, r) for q, r in vs], greens=['REST'], shops=[disc(q, r * .24) for q, r in vs], civics=[disc(q, r * .48) for q, r in vs], works=[disc(P(.76, .86), 190)], cars=[S(P(0, .1), vs[0][0], vs[1][0], vs[2][0], KC, P(1, .12)), S(vs[1][0], vs[3][0], vs[4][0], vs[5][0], P(1, .56)), S(vs[2][0], P(.64, .4), vs[4][0], P(.76, .86))], walks=[ring(q, r) for q, r in vs] + [curve(vs[0][0], vs[3][0], -.12), curve(vs[1][0], vs[4][0], .1), L(vs[3][0], P(.34, 1)), L(vs[1][0], P(.36, 0)), L(vs[2][0], P(.6, 0)), L(vs[5][0], KC), L(vs[5][0], P(.76, .86))], fine=near([q for q, _ in vs], lambda c: polar(c, 64, 12)), stars=[q for q, _ in vs[:5]], metro=[S(J1, P(.66, .1), vs[4][0], P(.70, .88), (443300, 4108100), ALH), S(GAB, (441300, 4110060), vs[0][0], P(.36, .45), vs[4][0], P(.9, .6), (444600, 4108950), OGI)]))

# ================================================================ C · rings around the base
side0 = max(__import__('shapely.ops', fromlist=['split']).split(box(X0 - 500, Y0 - 500, X1 + 500, Y1 + 500), LineString([(441000, 4113500)] + [c for c in sorted(DIL.coords, key=lambda c: -c[1])] + [(448500, 4104500)])).geoms, key=lambda g: g.intersection(BASE).area)
E1, E5 = arcline(1), arcline(500)
def V(t, d):
    a, b = (np.array(e.interpolate(t, normalized=True).coords[0]) for e in (E1, E5)); return tuple(a + (b - a) * d / 500)
def var(f): return Polygon([V(t, f(t)) for t in np.linspace(0, 1, 181)] + [HC]).buffer(0).union(HULL)
offs = lambda *d: [HULL.buffer(q, 32) for q in d]
half = lambda t0, t1, g: g.intersection(Polygon([HC] + [tuple(np.add(HC, np.subtract(V(t, 900), HC) * 3)) for t in np.linspace(t0, t1, 40)]).buffer(0))
TG = {'GAB': .02, 'CHU': .27, 'ARM': .47, 'OGI': .84, 'ALH': .985}
MR = [S(*[R(t, 95) for t in np.linspace(0, 1, 14)], n=200)]
def out(*k):
    o = {'GAB': S(R(.0, 95), (441150, 4110420), GAB), 'ARM': S(R(.47, 95), (444330, 4110700), ARM), 'OGI': S(R(.86, 95), (444500, 4108450), OGI), 'ALH': S(R(1, 95), (443500, 4107600), ALH), 'CHU': S(R(.25, 95), (442880, 4110900), CHU),
         'SO': S(ALH, (443700, 4107100), (444700, 4107500), OGI), 'EA': S(OGI, (445650, 4109300), (445200, 4110400), ARM), 'SG': S(GAB, (440900, 4109300), (441300, 4108000), ALH)}
    return MR + [o[q] for q in k]
RIVW = [S((441420, 4110250), (441750, 4109780), (442450, 4109240), (443000, 4108700), (443480, 4108250), SE)]
M5 = out('GAB', 'CHU', 'ARM', 'OGI', 'ALH')
TP = {'GAB': (440960, 4110180), 'CHU': (442760, 4111187), 'ARM': (444560, 4111060), 'OGI': (445420, 4108420), 'ALH': (442875, 4106830)}
spoke = lambda t, d=1100, a=160: S(R(t, a), R(t, (a + d) / 2), R(t, d))
nd = lambda ts, d=95, r=95: [disc(R(t, d), r) for t in ts]
five = [.04, .27, .47, .72, .97]
def Cd(name, **k): C.append(D(name, **k))
Cd('Five gates', shops=nd(five, 130, 120), civics=nd(five, 130, 270), cars=[S(R(t, 130), R(t, 500), TP[k]) for t, k in zip((.04, .27, .47, .84, .985), TP)], walks=[RA(0, 1, 150)], stars=[R(t, 130) for t in five], metro=M5)
Cd('Sunrise', rings=[disc((HC[0] + 130, HC[1] + 60), q) for q in (1740, 2010, 2290)], shops=nd([.12, .37, .62], 130, 80), civics=nd([.12, .37, .62], 130, 170), cars=[spoke(t, 1250) for t in np.linspace(.06, .96, 10)], walks=[spoke(t, 900) for t in np.linspace(.105, .915, 9)] + [RA(0, 1, 420)], stars=[R(.37, 130)], metro=M5)
Cd('Three loops', shops=[RA(.18, .42, 180).buffer(38)], civics=[RA(.44, .60, 180).buffer(45), RA(.05, .16, 180).buffer(45)], works=[RA(.64, .92, 180).buffer(42)], cars=[RA(0, 1, 640)] + [spoke(t, 640) for t in (.1, .3, .5, .7, .9)], walks=[RA(0, 1, 300), RA(0, 1, 960)] + [spoke(t, 960) for t in (.2, .4, .6, .8)], stars=[R(.3, 180), R(.52, 180)], metro=out('GAB', 'ARM', 'OGI', 'ALH', 'SO', 'EA'))
ec = R(.80, 420)
Cd('East town', rings=[half(.44, 1, g) for g in offs(330, 700, 1200)], shops=[disc(ec, 150)], civics=[disc(ec, 300)], cars=[L(ec, at(ec, 1300, a)) for a in (84, 40, -5, -60)] + [RA(.55, 1, 420), L(ec, R(.80, 110))], walks=[ring(ec, 480), RA(.0, .55, 150)] + [L(ec, at(ec, 1100, a)) for a in (62, 18, -30, 105)], stars=[ec], metro=out('GAB', 'ARM', 'ALH') + [S(R(.78, 95), ec, (444900, 4108650), OGI), S(OGI, (445500, 4109400), (445000, 4110400), ARM)], fine=polar(ec, 105, 16))
al = np.linspace(.05, .95, 9)
Cd('Pearl string', rings=[U([disc(R(t, 130), q) for t in al[::2]]) for q in (300, 540, 760)], shops=nd(al[0::3], 130, 105), civics=nd(al[1::3], 130, 130), works=nd(al[2::3], 130, 120), cars=[RA(0, 1, 330)] + [spoke(t, 900, 330) for t in al[1::3]], walks=[RA(0, 1, 150)] + [spoke(t, 330) for t in al], stars=[R(t, 150) for t in al[0::3]], metro=M5)
fv = [Polygon([R(t - .035, 40), R(t + .035, 40), R(t + .035, 1150), R(t - .035, 1150)]) for t in (.13, .34, .60, .78, .93)]
Cd('Green rays', greens=fv + [RIV.buffer(210).difference(BASE.buffer(8))], shops=nd([.235, .47, .69], 140, 95), civics=nd([.235, .47, .69], 140, 185), cars=[spoke(t, 1100) for t in (.05, .235, .47, .69, .86)], walks=[spoke(t, 1300, 40) for t in (.13, .34, .60, .78, .93)] + [RA(0, 1, 250)], stars=[R(t, 140) for t in (.235, .47, .69)], metro=out('GAB', 'CHU', 'ARM', 'OGI', 'ALH', 'SG'))
cr = [R(t, 980) for t in (.12, .27, .44, .60, .76, .90)]
Cd('The crown', rings=offs(620, 860, 1130), shops=[disc(q, 85) for q in cr], civics=[RA(.08, .94, 980).buffer(45)], cars=[RA(.02, .97, 980)] + [S(R(t, 150), R(t, 560), R(t, 980)) for t in (.12, .27, .44, .60, .76, .90)], walks=[RA(0, 1, 200), RA(0, 1, 560)], stars=cr, metro=out('GAB', 'CHU', 'ARM', 'OGI', 'ALH', 'EA'))
Cd('Two crescents', rings=[var(lambda t: q * math.sin(math.pi * min(t / .56, 1)) + q * 1.0 * math.sin(math.pi * max((t - .56) / .44, 0)) + 40) for q in (430, 780, 1150)], shops=[Polygon(list(RA(.10, .52, 40).coords) + list(RA(.18, .44, 260).coords)[::-1])], civics=[Polygon(list(RA(.06, .56, 45).coords) + list(RA(.14, .48, 430).coords)[::-1])], greens=[Polygon(list(RA(.58, 1, 20).coords) + list(RA(.66, .96, 520).coords)[::-1]), RIV.buffer(170).difference(BASE.buffer(8))], cars=[RA(.06, .56, 480)] + [spoke(t, 1150, 300) for t in (.16, .31, .46, .86)], walks=[RA(.55, 1, 300), RA(.1, .52, 230)] + [spoke(t, 900) for t in (.235, .39, .70, .78, .93)], stars=[R(.31, 150)], metro=out('GAB', 'CHU', 'ARM', 'OGI', 'ALH', 'SO'))
Cd('Each side its job', rings=[var(lambda t: q * (.55 if t < .44 else .8 if t < .605 else 1.15)) for q in (330, 680, 1020)], shops=[RA(.03, .44, 130).buffer(62, cap_style=2)], civics=[RA(.45, .60, 130).buffer(85, cap_style=2)], works=[RA(.61, .97, 130).buffer(72, cap_style=2)], cars=[RA(0, 1, 250)] + [spoke(t, 950, 250) for t in (.08, .25, .445, .605, .80, .97)], walks=[RA(0, 1, 60)] + [spoke(t, 700, 60) for t in (.16, .35, .53, .70, .89)], stars=[R(.25, 130), R(.525, 130), R(.80, 130)], metro=M5)
LP = [(list(ell(((R(t, 130)[0] + TP[k][0]) / 2, (R(t, 130)[1] + TP[k][1]) / 2), max(math.dist(R(t, 130), TP[k]) / 2, 330), 300, math.degrees(math.atan2(TP[k][1] - R(t, 130)[1], TP[k][0] - R(t, 130)[0]))).exterior.coords), R(t, 130)) for t, k in zip((.05, .27, .47, .84, .98), TP)]; lp = [LineString(l) for l, _ in LP]
Cd('The clover', rings=[U([scale(Polygon(l), f, f, origin=o) for l, o in LP]) for f in (.42, .72, 1)], shops=nd([.05, .27, .47, .84, .98], 130, 80), civics=nd([.05, .27, .47, .84, .98], 130, 160), cars=lp, walks=[RA(0, 1, 150)] + [L(R(t, 130), TP[k]) for t, k in zip((.05, .27, .47, .84, .98), TP)], stars=[TP[k] for k in TP], metro=out('GAB', 'CHU', 'ARM', 'OGI', 'ALH', 'SG', 'SO', 'EA'))
Cd('Market belt', rings=offs(330, 560, 800), shops=[RA(.02, .98, 150).buffer(46)], civics=nd([.15, .37, .52, .70, .87], 150, 145), cars=[RA(0, 1, 380)] + [spoke(t, 800, 380) for t in (.08, .27, .46, .62, .79, .95)], walks=[RA(0, 1, 150)] + [spoke(t, 620, 150) for t in np.linspace(.05, .97, 14)], stars=[R(t, 150) for t in (.15, .37, .52, .70, .87)], metro=out('GAB', 'CHU', 'ARM', 'OGI', 'ALH'))
Cd('The stairs', rings=[var(lambda t: q * (.5, .8, 1.1)[int(t * 5.999) % 3]) for q in (330, 700, 1060)], shops=nd([.25, .43, .75], 280, 90), civics=nd([.25, .43, .75], 280, 190), cars=[RA(0, 1, 500)] + [spoke(k / 6, 1200) for k in range(1, 6)], walks=[RA(0, 1, 160)] + [spoke((k + .5) / 6, 1200) for k in range(6)], stars=[R(t, 280) for t in (.25, .43, .75)], metro=M5)
Cd('Civic crown', rings=[BASE.minimum_rotated_rectangle.intersection(HULL.buffer(10)).union(HULL.simplify(260)).buffer(q, join_style=2, mitre_limit=2.2) for q in (300, 560, 820)], civics=[RA(.04, .97, 170).buffer(78)], shops=nd(np.linspace(.08, .94, 9), 170, 52), cars=[RA(0, 1, 330)] + [spoke(t, 1100, 330) for t in (.13, .30, .47, .64, .84)], walks=[RA(0, 1, 170)] + [spoke(t, 650, 60) for t in np.linspace(.08, .94, 9)], stars=[R(t, 170) for t in np.linspace(.08, .94, 9)[::2]], metro=out('GAB', 'CHU', 'ARM', 'OGI', 'ALH', 'EA'))
sc = (444010, 4107820)
Cd('South gate', rings=[var(lambda t: 60 + q * t ** 1.3) for q in (420, 860, 1330)], shops=[disc(sc, 150)], civics=[disc(sc, 310)], works=[RA(.66, .90, 130).buffer(60)], cars=[S(sc, (443500, 4107450), ALH), S(sc, (444700, 4107900), OGI), S(sc, R(.90, 260), R(.70, 260), R(.5, 260)), L(sc, (444300, 4106950))], walks=[RA(0, 1, 150), ring(sc, 480), S(sc, (443250, 4108450), (442350, 4109180), (441650, 4109820))], stars=[sc], metro=out('GAB', 'CHU', 'ARM') + [S(R(.98, 95), sc, ALH), S(sc, (444700, 4107800), OGI)], fine=polar(sc, 105, 16))
kn = [(R(t, d), r) for t, d, r in ((.06, 160, 100), (.17, 520, 70), (.27, 170, 110), (.37, 560, 75), (.47, 180, 110), (.57, 520, 75), (.66, 170, 95), (.75, 520, 105), (.84, 170, 95), (.93, 480, 80))]
Cd('Constellation', rings=[U([disc(q, r * f) for q, r in kn]) for f in (1.6, 2.7, 3.7)], shops=[disc(q, r * .5) for q, r in kn], civics=[disc(q, r) for q, r in kn], cars=[L(kn[i][0], kn[i + 2][0]) for i in range(0, 8, 2)] + [L(kn[i][0], TP[k]) for i, k in ((0, 'GAB'), (2, 'CHU'), (4, 'ARM'), (7, 'OGI'), (9, 'ALH'))], walks=[L(kn[i][0], kn[i + 1][0]) for i in range(9)] + [L(kn[i][0], kn[i + 2][0]) for i in range(1, 8, 2)], stars=[q for q, _ in kn], metro=M5)

# ---------------------------------------------------------------- drawing
class Pen:
    def __init__(s, x0, y1, k): s.x0, s.y1, s.k = x0, y1, k
    def p(s, c): return (c[0] - s.x0) * s.k, (s.y1 - c[1]) * s.k
    def d(s, g):
        f = lambda r, z: 'M' + 'L'.join('%.1f,%.1f' % s.p(c) for c in r.coords) + z
        return ''.join(f(q, '') if q.geom_type in ('LineString', 'LinearRing') else ''.join(f(r, 'Z') for r in [q.exterior] + list(q.interiors)) if q.geom_type == 'Polygon' else s.d(q) if hasattr(q, 'geoms') else '' for q in getattr(g, 'geoms', [g]) if not q.is_empty)
    def fill(s, g, col, op=1, st='none', sw=0, dash=''):
        return '' if g.is_empty else '<path d="%s" fill="%s" fill-opacity="%s" fill-rule="evenodd" stroke="%s" stroke-width="%.2f"%s/>' % (s.d(g), col, op, st, sw * s.k, ' stroke-dasharray="%s"' % ' '.join('%.1f' % (float(v) * s.k) for v in dash.split()) if dash else '')
    def line(s, g, col, w, dash='', op=1):
        return '' if g.is_empty else '<path d="%s" fill="none" stroke="%s" stroke-width="%.2f" stroke-opacity="%s" stroke-linecap="%s" stroke-linejoin="round"%s/>' % (s.d(g), col, w * s.k, op, 'butt' if dash else 'round', ' stroke-dasharray="%s"' % ' '.join('%.1f' % (float(v) * s.k) for v in dash.split()) if dash else '')
    def dot(s, c, r, fill, st='none', sw=0): x, y = s.p(c); return '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" stroke="%s" stroke-width="%.1f"/>' % (x, y, r * s.k, fill, st, sw * s.k)
    def head(s, l, col, z):
        a, b = np.array(s.p(l.coords[-2])), np.array(s.p(l.coords[-1])); u = (b - a) / (np.linalg.norm(b - a) + 1e-9); n = np.array([-u[1], u[0]]); z *= s.k
        return '<path d="M%.1f,%.1fL%.1f,%.1fL%.1f,%.1f" fill="none" stroke="%s" stroke-width="%.1f" stroke-linecap="round" stroke-linejoin="round"/>' % (*(b - u * z + n * z * .8), *b, *(b - u * z - n * z * .8), col, z * .42)
    def star(s, c, r):
        x, y = s.p(c); r *= s.k
        return ''.join('<path d="M%.1f,%.1fL%.1f,%.1f" stroke="%s" stroke-width="%.1f" stroke-linecap="round"/>' % (x - r * math.cos(a), y - r * math.sin(a), x + r * math.cos(a), y + r * math.sin(a), RED, r * .3) for a in (0, math.pi / 4, math.pi / 2, 3 * math.pi / 4))


class Rec:
    """remembers what was drawn, so the same drawing goes on the picture and on the A1 overlay"""
    def __getattr__(s, n):
        def f(*a): return [(n, a)]
        return f
def play(G, pen): return [(n, ''.join(getattr(pen, m)(*a) for m, a in ops)) for n, ops in G]


def trees(pen, g, step, seed):
    rnd = random.Random(seed); x0, y0, x1, y1 = g.bounds; o = []; from shapely.prepared import prep; pg = prep(g.buffer(-9)); y = y0
    while y < y1:
        x = x0 + rnd.random() * step
        while x < x1:
            q = (x + rnd.uniform(-.35, .35) * step, y + rnd.uniform(-.35, .35) * step)
            if pg.contains(Point(q)): o.append(pen.dot(q, rnd.uniform(8, 15), rnd.choice((TREE, TREE2))))
            x += step
        y += step
    return [q for z in o for q in z]


SIDE = big(box(X0, Y0 - 500, X1 + 500, Y1 + 500).difference(DIL.buffer(1))) if False else None
NEARB = cached('NEARB', lambda: unary_union([q for q in polys(BLD) if q.distance(BASE) < 1500])); FREE_C = None; NB8 = cached('NB8', lambda: unary_union([q for q in polys(BLD) if q.distance(RIV) < 700 or q.distance(BASE) < 1500]).buffer(8, quad_segs=1))
def freec():
    global FREE_C
    if FREE_C is None:
        z = Polygon(list(arcline(1400).coords) + list(arcline(130).coords)[::-1]).buffer(0)
        FREE_C = z.difference(unary_union([NEARB.buffer(26, quad_segs=1), ROADS.buffer(18), RIV.buffer(120)])).buffer(-24).buffer(24); FREE_C = unary_union([q for q in polys(FREE_C) if q.area > 9000])
    return FREE_C


def draw(kind, i, a, pen):
    """the alternative as named groups, bottom first"""
    G = []; add = lambda n, *s: G.append((n, [q for z in s for q in z]))
    MW = a.__dict__.get('main', [])
    site = {'A': WEST, 'B': BASE, 'C': None}[kind]
    if kind == 'C':
        cut = lambda g: g.buffer(0).difference(BASE.buffer(6))
        free = a.__dict__.get('free') or a.name in ('Five gates', 'The clover', 'South gate', 'Constellation'); O = [g.buffer(0).intersection(side0 if a.name != 'The clover' and not a.__dict__.get('wide') else box(X0, Y0, X1, Y1)).difference(BASE.buffer(6)).difference(RIV.buffer(100)) for g in a.__dict__.get('rings') or offs(380, 720, 1080)]
        raw = a.__dict__.get('raw')
        O[1] = O[1].union(O[0]); O[2] = O[2].union(O[1]); bands = [O[0], O[1].difference(O[0]), O[2].difference(O[1])]
        add('Height bands', *[pen.fill(b, BAND[j], (.55, .5, .5)[j]) for j, b in enumerate(bands)], *[pen.line(LineString(q.exterior.coords).difference(BASE.buffer(130)).difference(RIV.buffer(125)), '#C9785A', 5, '6 20') for g in O for q in polys(g)])
        belt = Polygon(list(RA(0, 1, 130).coords) + list(RA(0, 1, 8).coords)[::-1]).buffer(0).difference(NB8).intersection(side0); belt = unary_union([q for q in polys(belt.buffer(0).buffer(-7).buffer(7)) if q.area > 1500])
        park = PARK0.union(U(a.greens).difference(NB8).buffer(-8).buffer(8)).difference(BASE.buffer(6))
        lim = box(X0, Y0, X1, Y1) if free else O[2]; park = park if a.__dict__.get('free') else park.intersection(O[2].union(RIV.buffer(260)).union(PARK0)); shops, civ, wk = (cut(U(z)).intersection(lim) for z in (a.shops, a.civics, a.works)); land = (O[2].difference(BLD.intersection(O[2].buffer(40)).buffer(26, quad_segs=1)).difference(ROADS.buffer(18)).buffer(-24).buffer(24) if a.__dict__.get('wide') else freec().intersection(O[2])).difference(unary_union([shops, civ, wk, park, U(a.cars).buffer(13), U(a.walks).buffer(7)]))
        fine = a.fine or MultiLineString([RA(0, 1, d) for d in range(150, 1400, 92)] + [L(R(t, 60), R(t, 1400)) for t in np.linspace(0, 1, 46)])
        cells = [q for q in polys(land.difference(fine.buffer(6, quad_segs=1)).buffer(-3).buffer(3)) if q.area > 1100]
        lv = lambda q: 0 if O[0].contains(q.centroid) else 1 if O[1].contains(q.centroid) else 2
        add('New homes', *[pen.fill(U([q for q in cells if lv(q) == j]), BAND[j], 1, '#FFFFFF', 3) for j in range(3)])
        keep = box(X0, Y0, X1, Y1) if free else O[2].buffer(45)
        cars, walks = [x.difference(BASE.buffer(2)).intersection(keep) for x in a.cars], [x.difference(BASE.buffer(2)).intersection(keep) for x in a.walks]
    else:
        front = site.intersection(NE.buffer(56, cap_style=2)) if kind == 'A' else BASE.intersection(NE.buffer(56, cap_style=2))
        if kind == 'A':
            hill, work, core = strip(0, 78), strip(130, 215), WEST.difference(FENCE.buffer(122, cap_style=2))
            front = front.difference(FENCE.buffer(125, cap_style=2))
        else: hill, work, core = Polygon(), U([]), BASE
        park = big(PARK0.union(site.intersection(RIV.buffer(150)).buffer(1)).difference(NB8).buffer(-9).buffer(9))
        spine = SPINE if kind == 'B' else Polygon(); core = core.difference(park.buffer(8))
        wk = U(a.works).intersection(core) if a.works else work
        if kind == 'B' and not a.works: wk = BASE.intersection(LineString([P_ for P_ in ((443905, 4109830), (443640, 4108430))]).buffer(48, cap_style=2))
        rest = 'REST' in a.greens
        homes = U(a.homes).intersection(core) if a.homes else core
        gr = core.difference(U(a.homes).buffer(8)) if rest else U(a.greens).intersection(core)
        fx = unary_union([front, wk, spine, KEPTB.buffer(16) if kind == 'B' else Polygon()])
        gr = gr.difference(fx.buffer(8)); shops = U(a.shops).intersection(core).difference(fx.buffer(5)).difference(gr if not rest else Polygon()); civ = U(a.civics).intersection(core).difference(fx.buffer(5)).difference(gr if not rest else Polygon())
        cars = [x.intersection(core) for x in a.cars]; walks = [x.intersection(core.union(park.intersection(site))) for x in a.walks]
        if kind == 'B': cars = [x.difference(spine.buffer(4)) if False else x for x in cars]
        ways = unary_union([U(cars).buffer(13), U(walks).buffer(8), U(a.metro).buffer(15)])
        land = homes.difference(unary_union([shops, civ, gr, fx.buffer(9), ways]))
        cells = [q for q in polys(land.difference(a.fine.buffer(a.__dict__.get('fw', 6), quad_segs=1)).difference(a.__dict__.get('nodes', Polygon())).buffer(-4).buffer(4)) if q.area > 1500]
        cen = [Point(q) for q in a.stars] + ([Point(443352, y) for y in (4110500, 4109700, 4108900)] if kind == 'A' else [])
        dd = lambda q: min(q.centroid.distance(z) for z in cen); near1 = 560 if kind == 'A' else 640
        lv = lambda q: 0 if dd(q) < near1 else 1 if dd(q) < near1 * 1.75 else 2
        if kind == 'B': add('Base land', pen.fill(BASE, '#FFFFFF', .85))
        else: add('Our half', pen.fill(WEST, '#FFFFFF', .85))
        add('Homes', *[pen.fill(U([q for q in cells if lv(q) == j]), HOMES[j]) for j in range(3)])
        ways_c = U(cars).buffer(10)
        gr = gr.difference(ways_c)
        belt = Polygon()
    if kind == 'C': gr = belt
    green = unary_union([g for g in (park, gr) if not g.is_empty])
    if kind == 'B': green = green.union(SPINE)
    add('Public buildings', pen.fill(civ, CIVIC, .85))
    add('Shops', pen.fill(shops, SHOP, .95))
    if not wk.is_empty: add('Workplaces', pen.fill(wk, WORK, .95))
    if kind != 'C': add('Shopping front', pen.fill(front, FRONTC))
    add('Parks', pen.fill(green, LAWN), trees(pen, green, 46, 100 * i + ord(kind)))
    add('River', pen.line(RIV if kind != 'C' else RIV, WATER, 15))
    if kind == 'A':
        add('Hill', pen.fill(hill, HILL), trees(pen, hill, 40, i))
        add('Base that stays', pen.fill(KEEP, '#EFEDE8', .5), pen.line(FENCE.intersection(BASE), INK, 13, '46 26'), pen.line(LineString(KEEP.exterior.coords).difference(FENCE.buffer(6)), INK, 6, '34 20', .7))
    if kind == 'B': add('Kept base buildings', pen.fill(KEPTB, '#8A2F2C'), pen.line(LineString(BASE.exterior.coords), INK, 4, '16 18', .45))
    if kind == 'C':
        add('Base that stays', pen.fill(BASE, '#EFEDE8', .5), pen.line(LineString(BASE.exterior.coords), INK, 11, '40 24'))
        add('Bike ring', pen.line(RA(0, 1, 215), '#FFFFFF', 16), pen.line(RA(0, 1, 215), BIKE, 9, '26 16'))
    w = 19 if kind != 'C' else 20
    for n_, ops_ in a.__dict__.get('extra', []): add(n_, *[getattr(pen, m_)(*z_) for m_, *z_ in ops_])
    add('Car streets', *[pen.line(x, '#FFFFFF', w + 9) for x in cars], *[pen.line(x, CAR, w) for x in cars])
    add('Walking streets', *[pen.line(x, '#FFFFFF', 15) for x in walks], *[pen.line(x, WALK, 8) for x in walks])
    ar = a.arrows or (gate(PB, .2, .4, .58) if kind == 'B' else gate(PA, .3, .6) if kind == 'A' else [])
    if ar: add('Churriana streets carry on', *[pen.line(x, CAR, 13) + pen.head(x, CAR, 58) for x in ar])
    add('Metro today', pen.line(L1, '#FFFFFF', 34), pen.line(L1, RED, 19))
    new = a.metro
    add('Metro new', *[pen.line(x, '#FFFFFF', 34, '', .85) for x in new], *[pen.line(x, RED, 19, '62 30') for x in new])
    st = []
    ln = unary_union(new)
    for q in [ALH, OGI] + [tuple(z) for z in a.stars if Point(z).distance(ln) < 170] + ([(443352 + (y - 4108590) * .013, y) for y in (4110420, 4109640, 4108860)] if kind == 'A' else [R(t, 95) for t in (.12, .27, .47, .65, .84)] if kind == 'C' else [P(.5, .5)] * 0):
        z = ln.interpolate(ln.project(Point(q))) if ln.geom_type == 'LineString' else min((x.interpolate(x.project(Point(q))) for x in new), key=lambda m: m.distance(Point(q)))
        if all(z.distance(y) > 170 for y in STOPS + [Point(ARM)]) and all(z.distance(Point(s_)) > 170 for s_ in st): st.append(z.coords[0])
    if kind == 'B' and len(st) < 6:
        for x in new:
            for t in (.18, .36, .54):
                z = x.interpolate(t, normalized=True)
                if BASE.buffer(-150).contains(z) and all(z.distance(Point(s_)) > 520 for s_ in st): st.append(z.coords[0])
    add('Stations', *[pen.dot(q, 27, '#FFFFFF', RED, 14) for q in [(z.x, z.y) for z in STOPS] + [ARM]], *[pen.dot(q, 34, '#FFFFFF', RED, 17) for q in st])
    add('Centres', *[pen.star(q, 52) for q in a.stars if (O[2].buffer(60).contains(Point(q)) or free if kind == 'C' else core.buffer(30).contains(Point(q))) and all(Point(q).distance(Point(z)) > 60 for z in st)])
    return G


# ---------------------------------------------------------------- pages
import base64
F64 = ''.join("@font-face{font-family:P;font-weight:%d;src:url(data:font/ttf;base64,%s)}" % (w, base64.b64encode(open(os.path.join(FONTS, 'IBMPlexSans-%s.ttf' % n), 'rb').read()).decode()) for w, n in ((400, 'Regular'), (600, 'SemiBold'), (700, 'Bold')) if os.path.exists(os.path.join(FONTS, 'IBMPlexSans-%s.ttf' % n)))
tx = lambda x, y, s, z, col=INK, w=600, an='start', ls=0, ex='': '<text x="%.1f" y="%.1f" font-size="%s" fill="%s" font-weight="%d" text-anchor="%s" letter-spacing="%s" %s>%s</text>' % (x, y, z, col, w, an, ls, ex, s)
HALO = 'stroke="#FFFFFF" stroke-width="%s" stroke-linejoin="round" paint-order="stroke"'
def page(w, h, body): return '<!doctype html><html><head><meta charset="utf-8"><style>%s*{margin:0}body{width:%dpx;height:%dpx;overflow:hidden;background:#fff}text{font-family:P,sans-serif}@page{size:%dpx %dpx;margin:0}</style></head><body><svg width="%d" height="%d" xmlns="http://www.w3.org/2000/svg" style="display:block">%s</svg></body></html>' % (F64, w, h, w, h, w, h, body)
def towns(pen, z): return ''.join(tx(*pen.p(c), n, z, '#6F625B', 600, 'middle', z * .12, HALO % (z * .3)) for n, c in TOWN.items())
SETS = {'A': ('The base stays, we take half', A), 'B': ('All the base', B), 'C': ('The base stays, rings around it', C)}
LEG = {'A': [('Car street', CAR, 'l'), ('Walking street', WALK, 'w'), ('Shops', SHOP, 'd'), ('Public buildings', CIVIC, 'd'), ('Homes', HOMES[0], 's'), ('Shopping front', FRONTC, 's'), ('Offices, workplaces', WORK, 's'), ('Hill', HILL, 's'), ('River park', LAWN, 's'), ('Metro today', RED, 'l'), ('New metro', RED, 'm'), ('Fence', INK, 'm')],
       'B': [('Car street', CAR, 'l'), ('Walking street', WALK, 'w'), ('Shops', SHOP, 'd'), ('Public buildings', CIVIC, 'd'), ('Homes', HOMES[0], 's'), ('Shopping front', FRONTC, 's'), ('Offices, workplaces', WORK, 's'), ('Parks, green runway', LAWN, 's'), ('Kept base buildings', '#8A2F2C', 's'), ('Metro today', RED, 'l'), ('New metro', RED, 'm')],
       'C': [('Car street', CAR, 'l'), ('Walking street', WALK, 'w'), ('Shops', SHOP, 'd'), ('Public buildings', CIVIC, 'd'), ('Offices, workplaces', WORK, 's'), ('Low', BAND[0], 's'), ('Higher', BAND[1], 's'), ('Highest', BAND[2], 's'), ('Belt, river park', LAWN, 's'), ('Bike ring', BIKE, 'm'), ('Metro today', RED, 'l'), ('New metro', RED, 'm'), ('Fence', INK, 'm')]}
def legend(k, x, y, z, gap):
    o = []
    for n, c, t in LEG[k]:
        o.append('<path d="M%.0f,%.0fh%.0f" stroke="%s" stroke-width="%.1f"%s/>' % (x, y, z * 2, c, z * (.3 if t != 'w' else .16), ' stroke-dasharray="%.1f %.1f"' % (z * .5, z * .25) if t == 'm' else '') if t in 'lwm' else '<circle cx="%.0f" cy="%.0f" r="%.1f" fill="%s"/>' % (x + z, y, z * .62, c) if t == 'd' else '<rect x="%.0f" y="%.0f" width="%.0f" height="%.0f" fill="%s"/>' % (x + z * .2, y - z * .5, z * 1.6, z, c))
        o.append(tx(x + z * 2.5, y + z * .36, n, z, '#4D3D37', 400)); x += z * 2.5 + len(n) * z * .53 + gap
    return ''.join(o)


def job(z): return POST(z, draw(z[0], z[1], SETS[z[0]][1][z[1] - 1], Rec()))
POST = lambda z, G: G


def main(sub='Urban skeleton, 15 alternatives'):
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None; q = None
    for n in (0, 4, 5, 6):                                                     # buildings, small and main streets, runway
        im = Image.open(os.path.join(PRES, 'layer_%02d.png' % n)).convert('RGBA'); q = q or Image.new('RGBA', im.size, 'white'); q.alpha_composite(im)
    for k, (x0, y0, x1, y1) in WINS.items():
        f = q.width / FW; z = q.crop((int((x0 - FX) * f), int((FY + FH - y1) * f), int((x1 - FX) * f), int((FY + FH - y0) * f))).convert('RGB'); h = round(3660 * (y1 - y0) / (x1 - x0))
        z.resize((3660, h), Image.LANCZOS).save(os.path.join(OUT, 'base_%s.jpg' % k), quality=92); z.resize((1830, h // 2), Image.LANCZOS).save(os.path.join(OUT, 'base_%s_s.jpg' % k), quality=90)
    only = os.environ.get('ONLY', 'ABC')
    pl = lambda a: a.__dict__.get('place'); GY0 = 104
    from multiprocessing import Pool
    jobs = [(k, i) for k in only for i in range(1, 16)]
    with Pool(os.cpu_count()) as po: DONE = dict(zip(jobs, po.map(job, jobs, 1)))
    for k in only:
        title, L_ = SETS[k]; assert len(L_) == 15, (k, len(L_)); (x0, y0, x1, y1) = WINS[k]; w0, h0 = x1 - x0, y1 - y0; H = round(1830 * h0 / w0); CW, CH, GX, GY = 900, round(900 * h0 / w0), 44, 104 + (84 if pl(L_[0]) else 0); cells = []; ty = 140 if pl(L_[0]) else 58
        for i, a in enumerate(L_, 1):
            cid = '%s%02d' % (k, i); pen = Pen(x0, y1, 1830 / w0); g = play(DONE[k, i], pen)
            open(os.path.join(OUT, cid + '.html'), 'w').write(page(1830, H + 150, tx(40, 78, '%s%d' % (k, i), 50, RED, 700) + tx(140 if i < 10 else 168, 78, a.name, 50, INK, 700) + (tx(1790, 58, a.place, 27, RED, 600, 'end') + tx(1790, 90, a.rule, 23, '#4D3D37', 400, 'end') if pl(a) else '') + legend(k, 40, 122, 14, 12 if k != 'C' else 6) + '<g transform="translate(0,150)"><svg width="1830" height="%d" viewBox="0 0 1830 %d"><image href="base_%s.jpg" width="1830" height="%d"/>' % (H, H, k, H) + ''.join(s for _, s in g) + towns(pen, 21) + '</svg></g>'))
            pa = Pen(FX, FY + FH, 1000 / 10000 * 72 / 25.4)
            open(os.path.join(OUT, 'overlay', '%s_%s.svg' % (cid, a.name.replace(' ', '_'))), 'w').write('<svg xmlns="http://www.w3.org/2000/svg" width="841mm" height="594mm" viewBox="0 0 %.3f %.3f">' % (FW * pa.k, FH * pa.k) + ''.join('<g id="%s">%s</g>' % (n.replace(' ', '_'), s) for n, s in play(DONE[k, i], pa)) + '</svg>')
            c_, r_ = (i - 1) % 5, (i - 1) // 5; x, y = 60 + c_ * (CW + GX), 250 + r_ * (CH + GY)
            cells.append('<g transform="translate(%d,%d)">' % (x, y) + tx(0, 40, '%d' % i, 38, RED, 700) + tx(56 if i > 9 else 34, 40, a.name, 38, INK, 600) + (tx(0, 82, a.place, 27, RED, 600) + tx(0, 118, a.rule, 27, '#4D3D37', 400) if pl(a) else '') + '<svg y="%d"' % ty + ' width="%d" height="%d" viewBox="0 0 1830 %d"><image href="base_%s_s.jpg" width="1830" height="%d"/>' % (CW, CH, H, k, H) + ''.join(s for _, s in g) + towns(pen, 30) + '</svg><rect y="%d" width="%d" height="%d" fill="none" stroke="#DDDAD0" stroke-width="1.5"/></g>' % (ty, CW, CH))
        W_ = 120 + 5 * CW + 4 * GX; H_ = 250 + 3 * (CH + GY) + 20
        open(os.path.join(OUT, 'board_%s.html' % k), 'w').write(page(W_, H_, tx(60, 110, title, 76, INK, 700, ls=-1) + tx(W_ - 60, 110, sub, 40, RED, 600, 'end') + legend(k, 60, 182, 26, 38) + ''.join(cells)))
        print(k, [a.name for a in L_])


if __name__ == '__main__': main()
