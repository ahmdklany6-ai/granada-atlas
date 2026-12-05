"""Exercise 2.2 · the open triangle, west corner — the layout of the owner's programme (owner, 5 Dec 2026; the zones and notes are in
triangle_site.py). Then, on a test view, the owner drew how the buildings should be: "make the buildings like this" — a row of separate,
compact blocks along the park edge (about ten, 40–130 m long, filling the band, passages of 15–40 m between them), "the same on the road".
The layout:
  · the blue band (road front and park front): a string of compact blocks (U and courtyard blocks), 4–5 floors, shops / cafés / public
    rooms on the ground floor facing the road or the park, flats above; the gaps are where Los Llanos's streets come through and where
    passages lead down to the park;
  · the khaki triangle: courtyard blocks of 4–5 floors (3 next to the park) between streets that continue Los Llanos's streets
    (Paseo de los Pinos, Calle Paseo de la Alameda, Camino de Churriana — the main entrance, at its roundabout — Calle Los Chopos,
    Calle Las Margaritas) across the road down to the river, and cross streets parallel to the road; one car loop round the
    triangle in the gap the owner left between the band and the triangle; the streets run on east (the triangle continues);
  · the river park: a running track and a cycle track along the whole river on the quarter's bank, a promenade at the foot of the
    blocks, seating terraces over the river where the streets arrive (looking south-west across the water to the fields of the Vega),
    two new footbridges; existing paths, sheds and roads stay;
  · the school on its plot: a building of 2 floors, a yard, a sport court, the entrance from the quiet street.
Writes a layout.json (schema: triangle_check.py) with the zones and the "story" the sheets draw (triangle_view.py).
  python3 triangle_programme.py <layout.json>          env TRIANGLE_SITE=<site.json> (else built from data/ex22/frame_NW.json)
Not part of the site or of the tests."""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from triangle_lay import *
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union, substring, nearest_points
from shapely import affinity
from triangle_owner3 import ROAD, ROUNDABOUT, TIP, SCHOOL_LINE

OUT = sys.argv[1]
STRIP, RES, PARK, SCHOOL = ZONE['strip'], ZONE['res'], ZONE['park'], ZONE['school']
# owner's marks (5 Dec): the blue west tip of the band joins the river park (with a small café)
TIPG = Polygon(TIP).buffer(4)
STRIP = MultiPolygon([q for q in polys(STRIP.difference(TIPG.buffer(2))) if q.area > 2000])
PARK = unary_union([PARK, TIPG.difference(RES.buffer(2)).difference(STRIP.buffer(1))]).buffer(0)
ZONE['strip'], ZONE['park'] = STRIP, PARK
L = Layout('Blocks on the edges, courts inside',
           'A string of compact blocks with shops and cafés lines the road and the park; inside, courtyard blocks between streets that '
           'carry Los Llanos down to the river; a running track, a cycle track and terraces over the water along the whole park.')
D_ = (-0.531, -0.848)                     # the cross direction: from the road towards the river (perpendicular to the park edge)
U_ = E                                    # along the road


def ray(p, d, a=-80, b=900): return LineString([(p[0] + d[0] * a, p[1] + d[1] * a), (p[0] + d[0] * b, p[1] + d[1] * b)])
def clipl(l, g):
    r = l.intersection(g)
    ls = lines(r)
    return max(ls, key=lambda q: q.length) if ls else None


# ------------------------------------------------------------------------------------------------ streets
# the loop round the triangle: in the gap the owner left between the band and the triangle (about 14 m)
gap = BASE.difference(STRIP).difference(RES)
north_edge = LineString([(441623.3, 4110282.9), (442444.7, 4110505.1)])        # the triangle's north side
sw_edge = LineString([(441620.3, 4110175.6), (442429.8, 4109652.3)])           # its side along the park band
west_edge = LineString([(441620.3, 4110175.6), (441623.3, 4110282.9)])
def off(l, d):
    o = l.parallel_offset(abs(d), 'left' if d > 0 else 'right'); return max(lines(o), key=lambda q: q.length)
loopN = off(north_edge, 7.0); loopS = off(sw_edge, -7.0); loopW = off(west_edge, 7.0)
# make the three meet: extend and cut at their crossings
def ext(l, k=60):
    (x0, y0), (x1, y1) = l.coords[0], l.coords[-1]; n = math.dist((x0, y0), (x1, y1)); ux, uy = (x1 - x0) / n, (y1 - y0) / n
    return LineString([(x0 - ux * k, y0 - uy * k), (x1 + ux * k, y1 + uy * k)])
