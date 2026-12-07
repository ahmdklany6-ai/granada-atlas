"""Exercise 2.2 · SCHEMATIC MASTERPLAN of a planning alternative on the owner's planning area (owner, Dec 2026).

The page: a portrait A1 sheet with the masterplan on the left, a column of FOUR small diagrams on the right that each
show ONE layer, and the key under the map. The base is drawn (no aerial photo): white ground, the existing buildings
in light grey with a soft shadow, streets, field boundaries, the river in blue. "Existing buildings" are today's
buildings plus the 2040 projection of the plans in force: the owner counts both as the present state.

It develops the zones of alt_landuse.py (same streets, same zones, same river park and buffer: the geometry part of
that script is executed here, so nothing is defined twice) into building footprints, gardens, streets and trees.
Everything drawn inside the planning area is a DESIGN HYPOTHESIS: footprints, floors and the homes figure are
schematic and labelled as such on the sheet.

usage: python3 alt_masterplan.py <alternative> <scheme geojson.json> <A1F.json> <bau_solids.json> <out dir>
  A1F.json: the frame data of the 1:2500 base (buildings, streets, water, parcels) · bau_solids.json: the 2040 projection
  env FONT_DIR (IBM Plex Sans ttf folder) · SCALE (default 1 = A1 at 300 dpi; 0.3 for a quick look) · ONLY_MAP=1
  LAYERS (default streets,green,landuse,public; also built, limits): the four diagrams of the right column
Not part of the site or of the tests."""
import json, math, os, re, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from shapely import affinity

ALT, SCHEME, A1F, BAU, OUT = sys.argv[1:6]
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'alt_landuse.py')).read()
exec(compile(_src[:re.search(r'\n# -+ sheet', _src).start()], 'alt_landuse.py', 'exec'))      # zones, streets, park, buffer
Image.MAX_IMAGE_PIXELS = None
SCALE = float(os.environ.get('SCALE', 1))
FRAME = tuple(float(v) for v in os.environ.get('FRAME', '441200,4108430,2200,3220').split(','))   # main map: x0, y0, width, height (m)
X0, Y0, FW, FH = FRAME; X1, Y1 = X0 + FW, Y0 + FH
MAP_SCALE = 5000                                                  # 1:5000 on A1 portrait at 300 dpi
MPP = MAP_SCALE * 0.0254 / 300 / SCALE; K = 1 / MPP; MW, MH = int(round(FW * K)), int(round(FH * K))
DFRAME = (441050, 4108300, 2700, 3564)                            # the small diagrams: wider, so that the runway shows
rs = np.random.default_rng(11)
def px(v): return max(1, int(round(v * SCALE)))                   # sheet pixels at 300 dpi → this scale

# ---------------------------------------------------------------- local frame: u along the north edge, v into the site
def W(g): return affinity.affine_transform(g, [eu[0], ev[0], eu[1], ev[1], NW[0], NW[1]])
def Lc(g): return affinity.affine_transform(g, [eu[0], eu[1], ev[0], ev[1], -float(NW @ eu), -float(NW @ ev)])
def bx(u0, v0, u1, v1): return box(min(u0, u1), min(v0, v1), max(u0, u1), max(v0, v1))
def polys(g): return [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and not q.is_empty]
def lines(g): return [q for q in getattr(g, 'geoms', [g]) if q.geom_type in ('LineString', 'LinearRing') and not q.is_empty]

ALLR = unary_union(roads)
plots = {k: [q for q in polys(zone[k].difference(ALLR).buffer(-0.6).buffer(0.6)) if q.area > 350] for k in ORDER}
BLD, TREES, GROUND, DETAIL, ROOF, NUMS = [], [], [], [], [], []  # buildings, trees, ground fills, ground lines, roof lines, numbered places
NEWNET = bool(os.environ.get('NEWNET'))                           # owner, 6 Dec 2026: the masterplan on his own street network (mp_newnet.py)
NOSCHOOL = NOSCHOOL if 'NOSCHOOL' in globals() else False
if NEWNET: exec(compile(open(os.path.join(HERE, 'mp_newnet.py')).read(), 'mp_newnet.py', 'exec'))
# palette (owner, Dec 2026: "use these colours" — the reference sheet he chose): quiet greys for what exists, sage and olive greens,
# pale pink paved public space, peach sports grounds, blue-white roofs, black type, one red accent
PAVE, ASPH, YARD, PLAZA = (245, 237, 233), (219, 218, 217), (233, 231, 229), (243, 225, 222)
LAWN, LAWN2, COURTG, MEADOW = (190, 203, 160), (170, 188, 138), (206, 216, 181), (209, 217, 185)
SAND, WATER, TRACK, PITCH, SOLAR = (241, 224, 198), (176, 210, 232), (237, 198, 162), (166, 191, 134), (150, 160, 172)
PATH, ROOF_F, ROOF_L, INK_B, ACCENT = (241, 229, 223), (243, 247, 251), (196, 206, 217), (56, 58, 62), (206, 62, 56)
# RIVER_BLUE (the river, marked in blue on every drawing: owner, Dec 2026) and NAVY (the train) come from alt_landuse.py
D = 12.5                                                          # depth of a housing bar (m)
DITCH_C = (150, 196, 230)
ALLOT_COLS = [(192, 204, 152), (210, 206, 166), (178, 194, 140), (222, 214, 184), (198, 202, 154)]

def add(parts, fl, use, kind='res', num=None, h=None):
    """parts: polygons in the local frame; one building per connected piece"""
    g = unary_union([q for q in parts if not q.is_empty]).buffer(0)
    out = []
    for q in polys(g):
        if q.area < 60: continue
        BLD.append(dict(g=W(q), fl=fl, use=use, kind=kind, h=h or fl * 3.2)); out.append(q)
    return out
def ground(g, col, tex=0.0, world=False):
    g = g if world else W(g)
    if not g.is_empty: GROUND.append((g, col, tex))
def scatter(g, per_m2, rmin, kind, r=(3.0, 4.4), world=True):
    g = g if world else W(g)
    if g.is_empty or g.area < 20: return
    x0, y0, x1, y1 = g.bounds; n = int(g.area * per_m2 * 6) + 6
    xs, ys = rs.uniform(x0, x1, n), rs.uniform(y0, y1, n); m = contains_xy(g, xs, ys)
    want = max(1, int(round(g.area * per_m2))); kept = []
    for x, y in zip(xs[m], ys[m]):
        if all((x - a) ** 2 + (y - b) ** 2 > rmin * rmin for a, b in kept):
            kept.append((x, y))
            if len(kept) >= want: break
    for x, y in kept: TREES.append((x, y, float(rs.uniform(*r)), kind))
def row(ln, spacing, kind, r=3.0, clip=None, avoid=None, phase=0.0, world=True):
    ln = ln if world else W(ln)
    for l in lines(ln):
        s = np.arange(spacing / 2 + phase, l.length, spacing)
        if not len(s): continue
        pts = [l.interpolate(float(t)) for t in s]; xs = np.array([q.x for q in pts]); ys = np.array([q.y for q in pts])
        m = np.ones(len(xs), bool)
        if clip is not None: m &= contains_xy(clip, xs, ys)
        if avoid is not None: m &= ~contains_xy(avoid, xs, ys)
        for x, y in zip(xs[m], ys[m]): TREES.append((x, y, r * float(rs.uniform(0.92, 1.08)), kind))

# ---------------------------------------------------------------- building types (local frame, R = plot rectangle already set back)
def t_court(R, flip=False):
    u0, v0, u1, v1 = R; ring = bx(u0, v0, u1, v1).difference(bx(u0 + D, v0 + D, u1 - D, v1 - D)); gw = 10
    a = u0 + (u1 - u0) * (0.3 if flip else 0.7); b = u0 + (u1 - u0) * (0.7 if flip else 0.3)
    cut = unary_union([bx(a - gw / 2, v0 - 1, a + gw / 2, v0 + D + 1), bx(b - gw / 2, v1 - D - 1, b + gw / 2, v1 + 1)])
    return [ring.difference(cut)], [(a, v0), (b, v1)]
def t_twinu(R):
    u0, v0, u1, v1 = R; w, h = u1 - u0, v1 - v0
    if w > 1.2 * h:                                               # two U-blocks side by side, open towards each other
        lw = 0.34 * w
        p = [bx(u0, v0, u0 + D, v1), bx(u0, v0, u0 + lw, v0 + D), bx(u0, v1 - D, u0 + lw, v1),
             bx(u1 - D, v0, u1, v1), bx(u1 - lw, v0, u1, v0 + D), bx(u1 - lw, v1 - D, u1, v1)]
        return p, [((u0 + u1) / 2, v0), ((u0 + u1) / 2, v1)]
    lw = 0.34 * h
    p = [bx(u0, v0, u1, v0 + D), bx(u0, v0, u0 + D, v0 + lw), bx(u1 - D, v0, u1, v0 + lw),
         bx(u0, v1 - D, u1, v1), bx(u0, v1 - lw, u0 + D, v1), bx(u1 - D, v1 - lw, u1, v1)]
    return p, [(u0, (v0 + v1) / 2), (u1, (v0 + v1) / 2)]
def t_bars(R):
    u0, v0, u1, v1 = R; w = u1 - u0; n = max(2, int(round(w / 40))); pitch = (w - D) / (n - 1); st = 18
    return [bx(u0 + i * pitch, v0 + (st if i % 2 else 0), u0 + i * pitch + D, v1 - (0 if i % 2 else st)) for i in range(n)], []
def t_lpair(R):
    u0, v0, u1, v1 = R; w, h = u1 - u0, v1 - v0; f = 0.62
    return [bx(u0, v0, u0 + f * w, v0 + D), bx(u0, v0, u0 + D, v0 + f * h),
            bx(u1 - f * w, v1 - D, u1, v1), bx(u1 - D, v1 - f * h, u1, v1)], [(u1, v0), (u0, v1)]
