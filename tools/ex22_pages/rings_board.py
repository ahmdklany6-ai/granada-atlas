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
BANDS = [('0–15 m', '≈ 1–4 floors', 'THE BELT: public · shops · parks'),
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
    # ------------------------------------------------------------------ half rings (owner, 22 Dec: "cut half the circle")
    # the base sits on the cut line; the first ring is THE BELT (public, shops, parks); the metro runs over the base and on
    # its right; the river and its park come in from the north-west; a bike loop runs around everything. Schematic.
    C = np.array([1000.0, 846.0]); RB = 115; RR = [RB + 100, RB + 190, RB + 285, RB + 400]
    half = lambda r: 'M%.1f,%.1f A%.1f,%.1f 0 0 1 %.1f,%.1f Z' % (C[0] - r, C[1], r, r, C[0] + r, C[1])
    arc = lambda r, a0, a1, n=80: [C + r * np.array([math.cos(math.radians(t)), -math.sin(math.radians(t))]) for t in np.linspace(a0, a1, n)]
    pl = lambda pts: 'M' + ' L'.join('%.1f,%.1f' % tuple(q) for q in pts)
    def stroke(d, col, w, dash=None, op=1):
        return '<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round" opacity="%s"%s/>' % (
            d, col, w, op, ' stroke-dasharray="%s"' % dash if dash else '')
    def on_line(pts, text, col, size=13, off='50%', dy=5, ls=2.5):
        i = 'p%d' % next(PID)
        return ('<path id="%s" d="%s" fill="none"/><text font-size="%s" font-weight="700" fill="%s" letter-spacing="%s" dy="%s">'
                '<textPath href="#%s" startOffset="%s" text-anchor="middle">%s</textPath></text>') % (i, pl(pts), size, col, ls, dy, i, off, e(text))
    s.append('<clipPath id="top"><rect x="0" y="0" width="%d" height="%.1f"/></clipPath><g clip-path="url(#top)">' % (W, C[1]))
    for i in range(3, -1, -1):
        s.append('<path d="%s" fill="%s" fill-opacity="%.2f" stroke="%s" stroke-width="2" stroke-dasharray="6 7"/>' % (half(RR[i]), FILL[i], FILL_OP[i], LT))
    # THE BELT: everything close to the base is public, shops or parks — a stronger edge and its uses
    s.append(stroke(half(RR[0])[:-2], CHART, 4))
    for t, kind in ((160, 'garden'), (134, 'shops'), (110, 'market'), (62, 'cafe'), (36, 'play')):
        q = C + (RB + 52) * np.array([math.cos(math.radians(t)), -math.sin(math.radians(t))])
        s.append(icon(q[0], q[1], kind, 14, PAPER, OXBLOOD))
    for t in (165, 140, 108, 76, 50, 25):
        q = C + (RB + 80) * np.array([math.cos(math.radians(t)), -math.sin(math.radians(t))])
        s.append(tree(q[0], q[1] + 4, .42, 'round', int(t) % 4))
    s.append(on_line(arc(RB + 24, 178, 2), 'THE BELT · PUBLIC · SHOPS · PARKS', PAPER, 14, '50%', 5, 3))
    # the river and its park, from the north-west down to the cut line
    # the owner's black line (22 Dec, second drawing), traced from the screenshot: the river ON the line (west), the park east of it,
    # smooth, not meandering ("ميكنش ملولب كثير")
    RIV = [(482, 247), (478, 279), (482, 310), (492, 342), (516, 374), (547, 406), (581, 438), (617, 470), (638, 501), (653, 533),
           (658, 565), (661, 586), (663, 629), (667, 671), (671, 703), (675, 735), (676, 767), (691, 788), (707, 820), (736, 846)]
    from scipy.interpolate import make_interp_spline
    def _nrm(a):
        n = np.gradient(a, axis=0); n = np.c_[n[:, 1], -n[:, 0]]; return n / np.linalg.norm(n, axis=1)[:, None]
    u = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(RIV, float), axis=0).T))]; u /= u[-1]
    sp = make_interp_spline(u, np.array(RIV, float), k=3); tt = np.linspace(0, 1, 400); rv0 = sp(tt); n0 = _nrm(rv0)
    rv = rv0; nrm = n0
    park = rv0 + n0 * 32                                             # the park east of the river (the base side)
    s.append(stroke(pl(park), GREEN, 46))
    for k in range(20, 400, 40):
        s.append(tree(*(rv0[k] + n0[k] * 34 + [0, 8]), .5, ('round', 'tall')[k % 2], k % 4))
    s.append(stroke(pl(rv), LIGHTBLUE, 16) + stroke(pl(rv), BLUEDEEP, 2, None, .5))
    s.append(on_line(rv0[60:230] - n0[60:230] * 16, 'RÍO DÍLAR', BLUEDEEP if not DARK else LIGHTBLUE, 13, '50%', 5, 2.5))
    s.append(on_line(park[200:360], 'RIVER PARK', PAPER, 13, '50%', 5, 2.5))
    # the bike loop around everything (owner's black line)
    RBK = RR[1]                                                  # owner, 22 Dec: "make this ring the bike one"
    bk = arc(RBK, 180, 0, 160)
    s.append(stroke(pl(bk), INK, 9) + stroke(pl(bk), CHART, 3, '10 8'))
    s.append(on_line(arc(RBK - 24, 122, 58), 'BIKE LOOP AROUND THE BASE', PAPER if DARK else OXBLOOD, 13, '50%', 5, 2.5))
    for t in (140, 40):
        q = C + RBK * np.array([math.cos(math.radians(t)), -math.sin(math.radians(t))])
        s.append('<g transform="translate(%.1f %.1f) rotate(%.1f)">%s</g>' % (q[0], q[1], 90 - t, cyclist(0, -3, .42, False, RED, CHART, BLUEDEEP, t % 5, 1)))
    # the metro: over the base and down its right side, on the belt's outer edge
    mt = arc(RR[0], 172, 0, 140)
    s.append(stroke(pl(mt), BLUEDEEP, 12) + stroke(pl(mt), PAPER, 7, '3 5') + stroke(pl(mt), BLUEDEEP, 2))
    for t in (95, 30):
        q = C + RR[0] * np.array([math.cos(math.radians(t)), -math.sin(math.radians(t))])
        s.append(icon(q[0], q[1], 'stop', 15, BLUEDEEP, PAPER))
    s.append(on_line(arc(RR[0] + 22, 160, 120), 'METRO', PAPER, 13, '50%', 5, 3))
    # the towns north of the base at their real bearing (distance schematic)
    c0 = BASE.centroid
    for nm, p in TOWNS.items():
        a = math.atan2(p.y - c0.y, p.x - c0.x)
        if not 0 < a < math.pi:
            continue
        r = RR[1] + 30 + min(p.distance(BASE), 2300) / 2300 * 60
        if nm == 'Las Gabias': r = 440                           # clear of the river park
        q = C + r * np.array([math.cos(a), -math.sin(a)])
        s.append('<circle cx="%.1f" cy="%.1f" r="8" fill="%s" stroke="%s" stroke-width="3"/>' % (*q, PAPER, OXBLOOD))
        s.append(T(q[0], q[1] - 15, nm.upper(), 13, PAPER if DARK else INK, 'middle', 700, 1.6))
    # the base: half a disc on the cut line, with the owner's picture
    src = os.environ.get('BASE_IMG')
    s.append('<path d="%s" fill="%s"/>' % (half(RB + 5), PAPER))
    if src:
        s.append('<clipPath id="bclip"><path d="%s"/></clipPath>' % half(RB))
        s.append('<image href="%s" x="%.1f" y="%.1f" width="%d" height="%d" preserveAspectRatio="xMidYMid slice" clip-path="url(#bclip)"/>' % (
            img_uri(Image.open(src).convert('RGB'), 'JPEG'), C[0] - RB, C[1] - RB, 2 * RB, RB))
    s.append('<path d="%s" fill="none" stroke="%s" stroke-width="3.5"/>' % (half(RB), LT))
    s.append('</g>')
    s.append('<path d="M0,%.1f H%d" stroke="%s" stroke-width="3"/>' % (C[1], W, LT))
    s.append(T(C[0], C[1] - 12, 'AIR BASE · STAYS', 14, INK, 'middle', 700, 3).replace('<text ', '<text stroke="%s" stroke-width="5" paint-order="stroke" ' % PAPER, 1))
    # the flight path out of the base with a plane over it (owner, 22 Dec: "draw the flight line and a plane above it")
    fa, fb = np.array([C[0] + RB * .96, C[1] - RB * .28]), np.array([1600.0, 548.0])
    s.append('<path d="M%.1f,%.1f L%.1f,%.1f" stroke="%s" stroke-width="3" stroke-dasharray="12 8"/>' % (*fa, *fb, LT))
    fp = fa + (fb - fa) * .5; fang = math.degrees(math.atan2(fb[1] - fa[1], fb[0] - fa[0]))
    s.append('<g transform="translate(%.1f %.1f) rotate(%.1f)">%s</g>' % (fp[0], fp[1] - 4, fang, plane(0, 0, .55, False, PAPER, BLUEDEEP, False)))
    lp = fa + (fb - fa) * .8
    s.append('<text x="%.1f" y="%.1f" font-size="13" font-weight="700" fill="%s" letter-spacing="2" text-anchor="middle" transform="rotate(%.1f %.1f %.1f)">FLIGHT PATH</text>' % (
        lp[0], lp[1] - 10, PAPER if DARK else OXBLOOD, fang, lp[0], lp[1]))
    # zoom circles with the owner's renders, each tied by a leader to its place (owner, 22 Dec: "use the renders from before")
    def zoom_img(cx, cy, r, src, label, anchor):
        if not src or not os.path.exists(src):
            return ''
        i = 'z%d' % next(PID); im = Image.open(src).convert('RGB'); im.thumbnail((360, 360))
        ax, ay = anchor; v = np.array([ax - cx, ay - cy], float); v /= np.linalg.norm(v); ex, ey = cx + v[0] * (r + 4), cy + v[1] * (r + 4)
        return ('<path d="M%.1f,%.1f L%.1f,%.1f" stroke="%s" stroke-width="2"/><circle cx="%.1f" cy="%.1f" r="5" fill="%s"/>' % (ex, ey, ax, ay, LT, ax, ay, LT) +
                '<circle cx="%.1f" cy="%.1f" r="%d" fill="%s"/><clipPath id="%s"><circle cx="%.1f" cy="%.1f" r="%d"/></clipPath>' % (cx, cy, r + 4, PAPER, i, cx, cy, r) +
                '<image href="%s" x="%.1f" y="%.1f" width="%d" height="%d" preserveAspectRatio="xMidYMid slice" clip-path="url(#%s)"/>' % (img_uri(im, 'JPEG'), cx - r, cy - r, 2 * r, 2 * r, i) +
                '<circle cx="%.1f" cy="%.1f" r="%d" fill="none" stroke="%s" stroke-width="3"/>' % (cx, cy, r + 4, LT) +
                on_arc(cx, cy, r + 10, label, PAPER if DARK else OXBLOOD, 13, False, 2.5))
    IMG = os.environ.get('IMG_DIR', '')
    J = lambda f: os.path.join(IMG, f)
    s.append(zoom_img(300, 330, 74, J('park_sq.jpg'), 'RIVER PARK', tuple(park[95])))
    s.append(zoom_img(720, 170, 56, J('shops_sq.jpg'), 'SHOPS ON THE BELT', (905, 660)))
    s.append(zoom_img(1152, 104, 60, J('tram_stop_bg.jpg'), 'THE STOP', (985, 632)))
    s.append(zoom_img(1405, 207, 56, J('front_sq.jpg'), 'SHOPS ON THE FRONT', (1148, 725)))
    s.append(zoom_img(1515, 335, 50, J('homes_sq.jpg'), 'HOMES, HIGHER OUT', (1490, 715)))
    # the buildings growing outward on the cut line, right of the base (owner, 22 Dec: "add this back"); floors ≈ schematic
    g0 = C[1]
    def block(x, w, fl, col=CREAM, roof=RED):
        h = fl * 4.4; out = ['<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (x, g0 - h, w, h, col),
                             '<rect x="%.1f" y="%.1f" width="%.1f" height="3" fill="%s"/>' % (x - 1, g0 - h - 3, w + 2, roof)]
        for k in range(fl):
            for j in range(max(1, int((w - 2) // 8))):
                out.append('<rect x="%.1f" y="%.1f" width="3.6" height="2.4" fill="%s"/>' % (x + 3 + j * 8, g0 - h + 3 + k * 4.4, LIGHTBLUE))
        return ''.join(out), g0 - h - 3
    tops = []
    x0b = C[0] + RB
    s.append(tree(x0b + 18, g0, .5, 'round', 1) + awning_shop(x0b + 34, g0, 30, 18) + tree(x0b + 80, g0, .45, 'tall', 2))
    tops.append(g0 - 40)
    for i, fls in enumerate(((5, 7), (11, 14), (18, 22)), 1):
        r0, r1 = RR[i - 1], RR[i]; xa = C[0] + r0 + 10; span = r1 - r0 - 20; bw = span / 2 - 4
        h1, t1 = block(xa, bw, fls[0] if isinstance(fls, tuple) else fls)
        h2, t2 = block(xa + bw + 8, bw, fls[1] if isinstance(fls, tuple) else fls, CREAM, OXBLOOD)
        s.append(h1 + h2); tops.append(min(t1, t2))
    for i, (h, fl, use) in enumerate(BANDS):                    # each ring's height above its buildings
        r0 = RR[i - 1] if i else RB; xm = C[0] + (r0 + RR[i]) / 2
        col = PAPER if (i < 2 or DARK) else OXBLOOD
        s.append(T(xm, tops[i] - 24, h, 13, col, 'middle', 700, .5) + T(xm, tops[i] - 8, fl, 11, col, 'middle', 500, 0))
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
s.append(T(64, 244, 'RINGS · THE BELT AROUND THE BASE' if MODE == 'circle' else 'RINGS · AS THE CEILING REALLY RUNS', 16, LT, 'start', 700, 2.6))
ky = 300
for i, (h, fl, use) in enumerate(BANDS if MODE == 'real' else []):
    y = ky + i * 92
    s.append('<rect x="64" y="%d" width="58" height="58" rx="4" fill="%s" fill-opacity="%.2f" stroke="%s" stroke-width="1.5"/>' % (y, FILL[i], min(1, FILL_OP[i] + .15), LT))
    s.append(T(138, y + 18, h.upper(), 16, TX, 'start', 700, 1.6) + T(138, y + 38, fl, 13, TX, 'start', 600, .3) +
             T(138, y + 55, use, 13, TX, 'start', 400, .3))
if MODE == 'real': s.append(T(64, ky + 4 * 92 + 14, 'the further from the fence,', 15, TX, 'start', 700, .3) + T(64, ky + 4 * 92 + 34, 'the higher we may build', 15, TX, 'start', 700, .3))

# ------------------------------------------------------------------ the section: from the far town to the base, under the ceiling
Y0, G = 860, 1215
s.append('<rect x="0" y="%d" width="%d" height="%d" fill="%s"/>' % (Y0, W, H - Y0, OXBLOOD if DARK else PAPER))
s.append(T(60, Y0 + 40, 'SECTION · FROM THE TOWN TO THE BASE, UNDER THE FLIGHT CEILING', 15, PAPER if DARK else OXBLOOD, 'start', 700, 2.4))
_sec0 = len(s)
M = 3.3                                                         # px per metre of height (heights to scale; lengths not)
ZONES = [(60, 380, 3), (380, 690, 2), (690, 990, 1), (990, 1240, 0)]   # x from, x to, band index — far to near
CEILM = [(60, 76), (380, 60), (690, 30), (990, 15), (1240, 13), (1330, 10)]
CEIL = [(x, G - m * M) for x, m in CEILM]
ceil_at = lambda x: float(np.interp(x, [q[0] for q in CEILM], [q[1] for q in CEILM]))
# buildings (flat, ours): each as high as its band allows, 1 m under the ceiling (estimate); the programme on the ground floors
def bld(x, w, h, col=CREAM, roof=RED, shops=False, ic=None):
    fl = max(1, int((h - 1) // 3)); hh = fl * 3 * M
    out = ['<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (x, G - hh, w, hh, col),
           '<rect x="%.1f" y="%.1f" width="%.1f" height="4" fill="%s"/>' % (x - 2, G - hh - 4, w + 4, roof)]
    for k in range(fl - (1 if shops else 0)):
        for j in range(int((w - 8) // 14)):
            out.append('<rect x="%.1f" y="%.1f" width="7" height="%.1f" fill="%s"/>' % (x + 7 + j * 14, G - hh + 5 + k * 3 * M, 3 * M - 4, LIGHTBLUE))
    if shops:                                                   # shops on the ground floor: glass and a striped awning
        out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (x + 4, G - 3 * M + 3, w - 8, 3 * M - 3, LIGHTBLUE))
        n = max(3, int(w // 12))
        for k in range(n):
            out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="6" fill="%s"/>' % (x + k * w / n, G - 3 * M - 1, w / n, RED if k % 2 == 0 else PAPER))
    if ic:
        out.append(icon(x + w / 2, G - hh / 2 - (4 if shops else 0), ic, 13, BLUEDEEP, PAPER))
    return ''.join(out), fl
ink = INK if not DARK else CREAM
# OVER 60 m: towers of homes and offices, shops and a café below
s.append(bld(75, 82, ceil_at(157) - 1, CREAM, RED, True, 'homes')[0] + bld(175, 82, ceil_at(257) - 1, CREAM, OXBLOOD, True, 'cafe')[0])
s.append(person(285, G, .8, False, 'walk', RED, INK, 0, 1, 'long') + tree(320, G, .9, 'round', 1) + person(350, G, .75, True, 'walk', BLUEDEEP, INK, 2, 0))
# 30–60 m: homes with shops below, a school
s.append(bld(395, 82, ceil_at(477) - 1, CREAM, RED, True, 'shops')[0] + bld(495, 110, 10, PAPER if not DARK else CREAM, BLUEDEEP, False, 'school')[0])
s.append(tree(625, G, .8, 'round', 2) + child(650, G, .75, False, 'walk') + person(668, G, .8, True, 'walk', CHART, INK, 1, 3, 'long'))
# 15–30 m: homes with shops below, a health centre, the bike ring
s.append(bld(705, 82, ceil_at(787) - 1, CREAM, OXBLOOD, True, 'market')[0] + bld(805, 84, 7, PAPER if not DARK else CREAM, RED, False, 'health')[0])
s.append('<rect x="900" y="%d" width="86" height="7" fill="%s"/>' % (G - 6, RED) + cyclist(940, G - 4, .6, False, RED, CHART, BLUEDEEP, 2, 1))
# THE BELT 0–15 m: the metro stop, shops, a public building, the park
s.append('<rect x="994" y="%d" width="86" height="4" fill="%s"/>' % (G - 4, INK3) +
         '<rect x="996" y="%d" width="82" height="5" fill="%s"/><rect x="1000" y="%d" width="3" height="%d" fill="%s"/><rect x="1071" y="%d" width="3" height="%d" fill="%s"/>' % (
             G - 42, RED, G - 38, 34, RED, G - 38, 34, RED))
s.append(tram(1000, G - 4, .3, False, PAPER, BLUEDEEP, LIGHTBLUE, 240) + icon(1037, G - 62, 'stop', 12, BLUEDEEP, PAPER))
s.append(person(1062, G, .62, True, 'walk', CHART, INK, 1, 0))
s.append(awning_shop(1092, G, 54, int((ceil_at(1146) - 3) * M)) + bld(1156, 56, ceil_at(1212) - 2, PAPER if not DARK else CREAM, OXBLOOD, False, 'community')[0])
s.append(tree(1222, G, .62, 'round', 1))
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
    prog = {3: 'homes · offices · shops & café below', 2: 'homes · shops below · school', 1: 'homes · market · health · bike ring',
            0: 'metro stop · shops · public · park'}[b]
    s.append(T(xm, G + 36, ('THE BELT · ' if b == 0 else '') + h_.upper(), 16, INK, 'middle', 700, 1.6) + T(xm, G + 55, fl_, 12, INK3, 'middle', 500, .2) +
             T(xm, G + 73, prog, 12, INK, 'middle', 600, .2))
    s.append('<path d="M%.1f,%d V%d" stroke="%s" stroke-width="1" stroke-dasharray="3 4"/>' % (x1_, G + 12, G + 66, INK3))
s.append(T(1290, G + 38, 'HILL · FENCE', 17, INK, 'middle', 700, 1.6) + T(1480, G + 38, 'AIR BASE', 17, INK, 'middle', 700, 1.6) + T(1480, G + 58, 'stays', 13, INK3, 'middle', 500, .2))

if os.environ.get('SECTION_IMG'):                               # owner, 22 Dec: the section in 3D, from the owner's pictures (not in the repo)
    del s[_sec0:]
    _sj = json.load(open(os.path.splitext(os.environ['SECTION_IMG'])[0] + '.json')); SX, _sh = _sj['centres'], _sj['height']
    s.append('<image href="%s" x="0" y="%.1f" width="1600" height="%.1f"/>' % (img_uri(Image.open(os.environ['SECTION_IMG'])), G - _sh + 2, _sh))
    # the flight ceiling over the pictures: high far from the base, low at the fence
    cy0, cy1 = G - _sh - 6, G - _sh * .62
    s.append('<path d="M40,%.1f L%.1f,%.1f" fill="none" stroke="%s" stroke-width="3" stroke-dasharray="10 7"/>' % (cy0, SX[7], cy1, LT))
    s.append(T(48, cy0 - 12, 'FLIGHT CEILING · rises away from the base', 13, LT, 'start', 700, 1.2))
    s.append('<rect x="0" y="%d" width="%d" height="%d" fill="%s"/>' % (G, W, H - G, PAPER))
    s.append('<path d="M20,%d H1580" stroke="%s" stroke-width="2"/>' % (G, INK))
    LAB = (('OVER 60 M', 'towers · offices · shops', FILL[3]), ('30–60 M', 'homes · shops below', FILL[2]), ('BIKE RING', 'trees · bikes', RED),
           ('15–30 M', 'homes · school · health', FILL[1]), ('METRO STOP', 'on the belt', BLUEDEEP), ('METRO', 'line 1', BLUEDEEP),
           ('THE BELT', 'park · public', FILL[0]), ('FENCE', 'base edge', INK), ('AIR BASE', 'stays', OXBLOOD))
    for a_, b_ in zip(SX, SX[1:]):
        s.append('<path d="M%.1f,%d V%d" stroke="%s" stroke-width="1" stroke-dasharray="3 4"/>' % ((a_ + b_) / 2, G + 12, G + 66, INK3))
    for x, (lab, sub, col) in zip(SX, LAB):
        s.append('<rect x="%.1f" y="%d" width="28" height="4" fill="%s"/>' % (x - 14, G + 12, col))
        s.append(T(x, G + 38, lab, 16, INK, 'middle', 700, 1.4) + T(x, G + 58, sub, 12, INK3, 'middle', 500, .2))

FONT_CSS = ''.join("@font-face{font-family:Plex;src:url('file://%s') format('truetype');font-weight:%d}" % (os.path.join(FONTS, f), w)
                   for f, w in (('IBMPlexSans-Regular.ttf', 400), ('IBMPlexSans-Medium.ttf', 500), ('IBMPlexSans-SemiBold.ttf', 600), ('IBMPlexSans-SemiBold.ttf', 700)))
svg = '<svg width="%d" height="%d" viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg" style="font-family:Plex,sans-serif">%s</svg>' % (W, H, W, H, ''.join(s))
NAME = 'rings_%s%s' % (MODE, '_dark' if DARK else '')
open(os.path.join(OUT, NAME + '.html'), 'w', encoding='utf-8').write(
    '<!doctype html><html><head><meta charset="utf-8"><style>%s*{margin:0;padding:0}body{width:%dpx;height:%dpx;overflow:hidden}</style></head><body>%s</body></html>' % (FONT_CSS, W, H, svg))
print(NAME + '.html')
