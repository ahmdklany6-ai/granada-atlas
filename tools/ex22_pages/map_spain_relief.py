"""Presentation maps 1a / 1b in the graphic language of the A1 drawn plan (base_plan.py, v4: light grey relief, black lines,
white rivers, IBM Plex Sans) — owner, 28 Nov 2026: "make them in the same graphic style and colours".
1a: Spain with its provinces; the province of Granada outlined in the studio red, the municipality of Granada solid red.
1b: the province of Granada with its municipalities; the municipality of Granada solid red.
Relief: Mapzen/AWS Terrain Tiles (terrarium; SRTM, ETOPO1 and others; public, attribution "Terrain Tiles, Mapzen / AWS
Open Data"), cached in <out>/terrain_z<z>/. Rivers: Natural Earth 10m rivers + Europe supplement (public domain).
Boundaries: es-atlas 0.6.0 (IGN, CC BY 4.0); neighbours: world-atlas 2.0.2 (Natural Earth). All simplified.
Usage: python3 tools/ex22_pages/map_spain_relief.py <es-atlas pkg> <world-atlas pkg> <natural-earth dir> <out dir>
  env FONT_DIR (IBM Plex Sans TTFs), SCALE (px per slide unit, default 2 → 3840 x 2160); CONTOURS=1, RIVERS=1 to draw them
  (off by default since the owner's note of 28 Nov 2026).
  PAGE=A1 (owner, 29 Nov: "every map on A1, no frame, the map over the whole page"): the same two maps on an A1 landscape page
  (9933 x 7016 px, 300 dpi), the map to every edge; frames chosen for the page's proportions, every size as on the slide relative
  to the page's width, the relief computed on a grid of the slide's fineness and enlarged; neighbouring provinces named where
  they show. Writes <out>/<name>_A1.pdf and a small preview.
Not part of the site or of the tests."""
import os, sys, json, math, io, urllib.request
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
from shapely.geometry import shape, box
from shapely.ops import unary_union, transform
from pyproj import Transformer
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from map_spain_granada_topo import topo
import _bw

ES, WA, NE, OUT = sys.argv[1:5]
os.makedirs(OUT, exist_ok=True)
FD = os.environ.get('FONT_DIR', '')
PAGE = os.environ.get('PAGE')
if PAGE == 'A1': W, H = 9933, 7016; K = W / 1920; RG = 3             # RG: the relief is computed on a grid 3 times coarser, then enlarged
else: K = float(os.environ.get('SCALE', 2)); W, H = int(1920 * K), int(1080 * K); RG = 1
RED = tuple(int(_bw._P['red'][i:i + 2], 16) for i in (1, 3, 5))      # #992B2A
INK = (20, 20, 20)
T30 = Transformer.from_crs(4326, 25830, always_xy=True).transform
INV = Transformer.from_crs(25830, 4326, always_xy=True).transform
fix = lambda g: g if g.is_valid else g.buffer(0)

es = topo(os.path.join(ES, 'es', 'municipalities.json'))
wa = topo(os.path.join(WA, 'countries-50m.json'))
CANARY = ('35', '38')
prov = [(i, n, fix(transform(T30, g))) for i, n, g in es['provinces'] if i not in CANARY]
muni18 = [(i, n, fix(transform(T30, g))) for i, n, g in es['municipalities'] if i.startswith('18')]
gr_prov = [g for i, n, g in prov if i == '18'][0]
gr_muni = [g for i, n, g in muni18 if i == '18087'][0]
spain = unary_union([g for i, n, g in prov])
NB = ('Portugal', 'France', 'Andorra', 'Morocco', 'Algeria')
nb = unary_union([fix(transform(T30, g)).intersection(box(-900000, 3400000, 1700000, 5300000)) for i, n, g in wa['countries'] if n in NB])
land = unary_union([spain, nb])
rivers = []
for f in ('ne_10m_rivers_lake_centerlines.geojson', 'ne_10m_rivers_europe.geojson'):
    for ft in json.load(open(os.path.join(NE, f)))['features']:
        g = shape(ft['geometry']); b = g.bounds
        if b[2] < -11 or b[0] > 5 or b[3] < 34.5 or b[1] > 44.5: continue
        rivers.append((transform(T30, g), ft['properties'].get('scalerank', 6), ft['properties'].get('name') or ''))


