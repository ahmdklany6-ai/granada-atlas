"""Exercise 2.2 · the scenarios as 3D plans and 3D sections in the graphic language of planning offices such as Sasaki (owner,
1 Dec 2026: "do everything as 3D plans and 3D sections, use their design and graphic language" — with the studio colours: red and
its shades, grey, black). Not a copy of any drawing: their manner — a bird's-eye axonometric on pale paper, the context as white
blocks with soft shadows, the proposal in one strong colour, thick arrows with their name along them, black tag boxes with white
capitals and thin leaders, uses written on the cut of a section — drawn from our own data.
Modes:
  plan     the north edge (data/ex22/frame.json, 710 x 570 m) seen from the south-west, 38° down;
  section  the slice square to the fence cut at A–A (scen_location.py), seen along the cut towards the ESE, 24° down: the cut in
           front with the ground and the uses on each cut building.
Groups: today | farmers | residents | municipality | developer | defence. Programmes, shapes, sizes and positions are ours
(schematic); heights = floors x 3 m; ground flat; the rules as on the other sheets (RD 118/2019 ceiling, view to the Sierra Nevada
at 5.3°, Churriana PGOU 2015 MC1 next door).
Usage: python3 tools/ex22_pages/sasaki_axon.py <plan|section> <group> <out.png>   env FONT_DIR
Not part of the site or of the tests."""
import os, sys, json, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union
from shapely import affinity
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import groups, _ex22

