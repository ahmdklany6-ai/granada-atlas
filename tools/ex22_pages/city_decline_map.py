"""Presentation · "the city loses residents" (owner, 29 Nov 2026: "make me a map that marks only Granada and write −0.8").
The city of Granada alone, in the studio red, on the drawn plan: its compact built-up area filled (OSM buildings, as on the income and
rent maps; outlying patches of the municipality left out, no municipal line — owner's second note), and the change in residents of
the municipality 2015 → 2025 written large (MUNI_LINE=1 draws the municipal limit again). Everything else stays the neutral plan.
Figures: INE table 2871 (padrón, residents on 1 January), as in data/vec/tour_area.json: 235,800 → 233,975 = −0.8 %.
FILL_EDGE=1 (owner, 30 Nov: "mark everything, don't make covered patches with gaps between them"): the city filled as one shape —
the same edge as OUTLINE=1 (built-up area closed by ~150 m, holes filled, arms under ~100 m dropped, softened) — instead of the
built-up patches.
CITY_POLY=<ring.json> (owner, 30 Nov: "I drew the limits in red — like that, but smooth, nicer, tidier"): the city filled inside the
owner's own outline drawn in the Map Studio, smoothed by studio_outline.py.
Usage: python3 tools/ex22_pages/city_decline_map.py <frame.json> <plan.png> <out dir>
  The plan is the full A1 page (base_plan.py on the 21,025 x 14,850 m frame, 9933 x 7016 px, BOTH=1 → base_plan_noscale.png).
  Writes <out>/granada_minus_0-8_A1_1-25000.pdf (the page, a1pdf.py) and <out>/granada_minus_0-8_slide.png (the slides' frame,
  438300 4106200 452300 4119500, 2160 px high, as the other slide maps). env FONT_DIR, FADE (default 0.45), EXTRA_VEC (osm_extra.py).
Not part of the site or of the tests."""
import os, sys, json, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
from shapely.geometry import shape
from shapely import transform as st_
from pyproj import Transformer
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _bw
from a1pdf import save_a1
Image.MAX_IMAGE_PIXELS = None