def terrain(z, lon0, lat0, lon1, lat1):
    """terrarium tiles → (elevation array, function lon,lat → array px)"""
    n = 2 ** z
    tx = lambda lon: (lon + 180) / 360 * n
    ty = lambda lat: (1 - np.arcsinh(np.tan(np.radians(lat))) / np.pi) / 2 * n
    x0, x1, y0, y1 = int(tx(lon0)), int(tx(lon1)), int(ty(lat1)), int(ty(lat0))
    cache = os.path.join(OUT, 'terrain_z%d' % z); os.makedirs(cache, exist_ok=True)
    A = np.zeros(((y1 - y0 + 1) * 256, (x1 - x0 + 1) * 256), np.float32)
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            p = os.path.join(cache, '%d_%d.png' % (x, y))
            if not os.path.exists(p):
                u = 'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/%d/%d/%d.png' % (z, x, y)
                open(p, 'wb').write(urllib.request.urlopen(u, timeout=60).read())
            a = np.asarray(Image.open(p).convert('RGB'), np.float32)
            A[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
    return A, (lambda lon, lat: ((tx(lon) - x0) * 256, (ty(lat) - y0) * 256))


def fitter(bounds):
    x0, y0, x1, y1 = bounds; s = min(W / (x1 - x0), H / (y1 - y0))
    ox = (W - (x1 - x0) * s) / 2; oy = (H - (y1 - y0) * s) / 2
    return (lambda x, y: (ox + (x - x0) * s, oy + (y1 - y) * s)), (lambda X, Y: (x0 + (X - ox) / s, y1 - (Y - oy) / s)), s


def relief(f, finv, s, z, contour_m):
    """the base_plan.py v4 ground: light greys by height, a soft hillshade, thin contours"""
    Y, X = np.mgrid[0:H // RG, 0:W // RG].astype(np.float64)
    if RG > 1: X = (X + 0.5) * RG - 0.5; Y = (Y + 0.5) * RG - 0.5
    ex, ny = finv(X, Y)
    lon, lat = INV(ex, ny)
    bb = (np.nanmin(lon) - .3, np.nanmin(lat) - .3, np.nanmax(lon) + .3, np.nanmax(lat) + .3)
    A, tp = terrain(z, *bb)
    px, py = tp(lon, lat)
    dem = ndimage.map_coordinates(A, [py, px], order=1, mode='nearest').astype(np.float32)
    dem = np.maximum(dem, 0)
    mpp = RG / s                                                  # metres per pixel of this grid
    gy, gx = np.gradient(ndimage.gaussian_filter(dem, 1.2), mpp)
    az, alt = math.radians(315), math.radians(45)
    slope = np.arctan(np.hypot(gx, gy) * 1.6); aspect = np.arctan2(-gx, gy)
    shade = np.clip(np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - aspect), 0, 1)
    GREYS = np.array([226, 233, 239, 244, 248, 252], float)       # base_plan.py LIGHTER=1, low ground darker → high lighter
    t = np.clip(dem / 2400, 0, 1) * (len(GREYS) - 1)
    base = np.interp(t, np.arange(len(GREYS)), GREYS)
    img = base * (0.84 + 0.16 * shade)
    # contours
    lv = np.floor(ndimage.gaussian_filter(dem, 1.5) / contour_m)
    edge = (lv != np.roll(lv, 1, 0)) | (lv != np.roll(lv, 1, 1))
    if os.environ.get('CONTOURS') == '1': img = np.where(edge & (dem > 0), img * 0.86, img)   # owner: no contours on these maps
    if RG > 1: img = np.asarray(Image.fromarray(img.astype(np.float32), 'F').resize((W, H), Image.BICUBIC), np.float32)
    return img


def draw_lines(d, g, f, fill, w):
    gs = [g] if g.geom_type in ('Polygon', 'LineString') else list(getattr(g, 'geoms', []))
    for p in gs:
        rs = [p.exterior] + list(p.interiors) if p.geom_type == 'Polygon' else [p] if p.geom_type == 'LineString' else []
        for r in rs:
            c = [f(x, y) for x, y in r.coords]
            if len(c) > 1: d.line(c, fill=fill, width=max(1, int(w)), joint='curve')


def fill_poly(d, g, f, fill):
    for p in ([g] if g.geom_type == 'Polygon' else [q for q in getattr(g, 'geoms', []) if q.geom_type == 'Polygon']):
        d.polygon([f(x, y) for x, y in p.exterior.coords], fill=fill)
        if isinstance(fill, int):   # masks: cut the holes
            for r in p.interiors: d.polygon([f(x, y) for x, y in r.coords], fill=0)


def mask_of(g, f):
    m = Image.new('L', (W, H), 0); fill_poly(ImageDraw.Draw(m), g, f, 255); return np.asarray(m) > 0


fnt = lambda b, sz: ImageFont.truetype(os.path.join(FD, 'IBMPlexSans-SemiBold.ttf' if b else 'IBMPlexSans-Regular.ttf') if FD else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', int(sz * K))


def label(d, x, y, s, sz, fill=INK, bold=True, spacing=0.12, halo=True):
    """capitals with letter spacing and a white halo, as on the A1 plan"""
    f = fnt(bold, sz); sp = sz * K * spacing
    w = sum(d.textlength(ch, font=f) for ch in s) + sp * (len(s) - 1); cx = x - w / 2
    for ch in s:
        if halo: d.text((cx, y), ch, font=f, fill=(255, 255, 255), anchor='lm', stroke_width=int(5 * K), stroke_fill=(255, 255, 255))
        cx += d.textlength(ch, font=f) + sp
    cx = x - w / 2
    for ch in s: d.text((cx, y), ch, font=f, fill=fill, anchor='lm'); cx += d.textlength(ch, font=f) + sp


def scalebar(d, s, km, step):
    if os.environ.get('NO_SCALE') == '1': return            # owner, 29 Nov: no scale bar on the 16:9 slides
    n = int(km / step); w = step * 1000 * s; x = W - 70 * K - n * w; y = H - 70 * K
    d.rectangle([x - 18 * K, y - 22 * K, x + n * w + 46 * K, y + 40 * K], fill=(255, 255, 255))
    for k in range(n): d.rectangle([x + k * w, y, x + (k + 1) * w, y + 7 * K], fill=INK if k % 2 == 0 else (255, 255, 255), outline=INK, width=max(1, int(K)))
    for k in range(n + 1): d.text((x + k * w, y + 22 * K), f'{int(k * step)}' + (' km' if k == n else ''), font=fnt(False, 15), fill=INK, anchor='mm')


def label_fits(d, x, y, s, sz, bold, spacing, m=40):
    """the label centred on (x, y), moved inside the page if it sticks out; None when it cannot fit"""
    f = fnt(bold, sz); hw = (sum(d.textlength(ch, font=f) for ch in s) + sz * K * spacing * (len(s) - 1)) / 2 + m * K
    if 2 * hw > W: return None
    return min(max(x, hw), W - hw), min(max(y, (m + sz) * K), H - (m + sz) * K)


def make(name, bounds, z, contour_m, draw_fn, focus=None):
    global PAGEBOX
    f, finv, s = fitter(bounds); PAGEBOX = box(*finv(0, H), *finv(W, 0))
    g = relief(f, finv, s, z, contour_m)
    on_land = mask_of(land, f)
    in_spain = mask_of(spain, f)
    img = np.where(on_land, g, 255.0)                              # the sea white, as the plan's lightest tone
    img = np.where(on_land & ~in_spain, 255 - (255 - img) * 0.45, img)   # other countries fainter, Spain carries the relief
    if focus is not None: img = np.where(on_land & ~mask_of(focus, f), 255 - (255 - img) * 0.55, img)   # 1b: around the province fainter
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), 'L').convert('RGB')
    d = ImageDraw.Draw(im, 'RGBA')
    draw_fn(im, d, f, s)
    if PAGE == 'A1':
        from a1pdf import save_a1
        save_a1(im, os.path.join(OUT, name + '_A1.pdf'), title=name, preview=os.path.join(OUT, '_' + name + '_A1_preview.jpg'))
        print('written', name + '_A1.pdf', im.size, '| scale on A1 about 1 :', f'{round(1 / s / (0.0254 / 300), -3):,.0f}'); return
    im.save(os.path.join(OUT, name + '.png'), optimize=True)
    im.save(os.path.join(OUT, name + '.pdf'), resolution=96 * K)
    print('written', name, im.size)


