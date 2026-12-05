"""Exercise 2.2 · the triangle programme: helpers for the layout generator (triangle_programme.py). Not part of the site or of the tests. Everything is in metres, UTM 30N (EPSG:25830), x east, y north.
    import sys; sys.path.insert(0, KIT); from lay import *
    L = Layout('name', 'concept …'); L.street(...); L.building(...); …; L.save('layout.json')
Then: python3 KIT/check.py layout.json preview     (reads KIT/site.json)"""
import json, math, os, random
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union, substring, nearest_points, linemerge
from shapely import affinity

KIT = os.path.dirname(os.path.abspath(__file__))
_SP = os.environ.get('TRIANGLE_SITE') or '/tmp/triangle_site.json'      # built by triangle_site.py from data/ex22/frame_NW.json
if not os.path.exists(_SP):
    import sys as _s; _s.path.insert(0, KIT); import triangle_site as _ts; json.dump(_ts.build(os.path.join(KIT, '..', '..', 'data', 'ex22', 'frame_NW.json')), open(_SP, 'w'))
SITE = json.load(open(_SP))
ZONE = {k: Polygon(v).buffer(0) for k, v in SITE['zones'].items()}          # 'park', 'school', 'strip', 'res'  (the owner's drawing)
BASE = unary_union([Polygon(r) for r in SITE['base']]).buffer(0)              # the base's land inside the frame (strip + res + the gaps)
RIVER = LineString(SITE['river'])
FRAME = box(*SITE['frame'])
EX_BUILDINGS = [Polygon(b['poly']).buffer(0) for b in SITE['buildings']]
EX_STREETS = [(LineString(s['line']), s) for s in SITE['streets']]           # s: {'hw', 'nm', 'car'}
JUNCTIONS = {j['nm']: tuple(j['at']) for j in SITE['junctions_north']}        # where Los Llanos's streets meet the Carretera de Gabia
GABIA = unary_union([LineString(l) for l in SITE['gabia_road']]); ALHENDIN = unary_union([LineString(l) for l in SITE['alhendin_road']])
CIRCUNVALACION = unary_union([LineString(l) for l in SITE['circunvalacion']]); CARRIL_BICI = unary_union([LineString(l) for l in SITE['carril_bici']])
E = (0.976, 0.217)             # unit vector along the Carretera de Gabia (towards ENE)
N_ = (-0.217, 0.976)           # its left normal (towards Los Llanos, NNW)
PK = (0.848, -0.531)           # unit vector along the park edge / river (towards SE)
PKN = (0.531, 0.848)           # its left normal: from the river INTO the quarter (towards NE)


# the river line runs from its north end (near y = 4110950) to the south-east corner; bank(d) = a line d metres from the river's
# centre line, d > 0 on the QUARTER's side (east / north-east bank), d < 0 on the Vega / Las Gabias side (west / south-west bank)
_rv = RIVER if RIVER.coords[0][1] > RIVER.coords[-1][1] else LineString(list(RIVER.coords)[::-1])
_SIDE = 1.0                                                       # the left of the north→south river line is the quarter's side
RIVER_NS = _rv                                                    # north end first
def bank(d, s0=0.0, s1=None):
    """the line d metres off the river centre line (d > 0: the quarter's bank, d < 0: the other bank), from s0 to s1 metres along the river
    measured from its north end (the river is about 2,230 m long in the frame; the roundabout bridge is near s = 620, the Alhendín bridge near s = 1,180)"""
    base = substring(_rv, s0, s1 if s1 is not None else _rv.length)
    if abs(d) < 0.01: return base
    o = base.parallel_offset(abs(d), 'left' if d > 0 else 'right', join_style=2)
    o = max(lines(o), key=lambda l: l.length)
    if Point(o.coords[0]).distance(Point(base.coords[0])) > Point(o.coords[-1]).distance(Point(base.coords[0])): o = LineString(list(o.coords)[::-1])
    return o
def river_s(p): return _rv.project(Point(p))                     # metres along the river from its north end
def river_pt(s, d=0.0):
    """the point s metres along the river (from the north end), d metres off its centre line (d > 0: the quarter's side)"""
    p = _rv.interpolate(s); q = _rv.interpolate(min(_rv.length, s + 1.0)); o = _rv.interpolate(max(0.0, s - 1.0))
    tx, ty = q.x - o.x, q.y - o.y; n = math.hypot(tx, ty) or 1.0
    return (p.x + (-ty / n) * d * _SIDE, p.y + (tx / n) * d * _SIDE)


