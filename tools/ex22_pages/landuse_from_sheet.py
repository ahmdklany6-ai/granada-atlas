"""Exercise 2.2 · the LAND-USE (programme) diagram of an alternative, redrawn large and sharp (owner, 9 Dec 2026: "this is what I meant
by the programme" — showing the small land-use diagram of the masterplan sheet).

The masterplan sheets (alt_masterplan.py) carry the land-use diagram only as a small picture in their right-hand column, and the
geometry they were drawn from is no longer at hand. This script READS THE ZONES BACK from that small diagram on the owner's sheet
(≈ 9.4 m per pixel): each pixel is given the zone whose key colour it is nearest to, edge pixels between two zones go to the nearer
zone, and each zone is traced and straightened (±ZONE_TOL m). Nothing is added or moved — the zones are as accurate as the small
diagram (about ±5 m). The base is drawn fresh from the site's own open data: OpenStreetMap buildings (data/vec/buildings), the Río
Dílar (data/vec/water.json) and the air base outline (data/vec/base_edge.json); the runway axis (dashed) is read from the diagram.

Usage: python3 tools/ex22_pages/landuse_from_sheet.py <sheet.png> <alternative> <out.png>
  alternative: municipalities | residents | farmers | investors   env FONT_DIR · MPP (metres per output pixel, default 1.0) · ZONE_TOL 8 · PURE 18 (colour distance) · SIGMA 1.1 (px of the small diagram) · MIN_PIECE 1500 m² · NEWB x0,y0,x1,y1 (the new base boundary, to give every alternative the same one) · DUMP <json>
Writes <out>.png (254 dpi at MPP 1 → 1:10,000) and prints the measured area of each zone and of the planning area.
Not part of the site or of the tests."""
import json, os, sys, math, glob
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
from shapely.geometry import shape, Polygon, MultiPolygon, LineString, box
from shapely.ops import unary_union
import shapely
from pyproj import Transformer

SHEET, ALT, OUT = sys.argv[1:4]
OUT = os.path.splitext(OUT)[0]
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
FD = os.environ.get('FONT_DIR', '')
MPP = float(os.environ.get('MPP', 1.0)); PURE = float(os.environ.get('PURE', 18)); ZONE_TOL = float(os.environ.get('ZONE_TOL', 8.0))

# ---- the small diagram on the sheet: sheet px = (1165 + (x − 441420)·S, 1194 − (y − 4110387)·S), on the sheet scaled to 1446 × 2048
S_ = 0.1063; U0, V0, XA, YA = 1165.0, 1194.0, 441420.0, 4110387.0
FR = (441050.0, 4108300.0, 443750.0, 4111864.0)                     # the diagram's frame (m), as alt_masterplan.py DFRAME
to_m = lambda u, v: (XA + (u - U0) / S_, YA - (v - V0) / S_)

# ---- the key, as on the sheets (alt_landuse.py KEY); names per alternative as in each sheet's legend
COL = {'housing': (169, 192, 203), 'mixed': (153, 43, 42), 'civic': (79, 110, 128), 'square': (90, 29, 34), 'work': (116, 54, 45),
       'park': (164, 146, 80), 'agri': (191, 176, 101), 'river': (83, 70, 28)}
NAMES = {
    'municipalities': ('Alternative 1 · Municipalities', {'work': 'employment'}),
    'residents': ('Alternative 2 · Residents', {'work': 'workshops + small business'}),
    'farmers': ('Alternative 3 · Farmers', {'work': 'agri-food hub', 'agri': 'farmland'}),
    'investors': ('Alternative 4 · Investors', {'work': 'business park'}),
}
TITLE, OWN = NAMES[ALT]
LABEL = {'housing': 'housing', 'mixed': 'mixed use', 'civic': 'public', 'square': 'square', 'work': 'employment', 'park': 'parks',
         'agri': 'farmland', 'river': 'river park', 'buffer': 'buffer'}
LABEL.update(OWN)
CLASSES = ['housing', 'mixed', 'civic', 'square', 'work', 'park', 'agri', 'river', 'buffer']

