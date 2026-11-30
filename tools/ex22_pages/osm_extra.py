"""Presentation · OpenStreetMap for the two side strips that the atlas's own extract does not cover, so that the A1 plan can fill the
whole page at 1:25,000 (owner, 29 Nov 2026: "every map on A1, no frame, the map over the whole page").
A1 landscape at 1:25,000 is 21,025 x 14,850 m. The atlas's layers are narrower: buildings and water start at x = 436,400 (EPSG:25830),
streets and land use at x = 435,560; streets, land use and water stop at x = 455,650 (buildings reach further east). The plan was
therefore 800 mm wide on the 841 mm page, with a white strip on each side.
Reads the OSM API (/api/0.6/map) for a west and an east band, in slices (cached in <out>/cache), and writes
<out>/{buildings,streets,landuse,water,stay}.json: FeatureCollections in lon/lat with the same properties as the atlas's tiles
(id + b, lv / hw, nm / lu / ww, nm / cls, nm, rooms), complete ways. Kinds of road and of waterway: only those the atlas has.
The readers (city_frame_data.py, income_rent_map.py, tourism_map.py; env EXTRA_VEC=<out>) take a feature from here only when the
atlas does not have its id: the atlas's snapshot (23 Oct 2026) stays as it is wherever it exists; the strips are OSM of today.
Multipolygon relations are built only when all their member ways came with the download (the others are counted and left out).
Usage: python3 tools/ex22_pages/osm_extra.py <out dir>   (env BANDS_LON=w0,w1,e0,e1 for other side bands)
Not part of the site or of the tests; the output is downloaded data and is not committed."""
import os, sys, json, glob, time, urllib.request, urllib.error, xml.etree.ElementTree as ET
from shapely.geometry import LineString, Polygon, Point, mapping
from shapely.ops import polygonize, unary_union

OUT = sys.argv[1]; CACHE = os.path.join(OUT, 'cache'); os.makedirs(CACHE, exist_ok=True)
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
BANDS = {'west': (-3.7320, -3.7155), 'east': (-3.5005, -3.4930)}        # lon; a little wider than the missing strips
if os.environ.get('BANDS_LON'):   # e.g. a wider 16:9 slide (owner, 30 Nov: "zoom out a bit, show the north too"): w0,w1,e0,e1
    _b = [float(v) for v in os.environ['BANDS_LON'].split(',')]; BANDS = {'west': (_b[0], _b[1]), 'east': (_b[2], _b[3])}
LAT0, LAT1, STEP = 37.0990, 37.2360, 0.0200
API = 'https://api.openstreetmap.org/api/0.6/map?bbox=%.4f,%.4f,%.4f,%.4f'
UA = {'User-Agent': 'study-maps/1.0 (educational)'}
STAY = ('hotel', 'motel', 'hostel', 'guest_house', 'apartment')


def fetch(lo0, la0, lo1, la1, depth=0):
    fn = os.path.join(CACHE, '%.4f_%.4f_%.4f_%.4f.osm' % (lo0, la0, lo1, la1))
    if os.path.exists(fn) and os.path.getsize(fn) > 200: return [fn]
    for k in range(5):
        try:
            data = urllib.request.urlopen(urllib.request.Request(API % (lo0, la0, lo1, la1), headers=UA), timeout=180).read()
            open(fn, 'wb').write(data); time.sleep(1); return [fn]
        except urllib.error.HTTPError as e:
            if e.code == 400 and depth < 4:                              # too many nodes in the box: halve it
                mid = (la0 + la1) / 2; return fetch(lo0, la0, lo1, mid, depth + 1) + fetch(lo0, mid, lo1, la1, depth + 1)
            print('retry', e.code, file=sys.stderr); time.sleep(3 * 2 ** k)
        except Exception as e:
            print('retry', e, file=sys.stderr); time.sleep(3 * 2 ** k)
    raise SystemExit('OSM API did not answer for %s' % fn)


files = []
for name, (lo0, lo1) in BANDS.items():
    la = LAT0
    while la < LAT1 - 1e-9:
        files += fetch(lo0, la, lo1, min(la + STEP, LAT1)); la += STEP
N, NT, WAYS, RELS = {}, {}, {}, {}
for fn in files:
    for el in ET.parse(fn).getroot():
        if el.tag == 'node':
            i = int(el.get('id')); N[i] = (float(el.get('lon')), float(el.get('lat')))
            t = {q.get('k'): q.get('v') for q in el.findall('tag')}
            if t.get('tourism') in STAY: NT[i] = t
        elif el.tag == 'way':
            WAYS[int(el.get('id'))] = ([int(q.get('ref')) for q in el.findall('nd')], {q.get('k'): q.get('v') for q in el.findall('tag')})
        elif el.tag == 'relation':
            RELS[int(el.get('id'))] = ([(m.get('type'), int(m.get('ref')), m.get('role')) for m in el.findall('member')], {q.get('k'): q.get('v') for q in el.findall('tag')})
