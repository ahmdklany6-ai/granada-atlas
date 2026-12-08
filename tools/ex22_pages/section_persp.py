"""Exercise 2.2 · a SECTION-PERSPECTIVE of an alternative for its masterplan sheet (owner, 8 Dec 2026: "these four alternatives we
made — we want to make them sections like the one circled in blue", with the Lviv board's SECTION 1-1 as the reference, to go under
the map of each A1 sheet in place of the key; inspiration only, nothing copied).

The cut runs west → east along SECT_Y (the same line as the model's section and the laser sections), across Las Gabias, the Río
Dílar, the whole planning area, the buffer, the train and the air base, looking north. In front: the cut — the ground band and the
buildings the line cuts (dark). Behind: everything north of the line in perspective, from an eye EYE_D m south of the line and
EYE_H m up, on the same horizontal scale as the map (1:5000 at the cut plane).

Where everything comes from — and what is an estimate:
  · the ground: the masterplan sheet itself (the owner's A1 sheet as sent, read back pixel by pixel on its 1:5000 map frame
    441200,4108430 + 2200 × 3220 m), reduced to its land covers (lawn, trees, paving, roads, fields, water) so labels and numbers drop out;
  · the alternative's new buildings: their footprints read off the same sheet (the blue-white roofs), so they are the sheet's
    schematic footprints at ±2 m; their HEIGHTS follow the alternative's own floor rule (alt_masterplan.py: housing 2 / 4–5 / 6–7
    floors, mixed-use front 3 / 5 / 7, halls and offices about 9 m, public buildings about 9 m) by the zone the sheet's land-use
    diagram gives at each building — an ESTIMATE, 3.2 m per floor, said on the drawing;
  · existing buildings: Catastro footprints and floors (data/ex22/frame_NW.json, 3 m per floor); outside that frame they are read
    off the sheet's grey roofs and drawn 2 floors high (ASSUMED, said on the drawing);
  · heights ×VEXAG (1.5, as on the model and the laser sections). New buildings light red, with SCHEMATIC windows (one per floor and
    4 m bay), shopfronts under the mixed-use front and clerestories on halls; trees schematic, one every 7 m where the sheet draws
    tree crowns. No cut is drawn (owner, 8 Dec: nothing cut): the buildings on the line stand as elevations on a grey ground band.
Usage: python3 tools/ex22_pages/section_persp.py <sheet.png> <alt key> <out.png> [frame_NW.json]
  alt key: municipalities | residents | farmers | investors (floor rule)   env FONT_DIR · DPI 300 · X0 441100 · X1 443200 ·
  SECT_Y 4110205 · EYE_D 900 · EYE_H 200 · DEPTH 900 · VEXAG 1.5 · WIDTH_MM 420 (the slot under the map)
Writes <out.png> (white background, true size at DPI) and <out>.pdf. Not part of the site or of the tests."""
import os, sys, math
import numpy as np
from shapely.geometry import Polygon, LineString, box, Point
from shapely.ops import unary_union
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import west_design as wd

SHEET, ALT, OUT = sys.argv[1:4]
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
FRAME = sys.argv[4] if len(sys.argv) > 4 else os.path.join(ROOT, 'data/ex22/frame_NW.json')
E = lambda k, d: float(os.environ.get(k, d))
DPI, X0, X1, SY = E('DPI', 300), E('X0', 441100), E('X1', 443200), E('SECT_Y', 4110205)
ED, EH, DEPTH, VEX, WMM = E('EYE_D', 900), E('EYE_H', 200), E('DEPTH', 900), E('VEXAG', 1.5), E('WIDTH_MM', 420)
EX = (X0 + X1) / 2
RULE = {'municipalities': ('mid', 5), 'residents': ('mid', 5), 'farmers': ('low', 3), 'investors': ('high', 7)}[ALT]
FL = 3.2