def rivers_on(d, f, s, min_w):
    if os.environ.get('RIVERS') != '1': return   # owner (28 Nov): no rivers on these maps
    for g, rank, nm in sorted(rivers, key=lambda r: -r[1]):
        w = max(min_w, (11 - rank) * 0.55) * K
        draw_lines(d, g, f, (110, 110, 110, 255), w + 2.2 * K)     # grey edge
    for g, rank, nm in sorted(rivers, key=lambda r: -r[1]):
        w = max(min_w, (11 - rank) * 0.55) * K
        draw_lines(d, g, f, (255, 255, 255, 255), w)               # bright white water, as on the plan


def spain_map(im, d, f, s):
    rivers_on(d, f, s, 1.2)
    # province of Granada: a faint red tint over the relief
    tint = Image.new('RGBA', (W, H), (0, 0, 0, 0)); fill_poly(ImageDraw.Draw(tint), gr_prov, f, RED + (38,)); im.paste(Image.alpha_composite(im.convert('RGBA'), tint).convert('RGB'))
    d = ImageDraw.Draw(im, 'RGBA')
    for i, n, g in prov: draw_lines(d, g, f, (70, 70, 70, 255), 1.1 * K)
    draw_lines(d, nb.boundary, f, (150, 150, 150, 255), 1 * K)
    draw_lines(d, spain, f, INK + (255,), 2.2 * K)
    fill_poly(d, gr_muni, f, RED + (255,))
    draw_lines(d, gr_prov, f, RED + (255,), 3.2 * K)
    for n, (lon, lat) in (('PORTUGAL', (-8.55, 39.6) if PAGE == 'A1' else (-8.2, 39.6)), ('FRANCE', (1.2, 43.9)), ('MOROCCO', (-4.6, 35.15)), ('ALGERIA', (-0.3, 35.5))):
        x, y = f(*T30(lon, lat)); label(d, x, y, n, 22, (110, 110, 110), False, 0.18)
    for n, (lon, lat) in (('ATLANTIC OCEAN', (-11.4, 41.5) if PAGE == 'A1' else (-12.0, 41.5)), ('MEDITERRANEAN SEA', (3.6, 38.6))):
        x, y = f(*T30(lon, lat)); label(d, x, y, n, 18, (130, 130, 130), False, 0.22, halo=False)
    x, y = f(*T30(-3.7, 40.2)); label(d, x, y, 'SPAIN', 46, INK, True, 0.2)
    x, y = f(*T30(-2.55, 36.5)); label(d, x, y, 'GRANADA', 24, RED, True, 0.14)
    scalebar(d, s, 200, 100)


