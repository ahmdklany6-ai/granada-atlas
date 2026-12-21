"""Exercise 2.2 · "the base stays" — a first trial master plan (owner, 21 Dec 2026).
Drawn on the real site: the existing fabric in black and white, the greens as soft washes, the Río Dílar running out of
the frame. Inside our half the owner's principles sit on the real geometry: metro line 1 along the base edge, metro
line 2 along Churriana's edge, the green hill between the train and the base, the park along the river, the shopping
front on Churriana's edge. Streets inside the half continue Churriana's streets; blocks, widths and the line-2 route are
our planning hypothesis (schematic). No heights are set.
usage: [BAU=<bau.json>] python3 tools/ex22_pages/masterplan_base_stays.py <zones_alt1.json> <out dir> <font dir>
render: node tools/ex22_pages/group_icons_render.js <out dir> mp_
Not part of the site or of the tests."""
import os, sys, glob, html, json
import numpy as np
from shapely.geometry import LineString, Point, Polygon, box, MultiLineString
from shapely.ops import unary_union, substring, polygonize, linemerge

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'principles_base_stays.py'), encoding='utf-8').read()
_top, _rest = _src.split('# ---------------------------------------------------------------- svg helpers')
_helpers = _rest.split('# ================================================================ sheet 1')[0]
__file__ = os.path.join(HERE, 'principles_base_stays.py')
exec(_top); exec(_helpers.split("\n", 1)[1])                                   # data, the half, the moves, View (no sheets written)
GREEN, GREEN2 = '#7E8B4A', '#97A15A'

# ---------------------------------------------------------------- the plan (planning hypothesis)
u_n = np.array(NEC) - np.array(NWC); u_n /= np.linalg.norm(u_n)        # along Churriana's edge (≈ east-north-east)
v_n = np.array([-u_n[1], u_n[0]])                                        # across it (north)
STREETS = []
for fn in glob.glob(os.path.join(VEC, 'streets', '44[0-4]_41[01][0-9].json')): STREETS += load(fn)
# 1. Churriana's streets that reach the edge continue into the half (the mentors: draw the continued roads)
INNER = OURS.difference(BERM.buffer(TRAIN_AT - BERM_W + 15)).difference(PARK.buffer(10)).buffer(0)
cont = []
for pr, g in STREETS:
    for q in getattr(g, 'geoms', [g]):
        if q.geom_type != 'LineString' or q.intersects(OURS.buffer(-5)): continue
        c = np.array(q.coords)
        for a, b in ((c[-2], c[-1]), (c[1], c[0])):
            if NORTH_EDGE.distance(Point(*b)) > 35 or OURS.distance(Point(*b)) > 35: continue
            d = (b - a) / max(np.linalg.norm(b - a), 1e-6)
            if d @ -v_n < .55: continue                       # must point into the half (southwards)
            l = LineString([tuple(b), tuple(b + d * 1500)]).intersection(INNER)
            l = max(getattr(l, 'geoms', [l]), key=lambda z: z.length) if not l.is_empty else l
            if not l.is_empty and l.length > 120 and all(l.distance(o) > 70 for o in cont): cont.append(l)
# 2. a grid in Churriana's direction fills the rest (blocks ≈ 95 × 75 m)
ox = np.array(NWC); grid = []
for k in range(-30, 30):
    p = ox + u_n * k * 95; grid.append(LineString([tuple(p - v_n * 3000), tuple(p + v_n * 3000)]))
    p = ox + v_n * k * 75; grid.append(LineString([tuple(p - u_n * 3000), tuple(p + u_n * 3000)]))
grid = [g.intersection(INNER) for g in grid]
grid = [g for g in grid if not g.is_empty and all(g.distance(c) > 40 or g.length > 400 for c in cont)]
MAIN = unary_union(cont); LOCAL = unary_union(grid)
cells = [c for c in polygonize(unary_union([INNER.boundary, MAIN, LOCAL])) if c.representative_point().within(INNER)]
blocks, squares = [], []
SQ = [TRAIN.interpolate(f, normalized=True) for f in (.30, .62)]
for c in cells:
    c = c.buffer(-7, join_style=2)                            # street space
    if c.is_empty or c.area < 900: continue
    blocks.append(c)
for s_ in [Point(*TRAIN.coords[2])] + STATIONS[1:]:          # a small green square by each stop
    near = sorted(blocks, key=lambda b: b.distance(s_))[:2]
    for b in near: blocks.remove(b); squares.append(b)
