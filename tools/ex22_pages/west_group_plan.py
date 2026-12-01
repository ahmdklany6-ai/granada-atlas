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
ACCENT = {'farmers': OLIVE_M, 'residents': RED, 'municipality': BLUE_D, 'investor': RDK, 'defence': (83, 70, 28)}[GROUP]
GROUND = {'fields': (229, 226, 196), 'fields_alt': (214, 216, 180), 'orchard_ground': (223, 222, 199), 'sand': (232, 226, 198),
          'square': SAND, 'lawn': LAWN, 'path': (250, 249, 246), 'pitch': LAWN_D, 'court': BLUE_P, 'play': SAND,
          'clear': G2, 'road': G3, 'buffer': mix(LAWN, PAPER, 0.3), 'allot': (214, 216, 180), 'grove': LAWN}
FIT = unary_union([G['station_sq'], G['school_plot'], Q, unary_union([p for p in G['lots'] if p.distance(D['corner']) < 420])])

ax = Axo(W, H, FIT, az=30, el=36, box_px=(160, 420, 3680, 1640), ss=2, zfit=12)
V = ax.view(); FR = D['FR'].intersection(V)

# ---------------------------------------------------------------- the city as it is, pale grey (nothing cut: the edges fade at the end)
ax.fill(FR, (250, 250, 249))
for g, lu in D['landuse']:
    if lu in ('farmland', 'orchard', 'meadow', 'grass') and g.intersects(V): ax.fill(g, (241, 240, 230) if GROUP != 'farmers' else (232, 230, 205))
ax.fill(base.intersection(V), G1)
for g, nm in D['parks']:
    if g.intersects(V): ax.fill(g, mix(LAWN, PAPER, 0.25)); ax.dots(g, LAWN_D, 2.0, 1.0, seed=3)
for g, w in D['water']:
    if g.intersects(V): ax.fill(g.buffer({'river': 3.2, 'stream': 1.4}.get(w.get('ww'), 0.8), cap_style=2).intersection(FR), mix(WATER, PAPER, 0.2))
for g, s in D['streets']:
    if g.intersects(V):
        hw = s.get('hw'); ax.fill(g.buffer(wd.WID.get(hw, 6) / 2, cap_style=2).intersection(FR), (236, 236, 235), G3, 0.4)
for g, b in D['blds']:
    if g.intersects(V): ax.solid(g, 0, (b.get('lv') or 1) * 3.0, 'ex', fade=0.15, detail=False)
fence_keep = D['fence'] if GROUP == 'defence' else D['fence'].difference(Q.buffer(4))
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
        elif k == 'track': ax.fill(l.buffer(2.0, cap_style=2), (232, 226, 198), KHAKI, 0.4)
        elif k == 'street': ax.fill(l.buffer(5.0, cap_style=2).intersection(Q.buffer(2)) if l.intersects(Q) else l.buffer(5.0, cap_style=2), (236, 236, 235), G4, 0.5); ax.stroke(l, WHITE, 0.8, 0.02, (3, 4.5))
        elif k == 'fence_old': ax.stroke(l, SAND, 3.4, 0.04)
        elif k == 'fence_inner':
            ax.stroke(l, INK, 1.2, 2.4, (5, 3))
            for t in np.arange(0, l.length, 6.0): p = l.interpolate(t); ax.post(p.x, p.y, 2.4, INK, 0.8)
keep = R['keep']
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
for s in R['solids']:
    ax.solid(s['g'], s['z0'], s['z1'], s['kind'], shop=s.get('shop', False), gable=(2.6 if s['kind'] == 'villa' else 2.2) if s.get('gable') else 0.0,
             fade=0.15 if s['kind'] == 'ghost' else 0.0, cast=s['kind'] != 'ghost')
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
for g in car: ax.stroke(g.intersection(V), RTINT, 9.0, 0.08, alpha=170); ax.stroke(g.intersection(V), ROSE, 3.0, 0.09)
for on, (pth, L_, sn) in routes.items():
    if len(pth) > 1:
        l = LineString(pth); ax.stroke(l, BLUSH, 16.0, 0.1, alpha=200); ax.stroke(l, RED, 5.5, 0.12)
for c in M['crossings']: ax.ring(c, 11, BLUE_M, 0.1, None, 120); ax.ring(c, 4.0, BLUE_K, 0.1, None, 255)
for p in (chop, term): ax.ring((p.x, p.y), 16, BLUE_M, 0.1, None, 90)
ax.flush()
for pts, lab in R['arrows']: ax.arrow(pts, ACCENT, 7, 18, 0.4, 70, 200)
img = ax.finish(); ax.vignette(60, 40); img = ax.img; d = ax.df

