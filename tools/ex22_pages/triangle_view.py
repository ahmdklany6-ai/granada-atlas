"""Exercise 2.2 · the open triangle, west corner — the owner's programme drawn as a plan and as a 3D diagram (owner, 5 Dec 2026:
"I finished. Draw me a programme from the things I wrote for you, and after that make them 3D in these colours and in this style").
The owner drew four zones on our plan of the corner in Map Studio and wrote a note on each: a designed park round the river with a
running track, a cycle track and seats that look onto the river and the fields; a school; the whole blue band (on the road and on the
park's edge) as shops, public rooms and cafés with flats above; apartment buildings in the triangle with proper entrances and exits
that tie into the streets around it. The layout that answers the notes is triangle_layout.json (triangle_programme.py writes it);
this script draws it in the language of the owner's reference (triangle_style.py).
  python3 triangle_view.py plan <layout.json> ../../data/ex22/frame_NW.json <out.png>     north up, the frame of the "today" plan
  python3 triangle_view.py 3d   <layout.json> ../../data/ex22/frame_NW.json <out.png>     a bird's-eye view, A3 at 300 dpi
env: FONT_DIR · BAU=<bau_solids.json> (the town as the plan in force leaves it by 2040, like the "today" sheets) · AZ, EL
Honesty: everything coloured is a PROPOSAL of the studio; the white town is today's buildings (Catastro / OSM) plus, with BAU, the
projection to 2040; dwellings are an estimate (floor area of flats × 0.85 ÷ 90 m²); nothing existing is removed.
Not part of the site or of the tests."""
import os, sys, json, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union, substring, linemerge
from shapely.prepared import prep
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import west_design as wd, axo
from axo import fnt, mix, polys, lines
import triangle_style as ts
from triangle_style import RAxo, REF as R, WHITE

MODE, LAYOUT, FRAME, OUT = sys.argv[1:5]
D = wd.load(FRAME); L = json.load(open(LAYOUT)); FR = D['FR']
def _zone(v): return MultiPolygon([Polygon(r) for r in v]).buffer(0) if isinstance(v[0][0], list) else Polygon(v).buffer(0)
ZONE = {k: _zone(v) for k, v in L['zones'].items()} if 'zones' in L else None
if ZONE is None:                                        # a layout from the design kit: the zones are in the kit's site.json
    _site = json.load(open(os.environ['SITE'])); ZONE = {k: Polygon(v).buffer(0) for k, v in _site['zones'].items()}
SITE = unary_union(list(ZONE.values()))
PLAN = MODE == 'plan'
INK, TXT, G5 = R['line'], (62, 62, 62), (140, 140, 138)

# ---------------------------------------------------------------------------------------------------------------- the layout
FL0, FL = 4.2, 3.0                                       # a shop floor, a floor of flats (metres)
def height(b):
    if b.get('z0'): return b['z1']
    return (FL0 + (b['floors'] - 1) * FL) if b['use'] == 'mixed' else (b['floors'] * 3.8 if b['use'] == 'school' else b['floors'] * FL + 0.4)
B = [dict(b, g=Polygon(b['poly']).buffer(0)) for b in L['buildings']]
ST = [dict(s, g=LineString(s['line'])) for s in L['streets']]
OPEN = [dict(o, g=Polygon(o['poly']).buffer(0)) for o in L.get('open', [])]
PATHS = [dict(p, g=LineString(p['line'])) for p in L['park'].get('paths', [])]
SEATS = [dict(s, g=Polygon(s['poly']).buffer(0)) for s in L['park'].get('seats', [])]
BRIDGES = [dict(b, g=LineString(b['line'])) for b in L['park'].get('bridges', [])]
TREES = L.get('trees', [])
river = D['river'] if D['river'].geom_type == 'LineString' else linemerge(D['river'])