# ---------------------------------------------------------------- the sheet and its map frame
im = Image.open(SHEET).convert('RGB')
if im.size != (1446, 2048): im = im.resize((1446, 2048), Image.LANCZOS)
A = np.asarray(im).astype(int)
FX0, FY0, FW, FH = 441200.0, 4108430.0, 2200.0, 3220.0
U0, U1, V1 = 31.0, 1101.0, 1658.0                       # the map frame's border on the sheet (px)
K = (U1 - U0) / FW
to_px = lambda x, y: (U0 + (x - FX0) * K, V1 - (y - FY0) * K)
to_m = lambda u, v: (FX0 + (u - U0) / K, FY0 + (V1 - v) / K)
# the land-use diagram (right column): a smaller copy of the same map, 0.1063 px per m (fixed on the river park's west edge and
# the base boundary along the line, and on the planning area's north and south edges)
mini = lambda x, y: (1165 + (x - 441420) * 0.1063, 1194 - (y - 4110387) * 0.1063)
r_, g_, b_ = A[..., 0], A[..., 1], A[..., 2]


def zone(x, y):
    u, v = mini(x, y); u, v = int(round(u)), int(round(v))
    r, g, b = A[v, u]
    if r > 205 and b > 175 and b < r - 18 and g > 200: return 'buffer'
    if r < 100 and g < 45: return 'square'
    if b > r + 12 and r > 135: return 'housing'
    if b > r + 15: return 'civic'
    if r > 140 and g < 90: return 'mixed'
    if r > g + 30 and r < 140: return 'work'
    if r > 185 and g > 165 and b < g - 30: return 'farm'
    if r > 120 and g > 110 and b < g - 20: return 'green'
    return 'other'


def mask_polys(m, min_area, open_px=1):
    """a pixel mask → polygons in metres (runs per row, unioned), opened by open_px to drop thin lines"""
    boxes = []
    for v in range(m.shape[0]):
        row = m[v]
        if not row.any(): continue
        d = np.diff(np.concatenate([[0], row.astype(int), [0]]))
        for s, e in zip(np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]): boxes.append(box(s, v, e, v + 1))
    g = unary_union(boxes)
    if open_px: g = g.buffer(-open_px, join_style=2).buffer(open_px, join_style=2)
    out = []
    for q in getattr(g, 'geoms', [g]):
        if q.geom_type != 'Polygon' or q.is_empty: continue
        q = Polygon([to_m(*c) for c in q.exterior.coords], [[to_m(*c) for c in r.coords] for r in q.interiors]).simplify(1.2)
        if q.area >= min_area: out.append(q)
    return out


D = wd.load(FRAME)
NWF = box(*D['FR'].bounds)
# the planning area: what the land-use diagram colours (not green / other), plus the parks inside, east of the river
ROI = box(441300, SY, X1 + 200, SY + DEPTH)
newm = (b_ - r_ >= 5) & (r_ >= 215) & (g_ >= r_)
lo_u, lo_v = to_px(ROI.bounds[0], ROI.bounds[3]); hi_u, hi_v = to_px(ROI.bounds[2], ROI.bounds[1])
win = np.zeros_like(newm); win[int(max(lo_v, 0)):int(hi_v) + 2, int(max(lo_u, U0)):int(min(hi_u, U1))] = True
# the train line along the planning area's north edge (today's fence there, extended east); the land-use diagram is too coarse
# to tell the mixed-use front (MIXED_D m deep: one band along the train; the investors' double row is deeper) from the row behind it
_a, _b = (441478.7, 4110336.2), (442449.0, 4110561.4)
_k = 2000 / math.dist(_a, _b)
TRAIN = LineString([_a, (_a[0] + (_b[0] - _a[0]) * _k, _a[1] + (_b[1] - _a[1]) * _k)])
MIXED_D = 200.0 if ALT == 'investors' else 45.0
NEW = []
for q in mask_polys(newm & win, 60):
    c = q.representative_point(); z = zone(c.x, c.y)
    if z == 'mixed' and TRAIN.distance(c) > MIXED_D: z = 'housing'
    if z in ('other', 'buffer') and q.area < 150: continue
    hole = len(q.interiors) > 0
    mrr = q.minimum_rotated_rectangle; rect = q.area / max(mrr.area, 1)
    house, mfl = RULE
    if z == 'mixed': fl, kind = mfl, 'mixed'
    elif z == 'work': fl, kind = 9.0 / FL, 'work'
    elif z == 'civic': fl, kind = 9.0 / FL, 'civic'
    elif house == 'low': fl, kind = 2, 'housing'
    elif house == 'high': fl, kind = (7 if hole else 6), 'housing'
    else: fl, kind = (4 if (rect > 0.85 and not hole and q.area > 300) else 5), 'housing'
    if z == 'housing' and house != 'low' and q.area < 450 and rect > 0.8 and q.distance(D['river']) < 150: fl = 4   # point houses by the river park
    NEW.append(dict(g=q, h=fl * FL, kind=kind, new=True))
