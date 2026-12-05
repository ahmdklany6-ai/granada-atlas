"""Exercise 2.2 · a layered Photoshop base of the WHOLE Armilla air base and the five towns around it, at 1:2,500 (owner, 5 Dec 2026:
"put in the houses we talked about — the ones we said count as the present state — fix the metro (no metro in real life goes round
a roundabout), put the schools as dots or mark the school's polygon, give me the whole base and the towns around it").

Layers (bottom to top), one theme each, so they can be switched and recoloured in Photoshop:
  00 Fields                 OSM farmland / orchard / meadow
  01 Air base + fence       the base land (fill) and its fence line
  02 Industrial zone        OSM landuse industrial / commercial / retail
  03 Parks                  OSM parks and green landuse
  04 River + water          the Dílar, streams, canals, ponds
  05 Streets                every OSM street, cased; footpaths thin
  06 Buildings today        Catastro / OSM buildings
  07 Buildings by 2040      the projection "business as usual 2040" (every empty plot built as the plan in force allows; west_plan.py
                            BASELINE=1 DUMP_SOLIDS) — drawn exactly like today's buildings: the owner counts them as the present state.
                            Computed only for the west edge (Los Llanos, Las Gabias), where the plan's sectors were read.
  08 Metro                  OSM's planned southern extension (Armilla → Las Gabias), its curves eased to a rail radius instead of
                            turning on the road's corners and roundabouts (schematic), the existing Armilla stop and the terminus
  09 Schools                OSM school / kindergarten / college grounds as outlines; schools mapped only as a point: a dot
  10 School plot (proposal) the owner's school zone at the west corner
  11 Town names
Usage: python3 tools/ex22_pages/base_psd_2500.py <A1F.json> <schools_osm.json> <bau_solids.json> <site.json> <out dir>
  env DPI (100) FONT_DIR. Not part of the site or of the tests."""