FRM, PLAN, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
FD = os.environ.get('FONT_DIR', '')
fnt = lambda w, px: ImageFont.truetype(os.path.join(FD, {'b': 'IBMPlexSans-SemiBold.ttf', 'r': 'IBMPlexSans-Regular.ttf'}[w]) if FD else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', int(px))
RED = tuple(int(_bw._P['red'][i:i + 2], 16) for i in (1, 3, 5)); INK = (26, 26, 26); WHITE = (255, 255, 255)
T = Transformer.from_crs(4326, 25830, always_xy=True)
to = lambda g: st_(g, lambda c: np.column_stack(T.transform(c[:, 0], c[:, 1])))
X0, Y0, X1, Y1 = json.load(open(FRM))['frame']
b = Image.open(PLAN).convert('L'); W, H = b.size; RES = (X1 - X0) / W; Z = H / 2160 * (14850 / 13300)   # sizes as on the slides
px = lambda x, y: ((x - X0) / RES, (Y1 - y) / RES)
base = 255 - (255 - np.asarray(b, np.float32)) * float(os.environ.get('FADE', 0.45))

area = {f['properties']['name']: f['properties'] for f in json.load(open(os.path.join(ROOT, 'data', 'vec', 'tour_area.json')))['features']}
g = area['Granada']; P15, P25, CHG = g['pop2015'], g['pop2025'], g['chg']
muni = to(shape([f for f in json.load(open(os.path.join(ROOT, 'data', 'vec', 'admin.json')))['features'] if f['properties'].get('kind') == 'municipio'][0]['geometry'])).buffer(0)

# built-up inside the municipality (the same rule as income_rent_map.py: buildings grown and closed by ~18 m, no industry, 2 ha or more)
bm = Image.new('L', (W, H), 0); bd = ImageDraw.Draw(bm)
mx0, my0, mx1, my1 = muni.bounds
for f in glob.glob(os.path.join(ROOT, 'data', 'vec', 'buildings', '*_*.json')):
    tx, ty = (int(v) * 1000 for v in os.path.basename(f)[:-5].split('_'))
    if tx + 1000 < mx0 or tx > mx1 or ty + 1000 < my0 or ty > my1: continue
    for ft in json.load(open(f))['features']:
        q = to(shape(ft['geometry']))
        for p in ([q] if q.geom_type == 'Polygon' else list(getattr(q, 'geoms', []))): bd.polygon([px(*c) for c in p.exterior.coords], fill=255)
R_ = 18 / RES
built = ndimage.distance_transform_edt(ndimage.distance_transform_edt(np.asarray(bm) == 0) <= 2 * R_) > R_
EXCL = ('industrial', 'commercial', 'retail', 'farmyard', 'greenhouse_horticulture', 'construction', 'military', 'railway', 'landfill', 'quarry')
xm = Image.new('L', (W, H), 0); xd = ImageDraw.Draw(xm); seen = set()
for f in glob.glob(os.path.join(ROOT, 'data', 'vec', 'landuse', '*_*.json')):
    for ft in json.load(open(f))['features']:
        if ft['properties'].get('lu') not in EXCL or ft['properties'].get('id') in seen: continue
        seen.add(ft['properties'].get('id')); q = to(shape(ft['geometry']))
        if not q.intersects(muni): continue
        for p in ([q] if q.geom_type == 'Polygon' else list(getattr(q, 'geoms', []))):
            if p.geom_type == 'Polygon': xd.polygon([px(*c) for c in p.exterior.coords], fill=255)
mm = Image.new('L', (W, H), 0); ImageDraw.Draw(mm).polygon([px(*c) for c in (muni if muni.geom_type == 'Polygon' else max(muni.geoms, key=lambda p: p.area)).exterior.coords], fill=255)
built &= ~(np.asarray(xm) > 0) & (np.asarray(mm) > 0)
lab, n = ndimage.label(built); sz = ndimage.sum(built, lab, range(1, n + 1))
built = np.isin(lab, 1 + np.nonzero(sz * RES * RES >= 20000)[0])
# owner, 29 Nov (second note, a blue line drawn round the compact city): only the city itself, no outlying patches, no municipal line.
# The city = the built-up group that holds the centre, with everything within ~120 m of it (streets and squares break the mask).
near = ndimage.distance_transform_edt(~built) <= 120 / RES
lab2, _ = ndimage.label(near); cxy = px(*T.transform(-3.6000, 37.1760))         # Plaza Nueva / the centre
built &= lab2 == lab2[int(cxy[1]), int(cxy[0])]

def city_shape():   # the city as ONE shape: the built-up area closed (~150 m), holes filled, thin arms dropped, edge softened
    CL = float(os.environ.get('EDGE_CLOSE', 150)); OP = float(os.environ.get('EDGE_OPEN', 100))   # metres
    grown = ndimage.distance_transform_edt(~built) <= CL / RES                        # closing: grow by CL, shrink back
    city = ndimage.binary_fill_holes(ndimage.distance_transform_edt(grown) > CL / RES)
    city = ndimage.distance_transform_edt(~(ndimage.distance_transform_edt(city) > OP / RES)) <= OP / RES   # opening: drop thin arms
    lab_, n_ = ndimage.label(city); city = lab_ == (1 + np.argmax(ndimage.sum(city, lab_, range(1, n_ + 1))))   # one shape
    return ndimage.gaussian_filter(city.astype(np.float32), 25 / RES) > 0.5           # a soft, drawn edge


if os.environ.get('FILL_EDGE') == '1':   # owner, 30 Nov: "mark everything, not patches with gaps between them": the whole city filled
    built = city_shape()
if os.environ.get('CITY_POLY'):   # owner, 30 Nov: his own red outline from the Map Studio, smoothed (studio_outline.py) — filled whole
    ring = json.load(open(os.environ['CITY_POLY']))['ring']; cm = Image.new('L', (W, H), 0)
    ImageDraw.Draw(cm).polygon([px(x, y) for x, y in ring], fill=255); built = np.asarray(cm) > 0
if os.environ.get('OUTLINE') == '1':   # owner, 29 Nov: "draw me its outline, its edge": the city's edge as a red line on the plain plan
    city = city_shape()
    lw = max(3, int(round(6 * Z)))
    edge = city & (ndimage.distance_transform_edt(city) <= lw)
    MUNI = os.environ.get('MUNI_LINE') == '1'
    if MUNI:   # the municipal limit instead of the city's edge
        mm_ = np.asarray(mm) > 0; edge = mm_ & (ndimage.distance_transform_edt(mm_) <= lw)
    plain = np.asarray(Image.open(os.environ.get('LABELLED', PLAN)).convert('RGB'), np.float32)
    plain[edge] = RED
    o = Image.fromarray(plain.astype(np.uint8)); name = 'granada_municipal_limit' if MUNI else 'granada_city_edge'
    o.save(os.path.join(OUT, name + '.png'), optimize=True); print('written', name, o.size); sys.exit()
img = np.repeat(base[..., None], 3, 2)
img[built] = np.array(RED, np.float32)[None, :] * (base[built][:, None] / 255.0)    # multiply: the plan's lines show through
im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), 'RGB'); d = ImageDraw.Draw(im)
if os.environ.get('MUNI_LINE') == '1':   # off since the owner's second note
    for p in ([muni] if muni.geom_type == 'Polygon' else list(muni.geoms)):
        d.line([px(*c) for c in p.exterior.coords] + [px(*p.exterior.coords[1])], fill=RED, width=int(round(5 * Z)), joint='curve')