pNW = ext(loopN).intersection(ext(loopW)); pSW = ext(loopS).intersection(ext(loopW))
loopN = LineString([(pNW.x, pNW.y), (442452, loopN.coords[-1][1] + (442452 - loopN.coords[-1][0]) * 0.222)])
loopS = LineString([(pSW.x, pSW.y), (442452, loopS.coords[-1][1] + (442452 - loopS.coords[-1][0]) * (-0.646))])
loopW = LineString([(pSW.x, pSW.y), (pNW.x, pNW.y)])
L.street(loopN, 'local', 13, 'North street (the loop)'); L.street(loopS, 'local', 13, 'Park street (the loop)'); L.street(loopW, 'local', 13, 'West street (the loop)')
# owner's red mark: the road on the river's WEST bank and the roundabout west of the bridge (proposal); the roads on the quarter's
# bank between them (the old roundabout, the Carretera de N-323A and the Carretera de Alhendín along the park) give way to the park
# the hand-drawn line follows the river at 5–35 m; the road is drawn 24 m off the river's centre line on the west bank, from the
# north end of the mark to its south end (a smooth version of the owner's stroke)
_s0, _s1 = RIVER_NS.project(Point(ROAD[0])), RIVER_NS.project(Point(ROAD[-1]))
_rd = max(lines(substring(RIVER_NS, _s0, _s1).parallel_offset(24, 'right', join_style=1)), key=lambda q: q.length).simplify(1.0)
L.d['moved_roads'] = [dict(line=[[round(x, 1), round(y, 1)] for x, y in _rd.coords], width=14, name='Riverside road, moved to the west bank (proposal)')]
_rb = nearest_points(_rd, Point(ROUNDABOUT[:2]))[0]; RB = [round(_rb.x, 1), round(_rb.y, 1)]     # the owner's circle, on the road
L.d['roundabouts'] = [dict(at=RB, r=ROUNDABOUT[2])]
_keep_names = ('Carretera de Gabia', 'Carretera de Granada a Alhama de Granada', 'Circunvalación Las Gabias - Alhendín', 'Circunvalación Norte',
               'Calle Las Estanquillas', 'Camino Río Dílar')
L.d['removed_streets'] = [s_['line'] for s_ in SITE['streets'] if s_['car'] and s_.get('nm') not in _keep_names
                          and LineString(s_['line']).intersection(PARK.buffer(8)).length > 0.5 * LineString(s_['line']).length]

# Los Llanos's streets carried across the road down to the river
CROSS = [('Calle Paseo de la Alameda', 'shared', 11), ('Camino de Churriana (roundabout on the Carretera de Gabia)', 'main', 22),
         ('Calle Los Chopos', 'shared', 11), ('Calle Santa Isabel', 'shared', 11), ('Calle Las Margaritas', 'shared', 11)]
cross_lines = []
for nm, kind, w in CROSS:
    j = JUNCTIONS[nm]; r = ray(j, D_, 0, 1200)
    hit = r.intersection(loopS)
    if hit.is_empty:                                      # the west ones meet the west street instead
        hit = r.intersection(loopW)
    if hit.is_empty: continue
    hp = hit if hit.geom_type == 'Point' else list(hit.geoms)[0]
    ln = LineString([j, (hp.x, hp.y)])
    short = nm.split(' (')[0]
    L.street(ln, kind, w, ('Main avenue — ' if kind == 'main' else '') + short + ' (continued)')
    L.entrance(j, 'car' if kind == 'main' else 'ped', short)
    cross_lines.append((nm, kind, w, ln, (hp.x, hp.y)))
# cross streets inside the triangle, parallel to the road, every ~135 m
par = []
for k in range(1, 8):
    l = off(north_edge, -(135.0 * k)); l = ext(l, 400)
    c = clipl(l, RES.buffer(-4))
    if c is None or c.length < 120: continue
    c = LineString([(c.coords[0][0], c.coords[0][1]), (442452, c.coords[0][1] + (442452 - c.coords[0][0]) * 0.222)]).intersection(RES.buffer(0.5).union(box(442400, 4109000, 442460, 4111000)))
    c = max(lines(c), key=lambda q: q.length) if lines(c) else None
    if c is None or c.length < 120: continue
    # start it on the loop (west end on the park street)
    a = ext(c, 60).intersection(loopS)
    if not a.is_empty and a.geom_type == 'Point': c = LineString([(a.x, a.y), c.coords[-1]])
    L.street(c, 'local', 12, 'Cross street %d' % k); par.append(c)
