"""The section that goes on from where B. Espigares Rooney's section L1 stops (owner, 26 Dec 2026: "draw the continuation of the section"): Armilla exhibition centre ->
the hangars -> the plan's main street, labs, train and fields -> Rio Dilar -> Alhendin. One line with one bend, in the fields. Looking south-east, Armilla on the left, as in L1.
True scale both ways. Four states: before 1922, 1989, today, our plan. Ground: IGN MDT25, smoothed. Buildings: OSM footprints and floors (3.1 m a floor), year of construction
from data/ex21/built_period.png (Catastro). Heights that are not in the data (hangars, base buildings, shopping centre) are assumed for the drawing: H0. New buildings: the
DUMP of skeleton_berlin.py. Trees outside the plan: OSM trees (mapped in Granada only).
usage: section_continue.py <dump d.json> <out dir>; writes section_data.json, which section_continue_draw.py draws"""
import os, sys, json, glob, math, warnings, random, base64
warnings.filterwarnings('ignore')
import numpy as np
from PIL import Image
from collections import Counter
from scipy.ndimage import gaussian_filter1d, map_coordinates
from shapely.geometry import shape, LineString, Point, Polygon, box
from shapely.ops import transform, unary_union as U
from shapely.prepared import prep
from pyproj import Transformer
T = Transformer.from_crs(4326, 25830, always_xy=True).transform; tr = lambda g: transform(T, shape(g))
DJ = json.load(open(sys.argv[1])); OUT = sys.argv[2]; OX, OY = 443000, 4109400
A, B, C = (446050, 4111930), (442950, 4109450), (442880, 4106900); L = LineString([A, B, C]); LEN = L.length; SB = Point(B).distance(Point(A)); DEPTH = 80
# the looking side: left of the way A -> C, that is south-east, then east
side = L.buffer(DEPTH, single_sided=True, cap_style=2); assert side.contains(Point(444700, 4110790)) or side.contains(Point(444600, 4110720)), 'wrong side'
seg = lambda p: L.project(p)
m = json.load(open('data/manifest.json'))['terrain']['dem']; D = np.fromfile('data/' + m['file'], '<i2').reshape(m['height'], m['width']).astype(float)
sm = np.arange(0, LEN + 1, 5.0); P = [L.interpolate(s) for s in sm]; gz = gaussian_filter1d(map_coordinates(D, [[(m['oy'] - p.y) / m['py'] - .5 for p in P], [(p.x - m['ox']) / m['px'] - .5 for p in P]], order=1), 5)
gd = lambda s: float(np.interp(s, sm, gz))
base = tr(next(f for f in json.load(open('data/vec/base_edge.json'))['features'] if f['properties']['k'] == 'base')['geometry']); ins = L.intersection(base); bs = sorted(seg(Point(c)) for g in getattr(ins, 'geoms', [ins]) for c in g.coords); S0, S1 = bs[0], bs[-1]
t = json.load(open('data/ex21/time.json')); PX = np.asarray(Image.open('data/ex21/built_period.png')); FX = t['frame']; CP = {tuple(p[3]): p[2] for p in t['periods']}
def year(g):                                                                                                          # the end of the building's period, None = not on record
    c = Counter(); b = g.bounds; q = prep(g)
    for x in np.arange(b[0] + .7, b[2], 2):
        for y in np.arange(b[1] + .7, b[3], 2):
            i, j = int((FX[3] - y) / 2), int((x - FX[0]) / 2)
            if 0 <= i < PX.shape[0] and 0 <= j < PX.shape[1] and PX[i, j, 3] and q.contains(Point(x, y)): c[CP.get(tuple(int(v) for v in PX[i, j, :3]))] += 1
    return c.most_common(1)[0][0] if c else None
def span(g): q = [seg(Point(c)) for z in getattr(g, 'geoms', [g]) for c in z.exterior.coords]; return min(q), max(q)
BLD, seen, noh, noy = [], set(), 0, 0
for fn in glob.glob('data/vec/buildings/44*_41*.json'):
    for q in json.load(open(fn))['features']:
        k = json.dumps(q['geometry'])
        if k in seen: continue
        seen.add(k); g = tr(q['geometry']).buffer(0)
        if not g.intersects(side) and not g.intersects(L): continue
        cut = g.intersects(L); h = g.intersection(L if cut else side); inb = g.centroid.within(base); lv = q['properties'].get('lv'); nm = q['properties'].get('nm')
        s0, s1 = (sorted(seg(Point(c)) for z in getattr(h, 'geoms', [h]) for c in z.coords)[::max(1, 10 ** 6)][0], max(seg(Point(c)) for z in getattr(h, 'geoms', [h]) for c in z.coords)) if cut else span(h) if h.geom_type in ('Polygon', 'MultiPolygon') else (0, 0)
        if s1 - s0 < 2: continue
        H0 = 14 if nm == 'Nevada Shopping' else 10 if inb and g.area > 1400 else 6.2; noh += lv is None; y = year(g); noy += y is None
        BLD.append(dict(s0=s0, s1=s1, h=3.1 * lv if lv else H0, lv=lv, cut=cut, d=g.distance(L), y=y, inb=inb, nm=nm, a=g.area))
