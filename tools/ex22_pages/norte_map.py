"""Presentation · a 16:9 close-up of the north of Granada (Zona Norte: Almanjáyar, Cartuja, La Paz, Rey Badis…) on the drawn plan
(owner, 30 Nov 2026: "zoom in on the north, get the flood layer and put it on, with information; and if you can, a map showing that
their electricity goes off"). No scale bar, no north arrow; key bottom left.
Modes: flood  official flood-prone areas (MITECO SNCZI, WFS agua:Zi_laminas_q10/q100/q500, downloaded 30 Nov 2026) and the ARPSI
              reaches (areas of significant potential flood risk), in the studio red ramp (frequent = darkest);
       power  the areas reported with chronic power cuts (POWER=<geojson> written from the research report) — only what sources say.
Usage: python3 tools/ex22_pages/norte_map.py <mode> <A1F frame.json> <plan with labels.png> <flood dir> <out.png>
  env FONT_DIR, FADE (default 0.5), FRAME (default 442000,4115250,450000,4119750), POWER, KEY_SCALE (default 1),
  NO_INFO=1 (no information block: flood mode).
Not part of the site or of the tests."""
import os, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import shape, box
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _bw
Image.MAX_IMAGE_PIXELS = None
MODE, A1F, PLAN, FL, OUT = sys.argv[1:6]
FD = os.environ.get('FONT_DIR', '')
fnt = lambda w, p: ImageFont.truetype(os.path.join(FD, {'b': 'IBMPlexSans-SemiBold.ttf', 'r': 'IBMPlexSans-Regular.ttf'}[w]) if FD else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', int(p))
hexrgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
WATER = (79, 110, 128)
RED = hexrgb(_bw._P['red']); INK = (26, 26, 26); GREY = (90, 90, 90); WHITE = (255, 255, 255)
AX0, AY0, AX1, AY1 = json.load(open(A1F))['frame']
FX0, FY0, FX1, FY1 = map(float, os.environ.get('FRAME', '442000,4115250,450000,4119750').split(','))
pl = Image.open(PLAN).convert('L'); AR = (AX1 - AX0) / pl.width
c = pl.crop((round((FX0 - AX0) / AR), round((AY1 - FY1) / AR), round((FX1 - AX0) / AR), round((AY1 - FY0) / AR)))
W, H = c.size; RES = (FX1 - FX0) / W; k = W / 3840 * 1.0
base = 255 - (255 - np.asarray(c, np.float32)) * float(os.environ.get('FADE', 0.5))
im = Image.fromarray(base.astype(np.uint8)).convert('RGB'); d = ImageDraw.Draw(im)
px = lambda x, y: ((x - FX0) / RES, (FY1 - y) / RES)
FR = box(FX0, FY0, FX1, FY1)
polys = lambda g: [g] if g.geom_type == 'Polygon' else [q for q in getattr(g, 'geoms', []) if q.geom_type == 'Polygon']
tint = lambda a: tuple(int(255 - (255 - v) * a) for v in RED)


def fill(geoms, col, outline=None, ow=3):
    global d
    m = Image.new('L', (W, H), 0); md = ImageDraw.Draw(m)
    for g in geoms:
        for q in polys(g):
            md.polygon([px(x, y) for x, y in q.exterior.coords], fill=255)
            for h_ in q.interiors: md.polygon([px(x, y) for x, y in h_.coords], fill=0)
    lay = Image.new('RGB', (W, H), col); im.paste(lay, (0, 0), m.point(lambda v: int(v * 0.85))); d = ImageDraw.Draw(im)
    if outline:
        for g in geoms:
            for q in polys(g): d.line([px(x, y) for x, y in q.exterior.coords], fill=outline, width=max(1, int(ow * k)), joint='curve')


def lab(x, y, t, size, fill_=INK, w='b', anchor='lm', halo=7):
    d.text((x, y), t, font=fnt(w, size * k), fill=fill_, anchor=anchor, stroke_width=int(halo * k), stroke_fill=WHITE)


key = []; SRC = 'Plan: OSM, IGN MDT25 & PNOA'
if MODE == 'flood':
    G_ = lambda n: [shape(f['geometry']).intersection(FR) for f in json.load(open(os.path.join(FL, n + '.json')))['features'] if f.get('geometry')]
    for n, a in (('q500', 0.25), ('q100', 0.55), ('q10', 1.0)): fill([g for g in G_(n) if not g.is_empty], tint(a))
    ar = [g for g in G_('arpsi') if not g.is_empty]
    for g in ar:
        for ln in ([g] if g.geom_type in ('LineString', 'Polygon') else list(getattr(g, 'geoms', []))):
            cs = ln.exterior.coords if ln.geom_type == 'Polygon' else ln.coords
            d.line([px(x, y) for x, y in cs], fill=WATER, width=int(7 * k), joint='curve')
    rivers = {}
    for f in json.load(open(os.path.join(FL, 'q100.json')))['features']:
        g = shape(f['geometry']).intersection(FR)
        if not g.is_empty and g.area > 20000: rivers[f['properties'].get('rio')] = g
    for nm, g in rivers.items():
        p_ = g.representative_point(); x, y = px(p_.x, p_.y); lab(x, y, (nm or '').split(';')[0].upper(), 26, INK, 'b', 'mm')
    key = [('c', tint(1.0), 'Flood-prone area, 10-year flood (10 % chance every year)'),
           ('c', tint(0.55), 'Flood-prone area, 100-year flood (1 % a year)'),
           ('c', tint(0.25), 'Flood-prone area, 500-year flood (0.2 % a year)'),
           ('l', WATER, 'ARPSI: river reach of significant potential flood risk (EU Floods Directive)'),
           ('', None, 'Modelled flood extents of the national flood-zone map (SNCZI, MITECO); approval dates vary by study. Not observed floods.')]
    SRC += ' · flood zones: MITECO, SNCZI (WFS agua:Zi_laminas_q10/q100/q500, Zi_arpsi), downloaded 30 Nov 2026'
if MODE == 'power':   # documented power cuts: buildings of the affected barrios, numbered places, the information column
    P = json.load(open(os.environ['POWER']))
    from pyproj import Transformer as _T0
    from shapely import transform as _st0
    from shapely.prepared import prep
    import glob
    _t0 = _T0.from_crs(4326, 25830, always_xy=True); _to0 = lambda g: _st0(g, lambda c_: np.column_stack(_t0.transform(c_[:, 0], c_[:, 1])))
    ADM0 = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'vec', 'admin.json')))['features']
    BAR = {f['properties']['name']: _to0(shape(f['geometry'])).buffer(0) for f in ADM0 if f['properties'].get('kind') == 'barrio' and f['properties'].get('name') in P['documented'] + P['district_other']}
    PB = {n: prep(g) for n, g in BAR.items()}; bx = [g.bounds for g in BAR.values()]
    BB = (min(b[0] for b in bx), min(b[1] for b in bx), max(b[2] for b in bx), max(b[3] for b in bx))
    m1 = Image.new('L', (W, H), 0); m2 = Image.new('L', (W, H), 0); d1 = ImageDraw.Draw(m1); d2 = ImageDraw.Draw(m2)
    for fp in glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'vec', 'buildings', '*_*.json')):
        tx, ty = (int(v) * 1000 for v in os.path.basename(fp)[:-5].split('_'))
        if tx + 1000 < BB[0] or tx > BB[2] or ty + 1000 < BB[1] or ty > BB[3]: continue
        for ft in json.load(open(fp))['features']:
            g = _to0(shape(ft['geometry'])); c_ = g.representative_point()
            nm = next((n for n, pg in PB.items() if pg.contains(c_)), None)
            if not nm: continue
            for q in polys(g): (d1 if nm in P['documented'] else d2).polygon([px(x, y) for x, y in q.exterior.coords], fill=255)
    im.paste(Image.new('RGB', (W, H), RED), (0, 0), m1); im.paste(Image.new('RGB', (W, H), tint(0.35)), (0, 0), m2); d = ImageDraw.Draw(im)
    for la, lo in P['transformers']:   # new / renewed transformer centres (street-level positions)
        x, y = px(*_t0.transform(lo, la)); r = 15 * k
        d.polygon([(x, y - r), (x + r * 0.95, y + r * 0.7), (x - r * 0.95, y + r * 0.7)], fill=INK, outline=WHITE)
    PTS = []
    for q in P['points']:
        x, y = px(*_t0.transform(q['lon'], q['lat'])); r = 27 * k; PTS.append((x, y, q))
    INFO_P = P['info']; POINTS = P['points']
    key = [('c', RED, 'Homes in the barrios with documented cuts (OSM buildings) — the exact blocks are not published'),
           ('c', tint(0.35), 'Rest of the Distrito Norte: no street-level report found'),
           ('n', RED, 'Street or square with documented cuts (numbered, see the list)'),
           ('nb', INK, 'School or health centre that lost power'),
           ('tri', INK, 'Transformer centre new or renewed in 2020–21 (Endesa; street-level position)'),
           ('', None, 'Different sources and methods (residents, ombudsmen, Endesa, press); no official supply data exists for the district.')]
    SRC += ' · ' + P['source']