# the cross streets carried on to the east edge (the triangle continues)
ALL_ST = [LineString(s['line']) for s in L.d['streets']]
for p in par:
    L.entrance(p.coords[-1], 'car', 'the rest of the triangle (east)')

# ------------------------------------------------------------------------------------------------ the band: compact blocks
road_arm = STRIP.intersection(box(441400, 4110200, 442460, 4110600)).difference(LineString(sw_edge.coords).buffer(1))
road_arm = max(polys(STRIP.difference(Polygon([(441560, 4110300), (441560, 4110100), (442460, 4109500), (442460, 4110480)]))), key=lambda q: q.area)
park_arm = max(polys(STRIP.difference(road_arm.buffer(0.01))), key=lambda q: q.area)
def cuts_along(arm, keys, step, width):
    """passages across an arm: at the cross streets (their width + 8 m) and between them every `step` metres (width)"""
    cl = []
    for nm, kind, w, ln, hp in cross_lines:
        cl.append(ext(ln, 200).buffer(w / 2 + 6, cap_style=2))
    return cl
# Paseo de los Pinos: a walk through the band to the north street
_pj = JUNCTIONS['Paseo de los Pinos']; _pn = nearest_points(loopN, Point(_pj))[0]
pinos = LineString([_pj, (_pn.x, _pn.y)]); L.street(pinos, 'ped', 10, 'Paseo de los Pinos (continued, on foot)'); L.entrance(_pj, 'ped', 'Paseo de los Pinos')
corr = [ext(ln, 220).buffer(w / 2 + 5, cap_style=2) for nm, kind, w, ln, hp in cross_lines] + [ext(pinos, 30).buffer(10, cap_style=2)]
def axis_of(arm):
    r = arm.minimum_rotated_rectangle; c = list(r.exterior.coords); e = max(((c[i], c[i + 1]) for i in range(4)), key=lambda e: math.dist(*e))
    return LineString(e)
def extra_passages(arm, n_len, width):
    """passages every ~n_len metres along the arm between the street corridors"""
    ax_ = axis_of(arm); ux = ((ax_.coords[1][0] - ax_.coords[0][0]) / ax_.length, (ax_.coords[1][1] - ax_.coords[0][1]) / ax_.length); nx = (-ux[1], ux[0])
    pieces = sorted(polys(arm.difference(unary_union(corr))), key=lambda q: ax_.project(q.centroid))
    out = []
    for q in pieces:
        a = axis_of(q); n = max(0, int(round(a.length / n_len)) - 1)
        for i in range(n):
            p = a.interpolate((i + 1) / (n + 1), normalized=True)
            ln = LineString([(p.x - nx[0] * 200, p.y - nx[1] * 200), (p.x + nx[0] * 200, p.y + nx[1] * 200)]); PASS_LINES.append(ln)
            out.append(ln.buffer(width / 2, cap_style=2))
    return out
PASS_LINES = []
pas_road = extra_passages(road_arm, 85, 18)
PASS_LINES = []; pas_park = extra_passages(park_arm, 95, 24); park_pass_lines = list(PASS_LINES)
blocks_road = [q for q in polys(road_arm.difference(unary_union(corr + pas_road))) if q.area > 900]
blocks_park = [q for q in polys(park_arm.difference(unary_union(corr + pas_park))) if q.area > 900]
# the west tip (where the two arms meet): two blocks one behind the other, as the owner drew
def court_block(q, depth=13.0, inset=3.0, open_to=None, floors=5, zone='strip', use='mixed', joints=True):
    """a U or courtyard block filling the plot q: a ring `depth` deep, opened on the side towards `open_to` (a point)"""
    o = q.buffer(-inset, join_style=2)
    if o.is_empty: return []
    o = max(polys(o), key=lambda g: g.area)
    inner = o.buffer(-depth, join_style=2)
    if inner.is_empty or inner.area < 220:                     # too thin for a court: a solid block (cut if very long)
        return [b for b in bars_in(o, main_angle(o), depth=14, gap=16, inset=0.5, maxlen=60, cut=6) if b.area > 100] or [o]
    inner = max(polys(inner), key=lambda g: g.area)
    ringp = o.difference(inner)
    c = inner.centroid
    if open_to is not None:                                     # the opening: from the court to the side facing open_to
        t = (open_to[0] - c.x, open_to[1] - c.y); n = math.hypot(*t); t = (t[0] / n, t[1] / n)
        wd = max(8.0, min(16.0, math.sqrt(inner.area) * 0.45))
        cut = LineString([(c.x, c.y), (c.x + t[0] * 200, c.y + t[1] * 200)]).buffer(wd / 2, cap_style=2)
        ringp = ringp.difference(cut)
    ic = list(inner.exterior.coords)[:-1]
    for vx, vy in (ic if joints else []):                       # a thin joint at each inner corner: the wings read as bars
        dx, dy = vx - c.x, vy - c.y; n = math.hypot(dx, dy) or 1
        ringp = ringp.difference(LineString([(vx, vy), (vx + dx / n * (depth * 2.2), vy + dy / n * (depth * 2.2))]).buffer(0.35, cap_style=2))
    out = [g for g in polys(ringp) if g.area > 90]
    res = []
    for g in out:
        if len(g.interiors):                                    # still closed: cut once at a corner
            a = list(g.exterior.coords)[0]; res += [h for h in polys(g.difference(LineString([a, (c.x, c.y)]).buffer(3 if joints else 0.35, cap_style=2))) if h.area > 90]
        else: res.append(g)
    return res, inner