def stats():
    z = {}
    for k in ('strip', 'res', 'school'):
        bs = [b for b in B if b['zone'] == k]; fp = sum(b['g'].area for b in bs if not b.get('z0'))
        shops = sum(b['g'].area for b in bs if b['use'] == 'mixed' and not b.get('z0'))
        flats = sum(b['g'].area * (round((b['z1'] - b['z0']) / 3.0) if b.get('z0') else b['floors'] - 1) for b in bs if b['use'] == 'mixed') + sum(b['g'].area * b['floors'] for b in bs if b['use'] == 'homes')
        school = sum(b['g'].area * b['floors'] for b in bs if b['use'] == 'school')
        fl = sorted({b['floors'] for b in bs})
        z[k] = dict(area=ZONE[k].area, n=len(bs), footprint=fp, shops=shops, flats=flats, school=school, floors=fl, dwellings=flats * 0.85 / 90.0)
    z['park'] = dict(area=ZONE['park'].area, run=sum(p['g'].length for p in PATHS if p['kind'] == 'run'), cycle=sum(p['g'].length for p in PATHS if p['kind'] == 'cycle'),
                     walk=sum(p['g'].length for p in PATHS if p['kind'] == 'walk'), seats=len(SEATS), bridges=len(BRIDGES))
    return z
STATS = stats()

OPEN_COL = {   # kinds the layout may use for open ground → (fill, line, texture)
    'courtyard': ((218, 225, 202), None, 'dots'), 'garden': ((208, 216, 190), None, 'dots'), 'green': ((208, 216, 190), None, 'dots'), 'finger': ((208, 216, 190), None, 'dots'),
    'meadow': ((222, 226, 204), None, None), 'grove': ((204, 212, 186), None, None), 'lawn': ((214, 221, 196), None, 'dots'),
    'square': (mix(R['terra'], WHITE, 0.45), None, 'grid'), 'plaza': (mix(R['terra'], WHITE, 0.45), None, 'grid'), 'terrace': (mix(R['terra'], WHITE, 0.35), None, 'grid'),
    'promenade': (mix(R['salmon'], WHITE, 0.25), None, None), 'play': (mix(R['yellow'], WHITE, 0.45), None, 'dots'),
    'sport': (mix(R['terra_d'], WHITE, 0.25), WHITE, 'court'), 'court': (mix(R['terra_d'], WHITE, 0.25), WHITE, 'court'), 'pitch': ((196, 208, 170), WHITE, 'court'),
    'schoolyard': (R['beige_d'], None, None), 'yard': (R['beige_d'], None, None), 'parking': ((236, 234, 230), None, None), 'water': (R['teal'], None, None),
    'allotment': ((214, 216, 180), None, 'rows'), 'orchard': ((214, 221, 196), None, None),
}
def open_style(kind):
    k = (kind or '').lower()
    for key in OPEN_COL:
        if key in k: return OPEN_COL[key]
    return OPEN_COL['garden']

def no_holes(g, step=60.0):
    """ax.fill draws exteriors only: a polygon with holes is cut into tiles that have none"""
    if not any(len(q.interiors) for q in polys(g)): return g
    x0, y0, x1, y1 = g.bounds; out = []
    for x in np.arange(x0, x1, step):
        for y in np.arange(y0, y1, step): out += [q for q in polys(g.intersection(box(x, y, x + step, y + step)))]
    out2 = []
    for q in out: out2 += [q] if not len(q.interiors) else polys(no_holes(q, step / 2))
    return MultiPolygon(out2) if out2 else g

# ---------------------------------------------------------------------------------------------------------------- the sheet
if PLAN:
    HB = 300; fx0, fy0, fx1, fy1 = FR.bounds; W = 3600; H = HB + int(round(W * (fy1 - fy0) / (fx1 - fx0)))
    ax = RAxo(W, H, FR, az=0, el=89.9, box_px=(0, HB, W, H), ss=2, zfit=0)
else:
    W, H = (4961, 2790) if os.environ.get('WIDE') == '1' else (4961, 3508)     # WIDE: 16:9, like the group sheets
    FIT = unary_union([ZONE['strip'], ZONE['res'], ZONE['school'], ZONE['park']])
    bx = tuple(int(v) for v in os.environ.get('BOX', '300,330,4660,3120').split(','))
    ax = RAxo(W, H, FIT, az=float(os.environ.get('AZ', 30)), el=float(os.environ.get('EL', 38)), box_px=bx, ss=2, zfit=10)
V = ax.view(); VF = FR.intersection(V)
dist = lambda g: g.distance(SITE)
def fade_of(g):                                              # the town fades into the paper away from the site (the 3D sheet only)
    if PLAN: return 0.0
    return max(0.0, min(1.0, (dist(g) - 140.0) / 420.0))