# words on the ground
O, E_, S_ = np.array([441481.0, 4110337.0]), wg.E, wg.S
ax.ground_text('CARRETERA DE GABIA', tuple(O + E_ * 150 + S_ * (-8)), tuple(O + E_ * 330 + S_ * (-8)), 24, G6, PAPER)
ax.ground_text('ARMILLA AIR BASE', tuple(O + E_ * 420 + S_ * 160), tuple(O + E_ * 420 + S_ * 30), 40, G5, None, spacing=0.12)
ax.ground_text('LOS LLANOS', (441560, 4110700), (441700, 4110740), 34, G5, None, spacing=0.12)
for pts, lab in R['arrows']: ax.ground_text(lab, pts[0], pts[-1], 30, ACCENT, WHITE, dy=-34)
# metro pins
for nm, p in (('LOS CHOPOS STOP (position approx.)', chop), ('LAS GABIAS TERMINUS', term)):
    x, y = ax.Pf(p.x, p.y, 0)
    if not (60 < x < W - 300 and 380 < y < 1640): continue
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
    T((*W_(60, 90), 0), 'FIELDS BETWEEN FARM TRACKS', '%s m² · strips 24 m wide on the lines of Los Llanos\'s streets' % f"{int(round(fl.area, -1)):,}", 'tree', 'top', col=OLIVE_M)
    T((*W_(40, 12), 0), 'ACEQUIA ALONG EVERY TRACK', 'irrigation channel (schematic)', 'water', 'bottom', col=BLUE_D)
    gr = [g for g, k in R['grounds'] if k == 'orchard_ground'][0]; T(at(gr), 'OLIVE GROVE', '%s · trees 7 m apart' % m2(gr), 'tree', 'bottom', col=OLIVE_M)
    h = sols('farm'); T(at(h[0]['g'], 6.5), 'FARM HUB · STORE + PACKING · 6.5 m', 'cooperative sheds %s m² on the road' % f"{int(round(sum(s['g'].area for s in h), -1)):,}", 'home', 'top', col=OLIVE_M)
    T(at(G['station_sq'], 5.0), "FARMERS' MARKET AT THE STOP", 'roof 5 m on the station plot · %s' % m2(G['station_sq']), 'market', 'top', col=OLIVE_M)