# existing: Catastro inside frame_NW, the sheet's grey roofs elsewhere (2 floors assumed)
OLD = []
for g, b in D['blds']:
    for q in getattr(g, 'geoms', [g]):
        if q.geom_type == 'Polygon' and q.intersects(ROI) and q.area > 15:
            OLD.append(dict(g=q, h=(b.get('lv') or 1) * 3.0, kind='old', new=False, src='catastro'))
grey = (abs(r_ - g_) < 4) & (abs(g_ - b_) < 4) & (r_ >= 214) & (r_ <= 229)
NEWU = unary_union([n['g'] for n in NEW]).buffer(4) if NEW else Polygon()
for q in mask_polys(grey & win, 30, open_px=1.5):
    if q.intersects(NWF.buffer(-5)) or q.intersects(NEWU): continue
    w_ = q.minimum_rotated_rectangle; ex = w_.exterior.coords
    a_, b2 = math.dist(ex[0], ex[1]), math.dist(ex[1], ex[2])
    if q.area > 4000 or min(a_, b2) < 5 or max(a_, b2) / max(min(a_, b2), 1) > 8: continue      # roads and big merged areas
    OLD.append(dict(g=q, h=6.0, kind='old', new=False, src='sheet'))
print('%s: %d new buildings (%s), %d existing (%d Catastro, %d read off the sheet)' % (ALT, len(NEW),
      ', '.join('%s %d' % (k, sum(1 for n in NEW if n['kind'] == k)) for k in ('housing', 'mixed', 'work', 'civic')),
      len(OLD), sum(1 for o in OLD if o['src'] == 'catastro'), sum(1 for o in OLD if o['src'] == 'sheet')))

# ---------------------------------------------------------------- projection (picture plane = the cut, metres)
def P(x, y, z):
    t = ED / (y - SY + ED)
    return EX + (x - EX) * t, EH + (z * VEX - EH) * t

S = WMM / (X1 - X0)                                    # mm per metre in the picture plane (1:5000 at 420 mm)
PXM = DPI / 25.4
SOIL = 14.0                                            # m of ground band under the cut line
ZTOP = P(EX, SY + DEPTH, 0)[1] + 4
HL_MM, HB_MM = 16.0 if True else 0, 15.0                              # room for labels above and below
W_PX = int(round(WMM * PXM)); PIC_H = (ZTOP + SOIL) * S
H_PX = int(round((HL_MM + PIC_H + HB_MM) * PXM))
SS = 2                                                 # supersampling of the picture
def T(X, Z, ss=1): return ((X - X0) * S * PXM * ss, (HL_MM + (ZTOP - Z) * S) * PXM * ss)

# ---- the ground: the sheet reduced to its land covers, seen in perspective
cov = np.zeros(A.shape[:2], np.uint8)                  # 0 white ground
CLS = [(1, (r_ < 150) & (g_ > r_ + 15) & (g_ > b_ + 10)),                      # tree crowns (dark green dots)
       (2, (g_ > r_ + 8) & (g_ > b_ + 12) & (r_ >= 150)),                       # lawns, gardens, parks
       (3, (r_ > g_ + 6) & (r_ > 215) & (b_ > 200)),                            # pale pink paving
       (4, (abs(r_ - g_) < 5) & (abs(g_ - b_) < 5) & (r_ > 190) & (r_ < 236)),  # roads, yards, grey roofs
       (5, (b_ > r_ + 25) & (r_ < 150)),                                        # water
       (6, (r_ > b_ + 25) & (g_ > b_ + 15) & (r_ > 170) & (g_ > 170)),          # fields (khaki / straw)
       (7, (b_ - r_ >= 5) & (r_ >= 215) & (g_ >= r_))]                          # new roofs (hidden under the volumes)
for k, m in CLS: cov[m & (cov == 0)] = k
covi = Image.fromarray(cov).filter(ImageFilter.ModeFilter(5))                  # labels, numbers and thin lines drop out
cov = np.asarray(covi)
PAL = np.array([(250, 249, 245), (150, 172, 128), (205, 220, 188), (240, 222, 216), (226, 224, 220), (150, 186, 212),
                (226, 222, 190), (226, 224, 220)], float)
