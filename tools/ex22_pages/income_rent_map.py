"""Presentation · slide "neighbourhoods: income and rent" (owner, 29 Nov 2026: "take the layer from our site and make it in our
language; no need for the far north — north of Granada, the south down to the five towns, and inside Granada").
Two 16:9 slides (3840 x 2160) on the drawn plan (base_plan.py, lightened), one red ramp each (palette analysis.tour):
  income  net income per person, INE ADRH table 31025, latest year, by CENSUS SECTION (the site's income layer is the same table
          by municipality; sections show the neighbourhoods inside Granada). Coloured only where there are buildings (OSM), because
          a section also covers fields; sections without a published value are a grey hatch.
  rent    INE IPVA rent index (2015 = 100), latest year, by MUNICIPALITY, as on the site (data/vec/tour_area.json). INE publishes it
          only for municipalities of more than 10,000 residents; it measures change, not a rent level. No open rent data exists by
          neighbourhood (the MIVAU SERPAVI site refused automated download, HTTP 403, 10 Nov 2026).
Section and municipal outlines: INE seccionado 2024 (EPSG:25830). Labels: GRANADA, the five towns, other towns, Granada's districts.
Usage: python3 tools/ex22_pages/income_rent_map.py <A1 frame.json> <base_plan.png> <adrh_31025.json> <SECC path, no extension> <out dir>
  env FRAME (x0,y0,x1,y1 in EPSG:25830; default Granada's north edge down to the five towns), FONT_DIR, FADE (default 0.45).
Not part of the site or of the tests. The INE files and the census sections are downloaded data, not committed."""
import os, sys, json, glob, re, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
import shapefile
from shapely.geometry import shape, Polygon, MultiPolygon, box
from shapely.ops import unary_union
from shapely import transform as st_
from pyproj import Transformer
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _bw
Image.MAX_IMAGE_PIXELS = None

