"""Presentation · a district of Granada outlined in the studio red on the A1 plan (owner, 28–29 Nov 2026: "give us our base map with the
Albaicín marked in red"; "mark the Realejo in red on our base map", "do not mark the Alhambra with the quarter").
  albaicin   the barrio "Albaicín" as OpenStreetMap has it (data/vec/admin.json), its whole administrative outline (it runs up the
             Darro valley towards the Sacromonte).
  realejo    the historic Realejo, where the Jewish quarter stood; its limits are not known exactly. Drawn as the built-up part of
             the barrio "San Matías - Realejo" north of the Genil and west of the Alhambra, without the Alhambra hill: the edge
             of the buildings (OpenStreetMap), smoothed. An approximation, to be said so wherever it is shown.
Usage: python3 tools/ex22_pages/district_outline.py <albaicin|realejo> <frame.json> <plan.png> <out.png>
  env EXTRA_OUTLINE=<feature.geojson>: a second outline in the same red (e.g. the Alhambra, OSM way 92528618).
  env POINT="lon,lat,LABEL": a red dot with its name (e.g. the Alhambra).
  env A1=1: also <out>_A1.pdf, the map over the whole A1 page (the plan must have the page's proportions).
Not part of the site or of the tests."""
import os, sys, json, glob
import numpy as np
from PIL import Image, ImageDraw
from shapely.geometry import shape, Point, Polygon, box
from shapely.ops import unary_union
from shapely import transform as st_
from pyproj import Transformer
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _bw
Image.MAX_IMAGE_PIXELS = None

WHICH, FRM, SRC, OUT = sys.argv[1:5]
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
T = Transformer.from_crs(4326, 25830, always_xy=True)
to = lambda g: st_(g, lambda c: np.column_stack(T.transform(c[:, 0], c[:, 1])))
X0, Y0, X1, Y1 = json.load(open(FRM))['frame']
im = Image.open(SRC).convert('RGB'); RES = (X1 - X0) / im.width; k = 2.1167 / RES
RED = tuple(int(_bw._P['red'][i:i + 2], 16) for i in (1, 3, 5))
admin = json.load(open(os.path.join(ROOT, 'data', 'vec', 'admin.json')))['features']
barrio = lambda name: to(shape([f for f in admin if f['properties'].get('name') == name and f['properties'].get('kind') == 'barrio'][0]['geometry'])).buffer(0)
biggest = lambda g: max(g.geoms, key=lambda p: p.area) if g.geom_type == 'MultiPolygon' else g

if WHICH == 'albaicin':
    g = barrio('Albaicín'); title = 'Albaicín'
elif WHICH == 'realejo':
    g = barrio('San Matías - Realejo'); title = 'Realejo'
    genil = unary_union([to(shape(w['geometry'])) for w in json.load(open(os.path.join(ROOT, 'data', 'vec', 'water.json')))['features']
                         if 'Genil' in (w['properties'].get('nm') or '') and w['geometry']['type'] in ('LineString', 'MultiLineString')])
    cut = g.difference(genil.buffer(25)); pc = Point(*T.transform(-3.5935, 37.1720))          # the part north of the river
    north = [p for p in getattr(cut, 'geoms', [cut]) if p.distance(pc) < 50][0]
    north = north.intersection(box(0, 0, T.transform(-3.5885, 37.17)[0], 1e8))               # west of the Alhambra
    hill = Polygon([T.transform(*p) for p in [(-3.5945, 37.1790), (-3.5800, 37.1790), (-3.5800, 37.1735), (-3.5905, 37.1738), (-3.5932, 37.1752)]])
    north = north.difference(hill)                                                             # the Alhambra hill is not the quarter
    bx0, by0, bx1, by1 = north.bounds; bl = []
    for f in glob.glob(os.path.join(ROOT, 'data', 'vec', 'buildings', '*_*.json')):
        tx, ty = (int(v) * 1000 for v in os.path.basename(f)[:-5].split('_'))
        if tx + 1000 < bx0 or tx > bx1 or ty + 1000 < by0 or ty > by1: continue
        bl += [b for b in (to(shape(ft['geometry'])).buffer(0) for ft in json.load(open(f))['features']) if b.intersects(north)]
    built = unary_union(bl).buffer(45).buffer(-35)
    g = biggest(biggest(built.intersection(north).buffer(0)).buffer(70).buffer(-70).intersection(north).simplify(5))
else:
    raise SystemExit('albaicin or realejo')
if os.environ.get('EXTRA_OUTLINE'):   # owner, 29 Nov: "on the Albaicín map, mark the Alhambra too" — a GeoJSON feature (lon/lat), same red line
    extra = to(shape(json.load(open(os.environ['EXTRA_OUTLINE']))['geometry'])).buffer(0)
    EXTRA = extra
else: EXTRA = None
d = ImageDraw.Draw(im)
for p in ([g] if g.geom_type == 'Polygon' else list(g.geoms)):
    pts = [((x - X0) / RES, (Y1 - y) / RES) for x, y in p.exterior.coords]
    d.line(pts + [pts[1]], fill=RED, width=max(2, int(round(9 * k * float(os.environ.get('LINE_W', 1))))), joint='curve')   # LINE_W: thicker for slides
for p in (([EXTRA] if EXTRA.geom_type == 'Polygon' else list(EXTRA.geoms)) if EXTRA is not None else []):
    pts = [((x - X0) / RES, (Y1 - y) / RES) for x, y in p.exterior.coords]
    d.line(pts + [pts[1]], fill=RED, width=max(2, int(round(9 * k * float(os.environ.get('LINE_W', 1))))), joint='curve')
if os.environ.get('POINT'):   # owner, 29 Nov: "just put a dot and write Alhambra": POINT="lon,lat,LABEL" — a red dot and its name
    from PIL import ImageFont
    plon, plat, plab = os.environ['POINT'].split(',', 2); qx, qy = T.transform(float(plon), float(plat))
    X, Y = (qx - X0) / RES, (Y1 - qy) / RES; LW = float(os.environ.get('LINE_W', 1)); r = 16 * k * LW
    d.ellipse([X - r, Y - r, X + r, Y + r], fill=RED, outline=(255, 255, 255), width=max(2, int(4 * k * LW)))
    FD = os.environ.get('FONT_DIR', '')
    f = ImageFont.truetype(os.path.join(FD, 'IBMPlexSans-SemiBold.ttf') if FD else '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', int(46 * k * LW))
    xx = X + r + 14 * k * LW; sp = 4 * k * LW
    for ch in ('' if os.environ.get('POINT_NOLABEL') == '1' else plab):
        d.text((xx, Y), ch, font=f, fill=RED, anchor='lm', stroke_width=int(6 * k * LW), stroke_fill=(255, 255, 255)); xx += d.textlength(ch, font=f) + sp
im.save(OUT, optimize=True)
print('written', OUT, '| %s: %.2f km² inside the line' % (title, g.area / 1e6))
if os.environ.get('A1') == '1':
    from a1pdf import save_a1
    save_a1(im, os.path.splitext(OUT)[0] + '_A1.pdf', title=title + ' on the plan of Granada, 1:25,000',
            preview=os.path.join(os.path.dirname(OUT), '_' + os.path.splitext(os.path.basename(OUT))[0] + '_preview.jpg'))
    print('written', os.path.splitext(OUT)[0] + '_A1.pdf')
