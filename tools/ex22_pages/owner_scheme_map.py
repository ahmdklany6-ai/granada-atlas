"""Owner's scheme for the base (annotated aerial, Dec 2026) drawn on our 1:2500 base map.

Reads the colour marks the owner drew on an aerial (blue dotted = train, red dashed = new base
boundary, green = park along the river, lavender = planning triangle, black box + arrow = apron
moved east), georeferences them with a similarity transform fixed on the base's W and S tips,
measures the areas and draws everything over the flat 1:2500 base (base_psd_2500.py output).

All lines are TRACED FROM A HAND SKETCH: positions are good to roughly +-15 m and the areas are
labelled as measured on the sketch, not surveyed.

usage: python3 owner_scheme_map.py <aerial.webp> <masks.npy> <A1F.json> <flat.jpg> <out dir>
  env FONT_DIR (IBM Plex Sans ttf folder). Not part of the site or of the tests.
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import Polygon, LineString, Point, MultiPoint, box
from shapely.ops import split, unary_union

AER, MASKS, A1F, FLAT, OUT = sys.argv[1:6]
os.makedirs(OUT, exist_ok=True)
d = json.load(open(A1F)); base = Polygon(d['base'][0][0]).buffer(0)

# ---- georeference (image px -> EPSG:25830), fixed on the base's W and S tips
pW, pS = np.array([590., 163.]), np.array([1080., 620.])
wW, wS = complex(441478.7, 4110305.2), complex(443781.5, 4108124.3)
c = lambda p: complex(p[0], -p[1])
A = (wS - wW) / (c(pS) - c(pW)); B = wW - A * c(pW)
def i2w(p): z = A * c(p) + B; return (z.real, z.imag)
print('aerial scale %.3f m/px, rotation %.2f deg' % (abs(A), np.degrees(np.angle(A))))

blue, red, lav, green = np.load(MASKS)
def pix(m): ys, xs = np.nonzero(m); return np.c_[xs, ys].astype(float)

# ---- new boundary: straight line fitted through the red dashes, run across the whole base
R = np.array([i2w(p) for p in pix(red)])
R = R[np.abs(R[:, 0] - np.median(R[:, 0])) < 300]          # drop stray red specks
mu = R.mean(0); _, _, vt = np.linalg.svd(R - mu); u = vt[0]
cut = LineString([mu - 4000 * u, mu + 4000 * u])
parts = sorted(split(base, cut).geoms, key=lambda g: g.centroid.x)
west, east = parts[0], unary_union(parts[1:])
bnd = cut.intersection(base)

# ---- lavender triangle: 3 corners = extreme points of the mask
from scipy import ndimage
ll, nl = ndimage.label(lav, np.ones((3, 3))); big = np.argmax(ndimage.sum(lav, ll, range(1, nl + 1))) + 1
L = pix(ll == big); hull = MultiPoint([tuple(p) for p in L]).convex_hull.simplify(6)
cs = list(hull.exterior.coords)[:-1]
def far3(pts):
    pts = np.array(pts); best = None
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            for k in range(j + 1, len(pts)):
                u_, v_ = pts[j] - pts[i], pts[k] - pts[i]; a = abs(u_[0] * v_[1] - u_[1] * v_[0])
                if best is None or a > best[0]: best = (a, (pts[i], pts[j], pts[k]))
    return best[1]
tri = Polygon([i2w(p) for p in far3(cs)])

# ---- train: dot centroids, ordered along two runs (north edge line + branch south)
from scipy import ndimage
lab, n = ndimage.label(blue); cen = ndimage.center_of_mass(blue, lab, range(1, n + 1))
dots = [i2w((x, y)) for y, x in cen]
sizes = ndimage.sum(blue, lab, range(1, n + 1)); dots = [p for p, s in zip(dots, sizes) if s >= 4]
P = np.array(dots)
# north run: dots near the straight line through the two ends of the north edge
nW, nE = np.array(i2w((430 + 75 / 1.5, 283 / 1.5))), np.array(i2w((430 + 875 / 1.5, 95 / 1.5)))
nd = (nE - nW) / np.linalg.norm(nE - nW)
off = np.abs(nd[0] * (P - nW)[:, 1] - nd[1] * (P - nW)[:, 0]); north = P[off < 40]
north = north[np.argsort((north - nW) @ nd)]
rest = P[off >= 40]
# branch: greedy chain from the dot nearest the boundary's north end
start = np.array(bnd.coords[0]) if bnd.coords[0][1] > bnd.coords[-1][1] else np.array(bnd.coords[-1])
chain = [rest[np.argmin(np.linalg.norm(rest - start, axis=1))]]; left = [p for p in rest if not np.allclose(p, chain[0])]
while left:
    dd = [np.linalg.norm(p - chain[-1]) for p in left]; k = int(np.argmin(dd))
    if dd[k] > 140: break
    chain.append(left.pop(k))
def smooth(pts, r=2):
    pts = np.array(pts, float)
    for _ in range(r): pts[1:-1] = (pts[:-2] + 2 * pts[1:-1] + pts[2:]) / 4
    return pts
train_n = LineString(smooth(north)); train_b = LineString(smooth(chain))
print('train dots: north %d, branch %d, unused %d' % (len(north), len(chain), len(left)))

# ---- park: the strip of the planning piece between the river edge and the triangle's river side
tc = list(tri.exterior.coords)[:-1]
sides = [LineString([tc[i], tc[(i + 1) % 3]]) for i in range(3)]
river_side = max(sides, key=lambda s: -np.mean([p[1] for p in s.coords]) + np.mean([p[0] for p in s.coords]) * 0)  # lowest side
river_side = min(sides, key=lambda s: Point(i2w((430 + 600 / 1.5, 450 / 1.5))).distance(s))
park = west.difference(tri).intersection(river_side.buffer(400, single_sided=False))
park = unary_union([g for g in getattr(park, 'geoms', [park]) if g.area > 2000 and g.distance(river_side) < 5])
gw = np.array([i2w(p) for p in pix(green)])
green_pts = MultiPoint([tuple(p) for p in gw])

# ---- apron moved east (black box + arrow on the sketch)
apron = Polygon([i2w(p) for p in [(862, 241), (965, 241), (965, 345), (862, 345)]])
arrow = LineString([i2w(((1 - t) ** 2 * 935 + 2 * (1 - t) * t * 945 + t * t * 1055, (1 - t) ** 2 * 347 + 2 * (1 - t) * t * 395 + t * t * 390)) for t in np.linspace(0, 1, 20)])

ha = lambda g: g.area / 1e6   # km²
rows = [('Whole air base today', ha(base)),
        ('Planning area: base WEST of the new boundary', ha(west)),
        ('  of which the lavender triangle (as drawn)', ha(tri.intersection(west))),
        ('  of which the river park strip (west piece, outside the triangle)', ha(park)),
        ('  of which the train edge + other margins', ha(west) - ha(tri.intersection(west)) - ha(park)),
        ('Stays air base: EAST of the new boundary', ha(east))]
print('\n'.join('%-70s %8.2f km²' % r for r in rows))
print('new boundary length %.0f m; triangle sides %s m' % (bnd.length, [round(s.length) for s in sides]))

# ---- draw on the flat 1:2500 base (frame 439800,4106300 - 446800,4112200)
fx0, fy1, fx1 = 439800, 4112200, 446800
im = Image.open(FLAT); s0 = (fx1 - fx0) / im.width
X0, Y0, X1, Y1 = 440700, 4107500, 444900, 4111500          # crop, metres
im = im.crop((round((X0 - fx0) / s0), round((fy1 - Y1) / s0), round((X1 - fx0) / s0), round((fy1 - Y0) / s0)))
MPP = 1.25; W, H = round((X1 - X0) / MPP), round((Y1 - Y0) / MPP)
im = im.resize((W, H), Image.LANCZOS).convert('RGBA')
def tp(q): return ((q[0] - X0) / MPP, (Y1 - q[1]) / MPP)
def rings(g):
    for p in getattr(g, 'geoms', [g]):
        if p.is_empty: continue
        yield [tp(q) for q in p.exterior.coords]
ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(ov)
# areas
for r in rings(east): dr.polygon(r, fill=(120, 120, 120, 70))
for r in rings(park): dr.polygon(r, fill=(120, 170, 90, 150))
for r in rings(tri): dr.polygon(r, fill=(176, 160, 222, 110))
im = Image.alpha_composite(im, ov); dr = ImageDraw.Draw(im)
for r in rings(tri): dr.line(r, fill=(120, 96, 196), width=5, joint='curve')
for r in rings(apron): dr.line(r, fill=(20, 20, 20), width=7, joint='curve')
def dashed(line, col, w, on, offl):
    L = line.length; t = 0
    while t < L:
        seg = [line.interpolate(v) for v in np.linspace(t, min(t + on, L), 6)]
        dr.line([tp((p.x, p.y)) for p in seg], fill=col, width=w); t += on + offl
def dotted(line, col, r, step):
    for t in np.arange(0, line.length, step):
        p = line.interpolate(t); x, y = tp((p.x, p.y)); dr.ellipse((x - r, y - r, x + r, y + r), fill=col)
dashed(bnd, (204, 30, 30), 9, 60, 35)
dotted(train_n, (30, 70, 220), 7, 32); dotted(train_b, (30, 70, 220), 7, 32)
# arrow
dr.line([tp(q) for q in arrow.coords], fill=(20, 20, 20), width=7, joint='curve'); a0, a1 = tp(arrow.coords[-3]), tp(arrow.coords[-1])
ang = np.arctan2(a1[1] - a0[1], a1[0] - a0[0])
dr.polygon([a1, (a1[0] - 40 * np.cos(ang - .4), a1[1] - 40 * np.sin(ang - .4)), (a1[0] - 40 * np.cos(ang + .4), a1[1] - 40 * np.sin(ang + .4))], fill=(20, 20, 20))
FD = os.environ.get('FONT_DIR', '')
def font(sz, nm='IBMPlexSans-SemiBold.ttf'):
    f = os.path.join(FD, nm); return ImageFont.truetype(f, sz) if os.path.exists(f) else ImageFont.load_default()
def label(q, txt, sz=34, col=(30, 30, 30)):
    x, y = tp(q); f = font(sz)
    dr.multiline_text((x, y), txt, font=f, fill=col, anchor='mm', align='center', stroke_width=6, stroke_fill=(255, 255, 255))
tcen = tri.centroid
label((tcen.x - 150, tcen.y + 250), 'PLANNING TRIANGLE\n%.2f km² (as drawn)' % ha(tri.intersection(west)), 44, (90, 66, 170))
pk = park.representative_point(); label((pk.x - 120, pk.y), 'RIVER PARK\n%.2f km²' % ha(park), 32, (60, 100, 40))
ec = east.representative_point(); label((ec.x + 200, ec.y - 750), 'STAYS AIR BASE\n%.2f km²' % ha(east), 36, (70, 70, 70))
ab = apron.bounds; label(((ab[0] + ab[2]) / 2 - 120, ab[3] + 70), 'shelters + apron today', 26)
ae = arrow.coords[-1]; label((ae[0] + 40, ae[1] - 110), 'move east', 28)
bm = bnd.interpolate(0.18, normalized=True); label((bm.x + 190, bm.y), 'new base\nboundary\n%.0f m' % bnd.length, 28, (180, 20, 20))
# legend + scale + north
f = font(30); fs = font(22, 'IBMPlexSans-Regular.ttf')
lx, ly = 40, 40; dr.rectangle((lx - 20, ly - 20, lx + 900, ly + 700), fill=(255, 255, 255, 235), outline=(60, 60, 60))
dr.text((lx, ly), "OWNER'S SCHEME FOR THE ARMILLA AIR BASE", font=font(34), fill=(153, 43, 42))
items = [('dots', 'train (as sketched)'), ('dash', 'new base boundary'), ('green', 'river park'),
         ('lav', 'planning triangle'), ('grey', 'stays air base'), ('box', 'shelters + apron today, moved east')]
for i, (k, t) in enumerate(items):
    y = ly + 70 + i * 46
    if k == 'dots': [dr.ellipse((lx + 8 + j * 22 - 6, y + 12, lx + 8 + j * 22 + 6, y + 24), fill=(30, 70, 220)) for j in range(4)]
    elif k == 'dash': [dr.line((lx + j * 30, y + 18, lx + j * 30 + 18, y + 18), fill=(204, 30, 30), width=8) for j in range(3)]
    else: dr.rectangle((lx, y + 4, lx + 80, y + 32), fill={'green': (160, 196, 136), 'lav': (205, 196, 236), 'grey': (205, 205, 203), 'box': None}[k], outline={'lav': (120, 96, 196), 'box': (20, 20, 20)}.get(k), width=4 if k == 'box' else 1)
    dr.text((lx + 105, y + 2), t, font=f, fill=(30, 30, 30))
tb = ly + 360
for i, (t, v) in enumerate(rows):
    fb = font(26 if not t.startswith('  ') else 23, 'IBMPlexSans-SemiBold.ttf' if not t.startswith('  ') else 'IBMPlexSans-Regular.ttf')
    dr.text((lx + (24 if t.startswith('  ') else 0), tb + i * 36), t.strip(), font=fb, fill=(30, 30, 30)); dr.text((lx + 860, tb + i * 36), '%.2f km²' % v, font=fb, fill=(30, 30, 30), anchor='ra')
dr.multiline_text((lx, ly + 600), 'Traced from the owner\'s hand-drawn marks on an aerial photo: lines good to about +-15 m,\nareas measured on the sketch (not surveyed). Base map: own 1:2500 base (OSM, IGN).\nEPSG:25830.', font=fs, fill=(70, 70, 70), spacing=6)
sx, sy = W - 700, H - 90; dr.rectangle((sx - 30, sy - 60, W - 30, H - 20), fill=(255, 255, 255, 235))
for i in range(5): dr.rectangle((sx + i * 100 / MPP * 1, sy, sx + (i + 1) * 100 / MPP, sy + 16), fill=(30, 30, 30) if i % 2 == 0 else (255, 255, 255), outline=(30, 30, 30))
dr.text((sx, sy - 40), '0', font=fs, fill=(30, 30, 30)); dr.text((sx + 500 / MPP - 50, sy - 40), '500 m', font=fs, fill=(30, 30, 30))
nx, ny = W - 90, H - 170; dr.polygon([(nx, ny - 60), (nx - 22, ny), (nx + 22, ny)], fill=(30, 30, 30)); dr.text((nx, ny - 90), 'N', font=f, fill=(30, 30, 30), anchor='mm')
im.convert('RGB').save(os.path.join(OUT, 'owner_scheme_map.png'), optimize=True)
# geometry for the record
to = lambda g: json.loads(json.dumps(__import__('shapely').geometry.mapping(g)))
json.dump({'crs': 'EPSG:25830', 'note': 'traced from a hand sketch, +-15 m', 'png_frame': [X0, Y0, X1, Y1, MPP],
           'areas_km2': {r[0].strip(): round(r[1], 3) for r in rows},
           'boundary': to(bnd), 'triangle': to(tri), 'park': to(park), 'west': to(west), 'east': to(east),
           'train_north': to(train_n), 'train_branch': to(train_b), 'apron': to(apron), 'arrow': to(arrow)},
          open(os.path.join(OUT, 'owner_scheme_25830.geojson.json'), 'w'))
print('wrote', OUT, W, H)