def thick(g):
    c = list(g.minimum_rotated_rectangle.exterior.coords); return min(math.dist(c[0], c[1]), math.dist(c[1], c[2]))
def add_block(q, floors, open_to, zone, use, court_kind, complete=False):
    r = court_block(q, open_to=None if complete else open_to, joints=not complete)
    if isinstance(r, tuple): r = ([b for b in r[0] if thick(b) >= 9 and b.area >= 120], r[1])
    else: r = [b for b in r if thick(b) >= 9 and b.area >= 120]
    if isinstance(r, tuple):
        bs, inner = r; L.open(inner.buffer(-1.5), court_kind)
        for i, b in enumerate(bs): L.building(b, zone, use, floors if i % 3 else max(floors - 1, 3) if zone == 'res' else floors)
        return bs, inner
    for b in r: L.building(b, zone, use, floors)
    return r, None

loop_all = unary_union([loopN, loopS, loopW])
for q in blocks_road:
    c = q.centroid; tgt = nearest_points(loopN, c)[0]
    add_block(q, 5, (tgt.x, tgt.y), 'strip', 'mixed', 'courtyard', complete=True)
for q in blocks_park:
    c = q.centroid; tgt = nearest_points(loopS.union(loopW), c)[0]
    add_block(q, 4, (tgt.x, tgt.y), 'strip', 'mixed', 'courtyard', complete=True)
# owner's orange mark: the blocks complete (closed courts) and a building on top along the whole arm, the passages and the streets
# running underneath it: over each gap an upper building from 7.2 m (two storeys of clear height) to the blocks' roof, and over the
# whole outer wing one more storey that ties the row into one building
FL0_, FL_ = 4.2, 3.0
OUTER = {'road': LineString([(441493.5, 4110345.5), (442444.4, 4110556.8)]),
         'park': LineString([(441501.4, 4110180.5), (441551.1, 4110121.5), (441819.2, 4109945.9), (441814.5, 4109925.3), (442233.3, 4109647.7), (442441.1, 4109487.4)])}
_gaps = unary_union(corr + pas_road + pas_park)
for nm_, arm, fl in (('road', road_arm, 5), ('park', park_arm, 4)):
    top = FL0_ + (fl - 1) * FL_
    band = arm.buffer(-3, join_style=2).intersection(OUTER[nm_].buffer(16, cap_style=2))
    band = max(polys(band), key=lambda q: q.area)
    blk = unary_union([Polygon(b_['poly']) for b_ in L.d['buildings'] if b_['zone'] == 'strip' and Polygon(b_['poly']).intersects(arm)])
    for gpc in polys(band.difference(blk.buffer(0.01)).buffer(0)):
        if gpc.area < 80 or thick(gpc) < 6 or gpc.intersection(_gaps).area < 0.5 * gpc.area: continue     # only over a street or a passage
        L.building(gpc, 'strip', 'mixed', fl); L.d['buildings'][-1].update(z0=7.2, z1=top, upper='bridge')
    for piece in polys(band.simplify(0.5)):
        L.building(piece, 'strip', 'mixed', fl); L.d['buildings'][-1].update(z0=top, z1=top + FL_, upper='crown')
for q in []:
    c = q.centroid; tgt = nearest_points(loopS.union(loopW), c)[0]
    add_block(q, 5, (tgt.x, tgt.y), 'strip', 'mixed', 'courtyard')

