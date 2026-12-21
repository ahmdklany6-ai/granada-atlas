"""Exercise 2.2 · new alternative "the base stays, we take half the land" (owner, 21 Dec 2026, after the tutors' crit).
First the four basic planning principles, in two sheets:
  bs_1_map.html        — the real map (buildings, streets, Río Dílar, the base, the planned metro L1 extension) with
                         the lines of each principle drawn on it: where the train runs, the noise berm, the river park,
                         the commercial front;
  bs_2_principles.html — the same lines with the map taken away: one principle per panel, drawn as bold diagrams
                         (inspired by how Sasaki presents design principles; our own composition and the atlas palette).
Geometry is real where it can be: planning area and runway (zones_alt1.json), the base, the river, streets, buildings and
the metro track (data/vec). The design moves (the half we take, the train route, berm width, park width, front depth)
are our planning hypothesis — schematic, to be discussed; the berm's height is not set.

usage: python3 tools/ex22_pages/principles_base_stays.py <zones_alt1.json> <out dir> <font dir with IBMPlexSans-*.ttf>
render: node tools/ex22_pages/group_icons_render.js <out dir> bs_
Not part of the site or of the tests."""
import json, glob, os, sys, html, warnings
import numpy as np
from shapely.geometry import shape, box, LineString, Point, Polygon
from shapely.ops import transform, unary_union, substring
from pyproj import Transformer
warnings.filterwarnings('ignore')

ZJ, OUT, FONTS = sys.argv[1:4]
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
VEC = os.path.join(ROOT, 'data', 'vec')
os.makedirs(OUT, exist_ok=True)

# palette (js/palette.js)
RED, CREAM, LIGHTBLUE, CHART, KHAKI, OLIVE, OXBLOOD, BURG, INK = '#992B2A', '#E5E3DA', '#A9C0CB', '#BFB065', '#A49250', '#53461C', '#5A1D22', '#74362D', '#29100C'
PAPER, INK3, REDTINT, BLUEDEEP, BLUEPALE, KHAKIPALE = '#F6F5F0', '#6F625B', '#E6CBC3', '#4F6E80', '#C9D8DF', '#D6CDA6'
C_TRAIN, C_BERM, C_PARK, C_FRONT = BLUEDEEP, OLIVE, KHAKI, RED

# ---------------------------------------------------------------- data
T = Transformer.from_crs(4326, 25830, always_xy=True).transform
WIN = box(440300, 4107700, 444400, 4111700)
def load(fn, pred=lambda p: True):
    out = []
    for f in json.load(open(fn))['features']:
        if not pred(f['properties']): continue
        g = transform(T, shape(f['geometry']))
        if g.intersects(WIN): out.append((f['properties'], g))
    return out
Z = json.load(open(ZJ))
P = shape(Z['planning_area']).buffer(0)
RWY = shape(Z['runway'])
BASE = [g for _, g in load(os.path.join(VEC, 'base_edge.json'), lambda p: p['k'] == 'base')][0]
METRO = load(os.path.join(VEC, 'south_metro.json'))
TRACK = [g for pr, g in METRO if pr['k'] == 'track'][0]
STN = {pr['nm']: g for pr, g in METRO if g.geom_type == 'Point'}
DILAR = [g for pr, g in load(os.path.join(VEC, 'water.json'), lambda p: p.get('nm') == 'Río Dílar')]
DILAR = max(DILAR, key=lambda g: g.length)

# ---------------------------------------------------------------- the moves (planning hypothesis)
pts = np.array(P.exterior.coords)
NEC = pts[np.argmax(pts[:, 0] + pts[:, 1] * .01)]          # north-east corner of the triangle
STIP = pts[np.argmin(pts[:, 1])]                             # south tip (east edge = today's proposed base boundary)
NWC = np.array([441488.0, 4110347.0])                        # north-west corner, on Churriana's edge
east = (STIP - NEC) / np.linalg.norm(STIP - NEC); west_n = np.array([east[1], -east[0]])
if west_n[0] > 0: west_n = -west_n                           # normal pointing west, into the site
def edge_line(d, ext=4000):                                  # a line parallel to the east edge, d m to the west
    a, b = NEC + west_n * d - east * ext, STIP + west_n * d + east * ext
    return LineString([a, b])