A1F, BASE, ADRH, SECC, OUT = sys.argv[1:6]
os.makedirs(OUT, exist_ok=True)
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
FD = os.environ.get('FONT_DIR', '')
fnt = lambda w, px: ImageFont.truetype(os.path.join(FD, {'b': 'IBMPlexSans-SemiBold.ttf', 'r': 'IBMPlexSans-Regular.ttf'}[w]) if FD else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', int(px))
hexrgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
AN = _bw._P['analysis']; TOUR = AN['tour']
RED = hexrgb(AN['red']); INK = (26, 26, 26); GREY = (95, 95, 95); WHITE = (255, 255, 255); MISS = hexrgb(TOUR['missing'])
T = Transformer.from_crs(4326, 25830, always_xy=True)
to = lambda g: st_(g, lambda c: np.column_stack(T.transform(c[:, 0], c[:, 1])))

FX0, FY0, FX1, FY1 = map(float, os.environ.get('FRAME', '438300,4106200,452300,4119500').split(','))   # south edge = the A1 plan's own edge
SW, SH = 3840, 2160                                   # the slide
MH = SH; RES = (FY1 - FY0) / MH; MW = int(round((FX1 - FX0) / RES))
px = lambda x, y: ((x - FX0) / RES, (FY1 - y) / RES)

# ---- base: the drawn plan cropped to the frame, lightened
AX0, AY0, AX1, AY1 = json.load(open(A1F))['frame']
b = Image.open(BASE).convert('L'); AR = (AX1 - AX0) / b.width
b = b.crop((round((FX0 - AX0) / AR), round((AY1 - FY1) / AR), round((FX1 - AX0) / AR), round((AY1 - FY0) / AR))).resize((MW, MH), Image.LANCZOS)
FADE = float(os.environ.get('FADE', 0.45))
base = 255 - (255 - np.asarray(b, np.float32)) * FADE

# ---- built-up mask from the OSM building footprints (sections also cover fields; colour only where people live)
bm = Image.new('L', (MW, MH), 0); bd = ImageDraw.Draw(bm)
for f in glob.glob(os.path.join(ROOT, 'data', 'vec', 'buildings', '*_*.json')):
    tx, ty = (int(v) * 1000 for v in os.path.basename(f)[:-5].split('_'))
    if tx + 1000 < FX0 or tx > FX1 or ty + 1000 < FY0 or ty > FY1: continue
    for ft in json.load(open(f))['features']:
        g = to(shape(ft['geometry']))
        for p in ([g] if g.geom_type == 'Polygon' else list(getattr(g, 'geoms', []))):
            bd.polygon([px(*c) for c in p.exterior.coords], fill=255)
built = ndimage.binary_closing(ndimage.binary_dilation(np.asarray(bm) > 0, iterations=3), iterations=3)
# where people live: leave out industrial estates, farm buildings and greenhouses (OSM land use), then single sheds in the fields
EXCL = ('industrial', 'commercial', 'retail', 'farmyard', 'greenhouse_horticulture', 'construction', 'military', 'railway', 'landfill', 'quarry')
xm = Image.new('L', (MW, MH), 0); xd = ImageDraw.Draw(xm); seen = set()
for f in glob.glob(os.path.join(ROOT, 'data', 'vec', 'landuse', '*_*.json')):
    tx, ty = (int(v) * 1000 for v in os.path.basename(f)[:-5].split('_'))
    if tx + 1000 < FX0 or tx > FX1 or ty + 1000 < FY0 or ty > FY1: continue
    for ft in json.load(open(f))['features']:
        if ft['properties'].get('lu') not in EXCL or ft['properties'].get('id') in seen: continue
        seen.add(ft['properties'].get('id')); g = to(shape(ft['geometry']))
        for p in ([g] if g.geom_type == 'Polygon' else list(getattr(g, 'geoms', []))):
            if p.geom_type == 'Polygon': xd.polygon([px(*c) for c in p.exterior.coords], fill=255)
built &= ~(np.asarray(xm) > 0)
comp, n = ndimage.label(built); sizes = ndimage.sum(built, comp, range(1, n + 1))
built = np.isin(comp, 1 + np.nonzero(sizes * RES * RES >= 20000)[0])   # groups of buildings of 2 ha or more

# ---- census sections in the frame
FR = box(FX0, FY0, FX1, FY1)
secs = []
r = shapefile.Reader(SECC)
for sr in r.iterShapeRecords():
    rec = sr.record
    if rec['CPRO'] != '18': continue
    x0, y0, x1, y1 = sr.shape.bbox
    if x1 < FX0 or x0 > FX1 or y1 < FY0 or y0 > FY1: continue
    g = shape(sr.shape.__geo_interface__).buffer(0)
    if g.intersects(FR): secs.append(dict(cusec=rec['CUSEC'], cumun=rec['CUMUN'], nmun=rec['NMUN'], ds=rec['CDIS'] + rec['CSEC'], g=g))
# INE ADRH 31025: "<municipality> sección DDSSS. Dato base. Renta neta media por persona."
inc = {}; year = None
for s in json.load(open(ADRH)):
    m = re.match(r'(.+?) sección (\d{5})\. Dato base\. Renta neta media por persona', s['Nombre'].strip())
    if not m: continue
    d = [x for x in s['Data'] if x.get('Valor') is not None]
    if d: v = max(d, key=lambda x: x['Anyo']); inc[(m.group(1).strip(), m.group(2))] = v['Valor']; year = max(year or 0, v['Anyo'])
for s in secs: s['inc'] = inc.get((s['nmun'], s['ds']))
print('sections in frame', len(secs), 'with income', sum(1 for s in secs if s['inc']), 'year', year)

# section index raster
lab = Image.new('I', (MW, MH), 0); ld = ImageDraw.Draw(lab)
for i, s in enumerate(secs):
    for p in ([s['g']] if s['g'].geom_type == 'Polygon' else list(s['g'].geoms)):
        ld.polygon([px(*c) for c in p.exterior.coords], fill=i + 1)
        for h in p.interiors: ld.polygon([px(*c) for c in h.coords], fill=0)
L = np.asarray(lab).astype(np.int32)
edge = ((L != np.roll(L, 1, 0)) | (L != np.roll(L, 1, 1))) & (L > 0)
munis = {}
for s in secs: munis.setdefault(s['cumun'], []).append(s['g'])
munis = {k: unary_union(v) for k, v in munis.items()}
MNAME = {s['cumun']: s['nmun'] for s in secs}


def hatch_rgb(mask, col):
    yy, xx = np.mgrid[0:MH, 0:MW]; h = ((xx + yy) % 14) < 3
    out = np.full((MH, MW, 3), 255, np.float32); out[mask & h] = col; return out


def compose(colour_of, legend, title, sub, notes, bars, outname):
    """colour_of: function(section dict) -> rgb tuple | 'miss' | None"""
    colimg = np.full((MH, MW, 3), 255, np.float32)
    lut = {}
    for i, s in enumerate(secs): lut[i + 1] = colour_of(s)
    miss = np.zeros((MH, MW), bool)
    for i, c in lut.items():
        if c is None: continue
        m = (L == i) & built
        if c == 'miss': miss |= m
        else: colimg[m] = c
    colimg = np.where(miss[..., None], hatch_rgb(miss, MISS), colimg)
    img = colimg * (base[..., None] / 255.0)                        # multiply: the plan's lines stay visible through the colour
    img[edge & built] = 255                                          # sections parted by a fine white line
    mp = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), 'RGB'); d = ImageDraw.Draw(mp)
    for k, g in munis.items():                                       # municipal limits
        for p in ([g] if g.geom_type == 'Polygon' else list(g.geoms)):
            d.line([px(*c) for c in p.exterior.coords], fill=(70, 70, 70), width=3, joint='curve')
    # names
    def name(t, ll, size, bold, fill, sp=0.12):
        x, y = px(*T.transform(*ll)); f = fnt('b' if bold else 'r', size)
        w = sum(d.textlength(ch, font=f) for ch in t) + size * sp * (len(t) - 1); cx = x - w / 2
        for ch in t:
            d.text((cx, y), ch, font=f, fill=fill, anchor='lm', stroke_width=max(3, size // 9), stroke_fill=WHITE); cx += d.textlength(ch, font=f) + size * sp
    for t, ll in (('ALBAICÍN', (-3.592, 37.184)), ('CENTRO', (-3.603, 37.174)), ('NORTE', (-3.610, 37.200)), ('BEIRO', (-3.611, 37.188)),
                  ('CHANA', (-3.626, 37.182)), ('RONDA', (-3.614, 37.170)), ('ZAIDÍN', (-3.598, 37.155)), ('GENIL', (-3.585, 37.164))):
        name(t, ll, 26, True, (80, 80, 80), 0.2)
    name('GRANADA', (-3.640, 37.192), 66, True, INK, 0.14)
    for t, ll in (('ARMILLA', (-3.623, 37.141)), ('CHURRIANA', (-3.646, 37.145)), ('LAS GABIAS', (-3.668, 37.134)), ('OGÍJARES', (-3.606, 37.120)),
                  ('ALHENDÍN', (-3.644, 37.108))):
        name(t, ll, 40, True, INK, 0.1)
    for t, ll in (('La Zubia', (-3.586, 37.121)), ('Huétor Vega', (-3.571, 37.148)), ('Cájar', (-3.573, 37.134)), ('Cúllar Vega', (-3.670, 37.153)),
                  ('Vegas del Genil', (-3.683, 37.176)), ('Gójar', (-3.600, 37.105)), ('Monachil', (-3.543, 37.133)), ('Cenes de la Vega', (-3.534, 37.160))):
        x, y = px(*T.transform(*ll))
        if 60 < x < MW - 60 and 30 < y < MH - 30: name(t, ll, 26, False, (70, 70, 70), 0.02)
    # scale bar and north arrow
    sb = 2000 / RES; bx, by = 60, MH - 70
    d.rectangle([bx - 20, by - 70, bx + sb + 90, by + 50], fill=WHITE)
    for i in range(4): d.rectangle([bx + i * sb / 4, by - 6, bx + (i + 1) * sb / 4, by + 6], fill=INK if i % 2 == 0 else WHITE, outline=INK, width=2)
    for i, t in ((0, '0'), (2, '1'), (4, '2 km')): d.text((bx + i * sb / 4, by + 30), t, font=fnt('r', 22), fill=INK, anchor='mm')
    nx, ny = MW - 70, 110
    d.polygon([(nx, ny - 60), (nx + 22, ny + 6), (nx, ny - 10), (nx - 22, ny + 6)], fill=INK); d.text((nx, ny - 84), 'N', font=fnt('b', 24), fill=INK, anchor='mm')
    # ---- the slide: map left, text and key right
    sl = Image.new('RGB', (SW, SH), WHITE); sl.paste(mp, (0, 0)); d = ImageDraw.Draw(sl)
    d.line([(MW, 0), (MW, SH)], fill=(210, 210, 210), width=2)
    x = MW + 110; y = 190
    d.rectangle([x - 40, y - 70, x - 30, y + 60], fill=RED)
    d.text((x, y), title, font=fnt('b', 76), fill=INK, anchor='ls'); y += 70
    for t in sub: d.text((x, y), t, font=fnt('r', 32), fill=GREY, anchor='ls'); y += 46
    y += 70
    for col, t in legend:
        if col == 'miss':
            d.rectangle([x, y - 34, x + 70, y + 6], fill=WHITE, outline=(170, 170, 170), width=2)
            for k in range(0, 110, 12): d.line([(x + max(0, k - 40), y + 6 - max(0, 40 - k) if k < 40 else y + 6), (x + min(70, k), y + 6 - min(40, k))], fill=MISS, width=3)
        else: d.rectangle([x, y - 34, x + 70, y + 6], fill=col)
        d.text((x + 100, y), t, font=fnt('r', 32), fill=INK, anchor='ls'); y += 62
    y += 40
    if bars:
        btitle, rows, fmt, vmin = bars
        d.text((x, y), btitle, font=fnt('b', 30), fill=INK, anchor='ls'); y += 30
        vmax = max(v for _, v, _ in rows); bw = SW - x - 120 - 300
        for nm, v, col in rows:
            y += 52; w = (v - vmin) / (vmax - vmin) * bw if vmax > vmin else 0
            d.text((x, y), nm, font=fnt('b' if col == RED else 'r', 26), fill=INK, anchor='ls')
            d.rectangle([x + 300, y - 26, x + 300 + max(4, w), y + 2], fill=col)
            d.text((x + 300 + max(4, w) + 14, y), fmt(v), font=fnt('r', 24), fill=INK, anchor='ls')
        y += 60
    for t in notes:
        d.text((x, y), t, font=fnt('r', 25), fill=GREY, anchor='ls'); y += 38
    sl.save(os.path.join(OUT, outname + '.png'), optimize=True)
    sl.save(os.path.join(OUT, outname + '.pdf'), resolution=200)
    mp.save(os.path.join(OUT, outname + '_map.png'), optimize=True)
    print('written', outname)


# ---- slide A: income per person by census section (quintiles of the sections in the frame, rounded to €500)
vals = sorted(s['inc'] for s in secs if s['inc'])
br = [round(np.percentile(vals, q) / 500) * 500 for q in (20, 40, 60, 80)]
RAMP = [hexrgb(c) for c in TOUR['inc']]
cls = lambda v: sum(v > x for x in br)
eur = lambda v: '€' + f'{v:,.0f}'
leg = [(RAMP[0], 'under ' + eur(br[0]))] + [(RAMP[i + 1], eur(br[i]) + ' – ' + eur(br[i + 1])) for i in range(3)] + [(RAMP[4], eur(br[3]) + ' and over'), ('miss', 'no value published')]
area = {f['properties']['name']: f['properties'] for f in json.load(open(os.path.join(ROOT, 'data', 'vec', 'tour_area.json')))['features']}
FIVE = ['Armilla', 'Churriana de la Vega', 'Las Gabias', 'Alhendín', 'Ogíjares']
rows = sorted([(n, area[n]['inc'], RED if n in FIVE else (60, 60, 60) if n == 'Granada' else hexrgb(AN['an']['grey'][3])) for n in
               FIVE + ['Granada', 'La Zubia', 'Huétor Vega', 'Cúllar Vega', 'Vegas del Genil', 'Gójar', 'Cájar'] if area.get(n, {}).get('inc')], key=lambda r: -r[1])
compose(lambda s: RAMP[cls(s['inc'])] if s['inc'] else 'miss', leg, 'Income per person',
        ['Net income per person, %d, by census section' % year, 'INE, Atlas de distribución de renta de los hogares (ADRH)'],
        ['Coloured only where people live: groups of buildings of 2 ha or more, without industrial estates',
         'and farm buildings (OpenStreetMap); a census section also covers fields.',
         'A section holds about 1,000–2,500 residents. Classes: fifths of the %d sections shown.' % len(vals),
         'Sections: INE seccionado 2024. Buildings: OpenStreetMap. Base: our drawn plan.'],
        ('Average per municipality, %d (same table)' % year, rows, eur, min(r[1] for r in rows) * 0.85), 'slide_income_by_section')

# ---- slide B: rent index by municipality (as on the site)
RR = [hexrgb(c) for c in TOUR['rent']]
rv = {k: area[MNAME[k]]['rent'] if MNAME.get(k) in area else None for k in munis}
def nm_of(cumun):
    n = MNAME[cumun]; return {'Gabias, Las': 'Las Gabias', 'Zubia, La': 'La Zubia'}.get(n, n)
rentv = {}
for k in munis:
    p = area.get(nm_of(k)); rentv[k] = p.get('rent') if p else None
rb = [120, 125, 130]
rc = lambda v: sum(v > x for x in rb)
leg_r = [(RR[0], 'up to 120  (+20 % or less)'), (RR[1], '120 – 125'), (RR[2], '125 – 130'), (RR[3], 'over 130  (+30 % or more)'),
         ('miss', 'not published (under 10,000 residents)')]
ON_MAP = FIVE + ['Granada', 'La Zubia', 'Huétor Vega', 'Cúllar Vega', 'Vegas del Genil', 'Gójar', 'Cájar', 'Maracena']   # municipalities on the map only
rows_r = sorted([(n, area[n]['rent'], RED if n in FIVE else (60, 60, 60) if n == 'Granada' else hexrgb(AN['an']['grey'][3])) for n in
                 ON_MAP if area.get(n, {}).get('rent')], key=lambda r: -r[1])
ry = max((area[n].get('rentYear') or 0) for n in area)
compose(lambda s: RR[rc(rentv[s['cumun']])] if rentv.get(s['cumun']) else 'miss', leg_r, 'Rents since 2015',
        ['Rent index, 2015 = 100, in %d, by municipality' % ry, 'INE, Índice de Precios de Vivienda en Alquiler (IPVA)'],
        ['An index of change, not a rent level: 130 = rents 30 % higher than in 2015.',
         'INE publishes it only for municipalities of more than 10,000 residents.',
         'No open rent data exists by neighbourhood (MIVAU SERPAVI refused download, Nov 2026).',
         'Coloured only where people live (as on the income slide). Outlines: INE seccionado 2024.'],
        ('Rent index %d (2015 = 100)' % ry, rows_r, lambda v: f'{v:.1f}', 100), 'slide_rent_by_municipality')
