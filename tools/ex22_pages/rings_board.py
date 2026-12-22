"""Exercise 2.2 · alternative "the base stays — buildings grow with distance" (owner, 22 Dec 2026): the RINGS board.
The flight ceiling of the Base Aérea de Armilla (RD 118/2019, measured in data/ex21/allowed_height.png) rises away from
the base, so the further a block is from the fence, the higher it may be. Two versions, the owner asked for both:
  RINGS=circle  schematic rings around the base (not to scale; the five towns at their real bearing)
  RINGS=real    the ceiling as it really runs: the measured bands on a map of the base and the five towns
Both share the section: from the far town to the base, each band's buildings under the ceiling line.
Heights in metres are the ceiling classes of the data (above the ground); floors are an estimate (≈ 3 m a floor,
1 m under the ceiling) and say so.

usage: RINGS=circle|real [DARK=1] [BASE_IMG=<square picture>] python3 tools/ex22_pages/rings_board.py <out dir> <font dir>
render: node tools/ex22_pages/group_icons_render.js <out dir> rings_
Not part of the site or of the tests."""
import json, os, sys, html, math, base64, io
import numpy as np
from PIL import Image, ImageFilter
import shapely
from shapely.geometry import shape, Point
from pyproj import Transformer
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flat_people import *
OUT, FONTS = sys.argv[1:3]
os.makedirs(OUT, exist_ok=True)
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
MODE = os.environ.get('RINGS', 'circle')
DARK = bool(os.environ.get('DARK'))
W, H = 1600, 1300
BG = RED if DARK else REDTINT
LT = CREAM if DARK else RED
TX = PAPER if DARK else OXBLOOD                                 # text on the background
e = html.escape
PID = iter(range(10 ** 6))


def T(x, y, s, size=16, fill=INK, anchor='start', weight=700, ls=1.5):
    return '<text x="%.1f" y="%.1f" font-size="%s" fill="%s" text-anchor="%s" font-weight="%s" letter-spacing="%s">%s</text>' % (
        x, y, size, fill, anchor, weight, ls, e(s))


def on_arc(cx, cy, r, s, col, size=14, top=True, ls=2.5, offset='50%'):
    i = 'p%d' % next(PID)
    d = ('M%.1f,%.1f A%.1f,%.1f 0 0 1 %.1f,%.1f' if top else 'M%.1f,%.1f A%.1f,%.1f 0 0 0 %.1f,%.1f') % (cx - r, cy, r, r, cx + r, cy)
    return ('<path id="%s" d="%s" fill="none"/><text font-size="%s" font-weight="700" fill="%s" letter-spacing="%s" dy="%s">'
            '<textPath href="#%s" startOffset="%s" text-anchor="middle">%s</textPath></text>') % (i, d, size, col, ls, -6 if top else 15, i, offset, e(s))


def img_uri(im, fmt='PNG', q=90):
    b = io.BytesIO(); im.save(b, fmt, **({'quality': q} if fmt == 'JPEG' else {})); return 'data:image/%s;base64,%s' % (fmt.lower(), base64.b64encode(b.getvalue()).decode())


# ------------------------------------------------------------------ data: base, towns, metro, ceiling bands
tf = Transformer.from_crs(4326, 25830, always_xy=True)
to25830 = lambda g: shapely.transform(g, lambda a: np.c_[tf.transform(a[:, 0], a[:, 1])])
edge = json.load(open(os.path.join(ROOT, 'data/vec/base_edge.json')))
BASE = to25830(shape(next(f for f in edge['features'] if f['properties'].get('k') == 'base')['geometry']))
TOWNS = {f['properties']['nm']: Point(tf.transform(*f['geometry']['coordinates'])) for f in edge['features'] if f['properties'].get('k') == 'town'}
CORES = {f['properties']['nm']: to25830(shape(f['geometry'])) for f in json.load(open(os.path.join(ROOT, 'data/vec/tour_towns.json')))['features']}
METRO = [to25830(shape(f['geometry'])) for f in json.load(open(os.path.join(ROOT, 'data/vec/south_metro.json')))['features'] if f['properties'].get('k') == 'track']
EAS = json.load(open(os.path.join(ROOT, 'data/ex21/easements.json')))
# classes as in the data: index 0 = ground above the limit, 1 = 0–15 m, 2 = 15–30 m, 3 = 30–60 m, 4 = over 60 m / no surface
BANDS = [('0–15 m', '≈ 1–4 floors', 'edge: park, sport, low homes'),
         ('15–30 m', '≈ 5–9 floors', 'low and mid-rise homes'),
         ('30–60 m', '≈ 10–19 floors', 'mid-rise homes, offices'),
         ('over 60 m', '≈ 20+ floors', 'towers by the metro stops')]
