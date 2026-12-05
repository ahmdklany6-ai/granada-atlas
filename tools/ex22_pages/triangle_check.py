"""Exercise 2.2 · the triangle programme: the checker of a layout (hard rules of the owner's programme + measured numbers). Not part of the site or of the tests.
Checks a layout.json against the owner's zones and the brief, prints the numbers, draws a north-up preview.
Usage: python3 check.py <layout.json> <out_prefix>      → <out_prefix>.png (preview), <out_prefix>.stats.json
Exit code 0 = no errors (warnings allowed), 1 = errors."""
import json, math, sys, os
from shapely.geometry import Polygon, LineString, Point, box, MultiLineString
from shapely.ops import unary_union, nearest_points
from shapely.strtree import STRtree
from PIL import Image, ImageDraw, ImageFont

KIT = os.path.dirname(os.path.abspath(__file__))
_SP = os.environ.get('TRIANGLE_SITE') or '/tmp/triangle_site.json'      # built by triangle_site.py from data/ex22/frame_NW.json
if not os.path.exists(_SP):
    import sys as _s; _s.path.insert(0, KIT); import triangle_site as _ts; json.dump(_ts.build(os.path.join(KIT, '..', '..', 'data', 'ex22', 'frame_NW.json')), open(_SP, 'w'))
SITE = json.load(open(_SP))
LAY = json.load(open(sys.argv[1])); OUT = sys.argv[2]
ZN = {k: Polygon(v).buffer(0) for k, v in SITE['zones'].items()}
BASE = unary_union([Polygon(r) for r in SITE['base']]).buffer(0)
RIVER = LineString(SITE['river'])
EXB = [Polygon(b['poly']).buffer(0) for b in SITE['buildings']]; EXT = STRtree(EXB)
EXS = [(LineString(s['line']), s) for s in SITE['streets']]
FR = box(*SITE['frame'])
E, Wn = [], []
err = lambda m: E.append(m); warn = lambda m: Wn.append(m)
polys = lambda g: [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and not q.is_empty]

FLOORS = {'mixed': (4, 5), 'homes': (3, 5), 'school': (1, 3), 'public': (1, 3)}
USE_ZONE = {'strip': ('mixed',), 'res': ('homes',), 'school': ('school',)}
GROUND_H = {'mixed': 4.5, 'homes': 3.0, 'school': 4.0, 'public': 4.0}

# ---------------------------------------------------------------- streets
ST = []
for s in LAY.get('streets', []):
    try:
        l = LineString(s['line']); w = float(s['width']); k = s['kind']
        assert k in ('main', 'local', 'shared', 'ped'), 'kind'
        if l.length < 10: err(f"street {s.get('id')}: shorter than 10 m"); continue
        if not (5 <= w <= 32): err(f"street {s.get('id')}: width {w} outside 5–32 m")
        out = l.difference(BASE.buffer(18)).length
        if out > 45: warn(f"street {s.get('id')}: {out:.0f} m of it lies outside the base land (only short links to existing streets should)")
        ST.append((l, w, k, s))
    except Exception as e: err(f"street {s.get('id')}: bad ({e})")
CORR = unary_union([l.buffer(w / 2 - 0.3, cap_style=2) for l, w, k, s in ST]) if ST else Polygon()

