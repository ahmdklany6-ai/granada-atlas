"""Exercise 2.2 · the west corner, ONE PLAN PER INTEREST GROUP (owner, 1 Dec 2026: "nice — but does it speak for the farmers, the
investors, the people, the municipality or the Ministry of Defence?"). The same site elements as west_design.py (the station plot, the
school plot, the empty plots of Los Llanos, the low homes near the stops, the base's north-west corner, the base's west edge, the farmland,
the fence), each group treating them its own way. This module makes the GEOMETRY; west_group_plan.py draws it and writes the group's
programme card from programmes.json (researched from the sources and checked).
build(D, G, group) -> dict(grounds, solids, lines, trees, people, posts, arrows, tags, keep) in EPSG:25830 metres:
  grounds  [(geom, kind)]  kinds: fields, fields_alt, orchard_ground, allot, lawn, grove, pitch, court, play, square, sand, buffer,
                           clear, road, track, zone (a hatched rule zone), vega (existing farmland, kept)
  solids   [dict(g, z0, z1, kind, shop, gable)]  kinds as axo.USE plus farm, villa, public, military
  lines    [(geom, kind)]  kinds: acequia, track, path, fence_inner, fence_old, limit
  trees    [(x, y, r, tone)] · people [(x, y)] · posts [(x, y, h, kind)] · arrows [(pts, label)] · tags [(xyz, title, sub, icon, side, dark)]
  keep     which of the neutral plan's pieces the group keeps as they are (e.g. the metro walk)
Shapes, sizes and positions are schematic (ours); the programme behind them is the group's, with its sources, on the sheet.
Not part of the site or of the tests."""
import math, random
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union
from shapely import affinity
import west_design as wd

GROUPS = ('farmers', 'residents', 'municipality', 'investor', 'defence')
polys = wd.polys
O = np.array([441481.0, 4110337.0]); E = np.array([0.968, 0.252]); S = np.array([0.252, -0.968])   # along the north fence, into the base
W_ = lambda te, ts: tuple(O + E * te + S * ts)


def lines_of(g):
    return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type in ('LineString', 'LinearRing') and not q.is_empty]


def strip(te0, te1, ts0, ts1): return Polygon([W_(te0, ts0), W_(te1, ts0), W_(te1, ts1), W_(te0, ts1)])


def rand_pts(g, n, seed, margin=2.0, spacing=0.0):
    rg = random.Random(seed); out = []; q = g.buffer(-margin)
    if q.is_empty: return out
    x0, y0, x1, y1 = q.bounds
    for _ in range(n * 40):
        if len(out) >= n: break
        p = Point(rg.uniform(x0, x1), rg.uniform(y0, y1))
        if q.contains(p) and all(math.hypot(p.x - a, p.y - b) >= spacing for a, b in out): out.append((p.x, p.y))
    return out


def grid_pts(g, step, ang, margin=2.0, jitter=0.0, seed=0):
    rg = random.Random(seed); q = g.buffer(-margin); out = []
    if q.is_empty: return out
    c = q.centroid; R = math.hypot(q.bounds[2] - q.bounds[0], q.bounds[3] - q.bounds[1])
    ux, uy = math.cos(ang), math.sin(ang); vx, vy = -uy, ux
    for i in np.arange(-R, R, step):
        for j in np.arange(-R, R, step):
            x, y = c.x + ux * i + vx * j + rg.uniform(-jitter, jitter), c.y + uy * i + vy * j + rg.uniform(-jitter, jitter)
            if q.contains(Point(x, y)): out.append((x, y))
    return out


def gable_house(c, ang, w=10.0, d=12.0):
    r = box(-w / 2, -d / 2, w / 2, d / 2); r = affinity.rotate(r, math.degrees(ang), origin=(0, 0)); return affinity.translate(r, c[0], c[1])