def polys(g): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and not q.is_empty]
def lines(g): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type in ('LineString', 'LinearRing') and not q.is_empty]
def ring(g): return [[round(x, 2), round(y, 2)] for x, y in g.exterior.coords]
def coords(l): return [[round(x, 2), round(y, 2)] for x, y in l.coords]
def ang_of(v): return math.atan2(v[1], v[0])


def bars_in(site, ang, depth=13.0, gap=18.0, inset=4.0, maxlen=50.0, cut=8.0, min_area=120.0, one_row_under=34.0):
    """parallel bars along the direction ang (radians) inside a site polygon: rows depth + gap apart, clipped to the site inset;
    long rows are cut every maxlen with a passage `cut` wide. Returns polygons."""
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


def perimeter_block(block, depth=13.0, inset=3.0, openings=2, opening_w=10.0, min_side=22.0, seed=0):
    """buildings round the edge of a block polygon (a ring `depth` thick, set back `inset` from the block's edge), cut into
    pieces with no holes by `openings` passages per long side (each `opening_w` wide) and at the corners' diagonals.
    Returns (buildings, courtyard): a list of polygons and the inner court polygon (may be empty)."""
    outer = block.buffer(-inset, join_style=2)
    if outer.is_empty or outer.geom_type != 'Polygon': return [], Polygon()
    inner = outer.buffer(-depth, join_style=2)
    if inner.is_empty or inner.area < 150:                       # too small for a court: one solid bar along the long side
        return [q for q in bars_in(block, _main_angle(block), depth=min(depth, 16), inset=inset, maxlen=60) if q.area > 100], Polygon()
    ringp = outer.difference(inner); cuts = []
    cs = list(outer.exterior.coords)
    for a, b in zip(cs, cs[1:]):
        L = math.dist(a, b)
        if L < min_side: continue
        n = openings if L > 70 else (1 if L > 40 else 0)
        ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L; nx, ny = -uy, ux
        for i in range(n):
            t = (i + 1) / (n + 1); m = (a[0] + ux * L * t, a[1] + uy * L * t)
            cuts.append(LineString([(m[0] - nx * (depth + 6), m[1] - ny * (depth + 6)), (m[0] + nx * (depth + 6), m[1] + ny * (depth + 6))]).buffer(opening_w / 2, cap_style=2))
    ic = list(inner.exterior.coords) if inner.geom_type == 'Polygon' else []
    pieces = ringp.difference(unary_union(cuts)) if cuts else ringp
    if cuts == []:                                                # no opening long enough: cut at one corner so there is no hole
        a = cs[0]; c = outer.centroid; pieces = ringp.difference(LineString([a, (c.x, c.y)]).buffer(2.5, cap_style=2))
    out = [q for q in polys(pieces) if q.area > 100 and not len(q.interiors)]
    for q in polys(pieces):
        if len(q.interiors):                                      # still a closed ring: cut it once
            a = list(q.exterior.coords)[0]; c = q.centroid
            out += [r for r in polys(q.difference(LineString([a, (c.x, c.y)]).buffer(2.5, cap_style=2))) if r.area > 100 and not len(r.interiors)]
    return out, (inner if inner.geom_type == 'Polygon' else Polygon())


def _main_angle(g):
    r = list(g.minimum_rotated_rectangle.exterior.coords); e = max(((r[i], r[i + 1]) for i in range(4)), key=lambda e: math.dist(e[0], e[1]))
    return math.atan2(e[1][1] - e[0][1], e[1][0] - e[0][0])
main_angle = _main_angle


def blocks_between(zone, street_lines_with_width, min_area=600.0):
    """the building blocks: the zone minus the street corridors (each (LineString, width)); returns polygons, biggest first"""
    corr = unary_union([l.buffer(w / 2, cap_style=2) for l, w in street_lines_with_width])
    return sorted([q for q in polys(zone.difference(corr)) if q.area >= min_area], key=lambda q: -q.area)


def line_trees(l, spacing=10.0, offset=0.0, r=3.0, start=6.0):
    """trees along a line every `spacing` metres, `offset` metres to its left (negative: right). Returns [[x, y, r], …]"""
    out = []
    ll = l if not offset else (l.parallel_offset(abs(offset), 'left' if offset > 0 else 'right'))
    for q in lines(ll):
        t = start
        while t < q.length - start * 0.5:
            p = q.interpolate(t); out.append([round(p.x, 1), round(p.y, 1), r]); t += spacing
    return out