# ---- the ground: fields, parks, the town's streets
for g, lu in D['landuse']:
    if lu in ('farmland', 'orchard', 'meadow') and g.intersects(V):
        f = fade_of(g)
        if f > 0.9: continue
        col = mix((244, 242, 226) if lu != 'orchard' else (236, 240, 222), WHITE, f); ax.fill(g.intersection(FR), col)
        r = list(g.minimum_rotated_rectangle.exterior.coords); e = max(((r[i], r[i + 1]) for i in range(4)), key=lambda e: math.dist(e[0], e[1]))
        if g.area > 600: ax.hatch(g.intersection(FR), mix((214, 214, 184), WHITE, f), 7.0, 0.5, math.atan2(e[1][1] - e[0][1], e[1][0] - e[0][0]), 0.02, 255)
for g, nm in D['parks']:
    if g.intersects(V) and fade_of(g) < 0.9: ax.fill(g, mix((226, 231, 212), WHITE, fade_of(g)))
# the proposal's grounds
ax.fill(no_holes(ZONE['park']), (217, 223, 199))
GAP = D['base'].intersection(unary_union([ZONE['strip'], ZONE['res']]).buffer(22).buffer(-22)).difference(ZONE['strip'])
ax.fill(no_holes(GAP.buffer(0)), R['beige'])
ax.fill(no_holes(ZONE['res']), R['beige'])
ax.fill(no_holes(ZONE['strip']), R['salmon'])
ax.fill(no_holes(ZONE['school']), mix(R['beige_d'], WHITE, 0.25))
GONE = unary_union([LineString(l) for l in L.get('removed_streets', [])]).buffer(1.5) if L.get('removed_streets') else None   # owner: the road moved off the park side
CARHW = ('trunk', 'primary', 'secondary', 'tertiary', 'residential', 'unclassified', 'living_street', 'service')
for g, s in sorted(D['streets'], key=lambda t: wd.WID.get(t[1].get('hw'), 6)):
    if not g.intersects(V) or (GONE is not None and g.within(GONE)): continue
    f = fade_of(g)
    if f > 0.9: continue
    hw = s.get('hw'); w = wd.WID.get(hw, 6)
    col = (233, 233, 231) if hw in ('secondary', 'tertiary', 'primary', 'trunk') else ((240, 240, 238) if hw in CARHW else (247, 245, 240))
    if hw not in CARHW and g.intersects(ZONE['park']): col = (250, 247, 240)
    ax.fill(g.buffer(w / 2, cap_style=2).intersection(FR), mix(col, WHITE, f))
# the owner's red mark: the road on the river's west bank and its roundabout (proposal)
for m in L.get('moved_roads', []):
    g = LineString(m['line']); ax.fill(no_holes(g.buffer(m['width'] / 2, cap_style=2, join_style=1)), (214, 214, 210))
    ax.stroke(g, WHITE, 0.8, 0.02, (4, 6))
for rb in L.get('roundabouts', []):
    c = Point(rb['at']); ax.fill(c.buffer(rb['r'] + 4), (214, 214, 210)); ax.fill(c.buffer(rb['r'] - 5), (196, 208, 176))
# the river: its channel, the water
for g, w in D['water']:
    if not g.intersects(V): continue
    if w.get('ww') == 'river':
        ax.fill(g.buffer(11, cap_style=2).intersection(FR), mix(R['teal'], WHITE, 0.25)); ax.fill(g.buffer(4.2, cap_style=2).intersection(FR), R['water'])
        try:
            for off in (1.4, -1.6):
                for l in lines(g.parallel_offset(abs(off), 'left' if off > 0 else 'right')): ax.stroke(l.intersection(FR), mix(R['water'], WHITE, 0.45), 0.7, 0.02, (10, 16))
        except Exception: pass
    elif fade_of(g) < 0.8: ax.stroke(g.intersection(FR), mix(R['teal_m'], WHITE, fade_of(g)), 1.6 if w.get('ww') == 'stream' else 1.0, 0.02)