# ------------------------------------------------------------------------------------------------ the triangle: courtyard blocks
res_st = [(ln, w) for nm, kind, w, ln, hp in cross_lines] + [(p, 12) for p in par]
res_blocks = blocks_between(RES.buffer(-3, join_style=2), [(l, w + 6) for l, w in res_st], min_area=1500)
garden_done = 0
for i, q in enumerate(sorted(res_blocks, key=lambda q: (round(q.centroid.y / 50), q.centroid.x))):
    near_park = q.distance(loopS) < 30
    # every fourth block (from the west): a public garden / play ground instead of buildings (≥ 10 % of the zone open to all)
    if (i % 4 == 2 and q.area > 6000) or q.area < 2500:
        L.open(q.buffer(-2, join_style=2), 'garden' if q.area >= 2500 else 'play', 'Neighbourhood garden'); garden_done += q.area
        L.trees(scatter_trees(q.buffer(-6), 55, (3.0, 4.4), seed=i))
        continue
    # big blocks are split in two by a lane so that no block is longer than about 130 m
    a = axis_of(q)
    parts = [q]
    if a.length > 150:
        m = a.interpolate(0.5, normalized=True); ux = ((a.coords[1][0] - a.coords[0][0]) / a.length, (a.coords[1][1] - a.coords[0][1]) / a.length)
        lane = LineString([(m.x - ux[1] * 300, m.y + ux[0] * 300), (m.x + ux[1] * 300, m.y - ux[0] * 300)])
        parts = [g for g in polys(q.difference(lane.buffer(5, cap_style=2))) if g.area > 1200]
        lc = clipl(lane, q)
        if lc is not None: L.street(ext(LineString(lc.coords), 12), 'ped', 8, 'Lane')
    for g in parts:
        c = g.centroid; tgt = nearest_points(loopS, c)[0]
        add_block(g, 3 if near_park else 5 if g.distance(loopN) < 40 else 4, (tgt.x, tgt.y), 'res', 'homes', 'courtyard')

# ------------------------------------------------------------------------------------------------ the park
def bankpiece(d, s0=0, s1=None):
    l = bank(d, s0, s1); c = l.intersection(PARK.buffer(-1.5))
    ls = sorted(lines(c), key=lambda q: -q.length)
    return ls
RLEN = RIVER_NS.length
run = [l for l in bankpiece(16, 0, RLEN) if l.length > 40]
cyc = [l for l in bankpiece(27, 0, RLEN) if l.length > 40]
for l in run: L.path(l, 'run', 3.0)
for l in cyc: L.path(l, 'cycle', 3.5)
prom = [l for l in bankpiece(40, 0, RLEN) if l.length > 40]
for l in prom: L.path(l, 'walk', 5.0)
# seats: terraces on the bank where the streets and passages arrive, looking SW over the water to the fields
arrivals = [hp for nm, kind, w, ln, hp in cross_lines] + [g.centroid.coords[0] for g in pas_park]
seat_s = sorted({round(river_s(p) / 10) * 10 for p in arrivals})
seat_s = [s for s in seat_s if 600 < s < RLEN - 40]
added = []
for s in seat_s + [300, 450]:
    if any(abs(s - a) < 60 for a in added): continue
    c = river_pt(s, 8.0); c2 = river_pt(s + 1, 8.0); u = (c2[0] - c[0], c2[1] - c[1]); n = math.hypot(*u); u = (u[0] / n, u[1] / n)
    t = rect(c, u, 20, 7)
    if PARK.contains(t): L.seat(t, 'terrace', 'River terrace'); added.append(s)
# footbridges: at the main avenue and at Calle Los Chopos's arrival
cands = sorted([river_s(g.centroid.coords[0]) for g in pas_park] + [river_s(h) for n_, k, w, ln, h in cross_lines])
want = [900, 1650]
for wnt in want:
    s = min(cands, key=lambda v: abs(v - wnt))
    a, b = river_pt(s, 22), river_pt(s, -22)
    L.bridge(LineString([a, b]), 4.0, 'the paths on the far bank (Carril Bici / Circunvalación)')
    L.entrance(b, 'bridge', 'far bank')
prom_u = unary_union(prom)
for g in [ext(ln, 0) for nm, kind, w, ln, hp in cross_lines] + [None] * 0:
    pass