def villas_on(lots, D, seed=3):
    """one detached two-floor house a lot, set back from its street, as the neighbours' houses (Catastro: houses of 1–2 floors)"""
    streets = unary_union([g for g, s in D['streets'] if s.get('hw') not in ('footway', 'path', 'cycleway', 'steps')])
    out = []; rg = random.Random(seed)
    for p in lots:
        if p.area < 230: continue
        ang = wd.main_angle(p)
        q = p.buffer(-3.0, join_style=2)
        if q.is_empty: continue
        q = max(polys(q), key=lambda a: a.area)
        x0, y0, x1, y1 = affinity.rotate(q, -math.degrees(ang), origin=q.centroid).bounds
        L, Wd = x1 - x0, y1 - y0
        if L < 9 or Wd < 8: continue
        n = max(1, min(4, int(L // 24)))                                      # a long lot holds a few houses
        for k in range(n):
            cx_ = x0 + L * (k + 0.5) / n
            hw, hd = min(11.0, L / n - 4), min(12.0, Wd - 4)
            if hw < 7 or hd < 7: continue
            h = affinity.rotate(box(cx_ - hw / 2, (y0 + y1) / 2 - hd / 2, cx_ + hw / 2, (y0 + y1) / 2 + hd / 2), math.degrees(ang), origin=q.centroid)
            out.append(dict(g=h, z0=0.0, z1=6.0, kind='villa', gable=True, shop=False))
    return out


def pitch(c, ang, L, Wd):
    r = box(-L / 2, -Wd / 2, L / 2, Wd / 2); r = affinity.rotate(r, math.degrees(ang), origin=(0, 0)); return affinity.translate(r, c[0], c[1])


def build(D, G, group):
    base, Q, chop = D['base'], G['quarter'], D['chop']
    R = dict(grounds=[], solids=[], lines=[], trees=[], people=[], posts=[], arrows=[], tags=[], keep=set(), notes={})
    ang_e = math.atan2(E[1], E[0])
    streets_ns = [l for l in G['new_streets'][:len(G['axes_te'])]]
    fence = base.exterior.intersection(D['FR'])

    if group == 'farmers':
        # the corner back to the Vega: long fields between farm tracks on the lines of Los Llanos's streets, an acequia along them,
        # a farm hub (cooperative store, packing) on the Carretera de Gabia, an olive grove on the poorer south part
        cuts = [-30.0] + G['axes_te'] + [345.0]
        k = 0
        for a, b in zip(cuts, cuts[1:]):
            for t0 in np.arange(a + 3.0, b - 3.0, 26.0):
                f = strip(t0, min(b - 3.0, t0 + 24.0), 14, 262).intersection(Q).buffer(-0.8)
                for q in polys(f):
                    if q.area > 200: R['grounds'].append((q, 'fields' if k % 3 else 'fields_alt')); k += 1
        for te in G['axes_te']: R['lines'].append((LineString([W_(te, -12), W_(te, 262)]).intersection(Q.buffer(14)), 'track'))   # each track meets the road
        R['lines'].append((LineString([W_(-30, 10), W_(345, 10)]).intersection(Q), 'acequia'))
        for te in G['axes_te']: R['lines'].append((LineString([W_(te + 2.5, 10), W_(te + 2.5, 262)]).intersection(Q), 'acequia'))
        grove = strip(-30, 345, 170, 262).intersection(Q).difference(unary_union([l.buffer(3) for l in streets_ns]))
        R['grounds'].append((grove, 'orchard_ground'))
        R['trees'] += [(x, y, 1.9, 'olive') for x, y in grid_pts(grove, 7.0, ang_e, 2.5, 0.6, 2)]
        # NNSS Las Gabias (farm buildings): at most 0.5 % of the farm, 20 m from every edge, 2 floors / 7 m -> one shared shed of 470 m²
        shed_area = 0.005 * Q.area; L_ = 32.0; hub = [strip(160, 160 + L_, 24, 24 + shed_area / L_)]
        R['solids'] += [dict(g=h.intersection(Q), z0=0, z1=7.0, kind='farm', gable=True, shop=False) for h in hub]
        R['grounds'].append((strip(150, 202, 20, 46).intersection(Q).difference(unary_union(hub).buffer(1)), 'sand'))
        R['grounds'].append((strip(-30, 140, 14, 70).intersection(Q).buffer(-0.8), 'allot'))      # allotments along the road, next to the homes
        R['notes']['shed_m2'] = round(shed_area)
        # the station plot: rural land -> a market of demountable stalls (3 x 3 m) in two rows on a 6 m aisle, no building
        sq = G['station_sq']; R['grounds'].append((sq, 'square')); c = sq.centroid; ang = math.radians(-20)
        for row in (-4.5, 4.5):
            for k in range(-7, 8):
                st = affinity.rotate(box(c.x + k * 3.4 - 1.5, c.y + row - 1.5, c.x + k * 3.4 + 1.5, c.y + row + 1.5), -20, origin=(c.x, c.y))
                if sq.buffer(-1).contains(st): R['solids'].append(dict(g=st, z0=0, z1=2.6, kind='kiosk', gable=False, shop=False))
        R['people'] += rand_pts(sq, 18, 5)
        # the Vega that is there: kept and farmed (OSM farmland), the fence line as a farm track
        R['keep'] |= {'vega'}
        R['lines'].append((G['new_fence'], 'track'))
        R['trees'] += [(p.x, p.y, 1.8, 'green') for l in lines_of(G['new_fence']) for p in (l.interpolate(t) for t in np.arange(3, l.length, 5))]   # a hedgerow on the old fence line
        R['arrows'].append(([W_(160, 300), W_(160, 230), W_(160, 150)], 'THE VEGA COMES BACK'))
    if group == 'residents':
        # what the neighbours lack: a school, a park with sport, short safe walks to the metro; their homes' scale kept
        R['keep'] |= {'walk', 'station', 'school'}
        R['solids'] += villas_on(G['lots'], D)                               # the empty plots built as the street is: detached houses
        pk = Q.buffer(-1.0)
        R['grounds'].append((pk, 'lawn'))
        paths = unary_union([l.buffer(2.0) for l in streets_ns] + [LineString([W_(-30, 120), W_(345, 120)]).buffer(2.0)]).intersection(pk)
        loop = Point(W_(170, 140)).buffer(70).exterior.buffer(1.8).intersection(pk)
        R['grounds'].append((unary_union([paths, loop]), 'path'))
        R['lines'] += [(l.intersection(pk), 'path') for l in streets_ns] + [(LineString([W_(-30, 120), W_(345, 120)]).intersection(pk), 'path'),
                       (Point(W_(170, 140)).buffer(70).exterior.intersection(pk), 'path')]
        f1 = pitch(W_(258, 64), ang_e, 64, 42); b1 = pitch(W_(200, 52), ang_e, 28, 15); b2 = pitch(W_(200, 74), ang_e, 28, 15)
        R['grounds'] += [(f1.intersection(pk), 'pitch'), (b1, 'court'), (b2, 'court')]
        pl = Point(W_(70, 70)).buffer(14); R['grounds'].append((pl, 'play'))
        R['solids'].append(dict(g=pitch(W_(110, 40), ang_e, 14, 9), z0=0, z1=3.4, kind='kiosk', gable=False, shop=False))
        grove_pts = []
        for cc, n in ((W_(60, 190), 26), (W_(150, 220), 30), (W_(290, 180), 22), (W_(240, 120), 14), (W_(20, 120), 12)):
            grove_pts += rand_pts(Point(cc).buffer(30).intersection(pk), n, int(cc[0]) % 97, 2.0, 6.0)
        R['trees'] += [(x, y, random.Random(int(x)).uniform(2.4, 3.4), 'green') for x, y in grove_pts if not f1.buffer(3).contains(Point(x, y))]
        R['trees'] += [(x, y, 2.4, 'green') for l in streets_ns for x, y in [(p.x, p.y) for p in (l.interpolate(t) for t in np.arange(8, l.length, 12))]]
        R['people'] += rand_pts(pk, 40, 7) + rand_pts(f1, 12, 8)
        R['lines'].append((G['new_fence'], 'fence_old'))
        R['arrows'].append(([W_(-20, -60), W_(60, -40), W_(120, 30)], 'A PARK FOR LOS LLANOS'))
    if group == 'municipality':
        # the town's plan: finish the planned urban land as the ordinance says, public facilities, the metro link and the station square;
        # on the base corner (if released) a general system: park and facilities, homes only along the road
        R['keep'] |= {'walk', 'station', 'school', 'infill_as_zoned'}
        R['solids'] += villas_on(G['lots'], D)                               # NNSS 55.4 Residencial A: detached, 2 floors, 7 m, 0.40 m²/m²
        front = [b for b in G['corner_blocks'] if b['shop']]
        R['solids'] += [dict(g=b['g'], z0=0, z1=b['fl'] * 3.0 + 0.6, kind='home', gable=False, shop=True) for b in front]
        hall = strip(150, 205, 60, 92).intersection(Q); hc = strip(222, 262, 64, 88).intersection(Q)
        R['solids'] += [dict(g=hall, z0=0, z1=9.0, kind='public', gable=False, shop=False), dict(g=hc, z0=0, z1=7.6, kind='public', gable=False, shop=False)]
        pk = Q.difference(unary_union([b['g'] for b in front]).buffer(8)).difference(hall.buffer(6)).difference(hc.buffer(6)).difference(strip(-30, 345, -40, 14))
        R['grounds'].append((pk, 'lawn'))
        R['grounds'].append((G['corner_square'], 'square'))
        R['solids'].append(dict(g=G['market'], z0=0, z1=5.6, kind='canopy', gable=False, shop=False))
        R['grounds'].append((pitch(W_(300, 150), ang_e, 64, 42).intersection(Q), 'pitch'))
        pw = unary_union([LineString([W_(-30, 130), W_(345, 130)]), LineString([W_(120, 14), W_(120, 262)])]).intersection(pk)
        R['grounds'].append((pw.buffer(2.0), 'path')); R['lines'].append((pw, 'path'))
        R['trees'] += [(x, y, random.Random(int(y)).uniform(2.4, 3.3), 'green') for x, y in rand_pts(pk, 110, 11, 3.0, 7.0)]
        R['people'] += rand_pts(pk, 30, 9) + rand_pts(G['corner_square'], 18, 10)
        for l in G['new_streets']: R['lines'].append((l, 'street'))
    if group == 'investor':
        # build where it sells: the empty plots at the highest the ordinance allows, more at the stop (needs a plan change), floors on
        # low homes, the base corner as a new quarter if released, the west edge after it
        R['keep'] |= {'walk', 'add'}
        R['solids'] += [dict(g=b['g'], z0=0, z1=(b['fl'] + 1) * 3.0, kind='home', gable=False, shop=False) for b in G['infill']]
        sq = G['station_sq']; ins = sq.buffer(-4, join_style=2)
        if not ins.is_empty:
            ring = ins.difference(ins.buffer(-13, join_style=2))
            R['solids'] += [dict(g=q, z0=0, z1=5 * 3.0 + 0.6, kind='home', gable=False, shop=True) for q in polys(ring) if q.area > 80]
        site = G['school_plot']; ang = wd.main_angle(site)
        R['solids'] += [dict(g=q, z0=0, z1=12.0, kind='home', gable=False, shop=False) for q in wd.bars_in(site, ang, depth=12.0, gap=18.0, inset=5.0, maxlen=50.0, cut=8.0)]
        R['solids'] += [dict(g=b['g'], z0=0, z1=(b['fl'] + 1) * 3.0 + (0.6 if b['shop'] else 0), kind='home', gable=False, shop=b['shop']) for b in G['corner_blocks']]
        R['solids'] += [dict(g=b['g'], z0=0, z1=12.0, kind='ghost', gable=False, shop=False) for b in G['later']]
        for c in G.get('courts', []): R['grounds'].append((c, 'lawn'))
        for l in G['new_streets']: R['lines'].append((l, 'street'))
        R['arrows'].append(([(chop.x + 30, chop.y - 20), W_(40, -40), W_(120, 40)], 'VALUE NEAR THE METRO'))
    if group == 'defence':
        # the base stays and keeps its corner: a security band inside the fence, the corner open and empty, a green buffer outside
        clear = base.difference(base.buffer(-6)).intersection(D['FR'])
        road = base.buffer(-7).difference(base.buffer(-11)).intersection(D['FR'])
        R['grounds'] += [(clear, 'clear'), (road, 'road'), (Q.difference(base.buffer(-11)).buffer(-0.5), 'buffer')]
        inner = base.buffer(-6).exterior.intersection(D['FR'].buffer(-1))
        R['lines'].append((inner, 'fence_inner'))
        pat = base.buffer(-9).exterior.intersection(D['FR'].buffer(-1))
        for seg in lines_of(pat):
            for t in np.arange(20, seg.length, 60): p = seg.interpolate(t); R['posts'].append((p.x, p.y, 9.0, 'mast'))
        R['solids'].append(dict(g=strip(4, 14, 18, 26).intersection(base.buffer(-12)), z0=0, z1=3.2, kind='military', gable=False, shop=False))
        R['notes']['zone'] = 'near security zone: width from the research (Ley 8/1975, RD 689/1978) — drawn only if published for Armilla'
    return R


# ---------------------------------------------------------------- movement: a walking network, computed for each plan
CAR = ('primary', 'secondary', 'tertiary', 'trunk')
WALK_SPEED = 80.0                                          # m a minute


def movement(D, G, R, group):
    """the walking network: OSM streets and paths + the metro walk (where the group makes it) + the plan's own streets, paths and
    tracks, noded at every meeting. Returns the network distance from every node to the nearest metro stop, the crossings where a new
    way meets a main road, and the walking distance from each new building to the nearest stop."""
    import networkx as nx
    from scipy.spatial import cKDTree
    base_lines = [(g, 'car' if s.get('hw') in CAR else ('foot' if s.get('hw') in ('footway', 'path', 'cycleway', 'pedestrian', 'steps', 'track') else 'street')) for g, s in D['streets']]
    new = [(g, k) for g, k in R['lines'] if k in ('street', 'path', 'track') for g in lines_of(g) if g.length > 2]
    if 'walk' in R['keep']: new.append((G['walk'], 'path'))
    for g, k in R['grounds']:
        if k == 'path':
            for q in polys(g):
                sk = q.buffer(-0.3)
                if not sk.is_empty: pass
    newu = unary_union([g for g, _ in new]) if new else None
    allu = unary_union([g for g, _ in base_lines] + [g for g, _ in new])
    Gr = nx.Graph(); key = lambda p: (round(p[0], 1), round(p[1], 1))
    for l in lines_of(allu):
        cs = list(l.coords)
        for a, b in zip(cs, cs[1:]):
            if a != b: Gr.add_edge(key(a), key(b), w=math.dist(a, b))
    nodes = list(Gr.nodes); tree = cKDTree(np.array(nodes))
    def near(p):
        d_, i = tree.query([p[0], p[1]]); return nodes[i], d_
    stops = [D['chop'], D['term']]
    dist = {}
    for st in stops:
        n0, d0 = near((st.x, st.y))
        for n, v in nx.single_source_dijkstra_path_length(Gr, n0, weight='w').items():
            v += d0
            if v < dist.get(n, 1e18): dist[n] = v
    # crossings: where a new way meets a main road (zebra), and the three roundabouts of the metro walk
    car = unary_union([g for g, k in base_lines if k == 'car'])
    cross = []
    for g, k in new:
        x = g.intersection(car)
        for p in ([x] if x.geom_type == 'Point' else list(getattr(x, 'geoms', []))):
            if p.geom_type == 'Point' and all(math.dist((p.x, p.y), c) > 12 for c in cross): cross.append((p.x, p.y))
    if 'walk' in R['keep']:
        for c in G['crossings']:
            if all(math.dist(c, q) > 12 for q in cross): cross.append(tuple(c))
    # walking distance from each new building (its nearest network node + the straight bit to it)
    blds = [s for s in R['solids'] if s['kind'] in ('home', 'villa', 'public', 'school', 'farm', 'canopy', 'kiosk')]
    wd_ = []
    for s in blds:
        c = s['g'].centroid; n, d0 = near((c.x, c.y))
        if n in dist: wd_.append(dist[n] + d0)
    st = dict(n=len(wd_))
    if wd_:
        a = np.array(wd_); st.update(median_m=int(np.median(a)), max_m=int(a.max()), within_500_pct=int(round(100 * (a <= 500).mean())),
                                     median_min=int(math.ceil(np.median(a) / WALK_SPEED)), max_min=int(math.ceil(a.max() / WALK_SPEED)))
    return dict(graph=Gr, dist=dist, crossings=cross, stats=st, new=new)