def west_of(d):
    l = edge_line(d); a, b = np.array(l.coords)
    return Polygon([a, b, b + west_n * 6000, a + west_n * 6000])
lo, hi = 0.0, 1500.0
for _ in range(60):                                          # the line that leaves half the planning area to the west
    mid = (lo + hi) / 2
    if P.intersection(west_of(mid)).area > P.area / 2: lo = mid
    else: hi = mid
D_HALF = lo
OURS = P.intersection(west_of(D_HALF)).buffer(0)             # the half we take
KEPT = P.difference(OURS).buffer(0)                          # the half that stays with the base
FENCE = edge_line(D_HALF).intersection(P.buffer(1))          # the new base boundary
BERM_W, TRAIN_AT, FRONT_D, PARK_W = 45, 75, 40, 110          # m — schematic widths, to be studied
BERM = OURS.difference(west_of(D_HALF + BERM_W)).buffer(0)
TRAIN_IN = edge_line(D_HALF + TRAIN_AT).intersection(OURS)
fa, fb = sorted(np.array(TRAIN_IN.coords), key=lambda c: -c[1])   # north, south ends inside our half
# north: the train leaves the planned L1 route east of the triangle and runs along the base's edge (its border with
# Churriana) to the new boundary, then turns south along it
NORTH_EDGE = LineString([NWC, NEC])
j = np.array(TRACK.interpolate(TRACK.project(Point(NEC[0] + 350, NEC[1] + 120))).coords[0])
corner = np.array(NORTH_EDGE.interpolate(NORTH_EDGE.project(Point(*fa))).coords[0])
TRAIN = LineString([tuple(j), tuple(NEC + np.array([-40, -25])), tuple(corner + np.array([0, -25])), tuple(fa), tuple(fb)])
TRAIN_ON = LineString([tuple(np.array(TRACK.coords[-1]) * 0 + np.array(STN['Armilla'].coords[0])), tuple(j)])
L1_EAST = substring(TRACK, TRACK.project(Point(*j)), TRACK.length) if TRACK.project(Point(*j)) < TRACK.length / 2 else substring(TRACK, 0, TRACK.project(Point(*j)))
STATIONS = [TRAIN.interpolate(f, normalized=True) for f in (.30, .62, .97)]
TO_GABIAS = LineString([tuple(fb), (fb[0] - 500, fb[1] - 60), tuple(np.array(STN['Las Gabias'].coords[0]) + np.array([150, -500]))])
# the river park: the planned river zone, widened to PARK_W inside our half, carried along the Dílar beyond the site
riv_in = DILAR.intersection(WIN)
PARK = OURS.intersection(DILAR.buffer(PARK_W)).union(shape(Z['zones']['river']).intersection(OURS)).buffer(8).buffer(-8)
pa = DILAR.project(Point(*NWC)); pb = DILAR.project(Point(*STIP))
PARK_RIVER = substring(DILAR, min(pa, pb) - 900, max(pa, pb) + 700)
# the commercial front: Churriana's edge inside our half, FRONT_D deep, ending at the north station
FRONT_LINE = NORTH_EDGE.intersection(OURS.buffer(2))
FRONT = OURS.intersection(NORTH_EDGE.buffer(FRONT_D)).difference(BERM.buffer(TRAIN_AT - BERM_W)).buffer(0)

