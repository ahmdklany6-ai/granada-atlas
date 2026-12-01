"""Exercise 2.2 · section perspectives of the future scenarios (owner, 1 Dec 2026: "sections with depth, like the examples, and show
the additions"). A one-point perspective behind the cut A–A (scen_location.py shows where), looking ESE along Calle Santa Lucía to
the Sierra Nevada: the cut in front (ground layers, cut walls black, floor lines), the street and the strip receding, the fence and
the base on the right, the peaks on the horizon. Everything that exists is a black line drawing on white (Catastro footprints and
floors); each group's additions are washed in the group's colour and named. The rules are drawn and written where they bind:
the flight ceiling at the cut (RD 118/2019, frame.json), the protected view plane to the Sierra Nevada (5.3°), and each group's
limit line. Dimensions on the cut.
Honesty: heights = floors x 3 m; windows drawn on a regular grid (their real places are not mapped); the ground is flat; the
Sierra Nevada ridge is schematic, with Mulhacén and Veleta placed by bearing and height; people are for scale; the groups'
programmes, shapes and sizes are ours.
Usage: python3 tools/ex22_pages/section_persp.py <today|farmers|residents|municipality|developer|defence> <out.png>  env FONT_DIR
Not part of the site or of the tests."""
import os, sys, json, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import groups, _ex22