def t_villas(q, c=18.0, gap=14.0, sb=5.0, cu=None, cv=None):
    """a grid of free-standing blocks (cu × cv, default c × c) that fit inside the plot, whatever its shape"""
    cu, cv = cu or c, cv or c; b = q.bounds; inner = q.buffer(-sb); out = []
    nu = int((b[2] - b[0] - 2 * sb + gap) // (cu + gap)); nv = int((b[3] - b[1] - 2 * sb + gap) // (cv + gap))
    ou = b[0] + ((b[2] - b[0]) - (nu * (cu + gap) - gap)) / 2; ov = b[1] + ((b[3] - b[1]) - (nv * (cv + gap) - gap)) / 2
    for i in range(nu):
        for j in range(nv):
            r = bx(ou + i * (cu + gap), ov + j * (cv + gap), ou + i * (cu + gap) + cu, ov + j * (cv + gap) + cv)
            if inner.contains(r): out.append(r)
    return out, []
def t_comb(R, south_bar=False):
    u0, v0, u1, v1 = R; w = u1 - u0; n = max(2, int(round(w / 46))); pitch = (w - 13) / (n - 1)
    p = [bx(u0, v0, u1, v0 + 14)] + [bx(u0 + i * pitch, v0 + 14, u0 + i * pitch + 13, v1) for i in range(n)]
    return p, []
def t_ring(R, d=13.0, gap_side='s'):
    u0, v0, u1, v1 = R; ring = bx(u0, v0, u1, v1).difference(bx(u0 + d, v0 + d, u1 - d, v1 - d)); m = (u0 + u1) / 2
    cut = bx(m - 6, v1 - d - 1, m + 6, v1 + 1) if gap_side == 's' else bx(m - 6, v0 - 1, m + 6, v0 + d + 1)
    return [ring.difference(cut)], [(m, v1 if gap_side == 's' else v0)]
def t_halls(R):
    u0, v0, u1, v1 = R; h = v1 - v0; dh = min(40, (h - 26) / 2)
    return [bx(u0, v0, u1, v0 + dh), bx(u0, v1 - dh, u1, v1)]
def t_office_hall(R):
    u0, v0, u1, v1 = R
    return [bx(u0, v0, u1, v0 + 15)], [bx(u0, v0 + 15 + 22, u1, v1)]
def rect_of(q, sb):
    """the plot as a rectangle in the local frame (set back by sb), or None when it is not close to one"""
    l = Lc(q); b = l.bounds
    if q.area / ((b[2] - b[0]) * (b[3] - b[1])) < 0.93 or min(b[2] - b[0], b[3] - b[1]) < 55: return None
    return (b[0] + sb, b[1] + sb, b[2] - sb, b[3] - sb)
def garden(q, built, doors=(), col=COURTG, apron=3.0, soft=3.0, trees=1 / 170, cross=True, kind='park'):
    """lawn of a plot (world): the plot minus a paved apron round the buildings and the paths to its doors"""
    free = q.buffer(-1.6)
    if built: free = free.difference(unary_union([W(b) for b in built]).buffer(apron))
    c = q.centroid; paths = [LineString([W(Point(d)).coords[0], (c.x, c.y)]).buffer(1.5) for d in doors]
    if cross and not doors:
        l = Lc(q).bounds; cu, cv = (l[0] + l[2]) / 2, (l[1] + l[3]) / 2
        paths = [W(LineString([(l[0], cv), (l[2], cv)])).buffer(1.5)]
    if paths: free = free.difference(unary_union(paths))
    lawn = free.buffer(-soft).buffer(soft - 0.8)
    ground(lawn, col, 1.0, world=True)
    if trees: scatter(lawn.buffer(-2.5), trees, 7.0, kind)
    return lawn

near_main = unary_union(main_roads).buffer(6)
# ---------------------------------------------------------------- housing
n_homes_fp = 0.0
for i, q in enumerate(sorted(plots['housing'], key=lambda q: (round(Lc(q).centroid.y / 140), Lc(q).centroid.x))):
    R = rect_of(q, 4.0); l = Lc(q); c = l.centroid; col_, row_ = int(round(c.x / 135)), int(round(c.y / 140))
    by_river = q.distance(river_park) < 45
    if A['house'] == 'low':                                       # farmers: homes with gardens, 2 floors
        parts, doors = t_villas(l); fl = 2
    elif R is None or by_river:
        parts, doors = t_villas(l); fl = 4
    elif A['house'] == 'high':                                    # investors: courtyard blocks, 6-7 floors
        parts, doors = t_court(R, flip=row_ % 2 == 0) if (col_ + row_) % 2 == 0 else t_twinu(R); fl = 7 if (col_ + row_) % 2 == 0 else 6
    else:
        t = (col_ + 2 * row_) % 3
        if q.intersects(near_main) and (col_ + row_) % 2 == 0: parts, doors = t_court(R, flip=row_ % 2 == 0); fl = 5
        elif t == 0: parts, doors = t_twinu(R); fl = 5
        elif t == 1: parts, doors = t_bars(R); fl = 4
        else: parts, doors = t_lpair(R); fl = 5
    built = add(parts, fl, 'housing'); n_homes_fp += sum(b.area for b in built) * fl
    garden(q, built, doors)
# ---------------------------------------------------------------- mixed-use front (street wall to the north, courts open to the south sun)
mixed_fp = 0.0
for i, q in enumerate(sorted(plots['mixed'], key=lambda q: Lc(q).centroid.x)):
    R = rect_of(q, 2.5); l = Lc(q)
    if R is None: parts = [l.buffer(-3).difference(l.buffer(-16))] if l.buffer(-16).area > 200 else [l.buffer(-4)]
    else: parts, _ = t_comb(R)
    MFL = {'low': 3, 'mid': 5, 'high': 7}[A['house']]
    built = add(parts, MFL, 'mixed'); mixed_fp += sum(b.area for b in built) * (MFL - 1)   # flats over the shop floor
    garden(q, built, col=COURTG, apron=4.0, soft=4.0, trees=1 / 140, cross=False)
# ---------------------------------------------------------------- employment
SPECIAL_W = {(1336, 596): (11, 'Fire + emergency station'), (1206, 737): (12, 'Municipal depot'), (1206, 882): (13, 'Recycling point')} if A['n'] == 1 else {}
WORK_BIG = sorted(plots['work'], key=lambda q: -q.area)[:len(A.get('work_names', []))]
for i, q in enumerate(sorted(plots['work'], key=lambda q: (round(Lc(q).centroid.y / 140), Lc(q).centroid.x))):
    R = rect_of(q, 6.0); l = Lc(q); c = l.centroid; in_ow = OW is not None and OW.contains(q.representative_point())
    halls, offices = [], []
    if R is None:
        halls, _ = t_villas(l, c=0, gap=12.0, sb=6.0, cu=40.0, cv=26.0)
        if not halls: halls, _ = t_villas(l, c=0, gap=9.0, sb=5.0, cu=24.0, cv=16.0)
    elif in_ow and i % 2 == 0: offices, _ = t_ring(R, 15.0, 's')
    elif i % 3 == 0: offices, halls = t_office_hall(R)
    else: halls = t_halls(R)
    b1 = add(halls, 2, 'work', 'hall', h=9.0); b2 = add(offices, 3, 'work', 'office')
    ground(q.buffer(-1.5), YARD, 0, world=True)
    if offices and not halls: garden(q, b2, col=COURTG, trees=1 / 200, cross=False)
    edge_ = q.buffer(-3.2).exterior
    row(edge_, 13.0, 'street', 2.8, avoid=unary_union([W(b) for b in b1 + b2]).buffer(3.5) if b1 + b2 else None)
    for (su, sv), (num, name) in SPECIAL_W.items():
        if abs(c.x - su) < 30 and abs(c.y - sv) < 30 and (b1 or b2):
            big = max(b1 + b2, key=lambda b: b.area); NUMS.append((num, W(big).representative_point().coords[0], name))
    if q in WORK_BIG and (b1 or b2):
        big = max(b1 + b2, key=lambda b: b.area); NUMS.append((11 + WORK_BIG.index(q) * 0.1, W(big).representative_point().coords[0], A['work_names'][WORK_BIG.index(q)]))

# ---------------------------------------------------------------- shared civic centre (bespoke, schematic)
def civic_sports_ground(R, q):
    u0, v0, u1, v1 = R; cu, cv = (u0 + u1) / 2, (v0 + v1) / 2; ax = LineString([(cu - 42.2, cv), (cu + 42.2, cv)])
    if u1 - u0 < 180:                                              # a smaller plot: the pitch alone, no running track
        pf = bx(cu - 50, cv - 32, cu + 50, cv + 32); ground(q.buffer(-1.6), LAWN, 1.0, world=True); ground(pf, PITCH, 0.6)
        DETAIL.append((W(pf).exterior, (255, 255, 255), 2)); DETAIL.append((W(LineString([(cu, cv - 32), (cu, cv + 32)])), (255, 255, 255), 2))
        DETAIL.append((W(Point(cu, cv).buffer(9.15)).exterior, (255, 255, 255), 2))
        scatter(q.buffer(-4).difference(W(pf.buffer(8))), 1 / 110, 7, 'park')
        NUMS.append((5, W(Point(cu, cv)).coords[0], 'Sports ground: football pitch')); return
    ground(q.buffer(-1.6), LAWN, 1.0, world=True)
    ground(ax.buffer(46.3).difference(ax.buffer(36.5)), TRACK, 0); ground(bx(cu - 50, cv - 32, cu + 50, cv + 32), PITCH, 0.6)
    DETAIL.append((W(bx(cu - 50, cv - 32, cu + 50, cv + 32)).exterior, (255, 255, 255), 2)); DETAIL.append((W(LineString([(cu, cv - 32), (cu, cv + 32)])), (255, 255, 255), 2))
    DETAIL.append((W(Point(cu, cv).buffer(9.15)).exterior, (255, 255, 255), 2))
    for r_ in (37.7, 40.2, 42.6, 45.0): DETAIL.append((W(ax.buffer(r_)).exterior, (246, 236, 230), 1))
    b = add([bx(u1 - 14, v0 + 4, u1 - 2, v0 + 40)], 1, 'civic', 'civic', h=5)
    scatter(q.buffer(-4).difference(W(ax.buffer(52))).difference(W(b[0]).buffer(4)), 1 / 110, 7, 'park')
    NUMS.append((5, W(Point(cu, cv)).coords[0], 'Sports ground: pitch + running track'))
def civic_sports_hall(R, q):
    u0, v0, u1, v1 = R
    hall = bx(u0 + 6, v0 + 10, u0 + 76, v0 + 58); pool = bx(u1 - 66, v0 + 10, u1 - 6, v0 + 46); foyer = bx(u0 + 76, v0 + 22, u1 - 66, v0 + 40)
    annex = bx(u1 - 66, v0 + 46, u1 - 30, v0 + 62)
    if u1 - u0 < 150:                                              # a narrower plot: the pool behind the hall
        pool = bx(u0 + 6, v0 + 66, u0 + 66, v0 + 102); foyer = bx(u0 + 30, v0 + 58, u0 + 50, v0 + 66); annex = bx(u0 + 66, v0 + 66, u0 + 90, v0 + 90)
    b = add([hall], 3, 'civic', 'hall', h=12) + add([pool, annex], 2, 'civic', 'hall', h=9) + add([foyer], 1, 'civic', 'civic', h=5)
    if u1 - u0 >= 150: ground(bx(u0 + 6, v0 + 66, u1 - 6, v1 - 4), PAVE, 0)
    garden(q, b, col=LAWN, apron=4, soft=4, trees=1 / 130, cross=False)
    NUMS.append((4, W(hall).centroid.coords[0], 'Indoor sports hall + swimming pool'))
def civic_training(R, q):
    u0, v0, u1, v1 = R; w = u1 - u0
    main = [bx(u0 + 4, v0 + 6, u1 - 4, v0 + 20)] + [bx(u0 + 4 + i * (w - 22) / 2, v0 + 20, u0 + 18 + i * (w - 22) / 2, v0 + 62) for i in range(3)]
    shops = [bx(u0 + 4, v1 - 36, u0 + 66, v1 - 6), bx(u1 - 66, v1 - 36, u1 - 4, v1 - 6)]
    b = add(main, 3, 'civic', 'civic') + add(shops, 1, 'civic', 'hall', h=8)
    garden(q, b, col=LAWN, apron=4, soft=4, trees=1 / 130, cross=False)
    NUMS.append((6, W(main[0]).centroid.coords[0], 'Vocational training centre + workshops'))
def civic_library(R, q):
    u0, v0, u1, v1 = R
    lib = bx(u0 + 8, v1 - 56, u0 + 62, v1 - 6).difference(bx(u0 + 26, v1 - 40, u0 + 44, v1 - 22))
    hallc = bx(u1 - 72, v1 - 52, u1 - 8, v1 - 6); tower = bx(u1 - 40, v1 - 48, u1 - 12, v1 - 14)
    if u1 - u0 < 140: hallc = bx(u0 + 8, v0 + 6, u0 + 72, v0 + 52); tower = bx(u0 + 40, v0 + 10, u0 + 68, v0 + 44)
    b = add([lib], 3, 'civic', 'civic') + add([hallc], 3, 'civic', 'hall', h=12)
    ROOF.append((W(tower).exterior, (120, 120, 120), 2))
    if u1 - u0 >= 140: ground(bx(u0 + 62, v1 - 52, u1 - 72, v1 - 2), PAVE, 0)
    garden(q, b, col=LAWN, apron=5, soft=5, trees=1 / 110, cross=False)
    NUMS.append((1, W(bx(u0 + 8, v1 - 56, u0 + 26, v1 - 6)).centroid.coords[0], 'Library')); NUMS.append((2, W(hallc).centroid.coords[0], 'Culture hall'))
def civic_health(R, q):
    u0, v0, u1, v1 = R
    p = [bx(u0 + 8, v0 + 8, u0 + 24, v1 - 8), bx(u1 - 30, v0 + 8, u1 - 14, v1 - 8)] + [bx(u0 + 24, v, u1 - 30, v + 11) for v in (v0 + 16, (v0 + v1) / 2 - 5.5, v1 - 27)]
    b = add(p, 3, 'civic', 'civic')
    garden(q, b, col=LAWN, apron=4, soft=3, trees=1 / 150, cross=False)
    NUMS.append((3, W(p[3]).centroid.coords[0], 'Health centre'))
def civic_senior(R, q):
    u0, v0, u1, v1 = R; cu, cv = (u0 + u1) / 2, (v0 + v1) / 2
    b = add([bx(cu - 26, cv - 26, cu + 26, cv + 26).difference(bx(cu - 14, cv - 14, cu + 14, cv + 14))], 2, 'civic', 'civic')
    garden(q, b, col=LAWN, apron=4, soft=5, trees=1 / 95, cross=False)
    ground(bx(cu - 11, cv - 11, cu + 11, cv + 11), COURTG, 1.0)
    NUMS.append((8, W(bx(cu - 26, cv - 26, cu + 26, cv - 14)).centroid.coords[0], 'Senior centre'))
def civic_youth(R, q):
    u0, v0, u1, v1 = R; cu, cv = (u0 + u1) / 2, (v0 + v1) / 2
    b = add([bx(cu - 30, cv - 4, cu + 10, cv + 26), bx(cu + 10, cv + 6, cu + 34, cv + 26)], 2, 'civic', 'civic')
    garden(q, b, col=LAWN, apron=4, soft=5, trees=1 / 100, cross=False)
    crt = bx(cu - 30, cv - 44, cu + 2, cv - 24); ground(crt, TRACK, 0); DETAIL.append((W(crt).exterior, (255, 255, 255), 2))
    NUMS.append((7, W(bx(cu - 30, cv - 4, cu + 10, cv + 26)).centroid.coords[0], 'Youth centre'))
def civic_park(q, seed, kind='grove'):
    """public land kept as park: a reserve for future public buildings"""
    lawn = q.buffer(-2.5).buffer(-5).buffer(4.5); l = Lc(q).bounds; r_ = np.random.default_rng(seed)
    pts = [(l[0], l[1] + (l[3] - l[1]) * r_.uniform(.25, .75)), (l[0] + (l[2] - l[0]) * .35, l[1] + (l[3] - l[1]) * r_.uniform(.2, .8)),
           (l[0] + (l[2] - l[0]) * .65, l[1] + (l[3] - l[1]) * r_.uniform(.2, .8)), (l[2], l[1] + (l[3] - l[1]) * r_.uniform(.25, .75))]
    def smooth(p):
        for _ in range(3): p = [p[0]] + sum(([(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]), (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])] for a, b in zip(p, p[1:])), []) + [p[-1]]
        return p
    path = W(LineString(smooth(pts))).buffer(1.7)
    p2 = [(l[0] + (l[2] - l[0]) * r_.uniform(.3, .7), l[1]), (l[0] + (l[2] - l[0]) * r_.uniform(.25, .75), (l[1] + l[3]) / 2), (l[0] + (l[2] - l[0]) * r_.uniform(.3, .7), l[3])]
    path = unary_union([path, W(LineString(smooth(p2))).buffer(1.5)])
    ground(lawn.difference(path), LAWN, 1.0, world=True)
    cl = W(Point(l[0] + (l[2] - l[0]) * r_.uniform(.3, .7), l[1] + (l[3] - l[1]) * r_.uniform(.3, .7))).buffer(r_.uniform(20, 30))
    free = lawn.buffer(-3).difference(path.buffer(2.5))
    if kind == 'orchard':                                         # a regular grove, as in the Vega's olive and fruit plots
        for u in np.arange(l[0] + 9, l[2] - 6, 9.0):
            for v in np.arange(l[1] + 9, l[3] - 6, 9.0):
                w_ = W(Point(u, v)).coords[0]
                if free.contains(Point(w_)) and not cl.contains(Point(w_)): TREES.append((*w_, 2.9, 'park'))
    elif kind == 'meadow':
        scatter(free.difference(lawn.buffer(-16)).difference(cl), 1 / 120, 6.5, 'park', (3.2, 5.0))
    else: scatter(free.difference(cl), 1 / 135, 6.5, 'park', (3.2, 5.0))
    if q.area > 9000 and r_.uniform() < .6:
        pg = Point(cl.centroid.x + 4, cl.centroid.y - 3).buffer(7.5).intersection(lawn); ground(pg, SAND, 0, world=True)