import os, sys, json, math, glob
from PIL import Image, ImageDraw, ImageFont
if sys.argv[1] == '--psd':                              # step 2: the layered PSD and a flat JPEG from the layer PNGs
    from psd_tools import PSDImage
    from psd_tools.api.layers import PixelLayer
    from psd_tools.constants import Compression
    Image.MAX_IMAGE_PIXELS = None
    OUTD, DPI = sys.argv[2], float(sys.argv[3]); fs = sorted(glob.glob(os.path.join(OUTD, 'layers_png', '*.png')))
    W, H = Image.open(fs[0]).size; psd = PSDImage.new('RGB', (W, H), color=(255, 255, 255)); flat = Image.new('RGBA', (W, H), (255, 255, 255, 255))
    for f in fs:
        im = Image.open(f).convert('RGBA'); bb = im.getbbox()
        if not bb: continue
        flat.alpha_composite(im)
        psd.append(PixelLayer.frompil(im.crop(bb), psd, os.path.basename(f)[:-4].replace('_', ' '), bb[1], bb[0], Compression.RLE)); del im
    flat = flat.convert('RGB'); flat.save(os.path.join(OUTD, 'armilla_base_and_towns_1-2500_flat.jpg'), quality=88, dpi=(DPI, DPI))
    flat.resize((W // 6, H // 6), Image.LANCZOS).save(os.path.join(OUTD, 'preview_small.jpg'), quality=88); del flat
    psd.save(os.path.join(OUTD, 'armilla_base_and_towns_1-2500_layers.psd')); print('psd saved'); sys.exit(0)
from shapely.geometry import Polygon, LineString, Point, MultiPolygon, box, shape
from shapely.ops import unary_union, linemerge
from pyproj import Transformer

A1F, SCH, BAU, SITE, OUTD = sys.argv[1:6]
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
DPI = float(os.environ.get('DPI', 100)); SCALE = 2500.0
K = DPI / 25.4 * 1000.0 / SCALE                       # px per metre
SS = 2                                                  # supersampling
T4 = Transformer.from_crs(4326, 25830, always_xy=True)
BE = json.load(open(os.path.join(ROOT, 'data/vec/base_edge.json')))['features']
towns = [(f['properties']['nm'], Point(T4.transform(*f['geometry']['coordinates']))) for f in BE if f['properties'].get('k') == 'town']
A = json.load(open(A1F))
base = Polygon(A['base'][0][0]).buffer(0)
X0, Y0, X1, Y1 = unary_union([base] + [p.buffer(700) for _, p in towns]).bounds
X0, Y0, X1, Y1 = math.floor(X0 / 50) * 50, math.floor(Y0 / 50) * 50, math.ceil(X1 / 50) * 50, math.ceil(Y1 / 50) * 50
FR = box(X0, Y0, X1, Y1)
W, H = int(round((X1 - X0) * K)), int(round((Y1 - Y0) * K))
print('frame', X0, Y0, X1, Y1, '→', W, 'x', H, 'px at', DPI, 'dpi =', round(W / DPI * 25.4), 'x', round(H / DPI * 25.4), 'mm')
os.makedirs(os.path.join(OUTD, 'layers_png'), exist_ok=True)

def P(x, y, s=1): return ((x - X0) * K * s, (Y1 - y) * K * s)
def polys(g):
    if g is None or g.is_empty: return []
    if g.geom_type == 'Polygon': return [g]
    if hasattr(g, 'geoms'): return [q for h in g.geoms for q in polys(h)]
    return []
def lines(g):
    if g is None or g.is_empty: return []
    if g.geom_type == 'LineString': return [g]
    if g.geom_type == 'LinearRing': return [LineString(g.coords)]
    if hasattr(g, 'geoms'): return [q for h in g.geoms for q in lines(h)]
    return []

class Layer:
    """masks at SS× drawn per colour, composed to one RGBA image at 1×"""
    def __init__(s): s.parts = []
    def mask(s, col):
        m = Image.new('L', (W * SS, H * SS), 0); s.parts.append((col, m)); return ImageDraw.Draw(m)
    def image(s):
        out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        for col, m in s.parts:
            m1 = m.resize((W, H), Image.BOX)
            if len(col) == 4: m1 = m1.point(lambda v, a=col[3]: v * a // 255)
            out.alpha_composite(Image.merge('RGBA', [Image.new('L', (W, H), c) for c in col[:3]] + [m1]))
            del m
        return out

def fill_poly(d, q, v=255):
    q = q.intersection(FR.buffer(5))
    for p in polys(q):
        d.polygon([P(x, y, SS) for x, y in p.exterior.coords], fill=v)
        for r in p.interiors: d.polygon([P(x, y, SS) for x, y in r.coords], fill=0)
def stroke(d, g, w_m=None, w_px=None, v=255):
    w = max(1, int(round((w_px * SS) if w_px else (w_m * K * SS))))
    for l in lines(g.intersection(FR.buffer(20))):
        pts = [P(x, y, SS) for x, y in l.coords]
        if len(pts) > 1: d.line(pts, fill=v, width=w, joint='curve')
        if w > 3:
            r = w / 2
            for x, y in (pts[0], pts[-1]): d.ellipse([x - r, y - r, x + r, y + r], fill=v)
def outline(d, q, w_px, v=255):
    for p in polys(q.intersection(FR.buffer(5))):
        for r in [p.exterior] + list(p.interiors): stroke(d, LineString(r.coords), w_px=w_px, v=v)

def tiles(kind):                                        # OSM tiles in data/vec (lon/lat), 1 km × 1 km
    out = []
    for f in glob.glob(os.path.join(ROOT, 'data/vec', kind, '*_*.json')):
        try: tx, ty = map(int, os.path.basename(f)[:-5].split('_'))
        except ValueError: continue
        if tx * 1000 > X1 + 1000 or (tx + 1) * 1000 < X0 - 1000 or ty * 1000 > Y1 + 1000 or (ty + 1) * 1000 < Y0 - 1000: continue
        for ft in json.load(open(f))['features']:
            try: g = shape(ft['geometry'])
            except Exception: continue
            g = shapely_tf(g)
            if g.intersects(FR): out.append((g, ft['properties']))
    return out
import shapely
def shapely_tf(g): return shapely.transform(g, lambda a: __import__('numpy').column_stack(T4.transform(a[:, 0], a[:, 1])))

Image.MAX_IMAGE_PIXELS = None
def add_layer(name, im, visible=True):                 # each layer to a PNG at once; the PSD is built from them afterwards
    print('layer', name, im.getbbox(), flush=True)
    im.save(os.path.join(OUTD, 'layers_png', name.split(' (')[0].replace(' ', '_').replace('+', 'and') + '.png'), compress_level=6)
def done(name, lay, visible=True):
    add_layer(name, lay.image(), visible); lay.parts = []

# ---- 00 fields
lu = tiles('landuse')
L0 = Layer(); d = L0.mask((244, 242, 230)); d2 = L0.mask((226, 222, 204))
for g, p in lu:
    if p.get('lu') in ('farmland', 'orchard', 'meadow', 'farmyard', 'plant_nursery', 'allotments', 'greenfield'):
        for q in polys(g): fill_poly(d, q.difference(base))
for g, p in lu:
    if p.get('lu') in ('farmland', 'orchard', 'meadow'):
        for q in polys(g): outline(d2, q.difference(base), 1)
done('00 Fields', L0)
# ---- 01 the base and its fence
L1 = Layer(); fill_poly(L1.mask((239, 238, 234)), base); stroke(L1.mask((58, 58, 58)), LineString(base.exterior.coords), w_px=2.2)
done('01 Air base + fence', L1)
# ---- 02 industrial
L2 = Layer(); d = L2.mask((217, 207, 196)); d2 = L2.mask((140, 129, 122))
for g, p in lu:
    if p.get('lu') in ('industrial', 'commercial', 'retail'):
        for q in polys(g): fill_poly(d, q.difference(base)); outline(d2, q.difference(base), 1.2)
done('02 Industrial zone', L2)
# ---- 03 parks
L3 = Layer(); d = L3.mask((220, 227, 204)); d2 = L3.mask((166, 180, 140))
green = [g for g, p in tiles('parks')] + [g for g, p in lu if p.get('lu') in ('grass', 'recreation_ground', 'village_green', 'forest', 'cemetery')]
for g in green:
    for q in polys(g): fill_poly(d, q.difference(base)); outline(d2, q.difference(base), 1.2)
done('03 Parks', L3)
# ---- 04 water
L4 = Layer(); dpoly = L4.mask((201, 216, 224)); dl = L4.mask((143, 176, 194))
WW = {'river': 9.0, 'canal': 4.0, 'stream': 3.0, 'ditch': 1.6, 'drain': 1.6}
for w in A['water']:
    for r in w['r']:
        if len(r) < 2: continue
        g = LineString(r)
        if not g.intersects(FR): continue
        if w.get('ww') in WW: stroke(dl, g, w_m=WW[w['ww']])
        elif w.get('ww') is None and len(r) > 3 and r[0] == r[-1]: fill_poly(dpoly, Polygon(r).buffer(0))
done('04 River + water', L4)
# ---- 05 streets
SW = {'motorway': 24, 'trunk': 20, 'primary': 15, 'secondary': 12, 'tertiary': 10, 'motorway_link': 8, 'trunk_link': 8, 'primary_link': 8,
      'secondary_link': 7, 'tertiary_link': 7, 'residential': 7.5, 'unclassified': 7, 'living_street': 6, 'service': 4.5, 'pedestrian': 5,
      'track': 3.5, 'footway': 2.2, 'path': 1.8, 'cycleway': 2.4, 'steps': 2.0}
L5 = Layer(); dc = L5.mask((181, 179, 173)); df = L5.mask((255, 255, 255))
SL = [(LineString(r), s['hw']) for s in A['streets'] if s.get('hw') in SW for r in s['r'] if len(r) > 1]
SL = [(g, hw) for g, hw in SL if g.intersects(FR)]
for g, hw in sorted(SL, key=lambda t: SW[t[1]]): stroke(dc, g, w_m=SW[hw] + 2.0 / K * 1.0)
for g, hw in sorted(SL, key=lambda t: SW[t[1]]): stroke(df, g, w_m=SW[hw])
done('05 Streets', L5)
# ---- 06 buildings today
def bldg_layer(name, geoms):
    L_ = Layer(); d = L_.mask((228, 226, 220)); d2 = L_.mask((94, 94, 94))
    for q in geoms: fill_poly(d, q)
    for q in geoms: outline(d2, q, 1.0)
    done(name, L_)
B = []
for b in A['buildings']:
    for p in b['r']:
        try: q = Polygon(p[0], p[1:]).buffer(0)
        except Exception: continue
        if q.intersects(FR): B.append(q)
bldg_layer('06 Buildings today', B)
# ---- 07 the projection to 2040 (drawn like today's buildings)
BA = [Polygon(o['r']).buffer(0) for o in json.load(open(BAU))]
bldg_layer('07 Buildings by 2040 (plan in force)', [q for q in BA if q.intersects(FR)])
# ---- 08 metro: the planned extension, its corners eased to a rail curve
SM = json.load(open(os.path.join(ROOT, 'data/vec/south_metro.json')))['features']
trk = LineString([T4.transform(*c) for f in SM if f['properties'].get('k') == 'track' for c in f['geometry']['coordinates']])
def fillet(line, R=float(os.environ.get('METRO_R', 150)), tol=float(os.environ.get('METRO_TOL', 35))):
    pts = list(line.simplify(tol).coords); out = [pts[0]]
    for i in range(1, len(pts) - 1):
        a, b, c = pts[i - 1], pts[i], pts[i + 1]
        u = (a[0] - b[0], a[1] - b[1]); v = (c[0] - b[0], c[1] - b[1]); lu_, lv = math.hypot(*u), math.hypot(*v)
        if lu_ < 1 or lv < 1: continue
        u = (u[0] / lu_, u[1] / lu_); v = (v[0] / lv, v[1] / lv)
        th = math.acos(max(-1, min(1, u[0] * v[0] + u[1] * v[1])))          # the inner angle
        turn = math.pi - th
        if turn < math.radians(6): out.append(b); continue
        t = min(R * math.tan(turn / 2), lu_ * 0.9 if i > 1 else lu_, lv * 0.9 if i < len(pts) - 2 else lv); r = t / math.tan(turn / 2)
        p1 = (b[0] + u[0] * t, b[1] + u[1] * t); p2 = (b[0] + v[0] * t, b[1] + v[1] * t)
        bis = (u[0] + v[0], u[1] + v[1]); lb = math.hypot(*bis); bis = (bis[0] / lb, bis[1] / lb)
        cen = (b[0] + bis[0] * r / math.sin(th / 2), b[1] + bis[1] * r / math.sin(th / 2))
        a1 = math.atan2(p1[1] - cen[1], p1[0] - cen[0]); a2 = math.atan2(p2[1] - cen[1], p2[0] - cen[0])
        da = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi; n = max(4, int(abs(da) / math.radians(4)))
        out += [(cen[0] + r * math.cos(a1 + da * k_ / n), cen[1] + r * math.sin(a1 + da * k_ / n)) for k_ in range(n + 1)]
    out.append(pts[-1]); return LineString(out)
trk2 = fillet(trk)
stops = [(f['properties'].get('nm'), Point(T4.transform(*f['geometry']['coordinates']))) for f in SM if f['geometry']['type'] == 'Point']
L8 = Layer(); stroke(L8.mask((153, 43, 42)), trk2, w_m=4.5)
dw_ = L8.mask((255, 255, 255)); dr_ = L8.mask((153, 43, 42))
for nm, p in stops:
    q = trk2.interpolate(trk2.project(p)); x, y = P(q.x, q.y, SS); r = 9 * K * SS
    dr_.ellipse([x - r - 2.2 * SS, y - r - 2.2 * SS, x + r + 2.2 * SS, y + r + 2.2 * SS], fill=255); dw_.ellipse([x - r, y - r, x + r, y + r], fill=255)
L8.parts = [L8.parts[0], L8.parts[2], L8.parts[1]]
done('08 Metro (planned extension, schematic curves)', L8)
json.dump(dict(type='Feature', properties=dict(note='OSM planned southern metro extension, corners eased to R≈150 m (schematic, ours)'),
               geometry=dict(type='LineString', coordinates=[[round(x, 1), round(y, 1)] for x, y in trk2.coords])), open(os.path.join(OUTD, 'metro_eased_25830.geojson'), 'w'))
# ---- 09 schools: grounds as outlines, points as dots
S = json.load(open(SCH))['elements']
grounds, dots = [], []
for e in S:
    if e['type'] == 'way' and e.get('geometry') and len(e['geometry']) > 3:
        grounds.append(Polygon([T4.transform(c['lon'], c['lat']) for c in e['geometry']]).buffer(0))
    elif e['type'] == 'relation':
        outer = [Polygon([T4.transform(c['lon'], c['lat']) for c in m['geometry']]) for m in e.get('members', []) if m.get('role') == 'outer' and m.get('geometry') and len(m['geometry']) > 3]
        if outer: grounds.append(unary_union([q.buffer(0) for q in outer]))
    elif e['type'] == 'node': dots.append(Point(T4.transform(e['lon'], e['lat'])))
for f in json.load(open(os.path.join(ROOT, 'data/vec/fac_education.json')))['features']:
    if f['properties'].get('cls') in ('school', 'early_years', 'college', 'university'):
        p = Point(T4.transform(*f['geometry']['coordinates']))
        if FR.contains(p) and not any(g.buffer(30).contains(p) for g in grounds) and not any(p.distance(q) < 30 for q in dots): dots.append(p)
L9 = Layer(); d = L9.mask((232, 201, 193)); d2 = L9.mask((153, 43, 42))
for g in grounds: fill_poly(d, g); outline(d2, g, 2.0)
for p in dots:
    if not FR.contains(p): continue
    x, y = P(p.x, p.y, SS); r = 7 * K * SS; d2.ellipse([x - r, y - r, x + r, y + r], fill=255)
done('09 Schools (OSM, dots where only a point is mapped)', L9)
print('schools:', len([g for g in grounds if g.intersects(FR)]), 'grounds,', len([p for p in dots if FR.contains(p)]), 'dots')
# ---- 10 the owner's school plot (proposal)
SITEJ = json.load(open(SITE)); sz = SITEJ['zones']['school']
sq = Polygon(sz if not isinstance(sz[0][0], list) else sz[0]).buffer(0)
L10 = Layer(); fill_poly(L10.mask((232, 201, 193, 170)), sq); outline(L10.mask((153, 43, 42)), sq, 2.4)
done('10 School plot (proposal)', L10)
# ---- 11 town names
FD = os.environ.get('FONT_DIR', '')
def font(sz):
    for nm in ('IBMPlexSans-SemiBold.ttf', 'IBMPlexSans-Medium.ttf', 'IBMPlexSans-Regular.ttf'):
        f = os.path.join(FD, nm)
        if os.path.exists(f): return ImageFont.truetype(f, sz)
    return ImageFont.load_default()
L11 = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L11)
f = font(int(70 * K)); sp = int(14 * K)
names = towns + [('ARMILLA AIR BASE', base.representative_point())]
for nm, p in names:
    if not FR.contains(p): continue
    x, y = P(p.x, p.y); t = ' '.join(nm.upper()) if nm != 'ARMILLA AIR BASE' else ' '.join(nm)
    d.text((x, y), t, font=f, fill=(90, 90, 88, 255), anchor='mm', stroke_width=int(5 * K), stroke_fill=(255, 255, 255, 220))
add_layer('11 Town names', L11); del L11

# ---- the PSD (bottom first) and a flat preview, in a fresh process (a 400 MB PSD needs the memory)
open(os.path.join(OUTD, 'README.txt'), 'w').write(
    'Armilla air base and the five towns around it (Armilla, Churriana de la Vega, Las Gabias, Alhendín, Ogíjares)\n'
    'Scale 1:2,500 at %d dpi (print at 100%% for 1:2,500): %d x %d px = %d x %d mm. EPSG:25830, frame %d,%d - %d,%d.\n'
    'Layers: fields, base + fence, industrial, parks, water, streets, buildings today, buildings by 2040 (projection of the plan in\n'
    'force, west edge only, drawn like today), metro (OSM planned extension, curves eased to R~150 m: schematic), schools (OSM grounds;\n'
    'a dot where only a point is mapped), the owner\'s school plot (proposal), town names.\n'
    'Sources: OpenStreetMap contributors (ODbL 1.0); D. G. del Catastro (buildings); the 2040 projection is ours (an estimate).\n'
    % (DPI, W, H, round(W / DPI * 25.4), round(H / DPI * 25.4), X0, Y0, X1, Y1))
print('layers written', OUTD, '- building the PSD', flush=True)
os.execv(sys.executable, [sys.executable, os.path.abspath(__file__), '--psd', OUTD, str(DPI)])   # a fresh process: the drawing memory is freed