# ---------------------------------------------------------------- buildings
B = []
for b in LAY.get('buildings', []):
    try:
        g = Polygon(b['poly']); z, u, f = b['zone'], b['use'], int(b['floors'])
        if not g.is_valid: g = g.buffer(0)
        if g.geom_type != 'Polygon' or g.is_empty: err(f"building {b.get('id')}: not one polygon"); continue
        if g.area < 80: err(f"building {b.get('id')}: {g.area:.0f} m² < 80 m²")
        if z not in ZN: err(f"building {b.get('id')}: unknown zone {z}"); continue
        if u not in USE_ZONE.get(z, ()): err(f"building {b.get('id')}: use '{u}' not allowed in zone '{z}' (allowed: {USE_ZONE.get(z)})")
        lo, hi = FLOORS.get(u, (1, 5))
        if not (lo <= f <= hi): err(f"building {b.get('id')}: {f} floors, allowed {lo}–{hi} for {u}")
        o = g.difference(ZN[z].buffer(0.5)).area
        if o > 0.01 * g.area + 1: err(f"building {b.get('id')}: {o:.0f} m² outside its zone '{z}'")
        if u in ('mixed', 'homes') and not b.get('prog') and not g.buffer(-12.5).is_empty: err(f"building {b.get('id')}: deeper than 25 m (flats need light on two sides: 11–16 m is usual)")
        if u in ('mixed', 'homes') and g.buffer(-4.0).is_empty: err(f"building {b.get('id')}: thinner than 8 m")
        c = g.intersection(CORR).area if not b.get('z0') else 0.0     # an upper storey over a street or passage (z0 > 0) may span it
        if c > 1.5: err(f"building {b.get('id')}: {c:.0f} m² on a street")
        for i in EXT.query(g):
            if EXB[i].intersection(g).area > 1: err(f"building {b.get('id')}: stands on an existing building"); break
        B.append((g, z, u, f, b))
    except Exception as e: err(f"building {b.get('id')}: bad ({e})")
bt = STRtree([b[0] for b in B]) if B else None
for i, (g, z, u, f, b) in enumerate(B):
    for j in bt.query(g.buffer(3)):
        if j <= i: continue
        h = B[j][0]; a = g.intersection(h).area
        zr = lambda bb: (bb.get('z0', 0.0), bb.get('z1', 4.2 + (int(bb['floors']) - 1) * 3.0 if bb['use'] == 'mixed' else int(bb['floors']) * 3.8))             # stacked storeys (an upper building over a lower one) do not clash
        (a0, a1), (c0, c1) = zr(b), zr(B[j][4])
        if a1 <= c0 + 0.01 or c1 <= a0 + 0.01: continue
        if a > 0.5: err(f"buildings {b.get('id')} and {B[j][4].get('id')} overlap ({a:.0f} m²)")
        elif 0.05 < g.distance(h) < 3.0: warn(f"buildings {b.get('id')} and {B[j][4].get('id')}: a gap of {g.distance(h):.1f} m (join them, or leave ≥ 4 m)")
# facing distance: flats closer than 12 m face to face over a long stretch
for i, (g, z, u, f, b) in enumerate(B):
    for j in bt.query(g.buffer(11)):
        if j <= i: continue
        h = B[j][0]
        if g.distance(h) < 0.05: continue
        ov = g.buffer(11).intersection(h).area
        if ov > 180 and g.distance(h) < 11: warn(f"buildings {b.get('id')} and {B[j][4].get('id')}: {g.distance(h):.0f} m apart along a long front (≥ 14 m is better)")

# ---------------------------------------------------------------- open spaces
OP = []
for o in LAY.get('open', []):
    try:
        g = Polygon(o['poly']).buffer(0)
        if g.is_empty: continue
        for i in EXT.query(g):
            if EXB[i].intersection(g).area > 2: warn(f"open space {o.get('kind')} {o.get('name', '')}: covers an existing building"); break
        OP.append((g, o))
    except Exception as e: err(f"open space: bad ({e})")

# ---------------------------------------------------------------- the park
PK = LAY.get('park', {}); PATHS = []
for p in PK.get('paths', []):
    try:
        l = LineString(p['line']); k = p['kind']; assert k in ('run', 'cycle', 'walk')
        ins = l.intersection(ZN['park'].buffer(20)).length
        if ins < 0.9 * l.length: warn(f"park path ({k}): only {100 * ins / l.length:.0f} % of it is in the park")
        PATHS.append((l, k, p))
    except Exception as e: err(f"park path: bad ({e})")