FILL = ([OXBLOOD, '#7A2E2C', '#B4645C', '#D9A79E'] if not DARK else ['#3A1214', '#5A1D22', '#7E3A35', '#A8655C'])
FILL_OP = [.85, .6, .42, .22]
if MODE == 'real':                                              # the map stays a light map on both boards, so it reads
    FILL = [OXBLOOD, '#7A2E2C', '#B4645C', '#D9A79E']

s = ['<rect width="%d" height="%d" fill="%s"/>' % (W, H, BG)]
TOPH = 830

if MODE == 'circle':
    # ------------------------------------------------------------------ schematic rings (not to scale)
    C = np.array([1060.0, 432.0]); RB = 88; RR = [RB + 72, RB + 146, RB + 222, RB + 300]   # base, then each band's outer edge
    for i in range(3, -1, -1):
        s.append('<circle cx="%.1f" cy="%.1f" r="%d" fill="%s" fill-opacity="%.2f" stroke="%s" stroke-width="2" stroke-dasharray="6 7"/>' % (
            *C, RR[i], FILL[i], FILL_OP[i], LT))
    for i, (h, fl, use) in enumerate(BANDS):                    # the band's name on its ring, top
        r = (RR[i - 1] if i else RB) + (RR[i] - (RR[i - 1] if i else RB)) / 2
        s.append(on_arc(*C, r - 12, '%s · %s' % (h, fl), PAPER if (i < 2 or DARK) else OXBLOOD, 14, False, 2, '73%'))
    # the five towns at their real bearing from the base; distance on the rings is schematic
    c0 = BASE.centroid
    for nm, p in TOWNS.items():
        a = math.atan2(p.y - c0.y, p.x - c0.x); dist = p.distance(BASE)
        r = RB + 40 + min(dist, 2300) / 2300 * 300
        q = C + r * np.array([math.cos(a), -math.sin(a)])
        s.append('<circle cx="%.1f" cy="%.1f" r="9" fill="%s" stroke="%s" stroke-width="3"/>' % (*q, PAPER, OXBLOOD))
        s.append(T(q[0], q[1] - 16, nm.upper(), 13, PAPER if DARK else INK, 'middle', 700, 1.6))
    # the base in the middle, with the owner's picture when given
    src = os.environ.get('BASE_IMG')
    s.append('<circle cx="%.1f" cy="%.1f" r="%d" fill="%s"/>' % (*C, RB + 5, PAPER))
    if src:
        s.append('<clipPath id="bclip"><circle cx="%.1f" cy="%.1f" r="%d"/></clipPath>' % (*C, RB))
        s.append('<image href="%s" x="%.1f" y="%.1f" width="%d" height="%d" preserveAspectRatio="xMidYMid slice" clip-path="url(#bclip)"/>' % (
            img_uri(Image.open(src).convert('RGB'), 'JPEG'), C[0] - RB, C[1] - RB, 2 * RB, 2 * RB))
    s.append('<circle cx="%.1f" cy="%.1f" r="%d" fill="none" stroke="%s" stroke-width="3.5"/>' % (*C, RB, LT))
    s.append(on_arc(*C, RB + 12, 'AIR BASE · STAYS', PAPER, 14, True, 3))
