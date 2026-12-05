"""Exercise 2.2 · the west corner, one 3D plan per interest group (owner, 1 Dec 2026: "make, each time, a plan of the same area for the
five: once as if the farmers took it, once the investors … each plan built on the information and the conditions there, with the
passages, the crossings and the roads accounted for, everything computed right"; areas in m², not hectares; style after the owner's
reference of 1 Dec: the city in pale grey, the plan in colour, movement as bold red lines with a soft halo, crossings and stops as
glowing nodes, street names on the ground — for clarity only, not copied).
Geometry: west_groups.build (the group) + west_design (the site); movement: west_groups.movement (a walking network of OSM streets and
paths + the plan's own streets, paths and tracks; distances along the network to the Los Chopos stop and the Las Gabias terminus).
The programme card reads programmes.json (researched from the sources, each rule with its source) when given, else the short stance
below, marked as our reading.
Usage: python3 tools/ex22_pages/west_group_plan.py <group> data/ex22/frame_NW.json <out.png> [programmes.json]   env FONT_DIR
Not part of the site or of the tests."""
import os, sys, json, math, random
import numpy as np
from PIL import ImageDraw
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import west_design as wd, west_groups as wg, axo
from axo import (Axo, fnt, mix, polys, lines, PAPER, RED, RDK, ROSE, RTINT, BLUSH, INK, DARK, WHITE, G1, G2, G3, G4, G5, G6,
                 BLUE_K, BLUE_D, BLUE_M, BLUE_P, WATER, SAND, KHAKI, OLIVE_M, LAWN, LAWN_D)

GROUP, FRAME, OUT = sys.argv[1:4]
PROG = json.load(open(sys.argv[4])) if len(sys.argv) > 4 and os.path.exists(sys.argv[4]) else {}
D = wd.load(FRAME); G = wd.design(D); N = G['N']
R = wg.build(D, G, GROUP); M = wg.movement(D, G, R, GROUP)
W, H = 3840, 2160
chop, term, base, Q = D['chop'], D['term'], D['base'], G['quarter']
rng = random.Random(7)

TITLE = {'farmers': 'IF THE FARMERS TOOK IT', 'residents': 'IF THE PEOPLE OF LOS LLANOS TOOK IT', 'municipality': 'IF THE MUNICIPALITY TOOK IT',
         'investor': 'IF THE INVESTOR TOOK IT', 'defence': 'IF THE MINISTRY OF DEFENCE KEEPS IT'}
STANCE = {   # our reading, used only when programmes.json has no entry for the group
    'farmers': 'Land is for farming: the Vega back on the corner, water in the acequias, a place to sell at the metro.',
    'residents': 'What Los Llanos lacks: a school, a park with sport, short safe walks to the metro — and homes at the scale of the street.',
    'municipality': 'Finish the planned urban land as zoned, add public facilities, link the metro; on the corner, a park and facilities.',
    'investor': 'Build where it sells: the most floor area the rules allow near the stop, more where a plan change can be won.',
    'defence': 'The base stays whole: a security band inside the fence, nothing new against it, the corner kept empty.'}
RULES = {   # from the planning data already checked (Diputación GIS, Catastro, RD 118/2019); "BREAKS" = what the plan would need changed
    'farmers': ['Station plot: 100 % rural land (SNU) under PEPMF "Paisaje Agrario AG-VG" — only an open market roof, no building (our reading)',
                'Corner of the base: Defence land, not town land — given back to farming, fields on the lines of the streets',
                'Empty plots of Los Llanos (87 % urban, 13 % sector PP-6, approved 2015): left as they are',
                'BREAKS: nothing in the plans — but the base must release the corner'],
    'residents': ['Houses of 2 floors on the 122 empty plots: the height of the street (Catastro: homes of 1–2 floors)',
                  'School on the school plot: 100 % urban land, 8,860 m²',
                  'Station square on rural land (SNU, PEPMF AG-VG): open ground, nothing built',
                  'BREAKS: the corner is Defence land — a park only if the base releases it'],
    'municipality': ['Empty plots finished as zoned: 87 % urban land, 13 % sector PP-6 (28,800 m², approved 2015)',
                     'Station plot kept open (SNU + PEPMF AG-VG)',
                     'Corner as a general system: park, sports hall, health centre; homes only along the road',
                     'Flight ceiling 74–98 m above ground (RD 118/2019): not reached',
                     'BREAKS: the corner is Defence land — needs the base to release it'],
    'investor': ['BREAKS: a block of 5 floors on the station plot — rural land under PEPMF AG-VG: needs a plan change',
                 'BREAKS: flats on the school plot — urban land, but the only school site near the stop is lost',
                 'BREAKS: +1 floor above the street (Catastro 1–2 floors) — needs a new ordinance (our reading)',
                 'Flight ceiling 74–98 m (RD 118/2019): blocks of 12–18 m stay below it',
                 'BREAKS: the corner is Defence land — bought only if the base sells'],
    'defence': ['The fence and the corner kept: Defence land (Armilla air base)',
                'Security band inside the fence: 6 m clear + a patrol road — schematic: the width of the near security zone (Ley 8/1975, RD 689/1978) is not published for Armilla',
                'Flight easements (RD 118/2019) already cap heights around: 74–98 m here',
                'Outside the fence nothing changes: plots, school plot and station plot stay empty']}