# the Distrito Norte (OSM) as a black line, its barrios named
from pyproj import Transformer as _T
from shapely import transform as _st
_t = _T.from_crs(4326, 25830, always_xy=True); _to = lambda g: _st(g, lambda c_: np.column_stack(_t.transform(c_[:, 0], c_[:, 1])))
ADM = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'vec', 'admin.json')))['features']
LABEL_AT = {'Casería de Montijo': (-3.5922, 37.1972)}   # the name beside its houses, not in the middle of its hills
NB = ('Almanjáyar', 'Cartuja', 'La Paz', 'Rey Badis', 'Joaquina Eguaras', 'Casería de Montijo', 'Parque Nueva Granada')
for f in ADM:
    pr = f['properties']
    if pr.get('kind') == 'distrito' and pr.get('name') == 'Norte':
        for q in polys(_to(shape(f['geometry'])).buffer(0)):
            pts = [px(x, y) for x, y in q.exterior.coords]
            for i in range(0, len(pts) - 1):
                if i % 2 == 0: d.line([pts[i], pts[i + 1]], fill=INK, width=int(5 * k))
            d.line(pts, fill=INK, width=int(3 * k))
for f in ADM:
    pr = f['properties']
    if pr.get('kind') == 'barrio' and pr.get('name') in NB:
        c_ = _to(shape(f['geometry'])).buffer(0).representative_point(); x, y = px(c_.x, c_.y)
        if pr['name'] in LABEL_AT: x, y = px(*_t.transform(*LABEL_AT[pr['name']]))
        if MODE == 'power':   # keep the name clear of the numbered discs
            tw = d.textlength(pr['name'].upper(), font=fnt('b', 28 * k))
            for _ in range(3):
                if any(abs(px_ - x) < tw / 2 + 34 * k and abs(py_ - y) < 46 * k for px_, py_, _q in PTS): y -= 52 * k
        if 0 < x < W and 0 < y < H: lab(x, y, pr['name'].upper(), 28, INK, 'b', 'mm', halo=8)
