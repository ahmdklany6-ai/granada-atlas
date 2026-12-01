"""Exercise 2.2 · future scenarios as 3D sections (owner, 1 Dec 2026: "3D sections that show the differences, clear and easy: if you
keep a view, draw a line and say: here is the limit, I touch nothing beyond it; other colours are fine").
One slice of the north edge (Churriana | Armilla), cut square to the base fence and drawn in oblique projection, looking ESE along
Calle Santa Lucía — the street that points at the Sierra Nevada (Veleta 112°, Mulhacén 109°; the street 111°, the fence 107°).
The same slice for every group; what may not be crossed is drawn as a coloured plane or line with its rule written on it:
  flight ceiling   RD 118/2019 easement surfaces minus the ground (data/ex22/frame.json), nothing above it;
  view plane       from eye height (1.6 m) at the street's west end towards the peaks: 5.3° above the horizontal (Mulhacén 3,479 m,
                   30.3 km; ground 662 m), 8° to each side — nothing may rise above it;
  PGOU line        Churriana PGOU 2015 (BOJA 148, 31 Jul 2015) zone MC1, art. 12.38: ground + 2 floors, top floor set back 3 m —
                   the neighbours' rule, applied to the strip (our assumption: the strip's own zoning is not read);
  street axes      the existing streets that reach the fence, continued into the base (the fabric goes on, nothing new invented).
Groups: rules | farmers | residents | municipality | developer | defence. Programmes, shapes and sizes are ours (schematic); heights =
floors x 3 m; the ground is drawn flat (it varies by about 3 m in the slice).
Usage: python3 tools/ex22_pages/section3d.py <group> <out.png>   env FONT_DIR, W (default 3840)
Not part of the site or of the tests."""
import os, sys, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon, MultiLineString
from shapely.ops import unary_union
from shapely import affinity
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import groups, _ex22