plen = {k: sum(l.length for l, kk, p in PATHS if kk == k) for k in ('run', 'cycle', 'walk')}
if plen['run'] < 1500: err(f"running track: {plen['run']:.0f} m (the park is about 2 km long: at least 1,500 m, continuous)")
if plen['cycle'] < 1500: err(f"cycle track: {plen['cycle']:.0f} m (at least 1,500 m, continuous)")
SEATS = []
for s in PK.get('seats', []):
    try:
        g = Polygon(s['poly']).buffer(0)
        if g.difference(ZN['park'].buffer(12)).area > 0.2 * g.area: warn("a seating place lies outside the park")
        if g.distance(RIVER) > 70: warn(f"a seating place is {g.distance(RIVER):.0f} m from the river (it should look onto it)")
        SEATS.append((g, s))
    except Exception as e: err(f"seat: bad ({e})")
if len(SEATS) < 5: err(f"seating places overlooking the river: {len(SEATS)} (at least 5)")
BR = []
for b in PK.get('bridges', []):
    try:
        l = LineString(b['line'])
        if not l.intersects(RIVER): err("a footbridge does not cross the river")
        if l.length > 90: warn(f"a footbridge is {l.length:.0f} m long")
        BR.append((l, b))
    except Exception as e: err(f"bridge: bad ({e})")
if len(BR) < 2: err(f"new footbridges over the Dílar: {len(BR)} (at least 2)")

# ---------------------------------------------------------------- entrances
EN = []
north = [Point(j['at']) for j in SITE['junctions_north']]
gabia = unary_union([LineString(l) for l in SITE['gabia_road']]); alh = unary_union([LineString(l) for l in SITE['alhendin_road']])
for e in LAY.get('entrances', []):
    try:
        p = Point(e['at']); k = e['kind']; assert k in ('car', 'ped', 'bridge')
        d, nm = min(((p.distance(g), s.get('nm') or s.get('hw')) for g, s in EXS), key=lambda t: t[0])
        if k != 'bridge' and d > 30: warn(f"entrance at {e['at']}: {d:.0f} m from the nearest existing street or path")
        own = min((p.distance(l) for l, w, kk, s in ST), default=999); ownp = min((p.distance(l) for l, kk, s in PATHS), default=999)
        if min(own, ownp) > 25: warn(f"entrance at {e['at']}: no street or path of the layout arrives there ({min(own, ownp):.0f} m)")
        EN.append((p, k, e, nm))
    except Exception as ex: err(f"entrance: bad ({ex})")
if not any(k == 'car' and p.distance(Point(441970, 4110470)) < 45 for p, k, e, nm in EN): err("no car entrance at the Camino de Churriana roundabout on the Carretera de Gabia (441970, 4110470)")
n_north = sum(1 for p, k, e, nm in EN if p.distance(gabia) < 30)
n_alh = sum(1 for p, k, e, nm in EN if p.distance(alh) < 35)
n_park = sum(1 for p, k, e, nm in EN if p.distance(ZN['park']) < 30 and p.distance(gabia) > 60)
n_aligned = sum(1 for j in north if any(p.distance(j) < 28 for p, k, e, nm in EN))
if n_north < 5: err(f"entrances on the Carretera de Gabia: {n_north} (at least 5, facing the streets of Los Llanos)")
if n_aligned < 5: err(f"entrances aligned with the existing junctions of the Carretera de Gabia: {n_aligned} of {len(north)} (at least 5)")
if n_alh < 1: err("no entrance from the Carretera de Alhendín (the south-west side, north part)")
if n_park < 4: err(f"entrances from the park side: {n_park} (at least 4)")
east = sum(1 for l, w, k, s in ST if max(l.coords[0][0], l.coords[-1][0]) > SITE['frame'][2] - 25)
if east < 2: err(f"streets that continue east to the rest of the triangle (ending at x ≥ {SITE['frame'][2] - 25:.0f}): {east} (at least 2)")