FRONT_B = [b for b in blocks if b.distance(NORTH_EDGE) < 60]
HOMES = [b for b in blocks if b.distance(NORTH_EDGE) >= 60]
from shapely import affinity
def villas(b, hw=11.0, hd=12.0, step=19.0, sb=5.0):
    """detached houses on their lots, set back from the street, like Churriana's houses (schematic: one house a lot)"""
    r = b.minimum_rotated_rectangle; c = np.array(r.exterior.coords)
    e = max((c[1] - c[0], c[2] - c[1]), key=np.linalg.norm); ang = np.degrees(np.arctan2(e[1], e[0]))
    q = affinity.rotate(b, -ang, origin=b.centroid); x0, y0, x1, y1 = q.bounds; inner = q.buffer(-2.5, join_style=2)
    if y1 - y0 > 70: rows = list(np.arange(y0 + sb + hd / 2, y1 - sb - hd / 2 + .1, 24.0))   # a big block: lanes of lots
    else: rows = [y0 + sb + hd / 2, y1 - sb - hd / 2] if y1 - y0 > 2 * (hd + sb) + 4 else [(y0 + y1) / 2]
    out = []
    for yc in rows:
        for xc in np.arange(x0 + sb + hw / 2, x1 - sb, step):
            h = box(xc - hw / 2, yc - hd / 2, xc + hw / 2, yc + hd / 2)
            if inner.contains(h): out.append(affinity.rotate(h, ang, origin=b.centroid))
    return out
VILLAS = [h for b in HOMES for h in villas(b)]
def perimeter(b, d=11):                                       # a perimeter block with a courtyard (schematic)
    inner = b.buffer(-d, join_style=2)
    return b.difference(inner) if inner.area > 400 else b
# metro line 2: from the north station along Churriana's edge to Las Gabias (route to be studied)
s_n = np.array(TRAIN.coords[2]); L2 = LineString([tuple(s_n + v_n * 18), tuple(np.array(NWC) + v_n * 18 + u_n * -20),
                                                    tuple(np.array(NWC) + v_n * 30 - u_n * 260), STN['Las Gabias'].coords[0]])
ST1 = [Point(*TRAIN.coords[2])] + STATIONS[1:]
ST2 = [L2.interpolate(.38, normalized=True)]

# ---------------------------------------------------------------- drawing
W, H = 1600, 1100
CIRC = (512, 512, 412)                                        # the plan sits in a circle (owner's sketch, 21 Dec)
cx, cy = OURS.centroid.x + 520, OURS.centroid.y - 80
SPAN = 3300
v = View(cx - SPAN / 2, cy - SPAN * (H - 80) / W / 2, cx + SPAN / 2, cy + SPAN * (H - 80) / W / 2, W)
FAB_IN = box(v.x0, v.y0, v.x1, v.y1)
B = []                                                        # all buildings (data/vec/buildings tiles), not the light set
for fn in glob.glob(os.path.join(VEC, 'buildings', '44[0-4]_41[01][0-9].json')): B += load(fn)
B = [(pr, g.buffer(0)) for pr, g in B]
# the owner counts the town as the plans in force leave it by 2040 as the present state (as on the alternatives' sheets):
# BAU=<bau.json> (west_plan.py full frame_NW.json with BASELINE=1 DUMP_BAU=…, DIP=<Diputación planning layers>) adds those houses
if os.environ.get('BAU'):
    B += [({'bau': 1}, Polygon(o['r']).buffer(0)) for o in json.load(open(os.environ['BAU'])) if len(o['r']) > 3]
WAT = load(os.path.join(VEC, 'water.json'))
defs = """<defs>
<filter id="wash" x="-10%%" y="-10%%" width="120%%" height="120%%">
  <feTurbulence type="fractalNoise" baseFrequency=".018" numOctaves="3" seed="4" result="n"/>
  <feDisplacementMap in="SourceGraphic" in2="n" scale="16" xChannelSelector="R" yChannelSelector="G" result="d"/>
  <feTurbulence type="fractalNoise" baseFrequency=".09" numOctaves="2" seed="9" result="g"/>
  <feColorMatrix in="g" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -1.1 1.25" result="ga"/>
  <feComposite in="d" in2="ga" operator="in" result="t"/>
  <feGaussianBlur in="t" stdDeviation=".6"/>
</filter>
<filter id="soft"><feGaussianBlur stdDeviation="2.2"/></filter>
<radialGradient id="fade" cx="%.3f" cy="%.3f" r=".7"><stop offset=".45" stop-color="#fff"/><stop offset="1" stop-color="#000"/></radialGradient>
<mask id="vig"><rect width="%d" height="%d" fill="url(#fade)"/></mask>
<pattern id="kept" patternUnits="userSpaceOnUse" width="6" height="6" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="6" stroke="#9A938A" stroke-width=".8"/></pattern>
</defs>""" % (v.xy(*OURS.centroid.coords[0])[0] / W, v.xy(*OURS.centroid.coords[0])[1] / H, W, H)
defs += '<defs><clipPath id="circ"><circle cx="%d" cy="%d" r="%d"/></clipPath></defs>' % CIRC
m = [defs, '<rect width="%d" height="%d" fill="%s"/>' % (W, H, PAPER)]
# the existing world (faded towards the edges)
RIVER_GREEN = DILAR.buffer(70).intersection(FAB_IN).difference(BASE.difference(OURS).buffer(-1))
m.append('<g filter="url(#wash)" opacity=".85">' + v.shp(RIVER_GREEN, GREEN2, 'none', 0, 'fill-opacity=".55"') + '</g>')
m.append(v.shp(DILAR, 'none', BLUEDEEP, 3.2, 'stroke-opacity=".9"'))     # the river runs on beyond the circle
ctx = ['<g clip-path="url(#circ)">']
ctx.append(v.shp(BASE.difference(KEPT), '#E7E4DC', 'none'))
ctx.append(v.shp(KEPT, 'url(#kept)', 'none'))
for pr, g in STREETS:
    w = {'motorway': 3.2, 'trunk': 3, 'primary': 2.4, 'secondary': 2, 'tertiary': 1.6}.get(pr.get('hw'), .8)
    ctx.append(v.shp(g, 'none', '#BDB7AC', w))