GROUP, OUT = sys.argv[1], sys.argv[2]
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
F = json.load(open(os.path.join(ROOT, 'data', 'ex22', 'frame.json'))); gd = groups.ground(F)
FD = os.environ.get('FONT_DIR', '')
_fc = {}
def fnt(w, s):
    k = (w, int(s))
    if k not in _fc: _fc[k] = ImageFont.truetype(os.path.join(FD, {'b': 'IBMPlexSans-SemiBold.ttf', 'r': 'IBMPlexSans-Regular.ttf'}[w]) if FD else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', int(s))
    return _fc[k]

# ---- colours (owner: other colours are fine)
INK = (34, 30, 30); CUT = (28, 24, 24); WHITE = (255, 255, 255)
GROUND, BASE_G, STREET = (236, 234, 230), (226, 223, 212), (252, 252, 252)
EX_ROOF, EX_FRONT, EX_SIDE = (222, 222, 222), (198, 198, 198), (178, 178, 178)
C_CEIL, C_VIEW, C_PGOU, C_LIMIT, C_AXIS = (64, 132, 200), (46, 160, 90), (236, 140, 30), (200, 30, 40), (120, 120, 120)
GC = {'farmers': (104, 132, 40), 'residents': (40, 110, 175), 'municipality': (128, 78, 168), 'developer': (226, 118, 26),
      'defence': (88, 92, 70), 'rules': (120, 120, 120)}
NAME = {'rules': 'THE RULES ON THE NORTH EDGE', 'farmers': 'FARMERS', 'residents': 'RESIDENTS', 'municipality': 'MUNICIPALITY',
        'developer': 'INVESTOR', 'defence': 'MINISTRY OF DEFENCE'}

# ---- the slice: origin on the fence, v (depth) along the fence towards ESE, u across from the town (north) to the base (south)
U, N = np.array(gd.U), np.array(gd.N)                     # U: along the fence (ESE), N: away from the base (north)
fl = gd.fence_line
O = fl.interpolate(fl.project(Point(443640, 4110812))); O = np.array([O.x, O.y])
U0, U1, V0, V1 = -185.0, 70.0, 0.0, 230.0
to_w = lambda u, v: tuple(O + U * v - N * u)
to_l = lambda x, y: (float(-np.dot(np.array([x, y]) - O, N)), float(np.dot(np.array([x, y]) - O, U)))
SLAB = Polygon([to_w(U0, V0), to_w(U1, V0), to_w(U1, V1), to_w(U0, V1)])
def L(g):
    """world geometry -> local (u, v)"""
    return affinity.affine_transform(g, [-N[0], -N[1], U[0], U[1], float(np.dot(O, N)), float(-np.dot(O, U))])

# ---- oblique projection: u to the right, depth up-right, z up
PH, KD = math.radians(38), 0.62
CA, SA = KD * math.cos(PH), KD * math.sin(PH)
W = int(os.environ.get('W', 3840)); H = W * 9 // 16
SC = W / (U1 - U0 + (V1 - V0) * CA + 40)
OX, OY = W * 0.04 - U0 * SC, H * 0.80
P = lambda u, v, z: (OX + (u + v * CA) * SC, OY - (z + v * SA) * SC)
depth = lambda u, v, z: -CA * u + v - SA * z

# ---- the ground of the slice
strip = unary_union([p for p in gd.parcels if p.contains(Point(443700, 4110820)) or p.contains(Point(443822, 4110818))])
base = gd.base
WID = {'secondary': 13, 'tertiary': 11, 'residential': 8, 'unclassified': 8, 'service': 5, 'living_street': 6, 'pedestrian': 5,
       'footway': 2.5, 'cycleway': 2.5, 'path': 2, 'steps': 2}
streets = unary_union([g.buffer(WID.get(s.get('hw'), 6) / 2, cap_style=2) for g, s in gd.streets]).intersection(SLAB)
blds = []
for g, b in gd.blds:
    gg = g.intersection(SLAB)
    if gg.is_empty or gg.area < 4: continue
    h = (b.get('lv') or 1) * 3.0
    for q in (gg.geoms if hasattr(gg, 'geoms') else [gg]):
        if q.geom_type == 'Polygon' and q.area > 4: blds.append((L(q), h))
LS = L(SLAB); Lbase = L(base.intersection(SLAB)); Lstrip = L(strip.intersection(SLAB)); Lstreets = L(streets)
santa = unary_union([g for g, s in gd.streets if s.get('nm') == 'Calle Santa Lucía'])
avp = unary_union([g for g, s in gd.streets if s.get('nm') == 'Avenida de Poniente' and s.get('hw') == 'secondary'])
ceil = lambda u, v: _ex22.allowed_at(F, *to_w(u, v))

# where Calle Santa Lucía crosses the cut (the eye) — the street's u at v = 0
qq = LineString([to_w(U0, 1), to_w(U1, 1)]).intersection(santa)
qq = qq if qq.geom_type == 'Point' else (min(qq.geoms, key=lambda p: p.x) if not qq.is_empty else Point(to_w(-30, 1)))
EYE_U = to_l(qq.x, qq.y)[0]
TAN = math.tan(math.radians(5.3)); HALF = math.radians(8)
def view_z(u, v): return 1.6 + max(0.0, v) * TAN          # the view plane's height above the ground at depth v
AXES = []
for g_, s_ in gd.streets:
    if s_.get('hw') in ('footway', 'cycleway', 'path', 'steps', 'service') or g_.length < 30: continue
    gl = L(g_)
    c = list(gl.coords); a, b = np.array(c[-2]), np.array(c[-1])
    for a, b in ((np.array(c[-2]), np.array(c[-1])), (np.array(c[1]), np.array(c[0]))):
        if 8 <= b[1] <= V1 - 8 and -95 <= b[0] <= 4:              # the street ends between the avenue and the fence, inside the slice
            dvec = (b - a) / (np.linalg.norm(b - a) or 1)
            if dvec[0] > 0.5:                                      # it heads south, towards the base
                ax = LineString([tuple(b), tuple(b + dvec * 400)]).intersection(LS.buffer(-1))
                if not ax.is_empty and ax.length > 10: AXES.append(ax)


# ---- the groups' proposals (local u, v): volumes, flat areas, lines, trees, limits
def proposals(g):
    vols, flats, lines, trees, limits, nums = [], [], [], [], [], []
    col = GC[g]
    lt = lambda c, a: tuple(int(255 - (255 - x) * a) for x in c)
    if g == 'farmers':
        fields = Lstrip.buffer(-3)
        flats.append((fields, lt(col, 0.35), 'rows'))
        inbase = Lbase.intersection(box(0, 0, U1, V1)).buffer(-8)
        flats.append((inbase, lt(col, 0.22), 'rows_dash'))
        hall = box(EYE_U - 52, 40, EYE_U - 30, 70).intersection(Lstrip.buffer(-4)); vols.append((hall, 0, 6, col, False))
        mk = box(EYE_U - 58, 150, EYE_U - 44, 200).intersection(Lstrip.buffer(-2)); vols.append((mk, 0, 5, lt(col, 0.6), False))
        lines.append((LineString([(EYE_U + 9, 0), (EYE_U + 9, V1)]), (60, 130, 200), 6, False, 0.2))   # the acequia along the street
        limits.append(('line', LineString([(EYE_U - 7, 0), (EYE_U - 7, V1)]), 'FARMLAND LIMIT — no building between the avenue and the street'))
        nums = [f'fields kept on the strip: {fields.area / 1e4:.1f} ha', f'base land back to farming (phase 2, dashed): {inbase.area / 1e4:.1f} ha in this slice',
                'farm hall 1 floor · covered market 1 floor', 'the acequia along Calle Santa Lucía reopened']
    if g == 'residents':
        R = groups.residents(F, gd)
        flats.append((L(R.park.intersection(SLAB)).buffer(-2), lt(col, 0.18), None))
        flats.append((L(R.allot.intersection(SLAB)), lt(col, 0.45), 'rows'))
        flats.append((L(R.prom.intersection(SLAB)), lt(col, 0.4), None))
        vols.append((L(R.hall.intersection(SLAB)), 0, 6, col, False))
        for x, y in R.trees[::2] + R.row:
            if SLAB.contains(Point(x, y)): trees.append(to_l(x, y))
        limits.append(('view', None, 'PROTECTED VIEW TO SIERRA NEVADA — nothing above this plane'))
        nums = [f'public park on the strip: {R.P["park_m2"] / 1e4:.1f} ha', f'allotments: {R.P["allot_n"]} plots', 'community hall 2 floors',
                'promenade along the fence', 'the base stays']
    if g == 'municipality':
        school = box(EYE_U - 46, 150, EYE_U - 14, 215).intersection(Lstrip.buffer(-4))
        vols.append((school, 0, min(9.0, view_z(0, 150) - 0.5), col, False))
        sq = box(EYE_U - 60, 215, EYE_U - 12, 250).intersection(Lstrip); flats.append((sq, lt(col, 0.3), None))
        for v0 in (40, 84):
            blk = box(EYE_U - 40, v0, EYE_U - 14, v0 + 36).intersection(Lstrip.buffer(-4))
            vols.append((blk, 0, min(9.0, math.floor((view_z(0, v0) - 0.6) / 3) * 3), lt(col, 0.7), False))
        for ax in AXES: lines.append((ax, col, 5, True, 0.1))
        limits.append(('view', None, 'PROTECTED VIEW TO SIERRA NEVADA — nothing above this plane'))
        limits.append(('pgou', None, 'PGOU MC1: ground + 2 floors'))
        nums = ['school / health centre 2–3 floors, under the view plane', 'civic square at the metro stop', 'homes in the neighbours\' MC1 form, stepped under the view',
                'existing street axes continued into the base (dashed)']
    if g == 'developer':
        D = groups.developer(F, gd)
        for b in D.B:
            gg = b.g.intersection(SLAB)
            if gg.is_empty: continue
            vols.append((L(gg), 0, b.floors * 3.0, col, False))
        for r in D.grid2c:
            gg = r.intersection(SLAB)
            if not gg.is_empty and gg.area > 100: vols.append((L(gg), 0, 15.0, lt(col, 0.35), True))
        limits.append(('ceil', None, 'FLIGHT CEILING — blocks built up to 1 m under it'))
        limits.append(('view', None, 'PROTECTED VIEW TO SIERRA NEVADA — nothing above this plane (red X = a block rises through it)'))
        nums = [f'housing blocks: {D.P["blocks"]}, {D.P["fl_min"]}–{D.P["fl_max"]} floors', f'≈ {D.P["dw1"]:.0f} homes (estimate: 100 m² each)',
                'phase 2 on the base (dashed): only if the base leaves']
    if g == 'defence':
        M = groups.defence(F, gd)
        flats.append((Lstrip.buffer(-2), lt(col, 0.18), 'meadow'))
        flats.append((L(M.clear.intersection(SLAB)), lt(col, 0.45), None))
        flats.append((L(M.road.intersection(SLAB)), lt(col, 0.7), None))
        ifn = M.inner_fence.intersection(SLAB)
        for seg in (ifn.geoms if hasattr(ifn, 'geoms') else [ifn]):
            if seg.length > 2: lines.append((L(seg), col, 4, False, 2.5))
        for x, y in M.masts:
            if SLAB.contains(Point(x, y)): lines.append((LineString([to_l(x, y), to_l(x, y)]), col, 0, False, 'mast'))
        limits.append(('band', None, 'SECURITY BAND — nothing within 11 m of the fence'))
        limits.append(('ceil', None, 'FLIGHT CEILING — nothing above'))
        nums = ['the base stays closed', 'strip outside the fence: open meadow, no buildings', 'inner fence 6 m in, patrol road, masts every ~60 m']
    if g == 'rules':
        limits += [('ceil', None, 'FLIGHT CEILING (RD 118/2019) — nothing above'), ('view', None, 'PROTECTED VIEW TO SIERRA NEVADA — nothing above this plane'),
                   ('pgou', None, 'PGOU MC1 (Churriana 2015): ground + 2 floors, top floor 3 m back')]
        for ax in AXES: lines.append((ax, C_AXIS, 4, True, 0.1))
        nums = ['the same rules hold for every group:', '1  flight ceiling · 2  view to Sierra Nevada', '3  PGOU height of the neighbours · 4  street axes go on']
    return vols, flats, lines, trees, limits, nums


vols, flats, plines, trees, limits, nums = proposals(GROUP)

# ---- drawing
im = Image.new('RGB', (W, H), WHITE); d = ImageDraw.Draw(im, 'RGBA')
lw = lambda px: max(1, int(round(px * W / 3840)))
def poly2(g, z=0.0):
    out = []
    for q in (g.geoms if hasattr(g, 'geoms') else [g]):
        if q.geom_type == 'Polygon' and not q.is_empty: out.append([P(x, y, z) for x, y in q.exterior.coords])
    return out
# the ground and the cut band under it
for pts in poly2(LS): d.polygon(pts, fill=GROUND)
DB = 5.0
d.polygon([P(U0, 0, 0), P(U1, 0, 0), P(U1, 0, -DB), P(U0, 0, -DB)], fill=CUT)
d.polygon([P(U1, 0, 0), P(U1, V1, 0), P(U1, V1, -DB), P(U1, 0, -DB)], fill=(150, 146, 140))
for pts in poly2(Lbase): d.polygon(pts, fill=BASE_G)
for pts in poly2(Lstreets): d.polygon(pts, fill=STREET, outline=(205, 205, 205))
for g, fc, pat in flats:
    for q in (g.geoms if hasattr(g, 'geoms') else [g]):
        if q.geom_type != 'Polygon' or q.is_empty: continue
        d.polygon([P(x, y, 0) for x, y in q.exterior.coords], fill=fc + (255,))
        if pat in ('rows', 'rows_dash', 'meadow'):
            minx, miny, maxx, maxy = q.bounds; step = 4 if pat != 'meadow' else 7
            for uu in np.arange(minx, maxx, step):
                s_ = LineString([(uu, miny), (uu, maxy)]).intersection(q)
                for t in (s_.geoms if hasattr(s_, 'geoms') else [s_]):
                    if t.length < 1: continue
                    a, b = t.coords[0], t.coords[-1]
                    d.line([P(a[0], a[1], 0), P(b[0], b[1], 0)], fill=tuple(max(0, c - 60) for c in fc) + (150,), width=lw(1.6))
# fence (posts and top wire, 2.5 m)
fz = 2.5
fen = L(fl.intersection(SLAB))
for seg in (fen.geoms if hasattr(fen, 'geoms') else [fen]):
    if seg.length < 1: continue
    pts = [seg.interpolate(t) for t in np.arange(0, seg.length, 3)]
    d.line([P(p.x, p.y, fz) for p in pts], fill=INK, width=lw(3))
    for p in pts[::2]: d.line([P(p.x, p.y, 0), P(p.x, p.y, fz)], fill=INK, width=lw(2))

# solids: existing buildings and the group's volumes, painted far to near
faces = []
def add_solid(g, z0, z1, kind, color=None, dashed=False):
    for q in (g.geoms if hasattr(g, 'geoms') else [g]):
        if q.geom_type != 'Polygon' or q.area < 2: continue
        q = q.simplify(0.3)
        ring = list(q.exterior.coords)
        if Polygon(ring).exterior.is_ccw: ring = ring[::-1]           # clockwise (u, v right-handed): outward normal = (-dy, dx)
        cen = q.centroid
        for a, b in zip(ring, ring[1:]):
            dx, dy = b[0] - a[0], b[1] - a[1]; ln = math.hypot(dx, dy)
            if ln < 0.05: continue
            nu, nv = -dy / ln, dx / ln
            if -CA * nu + nv >= 0: continue                           # faces away
            cut = abs(a[1]) < 0.3 and abs(b[1]) < 0.3
            mu, mv = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            faces.append((depth(mu, mv, (z0 + z1) / 2), 'wall', [P(a[0], a[1], z0), P(b[0], b[1], z0), P(b[0], b[1], z1), P(a[0], a[1], z1)], kind, color, dashed, cut, nv < -0.5))
        faces.append((depth(cen.x, cen.y, z1) - 0.01, 'roof', [P(x, y, z1) for x, y in ring], kind, color, dashed, False, False))
for g, h in blds: add_solid(g, 0, h, 'ex')
for g, z0, z1, c, dsh in vols: add_solid(g, z0, z1, 'new', c, dsh)
for _, typ, pts, kind, c, dsh, cut, front in sorted(faces, key=lambda f: -f[0]):
    if kind == 'ex':
        fc = CUT if cut else (EX_ROOF if typ == 'roof' else EX_FRONT if front else EX_SIDE); oc = (110, 110, 110)
    else:
        base_c = c
        sh = 1.0 if typ == 'roof' else 0.84 if front else 0.7
        fc = tuple(int(x * sh) for x in base_c) if not cut else tuple(int(x * 0.55) for x in base_c)
        oc = tuple(int(x * 0.45) for x in base_c)
    if dsh: d.polygon(pts, fill=fc + (70,)); d.line(pts + [pts[0]], fill=oc + (200,), width=lw(1.5))
    else: d.polygon(pts, fill=fc + (255,), outline=oc + (255,), width=lw(1.4))

# trees
for u, v in sorted(trees, key=lambda t: -depth(t[0], t[1], 0)):
    x0, y0 = P(u, v, 0); x1, y1 = P(u, v, 5); r = 3.2 * SC
    d.line([(x0, y0), (x1, y1)], fill=(90, 70, 50), width=lw(3))
    d.ellipse([x1 - r, y1 - r * 1.1, x1 + r, y1 + r * 0.9], fill=(96, 150, 70, 235), outline=(60, 100, 45), width=lw(1.5))

# group lines (acequia, street axes, inner fence, masts)
for ln_, c, w_, dsh, z in plines:
    if z == 'mast':
        u, v = ln_.coords[0]; d.line([P(u, v, 0), P(u, v, 9)], fill=c, width=lw(4)); d.ellipse([P(u, v, 9)[0] - lw(7), P(u, v, 9)[1] - lw(7), P(u, v, 9)[0] + lw(7), P(u, v, 9)[1] + lw(7)], fill=c); continue
    pts = [P(x, y, z) for x, y in ln_.coords]
    if dsh:
        for i in range(0, 1000):
            t0, t1 = i * 10, i * 10 + 6
            if t0 > ln_.length: break
            a, b = ln_.interpolate(t0), ln_.interpolate(min(t1, ln_.length)); d.line([P(a.x, a.y, z), P(b.x, b.y, z)], fill=c, width=lw(w_))
    else: d.line(pts, fill=c, width=lw(w_))

# ---- the rules as planes and lines, each with its text
labels = []
def label(xy, text, col, anchor_dx=0, anchor_dy=-120):
    labels.append((xy, text, col, anchor_dx, anchor_dy))
kinds = {k for k, _, _ in limits}
if 'ceil' in kinds:
    CMAX = 28.0                                   # the ceiling drawn where it binds (over the town it rises far above any roof)
    us = np.arange(U0, U1 + 0.1, 7.0); vs = np.arange(V0, V1 + 0.1, 23)
    Z = np.array([[ceil(u, v) for u in us] for v in vs])
    for j in range(len(vs) - 1):
        for i in range(len(us) - 1):
            q = [Z[j, i], Z[j, i + 1], Z[j + 1, i + 1], Z[j + 1, i]]
            if not all(np.isfinite(q)) or max(q) > CMAX: continue
            d.polygon([P(us[i], vs[j], q[0]), P(us[i + 1], vs[j], q[1]), P(us[i + 1], vs[j + 1], q[2]), P(us[i], vs[j + 1], q[3])], fill=C_CEIL + (13,))
    for j in range(len(vs)):
        pts = [P(u, vs[j], z) for u, z in zip(us, Z[j]) if np.isfinite(z) and z <= CMAX]
        if len(pts) > 1: d.line(pts, fill=C_CEIL + (70 if j else 255,), width=lw(5 if j == 0 else 1.2))
    for i in range(0, len(us), 3):
        pts = [P(us[i], v, Z[j, i]) for j, v in enumerate(vs) if np.isfinite(Z[j, i]) and Z[j, i] <= CMAX]
        if len(pts) > 1: d.line(pts, fill=C_CEIL + (60,), width=lw(1.2))
    t = [k for k in limits if k[0] == 'ceil'][0][2]
    iu = min(range(len(us)), key=lambda i: abs(us[i] - (EYE_U - 30))); label(P(us[iu], 0, Z[0, iu]), t + f'  ({np.nanmin(Z[0]):.0f}–{min(CMAX, np.nanmax(Z[0])):.0f} m here)', C_CEIL, -60, -210)
if 'view' in kinds:
    corners = [(EYE_U - V1 * math.tan(HALF), V1), (EYE_U + V1 * math.tan(HALF), V1)]
    tri = [P(EYE_U, 0, 1.6), P(corners[0][0], V1, view_z(0, V1)), P(corners[1][0], V1, view_z(0, V1))]
    d.polygon(tri, fill=C_VIEW + (60,), outline=C_VIEW + (255,), width=lw(3))
    d.line([P(EYE_U, 0, 1.6), P(EYE_U, V1, view_z(0, V1))], fill=C_VIEW + (255,), width=lw(6))
    ex, ey = P(EYE_U, 0, 1.6); r = lw(16); d.ellipse([ex - r, ey - r, ex + r, ey + r], fill=C_VIEW, outline=WHITE, width=lw(4))
    d.line([(ex, ey + r), (ex, ey + r + lw(60))], fill=C_VIEW, width=lw(6))
    tx, ty = P(EYE_U, V1, view_z(0, V1))
    d.polygon([(tx + lw(10), ty - lw(4)), (tx + lw(52), ty - lw(26)), (tx + lw(44), ty + lw(10))], fill=C_VIEW)
    d.text((tx + lw(60), ty - lw(26)), '→ Sierra Nevada: Veleta 25 km, Mulhacén 30 km', font=fnt('b', lw(30)), fill=C_VIEW, anchor='ls', stroke_width=lw(6), stroke_fill=WHITE)
    t = [k for k in limits if k[0] == 'view'][0][2]
    label(P(EYE_U, V1 * 0.55, view_z(0, V1 * 0.55)), t, C_VIEW, -40, -230)
    d.text((ex - lw(26), ey + lw(96)), 'eye 1.6 m · Calle Santa Lucía', font=fnt('r', lw(24)), fill=C_VIEW, anchor='ls', stroke_width=lw(5), stroke_fill=WHITE)
    # where volumes rise above the view plane: a mark
    for g, z0, z1, c, dsh in vols:
        if dsh: continue
        for q in (g.geoms if hasattr(g, 'geoms') else [g]):
            if q.is_empty: continue
            hit = False
            for x, y in list(q.exterior.coords):
                dv = y; du = x - EYE_U
                if dv > 0 and abs(du) <= dv * math.tan(HALF) + 1 and z1 > view_z(0, dv): hit = True; break
            if hit:
                cx, cy = P(q.centroid.x, q.centroid.y, z1 + 3); r = lw(18)
                d.line([(cx - r, cy - r), (cx + r, cy + r)], fill=C_LIMIT, width=lw(7)); d.line([(cx - r, cy + r), (cx + r, cy - r)], fill=C_LIMIT, width=lw(7))
if 'pgou' in kinds:
    su = [x for x in np.arange(U0, U1, 1.0) if Lstrip.contains(Point(x, 1.5))]
    if su:
        a, b = min(su), max(su)
        d.line([P(a, 0, 9.5), P(b, 0, 9.5)], fill=C_PGOU, width=lw(6))
        d.line([P(a + 3, 0, 9.5), P(a + 3, 0, 12.5), P(b - 3, 0, 12.5), P(b - 3, 0, 9.5)], fill=C_PGOU, width=lw(3))
        t = [k for k in limits if k[0] == 'pgou'][0][2]; label(P((a + b) / 2, 0, 12.5), t, C_PGOU, -260, 260)
if 'band' in kinds:
    bandL = L(base.difference(base.buffer(-11)).intersection(SLAB))
    for pts in poly2(bandL, 0.05): d.polygon(pts, fill=C_LIMIT + (40,), outline=C_LIMIT + (255,), width=lw(4))
    t = [k for k in limits if k[0] == 'band'][0][2]; cb = bandL.representative_point(); label(P(cb.x, cb.y, 0), t, C_LIMIT, 140, 200)
for k, g, t in limits:
    if k == 'line':
        a, b = g.coords[0], g.coords[-1]
        for z in (0,):
            d.line([P(a[0], a[1], z), P(b[0], b[1], z)], fill=C_LIMIT, width=lw(8))
        wall = [P(a[0], a[1], 0), P(b[0], b[1], 0), P(b[0], b[1], 14), P(a[0], a[1], 14)]
        d.polygon(wall, fill=C_LIMIT + (36,), outline=C_LIMIT + (255,), width=lw(3))
        label(P(a[0], 60, 14), t, C_LIMIT, -220, -170)

# labels with leader lines
for (x, y), t, c, ddx, ddy in labels:
    tx, ty = x + lw(ddx), y + lw(ddy)
    d.line([(x, y), (tx, ty)], fill=c, width=lw(3)); r = lw(8); d.ellipse([x - r, y - r, x + r, y + r], fill=c)
    f = fnt('b', lw(31)); tw = d.textlength(t, font=f)
    d.rectangle([tx - lw(14), ty - lw(30), tx + tw + lw(14), ty + lw(16)], fill=WHITE, outline=c, width=lw(3))
    d.text((tx, ty), t, font=f, fill=c, anchor='ls')

# ---- title, programme, key
gc = GC[GROUP]
d.text((lw(70), lw(110)), NAME[GROUP], font=fnt('b', lw(78)), fill=gc if GROUP != 'rules' else INK, anchor='ls')
d.text((lw(72), lw(162)), 'North edge of the Armilla air base · Churriana de la Vega | Armilla · 3D section looking ESE along Calle Santa Lucía',
       font=fnt('r', lw(30)), fill=(90, 90, 90), anchor='ls')
y = lw(110)
for t in nums:
    d.text((W - lw(70), y), t, font=fnt('b' if t == nums[0] else 'r', lw(32)), fill=INK, anchor='rs'); y += lw(46)
key = [('box', EX_FRONT, 'existing buildings (Catastro, floors x 3 m)'), ('box', CUT, 'cut'), ('box', BASE_G, 'air base (inside the fence)')]
if GROUP not in ('rules',): key.append(('box', gc, NAME[GROUP].lower() + ' — proposal (schematic, ours)'))
key += [('line', C_CEIL, 'flight ceiling'), ('line', C_VIEW, 'protected view plane'), ('line', C_LIMIT, 'limit — nothing beyond')]
x0, y = lw(70), lw(250)
for kind, c, t in key:
    if kind == 'box': d.rectangle([x0, y - lw(26), x0 + lw(40), y + lw(4)], fill=c, outline=(120, 120, 120))
    else: d.line([(x0, y - lw(11)), (x0 + lw(40), y - lw(11))], fill=c, width=lw(7))
    d.text((x0 + lw(56), y), t, font=fnt('r', lw(27)), fill=INK, anchor='ls'); y += lw(44)
d.text((W - lw(70), H - lw(40)), 'Heights = floors x 3 m (estimate); ground drawn flat; proposals schematic. Ceiling: RD 118/2019 surfaces (frame.json). View: Mulhacén 3,479 m, 30.3 km, 5.3°. PGOU: Churriana 2015 art. 12.38.',
       font=fnt('r', lw(21)), fill=(110, 110, 110), anchor='rs')
im.save(OUT, optimize=True); print('written', OUT)