passes = [ext(ln, 400) for nm, kind, w, ln, hp in cross_lines if ln.intersects(loopS)] + park_pass_lines
for ln in passes:
    a = ln.intersection(loopS.union(loopW)); b = ln.intersection(prom_u)
    if a.is_empty or b.is_empty: continue
    a = a if a.geom_type == 'Point' else list(a.geoms)[0]
    b = min([b] if b.geom_type == 'Point' else list(b.geoms), key=lambda q: q.distance(a))
    if a.distance(b) < 5 or a.distance(b) > 170: continue
    seg = LineString([(a.x, a.y), (b.x, b.y)]); L.street(ext(seg, 3), 'ped', 10, 'Passage to the park')
    e = seg.intersection(PARK.exterior); e = e if e.geom_type == 'Point' else (list(e.geoms)[0] if not e.is_empty else b)
    L.entrance((e.x, e.y), 'ped', 'the river park (promenade)')
# the café in the park's new west tip (owner: "with a small café"), a terrace beside it
_tp = PARK.intersection(TIPG).difference(RIVER.buffer(30)).difference(unary_union(run + cyc + prom).buffer(5))
_tp = max(polys(_tp), key=lambda q: q.area); _cc = _tp.representative_point()
cafe = rect((_cc.x, _cc.y), D_, 9, 15); L.d['cafes'] = [dict(poly=ring(cafe), name='Park café (1 floor)')]
L.open(rect((_cc.x + D_[0] * 11, _cc.y + D_[1] * 11), D_, 10, 18), 'terrace', 'Café terrace')
# park planting: groves away from the tracks
tracks = unary_union(run + cyc + prom).buffer(4)
L.trees(scatter_trees(PARK.buffer(-3).difference(tracks).difference(RIVER.buffer(9)), 28, (3.2, 5.0), seed=11, avoid=None, min_d=7))

# ------------------------------------------------------------------------------------------------ the school
sc = SCHOOL
# owner's green mark: the school building follows the strokes (north side, west side, a short base and a small wing on the yard)
plot = sc.buffer(-2, join_style=2)
sch = max(polys(LineString(SCHOOL_LINE).buffer(6.5, cap_style=2, join_style=2).intersection(plot)), key=lambda g: g.area)
L.building(sch, 'school', 'school', 2)
rest = max(polys(plot.difference(sch.buffer(3))), key=lambda g: g.area); c = rest.centroid
r = rest.minimum_rotated_rectangle; cs = list(r.exterior.coords); e = max(((cs[i], cs[i + 1]) for i in range(4)), key=lambda e: math.dist(*e))
u = ((e[1][0] - e[0][0]) / math.dist(*e), (e[1][1] - e[0][1]) / math.dist(*e))
court = rect((c.x, c.y), u, 28, 15)
if rest.contains(court): L.open(court, 'sport', 'School sport court')
L.open(rest.difference(court.buffer(2)) if rest.contains(court) else rest, 'schoolyard', 'Schoolyard')
L.trees([[round(p.x, 1), round(p.y, 1), 3.6] for p in [rest.exterior.interpolate(t, normalized=True) for t in (0.05, 0.3, 0.55, 0.8)]])

# ------------------------------------------------------------------------------------------------ street trees
for s in L.d['streets']:
    l = LineString(s['line']); w = s['width']
    if s['kind'] in ('main', 'local'):
        L.trees(line_trees(l, 11 if s['kind'] == 'local' else 9, w / 2 - 2, 3.2))
        L.trees(line_trees(l, 11 if s['kind'] == 'local' else 9, -(w / 2 - 2), 3.2))
    elif s['kind'] == 'shared': L.trees(line_trees(l, 14, w / 2 - 2, 2.8))
# last pass: no building on a street, none out of reach (more than 45 m from every street or path)
_corr = unary_union([LineString(x['line']).buffer(x['width'] / 2 + 1.0, cap_style=2) for x in L.d['streets']])
_ways = unary_union([LineString(x['line']) for x in L.d['streets']] + [LineString(x['line']) for x in L.d['park']['paths']])
_keep = []
for b_ in L.d['buildings']:
    g = Polygon(b_['poly'])
    if b_.get('z0'): _keep.append(b_); continue          # upper storeys over the passages
    if g.intersects(_corr):
        g = g.difference(_corr); ps = [q for q in polys(g) if q.area >= 120 and thick(q) >= 9]
        if not ps: continue
        g = max(ps, key=lambda q: q.area); b_['poly'] = ring(g)
    if g.distance(_ways) > 45: continue
    _keep.append(b_)