def civic_school(R, q):
    u0, v0, u1, v1 = R
    cls_ = [bx(u0 + 6, v0 + 6, u0 + 96, v0 + 20), bx(u0 + 6, v0 + 20, u0 + 20, v0 + 74)]; gym = bx(u1 - 44, v0 + 6, u1 - 6, v0 + 38)
    b = add(cls_, 2, 'civic', 'civic') + add([gym], 1, 'civic', 'hall', h=9)
    ground(bx(u0 + 26, v0 + 26, u1 - 50, v0 + 74), PAVE, 0)
    pf = bx(u0 + 26, v0 + 80, u0 + 86, v0 + 108); ground(pf, PITCH, 0.6); DETAIL.append((W(pf).exterior, (255, 255, 255), 2))
    garden(q, b, col=LAWN, apron=4, soft=4, trees=1 / 140, cross=False)
    NUMS.append((0.5, W(cls_[0]).centroid.coords[0], 'School: primary + secondary'))
def civic_community(R, q):
    civic_library(R, q); NUMS.pop(); _, pt, _ = NUMS.pop(); NUMS.append((1, pt, 'Community centre + library'))
def civic_agschool(R, q):
    u0, v0, u1, v1 = R
    main = [bx(u0 + 6, v0 + 6, u0 + 70, v0 + 20), bx(u0 + 6, v0 + 20, u0 + 20, v0 + 50)]
    gh = [bx(u0 + 82 + i * 15, v0 + 8, u0 + 92 + i * 15, v0 + 48) for i in range(int((u1 - u0 - 92) // 15))]
    b = add(main, 2, 'civic', 'civic') + add(gh, 1, 'civic', 'hall', h=4.5)
    for g in gh: ROOF.append((W(LineString([((g.bounds[0] + g.bounds[2]) / 2, g.bounds[1]), ((g.bounds[0] + g.bounds[2]) / 2, g.bounds[3])])), (150, 160, 172), 1))
    for j, u in enumerate(np.arange(u0 + 6, u1 - 6, 12.0)):
        ground(bx(u, v0 + 60, min(u + 11, u1 - 6), v1 - 6), ALLOT_COLS[j % 5], 0.5)
    garden(q, b, col=LAWN, apron=4, soft=4, trees=1 / 300, cross=False)
    NUMS.append((0.5, W(main[0]).centroid.coords[0], 'Farm school: greenhouses + test fields'))
NEED = dict(sports_ground=(108, 72), sports_hall=(100, 106), training=(120, 66), library=(80, 116), community=(80, 116), health=(70, 60),
            senior=(60, 60), youth=(70, 76), school=(120, 112), agschool=(140, 90))
CIVIC = {(217, 150): civic_sports_ground, (217, 290): civic_sports_hall, (408, 150): civic_training, (408, 290): civic_library,
         (573, 435): civic_health, (573, 290): civic_senior, (573, 150): civic_youth}
civic_parks = []
CIVIC_FOR, _todo = {}, list(A.get('civic_fns', []))
if A['n'] != 1:
    for q in sorted(plots['civic'], key=lambda q: -q.area):        # each facility on the largest public plot that holds it
        R = rect_of(q, 4.0)
        if not R: continue
        fn_ = next((f for f in _todo if R[2] - R[0] >= NEED[f][0] and R[3] - R[1] >= NEED[f][1]), None)
        if fn_: CIVIC_FOR[id(q)] = globals()['civic_' + fn_]; _todo.remove(fn_)
    if _todo: print('facilities without a plot:', _todo, [tuple(round(t) for t in (lambda R: (R[2]-R[0], R[3]-R[1]))(rect_of(q, 4.0) or (0,0,0,0))) for q in plots['civic']])
for i, q in enumerate(sorted(plots['civic'], key=lambda q: (round(Lc(q).centroid.y / 140), Lc(q).centroid.x))):
    R = rect_of(q, 4.0); c = Lc(q).centroid
    if A['n'] == 1: fn = next((f for (su, sv), f in CIVIC.items() if R and abs(c.x - su) < 40 and abs(c.y - sv) < 40), None)
    else: fn = CIVIC_FOR.get(id(q))
    if fn: fn(R, q)
    else: civic_park(q, 100 + i, ('grove', 'meadow', 'orchard', 'grove', 'meadow')[i % 5] if q.area > 9000 else 'grove'); civic_parks.append(q)
    if not fn and A['n'] != 1: NUMS.append((8.5, q.centroid.coords[0], 'Public land kept as park (reserve for public buildings)'))
if NEWNET: nn_build()                                             # housing, the long building, employment, public facilities, squares, walks
if NEWNET and os.environ.get('DUMP_NN'): nn_dump(os.environ['DUMP_NN'])
# ---------------------------------------------------------------- civic square
for q in plots['square']:
    R = rect_of(q, 0) or Lc(q).bounds; u0, v0, u1, v1 = R; ground(q, PLAZA, 0, world=True)
    for u in np.arange(u0 + 8, u1 - 4, 8.0): DETAIL.append((W(LineString([(u, v0 + 2), (u, v1 - 2)])), (231, 208, 205), 1))
    for v in np.arange(v0 + 8, v1 - 4, 8.0): DETAIL.append((W(LineString([(u0 + 2, v), (u1 - 2, v)])), (231, 208, 205), 1))
    wm = bx(u0 + 26, v1 - 44, u0 + 86, v1 - 30); ground(wm, WATER, 0); DETAIL.append((W(wm).exterior, (140, 170, 186), 2))
    for u in np.arange(u1 - 62, u1 - 8, 9.0):
        for v in np.arange(v0 + 14, v0 + 78, 9.0): TREES.append((*W(Point(u, v)).coords[0], 3.1, 'blossom'))
    add([bx(u0 + 18, v0 + 16, u0 + 40, v0 + 28)], 1, 'civic', 'civic', h=4.5)
    NUMS.append((9, W(Point((u0 + u1) / 2 - 6, (v0 + v1) / 2 + 4)).coords[0], A.get('square_name', 'Civic square')))
# ---------------------------------------------------------------- neighbourhood parks
for i, q in enumerate(sorted(plots['park'], key=lambda q: -q.area)):
    civic_park(q, 300 + i); NUMS.append((9.5, q.centroid.coords[0], 'Central park: lawns, grove, play') if ALT == 'residents' and q.area > 20000 else (18, q.centroid.coords[0], 'Neighbourhood park'))
# ---------------------------------------------------------------- farmland (farmers): crop strips, furrows, orchards, hedgerows, farm tracks
for i, q in enumerate(sorted(plots['agri'], key=lambda q: Lc(q).centroid.x)):
    l = Lc(q); u0, v0, u1, v1 = l.bounds; inner = l.buffer(-4)
    if inner.is_empty: continue
    ground(q, (214, 208, 170), 0.4, world=True)
    if i % 3 == 1:                                                 # an orchard, rows 7 m apart
        for u in np.arange(u0 + 6, u1 - 3, 7.0):
            for v in np.arange(v0 + 6, v1 - 3, 7.0):
                if inner.contains(Point(u, v)): TREES.append((*W(Point(u, v)).coords[0], 2.6, 'park'))
        if not any(t[2].startswith('Orchards') for t in NUMS): NUMS.append((12.5, W(inner.representative_point()).coords[0], 'Orchards (olive, almond, fruit)'))
    else:                                                          # irrigated strips, 24 m wide, furrows along them
        for j, u in enumerate(np.arange(u0, u1, 24.0)):
            st = bx(u + 1.5, v0, u + 22.5, v1).intersection(inner)
            if st.is_empty: continue
            ground(st, ALLOT_COLS[(j + i) % 5], 0.5)
            for uf in np.arange(u + 5, u + 21, 4.0):
                fl_ = LineString([(uf, v0), (uf, v1)]).intersection(st.buffer(-1.5))
                if not fl_.is_empty: DETAIL.append((W(fl_), (186, 182, 140), 1))
        if not any(t[2].startswith('Irrigated') for t in NUMS): NUMS.append((12, W(inner.representative_point()).coords[0], 'Irrigated fields + vegetable plots'))
    for e_ in [g for g in getattr(q.buffer(-2.0), 'geoms', [q.buffer(-2.0)]) if g.geom_type == 'Polygon']:
        row(e_.exterior, 9.0, 'park', 2.6)                         # hedgerow on the field edge
    for e_ in [g for g in getattr(q.buffer(-0.8), 'geoms', [q.buffer(-0.8)]) if g.geom_type == 'Polygon']:
        DETAIL.append((e_.exterior, DITCH_C, 2))                   # irrigation ditch round the field (schematic)

# ---------------------------------------------------------------- streets: carriageways, street trees
if NEWNET: nn_streets()
else:
    SPG = spine.intersection(dev)
    ped = unary_union([zone['civic'], zone['square']]).buffer(-10)
    car = []
    for ln, w, kind in road_axes:
        if kind == 'local': car.append(ln.buffer(3.0, cap_style=2).difference(ped).difference(SPG))
        elif kind == 'avenue': car.append(ln.buffer(7.0, cap_style=2))
        elif kind == 'boulevard': car.append(ln.buffer(10.5, cap_style=2))
        else: car.append(ln.buffer(4.5, cap_style=2))
    CAR = unary_union(car).intersection(dev).buffer(0)
    MEDIAN = unary_union([ln.buffer(2.6, cap_style=2) for ln, w, kind in road_axes if kind == 'boulevard']).intersection(dev)
    MEDIAN = MEDIAN.difference(unary_union([ln.buffer(w / 2 + 2, cap_style=2) for ln, w, kind in road_axes if kind != 'boulevard']))
    bld_u = unary_union([b['g'] for b in BLD]); devc = dev.buffer(-0.5)
    for i, (ln, w, kind) in enumerate(road_axes):
        others = unary_union([l2.buffer(w2 / 2 + 3, cap_style=2) for j, (l2, w2, k2) in enumerate(road_axes) if j != i] + [SPG.buffer(1)])
        off = w / 2 - 2.3
        for side in ('left', 'right'):
            if kind == 'local' and side == 'right' and w < 15: continue
            row(ln.parallel_offset(off, side), 11.0 if kind != 'local' else 12.5, 'street', 3.2 if kind != 'local' else 2.8, clip=devc, avoid=others, phase=0 if side == 'left' else 5.5)
        if kind == 'boulevard': row(ln, 11.0, 'blossom', 3.4, clip=devc, avoid=others)
    row(north_edge.parallel_offset(1.2, 'right'), 12.0, 'street', 3.0, clip=P.buffer(3), avoid=unary_union([l2.buffer(w2 / 2 + 2, cap_style=2) for l2, w2, k2 in road_axes] + [spine]))
# green link from Churriana to the river: promenade, tree alley, lawns
prom = Polygon()
if not (NEWNET and NOSPINE):
    prom = spine_line.buffer(3.2, cap_style=2).intersection(SPG)
    ground(SPG.buffer(-2).difference(spine_line.buffer(13, cap_style=2)).difference(CAR.buffer(2)).buffer(-2).buffer(1.5), LAWN, 1.0, world=True)
    for side in ('left', 'right'):
        row(spine_line.parallel_offset(8.0, side), 10.0, 'street', 3.4, clip=SPG.buffer(-1), avoid=CAR.buffer(3))
    scatter(SPG.buffer(-5).difference(spine_line.buffer(15, cap_style=2)).difference(CAR.buffer(5)), 1 / 190, 8, 'park')
    NUMS.append((17, spine_line.interpolate(0.30, normalized=True).coords[0], 'Green link from Churriana to the river'))

# ---------------------------------------------------------------- linear river park (the owner's line) + path + gates
def outside_offset(ln, d):
    for side in ('left', 'right'):
        o = ln.parallel_offset(d, side)
        if not P.buffer(1).contains(o.interpolate(0.5, normalized=True)): return o
rp_line = outside_offset(river_edge, 14); rp_line = max(lines(rp_line), key=lambda l: l.length)
rp_line = LineString(chaikin(list(rp_line.simplify(6).coords), 3)[1:-1]).intersection(river_all.buffer(-3))
d_ = json.load(open(A1F))
def smooth_line(c, n=2):
    c = [tuple(q) for q in c]
    for _ in range(n): c = [c[0]] + sum(([(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]), (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])] for a, b in zip(c, c[1:])), []) + [c[-1]]
    return LineString(c)
DBOX = box(DFRAME[0], DFRAME[1], DFRAME[0] + DFRAME[2], DFRAME[1] + DFRAME[3])
RIVER_D = unary_union([smooth_line(r) for w_ in d_['water'] if w_['ww'] in ('river', 'canal') for r in w_['r'] if len(r) > 1 and LineString(r).intersects(DBOX)])
RIVER = RIVER_D.intersection(box(X0, Y0, X1, Y1))
gate = Point(spine_line.intersection(river_all.buffer(-1)).representative_point()) if spine_line.intersects(river_all) else None
scatter(river_all.intersection(RIVER.buffer(18)).difference(RIVER.buffer(6.5)).difference(rp_line.buffer(3)), 1 / 36, 4.6, 'ripa', (3.0, 4.8))
# the strip between the owner's park line and the fence near the west tip: today's track, kept as a river promenade
_U = unary_union([river_all, P]); PROMENADE = _U.buffer(10).buffer(-10).difference(_U).buffer(0.6)
scatter(river_all.buffer(-3).difference(RIVER.buffer(18)).difference(rp_line.buffer(3.5)), 1 / 95, 6.5, 'park', (3.2, 5.0))
NUMS.append((19, rp_line.interpolate(0.47, normalized=True).coords[0], 'Linear river park (our line)'))

# ---------------------------------------------------------------- buffer to the base: tree screen, sports fields, allotments, solar field
b0, b1 = (np.array(c) for c in sorted(BND.coords, key=lambda c: -c[1])); bt = (b1 - b0) / np.linalg.norm(b1 - b0)
bn = np.array([bt[1], -bt[0]]); bn = bn if P.contains(Point(*(b0 + 300 * bt + 30 * bn))) else -bn
BL = float(np.linalg.norm(b1 - b0))
def BF(s, t): return tuple(b0 + s * bt + t * bn)
def bbx(s0, t0, s1, t1): return Polygon([BF(s0, t0), BF(s1, t0), BF(s1, t1), BF(s0, t1)])
bz = buffer_zone.buffer(-2.5)
# the owner's train line (alt_landuse.py): on a reserve along the north edge, and in the buffer just inside the base boundary
TRAIN = unary_union([rail_north, rail_branch]); BALLAST = (229, 226, 222)
rail_bed = unary_union([rail_branch.buffer(4.5).intersection(P), rail_strip.intersection(dev.buffer(1))]).buffer(0)
ground(rail_bed, BALLAST, 0, world=True)
bzf = bz.difference(rail_branch.buffer(9))                        # the buffer's open land, clear of the track
if NEWNET: bzf = bzf.difference(NN_ACCESS)                        # and of the paths to the stations
F0 = RAIL_T + 21                                                  # the fields start here (m from the boundary)
buf_path = LineString([BF(0, RAIL_T + 13), BF(BL, RAIL_T + 13)]).intersection(buffer_zone).difference(rail_branch.buffer(7))
scatter(bzf.intersection(bbx(0, 2, BL, RAIL_T - 8)), 1 / 34, 4.6, 'park', (3.0, 4.8))      # tree screen between the fence and the track
_pitch_s = (70, 200)
if NEWNET:                                                        # pitches where no station path crosses
    _pitch_s = []
    for s0 in np.arange(40, 420, 5.0):
        if len(_pitch_s) < 2 and not bbx(s0 - 6, F0, s0 + 111, F0 + 68).intersects(NN_ACCESS) and all(abs(s0 - o) > 125 for o in _pitch_s): _pitch_s.append(float(s0))
for k_, s in enumerate(_pitch_s):                                 # two football pitches
    pt = bbx(s, F0, s + 105, F0 + 68).intersection(bzf)
    if pt.geom_type != 'Polygon': pt = max(polys(pt), key=lambda q: q.area)
    ground(pt, PITCH, 0.6, world=True)
    DETAIL.append((pt.exterior, (255, 255, 255), 2)); DETAIL.append((LineString([BF(s + 52.5, F0), BF(s + 52.5, F0 + 68)]), (255, 255, 255), 2)); DETAIL.append((Point(BF(s + 52.5, F0 + 34)).buffer(9.15).exterior, (255, 255, 255), 2))
for i in range(3):
    for t0 in (F0, F0 + 38):
        ct = bbx(330 + i * 24, t0, 348 + i * 24, t0 + 34).intersection(bzf)
        if ct.geom_type != 'Polygon' or ct.area < 300: continue
        ground(ct, TRACK, 0, world=True); DETAIL.append((ct.exterior, (255, 255, 255), 2))
bb = bbx(_pitch_s[0] + 108, F0 + 4, _pitch_s[0] + 126, F0 + 30) if NEWNET and _pitch_s else bbx(178, F0 + 4, 196, F0 + 30)
if not (NEWNET and bb.intersects(NN_ACCESS)): BLD.append(dict(g=bb, fl=1, use='civic', kind='civic', h=4.5))
NUMS.append((14, BF((_pitch_s[0] + 52) if NEWNET and _pitch_s else 122, F0 + 34), 'Sports fields in the buffer'))
for s in np.arange(440, 1010, 12.5):
    for t0 in np.arange(F0, 126, 19.0):
        cell = bbx(s, t0, s + 11, t0 + 17.5).intersection(bzf)
        if cell.area > 120: ground(cell, ALLOT_COLS[int(rs.integers(0, 5))], 0.5, world=True)
NUMS.append((15, BF(725, F0 + 36), 'Allotment gardens'))
for s in np.arange(1050, BL - 20, 7.0):
    rw = bbx(s, F0, s + 3.3, 128).intersection(bzf.buffer(-4))
    if rw.area > 30: ground(rw, SOLAR, 0, world=True)
NUMS.append((16, BF(1300, F0 + 36), 'Solar field'))

# ---------------------------------------------------------------- new school on the vacant plot in Las Gabias (outside the base)
sx0, sy0, sx1, sy1 = SCHOOL.bounds
sch = [box(sx0 + 6, sy1 - 22, sx1 - 8, sy1 - 8), box(sx0 + 6, sy1 - 92, sx0 + 20, sy1 - 22), box(sx1 - 30, sy1 - 78, sx1 - 8, sy1 - 50)]
sch = [g.intersection(SCHOOL.buffer(-3)) for g in sch]
crt = box(sx0 + 30, sy0 + 22, sx1 - 10, sy0 + 50).intersection(SCHOOL.buffer(-3))
yard = SCHOOL.buffer(-2).difference(unary_union(sch).buffer(3.5)).difference(crt.buffer(2)).buffer(-3).buffer(2.4)
if NOSCHOOL: crt, yard = Polygon(), Polygon()                     # (owner) the Las Gabias school plot left out of this sheet
else:
    for g in polys(unary_union(sch[:2])): BLD.append(dict(g=g, fl=2, use='civic', kind='civic', h=7.5))
    BLD.append(dict(g=sch[2], fl=1, use='civic', kind='hall', h=7.5))
    NUMS.append((10, (sx0 + 13, sy1 - 60), 'New school on the vacant plot in Las Gabias'))

# ---------------------------------------------------------------- numbered places: 1, 2, 3 … in the order of the programme, one number per name
_order = []
for num, pt, name in sorted(NUMS, key=lambda t: t[0]):
    if name not in _order: _order.append(name)
NUMS[:] = [(_order.index(name) + 1, pt, name) for num, pt, name in NUMS]
# ---------------------------------------------------------------- numbers of the hypothesis
fp = {k: sum(b['g'].area for b in BLD if b['use'] == k) for k in ('housing', 'mixed', 'work', 'civic')}
gfa_flats = n_homes_fp + mixed_fp; homes = gfa_flats * 0.85 / 90
print('buildings %d · footprint m2: %s' % (len(BLD), {k: round(v) for k, v in fp.items()}))
print('flats floor area %.0f m2 → about %d homes (estimate: × 0.85 ÷ 90 m2) · trees %d' % (gfa_flats, round(homes, -1), len(TREES)))
if NEWNET and os.environ.get('DUMP_SOL'):                          # the new volumes, streets, walks and trees for the laser panel (panel_engrave.py)
    _pw = unary_union([W(p_) for p_ in PASSAGES]).buffer(0) if PASSAGES else Polygon(); _sol = []
    _taken = Polygon()
    for b in sorted(BLD, key=lambda b: -b['h']):                     # taller first; a lower one that overlaps it loses the overlap (no lines through faces)
        if not b['g'].intersects(dev.buffer(5)): continue
        _g = b['g'].difference(_taken).buffer(0) if not _taken.is_empty else b['g']; _taken = unary_union([_taken, b['g']]).buffer(0)
        b = dict(b, g=max(polys(_g), key=lambda q: q.area) if polys(_g) else Polygon())
        if b['g'].is_empty: continue
        for q in polys(b['g'].difference(_pw) if not _pw.is_empty else b['g']):
            if q.area > 8: _sol.append(dict(r=list(q.exterior.coords), z0=0.0, z1=b['h'], k=b['kind']))
        if not _pw.is_empty and b['h'] > 6:                          # open underneath: the building starts at 4.5 m
            for q in polys(b['g'].intersection(_pw)):
                if q.area > 8: _sol.append(dict(r=list(q.exterior.coords), z0=4.5, z1=b['h'], k='passage'))
    _cw = unary_union([W(l).buffer(cw / 2, cap_style=2) for l, w, cw, k in STREETS_L if k in ('main', 'sec')]).buffer(0)
    for q in polys(_cw.intersection(dev.buffer(30))):
        for r_ in [q.exterior] + list(q.interiors): _sol.append(dict(l=list(r_.coords), z=0.0))
    for w in WALKS: _sol.append(dict(l=list(W(w).coords), z=0.0))
    _kept = []
    for x, y, r, kind in TREES:                                     # one tree in about every 22 m: the panel stays readable
        if dev.contains(Point(x, y)) and all((x - a) ** 2 + (y - b_) ** 2 > 484 for a, b_ in _kept[-400:]):
            _kept.append((x, y)); _sol.append(dict(tree=[x, y], r=r, h=max(5.0, 2.3 * r)))
    json.dump(_sol, open(os.environ['DUMP_SOL'], 'w')); print('dumped', len(_sol), 'for the laser panel'); sys.exit(0)

# ================================================================ drawing
def tp(q): return ((q[0] - X0) * K, (Y1 - q[1]) * K)
def paint(img, g, col, T=None):
    T = T or tp; dr = ImageDraw.Draw(img)
    for p in polys(g):
        ext = [T(c) for c in p.exterior.coords]
        if not p.interiors: dr.polygon(ext, fill=col); continue
        xs = [c[0] for c in ext]; ys = [c[1] for c in ext]; ox, oy = int(min(xs)) - 1, int(min(ys)) - 1
        m = Image.new('L', (int(max(xs)) - ox + 2, int(max(ys)) - oy + 2), 0); dm = ImageDraw.Draw(m)
        dm.polygon([(x - ox, y - oy) for x, y in ext], fill=255)
        for h in p.interiors: dm.polygon([(x - ox, y - oy) for x, y in (T(c) for c in h.coords)], fill=0)
        img.paste(col, (ox, oy), m)
def stroke(dr, g, col, w, T=None):
    T = T or tp
    for p in getattr(g, 'geoms', [g]):
        if p.is_empty: continue
        if p.geom_type == 'Polygon':
            for r in [p.exterior] + list(p.interiors): dr.line([T(c) for c in r.coords], fill=col, width=w, joint='curve')
        elif p.geom_type in ('LineString', 'LinearRing'): dr.line([T(c) for c in p.coords], fill=col, width=w, joint='curve')
def dashed(dr, ln, col, w, on, off, T=None):
    T = T or tp
    for l in lines(ln):
        s = 0.0
        while s < l.length:
            a, b = l.interpolate(s), l.interpolate(min(s + on, l.length)); dr.line([T((a.x, a.y)), T((b.x, b.y))], fill=col, width=w); s += on + off
def spaced(dr, xy_, text, font, fill, stroke_fill=None, sw=0, gap=0.0, anchor='m'):
    """text with letter spacing, centred on xy_ (anchor 'm') or starting there ('l')"""
    ws = [dr.textlength(ch, font=font) for ch in text]; tot = sum(ws) + gap * (len(text) - 1)
    x = xy_[0] - (tot / 2 if anchor == 'm' else 0)
    for ch, w in zip(text, ws):
        dr.text((x, xy_[1]), ch, font=font, fill=fill, anchor='lm', stroke_width=sw, stroke_fill=stroke_fill); x += w + gap

def smooth_noise(shape, cell, seed):
    r_ = np.random.default_rng(seed); h, w = shape
    small = r_.normal(size=(h // cell + 3, w // cell + 3)).astype(np.float32)
    big = np.asarray(Image.fromarray(small).resize((w, h), Image.BICUBIC)); return big / (np.abs(big).max() + 1e-6)
SPR = {}
def sprite(r_px, kind, var):
    key = (int(round(r_px)), kind, var)
    if key in SPR: return SPR[key]
    r_ = np.random.default_rng(hash(key) % (2 ** 31)); rp = max(2.0, float(key[0])); n = int(2 * rp + 8); c = n / 2
    yy, xx = np.mgrid[0:n, 0:n] + 0.5; dx, dy = xx - c, yy - c; d = np.hypot(dx, dy); ang = np.arctan2(dy, dx)
    rr = rp * (1 + 0.09 * np.sin(3 * ang + r_.uniform(0, 6.3)) + 0.06 * np.sin(5 * ang + r_.uniform(0, 6.3)) + 0.04 * np.sin(9 * ang + r_.uniform(0, 6.3)))
    a = np.clip((rr - d) / max(1.0, rp * 0.14), 0, 1)
    tex = ndimage.gaussian_filter(r_.normal(size=(n, n)), max(0.7, rp / 4.5)); tex = tex / (np.abs(tex).max() + 1e-6)
    light = np.clip((dx * 0.45 + dy * 0.9) / rp, -1, 1)
    base = {'park': (124, 150, 94), 'ripa': (104, 134, 86), 'street': (158, 178, 122), 'blossom': (226, 164, 172)}[kind]
    f = 1 + 0.17 * tex + 0.13 * light - 0.10 * np.clip((d / rr - 0.72) / 0.28, 0, 1)
    rgb = np.clip(np.array(base, np.float32)[None, None, :] * f[..., None], 0, 255)
    al = a * {'park': 0.94, 'ripa': 0.95, 'street': 0.86, 'blossom': 0.9}[kind]
    im = Image.fromarray(np.dstack([rgb, al * 255]).astype(np.uint8), 'RGBA'); SPR[key] = im; return im

# ---------------------------------------------------------------- the existing situation round the site (drawn: no aerial photo)
BG, BLOCK, EXB, BASE_T = (255, 255, 255), (240, 240, 240), (225, 225, 225), (246, 246, 245)
MAIN_F, MAIN_C, ROAD_C, FIELD_L, DITCH = (226, 226, 226), (206, 206, 206), (224, 224, 224), (232, 232, 230), (168, 204, 234)
SWID = {'motorway': 24, 'trunk': 20, 'primary': 15, 'secondary': 12, 'tertiary': 10, 'motorway_link': 8, 'trunk_link': 8, 'primary_link': 8,
        'secondary_link': 7, 'tertiary_link': 7, 'residential': 7.5, 'unclassified': 7, 'living_street': 6, 'pedestrian': 5, 'service': 4.5, 'track': 3.5}
MAJOR = ('motorway', 'trunk', 'primary', 'secondary', 'tertiary')
lx0, ly0, lx1, ly1 = DBOX.buffer(80).bounds
def near(r): return any(lx0 < c[0] < lx1 and ly0 < c[1] < ly1 for c in r)
def _poly(ring, holes=()):
    try: g = Polygon(ring, holes)
    except Exception: return []
    return polys(g if g.is_valid else g.buffer(0))
_out = unary_union([P.buffer(-2), SCHOOL])
TODAY = [q for b_ in d_['buildings'] for poly in b_['r'] if len(poly[0]) > 3 and near(poly[0][:1]) for q in _poly(poly[0], poly[1:]) if not q.intersects(_out)]
B2040 = [q for o in json.load(open(BAU)) if near(o['r'][:1]) for q in _poly(o['r']) if not q.intersects(_out)]
EXIST = TODAY + B2040                                             # the existing situation: today (Catastro / OSM) + the 2040 projection of the plans in force
STREETS = [(LineString(r), s_['hw']) for s_ in d_['streets'] if s_.get('hw') in SWID for r in s_['r'] if len(r) > 1 and near(r)]
FIELDS = [LineString(q[0]) for q in d_['parcels'] if len(q[0]) > 3 and near(q[0])]
DITCHES = [(smooth_line(r, 1), 3 if w_['ww'] in ('canal', 'stream') else 2) for w_ in d_['water'] if w_['ww'] in ('canal', 'stream', 'ditch', 'drain')
           for r in w_['r'] if len(r) > 1 and near(r)]
T4 = Transformer.from_crs(4326, 25830, always_xy=True)
RWY = [T4.transform(-3.635537, 37.139086), T4.transform(-3.636024, 37.127378)]       # runway thresholds (RD 118/2019 art. 3)
print('existing buildings in the diagram frame: today %d + projection to 2040 %d' % (len(TODAY), len(B2040)))

SUN = np.array([-0.42, 0.91]) / np.hypot(0.42, 0.91)             # shadows fall to the north-north-west (sun in the south-south-east)
def cast(mask, length_m):
    """a boolean mask swept along the shadow direction by length_m"""
    out = np.zeros_like(mask); ddx, ddy = SUN[0] * length_m * K, -SUN[1] * length_m * K; H_, W_ = mask.shape
    steps = max(1, int(math.ceil(max(abs(ddx), abs(ddy)))))
    for s in range(1, steps + 1):
        ox, oy = int(round(ddx * s / steps)), int(round(ddy * s / steps))
        ys0, ys1 = max(0, oy), min(H_, H_ + oy); xs0, xs1 = max(0, ox), min(W_, W_ + ox)
        out[ys0:ys1, xs0:xs1] |= mask[ys0 - oy:ys1 - oy, xs0 - ox:xs1 - ox]
    return out
def shade(M, alpha_u8, blur, col):
    sa = np.asarray(Image.fromarray(alpha_u8).filter(ImageFilter.GaussianBlur(blur)), np.float32)[..., None] / 255
    arr = np.asarray(M).astype(np.float32); arr = arr * (1 - sa) + np.array(col, np.float32) * sa
    return Image.fromarray(arr.clip(0, 255).astype(np.uint8))
def rline(dr, g, col, w):
    """a street band with round ends, so that ways that meet leave no notch"""
    pts = [tp(c) for c in g.coords]; dr.line(pts, fill=col, width=w, joint='curve')
    if w > 3:
        for x, y in (pts[0], pts[-1]): dr.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=col)

def render_map():
    fr = box(X0, Y0, X1, Y1).buffer(40)
    M = Image.new('RGB', (MW, MH), BG); dr = ImageDraw.Draw(M)
    for ln in FIELDS:                                             # field boundaries of the Vega (rustic parcels), very quiet
        if ln.intersects(fr): dr.line([tp(c) for c in ln.coords], fill=FIELD_L, width=px(2))
    paint(M, EAST, BASE_T)
    ex = [q for q in EXIST if q.intersects(fr)]
    m = Image.new('L', (MW, MH), 0); dm = ImageDraw.Draw(m)
    for q in ex: dm.polygon([tp(c) for c in q.exterior.coords], fill=255)
    # the ground of the built-up blocks: a soft halo round the existing buildings
    blk = m.filter(ImageFilter.GaussianBlur(12 * K)).point(lambda v: 255 if v > 26 else 0); paint(blk, EAST, 0)
    M.paste(BLOCK, (0, 0), blk.filter(ImageFilter.GaussianBlur(max(0.6, 1.4 * SCALE)))); del blk
    st = sorted([(g, hw) for g, hw in STREETS if g.intersects(fr)], key=lambda t: SWID[t[1]])
    for g, hw in st: rline(dr, g, MAIN_C if hw in MAJOR else ROAD_C, max(1, int(round(SWID[hw] * K))) + 2 * px(2))
    for g, hw in st: rline(dr, g, MAIN_F if hw in MAJOR else (255, 255, 255), max(1, int(round(SWID[hw] * K))))
    for g, wd in DITCHES:
        if g.intersects(fr): dr.line([tp(c) for c in g.coords], fill=DITCH, width=px(wd), joint='curve')
    TEX = Image.new('L', (MW, MH), 0)
    def G(g, col, tex=0.0):
        if g.is_empty: return
        paint(M, g, col); paint(TEX, g, int(255 * tex))
    G(river_all, LAWN2, 1.0)
    # existing buildings: light grey with a soft shadow (after the river park, so that a building inside its outline stays visible)
    M = shade(M, cast(np.asarray(m) > 0, 6.5).astype(np.uint8) * 105, max(0.8, 3.0 * SCALE), (124, 124, 124)); del m
    dr = ImageDraw.Draw(M)
    for q in ex:
        paint(M, q, EXB); paint(TEX, q, 0)
    if not NOSCHOOL: G(SCHOOL.buffer(-1), PAVE); G(yard, LAWN, 1.0); G(crt, TRACK)
    G(dev, PAVE); G(buffer_zone, MEADOW, 1.0)
    for g, col, tex in GROUND: G(g, col, tex)
    G(CAR, ASPH); G(MEDIAN, LAWN, 1.0)
    G(prom, PAVE); G(rp_line.buffer(2.0), PATH); G(buf_path.buffer(1.9), PATH); G(PROMENADE, PATH)
    if gate is not None: G(gate.buffer(13).intersection(river_all.union(SPG)), PAVE)
    # soft, slightly mottled greens
    arr = np.asarray(M).astype(np.float32); t = np.asarray(TEX, np.float32)[..., None] / 255
    n = 0.075 * smooth_noise((MH, MW), px(150), 3) + 0.05 * smooth_noise((MH, MW), px(38), 4) + 0.025 * smooth_noise((MH, MW), px(9), 5)
    arr *= 1 + n[..., None] * t; M = Image.fromarray(arr.clip(0, 255).astype(np.uint8)); del arr, t, n
    dr = ImageDraw.Draw(M)
    stroke(dr, RIVER, RIVER_BLUE, px(18))
    for g, col, w in DETAIL: stroke(dr, g, col, px(w * 1.6))
    if not crt.is_empty: stroke(dr, crt.exterior, (255, 255, 255), px(3))
    # shadows: new buildings by height, trees
    sh = np.zeros((MH, MW), bool)
    for hc in sorted({round(b['h'] / 3) * 3 for b in BLD}):
        m = Image.new('L', (MW, MH), 0)
        for b in BLD:
            if round(b['h'] / 3) * 3 == hc: paint(m, b['g'], 255)
        sh |= cast(np.asarray(m) > 0, max(3.0, hc) * 0.72); del m
    ts = Image.new('L', (MW, MH), 0); dt = ImageDraw.Draw(ts)
    for x, y, r, kind in TREES:
        cx, cy = tp((x + SUN[0] * r * 0.75, y + SUN[1] * r * 0.75)); rr = r * K
        dt.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=150)
    sa = np.maximum(sh.astype(np.uint8) * 112, (np.asarray(ts) * 0.42).astype(np.uint8)); del sh, ts
    M = shade(M, sa, max(0.6, 2.2 * SCALE), (36, 38, 44)); del sa
    dr = ImageDraw.Draw(M)
    # buildings: white, thin dark outline, roof lines, stair cores
    for b in BLD:
        g = b['g']; paint(M, g, ROOF_F)
        ins = g.buffer(-1.5, join_style=2)
        if not ins.is_empty: stroke(dr, ins, ROOF_L, px(2))
        if b['kind'] == 'hall':
            l = Lc(g); lb = l.bounds; inner = l.buffer(-1.6, join_style=2)
            along_u = (lb[2] - lb[0]) >= (lb[3] - lb[1])
            for c_ in np.arange((lb[0] if along_u else lb[1]) + 7, (lb[2] if along_u else lb[3]) - 3, 7.0):
                ln = LineString([(c_, lb[1]), (c_, lb[3])]) if along_u else LineString([(lb[0], c_), (lb[2], c_)])
                stroke(dr, W(ln.intersection(inner)), (204, 212, 221), px(2))
        elif b['use'] in ('housing', 'mixed') or b['kind'] == 'office':
            inner = g.buffer(-3.2); ring = g.exterior; s = 13.0; got = []
            dd = (D if b['use'] == 'housing' else 13.5) / 2
            while s < ring.length and not inner.is_empty:
                p0, p1 = ring.interpolate(s), ring.interpolate(min(s + 0.6, ring.length)); tx, ty = p1.x - p0.x, p1.y - p0.y; nn = math.hypot(tx, ty) or 1
                for sg in (1, -1):
                    c_ = (p0.x - sg * ty / nn * dd, p0.y + sg * tx / nn * dd)
                    if inner.contains(Point(c_)):
                        if all((c_[0] - o[0]) ** 2 + (c_[1] - o[1]) ** 2 > 15 ** 2 for o in got): got.append(c_)
                        break
                s += 22.0
            for cx, cy in got:
                sq = [tp((cx + a * eu[0] * 1.7 + b_ * ev[0] * 1.7, cy + a * eu[1] * 1.7 + b_ * ev[1] * 1.7)) for a, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                dr.polygon(sq, fill=(224, 231, 238), outline=(124, 128, 134))
        stroke(dr, g, INK_B, px(3))
    for g, col, w in ROOF: stroke(dr, g, col, px(w))
    if NEWNET: nn_draw_passages(M, dr)
    # trees
    for x, y, r, kind in sorted(TREES, key=lambda t_: -t_[1]):
        cx, cy = tp((x, y)); sp = sprite(r * K, kind, int(x * 7 + y * 3) % 4)
        M.paste(sp, (int(cx - sp.width / 2), int(cy - sp.height / 2)), sp)
    return M

# ---------------------------------------------------------------- lines, numbers and names on the map
DARK, HALO, CTXT = (38, 38, 38), (255, 255, 255, 235), (118, 118, 114)
def rot_label(M, world_pt, text, size, angle=0.0, fill=DARK, halo=HALO, gap=0.0, weight='b', sw=None, T=None):
    f = F(px(size), weight); tmp = ImageDraw.Draw(Image.new('L', (1, 1)))
    tot = sum(tmp.textlength(ch, font=f) for ch in text) + px(gap) * (len(text) - 1); sw = px(sw or size / 6)
    im = Image.new('RGBA', (int(tot) + 4 * sw + 8, int(px(size) * 1.7) + 4 * sw), (0, 0, 0, 0))
    spaced(ImageDraw.Draw(im), (im.width / 2, im.height / 2), text, f, fill, halo, sw, px(gap))
    im = im.rotate(angle, expand=True, resample=Image.BICUBIC)
    x, y = (T or tp)(world_pt); M.paste(im, (int(x - im.width / 2), int(y - im.height / 2)), im)
GRID_A = math.degrees(math.atan2(eu[1], eu[0]))                    # angle of the north edge
BND_A = math.degrees(math.atan2(-bt[1], -bt[0]))                   # along the boundary, reading upwards
def annotate(M):
    dr = ImageDraw.Draw(M)
    dashed(dr, LineString(RWY), (170, 170, 166), px(4), 30, 18)
    dashed(dr, P.exterior.difference(BND.buffer(3)), (48, 48, 48), px(4), 16, 9)
    stroke(dr, EAST.exterior, ACCENT, px(7))
    for ln in (rail_north, rail_branch):                               # the train line: blue dots, as in the owner's sketch
      for l in lines(ln.intersection(box(X0, Y0, X1, Y1))):
        for t in np.arange(7.5, l.length, 15.0):
            q = l.interpolate(float(t)); x, y = tp((q.x, q.y)); r = px(8)
            if ln is rail_branch and q.distance(rail_north) < 11: continue    # the turn-out leaves the main line: no doubled dots
            dr.ellipse((x - r - px(3), y - r - px(3), x + r + px(3), y + r + px(3)), fill=(255, 255, 255)); dr.ellipse((x - r, y - r, x + r, y + r), fill=NAVY)
    if NEWNET: nn_dashes(dr)                                            # the walks: under the numbers and the names
    for num, pt, name in NUMS:
        x, y = tp(pt); r = px(30)
        dr.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255), outline=(30, 30, 30), width=px(4))
        dr.text((x, y - px(1)), str(num), font=F(px(35 if num < 10 else 30), 'b'), fill=(30, 30, 30), anchor='mm')
    if A['n'] == 1: ZL = (((700, 36), 'MIXED-USE FRONT', 36, GRID_A), ((205, 438), 'SHARED CIVIC CENTRE', 46, GRID_A),
                          ((1062, 590), 'HOUSING', 46, GRID_A), ((1458, 300), 'EMPLOYMENT', 40, GRID_A - 90), ((1215, 1010), 'EMPLOYMENT', 40, GRID_A - 90))
    else: ZL = tuple((uvp, NM[k_].replace('\n', ' ').upper(), sz, GRID_A + rot) for k_, uvp, sz, rot in A['mp_labels']
                     if not NEWNET or (ZNL.get(k_, Polygon()).area > 5000 and ZNL[k_].distance(Point(*uvp)) < 120))   # no name where its zone has gone (Alt 3: homes → park)
    if NEWNET: ZL = nn_free_labels(ZL)
    for uvp, text, size, ang in ZL: rot_label(M, xy(*uvp), text, size, ang, gap=5)
    rot_label(M, BF(900, F0 + 36), 'BUFFER TO THE BASE', 40, BND_A, gap=5)
    rot_label(M, xy(1235, -36), 'TRAIN', 34, GRID_A, NAVY, HALO, 10); rot_label(M, BF(585, RAIL_T - 17), 'TRAIN', 34, BND_A, NAVY, HALO, 10)
    rot_label(M, BF(1290, -24), 'NEW BASE BOUNDARY · PARALLEL TO THE RUNWAY, %d m FROM ITS AXIS' % round(RWY_DIST), 27, BND_A, (168, 72, 66), HALO, 4, 'm')
    rp = rp_line.interpolate(0.36, normalized=True); rp2 = rp_line.interpolate(0.40, normalized=True)
    ra = math.degrees(math.atan2(rp2.y - rp.y, rp2.x - rp.x)); ra = ra - 180 if ra > 90 else ra + 180 if ra < -90 else ra
    rot_label(M, (rp.x - 8, rp.y - 8), 'LINEAR RIVER PARK', 40, ra, gap=5)
    for pt, text, size, ang, gap in LABELS: rot_label(M, pt, text, size, ang, CTXT, HALO, gap, 'm')
    rot_label(M, BF(830, -120), 'ARMILLA AIR BASE · STAYS ACTIVE', 44, BND_A, (168, 72, 66), HALO, 9, 'm')
    rot_label(M, (441917, 4109722), 'RÍO DÍLAR', 38, -39, (30, 96, 168), HALO, 9, 'b')
    if NEWNET: nn_annotate(M, [(xy(*uvp), t_, s_, a_) for uvp, t_, s_, a_ in ZL] + [(BF(900, F0 + 36), 'BUFFER TO THE BASE', 40, BND_A)])
    return M