ACCENT = {'farmers': OLIVE_M, 'residents': RED, 'municipality': BLUE_D, 'investor': RDK, 'defence': (83, 70, 28), 'today': INK}[GROUP]
GROUND = {'fields': (229, 226, 196), 'fields_alt': (214, 216, 180), 'orchard_ground': (223, 222, 199), 'sand': (232, 226, 198),
          'square': SAND, 'lawn': LAWN, 'path': (250, 249, 246), 'pitch': LAWN_D, 'court': BLUE_P, 'play': SAND,
          'clear': G2, 'road': G3, 'buffer': mix(LAWN, PAPER, 0.3), 'allot': (214, 216, 180), 'grove': LAWN}
FIT = unary_union([G['station_sq'], G['school_plot'], Q, unary_union([p for p in G['lots'] if p.distance(D['corner']) < 420])])

# owner, 4 Dec 2026 (reference: a climate-resilient quarter diagram — for its clarity only): CLEAN=1 → white ground, the town in white
# volumes fading into the paper, the plan in colour, no symbols (no icons, pins, routes, crossings, key), plain labels, a lower eye (EL)
CLEAN = os.environ.get('CLEAN') == '1'
if CLEAN:
    PAPER = WHITE; axo.PAPER = WHITE
PLAN = float(os.environ.get('EL', 36)) >= 89                 # a plan (top view, north up): the whole frame, scale bar and north arrow
HB = 420                                                       # the title band
if PLAN:                                                       # owner, 5 Dec: "show everything, no white at the sides" — the sheet
    HB = 300; _fx0, _fy0, _fx1, _fy1 = D['FR'].bounds          # takes the frame's own proportions, the map fills it edge to edge
    W = 3600; H = HB + int(round(W * (_fy1 - _fy0) / (_fx1 - _fx0))); FIT = D['FR']
ax = Axo(W, H, FIT, az=float(os.environ.get('AZ', 30)), el=float(os.environ.get('EL', 36)), box_px=(0, HB, W, H) if PLAN else (140, 470, 3700, 1980), ss=2, zfit=0 if PLAN else 12, bg=PAPER)
V = ax.view(); FR = D['FR'].intersection(V)