FOG = np.array((252, 251, 248), float)
gw, gh = W_PX * SS, int(round((HL_MM + ZTOP * S) * PXM * SS))
Xs = X0 + (np.arange(gw) + 0.5) / (S * PXM * SS)
Zs = ZTOP - ((np.arange(gh) + 0.5) / (PXM * SS) - HL_MM) / S
pic = np.tile(np.array((255, 255, 255), float), (gh, gw, 1))
for j in range(gh):
    Z = Zs[j]
    if Z <= 0 or Z >= EH: continue
    t = 1 - Z / EH; y = SY + ED * (1 / t - 1)
    if y > SY + DEPTH: continue
    x = EX + (Xs - EX) / t
    u, v = to_px(x, y)
    ok = (u >= U0) & (u < U1 - 1) & (v >= 92) & (v < V1)
    ui = np.clip(u.astype(int), 0, A.shape[1] - 1); vi = int(np.clip(v, 0, A.shape[0] - 1))
    c = PAL[cov[vi, ui]]
    f = np.clip((y - SY) / DEPTH, 0, 1) ** 1.6 * 0.75                       # haze with depth
    c = c * (1 - f) + FOG * f
    c[~ok] = (255, 255, 255)
    pic[j] = c
img = Image.fromarray(np.vstack([pic, np.full((H_PX * SS - gh, gw, 3), 255.0)]).astype(np.uint8))
dr = ImageDraw.Draw(img)

# ---- trees: one every TREE_GRID m where the sheet draws tree crowns (the sheet's trees are schematic, so are these)
TG = E('TREE_GRID', 7.0)
treem = (r_ < 150) & (g_ > r_ + 15) & (g_ > b_ + 10)
TREES = []
for j, y in enumerate(np.arange(SY + 3, SY + DEPTH, TG)):
    xs_ = np.arange(X0 - 400 + (TG / 2 if j % 2 else 0), X1 + 400, TG)
    u, v = to_px(xs_, y)
    ok = (u >= U0) & (u < U1 - 1) & (v >= 92) & (v < V1)
    for x, uu in zip(xs_[ok], u[ok]):
        if treem[int(v), int(uu)]: TREES.append((x, y))
NEWB = unary_union([n['g'] for n in NEW]).buffer(2) if NEW else Polygon()
from shapely import prepared
_nb = prepared.prep(NEWB)
TREES = [(x, y) for x, y in TREES if not _nb.contains(Point(x, y))]

# ---- the volumes and the trees, far to near: walls facing the eye (with their windows), then the roof
INK = (40, 38, 36); RED = (153, 43, 42)
def shade(base, nx, ny):
    l = 0.80 + 0.20 * max(0, -ny / math.hypot(nx, ny) * 0.8 + nx / math.hypot(nx, ny) * 0.35)
    return tuple(int(c * l) for c in base)
items = []
for o in OLD + NEW:
    g = o['g'].intersection(box(X0 - 600, SY, X1 + 600, SY + DEPTH))
    for q in getattr(g, 'geoms', [g]):
        if q.geom_type == 'Polygon' and q.area > 8: items.append((q.bounds[1], 'b', q, o))