# ---------------------------------------------------------------- reach: every building near a street, the quarter permeable
NET = unary_union([l for l, w, k, s in ST] + [l for l, k, p in PATHS] + [l for l, b in BR]) if (ST or PATHS) else LineString()
far = [b.get('id') for g, z, u, f, b in B if g.distance(NET) > 45]
if far: err(f"{len(far)} buildings are more than 45 m from any street or path: {far[:8]}")
import numpy as np
SN = unary_union([l for l, w, k, s in ST]) if ST else LineString()
inner = ZN['res'].union(ZN['strip'])
worst = 0; wp = None
x0, y0, x1, y1 = inner.bounds
for x in np.arange(x0, x1, 20):
    for y in np.arange(y0, y1, 20):
        p = Point(x, y)
        if inner.contains(p) and p.distance(inner.boundary) > 10:
            d = p.distance(SN)
            if d > worst: worst, wp = d, (x, y)
if worst > 75: warn(f"permeability: a point ({wp[0]:.0f}, {wp[1]:.0f}) is {worst:.0f} m from the nearest street (blocks larger than about 130 m are hard to cross)")
# connectivity of the street network
import networkx as nx
Gr = nx.Graph(); key = lambda c: (round(c[0] / 5), round(c[1] / 5))
segs = [l for l, w, k, s in ST]
un = unary_union(segs) if segs else None
if un is not None:
    for l in (un.geoms if hasattr(un, 'geoms') else [un]):
        c = list(l.coords)
        for a, b_ in zip(c, c[1:]): Gr.add_edge(key(a), key(b_), w=math.dist(a, b_))
    comp = sorted(nx.connected_components(Gr), key=lambda c: -sum(d['w'] for _, _, d in Gr.subgraph(c).edges(data=True)))
    tot = sum(d['w'] for _, _, d in Gr.edges(data=True)); big = sum(d['w'] for _, _, d in Gr.subgraph(comp[0]).edges(data=True)) if comp else 0
    if tot and big < 0.93 * tot: err(f"the street network is in {len(comp)} pieces: the largest holds {100 * big / tot:.0f} % of the length (streets must meet: share a vertex or cross)")

# ---------------------------------------------------------------- numbers
fp = lambda z, u=None: sum(g.area for g, zz, uu, f, b in B if zz == z and (u is None or uu == u))
ground_shops = sum(g.area for g, z, u, f, b in B if u == 'mixed')
flats_strip = sum(g.area * (f - 1) for g, z, u, f, b in B if u == 'mixed')
flats_res = sum(g.area * f for g, z, u, f, b in B if u == 'homes')
school_gfa = sum(g.area * f for g, z, u, f, b in B if u == 'school')
dw = lambda gfa: int(round(gfa * 0.85 / 90, -1))
stats = dict(
    name=LAY.get('name'), zone_area_m2=SITE['zone_area_m2'],
    buildings=dict(n=len(B), strip=sum(1 for b in B if b[1] == 'strip'), res=sum(1 for b in B if b[1] == 'res'), school=sum(1 for b in B if b[1] == 'school')),
    footprint_m2=dict(strip=round(fp('strip')), res=round(fp('res')), school=round(fp('school'))),
    coverage_pct=dict(strip=round(100 * fp('strip') / ZN['strip'].area, 1), res=round(100 * fp('res') / ZN['res'].area, 1), school=round(100 * fp('school') / ZN['school'].area, 1)),
    ground_floor_shops_public_m2=round(ground_shops), flats_gfa_strip_m2=round(flats_strip), flats_gfa_res_m2=round(flats_res), school_gfa_m2=round(school_gfa),
    far=dict(strip=round((ground_shops + flats_strip) / ZN['strip'].area, 2), res=round(flats_res / ZN['res'].area, 2)),
    dwellings_est=dict(strip=dw(flats_strip), res=dw(flats_res), total=dw(flats_strip + flats_res), rule='flats GFA × 0.85 / 90 m² (estimate)'),
    floors=dict(strip=sorted(set(f for g, z, u, f, b in B if z == 'strip')), res=sorted(set(f for g, z, u, f, b in B if z == 'res'))),
    streets_m={k: round(sum(l.length for l, w, kk, s in ST if kk == k)) for k in ('main', 'local', 'shared', 'ped')},
    park=dict(run_m=round(plen['run']), cycle_m=round(plen['cycle']), walk_m=round(plen['walk']), seats=len(SEATS), new_footbridges=len(BR)),
    entrances=dict(total=len(EN), car=sum(1 for e in EN if e[1] == 'car'), ped=sum(1 for e in EN if e[1] == 'ped'), bridge=sum(1 for e in EN if e[1] == 'bridge'),
                   on_gabia=n_north, aligned_with_los_llanos=n_aligned, from_alhendin=n_alh, from_park=n_park, east_stubs=east),
    open_m2={k: round(sum(g.area for g, o in OP if o.get('kind') == k)) for k in sorted(set(o.get('kind') for g, o in OP))},
    trees=len(LAY.get('trees', [])), worst_distance_to_street_m=round(worst), errors=E, warnings=Wn)