else:
    # ------------------------------------------------------------------ the ceiling as it really runs (map, north up)
    cx, cy = BASE.centroid.x + 150, BASE.centroid.y - 420
    HALF_W, HALF_H = 3900, 2550                                 # metres shown each side of the base's centre
    MX0, MY0, MX1, MY1 = 480, 96, 1580, 820                     # map box on the board
    k = min((MX1 - MX0) / (2 * HALF_W), (MY1 - MY0) / (2 * HALF_H))
    ox, oy = (MX0 + MX1) / 2 - cx * k, (MY0 + MY1) / 2 + cy * k
    P = lambda x, y: (ox + x * k, oy - y * k)
    def path(g):
        out = ''
        for poly in (g.geoms if hasattr(g, 'geoms') else [g]):
            for ring in [poly.exterior] + list(poly.interiors):
                out += 'M' + ' L'.join('%.1f,%.1f' % P(x, y) for x, y in ring.coords) + ' Z '
        return out
    # the measured bands, recoloured in the board's palette and smoothed a little (the data is a 25 m approximation)
    im = np.array(Image.open(os.path.join(ROOT, 'data/ex21/allowed_height.png')))
    x0, y0, x1, y1 = EAS['extent']; px = (x1 - x0) / im.shape[1]
    lab = np.full(im.shape[:2], 4, np.uint8)
    for i, c in enumerate(EAS['classes']):
        lab[(np.abs(im[..., :3].astype(int) - np.array(c[3][:3])).sum(2) < 6) & (im[..., 3] > 0)] = i
    lab[lab == 0] = 1                                            # ground above the limit: drawn with the lowest band
    rgba = np.zeros(lab.shape + (4,), np.uint8)
    for i in range(4):
        col = FILL[i].lstrip('#'); rgb = [int(col[j:j + 2], 16) for j in (0, 2, 4)]
        rgba[lab == i + 1] = rgb + [int(255 * min(1, FILL_OP[i] + .15))]
    band = Image.fromarray(rgba, 'RGBA').filter(ImageFilter.ModeFilter(7))
    l, t = P(x0, y1); r_, b_ = P(x1, y0)
    s.append('<clipPath id="mapclip"><rect x="%d" y="%d" width="%d" height="%d" rx="6"/></clipPath>' % (MX0, MY0, MX1 - MX0, MY1 - MY0))
    s.append('<rect x="%d" y="%d" width="%d" height="%d" rx="6" fill="%s"/>' % (MX0, MY0, MX1 - MX0, MY1 - MY0, PAPER))
    s.append('<g clip-path="url(#mapclip)">')
    s.append('<image href="%s" x="%.1f" y="%.1f" width="%.1f" height="%.1f" preserveAspectRatio="none"/>' % (img_uri(band.resize((band.width // 2, band.height // 2))), l, t, r_ - l, b_ - t))
    for nm, g in CORES.items():                                   # today's built-up cores
        s.append('<path d="%s" fill="%s" fill-opacity=".18" stroke="%s" stroke-width="1.6" stroke-dasharray="5 3"/>' % (path(g), INK, INK))
    for g in METRO:
        s.append('<path d="%s" fill="none" stroke="%s" stroke-width="5" stroke-linecap="round"/>' % ('M' + ' L'.join('%.1f,%.1f' % P(x, y) for x, y in g.coords), BLUEDEEP))
    s.append('<path d="%s" fill="%s" stroke="%s" stroke-width="2.5"/>' % (path(BASE), '#8A8478', INK))
    bx, by = P(BASE.centroid.x, BASE.centroid.y); s.append(T(bx, by + 5, 'AIR BASE · STAYS', 15, PAPER, 'middle', 700, 2.5))
    for nm, p in TOWNS.items():
        q = P(p.x, p.y); s.append('<circle cx="%.1f" cy="%.1f" r="5" fill="%s"/>' % (*q, INK))
        s.append('<text x="%.1f" y="%.1f" font-size="13" font-weight="700" fill="%s" text-anchor="middle" letter-spacing="1.6" stroke="%s" stroke-width="3" paint-order="stroke">%s</text>' % (
            q[0], q[1] - 10, INK, PAPER, e(nm.upper())))
    s.append('</g>')
    s.append('<rect x="%d" y="%d" width="%d" height="%d" rx="6" fill="none" stroke="%s" stroke-width="2"/>' % (MX0, MY0, MX1 - MX0, MY1 - MY0, LT))
    # scale bar (m / km) and north
    sx, sy = MX0 + 24, MY1 - 22
    s.append('<rect x="%.1f" y="%.1f" width="%.1f" height="6" fill="%s"/><rect x="%.1f" y="%.1f" width="%.1f" height="6" fill="%s"/>' % (
        sx, sy, 500 * k, INK, sx + 500 * k, sy, 500 * k, PAPER) + '<rect x="%.1f" y="%.1f" width="%.1f" height="6" fill="none" stroke="%s"/>' % (sx, sy, 1000 * k, INK))
    s.append(T(sx, sy - 6, '0', 11, INK, 'middle', 600, .3) + T(sx + 1000 * k, sy - 6, '1 km', 11, INK, 'middle', 600, .3))
    nx, ny = MX1 - 30, MY0 + 50
    s.append('<path d="M%.1f,%.1f l-9,24 l9,-6 l9,6 Z" fill="%s"/>' % (nx, ny - 26, INK) + T(nx, ny + 16, 'N', 13, INK, 'middle', 700, 0))
    s.append(T(MX0 + 18, MY0 + 28, 'FLIGHT CEILING ABOVE THE GROUND · RD 118/2019', 13, INK, 'start', 700, 2).replace('<text ', '<text stroke="%s" stroke-width="4" paint-order="stroke" ' % PAPER, 1))
    s.append(T(*P(*METRO[0].interpolate(0.18, normalized=True).coords[0]), 'METRO L1', 12, BLUEDEEP, 'middle', 700, 1.5).replace('<text ', '<text dy="-10" stroke="%s" stroke-width="4" paint-order="stroke" ' % PAPER, 1))

# ------------------------------------------------------------------ title and the band key (left)
s.append(T(64, 70, 'NEW ALTERNATIVE · THE BASE STAYS, BUILDINGS GROW WITH DISTANCE', 14, TX, 'start', 700, 2.4))
s.append(T(60, 140, 'PLANNING', 64, TX, 'start', 700, -1) + T(60, 204, 'PRINCIPLES', 64, TX, 'start', 700, -1))
s.append(T(64, 244, 'RINGS · SCHEMATIC' if MODE == 'circle' else 'RINGS · AS THE CEILING REALLY RUNS', 16, LT, 'start', 700, 2.6))
ky = 300
for i, (h, fl, use) in enumerate(BANDS):
    y = ky + i * 92
    s.append('<rect x="64" y="%d" width="58" height="58" rx="4" fill="%s" fill-opacity="%.2f" stroke="%s" stroke-width="1.5"/>' % (y, FILL[i], min(1, FILL_OP[i] + .15), LT))
    s.append(T(138, y + 18, h.upper(), 16, TX, 'start', 700, 1.6) + T(138, y + 38, fl, 13, TX, 'start', 600, .3) +
             T(138, y + 55, use, 13, TX, 'start', 400, .3))
s.append(T(64, ky + 4 * 92 + 14, 'the further from the fence,', 15, TX, 'start', 700, .3) + T(64, ky + 4 * 92 + 34, 'the higher we may build', 15, TX, 'start', 700, .3))

# ------------------------------------------------------------------ the section: from the far town to the base, under the ceiling
Y0, G = 860, 1215
s.append('<rect x="0" y="%d" width="%d" height="%d" fill="%s"/>' % (Y0, W, H - Y0, OXBLOOD if DARK else PAPER))
s.append(T(60, Y0 + 40, 'SECTION · FROM THE TOWN TO THE BASE, UNDER THE FLIGHT CEILING', 15, PAPER if DARK else OXBLOOD, 'start', 700, 2.4))
M = 3.3                                                         # px per metre of height (heights to scale; lengths not)
ZONES = [(60, 380, 3), (380, 690, 2), (690, 990, 1), (990, 1240, 0)]   # x from, x to, band index — far to near
CEILM = [(60, 76), (380, 60), (690, 30), (990, 15), (1240, 13), (1330, 10)]
CEIL = [(x, G - m * M) for x, m in CEILM]
ceil_at = lambda x: float(np.interp(x, [q[0] for q in CEILM], [q[1] for q in CEILM]))
# buildings (flat, ours): each as high as its band allows, 1 m under the ceiling (estimate)
def bld(x, w, h, col=CREAM, roof=RED):
    fl = max(1, int((h - 1) // 3)); hh = fl * 3 * M
    out = ['<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (x, G - hh, w, hh, col),
           '<rect x="%.1f" y="%.1f" width="%.1f" height="4" fill="%s"/>' % (x - 2, G - hh - 4, w + 4, roof)]
    for k in range(fl):
        for j in range(int((w - 8) // 14)):
            out.append('<rect x="%.1f" y="%.1f" width="7" height="%.1f" fill="%s"/>' % (x + 7 + j * 14, G - hh + 5 + k * 3 * M, 3 * M - 4, LIGHTBLUE))
    return ''.join(out), fl
lab_fl = {}
for x0_, x1_, b in ZONES:
    if b == 0:
        s.append(tree(x0_ + 40, G, 1.0, 'round', 1) + tree(x0_ + 95, G, 1.1, 'tall', 2) + bench(x0_ + 130, G, .8) +
                 person(x0_ + 128, G, .8, False, 'sit', CHART, BLUEDEEP, 1, 2, 'long') + person(x0_ + 175, G, .8, True, 'walk', BLUEDEEP, INK, 2, 0))
        h_, fl = bld(x0_ + 190, 48, ceil_at(x0_ + 238) - 1); s.append(h_); lab_fl[b] = fl
        continue
    xs = np.linspace(x0_ + 18, x1_ - 150, 2)
    for k, x in enumerate(xs):                                 # each block 1 m under the ceiling at its base-side edge
        h_, fl = bld(x, 80, ceil_at(x + 80) - 1, CREAM, RED if k == 0 else OXBLOOD); s.append(h_); lab_fl[b] = max(lab_fl.get(b, 0), fl)
    s.append(person(x1_ - 30, G, .8, k % 2 == 0, 'walk', RED, INK, 0, 1, 'long') + tree(x1_ - 8, G, .9, 'round', b))
# hill, fence and base on the right
s.append('<path d="M1240,%d Q1290,%d 1330,%d Z" fill="%s"/>' % (G, G - 70, G, GREEN))
s.append(tree(1270, G - 40, .8, 'round', 3) + tree(1300, G - 34, .7, 'tall', 1))
s.append('<path d="M1350,%d V%d M1368,%d V%d M1346,%d H1372" stroke="%s" stroke-width="3"/>' % (G, G - 60, G, G - 60, G - 56, INK if not DARK else CREAM))
s.append('<rect x="1380" y="%d" width="200" height="8" fill="#8A8478"/>' % (G - 6) + plane(1480, G - 2, .9, True, PAPER if DARK else LIGHTBLUE, BLUEDEEP))
# the ceiling line (rises away from the base) with its band heights
s.append('<path d="M%s" fill="none" stroke="%s" stroke-width="3" stroke-dasharray="10 7"/>' % (' L'.join('%.1f,%.1f' % q for q in CEIL[::-1]), LT))
for (x, y), lab in zip(CEIL[1:4], ('60 m', '30 m', '15 m')):
    s.append('<circle cx="%.1f" cy="%.1f" r="5" fill="%s"/>' % (x, y, LT) + T(x, y - 14, lab, 14, LT, 'middle', 700, .5).replace('<text ', '<text stroke="%s" stroke-width="4" paint-order="stroke" ' % (OXBLOOD if DARK else PAPER), 1))
s.append(T(1200, G - 13 * M - 70, 'FLIGHT CEILING', 13, LT, 'middle', 700, 1.5))
# labels under the ground
s.append('<rect x="0" y="%d" width="%d" height="%d" fill="%s"/>' % (G, W, H - G, PAPER))
s.append('<path d="M20,%d H1580" stroke="%s" stroke-width="2"/>' % (G, INK))
for (x0_, x1_, b) in ZONES:
    xm = (x0_ + x1_) / 2; h_, fl_, use = BANDS[b]
    s.append('<rect x="%.1f" y="%d" width="28" height="4" fill="%s"/>' % (xm - 14, G + 12, FILL[b]))
    s.append(T(xm, G + 38, h_.upper(), 17, INK, 'middle', 700, 1.6) + T(xm, G + 58, fl_, 13, INK3, 'middle', 500, .2))
    s.append('<path d="M%.1f,%d V%d" stroke="%s" stroke-width="1" stroke-dasharray="3 4"/>' % (x1_, G + 12, G + 66, INK3))
s.append(T(1290, G + 38, 'HILL · FENCE', 17, INK, 'middle', 700, 1.6) + T(1480, G + 38, 'AIR BASE', 17, INK, 'middle', 700, 1.6) + T(1480, G + 58, 'stays', 13, INK3, 'middle', 500, .2))

FONT_CSS = ''.join("@font-face{font-family:Plex;src:url('file://%s') format('truetype');font-weight:%d}" % (os.path.join(FONTS, f), w)
                   for f, w in (('IBMPlexSans-Regular.ttf', 400), ('IBMPlexSans-Medium.ttf', 500), ('IBMPlexSans-SemiBold.ttf', 600), ('IBMPlexSans-SemiBold.ttf', 700)))
svg = '<svg width="%d" height="%d" viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg" style="font-family:Plex,sans-serif">%s</svg>' % (W, H, W, H, ''.join(s))
NAME = 'rings_%s%s' % (MODE, '_dark' if DARK else '')
open(os.path.join(OUT, NAME + '.html'), 'w', encoding='utf-8').write(
    '<!doctype html><html><head><meta charset="utf-8"><style>%s*{margin:0;padding:0}body{width:%dpx;height:%dpx;overflow:hidden}</style></head><body>%s</body></html>' % (FONT_CSS, W, H, svg))
print(NAME + '.html')