for x, y in TREES: items.append((y - 2, 't', (x, y), None))
items.sort(key=lambda v: -v[0])
lw = max(1, int(0.06 * PXM * SS))
def wpt(ax, ay, bx, by, s_, z): return T(*P(ax + (bx - ax) * s_, ay + (by - ay) * s_, z), SS)
STYLE = os.environ.get('STYLE', ALT)
# each alternative its own (schematic) building language, so the four read apart (owner, 8 Dec 2026: "make the buildings' shapes a
# little different so there is a difference between the alternatives"): municipalities — flat roofs, tall windows, a darker plinth;
# residents — green roofs and balconies on the sunny side; farmers — pitched tiled roofs; investors — ribbon glazing and a dark
# cornice. None of this is in the data: it illustrates each alternative's character.
def windows(ax, ay, bx, by, h, kind, col, gl, nx, ny, base):
    """schematic windows on one wall: one per floor of FL m and per bay (no window data), in the alternative's style"""
    Lw = math.dist((ax, ay), (bx, by)); bay = 6.0 if STYLE == 'farmers' else 4.0; n = max(1, int(Lw / bay))
    wpx = abs(wpt(ax, ay, bx, by, 0.7 / n, 0)[0] - wpt(ax, ay, bx, by, 0.3 / n, 0)[0])
    nf = max(1, int(round(h / FL)))
    Q = lambda s0, s1, z0, z1, c, ol=None: dr.polygon([wpt(ax, ay, bx, by, s0, z0), wpt(ax, ay, bx, by, s1, z0),
                                                      wpt(ax, ay, bx, by, s1, z1), wpt(ax, ay, bx, by, s0, z1)], fill=c, outline=ol)
    if wpx < 1.6:                                                         # too small to read: floor lines only
        for k in range(1, nf):
            dr.line([wpt(ax, ay, bx, by, 0, k * FL), wpt(ax, ay, bx, by, 1, k * FL)], fill=col, width=1)
        return
    if kind == 'work':
        if STYLE == 'investors': Q(0.02, 0.98, h - 3.4, h - 1.0, gl)
        else:
            for i in range(n): Q((i + .12) / n, (i + .88) / n, h - 3.2, h - 1.4, col)
        return
    if STYLE == 'municipalities' and kind != 'civic':
        Q(0, 1, 0, min(FL, h), tuple(int(c * 0.88) for c in base))              # plinth
    for k in range(nf):
        if kind == 'mixed' and k == 0:                                      # shopfront
            for i in range(n): Q((i + .06) / n, (i + .94) / n, 0.3, 3.0, gl)
            continue
        if STYLE == 'investors':                                            # ribbon glazing
            Q(0.015, 0.985, k * FL + 1.0, k * FL + 2.4, gl); continue
        z0, z1, s0, s1 = k * FL + 0.9, k * FL + 2.3, 0.28, 0.72
        if STYLE == 'municipalities': z0, z1, s0, s1 = k * FL + 0.5, k * FL + 2.7, 0.36, 0.64
        if STYLE == 'farmers': z0, z1, s0, s1 = k * FL + 0.9, k * FL + 2.2, 0.38, 0.62
        if kind == 'civic': z0, z1, s0, s1 = k * FL + 0.6, k * FL + 2.7, 0.1, 0.9
        for i in range(n): Q((i + s0) / n, (i + s1) / n, z0, z1, col)
    if STYLE == 'residents' and -ny / max(math.hypot(nx, ny), 1e-9) > 0.55:   # balconies on the sunny (south) side
        for k in range(1, nf):
            for i in range(0, n, 1):
                Q((i + .1) / n, (i + .9) / n, k * FL - 0.15, k * FL + 1.0, (250, 244, 240), col)
    if STYLE == 'investors': Q(0, 1, h - 0.7, h, col)                       # cornice
def gable(q, h, line, mix, wall):
    """a pitched roof on the footprint's minimum rectangle, ridge along its long side (farmers)"""
    m = list(q.minimum_rotated_rectangle.exterior.coords)[:4]
    if math.dist(m[0], m[1]) < math.dist(m[1], m[2]): m = m[1:] + m[:1]
    c0, c1, c2, c3 = m
    rh = min(4.0, 0.3 * math.dist(c1, c2))
    r0 = ((c0[0] + c3[0]) / 2, (c0[1] + c3[1]) / 2); r1 = ((c1[0] + c2[0]) / 2, (c1[1] + c2[1]) / 2)
    faces = [([c0, c1], [r1, r0]), ([c3, c2], [r1, r0])]
    TILE = (190, 116, 94)
    def tp(pt, z): return T(*P(pt[0], pt[1], z), SS)
    polys_ = [(min(c0[1], c1[1]), [tp(c0, h), tp(c1, h), tp(r1, h + rh), tp(r0, h + rh)], mix(TILE)),
              (min(c3[1], c2[1]), [tp(c3, h), tp(c2, h), tp(r1, h + rh), tp(r0, h + rh)], mix(tuple(int(c * 0.86) for c in TILE))),
              ((c0[1] + c3[1]) / 2, [tp(c0, h), tp(c3, h), tp(r0, h + rh)], mix(shade(wall, 0, -1))),
              ((c1[1] + c2[1]) / 2, [tp(c1, h), tp(c2, h), tp(r1, h + rh)], mix(shade(wall, 0, -1)))]
    for _, pts, colr in sorted(polys_, key=lambda v: -v[0]): dr.polygon(pts, fill=colr, outline=line, width=lw)