key.append(('ld', INK, 'Distrito Norte (OSM boundary)'))
INFO = []
if MODE == 'flood':   # the numbers behind the picture, computed here from the same layers
    from shapely.ops import unary_union as _uu
    norte = [_to(shape(f['geometry'])).buffer(0) for f in ADM if f['properties'].get('kind') == 'distrito' and f['properties'].get('name') == 'Norte'][0]
    zs = {n: _uu([shape(f['geometry']).buffer(0) for f in json.load(open(os.path.join(FL, n + '.json')))['features']]) for n in ('q10', 'q100', 'q500')}
    ha = {n: norte.intersection(g).area / 1e4 for n, g in zs.items()}
    ap = {f['properties']['codigo_sub']: f['properties'] for f in json.load(open(os.path.join(FL, 'arpsi.json')))['features']}
    m_ = ap.get('ES050_APSFR_GE002-01', {}); b_ = ap.get('ES050_APSFR_GE014-02', {})
    _yn = lambda v: {'SI': 'yes', 'NO': 'no'}.get(str(v).upper(), 'not stated')
    _mon = lambda v: (['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'][int(v[5:7]) - 1] + ' ' + v[:4]) if v else 'not stated'
    INFO = [('h', 'WHAT THE OFFICIAL FLOOD MAP SAYS'),
            ('t', 'The Zona Norte itself is almost outside the modelled flood zones:'),
            ('t', 'of its %.1f km², %.1f ha lie in the 100-year zone and %.1f ha in the 500-year' % (norte.area / 1e6, ha['q100'], ha['q500'])),
            ('t', 'zone — narrow edges of Almanjáyar and Casería de Montijo.'),
            ('t', ''),
            ('t', 'The risk is on the plain to the west and north (Juncaril, Morcillo):'),
            ('t', 'ARPSI "%s", %.1f km: %d historical floods recorded, the last in %s;' % (m_.get('nombre_sub', 'Maracena'), m_.get('longitud_s', 0), m_.get('num_inun', 0), _mon(m_.get('fecha_ulti')))),
            ('t', 'consequences for health: %s, for the economy: %s.' % (_yn(m_.get('cons_salud')), _yn(m_.get('cons_econo')))),
            ('t', ''),
            ('t', 'Río Beiro, %.1f km through Granada: ARPSI (with the Genil, %d floods recorded).' % (b_.get('longitud_s', 0), b_.get('num_inun', 0)))]