# ---- the proposal on the ground: open places, streets, the park's tracks
for o in sorted(OPEN, key=lambda o: -o['g'].area):
    col, line, tex = open_style(o.get('kind'))
    g = no_holes(o['g']); ax.fill(g, col)
    if tex == 'dots': ax.dots(o['g'], mix(col, R['roof'], 0.35), 1.6, 0.9, seed=5, alpha=200)
    elif tex == 'grid': ax.hatch(o['g'], mix(col, WHITE, 0.55), 4.0, 0.5, math.radians(12), 0.02, 255); ax.hatch(o['g'], mix(col, WHITE, 0.55), 4.0, 0.5, math.radians(102), 0.02, 255)
    elif tex == 'rows': ax.hatch(o['g'], mix(col, R['roof'], 0.4), 2.4, 0.5, math.radians(12), 0.02, 255)
    elif tex == 'court':
        for q in polys(o['g'].buffer(-1.6, join_style=2)):
            ax.stroke(q.exterior, WHITE, 1.0, 0.03); r = list(q.minimum_rotated_rectangle.exterior.coords)
            e = max(((r[i], r[i + 1]) for i in range(4)), key=lambda e: math.dist(e[0], e[1])); m0 = ((r[0][0] + r[1][0] + r[2][0] + r[3][0]) / 4, (r[0][1] + r[1][1] + r[2][1] + r[3][1]) / 4)
            sh = min(((r[i], r[i + 1]) for i in range(4)), key=lambda e: math.dist(e[0], e[1])); vx, vy = (sh[1][0] - sh[0][0]) / 2, (sh[1][1] - sh[0][1]) / 2
            ax.stroke(LineString([(m0[0] - vx, m0[1] - vy), (m0[0] + vx, m0[1] + vy)]).intersection(q), WHITE, 1.0, 0.03); ax.ring(m0, min(3.2, math.dist(sh[0], sh[1]) * 0.22), WHITE, 1.0, None, 0, 0.03)
SW = {'main': 20.0, 'local': 12.0, 'shared': 10.0, 'ped': 8.0}
for s in sorted(ST, key=lambda s: s.get('width', 10)):
    w = s.get('width') or SW.get(s['kind'], 10); k = s['kind']
    ax.fill(no_holes(s['g'].buffer(w / 2, cap_style=2, join_style=1)), WHITE if k in ('main', 'local') else (253, 250, 244))
for s in ST:
    w = s.get('width') or SW.get(s['kind'], 10)
    if s['kind'] == 'main':
        ax.fill(no_holes(s['g'].buffer(max(3.2, w * 0.36), cap_style=2, join_style=1)), (238, 238, 236)); ax.stroke(s['g'], WHITE, 0.8, 0.02, (4, 6))
    elif s['kind'] == 'local': ax.fill(no_holes(s['g'].buffer(2.9, cap_style=2, join_style=1)), (240, 240, 238))
    elif s['kind'] == 'shared': ax.stroke(s['g'], (226, 222, 212), 0.8, 0.02, (2.5, 3.5))
PCOL = {'run': R['terra_d'], 'cycle': R['yellow'], 'walk': (250, 247, 240)}
for p in sorted(PATHS, key=lambda p: {'walk': 0, 'cycle': 1, 'run': 2}.get(p['kind'], 0)):
    w = max(p.get('width') or 3.0, 3.2 if p['kind'] != 'walk' else 2.6) * (1.25 if not PLAN else 1.15)
    g = p['g'].buffer(w / 2, cap_style=2, join_style=1)
    ax.fill(no_holes(g), PCOL.get(p['kind'], PCOL['walk']))
    if p['kind'] == 'run': ax.stroke(p['g'], mix(R['terra_d'], WHITE, 0.55), 0.6, 0.03)
    if p['kind'] == 'cycle': ax.stroke(p['g'], mix(R['yellow'], WHITE, 0.6), 0.6, 0.03, (5, 5))
# owner, 5 Dec: "the street is here" — today's roads that cross the river stay on top of the water, the park and its tracks (bridges)
RIV = unary_union([g for g, w in D['water'] if w.get('ww') == 'river'])
_xn = {s.get('nm') for g, s in D['streets'] if s.get('hw') in CARHW and s.get('nm') and g.intersects(RIV) and g.intersects(V)}
for g, s in D['streets']:
    hw = s.get('hw')
    if hw not in CARHW or not g.intersects(V) or fade_of(g) > 0.6: continue
    if not (g.intersects(RIV) or (s.get('nm') in _xn and g.distance(RIV) < 90) or (not s.get('nm') and g.length < 40 and g.distance(RIV) < 110)): continue
    if GONE is not None and g.within(GONE): continue
    w = wd.WID.get(hw, 6); bg = g.intersection(ZONE['park'].buffer(30).union(RIV.buffer(30)))
    for q in lines(bg) if bg.geom_type != 'GeometryCollection' else []:
        ax.fill(no_holes(q.buffer(w / 2 + 1.2, cap_style=2, join_style=1)), (205, 205, 200))
        ax.fill(no_holes(q.buffer(w / 2, cap_style=2, join_style=1)), (233, 233, 231) if hw in ('secondary', 'tertiary', 'primary', 'trunk') else (240, 240, 238))