fogmix = lambda c, f: tuple(int(a * (1 - f) + b * f) for a, b in zip(c, FOG))
for y0, typ, q, o in items:
    f = np.clip((y0 - SY) / DEPTH, 0, 1) ** 1.6 * 0.75
    mix = lambda c: fogmix(c, f)
    if typ == 't':
        x, y = q; t = ED / (y - SY + ED); hh = 8.0; rr = 2.6 * t * S * PXM * SS
        bx_, bz_ = T(*P(x, y, 0), SS); cx_, cz_ = T(*P(x, y, hh * 0.62), SS)
        dr.line([(bx_, bz_), (cx_, cz_)], fill=mix((120, 104, 88)), width=max(1, int(rr * 0.18)))
        dr.ellipse([cx_ - rr, cz_ - rr * 1.15, cx_ + rr, cz_ + rr * 1.15], fill=mix((150, 172, 122)), outline=mix((108, 128, 88)), width=1)
        continue
    h = o['h']; new = o['new']
    if new:
        roof, wall, line = mix((248, 230, 226)), (238, 204, 197), mix((112, 52, 48))
        win, glass = mix((104, 92, 96)), mix((92, 104, 116))
        if STYLE == 'residents': roof = mix((190, 208, 162))                       # green roofs
        if STYLE == 'municipalities': roof = mix((236, 224, 220))
        if STYLE == 'investors': roof, glass = mix((232, 226, 224)), mix((150, 168, 186))
    else:
        roof, wall, line = mix((238, 236, 232)), (224, 221, 216), mix((172, 168, 162))
        win = glass = None
    cs = list(q.exterior.coords)
    if not Polygon(cs).exterior.is_ccw: cs = cs[::-1]
    for (ax, ay), (bx, by) in zip(cs, cs[1:]):
        nx, ny = by - ay, -(bx - ax)
        mx, my = (ax + bx) / 2 - EX, (ay + by) / 2 - (SY - ED)
        if nx * mx + ny * my < 0:
            quad = [T(*P(ax, ay, 0), SS), T(*P(bx, by, 0), SS), T(*P(bx, by, h), SS), T(*P(ax, ay, h), SS)]
            dr.polygon(quad, fill=mix(shade(wall, nx, ny)), outline=line, width=lw if new else 1)
            if new: windows(ax, ay, bx, by, h, o['kind'], win, glass, nx, ny, mix(shade(wall, nx, ny)))
    if new and STYLE == 'farmers' and not q.interiors and q.area / max(q.minimum_rotated_rectangle.area, 1) > 0.8:
        gable(q, h, line, mix, wall); continue
    dr.polygon([T(*P(x, y, h), SS) for x, y in cs], fill=roof, outline=line, width=lw if new else 1)
    if new and STYLE == 'municipalities':                                  # parapet
        dr.line([T(*P(x, y, h), SS) for x, y in cs], fill=line, width=lw * 2)
    for r in q.interiors:                                                  # courtyards: the far inner walls show
        rc = list(r.coords)
        dr.polygon([T(*P(x, y, h), SS) for x, y in rc], fill=mix(shade(wall, 0, 1)), outline=line, width=lw if new else 1)

# ---- the ground band (no cut drawn: the buildings on the line stand as elevations, as on the reference board)
L = LineString([(X0 - 10, SY), (X1 + 10, SY)])
_t, _b = T(X0, 0, SS), T(X1, -SOIL, SS)
for k in range(int(_b[1] - _t[1]) + 1):
    c = int(178 + 52 * k / max(1, _b[1] - _t[1]))
    dr.line([(_t[0], _t[1] + k), (_b[0], _t[1] + k)], fill=(c, c - 1, c - 3))
cut_new, cut_old = [], []                                          # what stands on the line, for the labels
for o in OLD + NEW:
    seg = o['g'].intersection(L)
    for s in getattr(seg, 'geoms', [seg]):
        if s.geom_type == 'LineString' and s.length > 1.5:
            a_, b2 = sorted([s.coords[0][0], s.coords[-1][0]])
            (cut_new if o['new'] else cut_old).append((a_, b2, o))
