"""Presentation · slide "neighbourhoods: income and rent" (owner, 29 Nov 2026: "take the layer from our site and make it in our
language; no need for the far north — north of Granada, the south down to the five towns, and inside Granada").
Two maps on the drawn plan (base_plan.py, lightened), one red ramp each (palette analysis.tour), each with its key placed on the map
(along an edge, where it covers the least colour and no name), and each chart with its notes as a separate image (owner, 29 Nov):
  income  net income per person, INE ADRH table 31025, latest year, by CENSUS SECTION (the site's income layer is the same table
          by municipality; sections show the neighbourhoods inside Granada). Coloured only where there are buildings (OSM), because
          a section also covers fields; sections without a published value are a grey hatch.
  rent    INE IPVA rent index (2015 = 100), latest year, by MUNICIPALITY, as on the site (data/vec/tour_area.json). INE publishes it
          only for municipalities of more than 10,000 residents; it measures change, not a rent level. No open rent data exists by
          neighbourhood (the MIVAU SERPAVI site refused automated download, HTTP 403, 10 Nov 2026).
Section and municipal outlines: INE seccionado 2024 (EPSG:25830). Labels: GRANADA, the five towns, other towns, Granada's districts.
  rent level  Agencia Tributaria (AEAT), IRPF housing statistics 2024: average rent per m² of homes let as main residence, by
          municipality (only those of more than 20,000 residents) — env AEAT = JSON read from its table (owner, 29 Nov: "Granada must
          be the most expensive": the index is a rise, not a price).
Usage: python3 tools/ex22_pages/income_rent_map.py <A1 frame.json> <base_plan.png> <adrh_31025.json> <SECC path, no extension> <out dir>
  writes <out>/{income_by_section,rent_rise_since_2015,rent_level_by_municipality}_map.png/.pdf and _chart.png
  env FRAME (x0,y0,x1,y1 in EPSG:25830; default Granada's north edge down to the five towns), FONT_DIR, FADE (default 0.45),
  A1=1 (owner, 29 Nov: "give them to me as A1 PDFs", then "every map on A1, no frame, the map over the whole page"): the same maps
  on the whole A1 landscape page at 1:25,000 — the frame is then the base plan's own (it must be the plan built for the whole
  page, 21,025 x 14,850 m), so these sheets lie exactly over the other A1 maps; every size (names, key, lines, hatch) is the slide's
  times the slide-to-A1 factor, so the sheet looks like the slide; a few more towns are named because more of them show.
  Writes <out>/<map>_A1_1-25000.pdf (a1pdf.py) and a small preview.
  NO_SCALE=1 (owner, 30 Nov: the 16:9 slides without scale bar or north arrow).
  EXTRA_VEC=<dir written by osm_extra.py>: buildings and land use for the side strips the atlas's extract does not cover.
  DUMP=<file.npz>: write the faded plan, the where-people-live mask, the section raster and the municipal outlines, then stop
  (input of moving_vans.py).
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
A1 = os.environ.get('A1') == '1'
EX = os.environ.get('EXTRA_VEC')
AX0, AY0, AX1, AY1 = json.load(open(A1F))['frame']
b = Image.open(BASE).convert('L'); AR = (AX1 - AX0) / b.width       # the base plan: 1:25,000 at 300 dpi on A1
if A1: FX0, FY0, FX1, FY1 = AX0, AY0, AX1, AY1; RES = AR; MW, MH = b.size   # the whole page: the plan's own frame and pixels
else: MH = SH; RES = (FY1 - FY0) / MH; MW = int(round((FX1 - FX0) / RES))
Z = MH / SH                                           # sizes below are set for the 2160-px slide; Z scales them (A1: about 2.9)
px = lambda x, y: ((x - FX0) / RES, (FY1 - y) / RES)

# ---- base: the drawn plan cropped to the frame, lightened
_bx = (round((FX0 - AX0) / AR), round((AY1 - FY1) / AR), round((FX1 - AX0) / AR), round((AY1 - FY0) / AR))
if _bx[0] < 0 or _bx[1] < 0 or _bx[2] > b.width or _bx[3] > b.height:   # owner, 30 Nov ("zoom out, show the north too"): a frame wider than
    _cv = Image.new('L', (_bx[2] - _bx[0], _bx[3] - _bx[1]), 255)        # the plan — outside it white, the plan's edge faded into it (~400 m)
    _cv.paste(b, (-_bx[0], -_bx[1])); _fm = np.zeros((_cv.height, _cv.width), np.float32)
    _fm[max(0, -_bx[1]):max(0, -_bx[1]) + b.height, max(0, -_bx[0]):max(0, -_bx[0]) + b.width] = 1
    _fm = np.clip(ndimage.distance_transform_edt(_fm) / (400 / AR), 0, 1)
    b = Image.fromarray((255 - (255 - np.asarray(_cv, np.float32)) * _fm).astype(np.uint8))
else: b = b.crop(_bx)
b = b.resize((MW, MH), Image.LANCZOS)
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
for ft in (json.load(open(os.path.join(EX, 'buildings.json')))['features'] if EX else []):   # the side strips (a footprint drawn twice changes nothing)
    g = to(shape(ft['geometry']))
    for p in ([g] if g.geom_type == 'Polygon' else list(getattr(g, 'geoms', []))): bd.polygon([px(*c) for c in p.exterior.coords], fill=255)
if Z > 1.5:   # print size: grow and close with a round (Euclidean) brush, the same ~18 m — the 3×3 cross leaves diamonds that show on paper
    R_ = 3 * Z
    built = ndimage.distance_transform_edt(ndimage.distance_transform_edt(np.asarray(bm) == 0) <= 2 * R_) > R_
else: built = ndimage.binary_closing(ndimage.binary_dilation(np.asarray(bm) > 0, iterations=3), iterations=3)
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
for ft in (json.load(open(os.path.join(EX, 'landuse.json')))['features'] if EX else []):
    if ft['properties'].get('lu') not in EXCL or ft['properties'].get('id') in seen: continue
    g = to(shape(ft['geometry']))
    for p in ([g] if g.geom_type == 'Polygon' else list(getattr(g, 'geoms', []))):
        if p.geom_type == 'Polygon': xd.polygon([px(*c) for c in p.exterior.coords], fill=255)
built &= ~(np.asarray(xm) > 0)
comp, n = ndimage.label(built); sizes = ndimage.sum(built, comp, range(1, n + 1))
built = np.isin(comp, 1 + np.nonzero(sizes * RES * RES >= 20000)[0])   # groups of buildings of 2 ha or more

# ---- census sections in the frame
FR = box(FX0, FY0, FX1, FY1)
REF = box(438300, 4106200, 452300, 4119500)           # the frame the income classes are taken from (see slide A), whatever is drawn
LB = FR.union(REF).bounds                             # sections are read for both, so a 16:9 slide gets the A1 sheet's classes
secs = []
r = shapefile.Reader(SECC)
for sr in r.iterShapeRecords():
    rec = sr.record
    if rec['CPRO'] != '18': continue
    x0, y0, x1, y1 = sr.shape.bbox
    if x1 < LB[0] or x0 > LB[2] or y1 < LB[1] or y0 > LB[3]: continue
    g = shape(sr.shape.__geo_interface__).buffer(0)
    if g.intersects(FR) or g.intersects(REF): secs.append(dict(cusec=rec['CUSEC'], cumun=rec['CUMUN'], nmun=rec['NMUN'], ds=rec['CDIS'] + rec['CSEC'], g=g))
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
if Z > 1.5: edge = ndimage.binary_dilation(edge, iterations=max(1, int(round((Z - 1) / 2))))   # the white line between sections keeps its width
munis = {}
for s in secs: munis.setdefault(s['cumun'], []).append(s['g'])
munis = {k: unary_union(v) for k, v in munis.items()}
MNAME = {s['cumun']: s['nmun'] for s in secs}
if os.environ.get('DUMP'):   # moving_vans.py (owner, 1 Dec): the faded plan, where people live and the section raster, then stop
    from shapely import wkb as _wkb
    np.savez_compressed(os.environ['DUMP'], base=np.clip(base, 0, 255).astype(np.uint8), built=built, L=L,
                        cumun=np.array([s['cumun'] for s in secs]), frame=np.array([FX0, FY0, FX1, FY1, RES]),
                        munis=np.array(json.dumps({k: _wkb.dumps(g, hex=True) for k, g in munis.items()})))
    print('dumped', os.environ['DUMP']); sys.exit(0)


def hatch_mask():
    P_, W_ = max(6, int(round(14 * Z))), max(2, int(round(3 * Z)))
    return ((np.arange(MW, dtype=np.int32)[None, :] + np.arange(MH, dtype=np.int32)[:, None]) % P_) < W_


def compose(colour_of, legend, title, sub, notes, bars, outname):
    """colour_of: function(section dict) -> rgb tuple | 'miss' | None"""
    lut_rgb = np.full((len(secs) + 1, 3), 255, np.float32); lut_miss = np.zeros(len(secs) + 1, bool)
    for i, s in enumerate(secs):
        c = colour_of(s)
        if c is None: continue
        if isinstance(c, str): lut_miss[i + 1] = True
        else: lut_rgb[i + 1] = c
    colimg = lut_rgb[L]; colimg[~built] = 255
    colimg[lut_miss[L] & built & hatch_mask()] = MISS
    img = colimg * (base[..., None] / 255.0); del colimg            # multiply: the plan's lines stay visible through the colour
    img[edge & built] = 255                                          # sections parted by a fine white line
    mp = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), 'RGB'); d = ImageDraw.Draw(mp)
    for k, g in munis.items():                                       # municipal limits
        for p in ([g] if g.geom_type == 'Polygon' else list(g.geoms)):
            d.line([px(*c) for c in p.exterior.coords], fill=(70, 70, 70), width=max(1, int(round(3 * Z))), joint='curve')
    # names: measured first, so the key can be placed where it covers neither colour nor a name
    labels = []
    def name(t, ll, size, bold, fill, sp=0.12):
        size = int(round(size * Z)); x, y = px(*T.transform(*ll)); f = fnt('b' if bold else 'r', size)
        w = sum(d.textlength(ch, font=f) for ch in t) + size * sp * (len(t) - 1)
        labels.append((t, x - w / 2, y, f, fill, sp, size, w))
    for t, ll in (('ALBAICÍN', (-3.592, 37.184)), ('CENTRO', (-3.603, 37.174)), ('NORTE', (-3.610, 37.200)), ('BEIRO', (-3.611, 37.188)),
                  ('CHANA', (-3.626, 37.182)), ('RONDA', (-3.614, 37.170)), ('ZAIDÍN', (-3.598, 37.155)), ('GENIL', (-3.585, 37.164))):
        name(t, ll, 26, True, (80, 80, 80), 0.2)
    name('GRANADA', (-3.640, 37.192), 66, True, INK, 0.14)
    for t, ll in (('ARMILLA', (-3.623, 37.141)), ('CHURRIANA', (-3.646, 37.145)), ('LAS GABIAS', (-3.668, 37.134)), ('OGÍJARES', (-3.606, 37.120)),
                  ('ALHENDÍN', (-3.644, 37.108))):
        name(t, ll, 40, True, INK, 0.1)
    MORE = (('Santa Fe', (-3.7186, 37.1886)), ('Atarfe', (-3.689, 37.223)), ('Maracena', (-3.6337, 37.2073)), ('Pulianas', (-3.610, 37.224)),
            ('Jun', (-3.595, 37.221)), ('Pinos Genil', (-3.513, 37.1625)), ('Purchil', (-3.656, 37.170)), ('Belicena', (-3.690, 37.172))) if A1 else ()
    for t, ll in (('La Zubia', (-3.586, 37.121)), ('Huétor Vega', (-3.571, 37.148)), ('Cájar', (-3.573, 37.134)), ('Cúllar Vega', (-3.670, 37.153)),
                  ('Vegas del Genil', (-3.683, 37.176)), ('Gójar', (-3.600, 37.105)), ('Monachil', (-3.543, 37.133)), ('Cenes de la Vega', (-3.534, 37.160))) + MORE:
        x, y = px(*T.transform(*ll))
        if 60 * Z < x < MW - 60 * Z and 30 * Z < y < MH - 30 * Z: name(t, ll, 26, False, (70, 70, 70), 0.02)
    # the key on the map (owner, 29 Nov, second note: bottom left, no title, no background box; scale bar and north arrow bottom right)
    KS = float(os.environ.get('KEY_SCALE', 0.55))                  # owner, 29 Nov, third note: "make it small, like this"
    u = lambda v: max(1, int(round(v * KS * Z)))
    fS, fR, fR2 = fnt('r', u(28)), fnt('r', u(30)), fnt('r', u(24))   # a class label may have a second, smaller line ("a\nb")
    SWW, SWH, HALO, GAP = u(70), u(40), max(5, u(11)), u(26)          # a wider halo: the key sits on a municipal line
    kw = int(max([d.textlength(t, font=fS) for t in sub] + [SWW + GAP + max(d.textlength(t.split('\n')[0], font=fR), d.textlength(t.split('\n')[-1], font=fR2)) for _, t in legend])) + 2 * HALO
    kh = int(u(38) * len(sub) + u(26) + u(56) * len(legend) + u(30) * sum('\n' in t for _, t in legend)) + 2 * HALO
    occ = np.zeros((MH, MW), np.float32); occ[(L > 0) & built] = 1
    for t, lx, ly, f, fill, sp, size, w in labels: occ[max(0, int(ly - size)):int(ly + size), max(0, int(lx - 10 * Z)):int(lx + w + 10 * Z)] += 60
    NOSC = os.environ.get('NO_SCALE') == '1'                        # owner, 30 Nov (16:9 slides): no scale bar, no north arrow
    sb = 2000 / RES
    if not NOSC: occ[int(MH - 200 * Z):, int(MW - sb - 420 * Z):] += 60          # the scale bar's corner
    SS = max(1, int(round(Z)))                                      # the search runs on a coarser grid at A1 size
    ii = np.pad(occ[::SS, ::SS].astype(np.float64).cumsum(0).cumsum(1), ((1, 0), (1, 0))); del occ
    def box_sum(X, Y):
        xs, ys = X // SS, Y // SS; xe, ye = min(xs - (-kw // SS), ii.shape[1] - 1), min(ys - (-kh // SS), ii.shape[0] - 1)
        return ii[ye, xe] - ii[ys, xe] - ii[ye, xs] + ii[ys, xs]
    st = max(1, int(round(6 * Z)))
    cand = [(X, int(MH - kh - 44 * Z - dY)) for X in range(int(44 * Z), int(200 * Z), st) for dY in range(0, int(120 * Z), st)]   # the bottom-left corner
    KX, KY = min(cand, key=lambda c: (box_sum(*c), c[0], -c[1]))
    print('  key at', (KX, KY), 'size', (kw, kh), 'covers', int(box_sum(KX, KY) * SS * SS), 'px of colour')
    for t, lx, ly, f, fill, sp, size, w in labels:                    # names, except where the key sits
        if lx + w > KX and lx < KX + kw and ly + size > KY and ly - size < KY + kh: continue
        cx = lx
        for ch in t:
            d.text((cx, ly), ch, font=f, fill=fill, anchor='lm', stroke_width=max(3, size // 9), stroke_fill=WHITE); cx += d.textlength(ch, font=f) + size * sp
    x, y = KX + HALO, KY + HALO
    for t in sub: y += u(38); d.text((x, y - u(8)), t, font=fS, fill=(70, 70, 70), anchor='ls', stroke_width=HALO, stroke_fill=WHITE)
    y += u(26)
    for col, t in legend:
        y += u(56)
        e2 = max(2, int(round(2 * Z)))
        d.rectangle([x - e2, y - SWH - e2, x + SWW + e2, y + e2], fill=WHITE)
        if col == 'miss':
            d.rectangle([x, y - SWH, x + SWW, y], fill=WHITE, outline=(150, 150, 150), width=max(1, int(round(Z))))
            for k_ in range(-SWH, SWW, max(5, u(11))):
                x0_, x1_ = max(0, k_), min(SWW, k_ + SWH)
                d.line([(x + x0_, y - (x0_ - k_)), (x + x1_, y - (x1_ - k_))], fill=MISS, width=e2)
        else: d.rectangle([x, y - SWH, x + SWW, y], fill=col)
        t1, *t2 = t.split('\n')
        d.text((x + SWW + GAP, y - u(4)), t1, font=fR, fill=INK, anchor='ls', stroke_width=HALO, stroke_fill=WHITE)
        if t2: y += u(30); d.text((x + SWW + GAP, y - u(2)), t2[0], font=fR2, fill=(80, 80, 80), anchor='ls', stroke_width=HALO, stroke_fill=WHITE)
    # scale bar with the north arrow beside it, bottom right, no box
    bx, by = MW - 110 * Z - sb, MH - 80 * Z; e5 = max(5, int(round(5 * Z)))
    for i in (range(0) if NOSC else range(4)): d.rectangle([bx + i * sb / 4, by - 6 * Z, bx + (i + 1) * sb / 4, by + 6 * Z], fill=INK if i % 2 == 0 else WHITE, outline=INK, width=max(2, int(round(2 * Z))))
    for i, t in (() if NOSC else ((0, '0'), (2, '1'), (4, '2 km'))): d.text((bx + i * sb / 4, by + 32 * Z), t, font=fnt('r', 22 * Z), fill=INK, anchor='mm', stroke_width=e5, stroke_fill=WHITE)
    if A1: d.text((bx, by - 22 * Z), '1:25,000 on A1', font=fnt('r', 20 * Z), fill=INK, anchor='ls', stroke_width=e5, stroke_fill=WHITE)
    nx, ny = bx - 70 * Z, by + 8 * Z
    if not NOSC: d.polygon([(nx, ny - 60 * Z), (nx + 20 * Z, ny), (nx, ny - 12 * Z), (nx - 20 * Z, ny)], fill=INK, outline=WHITE); d.text((nx, ny - 78 * Z), 'N', font=fnt('b', 22 * Z), fill=INK, anchor='mm', stroke_width=e5, stroke_fill=WHITE)
    if A1:   # the map is the page: 1:25,000 (ground metres / 25 = 841 x 594 mm), edge to edge
        from a1pdf import save_a1
        save_a1(mp, os.path.join(OUT, outname + '_A1_1-25000.pdf'), title=title + ', Granada, 1:25,000', preview=os.path.join(OUT, '_' + outname + '_A1_preview.jpg'))
        print('written', outname, 'A1 at 1:25,000:', round((FX1 - FX0) / 25), 'x', round((FY1 - FY0) / 25), 'mm'); return
    mp.save(os.path.join(OUT, outname + '_map.png'), optimize=True)
    mp.save(os.path.join(OUT, outname + '_map.pdf'), resolution=200)
    # ---- the chart and its notes, on their own (owner: "give me the one in blue on its own")
    if bars:
        btitle, rows, fmt, vmin = bars
        CW = 1800; NW = 470; fN, fB, fV, fNt = fnt('r', 34), fnt('b', 34), fnt('r', 32), fnt('r', 27)
        ch_h = 60 + 54 + 30 + 66 * len(rows) + 60 + 44 * len(notes) + 50
        C = Image.new('RGB', (CW, ch_h), WHITE); g = ImageDraw.Draw(C)
        y = 60 + 40; g.text((40, y), btitle, font=fnt('b', 40), fill=INK, anchor='ls'); y += 30
        vmax = max(r[1] for r in rows); bw = CW - 40 - NW - 40 - 18 - max(g.textlength(r[3] if len(r) > 3 else fmt(r[1]), font=fV) for r in rows)   # room for the longest label
        for row in rows:
            nm, v, col = row[:3]; lab = row[3] if len(row) > 3 else fmt(v)
            y += 66; w = (v - vmin) / (vmax - vmin) * bw if vmax > vmin else 0
            g.text((40, y), nm, font=fB if col == RED else fN, fill=INK, anchor='ls')
            g.rectangle([40 + NW, y - 36, 40 + NW + max(4, w), y + 2], fill=col)
            g.text((40 + NW + max(4, w) + 18, y), lab, font=fV, fill=INK, anchor='ls')
        y += 60
        g.line([(40, y - 36), (CW - 40, y - 36)], fill=(205, 205, 205), width=2)
        for t in notes: y += 44; g.text((40, y - 30), t, font=fNt, fill=GREY, anchor='ls')
        C.save(os.path.join(OUT, outname + '_chart.png'), optimize=True)
    print('written', outname)


# ---- slide A: income per person by census section (quintiles of the sections in the frame, rounded to €500)
# REF (above): the slide's frame; the classes are its fifths on the A1 sheet and on a 16:9 slide too, so all agree
vals = sorted(s['inc'] for s in secs if s['inc'] and s['g'].intersects(REF))
br = [round(np.percentile(vals, q) / 500) * 500 for q in (20, 40, 60, 80)]
RAMP = [hexrgb(c) for c in TOUR['inc']]
cls = lambda v: sum(v > x for x in br)
eur = lambda v: '€' + f'{v:,.0f}'
leg = [(RAMP[0], 'under ' + eur(br[0]))] + [(RAMP[i + 1], eur(br[i]) + '–' + f'{br[i + 1]:,.0f}') for i in range(3)] + [(RAMP[4], eur(br[3]) + ' and over'), ('miss', 'no value\npublished by INE')]
area = {f['properties']['name']: f['properties'] for f in json.load(open(os.path.join(ROOT, 'data', 'vec', 'tour_area.json')))['features']}
FIVE = ['Armilla', 'Churriana de la Vega', 'Las Gabias', 'Alhendín', 'Ogíjares']
rows = sorted([(n, area[n]['inc'], RED if n in FIVE else (60, 60, 60) if n == 'Granada' else hexrgb(AN['an']['grey'][3])) for n in
               FIVE + ['Granada', 'La Zubia', 'Huétor Vega', 'Cúllar Vega', 'Vegas del Genil', 'Gójar', 'Cájar'] if area.get(n, {}).get('inc')], key=lambda r: -r[1])
compose(lambda s: RAMP[cls(s['inc'])] if s['inc'] else 'miss', leg, 'Income per person',
        ['Net income per person, %d' % year, 'by census section · INE (ADRH)'],
        ['Coloured only where people live: groups of buildings of 2 ha or more, without industrial estates',
         'and farm buildings (OpenStreetMap); a census section also covers fields.',
         'A section holds about 1,000–2,500 residents. Classes: fifths of the %d sections shown.' % len(vals),
         'INE ADRH table 31025. Sections: INE seccionado 2024. Buildings: OpenStreetMap. Base: our drawn plan.'],
        ('Net income per person by municipality, %d' % year, rows, eur, 0), 'income_by_section')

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
leg_r = [(RR[0], 'up to 120'), (RR[1], '120–125'), (RR[2], '125–130'), (RR[3], 'over 130'),
         ('miss', 'not published\n(under 10,000 residents)')]
ON_MAP = FIVE + ['Granada', 'La Zubia', 'Huétor Vega', 'Cúllar Vega', 'Vegas del Genil', 'Gójar', 'Cájar', 'Maracena']   # municipalities on the map only
rows_r = sorted([(n, area[n]['rent'], RED if n in FIVE else (60, 60, 60) if n == 'Granada' else hexrgb(AN['an']['grey'][3])) for n in
                 ON_MAP if area.get(n, {}).get('rent')], key=lambda r: -r[1])
ry = max((area[n].get('rentYear') or 0) for n in area)
compose(lambda s: RR[rc(rentv[s['cumun']])] if rentv.get(s['cumun']) else 'miss', leg_r, 'Rise in rents since 2015',
        ['Rise in rents since 2015: index %d' % ry, '(2015 = 100) · by municipality · INE (IPVA)'],
        ['An index of change, not a rent level: 130 = rents 30 % higher than in 2015.',
         'INE publishes it only for municipalities of more than 10,000 residents.',
         'No open rent data exists by neighbourhood (MIVAU SERPAVI refused download, Nov 2026).',
         'INE IPVA table 59060. Coloured only where people live (as on the income map). Outlines: INE seccionado 2024.'],
        ('Rise in rents since 2015 by municipality (index %d, 2015 = 100)' % ry, rows_r, lambda v: f'{v:.1f}', 100), 'rent_rise_since_2015')

# ---- slide C: rent LEVEL by municipality (owner, 29 Nov: "Granada must be the most expensive, the south medium" — the index above is a
# rise, not a price). Agencia Tributaria, IRPF housing statistics 2024: rents declared for homes let as the tenant's main residence,
# municipalities of more than 20,000 residents only (env AEAT = the JSON read from its table; not committed).
if os.environ.get('AEAT'):
    AE = json.load(open(os.environ['AEAT']))['muni']
    disp = lambda n: {'Gabias, Las': 'Las Gabias', 'Zubia, La': 'La Zubia'}.get(n, n)
    lev = {k: AE[k]['m2rent'] for k in munis if k in AE}
    LB = [5.5, 6.5, 7.0]; LR = [hexrgb(c) for c in TOUR['rent']]
    lc = lambda v: sum(v >= x for x in LB)
    leg_l = [(LR[0], 'under €5.50'), (LR[1], '€5.50–6.49'), (LR[2], '€6.50–6.99'), (LR[3], '€7.00 and over'),
             ('miss', 'not published\n(under 20,000 residents)')]
    rows_l = sorted([(disp(AE[k]['name']), AE[k]['m2rent'], RED if disp(AE[k]['name']) in FIVE else (60, 60, 60) if k == '18087' else hexrgb(AN['an']['grey'][3]),
                      '€%.1f per m²  ·  €%d a month' % (AE[k]['m2rent'], AE[k]['month'])) for k in AE if k in munis], key=lambda r: -r[1])
    compose(lambda s: LR[lc(lev[s['cumun']])] if s['cumun'] in lev else 'miss', leg_l, 'Rent per m²',
            ['Average rent per m² a month, 2024', 'main homes · by municipality · Tax Agency (AEAT)'],
            ['Rents declared to the Tax Agency (IRPF 2024) for homes let as the tenant\'s main residence: all current',
             'contracts, not the asking prices of new listings (which are higher).',
             'Published only for municipalities of more than 20,000 residents: none for Churriana de la Vega,',
             'Ogíjares or Alhendín. Coloured only where people live. Outlines: INE seccionado 2024.'],
            ('Average rent of a main home by municipality, 2024', rows_l, lambda v: f'€{v:.1f}', 0), 'rent_level_by_municipality')

# ---- slide D: population change 2015 → 2025 by municipality (owner, 29 Nov: "make a population-growth layer too"), as on the site:
# INE table 2871 (padrón, residents on 1 January), data/vec/tour_area.json; the site's classes (palette chgBreaks 0/5/10/15/20 %)
# in the analysis colours: fewer residents = grey, growth = the red ramp.
CC = [hexrgb(c) for c in TOUR['chg']]; CB = [0, 5, 10, 15, 20]
ccl = lambda v: sum(v >= x for x in CB)
chgv = {}
for k in munis:
    p = area.get(nm_of(k)); chgv[k] = p.get('chg') if p else None
leg_c = [(CC[0], 'fewer residents'), (CC[1], '+0 – 5 %'), (CC[2], '+5 – 10 %'), (CC[3], '+10 – 15 %'), (CC[4], '+15 – 20 %'), (CC[5], '+20 % and more'),
         ('miss', 'no figure\n(outside the 34 municipalities)')]
rows_c = sorted([(n, area[n]['chg'], RED if n in FIVE else (60, 60, 60) if n == 'Granada' else hexrgb(AN['an']['grey'][3]),
                  '%+.1f %%  ·  %s → %s' % (area[n]['chg'], f"{area[n]['pop2015']:,.0f}", f"{area[n]['pop2025']:,.0f}"))
                 for n in dict.fromkeys(ON_MAP + ['Atarfe', 'Gójar']) if n in area and area[n].get('chg') is not None], key=lambda r: -r[1])
compose(lambda s: CC[ccl(chgv[s['cumun']])] if chgv.get(s['cumun']) is not None else 'miss', leg_c, 'Population change 2015–2025',
        ['Residents, change 2015 → 2025', 'by municipality · INE (padrón)'],
        ['Residents on 1 January (INE, Cifras oficiales de población, padrón continuo, table 2871): 2025 against 2015.',
         'The five towns together: +15.3 % (79,355 → 91,476). The city of Granada: −0.8 % (235,800 → 233,975).',
         'A municipality is one colour: the change is not known by neighbourhood. Coloured only where people live.',
         'Classes as on the atlas site. Outlines: INE seccionado 2024.'],
        ('Change in residents 2015 → 2025 by municipality', rows_c, lambda v: f'{v:+.1f} %', min(0, min(r[1] for r in rows_c))), 'population_change_2015_2025')