# ---------------------------------------------------------------- svg helpers (north up)
class View:
    def __init__(s, x0, y0, x1, y1, w):
        s.x0, s.y0, s.x1, s.y1, s.w = x0, y0, x1, y1, w; s.k = w / (x1 - x0); s.h = round((y1 - y0) * s.k)
    def p(s, x, y): return '%.1f,%.1f' % ((x - s.x0) * s.k, (s.y1 - y) * s.k)
    def xy(s, x, y): return (x - s.x0) * s.k, (s.y1 - y) * s.k
    def d(s, g):
        out = []
        for q in getattr(g, 'geoms', [g]):
            if q.is_empty: continue
            if q.geom_type == 'Polygon':
                for r in [q.exterior] + list(q.interiors): out.append('M' + ' L'.join(s.p(*c[:2]) for c in r.coords) + 'Z')
            elif q.geom_type in ('LineString', 'LinearRing'): out.append('M' + ' L'.join(s.p(*c[:2]) for c in q.coords))
            elif q.geom_type == 'GeometryCollection': out.append(s.d(q))
        return ' '.join(out)
    def shp(s, g, fill='none', stroke='none', sw=0, extra=''):
        return '<path d="%s" fill="%s" stroke="%s" stroke-width="%s" fill-rule="evenodd" stroke-linejoin="round" stroke-linecap="round" %s/>' % (s.d(g), fill, stroke, sw, extra)
    def txt(s, x, y, t, size=10, fill=INK3, anchor='middle', weight=400, ls=1, rot=None):
        X, Y = s.xy(x, y); tr = ' transform="rotate(%s %.1f %.1f)"' % (rot, X, Y) if rot is not None else ''
        return '<text x="%.1f" y="%.1f" font-size="%s" fill="%s" text-anchor="%s" font-weight="%s" letter-spacing="%s"%s>%s</text>' % (
            X, Y, size, fill, anchor, weight, ls, tr, html.escape(t))
    def arrow(s, line, col, sw=8, head=None, at_end=True):
        c = np.array(line.coords); a, b = (c[-2], c[-1]) if at_end else (c[1], c[0])
        A, B = np.array(s.xy(*a[:2])), np.array(s.xy(*b[:2])); u = (B - A) / np.linalg.norm(B - A); n = np.array([-u[1], u[0]])
        h = head or sw * 2.4
        return '<path d="M%.1f,%.1f L%.1f,%.1f L%.1f,%.1f Z" fill="%s"/>' % (*(B + u * h * .55), *(B - u * h * .5 + n * h * .75), *(B - u * h * .5 - n * h * .75), col)
    def on_path(s, line, t, col, size=11, weight=600, offset='50%', dy=4, reverse=False, ls=1.4):
        c = list(line.coords); c = c[::-1] if reverse else c
        pid = 'tp%d' % next(PID)
        return ('<path id="%s" d="M%s" fill="none"/><text font-size="%s" font-weight="%s" fill="%s" letter-spacing="%s" dy="%s">'
                '<textPath href="#%s" startOffset="%s" text-anchor="middle">%s</textPath></text>') % (
            pid, ' L'.join(s.p(*q[:2]) for q in c), size, weight, col, ls, dy, pid, offset, html.escape(t))
PID = iter(range(10 ** 6))
def smooth(line, n=1, r=60):
    return line.buffer(r, join_style=1).buffer(-r + .1, join_style=1).exterior if False else line.simplify(15)

FONT_CSS = ''.join("@font-face{font-family:Plex;src:url('file://%s') format('truetype');font-weight:%d}" % (os.path.join(FONTS, f), w)
                   for f, w in (('IBMPlexSans-Regular.ttf', 400), ('IBMPlexSans-Medium.ttf', 500), ('IBMPlexSans-SemiBold.ttf', 600), ('IBMPlexSans-SemiBold.ttf', 700))
                   if os.path.exists(os.path.join(FONTS, f)))
BASE_CSS = FONT_CSS + """*{margin:0;padding:0;box-sizing:border-box}
body{width:1600px;height:1000px;background:%s;font-family:Plex,sans-serif;color:%s;position:relative;overflow:hidden}
.head{position:absolute;left:56px;right:56px;top:34px;display:flex;align-items:baseline;gap:20px;border-bottom:1.5px solid %s;padding-bottom:10px}
.k{font-size:14px;font-weight:600;letter-spacing:2.2px;color:%s;text-transform:uppercase}
h1{font-size:28px;font-weight:600}
.sub{font-size:15px;color:%s;margin-left:auto}
.foot{position:absolute;left:56px;right:56px;bottom:20px;font-size:11px;color:%s;display:flex;gap:22px;align-items:center}
.sw{display:inline-block;width:20px;height:10px;vertical-align:-1px;margin-right:6px}
svg{font-family:Plex,sans-serif;display:block}
""" % ('#FFFFFF', INK, INK, RED, INK3, INK3)