# ---------------------------------------------------------------- read the zones back from the small diagram
im = Image.open(SHEET).convert('RGB')
if im.size != (1446, 2048): im = im.resize((1446, 2048), Image.LANCZOS)
u0, v0 = int(U0 + (FR[0] - XA) * S_), int(V0 - (FR[3] - YA) * S_)
u1, v1 = int(math.ceil(U0 + (FR[2] - XA) * S_)), int(math.ceil(V0 - (FR[1] - YA) * S_))
a = np.asarray(im.crop((u0, v0, u1, v1))).astype(float)
h, w = a.shape[:2]
pal = np.array([COL[c] for c in CLASSES[:-1]], float)
d = np.sqrt(((a[:, :, None, :] - pal[None, None]) ** 2).sum(-1))
lab = d.argmin(-1); best = d.min(-1)
r_, g_, b_ = a[..., 0], a[..., 1], a[..., 2]
buf = (r_ > 195) & (r_ - b_ > 14) & (np.abs(r_ - g_) < 14)                       # the buffer's cream hatch
lab = np.where(best < PURE, lab, -1)                                   # only clean key colours; blends at the seams are left open
lab[buf & (lab < 0)] = CLASSES.index('buffer')
known = lab >= 0
# the planning area: everything the zones cover, holes and anti-aliased seams closed; then each seam pixel → the nearest zone
area = ndimage.binary_fill_holes(ndimage.binary_closing(known, iterations=2))
area = ndimage.binary_opening(area, iterations=1)
idx = ndimage.distance_transform_edt(~known, return_distances=False, return_indices=True)
full = np.where(area, lab[idx[0], idx[1]], -1)
# a 3 × 3 majority pass removes one-pixel specks
from scipy.stats import mode as _mode
pad = np.pad(full, 1, mode='edge'); stack = np.stack([pad[i:i + h, j:j + w] for i in range(3) for j in range(3)])
full = np.where(area, _mode(stack, axis=0, keepdims=False).mode, -1)

# one partition on a 4× grid: every zone's mask smoothed, the strongest wins (no gaps, no overlaps); then each zone is traced and
# straightened (±ZONE_TOL m); pieces under MIN_PIECE m² (anti-aliasing specks) are dropped
UP = 4; SIG = float(os.environ.get('SIGMA', 1.1))
soft = np.stack([cv2.GaussianBlur(cv2.resize((full == i).astype(np.float32), (w * UP, h * UP), interpolation=cv2.INTER_NEAREST),
                                  (0, 0), UP * SIG) for i in range(len(CLASSES))])
