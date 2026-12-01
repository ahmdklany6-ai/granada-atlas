"""Exercise 2.2 · where the scenario drawings are (owner, 1 Dec 2026: "first a big map that shows where you worked").
16:9, two panels: left, the air base and the five towns on the drawn plan (the A1 full-page base); right, the north edge drawn
from data/ex22/frame.json (Catastro buildings, streets, the base fence) with the 3D-section slice (section3d.py), the cut A–A of
the section perspectives (section_persp.py), the camera and the protected view along Calle Santa Lucía to the Sierra Nevada.
Usage: python3 tools/ex22_pages/scen_location.py <A1F.json> <base_plan_noscale.png> <out.png>   env FONT_DIR
Not part of the site or of the tests."""
import os, sys, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import shape, Point, Polygon, LineString, box
from shapely.ops import unary_union
from shapely import affinity
from pyproj import Transformer
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import groups, _ex22
Image.MAX_IMAGE_PIXELS = None
A1F, BASE, OUT = sys.argv[1:4]
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
FD = os.environ.get('FONT_DIR', '')
fnt = lambda w, s: ImageFont.truetype(os.path.join(FD, {'b': 'IBMPlexSans-SemiBold.ttf', 'r': 'IBMPlexSans-Regular.ttf'}[w]) if FD else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', int(s))
T = Transformer.from_crs(4326, 25830, always_xy=True)
INK, WHITE, RED, VIEW, CUTC = (30, 28, 28), (255, 255, 255), (153, 43, 42), (106, 32, 29), (153, 43, 42)   # owner, 1 Dec: red, its shades, grey, black
W, H = 3840, 2160
im = Image.new('RGB', (W, H), WHITE); d = ImageDraw.Draw(im, 'RGBA')

# ---- left panel: the base and the towns on the drawn plan
AX0, AY0, AX1, AY1 = json.load(open(A1F))['frame']
bp = Image.open(BASE).convert('L'); AR = (AX1 - AX0) / bp.width
base_poly = [Polygon([T.transform(*c) for c in f['geometry']['coordinates'][0]]) for f in json.load(open(os.path.join(ROOT, 'data/vec/base_edge.json')))['features'] if f['properties'].get('k') == 'base'][0]
bx0, by0, bx1, by1 = base_poly.bounds
PW, PH = 2200, H - 300
cx, cy = (bx0 + bx1) / 2, (by0 + by1) / 2 + 300
mpp = max((bx1 - bx0 + 3200) / PW, (by1 - by0 + 2600) / PH)
LX0, LY1 = cx - PW / 2 * mpp, cy + PH / 2 * mpp
crop = bp.crop((round((LX0 - AX0) / AR), round((AY1 - LY1) / AR), round((LX0 + PW * mpp - AX0) / AR), round((AY1 - (LY1 - PH * mpp)) / AR))).resize((PW, PH), Image.LANCZOS)
crop = Image.fromarray((255 - (255 - np.asarray(crop, np.float32)) * 0.55).astype(np.uint8)).convert('RGB')
PX0, PY0 = 60, 230
im.paste(crop, (PX0, PY0))
lp = lambda x, y: (PX0 + (x - LX0) / mpp, PY0 + (LY1 - y) / mpp)
d.polygon([lp(*c) for c in base_poly.exterior.coords], fill=(120, 120, 110, 40), outline=INK, width=5)
for t, ll in (('ARMILLA', (-3.623, 37.141)), ('CHURRIANA DE LA VEGA', (-3.646, 37.145)), ('LAS GABIAS', (-3.668, 37.134)),
              ('OGÍJARES', (-3.606, 37.120)), ('ALHENDÍN', (-3.644, 37.108))):
    x, y = lp(*T.transform(*ll))
    if PX0 < x < PX0 + PW and PY0 < y < PY0 + PH: d.text((x, y), t, font=fnt('b', 40), fill=INK, anchor='mm', stroke_width=7, stroke_fill=WHITE)
c0 = base_poly.centroid; x, y = lp(c0.x, c0.y)
d.text((x, y), 'ARMILLA AIR BASE', font=fnt('b', 44), fill=(70, 70, 60), anchor='mm', stroke_width=7, stroke_fill=WHITE)
d.text((x, y + 52), '371 ha inside the fence', font=fnt('r', 32), fill=(70, 70, 60), anchor='mm', stroke_width=6, stroke_fill=WHITE)
F = json.load(open(os.path.join(ROOT, 'data/ex22/frame.json'))); gd = groups.ground(F)
fx0, fy0, fx1, fy1 = F['frame']
d.rectangle([lp(fx0, fy1), lp(fx1, fy0)], outline=RED, width=7)
d.rectangle([PX0, PY0, PX0 + PW, PY0 + PH], outline=(150, 150, 150), width=2)
# a scale bar (the left panel only)
sb = 1000 / mpp; sx, sy = PX0 + 60, PY0 + PH - 70
d.rectangle([sx, sy, sx + sb, sy + 14], fill=INK); d.rectangle([sx + sb / 2, sy, sx + sb, sy + 14], fill=WHITE, outline=INK, width=2)
d.text((sx, sy - 12), '0', font=fnt('r', 28), fill=INK, anchor='ms'); d.text((sx + sb, sy - 12), '1 km', font=fnt('r', 28), fill=INK, anchor='ms')
# north arrow
nx, ny = PX0 + PW - 90, PY0 + 110
d.polygon([(nx, ny - 60), (nx + 22, ny + 10), (nx, ny - 6), (nx - 22, ny + 10)], fill=INK); d.text((nx, ny - 80), 'N', font=fnt('b', 34), fill=INK, anchor='mm')

# ---- right panel: the north edge, from the data
RX0, RY0, RW, RH = PX0 + PW + 90, 230, W - (PX0 + PW + 90) - 60, H - 300
zx0, zy0, zx1, zy1 = fx0 - 40, fy0 - 20, fx1 + 40, fy1 + 20
zs = min(RW / (zx1 - zx0), RH / (zy1 - zy0))
rp = lambda x, y: (RX0 + (x - zx0) * zs + (RW - (zx1 - zx0) * zs) / 2, RY0 + (zy1 - y) * zs + (RH - (zy1 - zy0) * zs) / 2)
d.rectangle([rp(zx0, zy1), rp(zx1, zy0)], fill=(246, 245, 242))
main_im, main_d = im, d
PB = [int(v) for v in (*rp(zx0, zy1), *rp(zx1, zy0))]
im = Image.new('RGB', (W, H), (246, 245, 242)); d = ImageDraw.Draw(im, 'RGBA')      # the panel: drawn apart, pasted clipped
def polyfill(g, fill, outline=None, width=1):
    for q in (g.geoms if hasattr(g, 'geoms') else [g]):
        if q.geom_type == 'Polygon' and not q.is_empty: d.polygon([rp(*c) for c in q.exterior.coords], fill=fill, outline=outline, width=width)
FR = box(zx0, zy0, zx1, zy1)
polyfill(gd.base.intersection(FR), (226, 223, 212, 255))
WID = {'secondary': 13, 'tertiary': 11, 'residential': 8, 'service': 5, 'footway': 2.5, 'cycleway': 2.5, 'path': 2}
polyfill(unary_union([g.buffer(WID.get(s.get('hw'), 6) / 2, cap_style=2) for g, s in gd.streets]).intersection(FR), (255, 255, 255, 255), (210, 210, 210))
for g, b in gd.blds: polyfill(g, (200, 200, 200, 255), (150, 150, 150))
strip = unary_union([p for p in gd.parcels if p.contains(Point(443700, 4110820)) or p.contains(Point(443822, 4110818))])
polyfill(strip, (153, 43, 42, 40), (153, 43, 42, 200), 3)
d.line([rp(*c) for c in gd.fence_line.coords], fill=INK, width=4)
# the 3D slice (section3d.py) and the perspective cut A–A (section_persp.py): same origin and axes
U, N = np.array(gd.U), np.array(gd.N); fl = gd.fence_line
O = fl.interpolate(fl.project(Point(443640, 4110812))); O = np.array([O.x, O.y])
to_w = lambda u, v: tuple(O + U * v - N * u)
slab = [to_w(-185, 0), to_w(70, 0), to_w(70, 230), to_w(-185, 230)]
d.polygon([rp(*p) for p in slab], fill=(95, 95, 95, 26), outline=(60, 60, 60, 255), width=5)
VC, UA, UB, VCAM = 40, -100, 26, -16
a, b = rp(*to_w(UA, VC)), rp(*to_w(UB, VC))
d.line([a, b], fill=CUTC, width=10)
for p, t in ((a, 'A'), (b, 'A')):
    d.ellipse([p[0] - 30, p[1] - 30, p[0] + 30, p[1] + 30], fill=CUTC, outline=WHITE, width=4); d.text(p, t, font=fnt('b', 36), fill=WHITE, anchor='mm')
cam = rp(*to_w(-30, VCAM))
far_l, far_r = rp(*to_w(-30 - 300 * 0.9, 300)), rp(*to_w(-30 + 300 * 0.45, 300))
santa = unary_union([g for g, s in gd.streets if s.get('nm') == 'Calle Santa Lucía'])
for seg in (santa.geoms if hasattr(santa, 'geoms') else [santa]): d.line([rp(*c) for c in seg.coords], fill=VIEW, width=9)
eye_far = rp(*to_w(-8, 520))
d.line([rp(*to_w(-8, 0)), eye_far], fill=VIEW + (255,), width=4)
d.polygon([eye_far, (eye_far[0] - 30, eye_far[1] - 22), (eye_far[0] - 22, eye_far[1] + 26)], fill=VIEW)
d.ellipse([cam[0] - 18, cam[1] - 18, cam[0] + 18, cam[1] + 18], fill=INK, outline=WHITE, width=4)
main_im.paste(im.crop(PB), PB[:2]); im, d = main_im, main_d
d.rectangle([rp(zx0, zy1), rp(zx1, zy0)], outline=(150, 150, 150), width=2)
# labels on the right panel
def lab(p, t, col, dx, dy, size=30):
    tx, ty = p[0] + dx, p[1] + dy; d.line([p, (tx, ty)], fill=col, width=3)
    f = fnt('b', size); tw = d.textlength(t, font=f)
    x0 = tx - tw - 12 if dx < 0 else tx - 12
    d.rectangle([x0, ty - size, x0 + tw + 24, ty + 12], fill=WHITE, outline=col, width=3); d.text((x0 + 12, ty), t, font=f, fill=col, anchor='ls')
lab(rp(*to_w(-160, 200)), '3D sections: the slice, 255 × 230 m', (60, 60, 60), -60, -150)
lab(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), 'A–A: cut of the section perspectives', CUTC, 40, 170)
lab(cam, 'camera, looking ESE', INK, -40, 110)
lab(rp(*to_w(-8, 380)), 'Calle Santa Lucía → Sierra Nevada (protected view)', VIEW, -30, 190)
lab(rp(*strip.representative_point().coords[0]), 'the empty strip, 1.7 ha', RED, -260, 230)
cb = gd.base.intersection(FR).representative_point(); lab(rp(cb.x, cb.y), 'air base (fence)', (90, 90, 80), 60, 120)
# titles, key, notes
d.text((60, 110), 'WHERE THE SECTIONS ARE', font=fnt('b', 84), fill=INK, anchor='ls')
d.text((62, 170), 'The north edge of the Armilla air base, between Churriana de la Vega and Armilla: one slice for the 3D sections, one cut (A–A) for the section perspectives',
       font=fnt('r', 32), fill=(90, 90, 90), anchor='ls')
d.text((PX0, PY0 - 18), 'The base and the five towns', font=fnt('b', 36), fill=INK, anchor='ls')
d.text((RX0, RY0 - 18), 'The north edge (red frame on the left), 1:2,500 approx.', font=fnt('b', 36), fill=INK, anchor='ls')
d.text((W - 60, H - 30), 'Plan: OSM, IGN MDT25 · buildings: Catastro · base outline: OSM (way 130984030) · streets: OSM. Section positions ours.',
       font=fnt('r', 24), fill=(110, 110, 110), anchor='rs')
im.save(OUT, optimize=True); print('written', OUT)