def train_ribbon(v, line, sw, col=C_TRAIN):              # rails: a band with white sleepers
    return (v.shp(line, 'none', col, sw) + v.shp(line, 'none', '#FFFFFF', sw * .62, 'stroke-dasharray="1.6 %.1f" stroke-linecap="butt"' % (sw * .55)) +
            v.shp(line, 'none', col, sw * .22))
def station(v, pt, r=7, col=C_TRAIN):
    X, Y = v.xy(pt.x, pt.y)
    return '<circle cx="%.1f" cy="%.1f" r="%s" fill="#FFFFFF" stroke="%s" stroke-width="%s"/>' % (X, Y, r, col, r * .5)
def walk(v, pt, m, col, label=None, size=9):
    X, Y = v.xy(pt.x, pt.y); R = m * v.k
    s = '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" fill-opacity=".10" stroke="%s" stroke-width="1.3" stroke-dasharray="4 4"/>' % (X, Y, R, col, col)
    if label: s += '<text x="%.1f" y="%.1f" font-size="%s" fill="%s" text-anchor="middle" font-weight="600" letter-spacing=".6">%s</text>' % (X, Y + R - 6, size, col, label)
    return s

# ================================================================ sheet 1: the lines on the real map
B = load(os.path.join(VEC, 'buildings_lite.json'))
S = []
for fn in glob.glob(os.path.join(VEC, 'streets', '44[0-4]_41[01][0-9].json')): S += load(fn)
WAT = load(os.path.join(VEC, 'water.json'))
vm = View(440350, 4108250, 444250, 4111400, 1210)
m = ['<rect width="%d" height="%d" fill="#FBFAF7"/>' % (vm.w, vm.h)]
m.append(vm.shp(BASE, '#EFEDE6', '#B9B2A6', 1))
m.append('<path d="%s" fill="#D9D5CC"/>' % ' '.join(vm.d(g) for _, g in B))
for pr, g in S:
    w = {'motorway': 2.4, 'trunk': 2.2, 'primary': 1.8, 'secondary': 1.5, 'tertiary': 1.2}.get(pr.get('hw'), .6)
    m.append(vm.shp(g, 'none', '#C3BDB2', w))
for pr, g in WAT:
    if g.geom_type.endswith('LineString'): m.append(vm.shp(g, 'none', '#9DB3BE', 1.6 if pr.get('ww') == 'river' else .7))
m.append(vm.shp(RWY, 'none', '#A9A296', 7))
DEF = '<defs><pattern id="kept" patternUnits="userSpaceOnUse" width="7" height="7" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="7" stroke="%s" stroke-width="1.1"/></pattern></defs>' % INK3
m.append(DEF + vm.shp(KEPT, 'url(#kept)', 'none'))
m.append(vm.shp(L1_EAST, 'none', '#8E99A0', 2.2, 'stroke-dasharray="6 4"'))
m.append(vm.shp(OURS, 'none', INK, 1.6))
m.append(vm.shp(PARK, C_PARK) + vm.shp(PARK_RIVER, 'none', C_PARK, 5, 'stroke-opacity=".55"'))
m.append(vm.shp(FRONT, C_FRONT))
m.append(vm.shp(BERM, C_BERM))
m.append(vm.shp(FENCE, 'none', INK, 2, 'stroke-dasharray="2 4"'))
m.append(train_ribbon(vm, TRAIN, 7) + vm.shp(TRAIN_ON, 'none', C_TRAIN, 2.2, 'stroke-dasharray="6 4"'))
m.append(vm.shp(TO_GABIAS, 'none', C_TRAIN, 2, 'stroke-dasharray="3 5"'))
m += [station(vm, s_, 5.5) for s_ in STATIONS]
def callout(n, x, y, tx, ty, col, title, line):
    X, Y = vm.xy(x, y); TX, TY = vm.xy(tx, ty)
    return ('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1"/>' % (X, Y, TX, TY, INK) +
            '<circle cx="%.1f" cy="%.1f" r="13" fill="%s"/><text x="%.1f" y="%.1f" font-size="13" font-weight="700" fill="#fff" text-anchor="middle">%d</text>' % (TX, TY, col, TX, TY + 4.5, n) +
            '<text x="%.1f" y="%.1f" font-size="13" font-weight="600" fill="%s">%s</text>' % (TX + 20, TY - 1, INK, html.escape(title)) +
            '<text x="%.1f" y="%.1f" font-size="10.5" fill="%s">%s</text>' % (TX + 20, TY + 13, INK3, html.escape(line)))