LABELS = [((442330, 4111180), 'CHURRIANA DE LA VEGA', 56, 0, 12), ((441330, 4110020), 'LAS GABIAS', 50, 90, 12),
          ((441760, 4109240), 'VEGA · FARMLAND', 46, 0, 12), ((442330, 4108560), 'ALHENDÍN  ↓', 42, 0, 10)]

# ---------------------------------------------------------------- the layer diagrams (one layer each, on a quiet base)
LAYERS = os.environ.get('LAYERS', 'streets,green,landuse,public').split(',')
# land-use colours of this sheet, in the palette of the reference (the A3 land-use diagram keeps its earlier key)
MKEY = {k_: v_[1] for k_, v_ in KEY.items() if v_[1]}; MKEY.update(buffer=KEY_HATCH, streets=KEY_STREETS)   # one colour key: alt_landuse.py
OLIVE_D, OLIVE_M, OLIVE_L, TEAL, ROSE = (112, 142, 70), (152, 172, 108), (211, 221, 186), (47, 163, 154), (212, 98, 108)
def diagrams(w, keys):
    dx0, dy0, dwm, dhm = DFRAME; k = w / dwm; h = int(round(dhm * k))
    def T(q): return ((q[0] - dx0) * k, (dy0 + dhm - q[1]) * k)
    fr = box(dx0, dy0, dx0 + dwm, dy0 + dhm)
    base = Image.new('RGB', (w, h), (255, 255, 255)); db = ImageDraw.Draw(base)
    paint(base, EAST.intersection(fr), (244, 243, 239), T)
    for q in EXIST: db.polygon([T(c) for c in q.exterior.coords], fill=(222, 222, 219))
    major = unary_union([g for g, hw in STREETS if hw in MAJOR]).intersection(fr).difference(P.buffer(-5))
    riv = RIVER_D.intersection(fr); rw = max(3, int(w / 240))
    stroke(db, riv, RIVER_BLUE, rw, T)
    lw = max(1, int(round(w / 660)))
    dashed(db, LineString(RWY).intersection(fr), (140, 140, 140), lw * 2, 60, 40, T)      # the runway axis the new boundary is parallel to
    stroke(db, EAST.intersection(fr).exterior, ACCENT, lw, T)
    def site_outline(d, col=(60, 60, 60)): stroke(d, P.exterior, col, lw * 2, T)
    def hatch(img, g, col, step=10):
        m = Image.new('L', (w, h), 0); paint(m, g, 255, T); hh = Image.new('L', (w, h), 0); dh = ImageDraw.Draw(hh)
        for c_ in range(-h, w, max(4, int(step * w / 1320))): dh.line([(c_, h), (c_ + h, 0)], fill=255, width=lw)
        img.paste(col, (0, 0), Image.fromarray(np.minimum(np.asarray(m), np.asarray(hh))))
    def dots(d, ln, col, r, step):
        for l in lines(ln):
            for t in np.arange(0, l.length, step):
                q = l.interpolate(float(t)); x, y = T((q.x, q.y)); d.ellipse((x - r, y - r, x + r, y + r), fill=col)
    new_b = unary_union([b['g'] for b in BLD]); out = {}
    if 'streets' in keys and NEWNET:
        im = base.copy(); d = ImageDraw.Draw(im); nn_diag_streets(im, d, T, lw, fr, major, dots); site_outline(d); out['streets'] = im
    elif 'streets' in keys:                                        # streets + connections
        im = base.copy(); d = ImageDraw.Draw(im)
        stroke(d, major, (196, 196, 196), lw * 3, T)
        paint(im, P, (248, 247, 244), T)
        for ln, w_, kind in road_axes:
            if kind == 'local': stroke(d, ln.intersection(dev.buffer(2)), (120, 120, 120), lw * 2, T)
        for ln, w_, kind in road_axes:
            if kind != 'local': stroke(d, ln.intersection(dev.buffer(2)), (20, 20, 20), lw * 6, T)
        stroke(d, north_edge, (20, 20, 20), lw * 6, T)
        g_ = ACCENT; r_ = lw * 2.4
        dots(d, rp_line, g_, r_, 30); dots(d, spine_line.intersection(P), g_, r_, 30); dots(d, buf_path, g_, r_, 30)
        dots(d, rail_north.intersection(fr), NAVY, lw * 2.7, 44); dots(d, rail_branch.intersection(fr).difference(rail_north.buffer(30)), NAVY, lw * 2.7, 44)
        for x_ in ENDS:                                            # where Churriana's streets carry on into the site
            u_, _ = uv((x_, ENDS_XY[x_])); a0, a1 = T(xy(u_, -110)), T(xy(u_, -8)); d.line([a0, a1], fill=(20, 20, 20), width=lw * 3)
            tx, ty = a1[0] - a0[0], a1[1] - a0[1]; n_ = math.hypot(tx, ty); tx, ty = tx / n_, ty / n_; hs = lw * 9
            d.polygon([(a1[0] + tx * hs * 0.6, a1[1] + ty * hs * 0.6), (a1[0] - tx * hs - ty * hs * 0.6, a1[1] - ty * hs + tx * hs * 0.6), (a1[0] - tx * hs + ty * hs * 0.6, a1[1] - ty * hs - tx * hs * 0.6)], fill=(20, 20, 20))
        site_outline(d); out['streets'] = im
    if 'green' in keys:                                            # green network
        im = base.copy(); d = ImageDraw.Draw(im); paint(im, P, (248, 247, 244), T)
        hatch(im, buffer_zone, MKEY['buffer'])
        for g, col, tex in GROUND:
            if col in (LAWN, COURTG, PITCH) or col in ALLOT_COLS: paint(im, g, OLIVE_L, T)
        for g in [SPG.buffer(-2)] + list(plots['park']) + civic_parks + [MEDIAN]: paint(im, g, OLIVE_M, T)
        for g in plots['agri']: paint(im, g, MKEY['agri'], T)
        paint(im, river_all, OLIVE_D, T); stroke(d, riv, RIVER_BLUE, rw, T)
        site_outline(d); out['green'] = im
    if 'landuse' in keys:                                          # land use (the zones of the land-use diagram, same colours)
        im = base.copy(); d = ImageDraw.Draw(im); paint(im, P, (252, 251, 248), T)
        hatch(im, buffer_zone, MKEY['buffer'])
        paint(im, river_all, MKEY['river'], T); stroke(d, riv, RIVER_BLUE, rw, T); paint(im, SPG, MKEY['park'], T)
        for k_ in ('park', 'housing', 'mixed', 'civic', 'square', 'work', 'agri'):
            if not zone[k_].is_empty: paint(im, zone[k_], MKEY[k_], T); stroke(d, zone[k_], (255, 255, 255), lw, T)
        if not NOSCHOOL: paint(im, SCHOOL, MKEY['civic'], T)
        site_outline(d); out['landuse'] = im
    if 'public' in keys:                                           # public facilities
        im = base.copy(); d = ImageDraw.Draw(im); paint(im, P, (248, 247, 244), T)
        paint(im, unary_union([zone['civic'], zone['square']]), (249, 231, 233), T)
        if not NOSCHOOL: paint(im, SCHOOL, (249, 231, 233), T)
        for q in plots['square']: paint(im, q, (240, 204, 208), T)
        paint(im, new_b, (222, 222, 222), T)
        for b in BLD:
            if b['use'] == 'civic': paint(im, b['g'], ROSE, T)
        for g, col, tex in GROUND:
            if col in (PITCH, TRACK) and unary_union([zone['civic'], SCHOOL]).buffer(5).contains(g.representative_point()): paint(im, g, TRACK, T)
        cq = plots['square'][0].centroid; ring_ = Point(cq.x, cq.y).buffer(400).exterior
        dashed(d, ring_, TEAL, lw * 3, 28, 22, T)
        site_outline(d); out['public'] = im
    if 'built' in keys:                                            # built form
        im = base.copy(); d = ImageDraw.Draw(im); paint(im, P, (252, 252, 252), T); paint(im, new_b, (34, 34, 34), T); site_outline(d, (150, 150, 150)); out['built'] = im
    if 'limits' in keys:                                           # limits to building
        im = base.copy(); d = ImageDraw.Draw(im); paint(im, P, (250, 249, 246), T)
        e = json.load(open(os.path.join(ROOT, 'data/ex21/easements.json'))); EX0, EY0, EX1, EY1 = e['extent']
        ah = np.asarray(Image.open(os.path.join(ROOT, 'data/ex21/allowed_height.png')).convert('RGBA'))
        xs = dx0 + (np.arange(w) + .5) / k; ys = dy0 + dhm - (np.arange(h) + .5) / k
        ci_ = ((xs - EX0) / (EX1 - EX0) * ah.shape[1]).astype(int).clip(0, ah.shape[1] - 1); ri_ = ((EY1 - ys) / (EY1 - EY0) * ah.shape[0]).astype(int).clip(0, ah.shape[0] - 1)
        A_ = ah[ri_][:, ci_]; XX, YY = np.meshgrid(xs, ys); inP = contains_xy(P, XX, YY)
        mid = (A_[..., 3] > 0) & (A_[..., 0] == 201) & (A_[..., 1] == 139) & inP; low = (A_[..., 3] > 0) & ~((A_[..., 0] == 201) & (A_[..., 1] == 139)) & inP
        arr = np.asarray(im).copy(); arr[mid] = (246, 226, 214); arr[low] = (226, 164, 156); im = Image.fromarray(arr); d = ImageDraw.Draw(im)
        hatch(im, buffer_zone, MKEY['buffer']); paint(im, new_b, (176, 176, 176), T)
        stroke(d, EAST.exterior, ACCENT, lw * 4, T)
        dashed(d, LineString(RWY), (60, 60, 60), lw * 5, 70, 45, T)
        site_outline(d); out['limits'] = im
        print('height limit < 30 m on %.3f km2, 30-60 m on %.3f km2 (our approximation)' % (low.sum() / k / k / 1e6, mid.sum() / k / k / 1e6))
    return out