json.dump(stats, open(OUT + '.stats.json', 'w'), indent=1, ensure_ascii=False)

# ---------------------------------------------------------------- preview (north up)
x0, y0, x1, y1 = 441200, 4109330, 442450, 4110700; sc = 2.0
W, H = int((x1 - x0) * sc), int((y1 - y0) * sc)
im = Image.new('RGB', (W, H), (255, 255, 255)); d = ImageDraw.Draw(im, 'RGBA')
P = lambda x, y: ((x - x0) * sc, (y1 - y) * sc)
PP = lambda cs: [P(x, y) for x, y in cs]
try: fn = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 20); fs = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 14)
except Exception: fn = fs = ImageFont.load_default()
for lu in SITE['landuse']:
    for r in lu['poly']: d.polygon(PP(r), fill=(244, 243, 228) if lu['lu'] != 'industrial' else (240, 236, 240))
for p in SITE['parks']:
    for r in p['poly']: d.polygon(PP(r), fill=(222, 234, 212))
d.polygon(PP(SITE['zones']['park']), fill=(205, 226, 196, 150))
for s in SITE['streets']:
    d.line(PP(s['line']), fill=(214, 214, 214) if s['car'] else (190, 215, 190), width=int((7 if s['hw'] in ('secondary', 'tertiary') else 4) * sc / 2) if s['car'] else 2)
for w in SITE['water']: d.line(PP(w['line']), fill=(120, 170, 215), width=int(6 * sc) if w['ww'] == 'river' else 2)
for b in SITE['buildings']: d.polygon(PP(b['poly']), fill=(226, 226, 226), outline=(190, 190, 190))
OC = {'square': (238, 222, 190), 'courtyard': (226, 236, 210), 'garden': (206, 226, 190), 'play': (244, 210, 170), 'sport': (190, 214, 226), 'terrace': (240, 200, 160),
      'lawn': (210, 230, 196), 'meadow': (220, 232, 200), 'grove': (196, 220, 180), 'schoolyard': (236, 226, 200)}
for g, o in OP:
    for q in polys(g): d.polygon(PP(q.exterior.coords), fill=OC.get(o.get('kind'), (230, 230, 220)), outline=(170, 170, 150))
SC = {'main': (150, 150, 150), 'local': (185, 185, 185), 'shared': (214, 196, 160), 'ped': (236, 214, 170)}
for l, w, k, s in sorted(ST, key=lambda t: {'ped': 0, 'shared': 1, 'local': 2, 'main': 3}[t[2]]):
    for q in polys(l.buffer(w / 2, cap_style=2)): d.polygon(PP(q.exterior.coords), fill=SC[k])