# ---------------------------------------------------------------- the city as it is, pale grey (nothing cut: the edges fade at the end)
import subprocess as _sp      # the atlas's own base map colours (js/palette.js basemap), as on the website
_BM = json.loads(_sp.check_output(['node', '-e', "console.log(JSON.stringify(require('./js/palette.js').basemap))"], cwd=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')))
BM = {k: tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) for k, v in _BM.items() if v.startswith('#')}
import pdf_base
if pdf_base.enabled():                     # the owner's 1:25,000 sheet as the ground (BASE_PDF), warped onto the axonometric ground plane
    ax.big.paste(pdf_base.warp(ax.big.size, lambda x, y: ax.P(x, y, 0), lighten=0.38)); ax.d = ImageDraw.Draw(ax.big, 'RGBA')
elif CLEAN:
    _w = lambda c, t: mix(c, WHITE, t)
    if GROUP == 'today': ax.fill(base.intersection(V), _w(BM['block'], 0.55))     # the base's land, faint, so the zones drawn on it read
    for g, lu in D['landuse']:
        if lu in ('farmland', 'orchard', 'meadow', 'grass') and g.intersects(V): ax.fill(g, _w(BM['agri'] if lu != 'grass' else BM['green'], 0.55))
    for g, nm in D['parks']:
        if g.intersects(V): ax.fill(g, _w(BM['green'], 0.45))
    for g, w in D['water']:
        if g.intersects(V): ax.fill(g.buffer({'river': 3.2, 'stream': 1.4}.get(w.get('ww'), 0.8), cap_style=2).intersection(FR), _w(BM['water'], 0.2))
    for g, s_ in D['streets']:
        if g.intersects(V):
            hw = s_.get('hw'); ax.fill(g.buffer(wd.WID.get(hw, 6) / 2, cap_style=2).intersection(FR), _w(BM['road'], 0.0) if hw in wg.CAR else WHITE, G2, 0.5)
else:
    ax.fill(FR, BM['land'])
    for g, lu in D['landuse']:
        if lu in ('farmland', 'orchard', 'meadow', 'grass') and g.intersects(V): ax.fill(g, BM['agri'] if lu != 'grass' else BM['green'])
    ax.fill(base.intersection(V), BM['block'])
    for g, nm in D['parks']:
        if g.intersects(V): ax.fill(g, BM['green']); ax.dots(g, LAWN_D, 2.0, 1.0, seed=3)
    for g, w in D['water']:
        if g.intersects(V): ax.fill(g.buffer({'river': 3.2, 'stream': 1.4}.get(w.get('ww'), 0.8), cap_style=2).intersection(FR), BM['water'], BM['waterLine'], 0.6)
    for g, s_ in D['streets']:
        if g.intersects(V):
            hw = s_.get('hw'); ax.fill(g.buffer(wd.WID.get(hw, 6) / 2, cap_style=2).intersection(FR), BM['road'], BM['casingMajor'] if hw in wg.CAR else BM['casing'], 0.7)
for g, b in D['blds']:
    if g.intersects(V): ax.solid(g, 0, (b.get('lv') or 1) * 3.0, 'ex', fade=0.15, detail=False)
fence_keep = D['fence'] if GROUP in ('defence', 'today') else D['fence'].difference(Q.buffer(4))
for seg in lines(fence_keep.intersection(V)):
    ax.stroke(seg, INK, 1.3, 2.4)
    for t in np.arange(0, seg.length, 6.0): p = seg.interpolate(t); ax.post(p.x, p.y, 2.4, INK, 0.8)
# the metro
tr = D['track']; ax.fill(tr.buffer(2.6, cap_style=2), G3)
for off in ('left', 'right'):
    try:
        for l in lines(tr.parallel_offset(0.72, off)): ax.stroke(l, RDK, 1.2, 0.06)
    except Exception: pass

# ---------------------------------------------------------------- the group's plan
def no_holes(g, step=40.0):
    """ax.fill draws exteriors only: a ring (a band along the fence) is cut into tiles that have no holes"""
    if not any(len(q.interiors) for q in polys(g)): return g
    x0, y0, x1, y1 = g.bounds; out = []
    for x in np.arange(x0, x1, step):
        for y in np.arange(y0, y1, step):
            out += [q for q in polys(g.intersection(box(x, y, x + step, y + step))) if not len(q.interiors)]
    from shapely.geometry import MultiPolygon
    return MultiPolygon(out) if out else g          # not a union: that would close the ring again
for g, k in R['grounds']:
    if g.is_empty: continue
    g = no_holes(g)
    col = GROUND.get(k, LAWN); ax.fill(g, col, mix(col, G5, 0.35) if k in ('square', 'pitch', 'court', 'clear', 'road') else None, 0.6)
    if k in ('fields', 'fields_alt'): ax.hatch(g, mix(col, KHAKI, 0.5), 2.2, 0.5, math.atan2(wg.S[1], wg.S[0]), 0.02, 150)
    elif k == 'square': ax.hatch(g, WHITE, 3.0, 0.5, math.radians(15), 0.03, 140)
    elif k == 'lawn': ax.dots(g, LAWN_D, 2.6, 1.1, seed=6)
    elif k == 'clear': ax.hatch(g, G4, 2.0, 0.6, math.radians(45), 0.02, 200)
    elif k == 'pitch': ax.stroke(g.buffer(-1.5, join_style=2), WHITE, 0.9, 0.04)
for g, k in R['lines']:
    for l in wg.lines_of(g):
        if k == 'acequia': ax.stroke(l, mix(WATER, BLUE_D, 0.25), 1.6, 0.03)
        elif k == 'track': ax.fill(l.buffer(1.5, cap_style=2), (232, 226, 198), KHAKI, 0.4)
        elif k == 'street': ax.fill(l.buffer(5.0, cap_style=2).intersection(Q.buffer(2)) if l.intersects(Q) else l.buffer(5.0, cap_style=2), (236, 236, 235), G4, 0.5); ax.stroke(l, WHITE, 0.8, 0.02, (3, 4.5))
        elif k == 'fence_old': ax.stroke(l, SAND, 3.4, 0.04)
        elif k == 'fence_inner':
            ax.stroke(l, INK, 1.2, 2.4, (5, 3))
            for t in np.arange(0, l.length, 6.0): p = l.interpolate(t); ax.post(p.x, p.y, 2.4, INK, 0.8)
keep = R['keep']; keep.discard('add')                 # Los Llanos is shown as built (see LL below)
if 'station' in keep:
    ax.fill(G['station_sq'], SAND, KHAKI, 0.6); ax.hatch(G['station_sq'], WHITE, 3.0, 0.5, math.radians(15), 0.03, 140)
    c = G['station_sq'].centroid; ax.solid(box(c.x + 2, c.y - 2, c.x + 22, c.y + 6), 0, 4.2, 'canopy')
    ax.fill(G['gate'], SAND, KHAKI, 0.6)
if 'school' in keep:
    ax.fill(G['school_yard'], mix(SAND, WHITE, 0.5)); ax.fill(G['school_court'], BLUE_P, WHITE, 1.0)
    for s in G['school']: ax.solid(s['g'], 0, s['h'], s['kind'])
    for x, y, r in G['trees']['school']: ax.tree(x, y, r, 'green')
if 'walk' in keep:
    for x, y, r in G['trees']['walk']: ax.tree(x, y, r, 'green')
if 'add' in keep:
    for a in G['add']: ax.solid(a['g'].buffer(-0.25, join_style=2), a['lv'] * 3.0, (a['lv'] + a['add']) * 3.0, 'add', cast=False)
# owner, 4 Dec 2026: "the area is built" — Los Llanos (the empty plots and the low homes round them) is shown as built, the same in
# all five plans: no group builds there; the plots carry the town as it will be (BAU), not a group's houses or added floors
LL = unary_union(list(G['lots']) + [b['g'] for b in G['infill']] + [a['g'] for a in G['add']]).buffer(2)
R['solids'] = [s_ for s_ in R['solids'] if not (s_['kind'] in ('villa', 'home') and s_['g'].centroid.within(LL))]
for s in R['solids']:
    ax.solid(s['g'], s['z0'], s['z1'], s['kind'], shop=s.get('shop', False), gable=(2.6 if s['kind'] == 'villa' else 2.2) if s.get('gable') else 0.0,
             fade=0.15 if s['kind'] == 'ghost' else 0.0, cast=s['kind'] != 'ghost')
# owner, 4 Dec 2026: "first change their current state" — the town around as the plan in force leaves it by 2040 (BAU=<json> from
# west_plan.py full BASELINE=1 DUMP_BAU: houses on the real parcels, blocks in the sectors), drawn like the existing buildings, except
# where this group's plan puts something of its own
if os.environ.get('BAU'):
    _used = unary_union([g for g, k in R['grounds'] if not g.is_empty] + [s['g'] for s in R['solids']]
                        + ([G['school_plot']] if 'school' in keep else []) + ([G['station_sq']] if 'station' in keep else []) + [Q]).buffer(1.5)
    for o in json.load(open(os.environ['BAU'])):
        g = Polygon(o['r']).buffer(0)
        if g.intersects(V) and not g.intersects(_used): ax.solid(g, 0, o['z1'], 'ex', fade=0.15, detail=False)

# ---------------------------------------------------------------- access: a door on every new building, passages between buildings,
# entries / exits where the plan's streets, paths and tracks meet the roads (door positions schematic: the side facing the nearest way)
from shapely.strtree import STRtree
from shapely.ops import nearest_points
WAYS = unary_union([g for g, s_ in D['streets'] if g.intersects(V)] + [l for g, k in R['lines'] if k in ('street', 'path', 'track') for l in wg.lines_of(g)]
                   + ([G['walk']] if 'walk' in keep else []))
ACC_KINDS = ('home', 'villa', 'public', 'school', 'school_hall', 'farm', 'kiosk')
B_ = [s['g'] for s in R['solids'] if s['kind'] in ACC_KINDS] + ([s['g'] for s in G['school']] if 'school' in keep else [])
B_ = [q for g in B_ for q in polys(g) if q.area > 20]
doors, links = [], []
for b in B_:
    e = b.exterior; p_b, p_w = nearest_points(e, WAYS); dist0 = p_b.distance(p_w)
    if dist0 > 60: continue
    n = max(1, min(4, int(max(math.dist(*list(b.minimum_rotated_rectangle.exterior.coords)[k:k + 2]) for k in range(2)) // 30)))
    cand = [e.interpolate(t) for t in np.arange(0, e.length, 1.5)]
    cand = sorted([c for c in cand if c.distance(WAYS) < dist0 + 2.5], key=lambda c: e.project(c))
    pick = [cand[int(i)] for i in np.linspace(0, len(cand) - 1, n)] if len(cand) >= n else [p_b]
    for c in pick:
        w_ = nearest_points(c, WAYS)[1]; doors.append((c.x, c.y))
        if c.distance(w_) > 1.5: links.append(LineString([(c.x, c.y), (w_.x, w_.y)]))
# passages: the open gap between two neighbouring buildings (3–16 m apart), drawn along the gap
tree_ = STRtree(B_); passes = []; Bu = unary_union([b.buffer(0.6) for b in B_])
for i, b in enumerate(B_):
    for j in tree_.query(b.buffer(16)):
        if j <= i: continue
        a, c = nearest_points(b, B_[j]); gap = a.distance(c)
        if not (3.0 <= gap <= 16.0): continue
        m = ((a.x + c.x) / 2, (a.y + c.y) / 2); ux, uy = (c.x - a.x) / gap, (c.y - a.y) / gap
        seg = LineString([(m[0] - uy * 14, m[1] + ux * 14), (m[0] + uy * 14, m[1] - ux * 14)]).difference(Bu)
        seg = [q for q in wg.lines_of(seg) if q.distance(Point(m)) < 0.5 and q.length > 4]
        if seg and all(seg[0].distance(q) > 4 for q in passes): passes.append(seg[0])
# entries / exits of the plan: where its own streets (cars + people) and paths / tracks (people) meet the roads around
ROADS = unary_union([g for g, s_ in D['streets'] if s_.get('hw') not in ('footway', 'path', 'cycleway', 'steps', 'pedestrian', 'track') and g.intersects(V)])
gates = []
for g, k in R['lines']:
    if k not in ('street', 'path', 'track'): continue
    for l in wg.lines_of(g):
        for e in (Point(l.coords[0]), Point(l.coords[-1])):
            if e.distance(ROADS) < 9 and all(math.dist((e.x, e.y), q[:2]) > 15 for q in gates): gates.append((e.x, e.y, 'car' if k == 'street' else 'walk'))
ACCESS = os.environ.get('ACCESS') == '1'   # owner, 2 Dec: entrances / passages / entries off
if not ACCESS: links, passes, doors, gates = [], [], [], []
for l in links: ax.stroke(l, WHITE, 3.2, 0.05); ax.stroke(l, RED, 1.3, 0.06)
for l in passes: ax.stroke(l, WHITE, 4.0, 0.06); ax.stroke(l, RED, 1.8, 0.07, (2.6, 1.6))
for x, y in doors: ax.fill(Point(x, y).buffer(1.6), RED, WHITE, 0.8, 0.08); ax.post(x, y, 3.2, RED, 1.6, 1.4)
for x, y, r, tone in R['trees']: ax.tree(x, y, r, tone)
for x, y in R['people']: ax.person(x, y, BLUE_K if rng.random() < 0.7 else RDK)
for x, y, h, k in R['posts']: ax.post(x, y, h, INK, 1.0, 0.8)

# ---------------------------------------------------------------- movement: the main routes along the network, crossings, stops
import networkx as nx
from scipy.spatial import cKDTree
Gr = M['graph']; nodes = list(Gr.nodes); kd = cKDTree(np.array(nodes))
near = lambda p: nodes[kd.query([p[0], p[1]])[1]]
stopn = {nm: near((p.x, p.y)) for nm, p in (('Los Chopos', chop), ('Las Gabias', term))}
ORIG = {'the corner': (441481.0 + 160 * wg.E[0], 4110337.0 + 160 * wg.E[1]), 'Los Llanos': (441515, 4110628), 'the school plot': G['school_plot'].centroid.coords[0]}
if GROUP != 'defence': ORIG['the middle of the corner'] = wg.W_(160, 140)
routes = {}
for on, op in ORIG.items():
    best = None
    for sn, n1 in stopn.items():
        try:
            pth = nx.shortest_path(Gr, near(op), n1, weight='w'); L_ = sum(math.dist(a, b) for a, b in zip(pth, pth[1:]))
            if best is None or L_ < best[1]: best = (pth, L_, sn)
        except nx.NetworkXNoPath: pass
    if best: routes[on] = best
car = [g for g, s_ in D['streets'] if s_.get('hw') in wg.CAR and g.intersects(V)]
if CLEAN: car, routes_draw = [], {}
else: routes_draw = routes
for g in car: ax.stroke(g.intersection(V), RTINT, 9.0, 0.08, alpha=170); ax.stroke(g.intersection(V), ROSE, 3.0, 0.09)
for on, (pth, L_, sn) in routes_draw.items():
    if len(pth) > 1:
        l = LineString(pth); ax.stroke(l, BLUSH, 16.0, 0.1, alpha=200); ax.stroke(l, RED, 5.5, 0.12)
for c in ([] if CLEAN else M['crossings']): ax.ring(c, 11, BLUE_M, 0.1, None, 120); ax.ring(c, 4.0, BLUE_K, 0.1, None, 255)
for p in (() if CLEAN else (chop, term)): ax.ring((p.x, p.y), 16, BLUE_M, 0.1, None, 90)
ax.flush()
img = ax.finish()
if not PLAN: ax.vignette(*((260, 170) if CLEAN else (60, 40)))
if False:                                                       # the data stops at the frame: fade it out softly there
    from PIL import Image as _I, ImageFilter as _F
    _m = _I.new('L', ax.img.size, 0); ImageDraw.Draw(_m).polygon([ax.Pf(x, y) for x, y in D['FR'].buffer(-40, join_style=2).exterior.coords], fill=255)
    ax.img = _I.composite(ax.img, _I.new('RGB', ax.img.size, PAPER), _m.filter(_F.GaussianBlur(60))); ax.df = ImageDraw.Draw(ax.img, 'RGBA'); img = ax.img; d = ax.df

# words on the ground
O, E_, S_ = np.array([441481.0, 4110337.0]), wg.E, wg.S
ax.ground_text('CARRETERA DE GABIA', tuple(O + E_ * 150 + S_ * (-8)), tuple(O + E_ * 330 + S_ * (-8)), 24, G6, PAPER)
ax.ground_text('ARMILLA AIR BASE', tuple(O + E_ * 420 + S_ * 160), tuple(O + E_ * 420 + S_ * 30), 40, G5, None, spacing=0.12)
ax.ground_text('LOS LLANOS', (441560, 4110700), (441700, 4110740), 34, G5, None, spacing=0.12)
# entries / exits
for x_, y_, k in gates:
    x, y = ax.Pf(x_, y_, 0)
    if not (60 < x < W - 60 and 440 < y < 2060): continue
    col = DARK if k == 'car' else RED; d.ellipse([x - 21, y - 21, x + 21, y + 21], fill=col, outline=WHITE, width=4)
    d.line([(x - 9, y - 4), (x + 9, y - 4)], fill=WHITE, width=3); d.polygon([(x + 11, y - 4), (x + 5, y - 9), (x + 5, y + 1)], fill=WHITE)
    d.line([(x - 9, y + 5), (x + 9, y + 5)], fill=WHITE, width=3); d.polygon([(x - 11, y + 5), (x - 5, y), (x - 5, y + 10)], fill=WHITE)
# metro pins
for nm, p in (() if CLEAN else (('LOS CHOPOS STOP (position approx.)', chop), ('LAS GABIAS TERMINUS', term))):
    x, y = ax.Pf(p.x, p.y, 0)
    if not (60 < x < W - 300 and 420 < y < 2060): continue
    d.ellipse([x - 17, y - 58, x + 17, y - 24], fill=RDK); d.polygon([(x - 11, y - 32), (x + 11, y - 32), (x, y - 6)], fill=RDK)
    d.rectangle([x - 7, y - 49, x + 7, y - 36], outline=WHITE, width=3)
    d.text((x + 24, y - 40), nm, font=fnt('b', 24), fill=RDK, anchor='lm', stroke_width=4, stroke_fill=PAPER)

# ---------------------------------------------------------------- tags (what each piece is, with its size)
T = ax.tag; W_ = wg.W_
def at(g, z=0.0): c = g.representative_point(); return (c.x, c.y, z)
def m2(g): return f"{int(round(g.area, -1)):,} m²"
sols = lambda kind: [s for s in R['solids'] if s['kind'] == kind]
if GROUP == 'farmers':
    fl = unary_union([g for g, k in R['grounds'] if k in ('fields', 'fields_alt')])
    T((*W_(60, 90), 0), 'FIELDS', '%s m²' % f"{int(round(fl.area, -1)):,}", 'tree', 'top', col=OLIVE_M)
    T((*W_(40, 12), 0), 'ACEQUIA', None, 'water', 'bottom', col=BLUE_D)
    gr = [g for g, k in R['grounds'] if k == 'orchard_ground'][0]; T(at(gr), 'OLIVE GROVE', m2(gr), 'tree', 'bottom', col=OLIVE_M)
    h = sols('farm'); T(at(h[0]['g'], 7.0), 'FARM SHED · 7 m', '%s m²' % f"{int(round(sum(s['g'].area for s in h), -1)):,}", 'home', 'top', col=OLIVE_M)
    T(at(G['station_sq'], 2.6), "MARKET STALLS", 'no building', 'market', 'top', col=OLIVE_M)
    al = [g for g, k in R['grounds'] if k == 'allot'][0]; T(at(al), 'ALLOTMENTS', m2(al), 'tree', 'bottom', col=OLIVE_M)
if GROUP == 'residents':
    T(at(Q, 0), 'PARK', m2(Q), 'tree', 'bottom', col=OLIVE_M)
    pt = [g for g, k in R['grounds'] if k == 'pitch'][0]; T(at(pt), 'PITCH + COURTS', None, 'square', 'top')
    pl = [g for g, k in R['grounds'] if k == 'play'][0]; T(at(pl), 'PLAYGROUND', None, 'walk', 'bottom')
    T(at(G['school'][0]['g'], 7.6), 'SCHOOL · 2 FLOORS', m2(G['school_plot']), 'school', 'top', col=BLUE_D)
    T(at(G['station_sq']), 'STATION SQUARE', m2(G['station_sq']), 'square', 'bottom')
if GROUP == 'municipality':
    pb = sols('public'); T(at(pb[0]['g'], 9), 'SPORTS HALL', m2(pb[0]['g']), 'school', 'top', col=BLUE_D)
    T(at(pb[1]['g'], 7.6), 'HEALTH CENTRE', m2(pb[1]['g']), 'plus', 'top', col=BLUE_D)
    T(at(G['market'], 5.6), 'MARKET SQUARE', m2(G['corner_square']), 'market', 'bottom')
    sh = [s for s in R['solids'] if s.get('shop')]
    if sh: T(at(sh[0]['g'], sh[0]['z1']), 'HOMES + SHOPS · 4 FLOORS', None, 'home', 'bottom' if CLEAN else 'top')
    pk = [g for g, k in R['grounds'] if k == 'lawn'][0]; T(at(pk.intersection(Q).buffer(-60) if CLEAN and not pk.intersection(Q).buffer(-60).is_empty else pk), 'PARK', m2(pk), 'tree', 'bottom', col=OLIVE_M)
    T(at(G['school'][0]['g'], 7.6), 'SCHOOL · 2 FLOORS', m2(G['school_plot']), 'school', 'top', col=BLUE_D)
if GROUP == 'investor':
    st_ = [s for s in R['solids'] if s.get('shop') and s['g'].distance(G['station_sq']) < 1]
    if st_: T(at(st_[0]['g'], 15.6), '5 FLOORS + SHOPS', 'needs a plan change', 'home', 'top', dark=True)
    sb = [s for s in R['solids'] if s['g'].within(G['school_plot'].buffer(1))]
    if sb: T(at(sb[0]['g'], 12), 'FLATS · 4 FLOORS', 'no school', 'home', 'top', dark=True)
    cb = [s for s in R['solids'] if s['g'].within(Q.buffer(1)) and s['kind'] == 'home']
    if cb: T(at(cb[0]['g'], cb[0]['z1']), 'NEW QUARTER · 4–5 FLOORS', None, 'home', 'bottom')
    gh = sols('ghost')
    if gh: T(at(gh[0]['g'], 12), 'LATER: WEST EDGE', None, 'home', 'bottom')
if GROUP == 'defence':
    T((*W_(200, 8), 0), 'CLEAR ZONE · 6 m', None, 'fence', 'top', dark=True)
    T((*W_(250, 9), 0), 'PATROL ROAD · 4 m', None, 'fence', 'bottom')
    T((*W_(9, 22), 3.2), 'GUARD POST', None, 'home', 'top')
    bf = [g for g, k in R['grounds'] if k == 'buffer'][0]; T(at(bf), 'CORNER KEPT EMPTY', m2(bf), 'tree', 'bottom', col=OLIVE_M)
ax.draw_tags(top_y=640, bottom_y=1830, size=26, plain=CLEAN)

# ---------------------------------------------------------------- numbers (all from the geometry above), m²
def area(kinds, minus=('path',)):
    u = unary_union([g for g, k in R['grounds'] if k in kinds and not g.is_empty]); m_ = unary_union([g for g, k in R['grounds'] if k in minus and k not in kinds])
    return 0.0 if u.is_empty else (u.difference(m_).area if not m_.is_empty else u.area)
fp = lambda ss: sum(s['g'].area for s in ss)
floors = lambda s: max(1, round((s['z1'] - s['z0'] - (0.6 if s.get('shop') else 0)) / 3.0))
homes_s = [s for s in R['solids'] if s['kind'] in ('home', 'villa')]
gfa_h = sum(s['g'].area * (2 if s['kind'] == 'villa' else floors(s)) for s in homes_s)
villas = sum(1 for s in homes_s if s['kind'] == 'villa')
flats_gfa = gfa_h - sum(s['g'].area * 2 for s in homes_s if s['kind'] == 'villa')
add_gfa = G['add_m2'] if 'add' in keep else 0
homes = int(round((villas + flats_gfa * 0.85 / 90 + add_gfa / 110) / 10) * 10)
pub_gfa = sum(s['g'].area * floors(s) for s in R['solids'] if s['kind'] in ('public', 'farm')) + (N['school_gfa'] if 'school' in keep else 0)
new_st = sum(l.length for g, k in R['lines'] if k == 'street' for l in wg.lines_of(g))
tracks = sum(l.length for g, k in R['lines'] if k == 'track' for l in wg.lines_of(g))
paths_a = area(('path',), ())
green = area(('lawn', 'grove', 'buffer', 'pitch', 'court', 'play'))
farm = area(('fields', 'fields_alt', 'orchard_ground', 'allot'))
pubsq = area(('square',)) + (G['station_sq'].area + G['gate'].area if 'station' in keep else 0)
f = lambda v: f"{int(round(v, -1)):,}"
rows = [('Corner of the base, same area in all five plans', f(Q.area) + ' m²')]
if farm: rows.append(('Fields, orchard and farmland', f(farm) + ' m²'))
if green: rows.append(('Green: park, sport, buffer', f(green) + ' m²'))
if pubsq: rows.append(('Squares and public ground', f(pubsq) + ' m²'))
if gfa_h or add_gfa: rows.append(('Floor area of homes (new + added floors)', f(gfa_h + add_gfa) + ' m²'))
if homes: rows.append(('Homes (estimate: houses counted, flats 90 m²)', '≈ %d' % homes))
if pub_gfa: rows.append(('Floor area of public / farm buildings', f(pub_gfa) + ' m²'))
if GROUP == 'defence': rows.append(('Security band inside the fence (6 m clear + 4 m road)', f(area(('clear', 'road'))) + ' m²'))
mv = []
if new_st: mv.append(('New streets, 10 m wide (2 lanes, 2 pavements)', f(new_st) + ' m long · ' + f(new_st * 10) + ' m²'))
if tracks: mv.append(('Farm tracks, 4 m', f(tracks) + ' m long'))
if paths_a: mv.append(('Park paths', f(paths_a) + ' m²'))
mv.append(('Pedestrian crossings on main roads', '%d' % len(M['crossings'])))
for on, (pth, L_, sn) in routes.items(): mv.append(('Walk from %s to %s' % (on, sn), '%s m · %d min' % (f(L_), math.ceil(L_ / wg.WALK_SPEED))))
st = M['stats']
if st.get('n'): mv.append(('New buildings within 500 m walk of a stop', '%d %% (median %d min)' % (st['within_500_pct'], st['median_min'])))

# ---------------------------------------------------------------- page: the group's name, its building rules, nothing else
NAME = {'farmers': 'FARMERS', 'residents': 'RESIDENTS', 'municipality': 'MUNICIPALITY', 'investor': 'INVESTORS', 'defence': 'MINISTRY OF DEFENCE', 'today': 'TODAY'}   # 'today': the corner as it is, no plan (a base to draw zones on)
SHORT = {   # checked against the sources (research of 2 Dec 2026, every quote opened at its page); "BREAKS" = against a plan in force
    'farmers': ['The Vega stays farmland: build on urban land first (POTAUG 3.39)',
                'One farm shed: ≤ 0.5 % of the farm, 20 m from the edges, ≤ 7 m (NNSS)',
                'Station plot is rural land: market stalls only, no building',
                'BREAKS: POTAUG 4.27 plans homes and services on the corner'],
    'residents': ['School on urban land (8,860 m²)',
                  'No car park at the stop: park-and-ride is at La Gloria',
                  'BREAKS: POTAUG 4.27 plans homes and services on the corner'],
    'municipality': ['30 % protected housing; 10 % green and 5 % facilities ceded',
                     'Public buildings: ≤ 3 floors, 12 m (NNSS)',
                     'Corner, if released: homes, services, facilities (POTAUG 4.27)'],
    'investor': ['BREAKS: 5 floors on rural land — needs a new general plan (LISTA)',
                 'BREAKS: flats on the school plot — no school',
                 'Corner as a new quarter: fits POTAUG 4.27, if released'],
    'defence': ['Nothing built near the base without Defence\'s prior OK (RD 118/2019)',
                'Close security zone 300 m; on the north it ends at the road (Orden 169/1981)',
                'Until planned, the corner allows only farming (POTAUG 4.30)'],
    'today': ['The corner of the base, the station plot, the school plot · as they are']}
d.rectangle([0, 0, W, HB], fill=PAPER + (255 if PLAN else 235,))
for i in range(0 if PLAN else 60): d.line([(0, 420 + i), (W, 420 + i)], fill=PAPER + (int(235 * (1 - i / 60)),))
d.text((70, 130), NAME[GROUP], font=fnt('b', 110), fill=ACCENT, anchor='ls')
y = 200
for t in SHORT[GROUP]:
    brk = t.startswith('BREAKS')
    if brk and CLEAN: d.ellipse([82, y - 21, 94, y - 9], fill=RED)
    elif brk: d.line([(78, y - 26), (98, y - 6)], fill=RED, width=5); d.line([(78, y - 6), (98, y - 26)], fill=RED, width=5)
    else: d.ellipse([82, y - 21, 94, y - 9], fill=INK)
    d.text((116, y), t.replace('BREAKS: ', ''), font=fnt('b' if brk else 'r', 34), fill=RED if brk else INK, anchor='ls'); y += 48
kx = W - 560; ky = 90; fk = fnt('r', 28)
def key_item(x, sym, t):
    if sym == 'door': d.line([(x + 14, ky - 4), (x + 14, ky - 30)], fill=RED, width=3); d.ellipse([x + 8, ky - 38, x + 20, ky - 26], fill=RED)
    elif sym == 'pass': [d.line([(x + i * 12, ky - 14), (x + i * 12 + 7, ky - 14)], fill=RED, width=3) for i in range(3)]
    elif sym in ('car', 'walk'): d.ellipse([x + 2, ky - 30, x + 30, ky + 2], fill=DARK if sym == 'car' else RED); d.line([(x + 9, ky - 14), (x + 23, ky - 14)], fill=WHITE, width=3)
    elif sym == 'cross': d.ellipse([x + 2, ky - 30, x + 30, ky + 2], fill=BLUE_M); d.ellipse([x + 10, ky - 22, x + 22, ky - 6], fill=BLUE_K)
    elif sym == 'route': d.line([(x, ky - 14), (x + 34, ky - 14)], fill=RED, width=7)
    d.text((x + 46, ky - 4), t, font=fk, fill=INK, anchor='ls')
if ACCESS:
    key_item(kx, 'door', 'entrance (%d)' % len(doors)); ky += 52; key_item(kx, 'pass', 'passage (%d)' % len(passes)); ky += 52
    key_item(kx, 'car', 'entry / exit, cars'); ky += 52; key_item(kx, 'walk', 'entry / exit, on foot'); ky += 52
if not CLEAN: key_item(kx, 'route', 'walk to the metro'); ky += 52; key_item(kx, 'cross', 'crossing')
if PLAN:                                                       # scale bar (metres measured on the ground) and north arrow
    d.rounded_rectangle([W - 880, H - 210, W - 40, H - 40], 12, fill=WHITE + (235,))
    sx, sy = W - 820, H - 120; mpx = 1 / ax.s; seg = 50 / mpx
    for i in range(4): d.rectangle([sx + i * seg, sy - 16, sx + (i + 1) * seg, sy], fill=INK if i % 2 == 0 else WHITE, outline=INK, width=2)
    for i, t in enumerate(['0', '50', '100', '150', '200 m']): d.text((sx + i * seg, sy + 40), t, font=fnt('r', 28), fill=INK, anchor='ms')
    nx_, ny_ = W - 130, H - 140; d.polygon([(nx_, ny_ - 110), (nx_ - 32, ny_), (nx_, ny_ - 26), (nx_ + 32, ny_)], fill=INK); d.text((nx_, ny_ - 128), 'N', font=fnt('b', 40), fill=INK, anchor='ms')
d.text((70, H - 24), 'Catastro · OSM · PNOA · Diputación de Granada · schematic, ours' + (' · white buildings: today + what the plan in force builds by 2040 (projection)' if os.environ.get('BAU') else ''), font=fnt('r', 20), fill=G5, anchor='ls')
img.save(OUT, optimize=True)
json.dump(dict(group=GROUP, rows=rows, mv=mv, homes=homes, green=green, farm=farm, gfa_homes=gfa_h + add_gfa, pub_gfa=pub_gfa, crossings=len(M['crossings']),
               new_streets_m=new_st, walks={k: v[1] for k, v in routes.items()}, stats=st), open(OUT[:-4] + '.json', 'w'))
print('written', OUT, json.dumps(dict(rows=rows, mv=mv)))