if MODE == 'power':
    for x, y, q in PTS:
        r = 27 * k; col = RED if q['kind'] == 'homes' else INK
        if q['kind'] == 'outside': d.ellipse([x - r, y - r, x + r, y + r], fill=WHITE, outline=RED, width=int(6 * k)); fc = RED
        else: d.ellipse([x - r, y - r, x + r, y + r], fill=col, outline=WHITE, width=int(5 * k)); fc = WHITE
        d.text((x, y + 1 * k), str(q['n']), font=fnt('b', 30 * k), fill=fc, anchor='mm')
    # the information column, right, left-aligned, wrapped
    cx0, cw = 0.695 * W, 0.285 * W; yy = 70 * k
    def wrap(t, f_):
        out, ln = [], ''
        for w_ in t.split():
            if d.textlength((ln + ' ' + w_).strip(), font=f_) > cw and ln: out.append(ln); ln = w_
            else: ln = (ln + ' ' + w_).strip()
        return out + ([ln] if ln else [])
    for kind, t in INFO_P:
        if kind == 'h': d.text((cx0, yy), t, font=fnt('b', 30 * k), fill=RED, anchor='lm', stroke_width=int(7 * k), stroke_fill=WHITE); yy += 52 * k; continue
        if kind == 's': yy += 22 * k; continue
        f_ = fnt('b' if kind == 'b' else 'r', 27 * k)
        for ln in wrap(t, f_): d.text((cx0, yy), ln, font=f_, fill=INK, anchor='lm', stroke_width=int(7 * k), stroke_fill=WHITE); yy += 38 * k
        yy += 8 * k
    for q in POINTS:
        r = 17 * k; x_ = cx0 + r; col = RED if q['kind'] == 'homes' else INK
        if q['kind'] == 'outside': d.ellipse([x_ - r, yy - r, x_ + r, yy + r], fill=WHITE, outline=RED, width=int(4 * k)); fc = RED
        else: d.ellipse([x_ - r, yy - r, x_ + r, yy + r], fill=col, outline=WHITE, width=int(3 * k)); fc = WHITE
        d.text((x_, yy + 1 * k), str(q['n']), font=fnt('b', 21 * k), fill=fc, anchor='mm')
        f_ = fnt('r', 25 * k); cw0 = cw; cw = cw - 50 * k
        for j, ln in enumerate(wrap(q['text'], f_)): d.text((cx0 + 50 * k, yy), ln, font=f_, fill=INK, anchor='lm', stroke_width=int(7 * k), stroke_fill=WHITE); yy += 35 * k
        cw = cw0; yy += 12 * k
kk = k * float(os.environ.get('KEY_SCALE', 1))   # owner, 1 Dec: "make the key smaller" (KEY_SCALE=0.6, as the other slides)
f_k = fnt('r', 30 * kk); x0 = 70 * k; y = H - 70 * k - 52 * kk * len(key)
SQ = 38 * kk                                         # owner, 1 Dec: key swatches square, not oblong; lines as wide as a square
for sym, col, t in key:
    cy = y + 26 * kk
    if sym == 'c': d.rectangle([x0, cy - SQ / 2, x0 + SQ, cy + SQ / 2], fill=tuple(col), outline=RED, width=max(1, int(3 * kk)))
    elif sym == 'l': d.line([(x0, cy), (x0 + SQ, cy)], fill=tuple(col), width=max(1, int(7 * kk)))
    elif sym in ('n', 'nb'): r = 19 * kk; d.ellipse([x0 + SQ / 2 - r, cy - r, x0 + SQ / 2 + r, cy + r], fill=tuple(col), outline=WHITE, width=max(1, int(4 * kk)))
    elif sym == 'tri': r = 16 * kk; xx_ = x0 + SQ / 2; d.polygon([(xx_, cy - r), (xx_ + r * 0.95, cy + r * 0.7), (xx_ - r * 0.95, cy + r * 0.7)], fill=tuple(col))
    elif sym == 'ld':
        for xx in range(int(x0), int(x0 + SQ), max(1, int(14 * kk))): d.line([(xx, cy), (min(xx + 8 * kk, x0 + SQ), cy)], fill=tuple(col), width=max(1, int(5 * kk)))
    d.text((x0 + SQ + 26 * kk, cy), t, font=f_k if sym else fnt('r', 26 * kk), fill=INK if sym else GREY, anchor='lm', stroke_width=max(2, int(7 * kk)), stroke_fill=WHITE); y += 52 * kk
yy = 70 * k; xi = W - 70 * k
if os.environ.get('NO_INFO') == '1': INFO = []   # owner, 1 Dec: "remove the explanation and the title"
for kind, t in INFO:   # the information block, top right on the empty hills, right-aligned to the edge
    if kind == 'h': d.text((xi, yy), t, font=fnt('b', 30 * k), fill=RED, anchor='rm', stroke_width=int(7 * k), stroke_fill=WHITE); yy += 58 * k
    else: d.text((xi, yy), t, font=fnt('r', 28 * k), fill=INK, anchor='rm', stroke_width=int(7 * k), stroke_fill=WHITE); yy += (42 if t else 22) * k
d.text((W - 60 * k, H - 40 * k), SRC, font=fnt('r', 22 * k), fill=GREY, anchor='rm', stroke_width=int(6 * k), stroke_fill=WHITE)
im.resize((3840, 2160), Image.LANCZOS).save(OUT, optimize=True); print('written', OUT, '| frame px', W, H)