def spaced(x, y, s, f, fill, sp, halo):
    w = sum(d.textlength(c, font=f) for c in s) + f.size * sp * (len(s) - 1); cx = x - w / 2
    for c in s: d.text((cx, y), c, font=f, fill=fill, anchor='lm', stroke_width=halo, stroke_fill=WHITE); cx += d.textlength(c, font=f) + f.size * sp
    return w


# the figure, south-west of the city on the Vega
cx, cy = px(*T.transform(-3.668, 37.163))     # outside the municipality, so the label covers nothing red
spaced(cx, cy - 150 * Z, 'GRANADA', fnt('b', 62 * Z), INK, 0.14, int(10 * Z))
d.text((cx, cy), '−0.8 %', font=fnt('b', 190 * Z), fill=RED, anchor='mm', stroke_width=int(14 * Z), stroke_fill=WHITE)
d.text((cx, cy + 150 * Z), 'residents %s → %s' % (f'{P15:,.0f}', f'{P25:,.0f}'), font=fnt('r', 40 * Z), fill=INK, anchor='mm', stroke_width=int(8 * Z), stroke_fill=WHITE)
d.text((cx, cy + 205 * Z), '2015 → 2025 · INE, padrón (1 January)', font=fnt('r', 30 * Z), fill=(80, 80, 80), anchor='mm', stroke_width=int(7 * Z), stroke_fill=WHITE)
assert abs(CHG - (-0.8)) < 0.05, CHG
# scale bar and north arrow, bottom right
sb = 2000 / RES; bx, by = W - 110 * Z - sb, H - 80 * Z; e5 = int(5 * Z)
for i in range(4): d.rectangle([bx + i * sb / 4, by - 6 * Z, bx + (i + 1) * sb / 4, by + 6 * Z], fill=INK if i % 2 == 0 else WHITE, outline=INK, width=int(2 * Z))
for i, t in ((0, '0'), (2, '1'), (4, '2 km')): d.text((bx + i * sb / 4, by + 32 * Z), t, font=fnt('r', 22 * Z), fill=INK, anchor='mm', stroke_width=e5, stroke_fill=WHITE)
nx, ny = bx - 70 * Z, by + 8 * Z
d.polygon([(nx, ny - 60 * Z), (nx + 20 * Z, ny), (nx, ny - 12 * Z), (nx - 20 * Z, ny)], fill=INK); d.text((nx, ny - 78 * Z), 'N', font=fnt('b', 22 * Z), fill=INK, anchor='mm', stroke_width=e5, stroke_fill=WHITE)
pa = d.text((bx, by - 22 * Z), '1:25,000 on A1', font=fnt('r', 20 * Z), fill=INK, anchor='ls', stroke_width=e5, stroke_fill=WHITE)

save_a1(im, os.path.join(OUT, 'granada_minus_0-8_A1_1-25000.pdf'), title='Granada: residents 2015–2025, −0.8 %', preview=os.path.join(OUT, '_granada_minus_0-8_A1_preview.jpg'))
# the slides' frame: a crop of the same page (the scale bar is redrawn small for it)
sx0, sy0, sx1, sy1 = map(float, os.environ['SLIDE_FRAME'].split(',')) if os.environ.get('SLIDE_FRAME') else (438300, 4106200, 452300, 4119500)   # SLIDE_FRAME: e.g. granada_zoom.py's 16:9 close-up
c = im.crop((round((sx0 - X0) / RES), round((Y1 - sy1) / RES), round((sx1 - X0) / RES), round((Y1 - sy0) / RES)))
c = c.resize((round(c.width * 2160 / c.height), 2160), Image.LANCZOS)
if os.environ.get('SLIDE_FRAME'): c = c.resize((3840, 2160), Image.LANCZOS); c.save(os.path.join(OUT, 'granada_minus_0-8_slide.png'), optimize=True)
print('written', OUT, '| Granada %s → %s, %+.1f %%' % (P15, P25, CHG))