mid_train = TRAIN.interpolate(.55, normalized=True); mid_berm = BERM.representative_point(); mid_park = PARK.representative_point(); mid_front = FRONT.representative_point()
m.append(callout(1, mid_train.x, mid_train.y, 443350, 4109750, C_TRAIN, 'Train along the base edge', 'L1 leaves its planned route and runs by the base'))
m.append(callout(2, mid_berm.x, mid_berm.y + 300, 443350, 4109300, C_BERM, 'Noise berm', 'a low green hill between the base and the train'))
m.append(callout(3, mid_park.x, mid_park.y, 440700, 4109250, C_PARK, 'River park', 'continues along the Río Dílar'))
m.append(callout(4, mid_front.x, mid_front.y, 440700, 4110950, C_FRONT, 'Commercial front', "shops along Churriana's edge, to the station"))
for t, x, y in (('CHURRIANA DE LA VEGA', 442050, 4111150), ('LAS GABIAS', 440750, 4110520), ('ARMILLA', 444000, 4111020), ('AIR BASE', 443800, 4108950),
                ('STAYS WITH', KEPT.centroid.x + 60, KEPT.centroid.y + 40), ('THE BASE', KEPT.centroid.x + 60, KEPT.centroid.y - 50), ('RÍO DÍLAR', 441700, 4109300)):
    m.append(vm.txt(x, y, t, 10, INK3, ls=1.6, rot=-58 if t == 'RÍO DÍLAR' else None))
m.append(vm.shp(LineString([(443650, 4108420), (444150, 4108420)]), 'none', INK, 1.4) + vm.txt(443900, 4108450, '500 m', 9.5, INK))
m.append(vm.txt(444150, 4111300, 'N ↑', 12, INK, 'end', 600))
area_ours, area_kept = OURS.area / 1e6, KEPT.area / 1e6
doc1 = ('<!doctype html><html><head><meta charset="utf-8"><style>%s .map{position:absolute;left:56px;top:96px}'
        '.side{position:absolute;left:1300px;top:110px;width:250px;font-size:13px;line-height:1.45;color:%s}.side b{color:%s}.side p{margin-bottom:12px}</style></head><body>'
        '<div class="head"><div class="k">New alternative · the base stays</div><h1>Where each line runs</h1><div class="sub">We take half of the land the base gives up</div></div>'
        '<svg class="map" width="%d" height="%d" viewBox="0 0 %d %d">%s</svg>'
        '<div class="side"><p><b>Planning area</b> %.2f km²</p><p><b>We take</b> %.2f km² — the half by Churriana and the river.</p>'
        '<p><b>Stays with the base</b> %.2f km² (hatched).</p><p>The new base boundary runs parallel to today\'s, %.0f m further west.</p>'
        '<p>Widths are a hypothesis to be studied: berm %d m, train %d m from the fence, front %d m deep, park up to %d m from the river.</p>'
        '<p>The berm\'s height is not set yet.</p></div>'
        '<div class="foot"><span><span class="sw" style="border-top:2.2px dashed #8E99A0;height:0"></span>planned metro L1 extension (today)</span>'
        '<span><span class="sw" style="background:#EFEDE6;border:1px solid #B9B2A6"></span>air base</span>'
        '<span style="margin-left:auto">Data: OSM via data/vec, planning area from the land-use tool. Planning hypothesis — not a design.</span></div></body></html>') % (
    BASE_CSS, INK3, INK, vm.w, vm.h, vm.w, vm.h, ''.join(m), P.area / 1e6, area_ours, area_kept, D_HALF, BERM_W, TRAIN_AT, FRONT_D, PARK_W)
open(os.path.join(OUT, 'bs_1_map.html'), 'w', encoding='utf-8').write(doc1)