print('downloaded', len(files), 'slices:', len(N), 'nodes,', len(WAYS), 'ways,', len(RELS), 'relations')

# the kinds the atlas has (nothing new is introduced by the strips)
HW = set()
for f in glob.glob(os.path.join(ROOT, 'data', 'vec', 'streets', '*_*.json')):
    HW |= {ft['properties'].get('hw') for ft in json.load(open(f))['features']}
WW = {ft['properties'].get('ww') for ft in json.load(open(os.path.join(ROOT, 'data', 'vec', 'water.json')))['features']}
HW.discard(None); WW.discard(None)


def num(v):
    try: f = float(str(v).replace(',', '.')); return int(f) if f == int(f) else f
    except Exception: return None


def props(i, d):
    return dict(id=i, **{k: v for k, v in d.items() if v is not None})


def line(nds): return [N[n] for n in nds if n in N]
def closed(nds): return len(nds) >= 4 and nds[0] == nds[-1]
out = dict(buildings=[], streets=[], landuse=[], water=[], stay=[]); skipped = 0
feat = lambda i, g, d: dict(type='Feature', properties=props(i, d), geometry=mapping(g))
for wid, (nds, t) in WAYS.items():
    c = line(nds)
    if len(c) < 2: continue
    if t.get('building') and t['building'] != 'no' and closed(nds) and len(c) >= 4:
        out['buildings'].append(feat('w%d' % wid, Polygon(c), dict(b=t['building'], lv=num(t.get('building:levels')), nm=t.get('name'))))
    if t.get('highway') in HW: out['streets'].append(feat('w%d' % wid, LineString(c), dict(hw=t['highway'], nm=t.get('name'))))
    if t.get('landuse') and closed(nds) and len(c) >= 4: out['landuse'].append(feat('w%d' % wid, Polygon(c), dict(lu=t['landuse'], nm=t.get('name'))))
    if t.get('waterway') in WW: out['water'].append(feat('w%d' % wid, LineString(c), dict(ww=t['waterway'], nm=t.get('name'))))
    if t.get('tourism') in STAY:
        p = (Polygon(c) if closed(nds) and len(c) >= 4 else LineString(c)).centroid
        out['stay'].append(feat('w%d' % wid, p, dict(cls=t['tourism'], nm=t.get('name'), st=t.get('stars'), rooms=num(t.get('rooms')), geom_src='way')))
for rid, (mem, t) in RELS.items():
    kind = 'buildings' if t.get('building') and t['building'] != 'no' else 'landuse' if t.get('landuse') else None
    if t.get('type') != 'multipolygon' or not kind: continue
    ws = [(r, role) for ty, r, role in mem if ty == 'way']
    if not ws or any(r not in WAYS or len(line(WAYS[r][0])) < len(WAYS[r][0]) for r, _ in ws): skipped += 1; continue
    outer = unary_union(list(polygonize(unary_union([LineString(line(WAYS[r][0])) for r, role in ws if role != 'inner']))))
    inner = [LineString(line(WAYS[r][0])) for r, role in ws if role == 'inner']
    g = outer.difference(unary_union(list(polygonize(unary_union(inner))))) if inner else outer
    if g.is_empty or g.geom_type not in ('Polygon', 'MultiPolygon'): skipped += 1; continue
    out[kind].append(feat('r%d' % rid, g, dict(b=t.get('building'), lv=num(t.get('building:levels')), nm=t.get('name')) if kind == 'buildings' else dict(lu=t['landuse'], nm=t.get('name'))))
for nid, t in NT.items():
    out['stay'].append(feat('n%d' % nid, Point(N[nid]), dict(cls=t['tourism'], nm=t.get('name'), st=t.get('stars'), rooms=num(t.get('rooms')), geom_src='node')))
for k, fs in out.items():
    json.dump(dict(type='FeatureCollection', source='OpenStreetMap contributors (ODbL 1.0), OSM API /api/0.6/map, %s' % time.strftime('%Y-%m-%d'),
                   bands=BANDS, lat=[LAT0, LAT1], features=fs), open(os.path.join(OUT, k + '.json'), 'w'), ensure_ascii=False)
print({k: len(v) for k, v in out.items()}, '| multipolygon relations left out (members outside the download):', skipped)