L.d['buildings'] = _keep
# keep trees off buildings
bu = unary_union([Polygon(b['poly']) for b in L.d['buildings']]).buffer(2)
L.d['trees'] = [t for t in L.d['trees'] if not bu.contains(Point(t[0], t[1]))][:3900]
_rg = lambda q: [[round(x, 1), round(y, 1)] for x, y in q.exterior.coords]
L.d['zones'] = {k: (_rg(v) if v.geom_type == 'Polygon' else [_rg(q) for q in polys(v)]) for k, v in ZONE.items()}   # a list of rings when in pieces

# ------------------------------------------------------------------------------------------------ the story the sheets draw
def area_of(k): return ZONE[k].area
B_ = [(b_, Polygon(b_['poly'])) for b_ in L.d['buildings']]
def gfa(z, flats=True):
    t = 0
    for b_, g in B_:
        if b_['zone'] != z: continue
        if b_.get('z0'): t += g.area * round((b_['z1'] - b_['z0']) / 3.0); continue
        t += g.area * ((b_['floors'] - 1) if b_['use'] == 'mixed' else b_['floors']) if flats else g.area
    return t
shops = sum(g.area for b_, g in B_ if b_['use'] == 'mixed' and not b_.get('z0')); fl_s, fl_r = gfa('strip'), gfa('res'); sch = sum(g.area * b_['floors'] for b_, g in B_ if b_['use'] == 'school')
dw = lambda v: v * 0.85 / 90.0
runm = sum(LineString(p_['line']).length for p_ in L.d['park']['paths'] if p_['kind'] == 'run'); cycm = sum(LineString(p_['line']).length for p_ in L.d['park']['paths'] if p_['kind'] == 'cycle')
gard = sum(Polygon(o['poly']).area for o in L.d['open'] if o['kind'] in ('garden', 'play'))
n100 = lambda v: '{:,}'.format(int(round(v / 100.0)) * 100); n10 = lambda v: '{:,}'.format(int(round(v / 10.0)) * 10)
km = lambda v: ('%.1f' % (v / 1000.0))
def pt_on(name):
    for x in L.d['streets']:
        if x.get('name', '').startswith(name): return LineString(x['line'])
