"""Exercise 2.2 · the west corner (owner's marks, 1 Dec 2026: the red rectangle over Las Gabias / Los Llanos and the orange shape over
the base's north-west corner and west edge): DATA and DESIGN GEOMETRY for west_plan.py, so the phase diagrams and the detailed 3D plan
draw exactly the same things. Everything is derived from what is there:
  metro     the Prolongación Sur's second stretch (Junta de Andalucía / AOPJA): three stops La Gloria, Los Chopos, Las Gabias; the track
            and the terminus from OSM (track under construction, end of way = Plaza Estación de Tranvías). The position of the Los
            Chopos stop is NOT published: it is placed where the track turns onto the Vial del Machuchón (the Junta: a substation "en el
            Vial del Machuchón, junto a Los Chopos"; the middle of the 2 km stretch), ±100 m. The Junta counts the people within 500 m
            of a stop: the same radius is used here.
  reach     the two ways from the corner (bus stop "Rotonda Carretera de Gabia") to the stops: through Parque Periurbano and over the
            Dílar bridge to Los Chopos; along Calle Progreso to the terminus. Existing parks, streets and cycle tracks (OSM).
  fill      Catastro parcels without any building (checked against the PNOA orthophoto, IGN): the serviced empty plots of Los Llanos
            (Las Gabias; OSM: 825 residents, INE 2025) get row houses of the neighbours' height.
  upward    existing low homes within 500 m of a stop may rise to the height their own street already has (the 80th percentile of the
            Catastro floors within 60 m, at most 4) — an option, ours; Las Gabias's ordinance was not read.
  school    the largest empty plot beside the park, west of the Dílar; the nearest school in the atlas's OSM facilities is 700-1,200 m away.
  corner    only if the base opens its north-west corner (open ground, no building in Catastro, OSM or the orthophoto): Los Llanos's
            streets go on across the Carretera de Gabia; blocks, a square with a market roof at the bus stop, a park along the fence.
  ceiling   RD 118/2019 surfaces minus the ground: 68-98 m here — it does not bind; heights follow the neighbours.
Shapes, sizes and programmes are ours (schematic). Not part of the site or of the tests."""
import os, sys, json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union, substring
from shapely.strtree import STRtree
from shapely import affinity
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _ex22

poly = _ex22.poly
WID = {'trunk': 16, 'primary': 14, 'secondary': 12, 'tertiary': 10, 'residential': 8, 'unclassified': 8, 'service': 5, 'living_street': 6,
       'pedestrian': 5, 'footway': 2.5, 'cycleway': 2.5, 'path': 2, 'steps': 2, 'track': 3}
WALK = 80.0                                                # metres a minute


def polys(g):
    return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and not q.is_empty]