rx = [p.x for p in getattr(D['river'].intersection(L), 'geoms', [D['river'].intersection(L)]) if hasattr(p, 'x')]
dr.line([T(X0, 0, SS), T(X1, 0, SS)], fill=(120, 116, 110), width=max(1, int(0.12 * PXM * SS)))
img = img.resize((W_PX, H_PX), Image.LANCZOS)
dr = ImageDraw.Draw(img)

# ---------------------------------------------------------------- labels (from the sheet's land-use diagram along the line)
FD = os.environ.get('FONT_DIR', '')
def font(w, mm):
    for ext in ('.ttf', '.woff'):
        p = os.path.join(FD, 'IBMPlexSans-%s%s' % (w, ext))
        if os.path.exists(p): return ImageFont.truetype(p, int(mm * PXM))
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', int(mm * PXM))
F_T, F_L, F_S = font('SemiBold', 3.2), font('Regular', 1.9), font('Regular', 1.5)
px = lambda x: (x - X0) * S * PXM
ytop = lambda Z: (HL_MM + (ZTOP - Z) * S) * PXM
yg = ytop(0); yb = ytop(-SOIL)
# zones along the line
xs = np.arange(X0, X1, 4.0); zs = [zone(x, SY) for x in xs]
runs = []
for x, z in zip(xs, zs):
    if runs and runs[-1][2] == z: runs[-1][1] = x + 4
    else: runs.append([x, x + 4, z])
fx = [p.x for p in getattr(D['fence'].intersection(L), 'geoms', [D['fence'].intersection(L)]) if hasattr(p, 'x')]
NAMES = {'housing': 'housing', 'mixed': 'mixed use', 'work': {'farmers': 'agri-food hub', 'investors': 'business park',
         'residents': 'workshops', 'municipalities': 'employment'}[ALT], 'civic': 'public facilities', 'green': 'parks + green link',
         'farm': 'farmland: fields + orchards', 'square': {'farmers': 'market square', 'investors': 'central plaza',
         'residents': 'neighbourhood square', 'municipalities': 'civic square'}[ALT]}
below = []
for a_, b2, z in runs:
    if b2 - a_ < 40 or z in ('other', 'buffer'): continue
    below.append(((a_ + b2) / 2, NAMES.get(z, z), a_, b2))
# the planning area's east edge on the line (end of the coloured zones) and the west tip
inside = [r for r in runs if r[2] not in ('other', 'buffer')]
pa0, pa1 = (min(r[0] for r in inside), max(r[1] for r in inside)) if inside else (X0, X1)
if rx: below.append((rx[0], 'Río Dílar + linear river park', rx[0] - 1, rx[0] + 1))
below.append(((X0 + (rx[0] if rx else pa0)) / 2, 'Las Gabias (existing)', X0, rx[0] if rx else pa0))
below.append(((pa1 + X1) / 2 + 40, 'buffer · train · air base (stays active)', pa1, X1))
def label_row(items, y0, up):
    items = sorted(items); placed = []
    for x, txt, a_, b2 in items:
        w = dr.textlength(txt, font=F_L); lx = px(x) - w / 2
        lx = min(max(lx, 2), W_PX - w - 2); row = 0
        while any(r == row and not (lx > e + 12 or lx + w < s - 12) for s, e, r in placed): row += 1
        placed.append((lx, lx + w, row))
        ty = y0 - (row + 1) * 2.6 * PXM if up else y0 + row * 2.6 * PXM + 0.6 * PXM
        dr.text((lx, ty), txt, font=F_L, fill=INK)
        if b2 - a_ > 2:                                                     # a bracket under the run
            yy = yb + 0.8 * PXM
            dr.line([(px(a_) + 3, yy), (px(b2) - 3, yy)], fill=(150, 146, 140), width=2)
    return placed
label_row([(x, t, a_, b2) for x, t, a_, b2 in below], yb + 1.8 * PXM, False)
# above: what stands on the line — new building groups with their floors (estimate) and existing homes
above = []
groups = sorted(cut_new, key=lambda c: c[0])
gi = []
for a_, b2, o in groups:
    if gi and a_ - gi[-1][1] < 130 and gi[-1][2] == o['kind']: gi[-1][1] = b2; gi[-1][3].append(o['h'])
    else: gi.append([a_, b2, o['kind'], [o['h']]])