# ================================================================ sheet 2: the map taken away — one principle per panel
PW, PH = 350, 660
xs = [g.bounds for g in (OURS, BERM, PARK, FRONT)]
cx = (OURS.bounds[0] + OURS.bounds[2]) / 2 + 170; cy = (OURS.bounds[1] + OURS.bounds[3]) / 2 - 120
half_w = 820; vp = View(cx - half_w, cy - half_w * PH / PW, cx + half_w, cy + half_w * PH / PW, PW)
GHOST = '#FFFFFF'
def ghosts(v, skip):
    s = []
    if skip != 'park': s.append(v.shp(PARK, GHOST, 'none', 0, 'fill-opacity=".75"'))
    if skip != 'front': s.append(v.shp(FRONT, GHOST, 'none', 0, 'fill-opacity=".75"'))
    if skip != 'berm': s.append(v.shp(BERM, GHOST, 'none', 0, 'fill-opacity=".75"'))
    if skip != 'train': s.append(v.shp(TRAIN, 'none', GHOST, 4, 'stroke-opacity=".8"'))
    return ''.join(s)
def ext(line, a=0, b=0):                                     # extend a line at both ends by a, b m
    c = np.array(line.coords)[:, :2]
    u0 = (c[0] - c[1]) / np.linalg.norm(c[0] - c[1]); u1 = (c[-1] - c[-2]) / np.linalg.norm(c[-1] - c[-2])
    return LineString([tuple(c[0] + u0 * a)] + [tuple(q) for q in c[1:-1]] + [tuple(c[-1] + u1 * b)])

def clip(v, g, pad=14):
    return g.intersection(box(v.x0 + pad / v.k, v.y0 + pad / v.k, v.x1 - pad / v.k, v.y1 - pad / v.k))
def longest(g):
    return max(getattr(g, 'geoms', [g]), key=lambda q: q.length)

def p_train(v):
    s = [ghosts(v, 'train')]
    s += [walk(v, st, 400, C_TRAIN, '5 min walk' if i == 2 else None, 9.5) for i, st in enumerate(STATIONS)]
    tr = longest(clip(v, TRAIN, 26))
    s.append(train_ribbon(v, tr, 13))
    s.append(v.shp(clip(v, TO_GABIAS, 20), 'none', C_TRAIN, 3, 'stroke-dasharray="4 6"'))
    s += [station(v, st, 8) for st in STATIONS]
    s.append(v.arrow(LineString([tr.coords[1], tr.coords[0]]), C_TRAIN, 13))
    X, Y = v.xy(*tr.coords[0][:2])
    s.append('<text x="%.1f" y="%.1f" font-size="10" fill="%s" text-anchor="end" font-weight="600" letter-spacing="1.2">TO ARMILLA · GRANADA</text>' % (X - 4, Y - 26, C_TRAIN))
    a, b = TRAIN_IN.coords[0], TRAIN_IN.coords[-1]
    s.append(v.on_path(LineString([a, b] if a[1] < b[1] else [b, a]), 'ALONG THE BASE EDGE', C_TRAIN, 10.5, 600, '50%', 26))
    e = np.array(clip(v, TO_GABIAS, 20).coords[-1]); X, Y = v.xy(*e)
    s.append('<text x="%.1f" y="%.1f" font-size="10" fill="%s" font-weight="600" letter-spacing=".4">to Las Gabias?</text>' % (X + 4, Y - 18, C_TRAIN))
    s.append('<text x="%.1f" y="%.1f" font-size="9.5" fill="%s" letter-spacing=".3">(to be studied)</text>' % (X + 4, Y - 6, C_TRAIN))
    return ''.join(s)
