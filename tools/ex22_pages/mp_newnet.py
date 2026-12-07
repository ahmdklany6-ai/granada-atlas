"""Exercise 2.2 · NEWNET=1: the masterplan of an alternative drawn on the OWNER'S OWN STREET NETWORK (his markups of
6 Dec 2026, owner_nets.py). Executed by alt_masterplan.py inside its own namespace (its helpers add, ground, scatter,
row, garden, civic_* and the alt_landuse.py geometry), so nothing is defined twice.

The owner's brief (6 Dec 2026): movement on foot between the buildings, like his purple lines, laid out with a reason;
buildings of different shapes, each with a reason; and along the north street with the shops ONE very long rectangular
building that links everything — cut where a street for cars crosses it, open underneath where a way on foot passes.

The design moves (lettered on the sheet, each with its reason): see MOVES below.
Everything here is a design hypothesis: footprints, floors, paths and trees are schematic. Not part of the site or tests.
"""
import sys
from shapely.prepared import prep
sys.path.insert(0, HERE)
from owner_nets import owner_net

# ================================================================ 1 · zones as on the programme base the owner drew on
NN_ORDER = ('square', 'civic', 'park', 'mixed', 'work', 'housing', 'agri')
if NOSPINE:                                                         # (Alt 4) the green link's land joins the zones on either side
    _sp = spine.intersection(dev)
    for _k in ('mixed', 'square', 'civic', 'work', 'housing', 'park'):
        if zone[_k].is_empty: continue
        _g = _sp.intersection(zone[_k].buffer(45, join_style=2)); zone[_k] = unary_union([zone[_k], _g]).buffer(0); _sp = _sp.difference(_g)
SPINE_W = Polygon() if NOSPINE else spine.intersection(dev).buffer(0)
_done = unary_union([river_park, buffer_zone, SPINE_W])
ZN = {}
for _k in NN_ORDER:                                                 # each zone grown 16 m over the old main roads (alt_landuse.py DRAWBASE)
    ZN[_k] = zone[_k].buffer(16, join_style=2, mitre_limit=3).intersection(dev).difference(_done).buffer(0) if not zone[_k].is_empty else Polygon()
    _done = unary_union([_done, ZN[_k]])
for _k in ('park', 'square'):                                       # as drawn: the park and the square keep their full outline
    if zone[_k].is_empty: continue
    _full = zone[_k].buffer(16, join_style=2, mitre_limit=3).intersection(dev).difference(SPINE_W).buffer(0)
    for _o in NN_ORDER:
        if _o != _k: ZN[_o] = ZN[_o].difference(_full).buffer(0)
    ZN[_k] = _full
for _k in ORDER: zone[_k] = ZN.get(_k, Polygon())
for _q in parts_(dev.difference(unary_union(list(ZN.values()) + [SPINE_W])).buffer(-0.05).buffer(0.05)):
    if _q.area > 5: give(_q)                                        # slivers join the zone they share most edge with
ZNL = {k: (Lc(v).buffer(0) if not v.is_empty else Polygon()) for k, v in ZN.items()}   # the zones in the local frame, valid
if os.environ.get('NN_DEBUG'): print('NEWNET zones valid', {k: (v.is_valid, v.geom_type, Lc(v).is_valid) for k, v in ZN.items() if not v.is_empty})

# ================================================================ 2 · the owner's network in the local frame (u along the north edge, v into the site)
_br = inside_offset(BND, BUF_W + 10)
BUFROAD = [tuple(float(t) for t in uv(c)) for c in (_br.coords if _br.geom_type == 'LineString' else max(_br.geoms, key=lambda l: l.length).coords)]
NET = owner_net(ALT, BUFROAD)
def nn_sm(pts, n=4): return LineString(smooth_open([(float(a), float(b)) for a, b in pts], n))
LP, DEV, RAILS = Lc(P), Lc(dev), Lc(rail_strip)
NN_CLIP = unary_union([LP.buffer(1.5), bx(-80, -14, 1760, 1)])          # inside the planning area, and up to the fence road
W_MAIN, W_SEC, C_MAIN, C_SEC, W_PED, W_GREEN = 22.0, 16.0, 9.0, 7.0, 12.0, 14.0
STREETS_L = []                                                      # (axis, corridor width, carriageway width, kind)
for _kind, _w, _cw in (('main', W_MAIN, C_MAIN), ('sec', W_SEC, C_SEC)):
    for _c in NET[_kind]:
        for _l in lines(nn_sm(_c).intersection(NN_CLIP)):
            if _l.length > 5: STREETS_L.append((_l, _w, _cw, _kind))
RB = [(Point(*map(float, q)), 26.0 if i == 0 else 21.0) for i, q in enumerate(NET['nodes'])]    # roundabouts: the first is the hub
CORR = unary_union([l.buffer(w / 2, cap_style=1, join_style=1) for l, w, cw, k in STREETS_L] + [p.buffer(r + 6) for p, r in RB]).intersection(NN_CLIP).buffer(0)
ISLANDS = unary_union([p.buffer(r * 0.5) for p, r in RB]) if RB else Polygon()
CARW = unary_union([l.buffer(cw / 2, cap_style=1, join_style=1) for l, w, cw, k in STREETS_L] + [p.buffer(r) for p, r in RB]).intersection(NN_CLIP).difference(ISLANDS).buffer(0)
SPINE_L = Lc(SPINE_W) if not SPINE_W.is_empty else Polygon()
PEDS = [q for c in NET.get('ped', []) for q in lines(nn_sm(c).intersection(NN_CLIP)) if q.length > 10]
GREENS = [q for c in NET['green'] for q in lines(nn_sm(c).intersection(NN_CLIP)) if q.length > 10 and not SPINE_L.buffer(6).contains(q)]
PED_C = unary_union([l.buffer(W_PED / 2, cap_style=1) for l in PEDS]) if PEDS else Polygon()
GREEN_C = unary_union([l.buffer(W_GREEN / 2, cap_style=1) for l in GREENS]).intersection(DEV) if GREENS else Polygon()

_geo = {k: zone.get(k, Polygon()) for k in KEY}; _geo['river'] = river_park; _geo['buffer'] = buffer_zone   # the land-use balance on the zones as drawn now
if not NOSPINE: _geo['park'] = unary_union([_geo['park'], SPINE_W])
rows = [(k, _geo[k].area) for k in ('housing', 'mixed', 'civic', 'square', 'work', 'agri', 'park', 'river', 'buffer') if not _geo[k].is_empty and _geo[k].area > 1]
_rest = tot - sum(g.area for g in _geo.values() if not g.is_empty)
if _rest > 1000: rows.append(('streets', _rest))                  # streets for cars and the train reserve are counted inside the zones
print('NEWNET land use:', ', '.join('%s %.3f' % (k, a / 1e6) for k, a in rows))
ALLR = unary_union([W(CORR), rail_strip]).buffer(0)                 # what the zones lose to streets for cars and the train reserve
plots = {k: [q for q in polys(zone[k].difference(ALLR).buffer(-0.6).buffer(0.6)) if q.area > 350] for k in ORDER}

def nn_station_pts():
    """the proposed stations of the owner's sketch: (world point, line, name)"""
    out = []
    for st in NET['stations']:
        if st[0] == 'b': ln = rail_branch; v_ = st[1]; pt = ln.interpolate(ln.project(Point(xy(1700 - v_ * 0.27, v_))))
        else: ln = rail_north; pt = ln.interpolate(ln.project(Point(xy(st[0], -8))))
        out.append((pt, ln, st[-1]))
    return out
STATIONS = nn_station_pts()

# ================================================================ 3 · the north band: promenade, the long shop building, its passages
V_PROM, V_BAR0, V_BAR1 = 13.0, 21.0, 43.0                         # rail reserve v 1–13 · promenade 13–21 · the building 21–43 (22 m deep)
BAND = bx(-300, V_BAR0, 2200, V_BAR1).intersection(DEV.buffer(-2.5))
BAR = [q for q in polys(BAND.difference(CORR.buffer(2.0))) if q.area > 400]     # cut where a street for cars crosses
GRID_U = sorted(round(float(uv((x, ENDS_XY[x]))[0])) for x in ENDS if x != SPINE)    # Churriana's streets on the fence road
NN_ENDS = [u for u in GRID_U if CORR.intersection(bx(u - 22, V_PROM, u + 22, V_BAR1 + 8)).is_empty and BAND.buffer(1).intersects(Point(u, 32))]
STAT_U = [float(uv(pt.coords[0])[0]) for pt, ln, nm in STATIONS if ln is rail_north]

# ================================================================ 4 · blocks between the streets for cars, split by car-free lanes on Churriana's grid
NOSPLIT = unary_union([ZNL['agri'], ZNL['square'], ZNL['park']])
CUT0 = unary_union([CORR, RAILS.buffer(0.5), bx(-300, -80, 2200, V_BAR1 + 3), SPINE_L.buffer(0.3), PED_C, GREEN_C])
BLOCKS = [q for q in polys(DEV.difference(CUT0).difference(NOSPLIT).buffer(0)) if q.area > 300]
LANES = []                                                          # (segment, corridor width, kind)
def nn_split(pieces, ln, w, kind, strict):
    out = []
    for pc in pieces:
        seg = ln.intersection(pc)
        if seg.is_empty or seg.length < 30: out.append(pc); continue
        parts = [p for p in polys(pc.difference(ln.buffer(w / 2, cap_style=2))) if p.area > 40]
        big = [p for p in parts if p.area > 400]
        if strict: ok = len(big) >= 2 and pc.area > 21000 and all(p.area > 5200 and not p.buffer(-18).is_empty for p in big)
        else: ok = len(big) >= 2 and all(p.area > 1500 and not p.buffer(-10).is_empty for p in big)
        if ok: out += parts; LANES.append((seg, w, kind))
        else: out.append(pc)
    return out