for a_, b2, k, hs in gi:
    f0, f1 = round(min(hs) / FL), round(max(hs) / FL)
    fl = ('%d floors' % f0 if f0 == f1 else '%d–%d floors' % (f0, f1)) if k in ('housing', 'mixed') else '≈ 9 m'
    above.append(((a_ + b2) / 2, '%s · %s' % ({'housing': 'new homes', 'mixed': 'mixed-use front', 'work': NAMES['work'],
                                                'civic': 'public building'}[k], fl), a_, b2))
# behind the line: the mixed-use front by the train, the work buildings, the existing town (projected anchor points)
def behind(kind, txt):
    gs = [n for n in NEW if n['kind'] == kind and n['g'].centroid.y > SY + 20 and X0 + 50 < n['g'].centroid.x < X1 - 50]
    if not gs: return
    gs.sort(key=lambda n: -n['g'].area); n = gs[0]; c = n['g'].centroid
    Xp, Zp = P(c.x, c.y, n['h'])
    hs = sorted({round(m['h'] / FL) for m in gs})
    fl = ('%d floors' % hs[0] if len(hs) == 1 else '%d–%d floors' % (hs[0], hs[-1])) if kind in ('mixed', 'housing') else '≈ 9 m'
    above.append((Xp, '%s · %s (behind)' % (txt, fl), Xp, Xp, Zp))
behind('mixed', 'mixed-use front along the train'); behind('work', NAMES['work'])
if not any(n['kind'] == 'civic' for a_, b2, n in cut_new): behind('civic', 'public building')
_cz = P(441330, 4111000, 9)
above.append((_cz[0], 'Churriana de la Vega (existing)', _cz[0], _cz[0], _cz[1]))
above = [a + (None,) if len(a) == 4 else a for a in above]
placed = []
for x, txt, a_, b2, zb in sorted(above):
    w = dr.textlength(txt, font=F_L); lx = min(max(px(x) - w / 2, 2), W_PX - w - 2); row = 0
    while any(r == row and not (lx > e + 12 or lx + w < s - 12) for s, e, r in placed): row += 1
    placed.append((lx, lx + w, row)); ty = (5.2 + row * 2.6) * PXM
    dr.text((lx, ty), txt, font=F_L, fill=INK)
    top = ytop(zb) if zb is not None else (min(ytop(o_['h'] * VEX) for a2, b3, o_ in cut_new if a_ <= a2 <= b2) if cut_new else yg)
    dr.line([(px(x), ty + 2.3 * PXM), (px(x), top - 0.6 * PXM)], fill=INK, width=2)
# title, scale and the honest note
dr.text((0, 0.2 * PXM), 'SECTION A–A', font=F_T, fill=INK)
dr.text((dr.textlength('SECTION A–A', font=F_T) + 3 * PXM, 1.2 * PXM),
        'west → east along the model\'s section line, looking north', font=F_S, fill=(110, 106, 100))
note = ('New buildings (light red): footprints read off this sheet (±2 m), heights ESTIMATED from the alternative\'s floor rule, 3.2 m per '
        'floor; windows, shopfronts, roofs, balconies and trees schematic — each alternative its own building style (no such data). Existing (grey): Catastro floors, outside its frame 2 floors '
        'assumed. Heights ×%.1f.' % VEX)
dr.text((0, H_PX - 2.2 * PXM), note, font=F_S, fill=(110, 106, 100))
# scale bar 0–100–200 m at the cut plane
sx0 = W_PX - px(X0 + 250) + px(X0); yy = H_PX - 4.8 * PXM
for i, (a_, b2) in enumerate(((0, 100), (100, 200))):
    dr.rectangle([sx0 + a_ * S * PXM, yy, sx0 + b2 * S * PXM, yy + 0.9 * PXM], fill=INK if i == 0 else 'white', outline=INK, width=2)
for v in (0, 100, 200): dr.text((sx0 + v * S * PXM, yy - 2.2 * PXM), '%d' % v + (' m' if v == 200 else ''), font=F_S, fill=INK, anchor='ma')
img.save(OUT, dpi=(DPI, DPI))
img.save(OUT[:-4] + '.pdf', resolution=DPI)
print('%.0f x %.1f mm at %d dpi → %s' % (WMM, H_PX / PXM, DPI, OUT))