inside = cv2.GaussianBlur(cv2.resize(area.astype(np.float32), (w * UP, h * UP), interpolation=cv2.INTER_NEAREST), (0, 0), UP * SIG) > 0.5
PART = np.where(inside, soft.argmax(0), -1)
MIN_PIECE = float(os.environ.get('MIN_PIECE', 1500))
def zone_poly(ci):
    bm = (PART == ci).astype(np.uint8)
    if bm.sum() < 10: return Polygon()
    cs, hier = cv2.findContours(bm, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    if hier is None: return Polygon()
    eps = (ZONE_TOL if CLASSES[ci] != 'buffer' else 3 * ZONE_TOL) * S_ * UP; polys = []   # the buffer: a straight strip
    def ring(cc):
        cc = cv2.approxPolyDP(cc, eps, True)[:, 0, :].astype(float)
        return [to_m(u0 + (p[0] + 0.5) / UP, v0 + (p[1] + 0.5) / UP) for p in cc]
    for i, c in enumerate(cs):
        if hier[0][i][3] != -1: continue
        ext = ring(c)
        if len(ext) < 3: continue
        holes = []; k = hier[0][i][2]
        while k != -1:
            hr = ring(cs[k])
            if len(hr) >= 3 and Polygon(hr).area > MIN_PIECE: holes.append(hr)
            k = hier[0][k][0]
        q = Polygon(ext, holes).buffer(0)
        if q.area > MIN_PIECE: polys.append(q)
    return unary_union(polys) if polys else Polygon()

Z = {c: zone_poly(i) for i, c in enumerate(CLASSES)}
PA = unary_union([g for c, g in Z.items() if c not in ('river',)])
present = [c for c in CLASSES if not Z[c].is_empty and Z[c].area > 300]
for c in present: print('%-8s %8.0f m²' % (c, Z[c].area))

# the runway axis: the dashed grey line in the base area of the small diagram
g = (np.abs(r_ - g_) < 12) & (np.abs(g_ - b_) < 12) & (r_ < 200) & (r_ > 60)
c0 = int(w * 0.86); ys, xs = np.nonzero(g[int(h * 0.3):int(h * 0.85), c0:]); xs = xs + c0; ys = ys + int(h * 0.3)
RUNWAY = None
keep = np.abs(xs - np.median(xs)) < 4 if len(xs) else xs; ys, xs = ys[keep], xs[keep]
if len(xs) > 10:
    k_, c_ = np.polyfit(ys, xs, 1)
    RUNWAY = LineString([to_m(u0 + k_ * y + c_ + 0.5, v0 + y + 0.5) for y in (ys.min(), ys.max())])

# ---------------------------------------------------------------- base from the site's open data
T = Transformer.from_crs('EPSG:4326', 'EPSG:25830', always_xy=True).transform
FRB = box(*FR)
def polys(gg): return [q for q in getattr(gg, 'geoms', [gg]) if q.geom_type == 'Polygon' and not q.is_empty]
def geoms(fc):
    for f in fc['features']:
        try: yield f['properties'], shapely.transform(shape(f['geometry']), lambda c: np.column_stack(T(c[:, 0], c[:, 1])))
        except Exception: pass
BLD = []
for p in sorted(glob.glob(os.path.join(ROOT, 'data/vec/buildings/[0-9]*_[0-9]*.json'))):
    ex, ny = (int(v) for v in os.path.basename(p)[:-5].split('_'))
    if not (FR[0] / 1000 - 1 <= ex <= FR[2] / 1000 and FR[1] / 1000 - 1 <= ny <= FR[3] / 1000): continue
    for pr, gg in geoms(json.load(open(p))):
        if gg.intersects(FRB): BLD.append(gg)
RIVER = [gg for pr, gg in geoms(json.load(open(os.path.join(ROOT, 'data/vec/water.json')))) if pr.get('nm') == 'Río Dílar' and gg.intersects(FRB.buffer(500))]
BASE = [gg for pr, gg in geoms(json.load(open(os.path.join(ROOT, 'data/vec/base_edge.json')))) if pr.get('k') == 'base'][0]
print('base data: %d buildings, %d river lines' % (len(BLD), len(RIVER)))

# ---- the planning area, clean: the air base land west of the new boundary (the east side of the buffer strip). Its north and
# south-west edges are the base fence (OSM outline), so they come out straight and true; the zones read from the diagram are
# clipped to it, and the seams the straightening leaves are filled by the zone beside them (nearest first, within SEAM m).
from shapely.geometry import MultiPoint
from shapely import affinity
bq = max(polys(Z['buffer']), key=lambda q: q.area) if not Z['buffer'].is_empty else None
if bq is not None:
    rr = list(bq.minimum_rotated_rectangle.exterior.coords)[:4]
    sides = sorted([(rr[i], rr[(i + 1) % 4]) for i in range(4)], key=lambda e: -math.dist(*e))[:2]
    (e0, e1) = max(sides, key=lambda e: e[0][0] + e[1][0])                   # the long side further east: the new boundary
    if os.environ.get('NEWB'): v_ = [float(t) for t in os.environ['NEWB'].split(',')]; e0, e1 = (v_[0], v_[1]), (v_[2], v_[3])
    print('new boundary NEWB=%.1f,%.1f,%.1f,%.1f' % (*e0, *e1))
    dx, dy = e1[0] - e0[0], e1[1] - e0[1]; n = math.hypot(dx, dy); dx, dy = dx / n, dy / n
    far = 1e4; a0 = (e0[0] - dx * far, e0[1] - dy * far); a1 = (e0[0] + dx * far, e0[1] + dy * far)
    side = 1 if ((a1[0] - a0[0]) * (FR[1] - a0[1]) - (a1[1] - a0[1]) * (FR[0] - a0[0])) > 0 else -1
    west = Polygon([a0, a1, (a1[0] - side * dy * far * -1, a1[1] + side * dx * far * -1), (a0[0] - side * dy * far * -1, a0[1] + side * dx * far * -1)])
    if not west.contains(Point_ := __import__('shapely.geometry', fromlist=['Point']).Point(FR[0], FR[1])):
        west = Polygon([a0, a1, (a1[0] + side * dy * far * -1, a1[1] - side * dx * far * -1), (a0[0] + side * dy * far * -1, a0[1] - side * dx * far * -1)])
    PAC = BASE.intersection(west).intersection(PA.buffer(60))
    PAC = max(polys(PAC), key=lambda q: q.area)
else:
    PAC = PA
SEAM = float(os.environ.get('SEAM', 40))
prio = ['square', 'park', 'mixed', 'work', 'civic', 'housing', 'agri', 'buffer']
OUTSIDE = {}                                                               # pieces wholly outside it (the school plot in Las Gabias) stay
for c in prio:
    if c not in present: continue
    OUTSIDE[c] = unary_union([q for q in polys(Z[c]) if q.intersection(PAC).area < 0.1 * q.area] or [Polygon()])
    Z[c] = Z[c].intersection(PAC)
gap = PAC.difference(unary_union([Z[c] for c in prio if c in present]))
d_ = 2.0                                                                   # grow every zone into the seams a step at a time:
while not gap.is_empty and gap.area > 1 and d_ <= SEAM:                    # each piece of seam goes to the nearest zone
    for c in prio:
        if c not in present: continue
        grab = gap.intersection(Z[c].buffer(d_, join_style=2))
        if not grab.is_empty: Z[c] = unary_union([Z[c], grab]); gap = gap.difference(grab)
    d_ += 2.0
PA = PAC
for c in OUTSIDE:
    if not OUTSIDE[c].is_empty: Z[c] = unary_union([Z[c], OUTSIDE[c]])
print('planning area (base land west of the new boundary): %.0f m²' % PAC.area)
for c in present: print('  %-8s %8.0f m²' % (c, Z[c].area))

if os.environ.get('DUMP'):                                               # the zones, the planning area and the runway axis (EPSG:25830)
    from shapely.geometry import mapping
    json.dump({'crs': 'EPSG:25830', 'alt': ALT, 'planning_area': mapping(PA), 'zones': {c: mapping(Z[c]) for c in present},
               'outside': {c: mapping(g) for c, g in OUTSIDE.items() if not g.is_empty},
               'runway': mapping(RUNWAY) if RUNWAY is not None else None}, open(os.environ['DUMP'], 'w'))
    print('dumped', os.environ['DUMP'])

# ---------------------------------------------------------------- draw
def F(sz, wgt='r'):
    nm = {'r': 'IBMPlexSans-Regular.ttf', 'm': 'IBMPlexSans-Medium.ttf', 'b': 'IBMPlexSans-SemiBold.ttf'}[wgt]
    p = os.path.join(FD, nm)
    return ImageFont.truetype(p, int(sz)) if os.path.exists(p) else ImageFont.load_default()
SS = 2
MW, MH = int((FR[2] - FR[0]) / MPP), int((FR[3] - FR[1]) / MPP)
M = Image.new('RGB', (MW * SS, MH * SS), 'white'); D = ImageDraw.Draw(M)
P = lambda x, y: ((x - FR[0]) / MPP * SS, (FR[3] - y) / MPP * SS)
def fill(gg, col, outline=None, wd=0):
    for q in polys(gg):
        D.polygon([P(*c) for c in q.exterior.coords], fill=col, outline=outline, width=wd)
        for r in q.interiors: D.polygon([P(*c) for c in r.coords], fill='white')
def line(gg, col, wd):
    for l in getattr(gg, 'geoms', [gg]):
        if l.geom_type == 'LineString': D.line([P(*c) for c in l.coords], fill=col, width=wd, joint='curve')
        elif l.geom_type == 'Polygon': D.line([P(*c) for c in l.exterior.coords], fill=col, width=wd, joint='curve')

BASE_STAY = max(polys(BASE.difference(PA.buffer(1)).buffer(-15, join_style=2).buffer(15, join_style=2)), key=lambda q: q.area)   # the part of the base that stays
fill(BASE_STAY, (241, 239, 233))
for bgeom in BLD:
    if not bgeom.intersects(PA.buffer(-3)) and not bgeom.within(BASE_STAY): fill(bgeom, (214, 211, 204))
line(BASE.exterior.difference(PA.buffer(4)), (214, 120, 118), max(1, round(1.6 * SS / MPP)))
for rv in RIVER: line(rv, (79, 110, 128), max(2, round(2.6 * SS / MPP)))
if RUNWAY is not None:                                                # dashed runway axis
    L = RUNWAY.length; dsh = 40.0; t = 0.0
    while t < L:
        seg = [RUNWAY.interpolate(t), RUNWAY.interpolate(min(L, t + dsh * 0.6))]
        D.line([P(p.x, p.y) for p in seg], fill=(140, 136, 130), width=max(2, round(2.2 * SS / MPP))); t += dsh
order = ['buffer', 'agri', 'housing', 'civic', 'work', 'mixed', 'park', 'square', 'river']
for c in order:
    if c not in present: continue
    if c == 'buffer':
        fill(Z[c], (238, 232, 212))
        # hatch
        bx0, by0, bx1, by1 = Z[c].bounds; sp = 7.0; k = bx0 - (by1 - by0)
        hatch = []
        while k < bx1:
            hatch.append(LineString([(k, by0), (k + (by1 - by0), by1)])); k += sp
        for hl in hatch:
            seg = hl.intersection(Z[c])
            line(seg, (205, 196, 165), max(1, round(0.9 * SS / MPP)))
    else:
        fill(Z[c].buffer(0.6, join_style=2).intersection(PA).union(OUTSIDE.get(c, Polygon())) if c != 'river' else Z[c], COL[c])
line(PA.boundary.difference(BASE.exterior.buffer(3)), (41, 16, 12), max(1, round(1.4 * SS / MPP)))     # the new base boundary
M = M.resize((MW, MH), Image.LANCZOS)

# ---- sheet: title, map, legend, scale bar, north arrow, note
pad = int(70 / MPP * 0.5) + 40; fs = max(18, int(MW / 60))
leg = [c for c in ['housing', 'mixed', 'civic', 'square', 'work', 'park', 'agri', 'river', 'buffer'] if c in present]
sw = int(fs * 1.1)
# legend layout: rows of entries
fL = F(fs); rows = [[]]; x = 0
for c in leg:
    wd = sw + 12 + int(ImageDraw.Draw(M).textlength(LABEL[c], font=fL)) + 46
    if x + wd > MW and rows[-1]: rows.append([]); x = 0
    rows[-1].append((c, wd)); x += wd
top = int(fs * 3.6); legh = len(rows) * int(fs * 1.7) + int(fs * 4.6)
W, H = MW + 2 * pad, MH + top + legh + pad
Sh = Image.new('RGB', (W, H), 'white'); DD = ImageDraw.Draw(Sh)
DD.text((pad, int(fs * 0.9)), 'LAND USE · ' + TITLE.upper(), font=F(fs * 1.35, 'b'), fill=(153, 43, 42))
Sh.paste(M, (pad, top)); DD.rectangle((pad, top, pad + MW - 1, top + MH - 1), outline=(200, 196, 188), width=2)
y = top + MH + int(fs * 1.0)
for row in rows:
    x = pad
    for c, wd in row:
        if c == 'buffer':
            DD.rectangle((x, y + 4, x + sw, y + 4 + sw * 0.75), fill=(238, 232, 212), outline=(205, 196, 165))
            for k in range(0, sw, 5): DD.line((x + k, y + 4 + sw * 0.75, x + min(sw, k + sw * 0.75), y + 4 + max(0, sw * 0.75 - (sw - k))), fill=(205, 196, 165))
        else: DD.rectangle((x, y + 4, x + sw, y + 4 + sw * 0.75), fill=COL[c])
        DD.text((x + sw + 12, y), LABEL[c], font=fL, fill=(41, 16, 12)); x += wd
    y += int(fs * 1.7)
# scale bar 0–200–400 m and north arrow, at the map's lower left
sb = 400 / MPP; sx, sy = pad + 30, top + MH - 50
DD.rectangle((sx - 14, sy - fs * 1.9, sx + sb + 60, sy + 22), fill='white')
for i in range(4):
    DD.rectangle((sx + i * sb / 4, sy, sx + (i + 1) * sb / 4, sy + 9), fill=(41, 16, 12) if i % 2 == 0 else 'white', outline=(41, 16, 12))
for t_, xx in ((0, 0), (200, sb / 2), (400, sb)): DD.text((sx + xx, sy - 6), '%d m' % t_ if t_ else '0', font=F(fs * 0.8), fill=(41, 16, 12), anchor='mb')
nx, ny = sx + sb + 30, sy - fs * 1.5
DD.polygon([(nx, ny - 26), (nx - 11, ny + 10), (nx, ny + 3), (nx + 11, ny + 10)], fill=(41, 16, 12)); DD.text((nx, ny - 30), 'N', font=F(fs * 0.8, 'b'), fill=(41, 16, 12), anchor='mb')
note = ('Zones as on the masterplan sheet (read back from its land-use diagram, about ±5 m). A planning hypothesis, not a design. '
        'Base: OpenStreetMap contributors (ODbL) — buildings, Río Dílar, air base outline; runway axis schematic.')
DD.text((pad, H - pad + 10), note, font=F(fs * 0.62), fill=(110, 104, 98))
Sh.save(OUT + '.png', dpi=(254 / MPP, 254 / MPP))
print('wrote', OUT + '.png', Sh.size)