SUB = list(BLOCKS)
for _u in NN_ENDS: SUB = nn_split(SUB, LineString([(_u, -100), (_u, 2700)]), 12.0, 'ends', False)    # Churriana's streets carry on, on foot
for _v in CROSS[1:]: SUB = nn_split(SUB, LineString([(-500, _v), (2700, _v)]), 10.0, 'lane', True)   # the old cross streets, now lanes
for _u in GRID_U: SUB = nn_split(SUB, LineString([(_u, -100), (_u, 2700)]), 10.0, 'lane', True)
def nn_mrr(p):
    """angle (deg) of the long side of the minimum rotated rectangle, long side, short side"""
    r = p.minimum_rotated_rectangle; c = list(r.exterior.coords)
    e1 = (c[1][0] - c[0][0], c[1][1] - c[0][1]); e2 = (c[2][0] - c[1][0], c[2][1] - c[1][1]); l1, l2 = math.hypot(*e1), math.hypot(*e2)
    return (math.degrees(math.atan2(e1[1], e1[0])), l1, l2) if l1 >= l2 else (math.degrees(math.atan2(e2[1], e2[0])), l2, l1)
for _it in range(3):                                                # what is still too big: a lane across its middle
    _new = []
    for pc in SUB:
        if pc.area < 42000: _new.append(pc); continue
        a_, L1, L2 = nn_mrr(pc); c_ = pc.centroid; t_ = (math.cos(math.radians(a_)), math.sin(math.radians(a_)))
        ln = LineString([(c_.x - t_[1] * 900, c_.y + t_[0] * 900), (c_.x + t_[1] * 900, c_.y - t_[0] * 900)])
        _new += nn_split([pc], ln, 10.0, 'lane', False)
    SUB = _new
LANE_C = unary_union([s.buffer(w / 2, cap_style=2) for s, w, k in LANES]) if LANES else Polygon()

# ================================================================ 5 · the main walking routes (the owner's purple lines): hand-placed desire lines
NN_INTRO = {                                                        # the sheet's intro on the street sketch
    'municipalities': 'Alternative 1 drawn on our street sketch (6 Dec 2026): the five towns share a civic centre round a square, farthest from the runway; homes fill the middle; employment and the buffer face the base. One long building with shops runs along the train; car-free lanes and four main walks link the stations to the square, the parks and the river. Each building shape has its reason (letters on the map).',
    'residents': 'Alternative 2 drawn on our street sketch (6 Dec 2026): a central park on the green link is the heart of the quarter, with the square, the school, health and community centres beside it; homes of 4–5 floors fill the rest; workshops face the base. One long building with shops runs along the train; three main walks lead from the stations through the courtyards to the park and the square.',
    'farmers': 'Alternative 3 drawn on our street sketch (6 Dec 2026): south of the arc street the land returns to farming in long strips square to the farm streets — each family’s house and shed by the street, its field behind; to the north a farming quarter with the farm school, the market square and the agri-food hub by the train. One long building with shops runs along the train; three walks link the stations, the market, the school and the river.',
    'investors': 'Alternative 4 drawn on our street sketch (6 Dec 2026), without the green link: courtyard blocks of 6–7 floors, a double row of shops facing Churriana crossed by three pedestrian streets, a business park by the train; the school and the sports hall stand among the homes. Four main walks carry the pedestrian streets on to the plaza, the park and the river.',
}
A['mp_intro'] = NN_INTRO.get(ALT, A['mp_intro'])
NN_WALKS = {                                                        # (points u, v; title; why) — numbered on the map, reasons in the box
    'municipalities': [
        ([(150, 10), (150, 50), (172, 135), (212, 203), (243, 262), (272, 322), (318, 384), (372, 428)],
         'Las Gabias station → civic square', 'off the main street and away from the roundabout: one street to cross, about 5 minutes.'),
        ([(842, 196), (790, 222), (712, 262), (650, 318), (590, 375), (540, 410), (490, 432)],
         'Churriana station → civic square', 'down the green link, then diagonally across the public land: Churriana’s side of the shared centre.'),
        ([(1405, 884), (1330, 906), (1240, 905), (1150, 892), (1075, 872), (1010, 845), (952, 790), (908, 722), (880, 690)],
         'Employment station → parks → river park', 'from work, through the park to the green link; with the green path it is one car-free walk to the river.'),
        ([(1212, 1480), (1140, 1463), (1062, 1442), (985, 1422), (925, 1404)],
         'River park south station → the water', 'the south station serves the homes by the river; the walk leads straight to the river park.'),
    ],
    'residents': [
        ([(100, 10), (100, 50), (108, 120), (128, 205), (175, 290), (232, 362), (300, 448), (352, 530), (420, 600)],
         'Las Gabias station → central park', 'through the courtyards and between the point houses of the west homes to the park; two streets to cross.'),
        ([(1446, 752), (1380, 745), (1312, 712), (1268, 668), (1200, 665), (1132, 663), (1085, 610), (1040, 548), (1000, 505)],
         'Workshops station → neighbourhood square', 'from the train along the lane between the local facilities, then across the park to the square.'),
        ([(1205, 1470), (1132, 1420), (1066, 1340), (1012, 1250), (958, 1150), (918, 1050), (884, 975)],
         'River park south station → central park', 'the south homes’ way to the train and to the park, through their own courtyards.'),
    ],
    'farmers': [
        ([(150, 10), (150, 50), (188, 112), (230, 165), (258, 205)],
         'Las Gabias station → park and river', 'the green path carried up to the station: from the train to the river through the park.'),
        ([(1318, 322), (1232, 300), (1128, 286), (1010, 278), (900, 268), (845, 259), (814, 253)],
         'Market square → farm school', 'across the public land and the green link: the farmers’ daily round on foot, off the farm traffic.'),
        ([(1212, 1478), (1128, 1440), (1040, 1380), (960, 1310), (890, 1245)],
         'Farmland south station → fields → river', 'a field path from the train for pickers and visitors, to the green link and the river.'),
    ],
    'investors': [
        ([(309, 252), (314, 300), (322, 352), (338, 405), (368, 438)],
         'Shopping street → central plaza', 'the west pedestrian street carried on across the main street to the plaza and the health centre.'),
        ([(721, 300), (714, 380), (708, 470), (718, 590), (748, 720), (800, 840), (870, 960)],
         'Shopping street → park', 'the middle pedestrian street carried on south, through the courtyards and under the buildings, to the park.'),
        ([(1440, 834), (1350, 862), (1250, 898), (1150, 945), (1040, 1000), (950, 1030), (860, 1052), (780, 1098), (720, 1150)],
         'Business park south station → park → river', 'offices to the park at lunch, homes to the train; then on to the river park.'),
        ([(1210, 1488), (1140, 1500), (1080, 1518), (1015, 1548)],
         'South station → river park', 'the south homes’ way to the train and to the water.'),
    ],
}
WALKS = [nn_sm(c, 3) for c, t, why in NN_WALKS.get(ALT, [])]
WALK_INFO = [(t, why) for c, t, why in NN_WALKS.get(ALT, [])]
WALK_C = unary_union([w.buffer(4.0, cap_style=1) for w in WALKS]).intersection(DEV) if WALKS else Polygon()

# ---- green: what a courtyard may open to (parks, the green link, the river park, green paths)
GREEN_L = unary_union([ZNL['park'], SPINE_L, Lc(river_park).buffer(0), GREEN_C]).buffer(0)
RIVER_L = Lc(river_park)
MAIN_C = unary_union([l.buffer(w / 2 + 1, cap_style=1) for l, w, cw, k in STREETS_L if k == 'main'] + [p.buffer(r + 7) for p, r in RB]) if STREETS_L else Polygon()