def province_map(im, d, f, s):
    rivers_on(d, f, s, 1.6)
    for i, n, g in muni18: draw_lines(d, g, f, (110, 110, 110, 255), 1 * K)
    for i, n, g in prov:
        if i != '18': draw_lines(d, g, f, (70, 70, 70, 255), 1.4 * K)
    draw_lines(d, spain, f, INK + (255,), 2.2 * K)
    fill_poly(d, gr_muni, f, RED + (255,))
    draw_lines(d, gr_prov, f, RED + (255,), 4 * K)
    if PAGE == 'A1':   # the page has other proportions: each neighbouring province is named on the part of it that shows
        for code, n in (('23', 'JAÉN'), ('14', 'CÓRDOBA'), ('29', 'MÁLAGA'), ('04', 'ALMERÍA'), ('02', 'ALBACETE'), ('30', 'MURCIA')):
            vis = [g for i, _, g in prov if i == code][0].intersection(PAGEBOX)
            if vis.is_empty or vis.area < 3e8: continue
            c = vis.centroid if vis.contains(vis.centroid) else vis.representative_point()
            q = label_fits(d, *f(c.x, c.y), n, 22, False, 0.16)
            if q: label(d, q[0], q[1], n, 22, (110, 110, 110), False, 0.16)
    else:
        for n, (lon, lat) in (('JAÉN', (-3.55, 37.95)), ('CÓRDOBA', (-4.6, 37.55)), ('MÁLAGA', (-4.6, 36.95)), ('ALMERÍA', (-2.3, 37.1)),
                              ('ALBACETE', (-2.1, 38.35)), ('MURCIA', (-1.95, 37.95))):
            x, y = f(*T30(lon, lat))
            if 80 * K < x < W - 80 * K and 40 * K < y < H - 40 * K: label(d, x, y, n, 22, (110, 110, 110), False, 0.16)
    x, y = f(*T30(*((-3.2, 36.635) if PAGE == 'A1' else (-2.0, 36.55)))); label(d, x, y, 'MEDITERRANEAN SEA', 18, (130, 130, 130), False, 0.22, halo=False)
    x, y = f(*T30(-3.0, 37.75)); label(d, x, y, 'PROVINCE OF GRANADA', 26, RED, True, 0.14)
    gx, gy = f(*gr_muni.centroid.coords[0]); label(d, gx, gy - 34 * K, 'GRANADA', 26, INK, True, 0.14)
    scalebar(d, s, 40, 20)


make('01a_spain_relief', (-330000, 3830000, 1227000, 4930000) if PAGE == 'A1' else (-560000, 3860000, 1250000, 4900000), 7, 300, spain_map)
make('01b_province_granada_relief', gr_prov.buffer(12000).bounds, 10, 100, province_map, focus=gr_prov)