for l, k, p in PATHS: d.line(PP(l.coords), fill={'run': (200, 60, 50), 'cycle': (40, 90, 200), 'walk': (90, 140, 70)}[k], width=int((p.get('width', 3)) * sc * 0.8) or 2)
for g, s in SEATS:
    for q in polys(g): d.polygon(PP(q.exterior.coords), fill=(240, 150, 60), outline=(150, 80, 20))
for l, b in BR: d.line(PP(l.coords), fill=(120, 60, 20), width=int(5 * sc))
UC = {'mixed': {4: (120, 150, 170), 5: (79, 110, 128)}, 'homes': {3: (226, 214, 150), 4: (205, 190, 110), 5: (170, 152, 70)}, 'school': {1: (170, 200, 220), 2: (140, 180, 205), 3: (110, 160, 190)}}
for g, z, u, f, b in B: d.polygon(PP(g.exterior.coords), fill=UC.get(u, {}).get(f, (200, 200, 200)), outline=(60, 60, 60))
for t in LAY.get('trees', [])[:20000]:
    x, y = P(t[0], t[1]); r = max(2, (t[2] if len(t) > 2 else 3) * sc * 0.8); d.ellipse([x - r, y - r, x + r, y + r], fill=(110, 160, 90, 170))
for k in ('strip', 'res', 'school', 'park'):
    c = PP(SITE['zones'][k]); col = {'strip': (79, 110, 128), 'res': (150, 130, 40), 'school': (79, 110, 128), 'park': (153, 43, 42)}[k]
    for a, b_ in zip(c, c[1:]):
        L_ = math.dist(a, b_); n = max(1, int(L_ / 14))
        for i in range(0, n, 2): d.line([(a[0] + (b_[0] - a[0]) * i / n, a[1] + (b_[1] - a[1]) * i / n), (a[0] + (b_[0] - a[0]) * (i + 1) / n, a[1] + (b_[1] - a[1]) * (i + 1) / n)], fill=col, width=3)
for p, k, e, nm in EN:
    x, y = P(p.x, p.y); col = {'car': (30, 30, 30), 'ped': (200, 40, 40), 'bridge': (120, 60, 20)}[k]
    d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=col, outline=(255, 255, 255), width=3)
for j in SITE['junctions_north']:
    x, y = P(*j['at']); d.text((x, y - 34), j['nm'].split(' (')[0], font=fs, fill=(90, 90, 90), anchor='mm')
d.rectangle([0, 0, W, 64], fill=(255, 255, 255, 235))
d.text((16, 10), f"{LAY.get('name', '?')} — {len(B)} buildings · flats ≈ {stats['dwellings_est']['total']} · errors {len(E)} · warnings {len(Wn)}", font=fn, fill=(0, 0, 0))
d.text((16, 38), "blue = shops+flats (strip) · khaki = flats · red line = running · blue line = cycle · orange = seats · black dot = car entrance · red dot = walk/bike entrance", font=fs, fill=(60, 60, 60))
bx, by = W - 460, H - 40
d.line([(bx, by), (bx + 200 * sc, by)], fill=(0, 0, 0), width=4); d.text((bx, by - 24), '0', font=fs, fill=(0, 0, 0)); d.text((bx + 200 * sc - 40, by - 24), '200 m', font=fs, fill=(0, 0, 0))
im.save(OUT + '.png')
print(json.dumps({k: v for k, v in stats.items() if k not in ('errors', 'warnings', 'zone_area_m2')}, ensure_ascii=False))
print(f"\nERRORS ({len(E)}):"); [print('  ✗', m) for m in E]
print(f"WARNINGS ({len(Wn)}):"); [print('  !', m) for m in Wn[:60]]
sys.exit(1 if E else 0)