print('length %.0f, bend at %.0f, base %.0f-%.0f; buildings %d (cut %d), without floors %d, without a year %d; base ones %s' % (LEN, SB, S0, S1, len(BLD), sum(b['cut'] for b in BLD), noh, noy, Counter((b['y'], b['cut']) for b in BLD if b['inb'])))
fp = lambda z: Polygon([(c[0] + OX, c[1] + OY) for c in z[0]], [[(c[0] + OX, c[1] + OY) for c in r] for r in z[1:]]).buffer(0)
NEW = []
for z, h, u, fh in DJ['new']:
    g = fp(z); cut = g.intersects(L)
    if not cut and not g.intersects(side): continue
    i = g.intersection(L if cut else side); q = [seg(Point(c)) for w in getattr(i, 'geoms', [i]) for c in (w.coords if cut else w.exterior.coords)]
    if max(q) - min(q) > 2: NEW.append(dict(s0=min(q), s1=max(q), h=h, fh=fh, cut=cut, d=g.distance(L), u=u))
print('new', len(NEW), Counter((b['u'], b['cut']) for b in NEW))
lines = lambda k: [LineString([(c[0] + OX, c[1] + OY) for c in l]) for l in DJ[k] if len(l) > 1]
xs = lambda gs: sorted(seg(z) for g in gs for i in [g.intersection(L)] if not i.is_empty for z in (getattr(i, 'geoms', [i])) if z.geom_type == 'Point')
MS, TRN, CAR, RIV = xs(lines('ms')), xs(lines('train')), xs(lines('car')), xs(lines('river')); print('main street', MS, 'train', TRN, 'cross streets', CAR, 'river in the plan', RIV)
WAT = []
for f in json.load(open('data/vec/water.json'))['features']:
    g = tr(f['geometry']); i = g.intersection(L) if g.distance(L) < 1 else None
    if i is not None and not i.is_empty: WAT.append((round(seg(i.centroid)), f['properties']))
print('water', WAT)
near = side.union(L.buffer(18, cap_style=2)); TNEW = [seg(p) for k in ('trees', 'big') for c in DJ[k] for p in [Point(c[0] + OX, c[1] + OY)] if near.contains(p)]
TJ = json.load(open('data/vec/trees_osm.json')); TR = [(seg(p), base.contains(p)) for t_ in TJ['pts'] for p in [Point(*T(t_[1], t_[2]))] if near.contains(p)]
FLD = sorted((min(q), max(q)) for z, c in DJ['fields'] for i in [fp(z).intersection(L)] if not i.is_empty for q in [[seg(Point(c)) for w in getattr(i, 'geoms', [i]) if w.geom_type == 'LineString' for c in w.coords]] if q)
print('trees new %d, today %d; fields' % (len(TNEW), len(TR)), [(round(a), round(b)) for a, b in FLD])
STR, sn = [], set()
for fn in glob.glob('data/vec/streets/44*_41*.json'):
    for q in json.load(open(fn))['features']:
        k = json.dumps(q['geometry']); n = q['properties'].get('nm'); hw = q['properties'].get('hw')
        if k in sn: continue
        sn.add(k); g = tr(q['geometry'])
        if g.intersects(L):
            i = g.intersection(L); STR.append((round(seg(i.centroid)), n, hw))
STR.sort(key=lambda s: s[0]); print('streets', STR)
farm = []
for fn in glob.glob('data/vec/landuse/44*_41*.json'):
    for q in json.load(open(fn)).get('features') or []:
        w = str(q['properties'])
        if any(v in w for v in ('farmland', 'orchard', 'meadow', 'olive')):
            i = tr(q['geometry']).buffer(0).difference(base).intersection(L)
            for z in getattr(i, 'geoms', [i]):
                if z.geom_type == 'LineString' and z.length > 5: c = [seg(Point(v)) for v in z.coords]; farm.append((min(c), max(c)))
farm = sorted(set((round(a), round(b)) for a, b in farm)); print('farmland on the line', farm)
json.dump(dict(LEN=LEN, SB=SB, S0=S0, S1=S1, sm=[float(v) for v in sm], gz=[float(v) for v in gz], BLD=BLD, NEW=NEW, MS=MS, TRN=TRN, CAR=CAR, WAT=[(a, w.get('nm'), w.get('ww')) for a, w in WAT], TNEW=TNEW, TR=TR, FLD=FLD, STR=STR, farm=farm, line=list(L.coords), base=list(base.exterior.coords)), open(OUT + '/section_data.json', 'w'))