def scatter_trees(g, per_ha=40.0, r=(2.6, 4.2), seed=1, avoid=None, min_d=5.0):
    """trees scattered in a polygon (per_ha a hectare), keeping `min_d` apart and off `avoid` (a geometry)"""
    rg = random.Random(seed); out = []; pts = []
    for q in polys(g):
        x0, y0, x1, y1 = q.bounds; n = int(q.area / 1e4 * per_ha); k = 0
        while n > 0 and k < n * 30:
            k += 1; x, y = rg.uniform(x0, x1), rg.uniform(y0, y1); p = Point(x, y)
            if not q.contains(p) or (avoid is not None and avoid.distance(p) < 1.5): continue
            if any((x - a) ** 2 + (y - b) ** 2 < min_d ** 2 for a, b in pts[-400:]): continue
            pts.append((x, y)); out.append([round(x, 1), round(y, 1), round(rg.uniform(*r), 1)]); n -= 1
    return out


def rect(c, u, length, width):
    """a rectangle centred on c, `length` along the unit vector u, `width` across"""
    nx, ny = -u[1], u[0]; hl, hw = length / 2, width / 2
    return Polygon([(c[0] - u[0] * hl - nx * hw, c[1] - u[1] * hl - ny * hw), (c[0] + u[0] * hl - nx * hw, c[1] + u[1] * hl - ny * hw),
                    (c[0] + u[0] * hl + nx * hw, c[1] + u[1] * hl + ny * hw), (c[0] - u[0] * hl + nx * hw, c[1] - u[1] * hl + ny * hw)])


class Layout:
    def __init__(self, name, concept):
        self.d = dict(name=name, concept=concept, streets=[], entrances=[], buildings=[], open=[], park=dict(paths=[], seats=[], bridges=[]), trees=[])
        self._n = 0
    def street(self, line, kind='local', width=12.0, name=None, id=None):
        """kind: 'main' (cars, buses, bikes, trees: 18–24 m), 'local' (cars, slow: 11–14 m), 'shared' (people first, cars as guests: 9–12 m), 'ped' (people and bikes only: 6–16 m)"""
        l = line if isinstance(line, LineString) else LineString(line); self._n += 1
        self.d['streets'].append(dict(id=id or f's{self._n}', kind=kind, width=width, line=coords(l), **({'name': name} if name else {}))); return l
    def entrance(self, at, kind, to):
        """kind: 'car' (cars + people + bikes), 'ped' (people + bikes), 'bridge' (a footbridge landing). to: the existing street / path it meets"""
        self.d['entrances'].append(dict(at=[round(at[0], 1), round(at[1], 1)], kind=kind, to=to))
    def building(self, poly, zone, use, floors, id=None, **extra):
        """zone/use: 'strip'/'mixed' (ground floor shops, cafés, public rooms + flats above; 4–5 floors), 'res'/'homes' (flats, 3–5 floors), 'school'/'school' (1–3 floors)"""
        self._n += 1; self.d['buildings'].append(dict(id=id or f'b{self._n}', zone=zone, use=use, floors=int(floors), poly=ring(poly), **extra))
    def open(self, poly, kind, name=None):
        """kind: square, courtyard, garden, play, sport, terrace, lawn, meadow, grove, schoolyard"""
        for q in polys(poly): self.d['open'].append(dict(kind=kind, poly=ring(q), **({'name': name} if name else {})))
    def path(self, line, kind, width=3.0):
        """a park path. kind: 'run' (running track), 'cycle' (two-way cycle track), 'walk' (footpath)"""
        l = line if isinstance(line, LineString) else LineString(line); self.d['park']['paths'].append(dict(kind=kind, width=width, line=coords(l))); return l
    def seat(self, poly, kind='terrace', name=None):
        """a seating place in the park that looks onto the river and the fields: 'terrace' (a deck / belvedere), 'steps' (seating steps down the bank), 'benches'"""
        self.d['park']['seats'].append(dict(kind=kind, poly=ring(poly), **({'name': name} if name else {})))
    def bridge(self, line, width=4.0, to=''):
        l = line if isinstance(line, LineString) else LineString(line); self.d['park']['bridges'].append(dict(line=coords(l), width=width, to=to)); return l
    def trees(self, ts): self.d['trees'] += [[round(t[0], 1), round(t[1], 1), round(t[2] if len(t) > 2 else 3.0, 1)] for t in ts]
    def save(self, path):
        json.dump(self.d, open(path, 'w')); print('saved', path, {k: len(v) for k, v in self.d.items() if isinstance(v, list)})