def p_berm(v):
    s = [ghosts(v, 'berm')]
    s.append(v.shp(BERM, C_BERM))
    fe = np.array(FENCE.coords); top = fe[np.argmax(fe[:, 1])]; bot = fe[np.argmin(fe[:, 1])]
    for f in (.2, .45, .7):                                  # noise from the base, stopped by the berm
        c = top + (bot - top) * f
        X, Y = v.xy(*(c - west_n * 40))
        for k, r in enumerate((10, 19, 28)):
            x0 = X + 34 - k * 9
            s.append('<path d="M%.1f,%.1f a%d,%d 0 0 0 0,%d" fill="none" stroke="%s" stroke-width="2.2" stroke-linecap="round" opacity="%.2f"/>' % (
                x0 + r * .15, Y - r, r, r * 1.3, 2 * r, RED, .45 + .25 * k))
    X, Y = v.xy(*top)
    s.append('<text x="%.1f" y="%.1f" font-size="10" fill="%s" font-weight="600" letter-spacing="1.2" text-anchor="end">NOISE FROM THE BASE</text>' % (X + 60, Y - 22, RED))
    c = top + (bot - top) * .92; X, Y = v.xy(*c)
    s.append('<text x="%.1f" y="%.1f" font-size="10.5" fill="%s" font-weight="600" letter-spacing="1.2" text-anchor="end">GREEN HILL</text>' % (X - 16, Y, C_BERM))
    s.append('<text x="%.1f" y="%.1f" font-size="9.5" fill="%s" text-anchor="end">%d m wide · height to be set</text>' % (X - 16, Y + 13, C_BERM, BERM_W))
    # mini section: base | hill | train | homes (schematic, not to scale)
    ox, oy = 26, v.h - 70
    s.append('<g transform="translate(%d,%d)">' % (ox, oy) +
             '<line x1="0" y1="40" x2="298" y2="40" stroke="%s" stroke-width="1.2"/>' % INK +
             '<path d="M150,40 Q180,4 210,40 Z" fill="%s"/>' % C_BERM +
             '<rect x="118" y="30" width="22" height="10" fill="%s"/>' % C_TRAIN +
             '<rect x="24" y="16" width="20" height="24" fill="#FFFFFF" stroke="%s"/><rect x="54" y="22" width="20" height="18" fill="#FFFFFF" stroke="%s"/>' % (INK3, INK3) +
             '<path d="M270,30 a10,10 0 0 0 0,20 M262,24 a16,16 0 0 0 0,32" fill="none" stroke="%s" stroke-width="2"/>' % RED +
             '<text x="48" y="56" font-size="9" fill="%s" text-anchor="middle">homes</text><text x="129" y="56" font-size="9" fill="%s" text-anchor="middle">train</text>' % (INK3, C_TRAIN) +
             '<text x="180" y="56" font-size="9" fill="%s" text-anchor="middle">hill</text><text x="270" y="68" font-size="9" fill="%s" text-anchor="middle">base</text>' % (C_BERM, INK3) +
             '<text x="0" y="0" font-size="9" fill="%s" letter-spacing=".8">SECTION · SCHEMATIC</text></g>' % INK3)
    return ''.join(s)
def p_park(v):
    s = [ghosts(v, 'park')]
    riv = longest(clip(v, PARK_RIVER.simplify(12), 30))
    s.append(v.shp(riv, 'none', C_PARK, 30, 'stroke-opacity=".40"'))
    s.append(v.shp(PARK, C_PARK))
    s.append(v.shp(riv, 'none', '#FFFFFF', 2.2, 'stroke-dasharray="1 5"'))
    s.append(v.arrow(riv, C_PARK, 18) + v.arrow(riv, C_PARK, 18, at_end=False))
    lab = substring(riv, riv.length * .5, riv.length * .75); lab = LineString([lab.coords[0], lab.coords[-1]])
    s.append(v.on_path(lab, 'RÍO DÍLAR PARK', OLIVE, 10.5, 600, '50%', 30, lab.coords[0][0] > lab.coords[-1][0]))
    for e in (riv.coords[0], riv.coords[-1]):
        X, Y = v.xy(*e[:2])
        s.append('<text x="%.1f" y="%.1f" font-size="10" fill="%s" font-weight="600" text-anchor="%s">continues</text>' % (X + (16 if X < v.w / 2 else -16), Y + 4, OLIVE, 'start' if X < v.w / 2 else 'end'))
    return ''.join(s)