# ================================================================ 6 · building shapes
def nn_grid(p, ang, cw, ch, gw, gh, sb=0.0, stagger=False):
    """rectangles cw × ch (gaps gw, gh) at angle ang that fit in p; the better of two phases"""
    c = p.centroid; q = affinity.rotate(p, -ang, origin=c); inner = q.buffer(-sb) if sb else q
    if inner.is_empty: return []
    pp = prep(inner); b = inner.bounds; best = []
    for ph in (0.0, 0.5):
        nu = int((b[2] - b[0] + gw) // (cw + gw)) + 1; nv = int((b[3] - b[1] + gh) // (ch + gh)) + 1; got = []
        ou = b[0] + ((b[2] - b[0]) - (nu * (cw + gw) - gw)) / 2 + ph * (cw + gw); ov = b[1] + ((b[3] - b[1]) - (nv * (ch + gh) - gh)) / 2 + ph * (ch + gh)
        for i in range(-1, nu + 1):
            for j in range(-1, nv + 1):
                sh = (cw + gw) / 2 if stagger and j % 2 else 0.0
                r = bx(ou + i * (cw + gw) + sh, ov + j * (ch + gh), ou + i * (cw + gw) + cw + sh, ov + j * (ch + gh) + ch)
                if pp.contains(r): got.append(r)
        if len(got) > len(best): best = got
    return [affinity.rotate(r, ang, origin=c) for r in best]
def nn_corners(ring, thr=32.0):
    c = list(ring.coords)[:-1]; n = len(c); out = []
    for i in range(n):
        a, b, d = c[i - 1], c[i], c[(i + 1) % n]
        t = abs((math.degrees(math.atan2(d[1] - b[1], d[0] - b[0]) - math.atan2(b[1] - a[1], b[0] - a[0])) + 180) % 360 - 180)
        if t > thr: out.append(b)
    return out
def nn_cut(ml, s, D, w):
    """a cut w m wide across the ring whose mid-line is ml, at arc length s"""
    L = ml.length; p = ml.interpolate(s % L); q = ml.interpolate((s + 1.0) % L)
    tx, ty = q.x - p.x, q.y - p.y; n = math.hypot(tx, ty) or 1.0; tx, ty = tx / n, ty / n; h = D / 2 + 3.5
    return Polygon([(p.x - tx * w / 2 - ty * h, p.y - ty * w / 2 + tx * h), (p.x + tx * w / 2 - ty * h, p.y + ty * w / 2 + tx * h),
                    (p.x + tx * w / 2 + ty * h, p.y + ty * w / 2 - tx * h), (p.x - tx * w / 2 + ty * h, p.y - ty * w / 2 - tx * h)])
def nn_clean(g, amin=150.0):
    """building pieces without sharp wedge tips (an opening of 4.5 m): a building is never thinner than 9 m"""
    out = []
    for q in polys(g.buffer(0)):
        q = q.buffer(-4.5, join_style=2, mitre_limit=2.0).buffer(4.5, join_style=2, mitre_limit=2.0).intersection(q)
        out += [p for p in polys(q) if p.area > amin and not p.buffer(-3.8).is_empty]
    return out
def nn_ring(sb, D, step, sbk=3.0, mode='court'):
    """a perimeter block round a garden. mode: court (closed, a few gaps), u (open to the green), lpair (cut at two opposite corners).
    Returns (pieces, garden core) or None when the plot is too small for a ring."""
    inner = sb.buffer(-sbk, join_style=2, mitre_limit=2.0).buffer(0)
    if inner.is_empty: return None
    inner = max(polys(inner), key=lambda q: q.area).simplify(0.8)
    core = inner.buffer(-D, join_style=2, mitre_limit=2.0)
    if core.is_empty or core.area < 500 or core.buffer(-6).is_empty: return None
    ring = inner.difference(core)
    mlp = polys(inner.buffer(-D / 2, join_style=2, mitre_limit=2.0))
    if not mlp: return None
    ml = max(mlp, key=lambda q: q.area).exterior; L = ml.length
    corners = nn_corners(ml.simplify(1.2)); cs = sorted(ml.project(Point(c)) for c in corners)
    cuts = []
    if mode in ('u', 'lpair'): ring = ring.difference(GREEN_L.buffer(sbk + D + 7))          # open to the green next to it
    if mode == 'lpair' and len(corners) >= 4:                       # two L blocks: cut at the corners nearest the NE and SW of the plot
        for c in (min(corners, key=lambda c: c[1] - c[0]), max(corners, key=lambda c: c[1] - c[0])): cuts.append(Point(c).buffer(D / 2 + 5.5, cap_style=3))
    b = inner.bounds; sp = ml.project(Point((b[0] + b[2]) / 2, b[3] + 60))               # the side facing the sun (+v: south-south-east)
    if all(abs(sp - s) > D + 6 for s in cs) and mode != 'lpair': cuts.append(nn_cut(ml, sp, D, 15.0))
    sides = list(zip(cs, cs[1:] + [cs[0] + L])) if len(cs) >= 2 else [(0.0, L)]
    for s0, s1 in sides:                                            # long sides: a break every `step` m (light, air, a way in)
        ln = s1 - s0
        if ln > step + 22:
            k = int(ln // step)
            for j in range(1, k + 1):
                s = s0 + j * ln / (k + 1)
                if all(min(abs(s - c), L - abs(s - c)) > D / 2 + 9 for c in cs) and abs(s - sp) > 25: cuts.append(nn_cut(ml, s, D, 9.0))
    return nn_clean(ring.difference(unary_union(cuts)) if cuts else ring), core
def nn_bar(sb, D, sbk=3.0, maxlen=64.0):
    """a bar along the long side of a narrow plot, on the side of the street for cars (a screen), broken into pieces"""
    inner = sb.buffer(-sbk, join_style=2, mitre_limit=2.0)
    if inner.is_empty: return []
    inner = max(polys(inner), key=lambda q: q.area); a_, L1, L2 = nn_mrr(inner); c = inner.centroid
    q = affinity.rotate(inner, -a_, origin=c); b = q.bounds
    top = affinity.rotate(Point((b[0] + b[2]) / 2, b[3]), a_, origin=c); bot = affinity.rotate(Point((b[0] + b[2]) / 2, b[1]), a_, origin=c)
    up = CORR.distance(top) <= CORR.distance(bot)
    # the longest run along the plot where the full depth D fits: a true rectangle, no wedge ends
    pq = prep(q); xs = np.arange(b[0] + 0.5, b[2] - 0.4, 1.5); ok = []
    for x_ in xs:
        y0_, y1_ = ((b[3] - D - 0.2, b[3] - 0.2) if up else (b[1] + 0.2, b[1] + D + 0.2))
        hit = False
        for sh in np.arange(0, max(0.1, (b[3] - b[1]) - D - 0.4), 1.5):          # the strip may sit lower where the plot edge is slanted
            yy0, yy1 = (y0_ - sh, y1_ - sh) if up else (y0_ + sh, y1_ + sh)
            if pq.contains(LineString([(x_, yy0), (x_, yy1)])): hit = (yy0, yy1); break
            if sh > 6: break
        ok.append(hit)
    runs, cur = [], []
    for x_, h_ in zip(xs, ok):
        if h_: cur.append((x_, h_))
        elif cur: runs.append(cur); cur = []
    if cur: runs.append(cur)
    if not runs: return []
    run = max(runs, key=len)
    if len(run) * 1.5 < 14: return []
    if up: yy1 = min(h_[1] for x_, h_ in run); yy0 = yy1 - D               # one rectangle that fits along the whole run
    else: yy0 = max(h_[0] for x_, h_ in run); yy1 = yy0 + D
    xa, xb = run[0][0], run[-1][0]
    st = bx(xa, yy0, xb, yy1).intersection(q)
    n = max(1, int(math.ceil((xb - xa) / maxlen))); cuts = []
    for j in range(1, n): x_ = xa + j * (xb - xa) / n; cuts.append(bx(x_ - 4.5, yy0 - 2, x_ + 4.5, yy1 + 2))
    if cuts: st = st.difference(unary_union(cuts))
    return [affinity.rotate(p, a_, origin=c) for p in nn_clean(st)]
def nn_points(sb, size=20.0, gap=13.0, sbk=4.0):
    inner = sb.buffer(-sbk)
    if inner.is_empty: return []
    a_, L1, L2 = nn_mrr(inner)
    return nn_grid(inner, a_, size, size, gap, gap, stagger=True)
def nn_rect(ql, w, h, sbk=4.0, prefer=None, grow=1.5):
    """an axis-aligned rectangle (local frame) of at least w × h inside ql, nearest `prefer`; grown while it fits (up to grow ×)"""
    inner = ql.buffer(-sbk)
    if inner.is_empty: return None
    pp = prep(inner); b = inner.bounds; best = None
    for u0 in np.arange(b[0], b[2] - w + 0.01, 4.0):
        for v0 in np.arange(b[1], b[3] - h + 0.01, 4.0):
            if pp.contains(bx(u0, v0, u0 + w, v0 + h)):
                d = Point(u0 + w / 2, v0 + h / 2).distance(prefer) if prefer is not None else 0.0
                if best is None or d < best[0]: best = (d, [u0, v0, u0 + w, v0 + h])
    if best is None: return None
    R = best[1]
    for _ in range(40):                                             # grow the rectangle side by side while it fits
        grown = False
        for i, dlt in ((0, -4), (2, 4), (1, -4), (3, 4)):
            R2 = list(R); R2[i] += dlt
            if (R2[2] - R2[0]) <= w * grow and (R2[3] - R2[1]) <= h * grow and pp.contains(bx(*R2)): R = R2; grown = True
        if not grown: break
    return tuple(R)

# ================================================================ 7 · moves, reasons and the places where they show on the map (letters)
MOVES = {
 'A': ('One long building along the train', 'shops face the train and Churriana, homes above; one continuous front links the stations and shelters the neighbourhood from the train and the fence road. Cut only where a street for cars crosses it.'),
 'B': ('Open passages under it', 'where Churriana’s streets, the green link and the ways on foot meet the building, its ground floor stays open: the walk carries on with no detour.'),
 'C': ('Main walking routes (blue dashes, numbered)', 'car-free, each from a station or the homes to a place people walk to; they cross the courtyards and pass under the buildings (B).'),
 'D': ('Car-free lanes on Churriana’s grid', 'cars keep to the sketched streets; Churriana’s old street lines become lanes, so every block can be crossed on foot about every 150 m.'),
 'E': ('Courtyards open to the green', 'U-shaped blocks: the closed sides face the streets, the open side lets the park and the sun into the shared garden.'),
 'F': ('Point houses by the river park', 'a porous edge: the river’s green, its breeze and its views reach into the neighbourhood, and more homes look onto the park.'),
 'G': ('L-shaped pairs in the quiet middle', 'two L blocks round one garden, open at two corners, so the gardens flow into the lanes.'),
 'H': ('Closed blocks on the busy streets', 'a full courtyard block where the traffic is: the street side takes the noise, the garden inside stays quiet.'),
 'I': ('Long halls parallel to the base', 'their long side faces the base and screens the homes from its noise; offices face the homes, yards face the base.'),
 'J': ('Farm strips along the farm streets', 'each family has a long strip square to the street: the house and shed at the street, its own field behind, like the strip plots of farming villages.'),
}
MOVE_AT = {}; MOVE_ALL = {}                                         # letter → (local point, weight): where it shows best; every place it could show
def nn_mark(letter, pt, wgt=0.0):
    p_ = (float(pt.x), float(pt.y)); MOVE_ALL.setdefault(letter, []).append((p_, wgt))
    if letter not in MOVE_AT or wgt > MOVE_AT[letter][1]: MOVE_AT[letter] = (p_, wgt)
PASSAGES = []                                                       # local polygons: open ground floor under a building
FAC = []                                                            # local plots of the public facilities
NN_ROLE = []                                                        # (local polygon, typology) for the diagrams and checks

# ================================================================ 8 · build (called by alt_masterplan.py after its civic functions are defined)
NN_PLOTS = {k: list(v) for k, v in plots.items()}
for _k in ('housing', 'mixed', 'work', 'civic', 'square'): plots[_k] = []      # the old loops of alt_masterplan.py leave these to us
def nn_floors_near(q, fl):
    c = q.centroid
    if any(c.distance(p) < 75 for p, r in RB) or any(abs(c.x - su) < 60 and c.y < 120 for su in STAT_U): return fl + 1   # mark the nodes
    return fl
def nn_passage(parts, corridor, minlen=16.0):
    """a way on foot through buildings: open underneath where the building stays long on both sides, else a gap"""
    out = []
    for q in parts:
        if not q.intersects(corridor) or q.intersection(corridor).area < 8: out.append(q); continue
        rest = [p for p in polys(q.difference(corridor)) if p.area > 30]
        if len(rest) >= 2 and all(p.area > minlen * 10 for p in rest): out.append(q); PASSAGES.append(q.intersection(corridor))
        else: out += [p for p in rest if p.area > 150 and not p.buffer(-3.8).is_empty]
    return out
def nn_build():
    global n_homes_fp, mixed_fp
    MFL = {'low': 3, 'mid': 5, 'high': 7}[A['house']]
    D_H = 14.0 if A['house'] == 'high' else 12.5
    FL = {'low': dict(court=2, u=2, lpair=2, bar=2, pt=2), 'mid': dict(court=5, u=5, lpair=4, bar=4, pt=4), 'high': dict(court=7, u=7, lpair=6, bar=6, pt=6)}[A['house']]
    # ---- A + B: the long building on the north edge, its passages, the promenade in front of it
    cross = [bx(u - 6, V_PROM - 1, u + 6, V_BAR1 + 4) for u in NN_ENDS]                 # Churriana's streets carry on, on foot
    cross += [bx(u - 9, V_PROM - 1, u + 9, V_BAR1 + 4) for u in STAT_U if CORR.intersection(bx(u - 12, V_PROM, u + 12, V_BAR1)).is_empty]   # station gates
    cross += [SPINE_L] + [l.buffer(W_PED / 2 - 1, cap_style=1) for l in PEDS] + [l.buffer(5.0, cap_style=1) for l in GREENS] + [w.buffer(4.0, cap_style=1) for w in WALKS]
    CROSS_C = unary_union([c for c in cross if not c.is_empty])
    for q in BAR:
        add([q], MFL, 'mixed', 'res'); mixed_fp += q.area * (MFL - 1)
        pa = q.intersection(CROSS_C)
        for p in polys(pa):
            if p.area > 20: PASSAGES.append(p); nn_mark('B', p.centroid, 1.0 / (1 + abs(p.centroid.x - 650)))
        NN_ROLE.append((q, 'bar'))
    big = max(BAR, key=lambda q: q.area)
    for q in BAR: nn_mark('A', q.centroid, q.area / big.area)
    NUMS.append((0.4, W(big.centroid).coords[0], 'One long building along the train: shops below, homes above'))
    prom = bx(-300, V_PROM, 2200, V_BAR0).intersection(DEV.buffer(-1)).difference(CORR)
    row(LineString([(-300, (V_PROM + V_BAR0) / 2), (2200, (V_PROM + V_BAR0) / 2)]), 11.0, 'street', 3.0, clip=prom, avoid=unary_union([CROSS_C.buffer(3), CORR.buffer(2)]), world=False)
    # ---- the zones, sub-block by sub-block
    road_side = {}
    for sb in SUB:
        for k in ('housing', 'mixed', 'work', 'civic'):
            z = ZNL[k]
            for q in polys(sb.intersection(z).buffer(-0.3).buffer(0.3)):
                if q.area > 250: road_side.setdefault(k, []).append(q)
    # ---- public facilities: each on the public plot that holds it, nearest the square
    fns = list(A.get('civic_fns', ['sports_ground', 'sports_hall', 'training', 'library', 'health', 'senior', 'youth']))
    sq_c = ZNL['square'].centroid if not ZN['square'].is_empty else Lc(core)
    wk_ = WALK_C.buffer(1.5) if not WALK_C.is_empty else None          # public buildings stand beside the walks, never on them
    free = [p for q in road_side.get('civic', []) for p in (polys(q.difference(wk_)) if wk_ else [q])]
    free = [q for q in sorted(free, key=lambda q: q.distance(sq_c)) if q.area > 600]
    used = []
    for fn_ in fns:
        nw, nh = NEED[fn_]; got = None
        mg = None
        for sbk_, merged in ((4.0, False), (1.5, False), (4.0, True), (1.5, True)):
            if merged and mg is None:                               # too big for one block: across a lane (the lane goes round it)
                mg = unary_union(free).buffer(6.5, join_style=2).buffer(-6.5, join_style=2)
                if wk_: mg = mg.difference(wk_)
                mg = sorted(polys(mg), key=lambda q: q.distance(sq_c))
            for q in (mg if merged else free):
                R = nn_rect(q, nw, nh, sbk_, prefer=sq_c)
                if R: got = (R, q); break
            if got: break
        hq = None
        if not got:                                                 # no public plot holds it: the nearest block of homes gives way to it
            for sbk_ in (4.0, 1.5):
                for q in sorted(road_side.get('housing', []), key=lambda q: q.distance(sq_c)):
                    qq = q.difference(wk_) if wk_ else q
                    for q2 in polys(qq):
                        R = nn_rect(q2, nw, nh, sbk_, prefer=sq_c)
                        if R: got = (R, q2); hq = q; break
                    if got: break
                if got: break
        if not got:
            print('NEWNET: no plot for', fn_, NEED[fn_], [(round(q.area), [round(t) for t in q.bounds]) for q in free][:8]); continue
        R, q = got; fq = bx(R[0] - 8, R[1] - 8, R[2] + 8, R[3] + 8).intersection(q).buffer(0)
        if os.environ.get('NN_DEBUG'): print('NEWNET place', fn_, [round(t) for t in R])
        globals()['civic_' + fn_](R, W(fq)); used.append(fq); FAC.append(fq)
        if hq is not None:
            print('NEWNET:', fn_, 'placed in a block of homes')
            road_side['housing'] = [x for x in road_side['housing'] if x is not hq] + [p for p in polys(hq.difference(fq.buffer(6))) if p.area > 1500]
            continue
        free = [p for x in free for p in polys(x.difference(fq.buffer(6))) if p.area > 400]
        free.sort(key=lambda q: q.distance(sq_c))
    if os.environ.get('NN_DEBUG'): print('NEWNET free after', [(round(q.area), [round(t) for t in q.bounds]) for q in free])
    big3 = sorted(free, key=lambda q: -q.area)[:3]
    for i, q in enumerate(free):
        if q.area < 900: nn_garden(q, []); continue
        civic_park(W(q), 100 + i, ('grove', 'meadow', 'orchard')[i % 3] if q.area > 9000 else 'grove'); civic_parks.append(W(q))
        if any(q is b_ for b_ in big3): NUMS.append((8.5, W(q.representative_point()).coords[0], 'Public land kept as park (reserve for public buildings)'))
    # ---- housing
    for q in sorted(road_side.get('housing', []), key=lambda q: (round(q.centroid.y / 140), q.centroid.x)):
        a_, L1, L2 = nn_mrr(q); near_river = q.distance(RIVER_L) < 50; near_green = q.distance(GREEN_L) < 16
        main_frac = q.exterior.intersection(MAIN_C.buffer(4)).length / max(1.0, q.exterior.length)
        res = None; kind = None
        if L2 < 2 * D_H + 26 or q.area < 3200:
            parts = nn_bar(q, D_H); kind = 'bar'
        elif near_river:
            parts = nn_points(q, 20.0, 13.0); kind = 'pt'
        else:
            mode = 'u' if near_green else 'court' if main_frac > 0.42 else 'lpair'
            res = nn_ring(q, D_H, {'court': 92.0, 'u': 74.0, 'lpair': 70.0}[mode], mode=mode)
            if res is None: parts = nn_bar(q, D_H); kind = 'bar'
            else: parts = res[0]; kind = mode
        parts = nn_passage(parts, WALK_C) if not WALK_C.is_empty else parts
        fl = nn_floors_near(q, FL[kind])
        built = add(parts, fl, 'housing'); n_homes_fp += sum(b.area for b in built) * fl
        NN_ROLE.append((q, kind))
        letter = {'pt': 'F', 'u': 'E', 'lpair': 'G', 'court': 'H'}.get(kind)
        if letter and built: nn_mark(letter, q.centroid, q.area / (1 + 0.004 * abs(q.centroid.x - 800) * q.area / 1e4))
        nn_garden(q, built)
    # ---- mixed use behind the long building (Alt 4: the second row of the shopping street)
    for q in road_side.get('mixed', []):
        a_, L1, L2 = nn_mrr(q)
        if L2 < 48 or q.area < 4000:                                 # the long building's gardens: sunny side, sheltered from the train
            nn_garden(q, [], play=q.area > 2500); NN_ROLE.append((q, 'garden')); continue
        res = nn_ring(q, 15.0, 80.0, mode='court')
        parts = res[0] if res else nn_bar(q, 15.0)
        parts = nn_passage(parts, WALK_C) if not WALK_C.is_empty else parts
        built = add(parts, MFL, 'mixed'); mixed_fp += sum(b.area for b in built) * (MFL - 1); NN_ROLE.append((q, 'mixed'))
        nn_garden(q, built)
    # ---- I: employment — halls with their long side parallel to the base, offices facing the homes
    bl = Lc(BND); bc = list(bl.coords); ba = math.degrees(math.atan2(bc[-1][1] - bc[0][1], bc[-1][0] - bc[0][0]))
    WB = sorted(road_side.get('work', []), key=lambda q: -q.area)
    names = list(A.get('work_names', []))
    for i, q in enumerate(sorted(road_side.get('work', []), key=lambda q: (round(q.centroid.y / 140), q.centroid.x))):
        inner = q.buffer(-5.0, join_style=2)
        if inner.is_empty or inner.area < 600: nn_garden(q, []); continue
        c = inner.centroid; r_ = affinity.rotate(inner, -ba, origin=c); b = r_.bounds
        far_lo = Point(*affinity.rotate(Point((b[0] + b[2]) / 2, b[1]), ba, origin=c).coords[0]).distance(bl) > Point(*affinity.rotate(Point((b[0] + b[2]) / 2, b[3]), ba, origin=c).coords[0]).distance(bl)
        off_strip = bx(b[0] - 1, b[1] - 1, b[2] + 1, b[1] + 15) if far_lo else bx(b[0] - 1, b[3] - 15, b[2] + 1, b[3] + 1)
        offices = nn_clean(affinity.rotate(r_.intersection(off_strip), ba, origin=c)) if (b[3] - b[1]) > 62 and (b[2] - b[0]) > 40 else []
        offices = [o for o in offices if nn_mrr(o)[2] >= 11.0 and o.area >= 0.85 * nn_mrr(o)[1] * nn_mrr(o)[2]]   # no wedges: offices only where the block's side is straight
        if offices:
            cuts = []
            for o in offices:
                oa, oL1, oL2 = nn_mrr(o)
                if oL1 > 80:
                    oc = o.centroid; ro = affinity.rotate(o, -oa, origin=oc); ob = ro.bounds; n = int(math.ceil(oL1 / 62))
                    cuts += [affinity.rotate(bx(ob[0] + j * oL1 / n - 5, ob[1] - 2, ob[0] + j * oL1 / n + 5, ob[3] + 2), oa, origin=oc) for j in range(1, n)]
            offices = nn_clean(unary_union(offices).difference(unary_union(cuts))) if cuts else offices
        rest = inner.difference(unary_union([o.buffer(16) for o in offices])) if offices else inner
        if not WALK_C.is_empty: rest = rest.difference(WALK_C.buffer(5.0))            # a walk passes between the halls
        halls = max((nn_grid(rest, ba, cw_, ch_, 10.0, 14.0, sb=1.0) for cw_, ch_ in ((76.0, 36.0), (60.0, 30.0), (46.0, 26.0), (34.0, 22.0))), key=lambda hs: sum(h_.area for h_ in hs))
        b1 = add(halls, 2, 'work', 'hall', h=9.0); b2 = add(offices, 3, 'work', 'office')
        ground(q.buffer(-1.5), YARD, 0)
        for e_ in polys(q.buffer(-3.2)): row(e_.exterior, 13.0, 'street', 2.8, avoid=unary_union([b.buffer(3.5) for b in b1 + b2]) if b1 + b2 else None, world=False)
        if b2: nn_garden(q, b1 + b2, trees=1 / 260, lawn_only_near=b2)
        if b1: nn_mark('I', q.centroid, q.area)
        NN_ROLE.append((q, 'work'))
        if q in WB[:len(names)] and (b1 or b2):
            bigb = max(b1 + b2, key=lambda b: b.area); NUMS.append((11 + WB.index(q) * 0.1, W(bigb.representative_point()).coords[0], names[WB.index(q)]))
    # ---- squares
    for i, q in enumerate(sorted([Lc(g) for g in polys(ZN['square'].difference(W(CORR)))], key=lambda g: -g.area)):
        if q.area > 400: nn_square(q, label=(i == 0))                # one number for a square cut by a street
    # ---- J: farmers — courtyard farmsteads among the fields (the owner's light-blue hatch)
    if OWNERZ and not FARMH.is_empty: nn_moshav() if os.environ.get('FARM_LAYOUT', 'strips') == 'strips' else nn_farmsteads()
    # ---- the walking routes: paved, through gardens and under buildings
    for w in WALKS:
        g_ = w.buffer(2.6, cap_style=1).intersection(DEV).difference(CARW)
        ground(g_, PATH, 0); nn_mark('C', w.interpolate(0.5, normalized=True), w.length)
    facu = unary_union(FAC).buffer(2.0) if FAC else Polygon()       # a lane stops at a school or a sports hall and goes round it
    for s, w, k in LANES:
        ground(s.buffer(2.5 if k == 'ends' else 2.0, cap_style=2).difference(CARW).difference(facu), PATH, 0)
        for off_ in ((-3.8, 3.8) if k == 'ends' else (3.4,)):
            try: row(s.parallel_offset(abs(off_), 'left' if off_ > 0 else 'right'), 10.0, 'street', 2.7, avoid=unary_union([CORR.buffer(3), facu]), world=False)
            except Exception: pass
        nn_mark('D', s.interpolate(0.5, normalized=True), s.length if k == 'ends' else s.length / 3)
    for l in GREENS:                                                # green paths: a strip of lawn and trees round a path
        st = l.buffer(W_GREEN / 2, cap_style=1).intersection(DEV).difference(CORR)
        ground(st, LAWN, 1.0); ground(l.buffer(1.8, cap_style=1).intersection(DEV).difference(CARW), PATH, 0)
        for side in ('left', 'right'):
            try: row(l.parallel_offset(4.6, side), 9.0, 'park', 2.9, clip=DEV, avoid=CORR.buffer(2), world=False)
            except Exception: pass
    for l in PEDS:                                                  # the owner's pedestrian streets: paved, two rows of trees
        ground(l.buffer(W_PED / 2, cap_style=1).intersection(DEV).difference(CARW), PLAZA, 0)
        for side in ('left', 'right'):
            try: row(l.parallel_offset(4.2, side), 9.0, 'blossom', 2.9, avoid=CORR.buffer(2), world=False)
            except Exception: pass

def nn_garden(q, built, play=False, trees=1 / 165, lawn_only_near=None):
    """the shared garden of a plot (local): lawn, trees, a play corner; paths and buildings kept free"""
    free = q.buffer(-1.6)
    if built: free = free.difference(unary_union([b.buffer(3.0) for b in built]))
    if lawn_only_near: free = free.intersection(unary_union([b.buffer(14) for b in lawn_only_near]))
    free = free.difference(WALK_C).difference(LANE_C)
    lawn = free.buffer(-3.0).buffer(2.2)
    if lawn.is_empty: return
    ground(lawn, COURTG, 1.0)
    scatter(lawn.buffer(-2.5), trees, 7.0, 'park', world=False)
    if (play or lawn.area > 2600) and not lawn.buffer(-9).is_empty:
        c = lawn.buffer(-9).representative_point(); ground(Point(c.x, c.y).buffer(6.5).intersection(lawn), SAND, 0)
def nn_square(q, label=True):
    ground(q, PLAZA, 0); b = q.bounds; qi = q.buffer(-2)
    for u in np.arange(b[0] + 8, b[2] - 2, 8.0): DETAIL.append((W(LineString([(u, b[1]), (u, b[3])]).intersection(qi)), (231, 208, 205), 1))
    for v in np.arange(b[1] + 8, b[3] - 2, 8.0): DETAIL.append((W(LineString([(b[0], v), (b[2], v)]).intersection(qi)), (231, 208, 205), 1))
    R = nn_rect(q, 54, 14, 10.0, prefer=Point(b[0], b[1]), grow=1.0)
    if R: wm = bx(*R); ground(wm, WATER, 0); DETAIL.append((W(wm).exterior, (140, 170, 186), 2))
    R2 = nn_rect(q.difference(bx(*R).buffer(10)) if R else q, 50, 50, 8.0, prefer=Point(b[2], b[3]), grow=1.3)
    if R2:
        for u in np.arange(R2[0] + 4, R2[2] - 2, 9.0):
            for v in np.arange(R2[1] + 4, R2[3] - 2, 9.0): TREES.append((*W(Point(u, v)).coords[0], 3.1, 'blossom'))
    R3 = nn_rect(q, 22, 12, 6.0, prefer=q.centroid, grow=1.0)
    if R3: add([bx(*R3)], 1, 'civic', 'civic', h=4.5)
    if label: NUMS.append((9, W(q.representative_point()).coords[0], A.get('square_name', 'Civic square')))
def nn_farmsteads():
    """J · courtyard farmsteads by the farm streets in the farmers' houses area: a U of house, barn and store round a yard"""
    fh = Lc(FARMH).buffer(-6); got = []
    for l, w, cw, k in STREETS_L:
        for side in ('left', 'right'):
            try: o = l.parallel_offset(w / 2 + 24, side)
            except Exception: continue
            for o_ in lines(o):
                for t in np.arange(30, o_.length - 20, 118.0):
                    p = o_.interpolate(float(t)); p2 = o_.interpolate(min(float(t) + 2, o_.length)); a_ = math.degrees(math.atan2(p2.y - p.y, p2.x - p.x))
                    nrm = l.interpolate(l.project(p)); away = (p.x - nrm.x, p.y - nrm.y); yv = (-math.sin(math.radians(a_)), math.cos(math.radians(a_)))
                    ang = a_ if yv[0] * away[0] + yv[1] * away[1] >= 0 else a_ + 180
                    U = unary_union([bx(-17, 12, 17, 22), bx(-17, -10, -9, 12), bx(9, -10, 17, 4)])          # house at the back, barn + store as wings
                    yard = bx(-9, -10, 9, 12); site = bx(-26, -16, 26, 30)
                    T_ = lambda g: affinity.translate(affinity.rotate(g, ang, origin=(0, 0)), p.x, p.y)
                    s_ = T_(site)
                    if fh.contains(s_) and not s_.intersects(WALK_C) and all(s_.distance(o2) > 30 for o2 in got) and not s_.intersects(CORR):
                        got.append(s_); add([T_(U)], 2, 'housing', 'res', h=6.5); n_homes_fp_add(T_(U).area * 2)
                        ground(T_(yard), SAND, 0); ground(s_.difference(T_(U).buffer(2)).difference(T_(yard)), COURTG, 1.0)
                        for dx in (-22, 22): TREES.append((*W(T_(Point(dx, 22))).coords[0], 4.2, 'park'))
                        nn_mark('J', s_.centroid, 1.0 / (1 + s_.centroid.distance(Point(900, 900))))
    if got:
        NN_PLOTS['agri'] = [p for p in (q.difference(W(unary_union(got)).buffer(2)) for q in NN_PLOTS['agri']) for p in polys(p) if p.area > 350]
        plots['agri'] = list(NN_PLOTS['agri'])
        NUMS.append((12.2, W(got[len(got) // 2].centroid).coords[0], 'Courtyard farmsteads among the fields'))
    print('NEWNET farmsteads', len(got))
def nn_moshav():
    """J · the farmers' land in long strips (owner, 7 Dec 2026, with a parcel plan of a farming village: "divide the farmers' land
    like this"): along each north-south farm street the land is cut into strips about SW m wide, square to the street; each strip
    has its house lot at the street — a family house and, on some, a shed — and its own field behind it, as deep as the land goes
    (up to the next street or field edge). Some fields carry a greenhouse. Plot sizes and buildings are SCHEMATIC."""
    SW, LOT, D = float(os.environ.get('STRIP_W', 32)), 42.0, 600.0
    farm = unary_union([Lc(q) for q in NN_PLOTS['agri']]).intersection(Lc(FARMH).buffer(40)).difference(CORR.buffer(2)).buffer(0)
    taken, got, k = Polygon(), [], 0
    def ns(l):                                                    # a street running roughly north-south in the world
        a_, b_ = W(Point(l.coords[0])), W(Point(l.coords[-1])); return abs(b_.y - a_.y) > 1.6 * abs(b_.x - a_.x)
    farm_st = sorted([(l, w) for l, w, cw, k_ in STREETS_L if ns(l) and l.intersection(farm.buffer(w / 2 + 8)).length > 120], key=lambda a: W(a[0]).centroid.x)
    # west to east: the houses stand on the inner farm streets (as the owner drew), the fields run east to the road along the base
    farm_st = farm_st[:-1] if len(farm_st) > 1 else farm_st      # (owner, 7 Dec) no houses on the road along the base: the fields run up to it
    TURN = 20.0                                                   # (owner, 7 Dec) no fan of strips where a street bends: past this turn
    bends = []                                                    # from the street's main direction the land stays field, no houses
    for l, w in farm_st:
        sg = list(zip(l.coords[:-1], l.coords[1:]))
        ln_ = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in sg]
        an_ = [math.atan2(b[1] - a[1], b[0] - a[0]) for a, b in sg]
        o_ = np.argsort(an_); cw_ = np.cumsum(np.array(ln_)[o_])  # the main direction: the length-weighted median of its pieces
        am = an_[o_[int(np.searchsorted(cw_, cw_[-1] / 2))]]
        t0x, t0y = math.cos(am), math.sin(am)
        bend = [LineString([l.interpolate(float(t)), l.interpolate(float(t + SW))]) for t in np.arange(0, l.length - SW, SW)]
        bend = [b_ for b_ in bend if abs(math.degrees(math.atan2((b_.coords[1][1] - b_.coords[0][1]) * t0x - (b_.coords[1][0] - b_.coords[0][0]) * t0y,
                                                                 (b_.coords[1][0] - b_.coords[0][0]) * t0x + (b_.coords[1][1] - b_.coords[0][1]) * t0y))) > TURN]
        if bend: bends.append((unary_union(bend), w, t0x, t0y, l))
        for side in (1, -1):
            for t in np.arange(0, l.length - SW, SW):
                p0, p1 = l.interpolate(float(t)), l.interpolate(float(t + SW))
                dx, dy = p1.x - p0.x, p1.y - p0.y; L_ = math.hypot(dx, dy) or 1
                if abs(math.degrees(math.atan2((dy * t0x - dx * t0y) / L_, (dx * t0x + dy * t0y) / L_))) > TURN: continue
                tx, ty = t0x, t0y; nx, ny = -ty * side, tx * side   # every strip square to the street's main direction: parallel, never a fan
                a0 = w / 2 + 1.0
                Q = lambda d, q_: (q_.x + nx * d, q_.y + ny * d)
                strip = Polygon([Q(a0, p0), Q(a0, p1), Q(a0 + D, p1), Q(a0 + D, p0)]).intersection(farm).difference(taken)
                strip = max(polys(strip), key=lambda g: g.area) if polys(strip) else Polygon()
                lot = Polygon([Q(a0, p0), Q(a0, p1), Q(a0 + LOT, p1), Q(a0 + LOT, p0)])
                if strip.is_empty or strip.intersection(lot).area < 0.8 * lot.area: continue
                taken = taken.union(strip); k += 1
                lot = strip.intersection(lot); field = strip.difference(lot.buffer(0.01))
                # the house lot: a house set back from the street, a shed behind it on every second lot, two trees in front
                c_ = Point((p0.x + p1.x) / 2, (p0.y + p1.y) / 2)
                ang = math.degrees(math.atan2(ty, tx))
                Hs = affinity.translate(affinity.rotate(bx(-6.5, 0, 6.5, 12), ang + (0 if side > 0 else 180), origin=(0, 0)), *Q(a0 + 8, c_))
                ground(lot.buffer(-0.6), COURTG, 1.0)
                if not Hs.intersects(WALK_C) and lot.contains(Hs):
                    add([Hs], 2, 'housing', 'res', h=6.5); n_homes_fp_add(Hs.area * 2); got.append(Hs)
                    if k % 2 == 0:
                        Sh = affinity.translate(affinity.rotate(bx(-5, 0, 5, 14), ang + (0 if side > 0 else 180), origin=(0, 0)), *Q(a0 + 25, c_))
                        if lot.contains(Sh) and not Sh.intersects(WALK_C): add([Sh], 1, 'work', 'hall', h=4.5)
                    for dd in (-0.32, 0.32): TREES.append((*W(Point(c_.x + tx * SW * dd + nx * (a0 + 3), c_.y + ty * SW * dd + ny * (a0 + 3))).coords[0], 3.4, 'park'))
                # the field: one crop along the strip, furrows along it; a greenhouse on every fourth field
                ground(field.buffer(-0.8), ALLOT_COLS[k % 5], 0.5)
                for o in np.arange(-SW / 2 + 4, SW / 2 - 3, 4.0):
                    fl_ = LineString([(c_.x + tx * o + nx * a0, c_.y + ty * o + ny * a0), (c_.x + tx * o + nx * (a0 + D), c_.y + ty * o + ny * (a0 + D))]).intersection(field.buffer(-2))
                    if not fl_.is_empty: DETAIL.append((W(fl_), (186, 182, 140), 1))
                if k % 4 == 1:
                    G = Polygon([Q(a0 + LOT + 10, Point(c_.x - tx * (SW / 2 - 5), c_.y - ty * (SW / 2 - 5))), Q(a0 + LOT + 10, Point(c_.x + tx * (SW / 2 - 5), c_.y + ty * (SW / 2 - 5))),
                                 Q(a0 + LOT + 70, Point(c_.x + tx * (SW / 2 - 5), c_.y + ty * (SW / 2 - 5))), Q(a0 + LOT + 70, Point(c_.x - tx * (SW / 2 - 5), c_.y - ty * (SW / 2 - 5)))])
                    if field.contains(G) and not G.intersects(WALK_C):
                        ground(G, (226, 232, 236), 0)
                        for o in np.arange(4, 60, 4.0):
                            rb = LineString([Q(a0 + LOT + 10 + o, Point(c_.x - tx * (SW / 2 - 5), c_.y - ty * (SW / 2 - 5))), Q(a0 + LOT + 10 + o, Point(c_.x + tx * (SW / 2 - 5), c_.y + ty * (SW / 2 - 5)))])
                            DETAIL.append((W(rb), (176, 186, 194), 1))
                        DETAIL.append((W(G.exterior), (150, 160, 168), 1))
                DETAIL.append((W(strip.exterior), (120, 112, 84), 2))                 # the parcel line
                DETAIL.append((W(LineString([Q(a0 + LOT, p0), Q(a0 + LOT, p1)]).intersection(strip)), (150, 140, 104), 1))   # lot | field
    # where a street bends: the land left there is cut in field strips parallel to the others (no houses; fields of the farms nearby)
    nb = 0
    for bz, w, t0x, t0y, l in bends:
        near = bz.buffer(w / 2 + 6)
        for pc in polys(farm.difference(taken.buffer(0.5))):
            if pc.area < 1500 or not pc.intersects(near): continue
            s_ = [x * t0x + y * t0y for x, y in pc.exterior.coords]; ref = l.coords[0][0] * t0x + l.coords[0][1] * t0y
            for a_ in np.arange(ref + SW * math.floor((min(s_) - ref) / SW), max(s_), SW):
                band = Polygon([(t0x * a_ - t0y * -5e3, t0y * a_ + t0x * -5e3), (t0x * (a_ + SW) - t0y * -5e3, t0y * (a_ + SW) + t0x * -5e3),
                                (t0x * (a_ + SW) - t0y * 5e3, t0y * (a_ + SW) + t0x * 5e3), (t0x * a_ - t0y * 5e3, t0y * a_ + t0x * 5e3)])
                for fd in polys(pc.intersection(band)):
                    if fd.area < 120: continue
                    nb += 1; taken = taken.union(fd)
                    ground(fd.buffer(-0.8), ALLOT_COLS[(k + nb) % 5], 0.5)
                    for o in np.arange(a_ + 4, a_ + SW - 3, 4.0):
                        fl_ = LineString([(t0x * o - t0y * -5e3, t0y * o + t0x * -5e3), (t0x * o - t0y * 5e3, t0y * o + t0x * 5e3)]).intersection(fd.buffer(-2))
                        if not fl_.is_empty: DETAIL.append((W(fl_), (186, 182, 140), 1))
                    DETAIL.append((W(fd.exterior), (120, 112, 84), 2))
    print('NEWNET bend fields', nb)
    if got:
        NN_PLOTS['agri'] = [p for p in (q.difference(W(taken).buffer(0.5)) for q in NN_PLOTS['agri']) for p in polys(p) if p.area > 350]
        plots['agri'] = list(NN_PLOTS['agri'])
        mid = got[len(got) // 2]
        NUMS.append((12.2, W(mid.centroid).coords[0], 'Farm strips: a house by the street, its field behind'))
        nn_mark('J', mid.centroid, 1.0)
    print('NEWNET farm strips', k, 'houses', len(got), 'streets', len(farm_st))
def n_homes_fp_add(a):
    global n_homes_fp
    n_homes_fp += a

# ================================================================ 9 · streets for cars, crossings, stations (alt_masterplan.py: in place of its street section)
ASPH = (205, 204, 203)                                              # carriageway a shade darker than the lanes and paths on foot
NN_ACCESS = Polygon()                                               # station access across the buffer: the buffer's fields keep clear of it
PLATFORMS = []                                                      # (world polygon, name, world point)
def nn_streets():
    global CAR, MEDIAN, SPG, NN_ACCESS
    SPG = SPINE_W; CAR = W(CARW); MEDIAN = W(ISLANDS)
    kerb = W(CARW).boundary.difference(W(NN_CLIP.boundary.buffer(1.0)))  # a kerb line: your streets for cars read at once
    DETAIL.append((kerb, (150, 150, 148), 1.0))
    devc = dev.buffer(-0.5)
    for i, (l, w, cw, k) in enumerate(STREETS_L):                    # street trees: two rows on the town streets, one on the added ones
        others = unary_union([l2.buffer(w2 / 2 + 3, cap_style=1) for j, (l2, w2, cw2, k2) in enumerate(STREETS_L) if j != i] + [p.buffer(r + 9) for p, r in RB])
        for side in (('left', 'right') if k == 'main' else ('left',)):
            try: o = l.parallel_offset(w / 2 - 2.6, side)
            except Exception: continue
            row(W(o), 11.0 if k == 'main' else 12.5, 'street', 3.2 if k == 'main' else 2.8, clip=devc, avoid=W(others.buffer(0)), phase=0 if side == 'left' else 5.5)
    for p, r in RB: scatter(W(p.buffer(r * 0.5 - 2)), 1 / 45, 5.0, 'park')
    # zebra crossings where a way on foot crosses a street for cars
    walk_lines = [s_ for s_, w_, k_ in LANES] + WALKS + GREENS + PEDS + [LineString([(u, V_PROM), (u, V_BAR1 + 3)]) for u in NN_ENDS] + ([] if NOSPINE else [Lc(spine_line)])
    nz = 0
    for l, w, cw, k in STREETS_L:
        for pl in walk_lines:
            x = l.intersection(pl)
            for p in [g for g in getattr(x, 'geoms', [x]) if g.geom_type == 'Point']:
                if any(p.distance(q) < r + 8 for q, r in RB): continue
                s_ = l.project(p); a = l.interpolate(max(0, s_ - 1)); b = l.interpolate(min(l.length, s_ + 1))
                tx, ty = b.x - a.x, b.y - a.y; n = math.hypot(tx, ty) or 1; tx, ty = tx / n, ty / n
                for o in np.arange(-cw / 2 + 0.7, cw / 2 - 0.3, 1.2):
                    cx, cy = p.x - ty * o, p.y + tx * o
                    DETAIL.append((W(LineString([(cx - tx * 2.0, cy - ty * 2.0), (cx + tx * 2.0, cy + ty * 2.0)])), (255, 255, 255), 1.4))
                nz += 1
    # stations (the owner's sketch, positions proposed): a platform beside the track; on the branch a path to the nearest street
    acc = []
    for pt, ln, nm in STATIONS:
        s_ = ln.project(pt); seg = LineString([ln.interpolate(max(0, s_ - 42)), ln.interpolate(min(ln.length, s_ + 42))])
        best = None
        for side in ('left', 'right'):
            o = seg.parallel_offset(5.2, side)
            if best is None or o.distance(dev) < best.distance(dev): best = o
        plat = best.buffer(1.8, cap_style=2); PLATFORMS.append((plat, nm, pt))
        if ln is rail_branch:
            c_ = Lc(plat.centroid); tgt = nearest_points(c_, CORR.boundary)[1] if not CORR.is_empty else c_
            path = LineString([(c_.x, c_.y), (tgt.x, tgt.y)])
            if path.length > 3: ground(path.buffer(2.6, cap_style=1), PATH, 0); acc.append(W(path.buffer(9, cap_style=1)))
    NN_ACCESS = unary_union(acc) if acc else Polygon()
    plots.update(NN_PLOTS)
    print('NEWNET: streets %d, roundabouts %d, lanes %d, walks %d, crossings %d, passages %d, buildings %d' % (len(STREETS_L), len(RB), len(LANES), len(WALKS), nz, len(PASSAGES), len(BLD)))

# ================================================================ 10 · drawing: passages, movement, stations, the design moves
MOVE_C, PASS_C = (79, 110, 128), (128, 132, 138)                     # studio deep blue: on foot (the owner's own convention: blue = on foot)
def nn_hatch(dr, g, col, w, step=2.6, T=None):
    T = T or tp
    for p in polys(g):
        x0, y0, x1, y1 = p.bounds; d = (x1 - x0) + (y1 - y0)
        for c in np.arange(-d, d, step):
            ln = LineString([(x0 + c, y0), (x0 + c + d, y0 + d)]).intersection(p)
            for l in lines(ln): dr.line([T(q) for q in l.coords], fill=col, width=w)
def nn_draw_passages(M, dr):
    for p in [q for g_ in PASSAGES for q in polys(g_)]:
        g = W(p); paint(M, g, (233, 233, 231)); nn_hatch(dr, g, PASS_C, max(1, px(2)), 2.4)
        dashed(dr, g.exterior, (60, 62, 66), max(1, px(2)), 3.0, 2.0)
def nn_movement_lines():
    out = [w for w in WALKS] + GREENS + PEDS
    if not NOSPINE: out.append(Lc(spine_line).intersection(LP.buffer(-2)))
    return [W(l) for l in out if not l.is_empty]
def nn_dashes(dr):
    """C · the main walking routes and the paths on foot: blue dashes, under the numbers and the names (annotate() draws them first)"""
    for l in nn_movement_lines():
        dashed(dr, l, (255, 255, 255), px(14), 10.0, 6.0); dashed(dr, l, MOVE_C, px(9), 10.0, 6.0)
def nn_free_labels(ZL):
    """each zone name moved (at most ~60 m) to where it covers the fewest numbers, stations and walks"""
    D2 = ImageDraw.Draw(Image.new('L', (1, 1)))
    hard = unary_union([Point(*tp(pt)).buffer(px(36)) for num, pt, name in NUMS] + [Point(*tp((pt.x, pt.y))).buffer(px(42)) for plat, nm, pt in PLATFORMS])
    soft = unary_union([LineString([tp(c) for c in q.coords]).buffer(px(9)) for l in nn_movement_lines() for q in lines(l)])
    out = []
    for uvp, text, size, ang in ZL:
        f_ = F(px(size), 'b'); tot = sum(D2.textlength(ch, font=f_) for ch in text) + px(5) * (len(text) - 1); hw, hh = tot / 2 + px(6), px(size) * 0.7
        def score(du, dv):
            x, y = tp(xy(uvp[0] + du, uvp[1] + dv)); b_ = affinity.rotate(bx(x - hw, y - hh, x + hw, y + hh), -ang, origin=(x, y))
            return 12 * b_.intersection(hard).area + b_.intersection(soft).area + px(30) ** 2 * math.hypot(du, dv) / 15
        du, dv = min(((du, dv) for du in range(-60, 61, 15) for dv in range(-30, 31, 10)), key=lambda d: score(*d))
        out.append(((uvp[0] + du, uvp[1] + dv), text, size, ang))
    return tuple(out)
def nn_annotate(M, ZLW=()):
    """ZLW: the zone names as (world point, text, size, angle), so the letters keep clear of them"""
    dr = ImageDraw.Draw(M)
    blocked = []                                                     # what the letters must not cover: names, numbers, stations
    D2 = ImageDraw.Draw(Image.new('L', (1, 1)))
    for wpt, text, size, ang in ZLW:
        f_ = F(px(size), 'b'); tot = sum(D2.textlength(ch, font=f_) for ch in text) + px(5) * (len(text) - 1)
        x, y = tp(wpt); hw, hh = tot / 2 + px(8), px(size) * 0.8
        blocked.append(affinity.rotate(bx(x - hw, y - hh, x + hw, y + hh), -ang, origin=(x, y)))
    for num, pt, name in NUMS: x, y = tp(pt); blocked.append(Point(x, y).buffer(px(34)))
    for u in NN_ENDS:                                                # D · Churriana's streets carry on: a small arrow into the site
        a0, a1 = tp(xy(u, -34)), tp(xy(u, -2)); dr.line([a0, a1], fill=MOVE_C, width=px(6))
        tx, ty = a1[0] - a0[0], a1[1] - a0[1]; n_ = math.hypot(tx, ty) or 1; tx, ty = tx / n_, ty / n_; hs = px(20)
        dr.polygon([(a1[0] + tx * hs * 0.7, a1[1] + ty * hs * 0.7), (a1[0] - tx * hs - ty * hs * 0.7, a1[1] - ty * hs + tx * hs * 0.7), (a1[0] - tx * hs + ty * hs * 0.7, a1[1] - ty * hs - tx * hs * 0.7)], fill=MOVE_C)
    for plat, nm, pt in PLATFORMS:                                   # stations: platform, S, name
        paint(M, plat, (255, 255, 255)); stroke(dr, plat.exterior, (153, 43, 42), px(4))
        x, y = tp((pt.x, pt.y)); r = px(30)
        dr.ellipse((x - r - px(5), y - r - px(5), x + r + px(5), y + r + px(5)), fill=(255, 255, 255)); dr.ellipse((x - r, y - r, x + r, y + r), fill=(153, 43, 42))
        dr.text((x, y - px(1)), 'S', font=F(px(34), 'B'), fill=(255, 255, 255), anchor='mm')
        dr.text((x + px(44), y - px(70)), nm, font=F(px(34), 'b'), fill=(153, 43, 42), stroke_width=px(6), stroke_fill=(255, 255, 255))
        blocked += [Point(x, y).buffer(r + px(6)), bx(x + px(38), y - px(76), x + px(50) + D2.textlength(nm, font=F(px(34), 'b')), y - px(26))]
    bl_ = unary_union([Lc(b['g']) for b in BLD if b['g'].intersects(dev.buffer(5))]) if BLD else Polygon()
    for i, w in enumerate(WALKS):                                    # each main walk: its number where it runs in the open
        cand = [w.interpolate(t_, normalized=True) for t_ in np.linspace(0.3, 0.7, 17)]
        p = max(cand, key=lambda q: min(bl_.distance(q) if not bl_.is_empty else 99, 14) - 0.02 * abs(w.project(q, normalized=True) - 0.45) * 100)
        x, y = tp(W(p).coords[0]); r = px(27)
        dr.ellipse((x - r - px(5), y - r - px(5), x + r + px(5), y + r + px(5)), fill=(255, 255, 255)); dr.ellipse((x - r, y - r, x + r, y + r), fill=MOVE_C)
        dr.text((x, y - px(1)), str(i + 1), font=F(px(32), 'B'), fill=(255, 255, 255), anchor='mm')
        blocked.append(Point(x, y).buffer(r + px(6)))
    order = [k for k in 'ABCDEFGHIJ' if k in MOVE_AT]
    for letter in order:                                             # the design moves, lettered as in the box
        if letter == 'C' and WALKS: continue                         # C: the numbered walks themselves
        cands = [tp(W(Point(*uvp)).coords[0]) for uvp, wgt in sorted(MOVE_ALL.get(letter, [MOVE_AT[letter]]), key=lambda c: -c[1])]
        x, y = next((c_ for c_ in cands if not any(Point(*c_).buffer(px(36)).intersects(b_) for b_ in blocked)), cands[0])   # the best place left clear
        r = px(30); blocked.append(Point(x, y).buffer(r + px(8)))
        dr.ellipse((x - r - px(4), y - r - px(4), x + r + px(4), y + r + px(4)), fill=(255, 255, 255)); dr.ellipse((x - r, y - r, x + r, y + r), fill=(153, 43, 42))
        dr.text((x, y - px(1)), letter, font=F(px(34), 'B'), fill=(255, 255, 255), anchor='mm')
    nn_moves_box(M, dr, order)
def nn_moves_box(M, dr, order):
    """the design moves and their reasons, in the empty farmland at the south-west corner of the map"""
    x0, y1 = px(46), MH - px(46); bw = px(2050); f_t, f_b = F(px(36), 'b'), F(px(31))
    D2 = ImageDraw.Draw(Image.new('L', (1, 1))); lines_ = []
    for k in order:
        t, why = MOVES[k]; lines_.append((k, t, wrap(D2, why, f_b, bw - px(150)), []))
        if k == 'C':
            for i, (wt, wy) in enumerate(WALK_INFO): lines_[-1][3].append((str(i + 1), wt, wrap(D2, wy, f_b, bw - px(220))))
    hh = px(110) + sum(px(54) + len(w) * px(42) + px(16) + sum(px(50) + len(s2) * px(42) + px(8) for n2, t2, s2 in sub) for k, t, w, sub in lines_)
    y0 = y1 - hh
    ov = Image.new('RGBA', M.size, (0, 0, 0, 0)); do = ImageDraw.Draw(ov)
    do.rectangle((x0, y0, x0 + bw, y1), fill=(255, 255, 255, 238), outline=(120, 120, 120, 255), width=px(3))
    M.paste(Image.alpha_composite(M.convert('RGBA'), ov).convert('RGB'))
    dr = ImageDraw.Draw(M)
    spaced(dr, (x0 + px(40), y0 + px(52)), 'DESIGN MOVES · WHY', F(px(36), 'B'), (153, 43, 42), gap=px(4), anchor='l')
    y = y0 + px(110)
    for k, t, wl, sub in lines_:
        r = px(24); cx, cy = x0 + px(40) + r, y + px(24)
        dr.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(153, 43, 42)); dr.text((cx, cy - px(1)), k, font=F(px(28), 'B'), fill=(255, 255, 255), anchor='mm')
        dr.text((x0 + px(110), y), t, font=f_t, fill=(38, 38, 38)); y += px(54)
        for s_ in wl: dr.text((x0 + px(110), y), s_, font=f_b, fill=(88, 88, 88)); y += px(42)
        for n2, t2, s2 in sub:                                       # the numbered walks: where to where, and why
            y += px(8); r2 = px(21); cx2, cy2 = x0 + px(110) + r2, y + px(22)
            dr.ellipse((cx2 - r2, cy2 - r2, cx2 + r2, cy2 + r2), fill=MOVE_C); dr.text((cx2, cy2 - px(1)), n2, font=F(px(26), 'B'), fill=(255, 255, 255), anchor='mm')
            dr.text((x0 + px(170), y), t2, font=f_t, fill=(38, 38, 38)); y += px(50)
            for s_ in s2: dr.text((x0 + px(170), y), s_, font=f_b, fill=(88, 88, 88)); y += px(42)
        y += px(16)

# ================================================================ 11 · the streets diagram on the new network
def nn_diag_streets(im, d, T, lw, fr, major, dots):
    stroke(d, major, (196, 196, 196), lw * 3, T)
    paint(im, P, (248, 247, 244), T)
    for s_, w_, k_ in LANES: stroke(d, W(s_), MOVE_C, lw * 2, T)
    for u in NN_ENDS: stroke(d, W(LineString([(u, V_PROM), (u, V_BAR1 + 3)])), MOVE_C, lw * 2, T)
    dots(d, rp_line, (83, 120, 28), lw * 2.4, 30); dots(d, buf_path, (83, 120, 28), lw * 2.4, 30)
    for l in GREENS: dots(d, W(l), (83, 120, 28), lw * 2.6, 26)
    for l in nn_movement_lines(): stroke(d, l, MOVE_C, lw * 5, T)
    for l, w, cw, k in STREETS_L: stroke(d, W(l), (20, 20, 20), lw * (7 if k == 'main' else 5), T)
    for p, r in RB:
        x, y = T(W(p).coords[0]); rr = (r + 4) * (im.width / DFRAME[2]); d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 255, 255), outline=(20, 20, 20), width=lw * 4)
    dots(d, rail_north.intersection(fr), NAVY, lw * 2.7, 44); dots(d, rail_branch.intersection(fr).difference(rail_north.buffer(30)), NAVY, lw * 2.7, 44)
    for pt, ln, nm in STATIONS:
        x, y = T((pt.x, pt.y)); r = lw * 9; d.ellipse((x - r, y - r, x + r, y + r), fill=(153, 43, 42), outline=(255, 255, 255), width=lw * 2)
    for u in NN_ENDS:                                                # Churriana's streets carry on, on foot
        a0, a1 = T(xy(u, -110)), T(xy(u, -8)); d.line([a0, a1], fill=MOVE_C, width=lw * 3)
        tx, ty = a1[0] - a0[0], a1[1] - a0[1]; n_ = math.hypot(tx, ty); tx, ty = tx / n_, ty / n_; hs = lw * 9
        d.polygon([(a1[0] + tx * hs * 0.6, a1[1] + ty * hs * 0.6), (a1[0] - tx * hs - ty * hs * 0.6, a1[1] - ty * hs + tx * hs * 0.6), (a1[0] - tx * hs + ty * hs * 0.6, a1[1] - ty * hs - tx * hs * 0.6)], fill=MOVE_C)
NN_CELL_STREETS = ('streets + connections', [('line', (20, 20, 20), 'streets for cars (our sketch)'), ('move', MOVE_C, 'main walking routes'),
                   ('thin', MOVE_C, 'car-free lanes'), ('arrow', MOVE_C, 'Churriana’s streets carry on, on foot'), ('dots', (83, 120, 28), 'green paths'),
                   ('bigdots', NAVY, 'train line'), ('stat', None, 'station (proposed)'), ('line', (196, 196, 196), 'main roads today')])

def nn_dump(path):
    import pickle
    pickle.dump(dict(ROLE=[(q.wkt, k) for q, k in NN_ROLE], LANES=[(l.wkt, w, k) for l, w, k in LANES], STREETS=[(l.wkt, w, k) for l, w, cw, k in STREETS_L],
                     SUB=[q.wkt for q in SUB], ZN={k: Lc(v).wkt for k, v in ZN.items()}, WALKS=[w.wkt for w in WALKS], BLD=[Lc(b['g']).wkt for b in BLD if b['g'].intersects(dev.buffer(5))],
                     PASS=[p.wkt for p in PASSAGES], RB=[(p.x, p.y, r) for p, r in RB], NUMS=[(n, tuple(map(float, uv(pt))), nm) for n, pt, nm in NUMS],
                     GREENS=[l.wkt for l in GREENS], PEDS=[l.wkt for l in PEDS], SPINE=SPINE_L.wkt, RIVER=RIVER_L.wkt, STAT=[(tuple(map(float, uv(pt.coords[0]))), nm) for pt, ln, nm in STATIONS]), open(path, 'wb'))