ctx.append('<path d="%s" fill="%s"/>' % (' '.join(v.d(g) for _, g in B if not g.intersects(OURS.buffer(-20))), INK))
ctx.append(v.shp(RWY, 'none', '#8F887E', 9) + v.shp(RWY, 'none', PAPER, 1, 'stroke-dasharray="10 8"'))
m += ctx
# greens: washes (river park running beyond the site, the hill, squares)
m.append('<g filter="url(#wash)" opacity=".85">' +
         v.shp(PARK, GREEN, 'none') + v.shp(BERM.buffer(6), OLIVE, 'none') +
         ''.join(v.shp(s_, GREEN2, 'none') for s_ in squares) + '</g>')
for pr, g in WAT:
    if pr.get('nm') == 'Río Dílar' or pr.get('ww') == 'river':
        m.append(v.shp(g, 'none', BLUEDEEP, 3.2, 'stroke-opacity=".9"'))
# trees along the hill and the park (dots, schematic)
rng = np.random.default_rng(3); trees = []
for g, n, col in [(BERM, 70, OLIVE), (PARK, 160, GREEN)] + [(q, 6, GREEN) for q in squares]:
    x0, y0, x1, y1 = g.bounds; k = 0
    while k < n:
        p = Point(rng.uniform(x0, x1), rng.uniform(y0, y1))
        if g.contains(p): X, Y = v.xy(p.x, p.y); trees.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" fill-opacity=".8"/>' % (X, Y, rng.uniform(2.2, 3.6), col)); k += 1
m += trees
# our plan
m.append(v.shp(MAIN, 'none', '#FFFFFF', 5.5) + v.shp(LOCAL, 'none', '#FFFFFF', 3))
m.append('<path d="%s" fill="%s"/>' % (' '.join(v.d(h) for h in VILLAS), BURG))
m.append('<path d="%s" fill="%s"/>' % (' '.join(v.d(b) for b in FRONT_B), RED))
m.append(v.shp(OURS, 'none', INK, 1.1, 'stroke-dasharray="2 3"'))
m.append(v.shp(FENCE, 'none', INK, 1.6))
# metro
m.append(v.shp(TRAIN, 'none', BLUEDEEP, 3.4) + v.shp(TRAIN_ON, 'none', BLUEDEEP, 2, 'stroke-dasharray="6 4"'))
m.append(v.shp(L2, 'none', BLUEDEEP, 3.4, 'stroke-dasharray="9 5"'))
for st, col in [(s_, BLUEDEEP) for s_ in ST1] + [(s_, BLUEDEEP) for s_ in ST2]:
    X, Y = v.xy(st.x, st.y); m.append('<circle cx="%.1f" cy="%.1f" r="6" fill="#fff" stroke="%s" stroke-width="3"/>' % (X, Y, col))