# ---- the town: white volumes (today; with BAU, the projection to 2040), fading with distance
used = SITE.buffer(1.0)
for g, b in D['blds']:
    if g.intersects(V) and fade_of(g) < 0.93: ax.solid(g, 0, (b.get('lv') or 1) * 3.0, 'ctx', fade=fade_of(g))
if os.environ.get('BAU'):
    for o in json.load(open(os.environ['BAU'])):
        g = Polygon(o['r']).buffer(0)
        if g.intersects(V) and not g.intersects(used) and fade_of(g) < 0.93: ax.solid(g, 0, o['z1'], 'ctx', fade=fade_of(g))

# ---- the proposal in 3D
for b in B:
    g, h = b['g'], height(b)
    if b.get('z0'):                                          # an upper building over a passage or street / the storey on top of the row
        ax.solid(g, b['z0'], h, 'mixed'); continue
    if b['use'] == 'mixed':
        pl = g.buffer(2.4, join_style=2).difference(unary_union([s['g'].buffer((s.get('width') or 10) / 2 - 0.5) for s in ST if s['g'].distance(g) < 16] or [Point(0, 0)]))
        pl = max(polys(pl), key=lambda q: q.area) if polys(pl) else g
        closed = len(g.buffer(0.5).buffer(-0.5).interiors) > 0 if g.buffer(0.5).buffer(-0.5).geom_type == 'Polygon' else False   # a closed court (slit 0.35 m)
        ax.solid(g if closed else (pl if pl.contains(g.buffer(-0.5)) else g.buffer(0.3)), 0, FL0, 'plinth', cast=False)
        ax.solid(g, FL0, h, 'mixed', accent='orange')
    elif b['use'] == 'school': ax.solid(g, 0, h, 'school')
    else: ax.solid(g, 0, h, 'flat', accent='yellow' if (int(g.centroid.x) + int(g.centroid.y)) % 3 == 0 else None)
CAFES = [Polygon(c['poly']) for c in L.get('cafes', [])]
for c in CAFES: ax.solid(c, 0, 3.6, 'kiosk')
for s in SEATS: ax.solid(s['g'], 0, 0.7, 'deck', cast=False)
for b in BRIDGES:
    ax.solid(b['g'].buffer((b.get('width') or 4.0) / 2 + 0.6, cap_style=2), 1.2, 1.8, 'bridge')
ppark, pstrip, pres = prep(ZONE['park']), prep(ZONE['strip']), prep(ZONE['res'])
court = prep(unary_union([o['g'] for o in OPEN if 'court' in (o.get('kind') or '').lower() or 'garden' in (o.get('kind') or '').lower()] or [Point(0, 0)]))
for t in TREES:
    x, y = t[0], t[1]; r = (t[2] if len(t) > 2 else 3.0); p = Point(x, y)
    if any(c.distance(p) < r + 2 for c in CAFES): continue
    ax.tree(x, y, r * (1.0 if not PLAN else 0.9), 'park' if ppark.contains(p) else ('court' if court.contains(p) else 'street'))
ax.flush(0.20 if not PLAN else 0.16)
img = ax.finish().convert('RGBA'); ax.img = img; ax.df = ImageDraw.Draw(img, 'RGBA')
json.dump(dict(mode=MODE, W=W, H=H, stats=STATS, az=None if PLAN else float(os.environ.get('AZ', 30)), el=None if PLAN else float(os.environ.get('EL', 38))),
          open(OUT.replace('.png', '.meta.json'), 'w'), indent=1, default=float)
if os.environ.get('BARE') == '1':
    img.convert('RGB').save(OUT); print('bare', OUT, img.size); sys.exit(0)
import triangle_sheet
triangle_sheet.finish(MODE, ax, img, D, L, ZONE, STATS, dict(B=B, ST=ST, OPEN=OPEN, PATHS=PATHS, SEATS=SEATS, BRIDGES=BRIDGES, river=river), OUT)