if GROUP == 'residents':
    T(at(Q, 0), 'PARK FOR LOS LLANOS', '%s on the corner · paths, groves, a lawn' % m2(Q), 'tree', 'bottom', col=OLIVE_M)
    pt = [g for g, k in R['grounds'] if k == 'pitch'][0]; T(at(pt), 'FOOTBALL PITCH 64 × 42 m', 'and two courts 28 × 15 m', 'square', 'top')
    pl = [g for g, k in R['grounds'] if k == 'play'][0]; T(at(pl), 'PLAYGROUND', 'next to the kiosk and the crossing', 'walk', 'bottom')
    v = sols('villa'); T(at(v[len(v) // 2]['g'], 8.6), 'HOUSES ON THE EMPTY PLOTS · 2 FLOORS', '%d detached houses, as the street is built' % len(v), 'home', 'top')
    T(at(G['school'][0]['g'], 7.6), 'SCHOOL · 2 FLOORS', 'plot %s' % m2(G['school_plot']), 'school', 'top', col=BLUE_D)
    T(at(G['station_sq']), 'STATION SQUARE', m2(G['station_sq']), 'square', 'bottom')
if GROUP == 'municipality':
    pb = sols('public'); T(at(pb[0]['g'], 9), 'SPORTS HALL · 9 m', 'public · %s' % m2(pb[0]['g']), 'school', 'top', col=BLUE_D)
    T(at(pb[1]['g'], 7.6), 'HEALTH CENTRE · 2 FLOORS', 'public · %s' % m2(pb[1]['g']), 'plus', 'top', col=BLUE_D)
    T(at(G['market'], 5.6), 'SQUARE WITH MARKET ROOF', m2(G['corner_square']), 'market', 'bottom')
    sh = [s for s in R['solids'] if s.get('shop')]
    if sh: T(at(sh[0]['g'], sh[0]['z1']), 'HOMES · 4 FLOORS · SHOPS BELOW', 'only along the road', 'home', 'bottom')
    pk = [g for g, k in R['grounds'] if k == 'lawn'][0]; T(at(pk), 'PARK (GENERAL SYSTEM)', m2(pk), 'tree', 'bottom', col=OLIVE_M)
    v = sols('villa'); T(at(v[len(v) // 2]['g'], 8.6), 'HOUSES AND ROWS AS ZONED', 'the empty plots finished by the ordinance', 'home', 'top')
    T(at(G['school'][0]['g'], 7.6), 'SCHOOL · 2 FLOORS', 'plot %s' % m2(G['school_plot']), 'school', 'top', col=BLUE_D)
if GROUP == 'investor':
    st_ = [s for s in R['solids'] if s.get('shop') and s['g'].distance(G['station_sq']) < 1]
    if st_: T(at(st_[0]['g'], 15.6), 'BLOCK AT THE STOP · 5 FLOORS · SHOPS', 'rural land today — needs a plan change', 'home', 'top', dark=True)
    sb = [s for s in R['solids'] if s['g'].within(G['school_plot'].buffer(1))]
    if sb: T(at(sb[0]['g'], 12), 'FLATS ON THE SCHOOL PLOT · 4 FLOORS', 'no school: the plot is sold · %s' % m2(G['school_plot']), 'home', 'top', dark=True)
    T(at(G['infill'][len(G['infill']) // 2]['g'], 9), 'ROWS ON THE EMPTY PLOTS · +1 FLOOR', 'the most the ordinance gives, then one more', 'home', 'top')
    cb = [s for s in R['solids'] if s['g'].within(Q.buffer(1)) and s['kind'] == 'home']
    if cb: T(at(cb[0]['g'], cb[0]['z1']), 'NEW QUARTER ON THE CORNER · 4–5 FLOORS', 'if the base sells the land', 'home', 'bottom')
    gh = sols('ghost')
    if gh: T(at(gh[0]['g'], 12), 'NEXT: THE WEST EDGE', 'later phase (pale)', 'home', 'bottom')
if GROUP == 'defence':
    T((*W_(200, 8), 0), 'CLEAR ZONE 6 m INSIDE THE FENCE', 'nothing built, nothing planted', 'fence', 'top', dark=True)
    T((*W_(250, 9), 0), 'PATROL ROAD · 4 m', 'masts every 60 m', 'fence', 'bottom')
    T((*W_(9, 22), 3.2), 'GUARD POST', 'at the north-west corner', 'home', 'top')
    bf = [g for g, k in R['grounds'] if k == 'buffer'][0]; T(at(bf), 'CORNER KEPT EMPTY', '%s · grass buffer' % m2(bf), 'tree', 'bottom', col=OLIVE_M)
ax.draw_tags(top_y=600, bottom_y=1420, size=25)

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

# ---------------------------------------------------------------- page
d.rectangle([0, 0, W, 330], fill=PAPER + (235,))
d.text((70, 120), TITLE[GROUP], font=fnt('b', 96), fill=ACCENT, anchor='ls')
d.text((74, 178), 'THE WEST CORNER · LAS GABIAS (LOS LLANOS) AND THE NORTH-WEST CORNER OF THE ARMILLA AIR BASE · 3D PLAN, LOOKING NNE', font=fnt('b', 30), fill=G5, anchor='ls')
p = PROG.get(GROUP, {})
d.text((74, 236), (p.get('stance') or STANCE[GROUP]) + ('' if p.get('stance') else '  (our reading)'), font=fnt('r', 32), fill=INK, anchor='ls')
if p.get('key_question'): d.text((74, 284), 'Key question: ' + p['key_question'], font=fnt('r', 28), fill=G6, anchor='ls')
# bottom panel: numbers | movement | rules
y0 = 1690; d.rectangle([0, y0, W, H], fill=PAPER + (240,)); d.line([(70, y0 + 6), (W - 70, y0 + 6)], fill=ACCENT, width=4)
def table(x, w, head, rows_, size=25):
    d.text((x, y0 + 56), head, font=fnt('b', 28), fill=ACCENT, anchor='ls'); y = y0 + 100
    for a, b in rows_:
        d.text((x, y), a, font=fnt('r', size), fill=INK, anchor='ls'); d.text((x + w, y), b, font=fnt('b', size), fill=INK, anchor='rs'); y += 38
table(70, 1150, 'AREAS, COMPUTED FROM THE PLAN', rows)
table(1300, 1200, 'MOVEMENT · WALKING ALONG STREETS AND PATHS (80 m a minute)', mv)
xr = 2600; d.text((xr, y0 + 56), 'RULES THIS PLAN FOLLOWS', font=fnt('b', 28), fill=ACCENT, anchor='ls'); y = y0 + 100
rules = [(r_.get('rule') or r_.get('text') or str(r_)) + (' (' + r_['source'] + ')' if r_.get('source') else '') for r_ in (p.get('rules') or [])][:6]
if not rules: rules = RULES[GROUP]
for t in rules:
    brk = t.startswith('BREAKS')
    words, line_ = t.split(), ''
    for wd_ in words:
        if d.textlength(line_ + ' ' + wd_, font=fnt('r', 23)) > 1140: d.text((xr, y), line_, font=fnt('b' if brk else 'r', 23), fill=RED if brk else INK, anchor='ls'); y += 31; line_ = '   ' + wd_
        else: line_ = (line_ + ' ' + wd_) if line_ else '• ' + wd_
    d.text((xr, y), line_, font=fnt('b' if brk else 'r', 23), fill=RED if brk else INK, anchor='ls'); y += 39
    if y > H - 60: break
d.text((70, H - 22), 'Catastro · OSM · PNOA (IGN) · Diputación de Granada GIS · Junta de Andalucía (metro) · shapes, sizes and positions schematic (ours); walks measured on the OSM network plus the plan\'s own ways; the corner is Defence land — every plan but Defence\'s assumes it is released',
       font=fnt('r', 20), fill=G5, anchor='ls')
img.save(OUT, optimize=True)
json.dump(dict(group=GROUP, rows=rows, mv=mv, homes=homes, green=green, farm=farm, gfa_homes=gfa_h + add_gfa, pub_gfa=pub_gfa, crossings=len(M['crossings']),
               new_streets_m=new_st, walks={k: v[1] for k, v in routes.items()}, stats=st), open(OUT[:-4] + '.json', 'w'))
print('written', OUT, json.dumps(dict(rows=rows, mv=mv)))