GROUP, OUT = sys.argv[1], sys.argv[2]
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
F = json.load(open(os.path.join(ROOT, 'data', 'ex22', 'frame.json'))); gd = groups.ground(F)
FD = os.environ.get('FONT_DIR', ''); _fc = {}
def fnt(w, s):
    k = (w, int(s))
    if k not in _fc: _fc[k] = ImageFont.truetype(os.path.join(FD, {'b': 'IBMPlexSans-SemiBold.ttf', 'r': 'IBMPlexSans-Regular.ttf'}[w]) if FD else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', int(s))
    return _fc[k]
INK, WHITE = (28, 26, 26), (255, 255, 255)
C_CEIL, C_VIEW, C_LIMIT = (95, 95, 95), (190, 119, 119), (28, 26, 26)     # owner, 1 Dec: our colours only — red, its shades, grey, black
GC = {k: (153, 43, 42) for k in ('farmers', 'residents', 'municipality', 'developer', 'defence')}; GC['today'] = (120, 120, 120)
NAME = {'today': 'TODAY', 'farmers': 'FARMERS', 'residents': 'RESIDENTS', 'municipality': 'MUNICIPALITY', 'developer': 'INVESTOR',
        'defence': 'MINISTRY OF DEFENCE'}
tint = lambda c, a: tuple(int(255 - (255 - x) * a) for x in c)
rng = random.Random(7)

# ---- local frame (as section3d.py): u across (town -> base), v along the fence towards ESE, origin on the fence
U, N = np.array(gd.U), np.array(gd.N); fl = gd.fence_line
O = fl.interpolate(fl.project(Point(443640, 4110812))); O = np.array([O.x, O.y])
to_w = lambda u, v: tuple(O + U * v - N * u)
to_l = lambda x, y: (float(-np.dot(np.array([x, y]) - O, N)), float(np.dot(np.array([x, y]) - O, U)))
L = lambda g: affinity.affine_transform(g, [-N[0], -N[1], U[0], U[1], float(np.dot(O, N)), float(-np.dot(O, U))])

# ---- camera: behind the cut A–A (v = VC), eye 4.5 m up, looking along +v
W, H = 3840, 2160
VC, VCAM, UC, ZC = 40.0, 0.0, -29.0, 4.5
CU0, CU1 = -62.0, 6.0                                # the cut shown across the picture
FOC = (W * 0.965) * (VC - VCAM) / (CU1 - CU0)
CX, YH = W / 2 + 0, 1300.0
VMAX = 900.0
def P(u, v, z):
    dv = max(0.5, v - VCAM); return (CX + FOC * (u - UC) / dv, YH - FOC * (z - ZC) / dv)
dist = lambda u, v, z: math.sqrt((u - UC) ** 2 + (v - VCAM) ** 2 + (z - ZC) ** 2)
TANH = (W / 2 + 60) / FOC
FRUST = Polygon([(UC - (VC - VCAM) * TANH, VC), (UC + (VC - VCAM) * TANH, VC), (UC + (VMAX - VCAM) * TANH, VMAX), (UC - (VMAX - VCAM) * TANH, VMAX)])
clipL = lambda g: g.intersection(FRUST)

strip = unary_union([p for p in gd.parcels if p.contains(Point(443700, 4110820)) or p.contains(Point(443822, 4110818))])
Lstrip, Lbase = L(strip), L(gd.base)
WID = {'secondary': 13, 'tertiary': 11, 'residential': 8, 'unclassified': 8, 'service': 5, 'living_street': 6, 'pedestrian': 5,
       'footway': 2.5, 'cycleway': 2.5, 'path': 2, 'steps': 2}
Lstreets = clipL(L(unary_union([g.buffer(WID.get(s.get('hw'), 6) / 2, cap_style=2) for g, s in gd.streets])))
blds = []
for g, b in gd.blds:
    q = clipL(L(g))
    for qq in (q.geoms if hasattr(q, 'geoms') else [q]):
        if qq.geom_type == 'Polygon' and qq.area > 4: blds.append((qq, (b.get('lv') or 1) * 3.0, b))
santa = L(unary_union([g for g, s in gd.streets if s.get('nm') == 'Calle Santa Lucía']))
qq = LineString([(-200, VC + 0.5), (200, VC + 0.5)]).intersection(santa)
EYE_U = (qq if qq.geom_type == 'Point' else list(qq.geoms)[0]).x if not qq.is_empty else -7.5
TAN5 = math.tan(math.radians(5.3)); HALF = math.radians(8)
view_z = lambda v: 1.6 + max(0.0, v - VC) * TAN5
ceil_at = lambda u, v: _ex22.allowed_at(F, *to_w(u, v))

# ---- each group's additions in local coordinates: volumes (poly, z0, z1, label), ground (poly, kind), lines, trees, people, limits
def additions(g):
    vols, ground, lines, trees, limits, notes = [], [], [], [], [], []
    S_ = clipL(Lstrip)
    if g == 'farmers':
        ground.append((S_.buffer(-2), 'rows'))
        ground.append((clipL(Lbase.buffer(-14)).intersection(box(14, VC, 400, 400)), 'rows_far'))
        vols.append((box(EYE_U - 46, VC - 6, EYE_U - 24, 72).intersection(Lstrip.buffer(-4)), 0, 6.0, 'farm hall · 1 floor'))
        vols.append((box(EYE_U - 60, 150, EYE_U - 46, 200).intersection(Lstrip.buffer(-2)), 0, 5.0, 'covered market'))
        lines.append((LineString([(EYE_U + 7, VC), (EYE_U + 7, 600)]), (95, 95, 95), 'acequia reopened'))
        limits.append(('wall', LineString([(EYE_U - 5, VC), (EYE_U - 5, 230)]), 'FARMLAND LIMIT — no building between the avenue and the street'))
        notes = ['fields kept on the strip; base land back to farming (phase 2)', 'farm hall and covered market, 1 floor', 'the acequia along Calle Santa Lucía reopened']
    if g == 'residents':
        R = groups.residents(F, gd)
        ground.append((clipL(L(R.park)).buffer(-1), 'park'))
        ground.append((clipL(L(R.allot)), 'rows'))
        ground.append((clipL(L(R.prom)), 'path'))
        vols.append((clipL(L(R.hall)), 0, 6.0, 'community hall · 2 floors'))
        trees += [to_l(x, y) for x, y in R.trees + R.row]
        limits.append(('view', None, 'PROTECTED VIEW TO SIERRA NEVADA — nothing above this plane'))
        notes = ['the strip becomes a public park: allotments, meadow, orchard', 'community hall, 2 floors', 'promenade and trees along the fence · the base stays']
    if g == 'municipality':
        vols.append((box(EYE_U - 46, 150, EYE_U - 14, 215).intersection(Lstrip.buffer(-4)), 0, min(9.0, view_z(150) - 0.5), 'school / health centre'))
        ground.append((box(EYE_U - 60, 215, EYE_U - 12, 250).intersection(Lstrip), 'square'))
        for v0 in (VC - 8, 84):
            h = min(9.0, math.floor((view_z(v0) - 0.6) / 3) * 3) if v0 > VC else 9.0
            vols.append((box(EYE_U - 40, v0, EYE_U - 14, v0 + 36).intersection(Lstrip.buffer(-4)), 0, max(3.0, h), 'homes in the MC1 form'))
        for u_ in (EYE_U + 40, EYE_U + 95): lines.append((LineString([(u_, VC), (u_, 700)]), GC['municipality'], 'street axis continued'))
        limits.append(('view', None, 'PROTECTED VIEW TO SIERRA NEVADA — every building stays under this plane'))
        notes = ['school / health centre and homes, stepped under the view plane', 'civic square at the metro stop', 'the town\'s streets continued into the base']
    if g == 'developer':
        D = groups.developer(F, gd)
        for b in D.B:
            q = clipL(L(b.g))
            if not q.is_empty: vols.append((q, 0, b.floors * 3.0, f'housing blocks, {D.P["fl_min"]}–{D.P["fl_max"]} floors'))
        for r in D.grid2c:
            q = clipL(L(r))
            if not q.is_empty and q.area > 100: vols.append((q, 0, 15.0, 'phase 2 (if the base leaves)'))
        limits.append(('ceil', None, 'FLIGHT CEILING — the blocks rise to 1 m under it'))
        limits.append(('view', None, 'PROTECTED VIEW — the blocks must stay under this plane'))
        notes = [f'{len(D.B)} housing blocks, {D.P["fl_min"]}–{D.P["fl_max"]} floors, ≈ {D.P["dw1"]:.0f} homes (estimate)', 'shops on Avenida de Poniente',
                 'phase 2 on the base only if the base leaves (light)']
    if g == 'defence':
        M = groups.defence(F, gd)
        ground.append((S_.buffer(-2), 'meadow'))
        ground.append((clipL(L(M.clear)), 'band'))
        ground.append((clipL(L(M.road)), 'road'))
        q = clipL(L(M.inner_fence.buffer(0.2)))
        lines.append((L(M.inner_fence), GC['defence'], 'inner fence'))
        limits.append(('band', clipL(L(gd.base.difference(gd.base.buffer(-11)))), 'SECURITY BAND — nothing within 11 m of the fence'))
        limits.append(('ceil', None, 'FLIGHT CEILING — nothing above'))
        notes = ['the base stays closed', 'the strip stays an open meadow: no buildings, no gatherings (our reading)', 'inner fence 6 m in, patrol road, masts']
    if g == 'today':
        limits += [('ceil', None, 'FLIGHT CEILING (RD 118/2019) — nothing above'), ('view', None, 'THE VIEW TO SIERRA NEVADA along Calle Santa Lucía')]
        notes = ['the empty strip between Avenida de Poniente and Calle Santa Lucía, 1.7 ha', 'the base fence on the right', 'Calle Santa Lucía points at Veleta and Mulhacén']
    return vols, ground, lines, trees, limits, notes


vols, ground_add, glines, trees, limits, notes = additions(GROUP)
gcol = GC[GROUP]

# ---- canvas: sky, mountains, ground
im = Image.new('RGB', (W, H), WHITE); d = ImageDraw.Draw(im, 'RGBA')
for y in range(int(YH) - 1100, int(YH), 14):                     # sky: fine horizontal hatching, as in a pen drawing
    a = int(26 + 50 * (y - (YH - 1100)) / 1100)
    d.line([(0, y), (W, y)], fill=(150, 150, 150, a), width=2)
# the Sierra Nevada: bearing of the view 107.1°; Veleta 112.2° / 6.1°, Mulhacén 109.2° / 5.3° (ridge between and around: schematic)
VIEWB = 107.1
def mpt(brg, ang): return (CX + FOC * math.tan(math.radians(brg - VIEWB)), YH - FOC * math.tan(math.radians(ang)))
ridge = [(80, 1.2), (88, 2.1), (94, 3.0), (99, 3.8), (103, 4.4), (106, 4.9), (109.2, 5.3), (110.6, 5.0), (112.2, 6.1), (114, 5.2), (117, 4.6),
         (121, 4.0), (126, 3.1), (132, 2.4), (140, 1.6), (150, 1.0)]
rp = []
for (b0, a0), (b1, a1) in zip(ridge, ridge[1:]):
    for t in np.linspace(0, 1, 8, endpoint=False):
        rp.append(mpt(b0 + (b1 - b0) * t, a0 + (a1 - a0) * t + (rng.uniform(-0.08, 0.08) if 0 < t < 1 else 0)))
rp.append(mpt(*ridge[-1]))
d.polygon(rp + [(rp[-1][0], YH), (rp[0][0], YH)], fill=(247, 247, 247))
d.line(rp, fill=(95, 95, 95), width=3)
for (bx, by), (cx_, cy_) in zip(rp, rp[1:]):                     # snow: short hatch under the ridge where it is high
    if YH - by > FOC * math.tan(math.radians(4.0)):
        d.line([(bx, by + 6), (bx - 10, by + 40)], fill=(180, 180, 180), width=2)
for nm, brg, ang, hm, dx in (('Mulhacén 3,479 m', 109.2, 5.3, 30.3, -1), ('Veleta 3,396 m', 112.2, 6.1, 25.4, 1)):
    x, y = mpt(brg, ang); tx = x + dx * 160; d.line([(x, y - 8), (tx, y - 90)], fill=(95, 95, 95), width=3)
    d.text((tx, y - 100), f'{nm} · {hm} km', font=fnt('b', 30), fill=(70, 70, 70), anchor='rs' if dx < 0 else 'ls', stroke_width=6, stroke_fill=WHITE)
d.rectangle([0, YH, W, H], fill=(243, 243, 243))
def gpoly(g, fill, outline=None, w=1, z=0.0):
    for q in (g.geoms if hasattr(g, 'geoms') else [g]):
        if q.geom_type == 'Polygon' and not q.is_empty and q.area > 0.5:
            d.polygon([P(x, y, z) for x, y in q.exterior.coords], fill=fill, outline=outline, width=w)
gpoly(clipL(Lbase), (226, 226, 226))
gpoly(Lstreets, (252, 252, 250), (190, 190, 190), 2)
for g, kind in ground_add:
    fills = {'rows': tint(gcol, 0.30), 'rows_far': tint(gcol, 0.2), 'park': tint(gcol, 0.16), 'path': tint(gcol, 0.25),
             'square': tint(gcol, 0.30), 'meadow': tint((140, 140, 140), 0.3), 'band': tint(gcol, 0.4), 'road': tint(gcol, 0.6)}
    gpoly(g, fills[kind] + (255,))
    if kind in ('rows', 'rows_far', 'meadow'):
        for q in (g.geoms if hasattr(g, 'geoms') else [g]):
            if q.geom_type != 'Polygon' or q.is_empty: continue
            mnx, mny, mxx, mxy = q.bounds
            for uu in np.arange(mnx, mxx, 2.5 if kind != 'meadow' else 5):
                s_ = LineString([(uu, mny), (uu, mxy)]).intersection(q)
                for t in (s_.geoms if hasattr(s_, 'geoms') else [s_]):
                    if t.is_empty or t.length < 1: continue
                    a, b = t.coords[0], t.coords[-1]
                    d.line([P(a[0], a[1], 0), P(b[0], b[1], 0)], fill=tuple(max(0, c - 70) for c in gcol) + (110,), width=2)

# ---- solids, painted far to near; cut faces black with floor lines
items = []
def add_solid(g, z0, z1, kind, info=None):
    for q in (g.geoms if hasattr(g, 'geoms') else [g]):
        if q.geom_type != 'Polygon' or q.area < 2: continue
        q = q.simplify(0.25); ring = list(q.exterior.coords)
        if Polygon(ring).exterior.is_ccw: ring = ring[::-1]
        for a, b in zip(ring, ring[1:]):
            dx, dy = b[0] - a[0], b[1] - a[1]; ln = math.hypot(dx, dy)
            if ln < 0.05: continue
            nu, nv = -dy / ln, dx / ln
            mu, mv = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            if nu * (UC - mu) + nv * (VCAM - mv) <= 0: continue          # faces away from the camera
            cut = abs(a[1] - VC) < 0.3 and abs(b[1] - VC) < 0.3
            items.append((dist(mu, mv, (z0 + z1) / 2), 'wall', (a, b, z0, z1), kind, cut, info))
        if ZC > z1: items.append((dist(q.centroid.x, q.centroid.y, z1) - 0.1, 'roof', (ring, z1), kind, False, info))
for q, h, b in blds: add_solid(q, 0, h, 'ex')
vols = [(clipL(q), z0, z1, lab_) for q, z0, z1, lab_ in vols]          # cut at A–A
for q, z0, z1, lab_ in vols: add_solid(q, z0, z1, 'new', lab_)
for u, v in trees:
    if FRUST.contains(Point(u, v)): items.append((dist(u, v, 4), 'tree', (u, v), 'new', False, None))
for v in (58, 95, 140, 210, 300):                                   # people on the street, for scale
    items.append((dist(EYE_U - 2.5, v, 1), 'person', (EYE_U - 2.2 - rng.uniform(0, 1.5), v, rng.randint(0, 3)), 'ex', False, None))
if GROUP in ('residents', 'farmers', 'municipality'):
    for v in (66, 120, 170):
        items.append((dist(EYE_U - 30, v, 1), 'person', (EYE_U - 24 - rng.uniform(0, 14), v, rng.randint(0, 3)), 'new', False, None))
# the fence: a post every 3 m, two wires
fen = clipL(L(fl))
for seg in (fen.geoms if hasattr(fen, 'geoms') else [fen]):
    if seg.length < 1: continue
    for t in np.arange(0, seg.length, 3.0):
        p = seg.interpolate(t); items.append((dist(p.x, p.y, 1.2), 'post', (p.x, p.y), 'ex', False, None))
    items.append((dist(*seg.interpolate(seg.length / 2).coords[0], 2) + 30, 'wire', seg, 'ex', False, None))

def window_grid(a, b, z0, z1, col, w):
    ln = math.hypot(b[0] - a[0], b[1] - a[1])
    if ln < 4 or z1 - z0 < 3: return
    fl_ = int((z1 - z0 + 0.1) // 3)
    n = max(1, int(ln // 3.6)); step = ln / n
    for f_ in range(fl_):
        zb = z0 + f_ * 3 + 0.9; zt = zb + 1.4
        for i in range(n):
            t0 = (i * step + step / 2 - 0.6) / ln; t1 = (i * step + step / 2 + 0.6) / ln
            p0 = (a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0); p1 = (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)
            pts = [P(p0[0], p0[1], zb), P(p1[0], p1[1], zb), P(p1[0], p1[1], zt), P(p0[0], p0[1], zt)]
            if abs(pts[1][0] - pts[0][0]) < 3: continue
            d.polygon(pts, outline=col, width=w)

def person(u, v, kind, col):
    x, y = P(u, v, 0); s = FOC / max(1, v - VCAM)                       # px per metre at that depth
    hgt = 1.72 * s; hd = 0.11 * s
    d.ellipse([x - hd, y - hgt, x + hd, y - hgt + 2 * hd], outline=col, width=max(1, int(s * 0.03)), fill=WHITE)
    body = [(x - 0.22 * s, y - hgt + 2.2 * hd), (x + 0.22 * s, y - hgt + 2.2 * hd), (x + 0.17 * s, y - 0.85 * s), (x - 0.17 * s, y - 0.85 * s)]
    d.polygon(body, fill=WHITE, outline=col, width=max(1, int(s * 0.03)))
    d.line([(x - 0.08 * s, y - 0.85 * s), (x - 0.13 * s - (kind % 2) * 0.1 * s, y)], fill=col, width=max(1, int(s * 0.05)))
    d.line([(x + 0.08 * s, y - 0.85 * s), (x + 0.12 * s + (kind % 2) * 0.1 * s, y)], fill=col, width=max(1, int(s * 0.05)))

def tree(u, v, col):
    x, y = P(u, v, 0); s = FOC / max(1, v - VCAM); h = 4.6 * s; r = 2.3 * s
    d.line([(x, y), (x, y - h)], fill=(70, 70, 70), width=max(1, int(0.18 * s)))
    pts = []
    for t in np.linspace(0, 2 * math.pi, 26, endpoint=False):
        rr = r * (1 + 0.12 * math.sin(5 * t + u)); pts.append((x + rr * math.cos(t), y - h - 0.2 * r + 0.9 * rr * math.sin(t)))
    d.polygon(pts, fill=tint((153, 43, 42), 0.16) + (235,), outline=(190, 119, 119), width=max(1, int(0.06 * s)))
    for _ in range(int(6 + r / 6)):
        a_ = rng.uniform(0, 2 * math.pi); rr = rng.uniform(0, 0.7) * r; cx, cy = x + rr * math.cos(a_), y - h - 0.2 * r + 0.8 * rr * math.sin(a_); q = max(2, 0.18 * r)
        d.arc([cx - q, cy - q, cx + q, cy + q], 200, 340, fill=(190, 119, 119), width=max(1, int(0.04 * s)))

for _, typ, geo, kind, cut, info in sorted(items, key=lambda t: -t[0]):
    if typ == 'wall':
        a, b, z0, z1 = geo
        pts = [P(a[0], a[1], z0), P(b[0], b[1], z0), P(b[0], b[1], z1), P(a[0], a[1], z1)]
        if kind == 'ex':
            fill, line, wcol = (CUT_EX := (24, 22, 22)) if cut else WHITE, INK, (120, 120, 120)
        else:
            fill, line, wcol = (tuple(int(c * 0.55) for c in gcol) if cut else tint(gcol, 0.42)), tuple(int(c * 0.55) for c in gcol), tuple(int(c * 0.6) for c in gcol)
            if info and 'phase 2' in info: fill, wcol = tint(gcol, 0.14), tint(gcol, 0.4)
        d.polygon(pts, fill=fill, outline=line, width=2)
        if cut:
            for zf in np.arange(z0 + 3, z1, 3): d.line([P(a[0], a[1], zf), P(b[0], b[1], zf)], fill=WHITE, width=3)
        else: window_grid(a, b, z0, z1, wcol, 2)
    elif typ == 'roof':
        ring, z1 = geo
        d.polygon([P(x, y, z1) for x, y in ring], fill=(236, 236, 236) if kind == 'ex' else tint(gcol, 0.6), outline=INK if kind == 'ex' else tuple(int(c * 0.55) for c in gcol), width=2)
    elif typ == 'tree': tree(*geo, None)
    elif typ == 'person': person(*geo, INK if kind == 'ex' else tuple(int(c * 0.6) for c in gcol))
    elif typ == 'post':
        u, v = geo; d.line([P(u, v, 0), P(u, v, 2.5)], fill=INK, width=max(1, int(FOC / max(1, v) * 0.08)))
    elif typ == 'wire':
        seg = geo; pts = [seg.interpolate(t) for t in np.arange(0, seg.length + 0.1, 2)]
        for z in (2.5, 1.3): d.line([P(p.x, p.y, z) for p in pts], fill=INK, width=2)

# the cut through the ground: layers (topsoil, fill, gravel), the cut line
gy0, gy1 = P(CU0, VC, 0)[1], P(CU0, VC, -3)[1]
xa, xb = P(CU0 - 40, VC, 0)[0], P(CU1 + 40, VC, 0)[0]
d.rectangle([0, gy0, W, gy1], fill=(60, 60, 60))
for i, (z0, z1, col) in enumerate(((0, -0.6, (36, 36, 36)), (-0.6, -1.8, (90, 90, 90)), (-1.8, -3, (130, 130, 130)))):
    ya, yb = P(0, VC, z0)[1], P(0, VC, z1)[1]; d.rectangle([0, ya, W, yb], fill=col)
    for k in range(400):
        x = rng.uniform(0, W); y = rng.uniform(ya + 3, yb - 3); r = rng.uniform(1.5, 4.5) if i else 1.2
        d.ellipse([x - r, y - r, x + r, y + r], fill=(205, 205, 205, 120))
d.line([(0, gy0), (W, gy0)], fill=INK, width=6)

# group lines (acequia, street axes, inner fence)
for ln_, col, lab_ in glines:
    q = clipL(ln_)
    for seg in (q.geoms if hasattr(q, 'geoms') else [q]):
        if seg.is_empty or seg.length < 2: continue
        pts = [seg.interpolate(t) for t in np.arange(0, seg.length, 2)]
        for i in range(0, len(pts) - 1, 2): d.line([P(pts[i].x, pts[i].y, 0.05), P(pts[i + 1].x, pts[i + 1].y, 0.05)], fill=col, width=6)

# ---- the rules where they bind
labels = []
def label(p, t, col, dx, dy, size=32):
    labels.append((p, t, col, dx, dy, size))
kinds = {k for k, *_ in limits}
if 'ceil' in kinds:
    us = np.arange(CU0 - 30, CU1 + 30, 1.0)
    pts = [P(u, VC, ceil_at(u, VC)) for u in us if np.isfinite(ceil_at(u, VC))]
    d.line(pts, fill=C_CEIL, width=6)
    zc = ceil_at(EYE_U - 30, VC); t = [l for l in limits if l[0] == 'ceil'][0][2]
    label(P(EYE_U - 30, VC, zc), t + f'  ({zc:.0f} m above the ground here)', C_CEIL, -120, -160)
if 'view' in kinds:
    e = P(EYE_U, VC, 1.6); far = VMAX
    l_ = P(EYE_U - (far - VC) * math.tan(HALF), far, view_z(far)); r_ = P(EYE_U + (far - VC) * math.tan(HALF), far, view_z(far))
    d.polygon([e, l_, r_], fill=C_VIEW + (55,), outline=C_VIEW + (230,), width=3)
    m = mpt(109.2, 5.3); d.line([e, m], fill=C_VIEW, width=5)
    r = 14; d.ellipse([e[0] - r, e[1] - r, e[0] + r, e[1] + r], fill=C_VIEW, outline=WHITE, width=4)
    t = [l for l in limits if l[0] == 'view'][0][2]
    label(P(EYE_U, 260, view_z(260)), t, C_VIEW, 160, -260)
    for q, z0, z1, lab_ in vols:                                         # a block that rises through the plane: marked
        for qq_ in (q.geoms if hasattr(q, 'geoms') else [q]):
            if qq_.is_empty: continue
            if any(v_ > VC and abs(u_ - EYE_U) <= (v_ - VC) * math.tan(HALF) + 1 and z1 > view_z(v_) for u_, v_ in qq_.exterior.coords):
                c = P(qq_.centroid.x, qq_.centroid.y, z1 + 1.5); r = 20
                d.line([(c[0] - r, c[1] - r), (c[0] + r, c[1] + r)], fill=C_LIMIT, width=7); d.line([(c[0] - r, c[1] + r), (c[0] + r, c[1] - r)], fill=C_LIMIT, width=7)
for k, g, t in limits:
    if k == 'wall':
        a, b = g.coords[0], g.coords[-1]
        a = (a[0], max(a[1], VC + 0.5))
        d.polygon([P(a[0], a[1], 0), P(b[0], b[1], 0), P(b[0], b[1], 4), P(a[0], a[1], 4)], fill=C_LIMIT + (45,), outline=C_LIMIT, width=4)
        d.line([P(a[0], a[1], 0), P(b[0], b[1], 0)], fill=C_LIMIT, width=8)
        label(P(a[0], a[1] + 30, 4), t, C_LIMIT, 60, -260)
    if k == 'band':
        gpoly(g, C_LIMIT + (50,), C_LIMIT, 4, 0.05)
        label(P(5, 120, 0), t, C_LIMIT, 160, 120)

# labels on the additions (one per kind)
seen = set()
for q, z0, z1, lab_ in sorted(vols, key=lambda r: r[0].centroid.y if not r[0].is_empty else 0):
    if lab_ in seen or q.is_empty: continue
    seen.add(lab_); c = q.representative_point()
    if c.y < VC: continue
    label(P(c.x, max(VC + 1, c.y), z1), 'NEW · ' + lab_, tuple(int(x * 0.7) for x in gcol), (-160 if len(seen) % 2 else 200), -150 - 70 * len(seen))
for ln_, col, lab_ in glines:
    q = clipL(ln_)
    if not q.is_empty:
        p = q.interpolate(min(q.length, 90)); label(P(p.x, p.y, 0), 'NEW · ' + lab_, col, 140, 90)
for (x, y), t, col, dx, dy, size in labels:
    tx, ty = x + dx, y + dy; d.line([(x, y), (tx, ty)], fill=col, width=3); r = 8; d.ellipse([x - r, y - r, x + r, y + r], fill=col)
    f = fnt('b', size); tw = d.textlength(t, font=f); x0 = tx - tw - 14 if dx < 0 else tx - 14
    d.rectangle([x0, ty - size - 2, x0 + tw + 28, ty + 14], fill=WHITE, outline=col, width=3); d.text((x0 + 14, ty), t, font=f, fill=col, anchor='ls')

# ---- dimensions on the cut
def dim_h(u0, u1, y, text):
    x0, x1 = P(u0, VC, 0)[0], P(u1, VC, 0)[0]
    d.line([(x0, y), (x1, y)], fill=INK, width=2)
    for x in (x0, x1): d.line([(x - 10, y + 10), (x + 10, y - 10)], fill=INK, width=3); d.line([(x, y - 22), (x, y + 22)], fill=INK, width=2)
    d.text(((x0 + x1) / 2, y - 12), text, font=fnt('r', 28), fill=INK, anchor='ms')
yd = P(0, VC, -3)[1] + 70
sv = LineString([(-200, VC + 0.4), (200, VC + 0.4)]).intersection(Lstrip)
if not sv.is_empty:
    su = [c[0] for c in (sv.coords if sv.geom_type == 'LineString' else list(sv.geoms)[0].coords)]
    dim_h(min(su), max(su), yd, f'the strip {max(su) - min(su):.0f} m')
    dim_h(max(su), 0, yd, f'street + verge {0 - max(su):.0f} m')
for q, z0, z1, lab_ in vols:                                           # heights of the additions that are cut
    for qq_ in (q.geoms if hasattr(q, 'geoms') else [q]):
        if qq_.is_empty or qq_.bounds[1] > VC + 0.5: continue
        cs = LineString([(-300, VC + 0.3), (300, VC + 0.3)]).intersection(qq_)
        if cs.is_empty: continue
        u0 = min(c[0] for g_ in (cs.geoms if hasattr(cs, 'geoms') else [cs]) for c in g_.coords)
        x = P(u0, VC, 0)[0] - 30; ya, yb = P(u0, VC, 0)[1], P(u0, VC, z1)[1]
        d.line([(x, ya), (x, yb)], fill=INK, width=2)
        for y in (ya, yb): d.line([(x - 10, y + 10), (x + 10, y - 10)], fill=INK, width=3)
        d.text((x - 14, (ya + yb) / 2), f'{z1:.0f} m', font=fnt('b', 30), fill=INK, anchor='rm')

# ---- title, notes, key
d.rectangle([0, 0, W, 250], fill=(255, 255, 255, 215))
d.text((70, 120), NAME[GROUP], font=fnt('b', 92), fill=gcol if GROUP != 'today' else INK, anchor='ls')
d.text((72, 185), 'Section perspective A–A · north edge of the Armilla air base · looking ESE along Calle Santa Lucía to the Sierra Nevada',
       font=fnt('r', 32), fill=(90, 90, 90), anchor='ls')
y = 80
for t in notes: d.text((W - 70, y), t, font=fnt('b' if t == notes[0] else 'r', 32), fill=INK, anchor='rs'); y += 48
ky = H - 40
d.text((70, ky), 'Black line: what exists (Catastro, floors x 3 m) · black fill: cut' + ('' if GROUP == 'today' else ' · red: the group\'s additions (ours, schematic)') +
       ' · dark grey: flight ceiling · pale red: protected view · black: limit', font=fnt('r', 27), fill=INK, anchor='ls')
d.text((W - 70, ky), 'Windows schematic; ground flat; ridge schematic (Mulhacén, Veleta by bearing and height); people for scale.',
       font=fnt('r', 24), fill=(110, 110, 110), anchor='rs')
im.save(OUT, optimize=True); print('written', OUT)