def bars_in(site, ang, depth=11.0, gap=16.0, inset=4.0, maxlen=46.0, cut=6.0, min_area=70.0, one_row_under=34.0):
    """parallel bars (homes) along the direction ang (radians) inside a site: rows depth + gap apart, clipped to the site inset;
    a site shallower than one_row_under gets one row in its middle; long rows are cut every maxlen with a passage"""
    c = site.centroid; s0 = affinity.rotate(site, -math.degrees(ang), origin=c)
    inn = s0.buffer(-inset, join_style=2)
    if inn.is_empty: return []
    x0, y0, x1, y1 = inn.bounds; out = []
    if y1 - y0 < one_row_under: rows = [((y0 + y1) / 2 - min(depth, y1 - y0) / 2, min(depth, y1 - y0))]
    else:
        n = max(1, int((y1 - y0 + gap) // (depth + gap))); pitch = (y1 - y0 - depth) / max(1, n - 1) if n > 1 else 0
        rows = [(y0 + i * pitch, depth) for i in range(n)]
    for ry, dp in rows:
        x = x0
        while x < x1:
            L = min(maxlen, x1 - x)
            b = box(x, ry, x + L, ry + dp).intersection(inn)
            for q in polys(b):
                if q.area >= min_area and q.area > 0.55 * q.minimum_rotated_rectangle.area: out.append(affinity.rotate(q, math.degrees(ang), origin=c))
            x += L + cut
    return out


def main_angle(g):
    r = list(g.minimum_rotated_rectangle.exterior.coords); e = max(((r[i], r[i + 1]) for i in range(4)), key=lambda e: math.hypot(e[1][0] - e[0][0], e[1][1] - e[0][1]))
    return math.atan2(e[1][1] - e[0][1], e[1][0] - e[0][0])


def load(frame_json):
    F = json.load(open(frame_json)); D = {'F': F}
    FR = box(*F['frame']); D['FR'] = FR
    base = unary_union([poly(b) for b in F['base']]); D['base'] = base.intersection(FR)
    D['fence'] = base.exterior.intersection(FR.buffer(-1))
    track = unary_union([LineString(r[0]) for m in F['metro_ext'] if m['k'] == 'track' for r in m['r']]); D['track'] = track
    D['term'] = Point(440877.6, 4110286.7)                                  # OSM: end of the track under construction, Plaza Estación de Tranvías
    D['chop'] = track.interpolate(track.project(Point(441375, 4110695)))    # Los Chopos stop: approximate (see the docstring)
    D['gloria'] = Point(441809, 4111479)                                     # the interchange, north of the frame (OSM / project)
    D['stops'] = [('LOS CHOPOS', D['chop'], True), ('LAS GABIAS', D['term'], False)]
    D['corner'] = Point(441454, 4110342)                                     # OSM bus stop "Rotonda Carretera de Gabia"
    D['blds'] = [(g, b) for g, b in ((poly(r), b) for b in F['buildings'] for r in b['r']) if not g.is_empty and g.area > 4]
    D['streets'] = [(LineString(r[0]), s) for s in F['streets'] for r in s['r'] if len(r[0]) >= 2]
    D['water'] = [(LineString(r[0]), w) for w in F['water'] for r in w['r'] if len(r[0]) >= 2]
    D['river'] = unary_union([g for g, w in D['water'] if w.get('ww') == 'river'])
    D['parks'] = [(unary_union([poly(r) for r in p['r']]), p.get('nm')) for p in F['parks']]
    D['places'] = [(unary_union([poly(r) for r in p['r']]), p['kind'], p.get('nm')) for p in F['places']]
    D['landuse'] = [(unary_union([poly(r) for r in l['r']]), l.get('lu')) for l in F['landuse']]
    D['parcels'] = [p if p.is_valid else p.buffer(0) for p in (poly(r) for r in F['parcels'])]
    D['ceil'] = lambda x, y: _ex22.allowed_at(F, x, y)
    D['red'] = Polygon([(441003, 4110816), (441993, 4110838), (441933, 4109654), (441003, 4109744)])      # the owner's marks (traced from the sketch)
    D['orange'] = Polygon([(441206, 4110254), (441903, 4110501), (442390, 4109729), (441768, 4109339)])
    named = lambda nm: unary_union([g for g, s in D['streets'] if s.get('nm') == nm])
    D['gabia_rd'] = named('Carretera de Gabia'); D['progreso'] = unary_union([named('Calle Progreso'), named('Carretera de Gabia')])
    D['cycle'] = [(g, s.get('nm')) for g, s in D['streets'] if s.get('hw') == 'cycleway' and s.get('nm')]
    return D


def design(D):
    F, base, chop, term, corner = D['F'], D['base'], D['chop'], D['term'], D['corner']
    blds, parcels = D['blds'], D['parcels']; G = {}
    stops500 = unary_union([chop.buffer(500), term.buffer(500)]); G['stops500'] = stops500
    bt = STRtree([g for g, _ in blds]); built_u = unary_union([g for g, _ in blds])
    parks_u = unary_union([g for g, _ in D['parks']] + [g for g, k, _ in D['places'] if k in ('park', 'garden', 'pitch', 'playground')])
    roads = unary_union([g.buffer(WID.get(s.get('hw'), 6) / 2 + 0.5, cap_style=2) for g, s in D['streets'] if s.get('hw') not in ('footway', 'path', 'cycleway', 'steps')])
    # ---- A · reach: the metro walk (through Parque Periurbano, over the Dílar bridge of the Circunvalación) and Calle Progreso
    walk = LineString([(441462, 4110352), (441452, 4110420), (441441, 4110520), (441437, 4110640), (441426, 4110671), (441395, 4110687), (chop.x, chop.y)])
    G['walk'] = walk; G['walk_m'] = walk.length
    pg = D['progreso']; pl = [g for g in (pg.geoms if hasattr(pg, 'geoms') else [pg]) if g.bounds[2] < 441470]
    westline = LineString([(corner.x, corner.y), (441300, 4110315), (441166, 4110290), (441003, 4110268), (term.x, term.y)])     # along Calle Progreso (OSM), simplified
    G['progreso'] = westline; G['progreso_m'] = westline.length
    G['crossings'] = [(441454, 4110342), (441446, 4110668), (441372, 4110690)]            # the three roundabouts on the way
    # ---- A · places: the station square on the empty plot at the stop; a gate to the metro walk at the park's south tip
    sp = [p for p in parcels if p.contains(Point(441300, 4110650))]
    G['station_sq'] = (sp[0] if sp else Point(441310, 4110665).buffer(40)).buffer(-2)
    G['platform'] = substring(D['track'], D['track'].project(chop) + 6, D['track'].project(chop) + 46)
    G['gate'] = Polygon([(441408, 4110356), (441434, 4110356), (441436, 4110392), (441410, 4110392)])     # public land: the south tip of Parque Periurbano
    # ---- B · fill: Catastro parcels with no building; the serviced empty plots of Los Llanos within 600 m of the stop
    empty = []
    for p in parcels:
        if p.area < 250 or p.area > 30000: continue
        if sum(blds[i][0].intersection(p).area for i in bt.query(p)) > 12: continue
        if p.intersection(base).area > 0.3 * p.area or p.intersection(parks_u).area > 0.2 * p.area: continue
        mrr = p.minimum_rotated_rectangle; r = list(mrr.exterior.coords); a, b_ = math.dist(r[0], r[1]), math.dist(r[1], r[2])
        if p.area / mrr.area < 0.55 or max(a, b_) / max(1e-6, min(a, b_)) > 5.5: continue        # road and river strips
        if p.intersection(roads).area > 0.3 * p.area or p.distance(D['river']) < 6: continue
        empty.append(p)
    G['empty'] = empty
    LL = box(441470, 4110335, 442010, 4110900)                                  # Los Llanos (Las Gabias), east of the Dílar, north of the Carretera de Gabia
    lots = [p for p in empty if LL.contains(p.centroid) and p.distance(chop) <= 600]
    G['lots'] = lots; G['lots_ha'] = sum(p.area for p in lots) / 1e4
    clusters = polys(unary_union([p.buffer(0.6, join_style=2) for p in lots]).buffer(-0.6, join_style=2))
    homes_b = []
    for c in clusters:
        if c.area < 300: continue
        fl = 3 if c.distance(chop) < 330 else 2
        for q in bars_in(c, main_angle(c), depth=10.0, gap=14.0, inset=4.0, maxlen=40.0, cut=5.0): homes_b.append(dict(g=q, fl=fl, kind='home', phase='B', shop=False))
    G['infill'] = homes_b
    # ---- B · school: the largest empty plot beside the park, west of the Dílar
    wb = [p for p in empty if box(441285, 4110335, 441418, 4110612).contains(p.centroid)]
    site = unary_union([p.buffer(0.6, join_style=2) for p in wb]).buffer(-0.6, join_style=2)
    site = max(polys(site), key=lambda q: q.area) if not site.is_empty else Point(441350, 4110470).buffer(50)
    G['school_site'] = site
    plot = site.intersection(box(441295, 4110400, 441380, 4110620)); plot = max(polys(plot), key=lambda q: q.area) if not plot.is_empty else site   # its regular northern part
    G['school_plot'] = plot; ang = main_angle(plot)
    ux, uy = math.cos(ang), math.sin(ang)
    if uy < 0: ux, uy = -ux, -uy                                                        # u: along the plot, northwards; w: across, 90° to the left of u
    deg = math.degrees(math.atan2(uy, ux)); c0 = plot.centroid
    ins = plot.buffer(-5, join_style=2); ins = max(polys(ins), key=lambda q: q.area)
    x0, y0, x1, y1 = affinity.rotate(ins, -deg, origin=c0).bounds                        # the plot in its own axes (a along u, b across)
    def Rb(a0, a1, b0, b1):
        return affinity.rotate(box(x0 + (x1 - x0) * a0, y0 + (y1 - y0) * b0, x0 + (x1 - x0) * a1, y0 + (y1 - y0) * b1), deg, origin=c0).intersection(ins)
    west_hi = affinity.rotate(Point(x0 + (x1 - x0) / 2, y1), deg, origin=c0).x < affinity.rotate(Point(x0 + (x1 - x0) / 2, y0), deg, origin=c0).x   # is "high b" the west side?
    B_ = (lambda b: b) if west_hi else (lambda b: 1 - b)                                # b = 1: the west side (the houses); b = 0: the park side
    bb = lambda b0, b1: (min(B_(b0), B_(b1)), max(B_(b0), B_(b1)))
    LU, LV = x1 - x0, y1 - y0; d13, d22 = 13.0 / LV, 22.0 / LV
    main = Rb(0.22, 0.80, *bb(1.0 - d13 - 0.03, 0.97))                                   # the classroom bar along the street side
    wing1 = Rb(0.22, 0.22 + 14.0 / LU, *bb(0.97 - d13 - d22, 0.97 - d13)); wing2 = Rb(0.80 - 14.0 / LU, 0.80, *bb(0.97 - d13 - d22, 0.97 - d13))
    hall = Rb(0.44, 0.44 + 24.0 / LU, *bb(0.97 - d13 - 18.0 / LV, 0.97 - d13))            # the gym and dining hall, one high floor
    court = Rb(0.26, 0.26 + 28.0 / LU, *bb(0.08, 0.08 + 15.0 / LV)); play = Rb(0.56, 0.56 + 24.0 / LU, *bb(0.08, 0.08 + 16.0 / LV))
    G['school'] = [dict(g=main, fl=2, h=7.6, kind='school', phase='B'), dict(g=wing1, fl=2, h=7.6, kind='school', phase='B'), dict(g=wing2, fl=2, h=7.6, kind='school', phase='B'),
                   dict(g=hall, fl=1, h=6.4, kind='school_hall', phase='B')]
    G['school'] = [s_ for s_ in G['school'] if not s_['g'].is_empty and s_['g'].area > 40]
    G['school_court'] = court; G['school_play'] = play
    G['school_yard'] = Rb(0.0, 1.0, *bb(0.0, 0.97 - d13 - 0.02))
    # ---- B · upward: low homes within 500 m of a stop rise to the height their street already has
    lv = np.array([b.get('lv') or 1 for _, b in blds]); cen = [g.centroid for g, _ in blds]; add = []
    for i, (g, b) in enumerate(blds):
        if b.get('b') not in ('house', 'apartments') or (b.get('lv') or 1) > 2 or g.area < 70 or b.get('hu'): continue
        if min(g.distance(chop), g.distance(term)) > 500: continue
        nb = [j for j in bt.query(g.buffer(60)) if blds[j][1].get('b') in ('house', 'apartments') and blds[j][0].area >= 50]
        if len(nb) < 4: continue
        target = min(4, int(round(float(np.percentile(lv[nb], 80)))))
        if target - (b.get('lv') or 1) >= 1: add.append(dict(g=g, lv=b.get('lv') or 1, add=target - (b.get('lv') or 1), kind='add', phase='B'))
    G['add'] = add; G['add_m2'] = sum(a['g'].area * a['add'] for a in add)
    # ---- C · the corner of the base (only if it opens): Los Llanos's streets go on across the Carretera de Gabia
    O = np.array([441481.0, 4110337.0]); e = np.array([0.968, 0.252]); s = np.array([0.252, -0.968])      # along the north fence (ENE) and into the base (SSE)
    W_ = lambda te, ts: tuple(O + e * te + s * ts)
    Q = Polygon([W_(-30, -40), W_(345, -40), W_(345, 262), W_(-30, 262)]).intersection(base).buffer(-0.5)
    Q = max(polys(Q), key=lambda q: q.area); G['quarter'] = Q
    axes = []
    for g, st in D['streets']:
        if st.get('hw') not in ('residential', 'unclassified', 'tertiary', 'living_street') or st.get('nm') == 'Carretera de Gabia': continue
        cs = list(g.coords)
        for a, b_ in ((cs[-2], cs[-1]), (cs[1], cs[0])):
            te, ts = np.dot(np.array(b_) - O, e), np.dot(np.array(b_) - O, s)
            dv = np.array(b_) - np.array(a); n_ = np.linalg.norm(dv)
            if 40 < te < 330 and -34 < ts < -2 and n_ > 1 and np.dot(dv / n_, s) > 0.7 and all(abs(te - t0) > 45 for t0 in axes): axes.append(float(te))
    axes = sorted(axes) or [95.0, 205.0]; G['axes_te'] = axes
    st_ns = [LineString([W_(te, -12), W_(te, 262)]) for te in axes]
    st_ew = [LineString([W_(-30, ts), W_(345, ts)]) for ts in (98.0, 190.0)]
    G['new_streets'] = [l.intersection(Q) for l in st_ns + st_ew]
    street_u = unary_union([l.buffer(5.5, cap_style=2) for l in st_ns + st_ew])
    westf = base.exterior.intersection(box(441470, 4109980, 441760, 4110330))             # the west / south-west fence of the corner
    park = Q.intersection(westf.buffer(46)).difference(Q.intersection(LineString([W_(-30, 0), W_(345, 0)]).buffer(34)).intersection(box(441560, 4110300, 442000, 4110500)))
    square = Polygon([W_(4, 10), W_(74, 10), W_(74, 66), W_(4, 66)]).intersection(Q)
    park = park.difference(square.buffer(3)); G['corner_park'] = park; G['corner_square'] = square
    G['market'] = Polygon([W_(22, 26), W_(58, 26), W_(58, 42), W_(22, 42)]).intersection(square)
    G['kiosk'] = Polygon([W_(12, 50), W_(19, 50), W_(19, 56), W_(12, 56)]).intersection(square)
    front = Q.intersection(LineString([W_(-30, 0), W_(345, 0)]).buffer(11))                # pavement and trees on the Carretera de Gabia
    blocks = polys(Q.difference(street_u).difference(park.buffer(4)).difference(square.buffer(6)).difference(front).buffer(-1.5, join_style=2))
    cb = []
    for bl in blocks:
        if bl.area < 900: continue
        ins = bl.buffer(-2, join_style=2)
        if ins.is_empty: continue
        ts_c = np.dot(np.array(bl.centroid.coords[0]) - O, s); te_c = np.dot(np.array(bl.centroid.coords[0]) - O, e)
        fl = 4 if ts_c < 98 else 3                                                        # four floors on the Carretera de Gabia, as Las Gabias's blocks; three behind
        ring = ins.difference(ins.buffer(-11.5, join_style=2))                             # a perimeter block 11.5 m deep around a court
        ang = math.atan2(e[1], e[0])
        r0 = affinity.rotate(ring, -math.degrees(ang), origin=bl.centroid); x0, y0, x1, y1 = r0.bounds
        cuts = unary_union([box(x0 + (x1 - x0) * f - 3.5, y0 - 5, x0 + (x1 - x0) * f + 3.5, y1 + 5) for f in (0.5,)] + [box(x0 - 5, y0 + (y1 - y0) * 0.5 - 3.5, x1 + 5, y0 + (y1 - y0) * 0.5 + 3.5)])
        for q in polys(affinity.rotate(r0.difference(cuts), math.degrees(ang), origin=bl.centroid)):
            if q.area < 120: continue
            shop = ts_c < 98 and q.distance(LineString([W_(-30, 12), W_(345, 12)])) < 6    # shops under the homes that face the Carretera de Gabia and the square
            cb.append(dict(g=q, fl=fl, kind='home', phase='C', shop=bool(shop)))
        court = ins.buffer(-13.5, join_style=2)
        if not court.is_empty: G.setdefault('courts', []).append(court)
    G['corner_blocks'] = cb; G['corner_front'] = front
    # the later phase along the west edge (ghost): the base's strip inside the owner's orange mark
    Q2 = D['orange'].intersection(base).difference(Q.buffer(12)).intersection(base.exterior.buffer(230)).buffer(-8)
    G['later'] = [dict(g=q, fl=3, kind='ghost', phase='C+') for qq in polys(Q2) for q in bars_in(qq, math.radians(-42), depth=12.0, gap=42.0, inset=20.0, maxlen=60.0, cut=24.0, min_area=300.0)]
    G['later_area'] = Q2
    G['new_fence'] = Q.exterior.difference(base.exterior.buffer(3)).intersection(D['FR'])
    # ---- trees: street trees on the new streets, the square, the school yard, the walk; park groves
    def along(line, step, off, start=6.0):
        out = []
        for seg in (line.geoms if hasattr(line, 'geoms') else [line]):
            if seg.is_empty or seg.length < step: continue
            for t in np.arange(start, seg.length - 2, step):
                p, q = seg.interpolate(t), seg.interpolate(min(seg.length, t + 1)); dx, dy = q.x - p.x, q.y - p.y; n_ = math.hypot(dx, dy) or 1
                for sg in ((1, -1) if off else (0,)): out.append((p.x - dy / n_ * off * sg, p.y + dx / n_ * off * sg))
        return out
    T = {}
    T['corner'] = [(x, y, 2.6) for l in G['new_streets'] for x, y in along(l, 11.0, 4.2)] + [(x, y, 2.8) for x, y in along(LineString([W_(-20, 5), W_(340, 5)]).intersection(Q), 10.0, 0)]
    rngp = np.random.default_rng(4); tp = []
    for q in polys(park):
        x0, y0, x1, y1 = q.bounds
        for _ in range(int(q.area / 55)):
            p = Point(rngp.uniform(x0, x1), rngp.uniform(y0, y1))
            if q.buffer(-4).contains(p) and all(math.hypot(p.x - a, p.y - b_) > 6.5 for a, b_, _ in tp): tp.append((p.x, p.y, float(rngp.uniform(2.6, 3.6))))
    T['corner'] += tp
    T['corner'] += [(x, y, 2.4) for x, y in [W_(10 + i * 9, 18) for i in range(7)] + [W_(10 + i * 9, 60) for i in range(7)]]
    T['corner'] = [t for t in T['corner'] if Q.contains(Point(t[0], t[1])) and not any(b['g'].buffer(2.5).contains(Point(t[0], t[1])) for b in cb) and not G['market'].buffer(3).contains(Point(t[0], t[1]))]
    T['walk'] = [(x, y, 2.6) for x, y in along(substring(walk, 0, walk.length - 60), 12.0, 3.2)]
    T['station'] = [(p.x, p.y, 2.5) for p in [G['station_sq'].exterior.interpolate(t) for t in np.arange(6, G['station_sq'].exterior.length, 11)] if G['station_sq'].buffer(-3).distance(p) < 3.5]
    T['station'] = [(x, y, r) for x, y, r in T['station'] if G['station_sq'].buffer(-2.5).contains(Point(x, y)) or True][:16]
    ss = G['school_plot']; T['school'] = [(p.x, p.y, 2.6) for p in [ss.buffer(-3).exterior.interpolate(t) for t in np.arange(4, ss.buffer(-3).exterior.length, 10)]
                                          if not any(b['g'].buffer(4).contains(p) for b in G['school']) and not court.buffer(2).contains(p) and not play.buffer(2).contains(p)]
    T['infill'] = []
    for c in clusters:
        for p in [c.buffer(-2.2).exterior.interpolate(t) for t in np.arange(5, max(6, c.buffer(-2.2).exterior.length), 13)] if not c.buffer(-2.2).is_empty and c.buffer(-2.2).geom_type == 'Polygon' else []:
            if not any(b['g'].buffer(2.5).contains(p) for b in homes_b): T['infill'].append((p.x, p.y, 2.2))
    G['trees'] = T
    # ---- numbers
    N = {}
    N['walk_chop_m'] = round(walk.length); N['walk_chop_min'] = math.ceil(walk.length / WALK)
    N['walk_term_m'] = round(westline.length); N['walk_term_min'] = math.ceil(westline.length / WALK)
    N['base_in_500_pct'] = round(100 * base.intersection(stops500).area / base.area)
    N['orange_in_500_pct'] = round(100 * D['orange'].intersection(stops500).area / D['orange'].area)
    N['red_in_500_pct'] = round(100 * D['red'].intersection(stops500).area / D['red'].area)
    N['empty_500_ha'] = round(sum(p.area for p in empty if min(p.distance(chop), p.distance(term)) <= 500) / 1e4, 1)
    N['lots_n'] = len(lots); N['lots_ha'] = round(G['lots_ha'], 1)
    N['infill_gfa'] = round(sum(b['g'].area * b['fl'] for b in homes_b)); N['infill_homes'] = round(N['infill_gfa'] / 110 / 10) * 10
    N['add_n'] = len(add); N['add_m2'] = round(G['add_m2'], -2); N['add_homes'] = round(G['add_m2'] / 110 / 10) * 10
    N['school_site_m2'] = round(plot.area, -2); N['school_gfa'] = round(sum(s_['g'].area * s_['fl'] for s_ in G['school']), -1)
    N['corner_ha'] = round(Q.area / 1e4, 1); N['corner_gfa'] = round(sum(b['g'].area * b['fl'] for b in cb), -2)
    N['corner_shop_m2'] = round(sum(b['g'].area for b in cb if b['shop']), -1)
    N['corner_homes'] = round((N['corner_gfa'] - N['corner_shop_m2']) / 100 / 10) * 10
    N['corner_park_ha'] = round(park.area / 1e4, 1); N['corner_dist_chop'] = round(Q.centroid.distance(chop)); N['square_m2'] = round(square.area, -1)
    N['corner_in_500_pct'] = round(100 * Q.intersection(chop.buffer(500)).area / Q.area); N['fence_corner_m'] = round(Point(441481, 4110337).distance(chop))
    N['ceil_min'], N['ceil_max'] = (round(min(v), 0), round(max(v), 0)) if (v := [D['ceil'](x, y) for x, y in ((441520, 4110300), (441650, 4110200), (441880, 4110520), (chop.x, chop.y), (441150, 4110580))]) else (None, None)
    G['N'] = N
    return G


if __name__ == '__main__':      # a top-down check over the PNOA orthophoto: python3 west_design.py <frame.json> <pnoa.jpg> x0,y0,x1,y1 <out.jpg>
    from PIL import Image, ImageDraw
    D = load(sys.argv[1]); G = design(D); print(json.dumps(G['N'], indent=1))
    im = Image.open(sys.argv[2]).convert('RGB'); x0, y0, x1, y1 = map(float, sys.argv[3].split(',')); k = im.width / (x1 - x0)
    d = ImageDraw.Draw(im, 'RGBA'); P = lambda x, y: ((x - x0) * k, (y1 - y) * k)
    def pf(g, fill, outline=None, w=2):
        for q in polys(g): d.polygon([P(*c) for c in q.exterior.coords], fill=fill, outline=outline, width=w)
    def pl(g, col, w):
        for q in (g.geoms if hasattr(g, 'geoms') else [g]):
            if q.geom_type == 'LineString' and not q.is_empty: d.line([P(*c) for c in q.coords], fill=col, width=w)
    for p in G['lots']: pf(p, (255, 255, 0, 40), (255, 255, 0, 255), 1)
    pf(G['quarter'], (255, 255, 255, 30), (0, 0, 0, 255), 3); pf(G['corner_park'], (0, 200, 0, 90)); pf(G['corner_square'], (255, 200, 0, 140)); pf(G['market'], (255, 120, 0, 220))
    for b in G['corner_blocks']: pf(b['g'], (200, 0, 0, 200) if not b['shop'] else (120, 0, 0, 230), (255, 255, 255, 255), 1)
    for b in G['infill']: pf(b['g'], (220, 0, 80, 200), (255, 255, 255, 255), 1)
    for b in G['add']: pf(b['g'], (255, 0, 255, 150))
    pf(G['school_site'], (0, 120, 255, 30), (0, 120, 255, 255), 1); pf(G['school_plot'], (0, 120, 255, 50), (0, 120, 255, 255), 3)
    for b in G['school']: pf(b['g'], (0, 80, 220, 220))
    pf(G['school_court'], (0, 200, 200, 200)); pf(G['school_play'], (0, 255, 200, 200)); pf(G['station_sq'], (255, 200, 0, 140), (255, 160, 0, 255)); pf(G['gate'], (255, 200, 0, 200))
    for b in G['later']: pf(b['g'], (255, 255, 255, 110), (200, 0, 0, 255), 1)
    pl(G['walk'], (0, 255, 0, 255), 5); pl(G['progreso'], (0, 255, 255, 255), 5); pl(D['track'], (255, 0, 0, 255), 6); pl(G['platform'], (255, 255, 255, 255), 8)
    for l in G['new_streets']: pl(l, (255, 255, 255, 220), 3)
    pl(G['new_fence'], (0, 0, 0, 255), 4)
    for k_, v in G['trees'].items():
        for x, y, r in v: px_, py_ = P(x, y); d.ellipse([px_ - 3, py_ - 3, px_ + 3, py_ + 3], fill=(0, 90, 0, 255))
    for nm, p, _ in D['stops']: x, y = P(p.x, p.y); d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=(255, 0, 0, 255), outline=(255, 255, 255, 255), width=3)
    im.save(sys.argv[4], quality=86); print('written', sys.argv[4])