m.append('</g>')                                              # end of the circle
# labels
def lab(x, y, t, size=11, col=INK, anchor='middle', w=600, ls=1.6, rot=None): m.append(v.txt(x, y, t, size, col, anchor, w, ls, rot))
lab(v.x0 + 480 / v.k, v.y1 - 150 / v.k, 'CHURRIANA DE LA VEGA', 12, INK, w=700)
m[-1] = m[-1].replace('<text ', '<text stroke="%s" stroke-width="4" paint-order="stroke" ' % PAPER)
lab(440950, 4110500, 'LAS GABIAS', 12, INK3)
lab(442900, 4109900, 'KEPT BY THE BASE', 10, INK3, rot=-88)
lab(442150, 4108600, 'RÍO DÍLAR', 11, BLUEDEEP, rot=-42)
dirs = np.array(TRAIN_IN.coords)
lab(TRAIN_IN.centroid.x + 20, TRAIN_IN.centroid.y - 330, 'METRO LINE 1', 10, BLUEDEEP, rot=-88)
lab(BERM.centroid.x + 75, BERM.centroid.y - 150, 'GREEN HILL', 10, OLIVE, rot=-88)
a = L2.interpolate(.62, normalized=True); lab(a.x, a.y + 30, 'METRO LINE 2 (to be studied)', 10, BLUEDEEP, rot=-12)
f = Point(*(np.array(NWC) * .45 + np.array(TRAIN.coords[2]) * .55)); f = max(FRONT_B, key=lambda b: b.area).centroid; lab(f.x, f.y - 6, 'SHOPPING FRONT', 9.5, '#FFFFFF', rot=-14)
p = PARK.representative_point(); lab(p.x - 150, p.y - 60, 'RIVER PARK', 10, OLIVE, rot=-48)
# scale + north
X0, Y0 = 90, H - 46; k500 = 500 * v.k
m.append('<line x1="%d" y1="%d" x2="%.1f" y2="%d" stroke="%s" stroke-width="2"/><text x="%.1f" y="%d" font-size="10" fill="%s" text-anchor="middle">500 m</text>' % (X0, Y0, X0 + k500, Y0, INK, X0 + k500 / 2, Y0 - 6, INK))
m.append('<text x="%d" y="%d" font-size="13" font-weight="600" fill="%s">N ↑</text>' % (X0 - 50, Y0 + 4, INK))
nb, area = len(VILLAS), OURS.area / 1e6
side = ('<div class="side"><div class="k">Trial master plan · the base stays</div><h1>Our half, on the real site</h1>'
        '<p>The existing towns in black; our new homes in brown — detached villas, like Churriana\'s houses; the shopping front in red. Streets inside continue Churriana\'s streets.</p>'
        '<p><span class="sw" style="background:%s"></span>Metro line 1 — along the base edge, 3 stops</p>'
        '<p><span class="sw" style="background:repeating-linear-gradient(90deg,%s 0 6px,transparent 6px 9px)"></span>Metro line 2 — along Churriana to Las Gabias (route to be studied)</p>'
        '<p><span class="sw" style="background:%s"></span>Green hill between the train and the base</p>'
        '<p><span class="sw" style="background:%s"></span>Squares by the stops</p><p><span class="sw" style="background:%s"></span>Park along the Río Dílar, carried on beyond the site</p>'
        '<p><b>We take</b> %.2f km² · about <b>%d</b> villas (schematic, one house a lot).</p>'
        '<p class="n">Planning hypothesis — block sizes, widths and line 2 are to be studied. No heights are set.</p></div>') % (BLUEDEEP, BLUEDEEP, OLIVE, GREEN2, GREEN, area, nb)
css = FONT_CSS + """*{margin:0;padding:0;box-sizing:border-box}body{width:%dpx;height:%dpx;background:%s;font-family:Plex,sans-serif;color:%s;position:relative;overflow:hidden}
svg{position:absolute;left:0;top:0;font-family:Plex,sans-serif}
.side{position:absolute;right:40px;top:40px;width:340px;font-size:13px;line-height:1.45;color:%s;background:rgba(246,245,240,.92);padding:18px 20px}
.side .k{font-size:11px;font-weight:600;letter-spacing:2px;color:%s;text-transform:uppercase;margin-bottom:6px}
.side h1{font-size:24px;font-weight:600;color:%s;margin-bottom:12px}.side p{margin-bottom:8px}.side b{color:%s}.side .n{font-size:11.5px;margin-top:10px}
.sw{display:inline-block;width:18px;height:8px;margin-right:8px;vertical-align:1px}
.foot{position:absolute;right:40px;bottom:16px;font-size:10.5px;color:%s}""" % (W, H, PAPER, INK, INK3, RED, INK, INK, INK3)
doc = ('<!doctype html><html><head><meta charset="utf-8"><style>%s</style></head><body><svg width="%d" height="%d" viewBox="0 0 %d %d">%s</svg>%s'
       '<div class="foot">Data: OSM via data/vec · planning area from the land-use tool · schematic, not a design</div></body></html>') % (css, W, H, W, H, ''.join(m), side)
open(os.path.join(OUT, 'mp_1_trial.html'), 'w', encoding='utf-8').write(doc)
print('villas', len(VILLAS), 'blocks', len(HOMES), 'front', len(FRONT_B), 'squares', len(squares), 'continued streets', len(cont))