main = pt_on('Main avenue'); chop = pt_on('Calle Los Chopos'); alam = pt_on('Calle Paseo de la Alameda'); marg = pt_on('Calle Las Margaritas')
seat0 = Polygon(L.d['park']['seats'][len(L.d['park']['seats']) // 2]['poly']).centroid
br = LineString(L.d['park']['bridges'][-1]['line']).centroid
runl = max([LineString(p_['line']) for p_ in L.d['park']['paths'] if p_['kind'] == 'run'], key=lambda l: l.length)
pk_b = min([g for b_, g in B_ if b_['zone'] == 'strip' and g.distance(PARK) < 30], key=lambda g: g.centroid.distance(Point(442000, 4109800))).centroid
rd_b = min([g for b_, g in B_ if b_['zone'] == 'strip' and g.distance(GABIA) < 40], key=lambda g: g.centroid.distance(Point(442150, 4110470))).centroid
res_c = [Polygon(o['poly']).centroid for o in L.d['open'] if o['kind'] == 'courtyard' and RES.contains(Polygon(o['poly']).centroid)]
res_c = min(res_c, key=lambda c: c.distance(Point(442150, 4110150)))
sch_c = SCHOOL.centroid
def P(p): return [round(p.x if hasattr(p, 'x') else p[0], 1), round(p.y if hasattr(p, 'y') else p[1], 1)]
def back(l, k): (x0, y0), (x1, y1) = l.coords[0], l.coords[1]; n = math.dist((x0, y0), (x1, y1)); return [x0 - (x1 - x0) / n * k, y0 - (y1 - y0) / n * k]
L.d['story'] = dict(
    title=['THE OPEN TRIANGLE', 'RIVER PARK · SHOPS AND HOMES · SCHOOL'],
    subtitle='Armilla air base, west corner · the owner\'s programme drawn as a layout · a proposal (studio, exercise 2.2)',
    ground_labels=[dict(text='RÍO DÍLAR', line=[river_pt(1300, -30), river_pt(1450, -30)], size=36, spacing=0.35, plan_size=40),
                   dict(text='CARRETERA DE GABIA', line=[[441640, 4110420], [441900, 4110478]], size=30, spacing=0.2, plan_size=34),
                   dict(text='LOS LLANOS', line=[[441700, 4110620], [441950, 4110676]], size=44, spacing=0.45, plan_size=48),
                   dict(text='VEGA — FIELDS', line=[[441900, 4109520], [442150, 4109400]], size=36, spacing=0.35, plan_size=40),
                   dict(text='LAS GABIAS', line=[[441050, 4110150], [441250, 4110150]], size=40, spacing=0.4, plan_size=44)],
    labels=[dict(anchor=P(sch_c), z=8, title='SCHOOL · 2 FLOORS', sub='plot %s m²' % n100(area_of('school')), lift=430),
            dict(anchor=P(Polygon(L.d['cafes'][0]['poly']).centroid), z=4, title='PARK CAFÉ', sub='the west tip, part of the park', lift=-520),
            dict(anchor=P(rd_b), z=20, title='SHOPS + FLATS · 5 FLOORS', sub='one building over the streets and passages', lift=520),
            dict(anchor=P(pk_b), z=17, title='SHOPS + FLATS · 4 FLOORS', sub='on the park, passages underneath', lift=-700),
            dict(anchor=P(res_c), z=14, title='APARTMENT BLOCKS · 3–5 FLOORS', sub='%s m²' % n100(area_of('res')), lift=560),
            dict(anchor=P(runl.interpolate(0.55, normalized=True)), z=0, title='RIVER PARK', sub='%s m² · run %s km · cycle %s km' % (n100(area_of('park')), km(runm), km(cycm)), lift=-560),
            dict(anchor=RB, z=0, title='ROUNDABOUT + ROAD ON THE WEST BANK', sub='moved from the park side (proposal)', lift=-760)],
    key=[('box', 'salmon', 'Shops + flats  %s m²' % n100(area_of('strip'))), ('box', 'beige', 'Homes  %s m²' % n100(area_of('res'))),
         ('box', (217, 223, 199), 'River park  %s m²' % n100(area_of('park'))), ('box', (220, 214, 190), 'School plot  %s m²' % n100(area_of('school')))],
    note='Coloured: the proposal · white: the town today and as the plan in force leaves it by 2040 (projection) · areas measured on the owner\'s zones',
    no_symbols=True,
    plan_title='PROGRAMME',
    plan_bullets=['The owner\'s four zones, drawn as a layout: a river park, blocks of shops with flats above, apartment courts, a school',
                  'Los Llanos\'s streets cross the road and run on to the river; main entrance at the Camino de Churriana roundabout'],
    plan_key=[('box', 'salmon', 'Shops, cafés, public rooms + flats'), ('box', 'beige', 'Apartment blocks'), ('box', (217, 223, 199), 'River park'),
              ('rim', None, 'Shop floor (ground)'), ('roof', 'roof', 'Flats (green roof)'), ('box', (176, 78, 76), 'School'),
              ('line', 'terra_d', 'Running track'), ('line', 'yellow', 'Cycle track'), ('box', (206, 140, 110), 'Terrace over the river')],
    plan_key_cols=3, plan_key_w=560,
    zone_labels=[dict(at=[442200, 4110150], lines=['APARTMENT BLOCKS', '%s m² · 3–5 floors' % n100(area_of('res'))], col='red', size=44),
                 dict(at=river_pt(380, 32), lines=['RIVER PARK', '%s m²' % n100(area_of('park'))], col='red', size=40)],
    table=dict(at=[40, 3150], colw=[300, 170, 330, 120, 210, 170], size=26, rh=48,
               rows=[['', 'Zone m²', 'Use', 'Floors', 'Floor area m²', 'Homes*'],
                     [('salmon', 'Blue band'), n100(area_of('strip')), 'shops, cafés + flats', '4–5', n100(shops + fl_s), '≈ ' + n10(dw(fl_s))],
                     [('beige', 'Triangle'), n100(area_of('res')), 'flats', '3–5', n100(fl_r), '≈ ' + n10(dw(fl_r))],
                     [((206, 210, 186), 'River park'), n100(area_of('park')), 'run %s km · cycle %s km' % (km(runm), km(cycm)), '', '', ''],
                     [((220, 214, 190), 'School'), n100(area_of('school')), 'school, yard, court', '2', n100(sch), '']],
               foot=['Shop floors: %s m² · public gardens in the triangle: %s m² · %d terraces · 2 footbridges' % (n100(shops), n100(gard), len(L.d['park']['seats'])),
                     '* Homes: an ESTIMATE (floor area of flats × 0.85 ÷ 90 m²); the triangle continues east of the frame']),
    credit='Proposal (studio, exercise 2.2) on the owner\'s zones · existing buildings: Catastro / OpenStreetMap contributors (ODbL) · white town incl. 2040 projection',
    avoid_px=[[60, 3150, 1900, 3508], [3300, 3300, 4961, 3508]],
)
L.save(OUT)