# ---------------------------------------------------------------- the sheet: A1 portrait, 300 dpi
CELLS = {'streets': ('streets + connections', [('line', (20, 20, 20), 'main streets'), ('thin', (120, 120, 120), 'local streets'), ('dots', ACCENT, 'foot + cycle links'), ('arrow', (20, 20, 20), 'Churriana’s streets carry on'), ('bigdots', NAVY, 'train line (our sketch)'), ('line', (196, 196, 196), 'main roads today'), ('thin', ACCENT, 'base that stays'), ('dash', (140, 140, 140), 'runway axis')]),
         'green': ('green network', [('sw', OLIVE_D, 'river park'), ('sw', OLIVE_M, 'green link + parks'), ('sw', OLIVE_L, 'gardens + fields')] + ([('sw', MKEY['agri'], 'farmland')] if ALT == 'farmers' else []) + [ ('hatch', MKEY['buffer'], 'buffer to the base')]),
         'landuse': ('land use', [('sw', MKEY['housing'], 'housing'), ('sw', MKEY['mixed'], 'mixed use'), ('sw', MKEY['civic'], 'public'), ('sw', MKEY['square'], 'square'), ('sw', MKEY['work'], A.get('short', {}).get('work', 'employment').lower()), ('sw', MKEY['park'], 'parks')] + ([('sw', MKEY['agri'], 'farmland')] if ALT == 'farmers' else []) + [ ('sw', MKEY['river'], 'river park'), ('hatch', MKEY['buffer'], 'buffer')]),
         'public': ('public facilities', [('sw', ROSE, 'public buildings'), ('sw', TRACK, 'sports grounds'), ('sw', (249, 231, 233), 'public land'), ('dash', TEAL, '400 m from the square')]),
         'built': ('built form', [('sw', (34, 34, 34), 'new buildings (schematic)'), ('sw', (222, 222, 219), 'existing buildings')]),
         'limits': ('limits to building', [('line', ACCENT, 'active base'), ('dash', (60, 60, 60), 'runway axis'), ('hatch', MKEY['buffer'], 'buffer'), ('sw', (226, 164, 156), 'height limit < 30 m'), ('sw', (246, 226, 214), '30–60 m')])}