def p_front(v):
    s = [ghosts(v, 'front')]
    s.append(v.shp(FRONT, C_FRONT))
    fl = longest(FRONT_LINE)
    if fl.coords[0][0] > fl.coords[-1][0]: fl = LineString(fl.coords[::-1])
    for t in np.arange(30, fl.length - 10, 48):              # shop units along the street
        a = np.array(fl.interpolate(t).coords[0]); b = np.array(fl.interpolate(t + 1).coords[0])
        u = (b - a) / np.linalg.norm(b - a); n = np.array([u[1], -u[0]])
        s.append(v.shp(LineString([tuple(a - n * 4), tuple(a + n * (FRONT_D + 4))]), 'none', '#FFFFFF', 1.6))
    st = STATIONS[0]
    s.append(v.shp(LineString([fl.coords[-1], (st.x, st.y)]), 'none', C_FRONT, 3, 'stroke-dasharray="2 5"'))
    s.append(station(v, st, 8, C_TRAIN))
    s.append(v.arrow(LineString([fl.coords[-1], (st.x - 25, st.y - 8)]), C_FRONT, 4, 12))
    s.append(v.on_path(fl, 'SHOPS · CAFÉS · SERVICES', C_FRONT, 10.5, 600, '50%', -10))
    X, Y = v.xy(st.x, st.y); s.append('<text x="%.1f" y="%.1f" font-size="10" fill="%s" font-weight="600" text-anchor="end">station</text>' % (X - 2, Y + 24, C_TRAIN))
    c = fl.interpolate(.35, normalized=True); X, Y = v.xy(c.x, c.y)
    s.append('<text x="%.1f" y="%.1f" font-size="10" fill="%s" letter-spacing="1.6" text-anchor="middle">CHURRIANA ↑</text>' % (X, Y - 52, INK3))
    s.append(v.shp(LineString([fl.coords[0], fl.coords[-1]]).parallel_offset(14, 'left') if False else Point(0, 0).buffer(0)))
    return ''.join(s)

PANELS = [('train', 'THE TRAIN', 'BY THE BASE', BLUEPALE, C_TRAIN, p_train,
           'Metro L1 runs along the base edge — the noisiest strip — and leaves the quiet side for homes.'),
          ('berm', 'A HILL', 'AGAINST NOISE', KHAKIPALE, C_BERM, p_berm,
           'A low green berm between the base and the train screens noise and views. Height to be set.'),
          ('park', 'THE RIVER', 'PARK GOES ON', '#E4E6D6', OLIVE, p_park,
           'The park follows the Río Dílar beyond the site, up and down the river.'),
          ('front', 'A SHOPPING', 'FRONT', REDTINT, C_FRONT, p_front,
           "Shops along Churriana's edge stitch the old town to the new one and lead to the station.")]
cells = []
for i, (k, t1, t2, bg, col, fn, cap) in enumerate(PANELS):
    svg = '<svg width="%d" height="%d" viewBox="0 0 %d %d">%s</svg>' % (PW, PH, PW, PH, fn(vp))
    cells.append('<div class="pn" style="background:%s"><div class="n" style="color:%s">%02d</div><div class="t" style="color:%s">%s<br>%s</div>%s'
                 '<div class="c">%s</div></div>' % (bg, col, i + 1, col if col != OLIVE else OLIVE, t1, t2, svg, html.escape(cap)))
doc2 = ('<!doctype html><html><head><meta charset="utf-8"><style>%s'
        '.row{position:absolute;left:56px;top:100px;display:grid;grid-template-columns:repeat(4,358px);column-gap:16px}'
        '.pn{position:relative;height:850px;overflow:hidden;padding-top:118px}'
        '.pn svg{position:absolute;left:4px;top:120px}'
        '.n{position:absolute;left:20px;top:16px;font-size:14px;font-weight:700;letter-spacing:1px}'
        '.t{position:absolute;left:20px;top:36px;font-size:32px;line-height:.98;font-weight:700;letter-spacing:-.6px}'
        '.c{position:absolute;left:20px;right:20px;bottom:18px;font-size:13px;line-height:1.4;color:%s}'
        '</style></head><body>'
        '<div class="head"><div class="k">New alternative · the base stays</div><h1>Planning principles</h1><div class="sub">We take half the land — four basic moves</div></div>'
        '<div class="row">%s</div>'
        '<div class="foot" style="bottom:14px"><span style="margin-left:auto">Drawn from the real lines of the site, the map taken away. Planning hypothesis — schematic, not a design.</span></div>'
        '</body></html>') % (BASE_CSS, INK, ''.join(cells))
open(os.path.join(OUT, 'bs_2_principles.html'), 'w', encoding='utf-8').write(doc2)
print('planning area %.2f km2 · ours %.2f · kept %.2f · boundary moved %.0f m west · train %.0f m' % (P.area / 1e6, area_ours, area_kept, D_HALF, TRAIN.length))