MODE, GROUP, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
F = json.load(open(os.path.join(ROOT, 'data', 'ex22', 'frame.json'))); gd = groups.ground(F)
FD = os.environ.get('FONT_DIR', ''); _fc = {}
def fnt(w, s):
    k = (w, int(s))
    if k not in _fc: _fc[k] = ImageFont.truetype(os.path.join(FD, {'b': 'IBMPlexSans-SemiBold.ttf', 'r': 'IBMPlexSans-Regular.ttf'}[w]) if FD else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', int(s))
    return _fc[k]
# ---- the studio palette (js/palette.js, analysis group)
RED, RDK, ROSE, RTINT, BLUSH = (153, 43, 42), (106, 32, 29), (190, 119, 119), (220, 183, 183), (241, 225, 225)
INK, DARK, G1, G2, G3, G4, G5, WHITE = (26, 26, 26), (41, 16, 12), (241, 241, 241), (226, 226, 226), (205, 205, 205), (180, 180, 180), (140, 140, 140), (255, 255, 255)
PAPER = (246, 244, 242)
rng = random.Random(5)
NAME = {'today': 'TODAY', 'farmers': 'FARMERS', 'residents': 'RESIDENTS', 'municipality': 'MUNICIPALITY', 'developer': 'INVESTOR', 'defence': 'MINISTRY OF DEFENCE'}

# ---- the local frame shared with section3d.py / section_persp.py
U, N = np.array(gd.U), np.array(gd.N); fl = gd.fence_line
O = fl.interpolate(fl.project(Point(443640, 4110812))); O = np.array([O.x, O.y])
to_w = lambda u, v: tuple(O + U * v - N * u)
Lw = lambda g: affinity.affine_transform(g, [-N[1] * 0 - U[1] * 0 + 0 if False else 0, 0, 0, 0, 0, 0]) if False else g
def W_(g):
    """local (u, v) geometry -> world"""
    return affinity.affine_transform(g, [-N[0], U[0], -N[1], U[1], O[0], O[1]])
strip = unary_union([p for p in gd.parcels if p.contains(Point(443700, 4110820)) or p.contains(Point(443822, 4110818))])
santa = unary_union([g for g, s in gd.streets if s.get('nm') == 'Calle Santa Lucía'])
EYE_U = -7.5
TAN5 = math.tan(math.radians(5.3))

# ---- each group's scene in world coordinates
def scene(g):
    S = dict(solids=[], areas=[], lines=[], arrows=[], trees=[], tags=[], limits=[], notes=[])
    add_s = lambda poly, z1, label=None, kind='new', z0=0.0: S['solids'].append((poly, z0, z1, kind, label))
    lstrip = affinity.affine_transform(strip, [-N[0], -N[1], U[0], U[1], float(np.dot(O, N)), float(-np.dot(O, U))])
    if g == 'farmers':
        S['areas'].append((strip.buffer(-2), 'fields', 'FIELDS ON THE STRIP'))
        S['areas'].append((gd.base.intersection(gd.FR).buffer(-14), 'fields_ghost', 'PHASE 2: BASE LAND BACK TO FARMING'))
        add_s(W_(box(EYE_U - 46, 34, EYE_U - 24, 72).intersection(lstrip.buffer(-4))), 6.0, 'FARM HALL · 1 FLOOR')
        add_s(W_(box(EYE_U - 60, 150, EYE_U - 46, 200).intersection(lstrip.buffer(-2))), 5.0, 'COVERED MARKET')
        S['lines'].append((W_(LineString([(EYE_U + 7, -20), (EYE_U + 7, 320)])), 'channel', 'NEW IRRIGATION CHANNEL'))
        S['limits'].append((W_(LineString([(EYE_U - 5, 0), (EYE_U - 5, 230)])), 'FARMLAND LIMIT — NO BUILDING ON THE STRIP'))
        S['arrows'].append((W_(LineString([(-40, 120), (60, 150), (140, 260)])), 'THE VEGA COMES BACK'))
        S['notes'] = ['The strip stays farmland; the base land returns to the Vega if the base leaves.', 'A farm hall and a covered market, one floor each; a new irrigation channel along Calle Santa Lucía.']
    if g == 'residents':
        R = groups.residents(F, gd)
        S['areas'] += [(R.park, 'park', 'PUBLIC PARK'), (R.allot, 'allot', 'ALLOTMENTS'), (R.prom, 'path', 'PROMENADE ALONG THE FENCE'), (R.play, 'square', 'PLAYGROUND')]
        add_s(R.hall, 6.0, 'COMMUNITY HALL · 2 FLOORS')
        S['trees'] += [(x, y, 3.0) for x, y in R.trees + R.row]
        S['arrows'].append((LineString([to_w(-30, -30), to_w(-45, 120), to_w(-60, 260)]), 'GREEN LINK CHURRIANA – ARMILLA'))
        S['notes'] = ['The strip becomes the neighbours\' park: allotments, meadow, orchard, a hall and a playground.', 'A promenade with trees along the fence; the base stays.']
    if g == 'municipality':
        add_s(W_(box(EYE_U - 46, 150, EYE_U - 14, 215).intersection(lstrip.buffer(-4))), 9.0, 'SCHOOL / HEALTH CENTRE')
        S['areas'].append((W_(box(EYE_U - 60, 215, EYE_U - 12, 250).intersection(lstrip)), 'square', 'CIVIC SQUARE AT THE METRO'))
        for v0 in (34, 84):
            h = 9.0 if v0 < 60 else min(9.0, math.floor((1.6 + (v0 - 40) * TAN5 - 0.6) / 3) * 3)
            add_s(W_(box(EYE_U - 40, v0, EYE_U - 14, v0 + 36).intersection(lstrip.buffer(-4))), max(3.0, h), 'HOMES · PGOU MC1 FORM')
        for k, u_ in enumerate((EYE_U + 40, EYE_U + 95)):
            S['arrows'].append((W_(LineString([(u_ - 60, 120), (u_, 140), (u_ + 90, 170)])), 'THE TOWN\'S STREETS GO ON' if k == 0 else ''))
        S['notes'] = ['A school or health centre and homes in the neighbours\' form, stepped under the view to the Sierra Nevada.', 'A civic square at the metro stop; the town\'s streets continued into the base.']
    if g == 'developer':
        D = groups.developer(F, gd)
        for b in D.B: add_s(b.g, b.floors * 3.0, f'HOMES · {b.floors} FLOORS' + (' · SHOPS BELOW' if b.shop else ''))
        for r in D.grid2c: S['solids'].append((r, 0.0, 15.0, 'ghost', 'PHASE 2 IF THE BASE LEAVES'))
        S['areas'] += [(D.sq, 'square', 'STATION SQUARE'), (D.court, 'park', 'PRIVATE GARDEN COURT')]
        S['notes'] = [f'{len(D.B)} housing blocks, {D.P["fl_min"]}–{D.P["fl_max"]} floors, as high as the flight ceiling allows: ≈ {D.P["dw1"]:.0f} homes (estimate).',
                      'Shops on Avenida de Poniente; phase 2 on the base only if the base leaves and the easements are lifted.']
    if g == 'defence':
        M = groups.defence(F, gd)
        S['areas'] += [(strip.buffer(-2), 'meadow', 'OPEN MEADOW — NO GATHERINGS'), (M.clear, 'band', 'CLEAR ZONE 6 M'), (M.road, 'road', 'PATROL ROAD')]
        S['lines'].append((M.inner_fence, 'fence', 'INNER FENCE'))
        S['trees'] += [(x, y, -1) for x, y in M.masts]
        S['limits'].append((gd.fence_line.intersection(gd.FR), 'SECURITY BAND — NOTHING WITHIN 11 M OF THE FENCE'))
        S['notes'] = ['The base stays closed and the 2019 easements stay.', 'Outside the fence the strip stays an open meadow; inside, a clear zone, an inner fence, a patrol road and masts.']
    if g == 'today':
        S['areas'].append((strip, 'empty', 'THE EMPTY STRIP · 1.7 HA'))
        S['notes'] = ['Between Avenida de Poniente (metro extension) and Calle Santa Lucía: two empty parcels, 16,736 m².', '2,298 homes within 400 m; the flight ceiling over the strip is 13–17 m above the ground.']
    return S


SC = scene(GROUP)

# ---- the camera
SS = 2                                                           # supersampling
W, H = 3840, 2160
if MODE == 'plan':
    PHI, TH = math.radians(-28), math.radians(38)                 # look towards NNW? no: see below
    PHI = math.radians(20); TH = math.radians(40)
    fx0, fy0, fx1, fy1 = F['frame']; REGION = box(fx0, fy0 + 240, fx1, fy1 - 60)     # the strip, the town and the first 300 m of the base
else:
    PHI = math.radians(107.1 - 90 + 90); TH = math.radians(24)     # looking ESE along the slice
    PHI = math.radians(107.1 - 8); TH = math.radians(9)              # nearly level, a little to the side: the cut faces us
    lslab = box(-140, 40, 55, 125)
    REGION = W_(lslab)
cphi, sphi, cth, sth = math.cos(PHI), math.sin(PHI), math.cos(TH), math.sin(TH)
def rot(x, y):
    # camera looks towards azimuth PHI (clockwise from north): rotate so that direction is +y'
    return x * cphi - y * sphi, x * sphi + y * cphi
CXY = REGION.centroid; cx0, cy0 = CXY.x, CXY.y
def proj_raw(x, y, z):
    xr, yr = rot(x - cx0, y - cy0); return xr, -(yr * sth + z * cth)
pts = [proj_raw(x, y, 0) for x, y in REGION.exterior.coords] + [proj_raw(x, y, 30 if MODE == 'plan' else 24) for x, y in REGION.exterior.coords]
xs, ys = [p[0] for p in pts], [p[1] for p in pts]
TOP, BOT = 520, 150
S_ = min((W * 0.94) / (max(xs) - min(xs)), (H - TOP - BOT) / (max(ys) - min(ys)))
OX = (W - (max(xs) - min(xs)) * S_) / 2 - min(xs) * S_; OY = TOP + ((H - TOP - BOT) - (max(ys) - min(ys)) * S_) / 2 - min(ys) * S_
def P(x, y, z, k=SS):
    a, b = proj_raw(x, y, z); return ((a * S_ + OX) * k, (b * S_ + OY) * k)
def depth(x, y, z):
    xr, yr = rot(x - cx0, y - cy0); return yr * cth - z * sth
VIEWV = np.array([0.0, -cth, sth])                                # towards the camera in (x', y', z)

# ---- canvas (supersampled)
big = Image.new('RGB', (W * SS, H * SS), PAPER); d = ImageDraw.Draw(big, 'RGBA')
REG = REGION.buffer(0)
def clip(g): return g.intersection(REG)
def gpoly(g, fill, outline=None, w=0, z=0.0):
    for q in (g.geoms if hasattr(g, 'geoms') else [g]):
        if q.geom_type == 'Polygon' and not q.is_empty and q.area > 0.3:
            d.polygon([P(x, y, z) for x, y in q.exterior.coords], fill=fill, outline=outline, width=w)
            for h in q.interiors: d.polygon([P(x, y, z) for x, y in h.coords], fill=PAPER)
# ground: the frame, the base, streets
gpoly(REG, WHITE)
gpoly(clip(gd.base), G1)
WID = {'secondary': 13, 'tertiary': 11, 'residential': 8, 'unclassified': 8, 'service': 5, 'living_street': 6, 'pedestrian': 5, 'footway': 2.5, 'cycleway': 2.5, 'path': 2, 'steps': 2}
streets = clip(unary_union([g.buffer(WID.get(s.get('hw'), 6) / 2, cap_style=2) for g, s in gd.streets]))
gpoly(streets, (250, 250, 250), G3, SS)
for g, b in [(q, None) for q in []]: pass
# the group's ground areas
AF = {'fields': (RTINT, 'rows'), 'fields_ghost': ((247, 238, 238), None), 'park': (BLUSH, 'dots'), 'allot': (RTINT, 'rows'), 'path': (RTINT, None),
      'square': (ROSE, None), 'meadow': (G2, 'grass'), 'band': (RTINT, None), 'road': (G4, None), 'empty': (BLUSH, 'hatch')}
for g, kind, lab in SC['areas']:
    col, pat = AF[kind]; gg = clip(g)
    gpoly(gg, col + (255,))
    if pat:
        for q in (gg.geoms if hasattr(gg, 'geoms') else [gg]):
            if q.geom_type != 'Polygon' or q.is_empty: continue
            mnx, mny, mxx, mxy = q.bounds
            if pat in ('rows', 'hatch', 'grass'):
                step = {'rows': 3.0, 'hatch': 6.0, 'grass': 5.0}[pat]
                for t in np.arange(-(mxy - mny), mxx - mnx, step):
                    s_ = LineString([(mnx + t, mny), (mnx + t + (mxy - mny), mxy)]).intersection(q)
                    for e in (s_.geoms if hasattr(s_, 'geoms') else [s_]):
                        if e.is_empty or e.length < 1: continue
                        d.line([P(*e.coords[0], 0.02), P(*e.coords[-1], 0.02)], fill=(ROSE if pat != 'grass' else G4) + (140,), width=SS)
            if pat == 'dots':
                for _ in range(int(q.area / 20)):
                    x, y = rng.uniform(mnx, mxx), rng.uniform(mny, mxy)
                    if q.contains(Point(x, y)): px_, py_ = P(x, y, 0); d.ellipse([px_ - SS * 2, py_ - SS * 2, px_ + SS * 2, py_ + SS * 2], fill=ROSE + (120,))

# ---- solids: shadows first (blurred), then faces far to near
solids = []
for g, b in gd.blds:
    q = clip(g)
    for qq in (q.geoms if hasattr(q, 'geoms') else [q]):
        if qq.geom_type == 'Polygon' and qq.area > 3: solids.append((qq, 0.0, (b.get('lv') or 1) * 3.0, 'ex', None))
for g, z0, z1, kind, lab in SC['solids']:
    q = clip(g)
    for qq in (q.geoms if hasattr(q, 'geoms') else [q]):
        if qq.geom_type == 'Polygon' and qq.area > 3: solids.append((qq, z0, z1, kind, lab))
SUN = np.array([0.55, -0.45]) * 0.9                               # shadow offset per metre of height (sun from the north-west)
sh = Image.new('L', big.size, 0); sd = ImageDraw.Draw(sh)
for q, z0, z1, kind, lab in solids:
    if kind == 'ghost': continue
    t = SUN * z1; ring = list(q.exterior.coords)
    sd.polygon([P(x, y, 0) for x, y in ring], fill=255); sd.polygon([P(x + t[0], y + t[1], 0) for x, y in ring], fill=255)
    for a, b in zip(ring, ring[1:]):
        sd.polygon([P(*a, 0), P(*b, 0), P(b[0] + t[0], b[1] + t[1], 0), P(a[0] + t[0], a[1] + t[1], 0)], fill=255)
sh = sh.filter(ImageFilter.GaussianBlur(6 * SS))
big.paste((90, 84, 80), (0, 0), sh.point(lambda v: int(v * 0.22)))
d = ImageDraw.Draw(big, 'RGBA')

faces = []
CUTV = None
if MODE == 'section':
    cut_line = LineString([to_w(-400, 40), to_w(400, 40)])
for q, z0, z1, kind, lab in solids:
    ring = list(q.simplify(0.2).exterior.coords)
    if Polygon(ring).exterior.is_ccw: ring = ring[::-1]
    for a, b in zip(ring, ring[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]; ln = math.hypot(dx, dy)
        if ln < 0.05: continue
        n = np.array([-dy / ln, dx / ln])                          # outward for a clockwise ring
        nr = rot(n[0], n[1]); vis = nr[1] * VIEWV[1]
        if vis <= 0: continue
        cut = MODE == 'section' and cut_line.distance(Point(a)) < 0.4 and cut_line.distance(Point(b)) < 0.4
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        shade = 0.8 + 0.2 * abs(n[0])
        faces.append((depth(mx, my, (z0 + z1) / 2), 'wall', (a, b, z0, z1), kind, cut, shade, lab))
    c = Polygon(ring).centroid
    faces.append((depth(c.x, c.y, z1) - 0.05, 'roof', (ring, z1), kind, False, 1.0, lab))
for x, y, r in SC['trees']:
    if REG.contains(Point(x, y)): faces.append((depth(x, y, 4), 'tree' if r > 0 else 'mast', (x, y, r), 'new', False, 1, None))
cuts_for_labels = []
for dep, typ, geo, kind, cut, shade, lab in sorted(faces, key=lambda f: -f[0]):
    if typ == 'wall':
        a, b, z0, z1 = geo
        pts = [P(*a, z0), P(*b, z0), P(*b, z1), P(*a, z1)]
        if kind == 'ex': fill, out = (DARK if cut else tuple(int(c * shade) for c in G2)), G4
        elif kind == 'ghost': fill, out = BLUSH + (90,), ROSE + (200,)
        else: fill, out = (RDK if cut else tuple(int(c * shade) for c in RED)), RDK
        d.polygon(pts, fill=fill if len(fill) == 4 else fill + (255,), outline=out, width=SS)
        if cut:
            for zf in np.arange(z0 + 3, z1 - 0.1, 3): d.line([P(*a, zf), P(*b, zf)], fill=WHITE + (200,), width=SS * 2)
            if kind != 'ex' and lab: cuts_for_labels.append((a, b, z0, z1, lab))
        elif kind == 'new' and z1 - z0 >= 3:                       # floor lines on new walls
            for zf in np.arange(z0 + 3, z1 - 0.1, 3): d.line([P(*a, zf), P(*b, zf)], fill=RDK + (150,), width=SS)
    elif typ == 'roof':
        ring, z1 = geo
        fill = WHITE if kind == 'ex' else (BLUSH + (110,) if kind == 'ghost' else ROSE)
        d.polygon([P(x, y, z1) for x, y in ring], fill=fill if len(fill) == 4 else fill + (255,), outline=(G4 if kind == 'ex' else RDK), width=SS)
    elif typ == 'tree':
        x, y, r = geo; bx, by = P(x, y, 0); tx, ty = P(x, y, 4.5); rr = r * S_ * SS
        d.line([(bx, by), (tx, ty)], fill=G5, width=SS * 2)
        d.ellipse([tx - rr, ty - rr * 1.05, tx + rr, ty + rr * 0.95], fill=RTINT + (235,), outline=ROSE, width=SS)
        d.ellipse([tx - rr * 0.55, ty - rr * 0.75, tx + rr * 0.1, ty - rr * 0.1], fill=BLUSH + (200,))
    elif typ == 'mast':
        x, y, r = geo; bx, by = P(x, y, 0); tx, ty = P(x, y, 9)
        d.line([(bx, by), (tx, ty)], fill=INK, width=SS * 3); d.ellipse([tx - SS * 6, ty - SS * 6, tx + SS * 6, ty + SS * 6], fill=INK)

# the fence
fz = 2.5
fen = clip(gd.fence_line)
for seg in (fen.geoms if hasattr(fen, 'geoms') else [fen]):
    if seg.length < 2: continue
    pts_ = [seg.interpolate(t) for t in np.arange(0, seg.length, 2)]
    d.line([P(p.x, p.y, fz) for p in pts_], fill=INK, width=SS * 2)
    for p in pts_[::3]: d.line([P(p.x, p.y, 0), P(p.x, p.y, fz)], fill=INK, width=SS)

# group lines (channel, inner fence)
for g, kind, lab in SC['lines']:
    gg = clip(g)
    for seg in (gg.geoms if hasattr(gg, 'geoms') else [gg]):
        if seg.is_empty or seg.length < 2: continue
        col = G5 if kind == 'channel' else RDK
        d.line([P(x, y, 0.1 if kind == 'channel' else 2.2) for x, y in seg.coords], fill=col, width=SS * (6 if kind == 'channel' else 3))

# people for scale (flat figures, as in office drawings)
def person(x, y, k=1.0, col=(70, 70, 70)):
    bx, by = P(x, y, 0); hx, hy = P(x, y, 1.75 * k); hpx = by - hy
    w_ = hpx * 0.22
    d.ellipse([bx - w_ * 0.45, hy, bx + w_ * 0.45, hy + w_ * 0.9], fill=col)
    d.polygon([(bx - w_ * 0.55, hy + w_ * 1.0), (bx + w_ * 0.55, hy + w_ * 1.0), (bx + w_ * 0.4, by - hpx * 0.42), (bx - w_ * 0.4, by - hpx * 0.42)], fill=col)
    d.line([(bx - w_ * 0.2, by - hpx * 0.42), (bx - w_ * 0.3, by)], fill=col, width=max(2, int(w_ * 0.3)))
    d.line([(bx + w_ * 0.2, by - hpx * 0.42), (bx + w_ * 0.35, by)], fill=col, width=max(2, int(w_ * 0.3)))
if MODE == 'section':
    for u_, v_ in ((-10.5, 46), (-12, 70), (-9.5, 95), (-60, 52), (-66, 88), (-95, 60), (-130, 48), (-150, 75)):
        p_ = Point(to_w(u_, v_))
        if REG.contains(p_) and not any(Polygon(s_[0].exterior).contains(p_) for s_ in solids if s_[3] != 'ghost'): person(p_.x, p_.y)
# ---- the rules: the view corridor to the Sierra Nevada along Calle Santa Lucía, limits
eye = Point(to_w(EYE_U, 40 if MODE == 'section' else -10))
far = 420
cor = Polygon([to_w(EYE_U, 40 if MODE == 'section' else -10), to_w(EYE_U - far * math.tan(math.radians(8)), far), to_w(EYE_U + far * math.tan(math.radians(8)), far)])
corc = clip(cor)
for q in (corc.geoms if hasattr(corc, 'geoms') else [corc]):
    if q.geom_type != 'Polygon' or q.is_empty: continue
    ring = list(q.exterior.coords)
    def zv(x, y):
        u_, v_ = float(-np.dot(np.array([x, y]) - O, N)), float(np.dot(np.array([x, y]) - O, U))
        return 1.6 + max(0, v_ - (40 if MODE == 'section' else -10)) * TAN5
    d.polygon([P(x, y, zv(x, y)) for x, y in ring], fill=ROSE + (55,), outline=ROSE + (220,), width=SS * 2)
for g, lab in SC['limits']:
    gg = clip(g)
    for seg in (gg.geoms if hasattr(gg, 'geoms') else [gg]):
        if seg.is_empty or seg.length < 2: continue
        cs = list(seg.coords)
        d.line([P(x, y, 0.1) for x, y in cs], fill=INK, width=SS * 7)
        for (ax_, ay_), (bx_, by_) in zip(cs, cs[1:]):
            d.polygon([P(ax_, ay_, 0), P(bx_, by_, 0), P(bx_, by_, 6), P(ax_, ay_, 6)], fill=INK + (28,))
        d.line([P(x, y, 6) for x, y in cs], fill=INK + (160,), width=SS * 2)

# ---- arrows (thick, red, with their name)
def arrow(line, label):
    gg = line
    pts_ = [P(x, y, 0.3) for x, y in gg.coords]
    L_ = LineString(pts_)
    if L_.length < 40: return
    sm = [L_.interpolate(t) for t in np.linspace(0, L_.length, 60)]
    wpx = 26 * SS
    left, right = [], []
    for i, p in enumerate(sm):
        q = sm[min(i + 1, len(sm) - 1)]; o = sm[max(i - 1, 0)]
        tx, ty = q.x - o.x, q.y - o.y; nn = math.hypot(tx, ty) or 1; nx, ny = -ty / nn, tx / nn
        w_ = wpx * (0.35 + 0.65 * i / (len(sm) - 1))
        left.append((p.x + nx * w_ / 2, p.y + ny * w_ / 2)); right.append((p.x - nx * w_ / 2, p.y - ny * w_ / 2))
    body = left[:-4] + right[:-4][::-1]
    d.polygon(body, fill=RED + (170,))
    e = sm[-1]; b4 = sm[-5]; tx, ty = e.x - b4.x, e.y - b4.y; nn = math.hypot(tx, ty) or 1; ux, uy = tx / nn, ty / nn; nx, ny = -uy, ux
    head = [(e.x + ux * 20 * SS, e.y + uy * 20 * SS), (b4.x + nx * wpx * 1.1, b4.y + ny * wpx * 1.1), (b4.x - nx * wpx * 1.1, b4.y - ny * wpx * 1.1)]
    d.polygon(head, fill=RED + (230,))
    m = sm[len(sm) // 2]; m2 = sm[len(sm) // 2 + 3]; ang = math.degrees(math.atan2(-(m2.y - m.y), m2.x - m.x))
    if ang > 90: ang -= 180
    if ang < -90: ang += 180
    if not label: return
    f = fnt('b', 34 * SS); tw = int(d.textlength(label, font=f)) + 20
    timg = Image.new('RGBA', (tw, 60 * SS), (0, 0, 0, 0)); td = ImageDraw.Draw(timg)
    td.text((10, 30 * SS), label, font=f, fill=RDK, anchor='lm', stroke_width=5 * SS, stroke_fill=WHITE)
    timg = timg.rotate(ang, expand=True, resample=Image.BICUBIC)
    big.paste(timg, (int(m.x - timg.width / 2), int(m.y - timg.height / 2 - 36 * SS)), timg)
for g, lab in (SC['arrows'] if MODE == 'plan' else []): arrow(g, lab)      # arrows are plan diagrams; the section shows the cut
d = ImageDraw.Draw(big, 'RGBA')

img = big.resize((W, H), Image.LANCZOS); d = ImageDraw.Draw(img, 'RGBA')
Pf = lambda x, y, z: P(x, y, z, 1)

# ---- tags: black boxes, white capitals, thin leaders (placed so they do not collide)
placed, TAGS = [], []
SCENE_TOP = min(P(x, y, 0, 1)[1] for x, y in REGION.exterior.coords)
def tag(anchor, text, side=1, lift=150, dark=True):
    TAGS.append((anchor, text, dark))
def draw_tags():
    # Sasaki-like: the tags stand in rows above the drawing, each on a straight vertical leader from its point
    f = fnt('b', 30)
    for (x, y), text, dark in sorted(TAGS, key=lambda t: t[0][0]):
        tw = d.textlength(text, font=f) + 30; th = 50
        x0 = min(max(40, x - tw / 2), W - 40 - tw)
        for row in range(12):
            ty = min(SCENE_TOP, y) - 50 - row * 62
            r = (x0, ty - th, x0 + tw, ty)
            if all(r[2] < p[0] - 12 or r[0] > p[2] + 12 or r[3] < p[1] - 8 or r[1] > p[3] + 8 for p in placed): break
        placed.append(r)
        lx = min(max(x, r[0] + 8), r[2] - 8)
        d.line([(x, y), (lx, r[3])], fill=INK, width=2); d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=INK)
        d.rectangle(r, fill=(DARK if dark else WHITE), outline=DARK, width=2)
        d.text(((r[0] + r[2]) / 2, (r[1] + r[3]) / 2 + 1), text, font=f, fill=WHITE if dark else DARK, anchor='mm')
done = set()
for q, z0, z1, kind, lab in solids:
    if kind == 'ex' or not lab or lab in done: continue
    done.add(lab); c = q.representative_point()
    tag(Pf(c.x, c.y, z1), lab, 1 if rot(c.x - cx0, c.y - cy0)[0] < 0 else -1, 140)
for g, kind, lab in SC['areas']:
    if not lab or lab in done: continue
    gg = clip(g)
    if gg.is_empty or gg.area < 20: continue
    done.add(lab); c = gg.representative_point(); tag(Pf(c.x, c.y, 0), lab, 1 if rot(c.x - cx0, c.y - cy0)[0] < 0 else -1, 120, dark=False)
for g, kind, lab in SC['lines']:
    gg = clip(g)
    if gg.is_empty or not lab: continue
    p = gg.interpolate(0.6, normalized=True) if hasattr(gg, 'interpolate') else gg.representative_point(); tag(Pf(p.x, p.y, 0), lab, 1, 110, dark=False)
for g, lab in SC['limits']:
    gg = clip(g)
    if gg.is_empty: continue
    p = gg.interpolate(0.35, normalized=True); tag(Pf(p.x, p.y, 6), lab, -1, 160)
# the view and the ceiling, always named
vp = Point(to_w(EYE_U, 200)); zz = 1.6 + (200 - (40 if MODE == 'section' else -10)) * TAN5
if REG.contains(vp): tag(Pf(vp.x, vp.y, zz), 'PROTECTED VIEW TO THE SIERRA NEVADA (5.3°) — NOTHING ABOVE', 1, 200, dark=False)
cpt = Point(to_w(-40, 120))
if REG.contains(cpt):
    cz = _ex22.allowed_at(F, cpt.x, cpt.y)
    if np.isfinite(cz):
        x, y = Pf(cpt.x, cpt.y, cz); d.line([Pf(cpt.x, cpt.y, 0), (x, y)], fill=G5, width=2)
        for k in range(0, 8): d.line([(x - 70 + k * 20, y), (x - 60 + k * 20, y)], fill=INK, width=3)
        tag((x, y), f'FLIGHT CEILING {cz:.0f} M ABOVE THE GROUND (RD 118/2019)', -1, 90, dark=False)
# the cut's uses (section): written on the cut faces
if MODE == 'section':
    for a, b, z0, z1, lab in cuts_for_labels:
        xa, ya = Pf(*a, (z0 + z1) / 2); xb, yb = Pf(*b, (z0 + z1) / 2)
        t = lab.split(' · ')[0]; f = fnt('b', 24)
        if abs(xb - xa) > d.textlength(t, font=f) + 10: d.text(((xa + xb) / 2, (ya + yb) / 2), t, font=f, fill=WHITE, anchor='mm')
    # the ground cut band
    a_, b_ = Pf(*to_w(-140, 40), 0), Pf(*to_w(55, 40), 0)
    d.polygon([a_, b_, (b_[0], b_[1] + 60), (a_[0], a_[1] + 60)], fill=DARK)
    # the flight ceiling along the cut, dashed, with its height
    us_, vs_ = np.arange(-140, 55.1, 5.0), np.arange(40, 125.1, 8.5)
    Z = np.array([[_ex22.allowed_at(F, *to_w(u, v)) for u in us_] for v in vs_])
    for j in range(len(vs_) - 1):
        for i in range(len(us_) - 1):
            q = [Z[j, i], Z[j, i + 1], Z[j + 1, i + 1], Z[j + 1, i]]
            if all(np.isfinite(q)) and max(q) < 40:
                d.polygon([Pf(*to_w(us_[i], vs_[j]), q[0]), Pf(*to_w(us_[i + 1], vs_[j]), q[1]), Pf(*to_w(us_[i + 1], vs_[j + 1]), q[2]), Pf(*to_w(us_[i], vs_[j + 1]), q[3])], fill=G5 + (16,))
    for j in (0, len(vs_) - 1):
        cp = [Pf(*to_w(u, vs_[j]), z) for u, z in zip(us_, Z[j]) if np.isfinite(z) and z < 40]
        for i in range(0, len(cp) - 1, 2): d.line([cp[i], cp[i + 1]], fill=INK + (255 if j == 0 else 120,), width=4 if j == 0 else 2)
    for i in range(60):
        x = rng.uniform(a_[0], b_[0]); y = a_[1] + (b_[1] - a_[1]) * (x - a_[0]) / (b_[0] - a_[0]) + rng.uniform(12, 52)
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=G5)
    # the arrow to the Sierra Nevada
    s0, s1 = Pf(*to_w(EYE_U, 230), 22), Pf(*to_w(EYE_U, 262), 26)
    d.line([s0, s1], fill=RDK, width=6); d.polygon([s1, (s1[0] - 26, s1[1] + 4), (s1[0] - 14, s1[1] - 22)], fill=RDK)
    d.text((s1[0] + 16, s1[1] - 8), 'SIERRA NEVADA · VELETA 25 KM · MULHACÉN 30 KM', font=fnt('b', 28), fill=RDK, anchor='ls', stroke_width=5, stroke_fill=PAPER)

draw_tags()
# ---- page: title, programme, key, credits (Sasaki-like page furniture: one strong title, short text, a small key)
d.text((70, 120), NAME[GROUP], font=fnt('b', 96), fill=RED if GROUP != 'today' else INK, anchor='ls')
d.text((74, 178), ('3D PLAN' if MODE == 'plan' else '3D SECTION A–A') + ' · NORTH EDGE OF THE ARMILLA AIR BASE · CHURRIANA DE LA VEGA | ARMILLA',
       font=fnt('b', 30), fill=G5, anchor='ls')
y = 236
for t in SC['notes']: d.text((74, y), t, font=fnt('r', 30), fill=INK, anchor='ls'); y += 44
kx, ky = 70, H - 70
items = [('box', WHITE, 'existing (Catastro, floors x 3 m)'), ('box', RED, 'new (ours, schematic)'), ('box', ROSE, 'protected view to the Sierra Nevada'),
         ('line', INK, 'limit — nothing beyond'), ('box', G1, 'air base')]
if MODE == 'section': items.insert(1, ('box', DARK, 'cut at A–A'))
for kind, col, t in items:
    if kind == 'box': d.rectangle([kx, ky - 26, kx + 40, ky + 4], fill=col, outline=G4)
    else: d.line([(kx, ky - 11), (kx + 40, ky - 11)], fill=col, width=7)
    d.text((kx + 54, ky), t, font=fnt('r', 26), fill=INK, anchor='ls'); kx += 54 + d.textlength(t, font=fnt('r', 26)) + 50
d.text((W - 70, H - 70), 'Data: Catastro, OSM, RD 118/2019, PGOU Churriana 2015 · proposals schematic, ours', font=fnt('r', 24), fill=G5, anchor='rs')
img.save(OUT, optimize=True); print('written', OUT)