if NEWNET: CELLS['streets'] = NN_CELL_STREETS
SHORT = {'housing': 'Housing', 'mixed': 'Mixed use: shops below, homes above', 'civic': 'Shared public facilities', 'square': 'Civic square',
         'work': 'Employment + municipal services', 'agri': 'Agriculture', 'park': 'Parks + green link', 'river': 'River park inside the planning area',
         'buffer': 'Buffer to the base (with the train line)', 'streets': 'Main roads + train reserve'}
SHORT.update(A.get('short', {}))
if NEWNET: SHORT['streets'] = 'Train reserve (streets for cars counted in each zone)'; SHORT['park'] = 'Parks' + ('' if NOSPINE else ' + green link')
def wrap(D_, text, font, width):
    out, cur = [], ''
    for word in text.split():
        t = (cur + ' ' + word).strip()
        if D_.textlength(t, font=font) <= width or not cur: cur = t
        else: out.append(cur); cur = word
    return out + [cur] if cur else out
def symbol(sh, D_, sym, col, lx, yy):
    """a 40 px wide key symbol whose middle line is yy"""
    w = px(40); h = px(13)
    if sym == 'sw': D_.rectangle((lx, yy - h, lx + w, yy + h), fill=col, outline=(170, 170, 170))
    elif sym == 'line': D_.line((lx, yy, lx + w, yy), fill=col, width=px(8))
    elif sym == 'thin': D_.line((lx, yy, lx + w, yy), fill=col, width=px(3))
    elif sym == 'dash': [D_.line((lx + j * px(15), yy, lx + j * px(15) + px(9), yy), fill=col, width=px(5)) for j in range(3)]
    elif sym == 'dots': [D_.ellipse((lx + j * px(14), yy - px(5), lx + j * px(14) + px(10), yy + px(5)), fill=col) for j in range(3)]
    elif sym == 'bigdots': [D_.ellipse((lx + j * px(22), yy - px(8), lx + j * px(22) + px(16), yy + px(8)), fill=col) for j in range(2)]
    elif sym == 'arrow': D_.line((lx, yy, lx + px(30), yy), fill=col, width=px(4)); D_.polygon([(lx + px(42), yy), (lx + px(26), yy - px(9)), (lx + px(26), yy + px(9))], fill=col)
    elif sym == 'hatch':
        t = Image.new('RGB', (w + 1, 2 * h + 1), (255, 255, 255)); dt = ImageDraw.Draw(t)
        for j in range(-2, 5): dt.line((j * px(10), 2 * h, j * px(10) + 2 * h, 0), fill=col, width=px(2))
        dt.rectangle((0, 0, w, 2 * h), outline=col); sh.paste(t, (int(lx), int(yy - h)))
    elif sym == 'exist':
        D_.rectangle((lx + px(1), yy - h - px(5), lx + w - px(3), yy + h - px(5)), fill=(196, 196, 193)); D_.rectangle((lx + px(4), yy - h, lx + w, yy + h), fill=EXB)
    elif sym == 'new':
        D_.rectangle((lx + px(1), yy - h - px(5), lx + w - px(3), yy + h - px(5)), fill=(150, 151, 154)); D_.rectangle((lx + px(4), yy - h, lx + w, yy + h), fill=ROOF_F, outline=INK_B, width=px(3))
    elif sym == 'green':
        D_.rectangle((lx, yy - h, lx + w, yy + h), fill=LAWN); sp = sprite(px(11), 'park', 1); sh.paste(sp, (int(lx + w / 2 - sp.width / 2), int(yy - sp.height / 2)), sp)
    elif sym == 'sport':
        D_.rectangle((lx, yy - h, lx + w // 2, yy + h), fill=PITCH); D_.rectangle((lx + w // 2, yy - h, lx + w, yy + h), fill=TRACK); D_.rectangle((lx, yy - h, lx + w, yy + h), outline=(255, 255, 255), width=px(2))
    elif sym == 'move':
        [D_.line((lx + j * px(16), yy, lx + j * px(16) + px(10), yy), fill=col, width=px(7)) for j in range(3)]
    elif sym == 'pass':
        D_.rectangle((lx, yy - h, lx + w, yy + h), fill=(233, 233, 231), outline=(60, 62, 66), width=px(2))
        for j in range(-2, 6): D_.line((lx + j * px(8), yy + h, lx + j * px(8) + 2 * h, yy - h), fill=(128, 132, 138), width=px(2))
        D_.rectangle((lx - px(2), yy - h - px(2), lx + w + px(2), yy + h + px(2)), outline=(255, 255, 255), width=px(2))
    elif sym == 'stat':
        r = px(15); D_.ellipse((lx + w / 2 - r, yy - r, lx + w / 2 + r, yy + r), fill=(153, 43, 42)); D_.text((lx + w / 2, yy - px(1)), 'S', font=F(px(19), 'B'), fill=(255, 255, 255), anchor='mm')
    elif sym == 'letter':
        r = px(15); D_.ellipse((lx + w / 2 - r, yy - r, lx + w / 2 + r, yy + r), fill=(153, 43, 42)); D_.text((lx + w / 2, yy - px(1)), 'A', font=F(px(19), 'B'), fill=(255, 255, 255), anchor='mm')
    elif sym == 'num':
        r = px(15); D_.ellipse((lx + w / 2 - r, yy - r, lx + w / 2 + r, yy + r), fill=(255, 255, 255), outline=(30, 30, 30), width=px(3)); D_.text((lx + w / 2, yy - px(1)), '1', font=F(px(19), 'b'), fill=(30, 30, 30), anchor='mm')
def sheet():
    SW, SH = px(7016), px(9933); INK_, INK2_, RULE = (30, 30, 30), (98, 98, 98), (208, 208, 208)
    sh = Image.new('RGB', (SW, SH), (255, 255, 255)); D_ = ImageDraw.Draw(sh)
    mg, gap = px(150), px(110); mx = mg; cw = SW - 2 * mg - gap - MW; cx = mx + MW + gap
    def heading(x, y, t, col=INK2_): spaced(D_, (x, y + px(18)), t, F(px(33), 'b'), col, gap=px(4), anchor='l')
    def legend(leg, lx0_, ly, width, f_):
        lx = lx0_
        for sym, col, txt in leg:
            need = px(54) + D_.textlength(txt, font=f_) + px(34)
            if lx + need > lx0_ + width + px(30) and lx > lx0_: lx = lx0_; ly += px(44)
            symbol(sh, D_, sym, col, lx, ly + px(18)); D_.text((lx + px(54), ly), txt, font=f_, fill=INK2_); lx += need
        return ly + px(44)
    # ---- title
    y = mg - px(24)
    D_.text((mx, y), A['title'], font=F(px(120), 'B'), fill=INK_)
    D_.text((mx, y + px(160)), ('Schematic masterplan on our street sketch · 1:%d' if NEWNET else 'Schematic masterplan · 1:%d') % MAP_SCALE, font=F(px(64), 'm'), fill=INK_)
    intro = A['mp_intro']
    f_ = F(px(38)); tx = mx + int(MW * 0.48)
    for i_, s_ in enumerate(wrap(D_, intro, f_, mx + MW - tx)): D_.text((tx, y + px(30) + i_ * px(54)), s_, font=f_, fill=INK2_)
    # ---- the map
    my = mg + px(290)
    sh.paste(annotate(render_map()), (mx, my)); D_.rectangle((mx, my, mx + MW - 1, my + MH - 1), outline=(150, 148, 144), width=px(3))
    # ---- key under the map: symbols | numbered places | scale + north
    yk = my + MH + px(64); f_ = F(px(35)); rowh = px(47 if NEWNET else 55)
    heading(mx, yk, 'MAP KEY')
    syms = [('exist', None, 'Existing buildings: today + planned to 2040'), ('new', None, 'New buildings (schematic footprints)'),
            ('green', None, 'Gardens, parks and trees'), ('sw', PAVE, 'Paved ground: square, promenades, pavements'), ('sw', ASPH, 'Carriageway'),
            ('sport', None, 'Sports fields + courts'), ('dash', (48, 48, 48), 'Planning area'), ('line', ACCENT, 'Air base that stays active (fence)'),
            ('bigdots', NAVY, 'Train line: our sketch (schematic, no stations fixed)'), ('line', RIVER_BLUE, 'Río Dílar'), ('thin', DITCH, 'Streams + irrigation ditches'), ('thin', (200, 200, 194), 'Field boundaries (rustic parcels)')]
    if NEWNET:                                                    # the street sketch: walks, passages, proposed stations
        syms = syms[:2] + [('pass', None, 'Open passage under a building (B)'), ('move', MOVE_C, 'Main walking route, numbered (C)')] + syms[2:4] + \
               [('sw', ASPH, 'Carriageway: streets for cars of our sketch')] + syms[5:8] + [('bigdots', NAVY, 'Train line (our sketch, schematic)'), ('stat', None, 'Station proposed in our sketch')] + syms[9:]
    for j, (sym, col, txt) in enumerate(syms):
        cy = yk + px(70) + j * rowh; symbol(sh, D_, sym, col, mx, cy + px(21)); D_.text((mx + px(62), cy), txt, font=f_, fill=INK_)
    names = {}
    for num, pt, name in NUMS: names.setdefault(num, name)
    items = sorted(names.items()); half = (len(items) + 1) // 2; nx0 = mx + px(1390); ncw = px(1240)
    heading(nx0, yk, 'NUMBERED PLACES')
    for j, (num, name) in enumerate(items):
        ax = nx0 + (j // half) * ncw; cy = yk + px(70) + (j % half) * rowh; r = px(21)
        D_.ellipse((ax, cy, ax + 2 * r, cy + 2 * r), fill=(255, 255, 255), outline=(30, 30, 30), width=px(3))
        D_.text((ax + r, cy + r - px(1)), str(num), font=F(px(24 if num > 9 else 27), 'b'), fill=(30, 30, 30), anchor='mm')
        D_.text((ax + px(60), cy), name, font=f_, fill=INK_)
    seg = 100 * K; sx = mx + MW - int(4 * seg) - px(60); sy = yk + px(140)
    heading(sx, yk, 'SCALE 1:%d · NORTH UP' % MAP_SCALE)
    for i_ in range(4): D_.rectangle((sx + i_ * seg, sy, sx + (i_ + 1) * seg, sy + px(22)), fill=(255, 255, 255) if i_ % 2 else (40, 40, 40), outline=(40, 40, 40), width=px(3))
    for v, t_ in ((0, '0'), (100, '100'), (200, '200'), (400, '400 m')): D_.text((sx + v * K, sy - px(12)), t_, font=F(px(33), 'm'), fill=INK_, anchor='mb')
    nx, ny = sx + px(46), sy + px(260)
    D_.polygon([(nx, ny - px(104)), (nx - px(38), ny + px(28)), (nx, ny), (nx + px(38), ny + px(28))], fill=(40, 40, 40))
    D_.text((nx, ny - px(118)), 'N', font=F(px(40), 'b'), fill=INK_, anchor='mb')
    for i_, s_ in enumerate(('Printed at 100 % on A1 portrait', '(594 × 841 mm). EPSG:25830.')): D_.text((sx + px(130), sy + px(150) + i_ * px(48)), s_, font=F(px(32)), fill=INK2_)
    # ---- bottom band: land-use balance | programme | the hypothesis
    yb = yk + px(70) + max(len(syms), half) * rowh + px(14 if NEWNET else 30)
    D_.line((mx, yb, mx + MW, yb), fill=RULE, width=px(3)); yb += px(42)
    cg = px(110); colw = (MW - 2 * cg) // 3
    heading(mx, yb, 'LAND-USE BALANCE · PLANNING AREA %.2f km²' % (tot / 1e6))
    bx_, by = mx, yb + px(72); bh = px(50)
    def swatch(k_, x0_, y0_, x1_, y1_):
        if k_ == 'buffer':
            t = Image.new('RGB', (int(x1_ - x0_) + 1, int(y1_ - y0_) + 1), (240, 243, 232)); dt = ImageDraw.Draw(t)
            for j in range(-t.height, t.width, px(11)): dt.line((j, t.height, j + t.height, 0), fill=MKEY['buffer'], width=px(2))
            sh.paste(t, (int(x0_), int(y0_)))
        else: D_.rectangle((x0_, y0_, x1_, y1_), fill=MKEY[k_])
    for k_, a_ in rows:
        wseg = a_ / tot * colw; swatch(k_, bx_, by, bx_ + wseg, by + bh); bx_ += wseg
    D_.rectangle((mx, by, mx + colw, by + bh), outline=(120, 116, 110), width=px(2))
    yy = by + bh + px(28); f2 = F(px(34))
    for k_, a_ in rows:
        swatch(k_, mx, yy + px(6), mx + px(42), yy + px(36)); D_.rectangle((mx, yy + px(6), mx + px(42), yy + px(36)), outline=(170, 170, 170))
        D_.text((mx + px(60), yy), SHORT[k_], font=f2, fill=INK_)
        D_.text((mx + colw - px(160), yy), '%.3f km²' % (a_ / 1e6), font=f2, fill=INK_, anchor='ra'); D_.text((mx + colw, yy), '%.1f %%' % (a_ / tot * 100), font=f2, fill=INK2_, anchor='ra'); yy += px(50)
    yy += px(8)
    for s_ in ('+ River park between the fence and the river, outside the planning area: %.2f km²' % (river_out.area / 1e6),) + \
              (() if NOSCHOOL else ('+ New school plot in Las Gabias: about %s m²' % format(round(SCHOOL.area, -2), ',.0f'),)): D_.text((mx, yy), s_, font=F(px(31)), fill=INK2_); yy += px(44)
    end1 = yy
    x2 = mx + colw + cg; heading(x2, yb, 'PROGRAMME OF THE ALTERNATIVE'); yy = yb + px(72); f3 = F(px(31))
    for key, name, desc in A['programme']:
        swatch(key, x2, yy + px(6), x2 + px(32), yy + px(34)); D_.rectangle((x2, yy + px(6), x2 + px(32), yy + px(34)), outline=(170, 170, 170))
        D_.text((x2 + px(50), yy), name, font=F(px(33), 'b'), fill=INK_); yy += px(46)
        for s_ in wrap(D_, desc, f3, colw - px(50)): D_.text((x2 + px(50), yy), s_, font=f3, fill=INK2_); yy += px(39 if NEWNET else 41)
        yy += px(8 if NEWNET else 10)
    end2 = yy
    x3 = x2 + colw + cg; heading(x3, yb, 'PLANNING HYPOTHESIS — NOT A DESIGN', ACCENT); yy = yb + px(72)
    facts = ['Built footprint (schematic): housing %s m² · mixed use %s m² · employment %s m² · public %s m².' % tuple(format(round(fp[k_], -2), ',.0f') for k_ in ('housing', 'mixed', 'work', 'civic')),
             'Flats: about %s m² of floor area → about %s homes. An ESTIMATE: footprint × floors (%s, assumed) × 0.85 ÷ 90 m² per home.' % (format(round(gfa_flats, -3), ',.0f'), format(round(homes, -2), ',.0f'), {'low': '2–3', 'mid': '4–5', 'high': '6–7'}[A['house']])]
    for t_ in facts:
        for s_ in wrap(D_, t_, F(px(31), 'm'), colw): D_.text((x3, yy), s_, font=F(px(31), 'm'), fill=INK_); yy += px(42)
        yy += px(8)
    notes = ['Footprints, floors, gardens and trees are schematic: one possible reading of the land-use diagram, for discussion.',
             'Areas are gross: local streets are counted inside each zone. Homes, schools and health uses are not cleared yet: Defence safety zones (a 300 m band in the 1981 BOE — still in force? to confirm), helicopter noise and the RD 118/2019 height limits must be checked first.',
             'Existing buildings: Catastro + OpenStreetMap contributors (ODbL), plus our projection of the plans in force to 2040 (an estimate), drawn like today’s buildings and counted as the present state. Streets, water and field parcels: OSM + Catastro.',
             'Planning boundary: our map, ±15 m. Its east side, the new base boundary, is redrawn parallel to the runway axis, %d m from it (Dec 2026): the traced line turned about its midpoint, so the planning area keeps its size. The shelters and apron that stand in the planning area today move east into the base that stays (our scheme).' % round(RWY_DIST),
             'Train line: our sketch, schematic — on the existing road outside the planning area, on a reserve inside it and in the buffer, then between the river and the base fence (about 18–21 m between the river’s centre line and the fence); ' + ('stations as proposed in our street sketch, not fixed. ' if NEWNET else 'no stations fixed yet. ') + ('River park and north-east employment: outlines drawn by us' if A['n'] == 1 else 'River park: outline drawn by us') + ' (Map Studio, Dec 2026).' + ('' if NOSCHOOL else ' School plot traced on the PNOA aerial (±3 m); ownership to check.')]
    if NEWNET: notes.insert(1, 'Streets for cars: our sketch of 6 Dec 2026, smoothed. Lanes, walks, passages and building shapes: design moves A–J (box on the map).')
    for t_ in notes:
        for s_ in wrap(D_, t_, F(px(29)), colw): D_.text((x3, yy), s_, font=F(px(29)), fill=INK2_); yy += px(37 if NEWNET else 39)
        yy += px(7 if NEWNET else 9)
    print('bands end at', end1, end2, yy, 'of', SH - mg, '(sheet px)')
    # ---- right column: one layer per diagram
    dg = diagrams(cw, LAYERS); cell = (SH - 2 * mg) / len(LAYERS)
    for i_, key in enumerate(LAYERS):
        title, leg = CELLS[key]; cy = int(mg + i_ * cell); im = dg[key]
        D_.text((cx, cy - px(20)), title, font=F(px(54), 'm'), fill=INK_); sh.paste(im, (cx, cy + px(64)))
        D_.rectangle((cx, cy + px(64), cx + im.width - 1, cy + px(64) + im.height - 1), outline=(190, 186, 180), width=px(2))
        end = legend(leg, cx, cy + px(64) + im.height + px(20), cw, F(px(30)))
    print('column: diagram', dg[LAYERS[0]].size, 'last legend ends', end, 'of', SH - mg)
    return sh, (mx, my)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    if os.environ.get('ONLY_MAP'):
        M = annotate(render_map()); M.save(os.path.join(OUT, 'mp_map_preview.jpg'), quality=90); print('map', M.size)
    else:
        sh, (mx, my) = sheet(); out = os.path.join(OUT, f'alt{A["n"]}_{ALT}_masterplan.png'); sh.save(out, dpi=(300 * SCALE, 300 * SCALE))
        json.dump({'alt': ALT, 'crs': 'EPSG:25830', 'scale': MAP_SCALE, 'map_frame': [X0, Y0, X1, Y1], 'map_px': [mx, my, MW, MH], 'sheet_px': list(sh.size),
                   'layers': LAYERS, 'buildings': len(BLD), 'footprint_m2': {k_: round(v) for k_, v in fp.items()},
                   'flats_floor_area_m2_estimate': round(gfa_flats), 'homes_estimate': int(round(homes, -2))},
                  open(out.replace('.png', '.json'), 'w'), indent=1)
        print('wrote', out, sh.size)
