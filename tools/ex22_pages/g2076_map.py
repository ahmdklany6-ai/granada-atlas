"""Presentation · "Granada 2076" research maps on the 16:9 frame round the Armilla air base and the five towns (owner, 30 Nov 2026:
"read this information, understand it and get out everything you can"). Drawn on the full-page A1 plan (base_plan.py, faded, with
plan_labels.py's town names), no title, no scale bar, no north arrow (the owner's rule for 16:9 slides); key bottom left.
Modes (argv[1]):
  mobility  the metro line 1 southern extension (built, in testing, Nov 2026; OSM railway=construction ways), its stops — the
            three with an OSM / project position and the four whose position is interpolated from the project's chainage (marked
            ≈; "Los Chopos" has no published position and is not drawn) — and the cycle-pedestrian ring round the base (complete
            26 May 2026; OSM highway=cycleway/path round the fence).
  plans     the five municipal plans side by side: each town's plan in force (its year, large, in red), the plan in preparation,
            its growth capacity and what it says about the base, with the town's share of the base; the regional plan's rule for
            the base in the middle. Figures from the research reports (<G>/reports/A_, B1_, B2_), each from the plan's own text.
  growth    planned growth: developable land (not developed / with its plan approved) and urban land still to complete, from the
            Diputación de Granada's planning IDE (idegranada.dipgra.es, URBANISMO, CLASIFICACION_DEL_SUELO layers 6 and 7).
  zoning    (owner, 7 Dec 2026) the towns' plans as the municipalities draw them, zoomed on the base (FRAME): land class, global use of the
            sectors, general systems; Diputación IDE layers ESTRUCTURA_GENERAL_3, CLASIFICACION_DEL_SUELO_5/6/7, SUELO_INDUSTRIAL_9.
  base      what binds the base itself: the aeronautical easements (RD 118/2019) as the height still allowed above the ground
            (data/ex21/allowed_height.png, the atlas's own calculation — approximate, 25 m grid), the POTAUG zone and its rules.
Data: <G>/src/07_transport/osm/c1_transport_airbase_osm.geojson and <G>/src/05_alhendin/osm/base_ring_osm_2026-11-30.geojson
(research agents' OSM extracts of 30 Nov 2026, ODbL); sources of status and figures: <G>/reports/C1_transport_airbase.md.
Usage: python3 tools/ex22_pages/g2076_map.py <mode> <A1F frame.json> <plan with labels.png> <G dir> <out.png>
  env FONT_DIR, FADE (default 0.5), FRAME (x0,y0,x1,y1; default 437600,4106275,448000,4112125).
Not part of the site or of the tests."""
import os, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from pyproj import Transformer
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _bw
Image.MAX_IMAGE_PIXELS = None

MODE, A1F, PLAN, G, OUT = sys.argv[1:6]
FD = os.environ.get('FONT_DIR', '')
fnt = lambda w, px: ImageFont.truetype(os.path.join(FD, {'b': 'IBMPlexSans-SemiBold.ttf', 'r': 'IBMPlexSans-Regular.ttf', 'm': 'IBMPlexSans-Medium.ttf'}[w]) if FD else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', int(px))
hexrgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
RED = hexrgb(_bw._P['red']); INK = (26, 26, 26); GREY = (90, 90, 90); WHITE = (255, 255, 255)
T = Transformer.from_crs(4326, 25830, always_xy=True)
AX0, AY0, AX1, AY1 = json.load(open(A1F))['frame']
FX0, FY0, FX1, FY1 = map(float, os.environ.get('FRAME', '437600,4106275,448000,4112125').split(','))
pl = Image.open(PLAN).convert('L'); AR = (AX1 - AX0) / pl.width
c = pl.crop((round((FX0 - AX0) / AR), round((AY1 - FY1) / AR), round((FX1 - AX0) / AR), round((AY1 - FY0) / AR)))
W, H = c.size; RES = (FX1 - FX0) / W; k = 2.1167 / RES                     # k: sizes below are set for the A1 plan's pixels
base = 255 - (255 - np.asarray(c, np.float32)) * float(os.environ.get('FADE', 0.5))
im = Image.fromarray(base.astype(np.uint8)).convert('RGB'); d = ImageDraw.Draw(im)
px = lambda x, y: ((x - FX0) / RES, (FY1 - y) / RES)
ll = lambda lon, lat: px(*T.transform(lon, lat))
geo = lambda f: json.load(open(f))['features']


def line(pts, fill, w, casing=None, dash=None):
    if casing: d.line(pts, fill=casing, width=int(w + 8 * k), joint='curve')
    if not dash: d.line(pts, fill=fill, width=int(w), joint='curve'); return
    on, off = dash; L = 0.0
    for a, b in zip(pts, pts[1:]):
        s = float(np.hypot(b[0] - a[0], b[1] - a[1])); n = max(1, int(s / 3))
        for i in range(n):
            p = (a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n); q = (a[0] + (b[0] - a[0]) * (i + 1) / n, a[1] + (b[1] - a[1]) * (i + 1) / n)
            if (L % (on + off)) < on: d.line([p, q], fill=fill, width=int(w))
            L += s / n


def lab(x, y, t, size, fill=INK, w='b', anchor='lm', halo=8, sp=0.06):
    f = fnt(w, size * k); wd = sum(d.textlength(ch, font=f) for ch in t) + f.size * sp * (len(t) - 1)
    cx = x - wd / 2 if anchor == 'mm' else x - wd if anchor == 'rm' else x
    for ch in t:
        d.text((cx, y), ch, font=f, fill=fill, anchor='lm', stroke_width=int(halo * k), stroke_fill=WHITE); cx += d.textlength(ch, font=f) + f.size * sp
    return wd


def fence(poly):   # the base: black line with white dashes (the analysis style's fence)
    pts = [px(x, y) for x, y in (T.transform(*p[:2]) for p in poly)]
    d.line(pts + [pts[1]], fill=INK, width=int(7 * k), joint='curve'); line(pts + [pts[1]], WHITE, 2.5 * k, dash=(14 * k, 12 * k))


C1 = geo(os.path.join(G, 'src', '07_transport', 'osm', 'c1_transport_airbase_osm.geojson'))
RING = geo(os.path.join(G, 'src', '05_alhendin', 'osm', 'base_ring_osm_2026-11-30.geojson'))
BASE = [f for f in C1 if f['properties'].get('kind') == 'airbase'][0]['geometry']['coordinates'][0]
from shapely.geometry import Polygon as _Poly
_c = _Poly([T.transform(*q[:2]) for q in BASE]).representative_point(); BCX, BCY = px(_c.x, _c.y)   # a point well inside the base
if MODE == 'mobility': lab(BCX, BCY, 'ARMILLA AIR BASE', 30, (120, 120, 120), 'b', 'mm', sp=0.25)   # the base: its name, inside
ONLY = os.environ.get('ONLY')   # owner, 30 Nov: "every item of the key alone, for every map": draw only this key symbol
on = lambda t: not ONLY or ONLY == t
key = []
SRC = 'Plan: OSM, IGN MDT25 & PNOA · metro, ring: OpenStreetMap (ODbL), 30 Nov 2026 · status: Junta de Andalucía, Diputación de Granada'
if MODE == 'mobility':
    for f in (RING if on('ring') else []):   # the ring: every cycleway / path piece of the OSM extract round the fence
        p = f['properties']
        if f['geometry']['type'] != 'LineString' or p.get('highway') not in ('cycleway', 'path'): continue
        line([ll(*q[:2]) for q in f['geometry']['coordinates']], RED, 7 * k, casing=WHITE, dash=(22 * k, 14 * k))
    VAU = os.path.join(G, 'src', 'extra2', 'vau5_alt1_traced_25830.geojson')
    if os.path.exists(VAU) and on('vau'):   # VAU-5 Alternativa 1: planned road (preliminary design, public information Jun–Jul 2026), traced, approximate
        for f in geo(VAU):
            pts = [px(x, y) for x, y in f['geometry']['coordinates']]
            line(pts, WHITE, 26 * k); line(pts, INK, 14 * k, dash=(30 * k, 18 * k))
        vx, vy = px(440150, 4110700); lab(vx, vy, 'VAU-5', 30, INK, 'b', 'mm')
    cor = [(442700, 4106700), (444300, 4107500), (446000, 4108700), (446500, 4110300), (446700, 4111900)]   # schematic only
    cp = [px(*q) for q in cor]; from scipy.interpolate import make_interp_spline as _sp
    tt = np.linspace(0, 1, len(cp)); sp_ = _sp(tt, np.array(cp), k=3); cps = [tuple(v) for v in sp_(np.linspace(0, 1, 80))]
    if on('cor'): line(cps, (79, 110, 128), 9 * k, dash=(6 * k, 14 * k)); ex_, ey_ = cps[-1]; d.polygon([(ex_, ey_ - 30 * k), (ex_ - 18 * k, ey_ + 6 * k), (ex_ + 18 * k, ey_ + 6 * k)], fill=(79, 110, 128))
    mx_, my_ = cps[45]
    if on('cor'): lab(mx_ + 30 * k, my_, 'future high-capacity corridor', 24, (79, 110, 128), 'b'); lab(mx_ + 30 * k, my_ + 34 * k, 'Alhendín–Ogíjares–Granada (schematic)', 22, (79, 110, 128), 'r')
    for f in (C1 if on('metro') else []):
        if f['properties'].get('kind') == 'metro_construction':
            line([ll(*q[:2]) for q in f['geometry']['coordinates']], RED, 15 * k, casing=WHITE)
    names = {'Armilla (existing terminus)': ('LINE 1 TERMINUS', 'to Granada ↑', 'r'), 'San Cayetano': ('SAN CAYETANO', '', 'a'),
             'La Paz': ('LA PAZ', '', 'b'), 'Churriana de la Vega': ('CHURRIANA', '', 'a'), 'Arabuleila': ('ARABULEILA', '', 'b'),
             'La Gloria interchange': ('LA GLORIA', '', 'a'), 'Las Gabias terminus': ('LAS GABIAS', '', 'l')}
    for f in C1:
        p = f['properties']
        if not str(p.get('kind', '')).startswith('metro_stop') or not on('stop'): continue
        nm = next((v for kk, v in names.items() if p['name'].startswith(kk)), None)
        if not nm: continue
        x, y = ll(*f['geometry']['coordinates'][:2]); r = 17 * k
        d.ellipse([x - r, y - r, x + r, y + r], fill=WHITE, outline=RED if nm[2] != 'r' else INK, width=int(7 * k))
        t, sub, pos = nm; size = 28
        if pos == 'a': lab(x, y - 50 * k, t, size, anchor='mm')
        elif pos == 'b': lab(x, y + 50 * k, t, size, anchor='mm')
        elif pos == 'r': lab(x + 30 * k, y - 40 * k, t, size); lab(x + 30 * k, y - 4 * k, sub, 24, GREY, 'r')
        else: lab(x - 30 * k, y, t, size, anchor='rm')
    key = [('metro', 'Metro line 1, southern extension: built, in testing (Nov 2026), opening announced "in the coming months"'),
           ('', '4.6 km, 7 new stops · works €87.4 M (EU Next Generation) · Junta de Andalucía'),
           ('stop', 'Stop — 4 of the 7 positions estimated from the project chainage; Los Chopos not published, not drawn'),
           ('ring', 'Cycle-pedestrian ring round the base, ~8.5 km, complete since 26 May 2026 (last 3.4 km: Diputación, €1.43 M)'),
           ('vau', 'VAU-5 bypass (Alternativa 1): preliminary design, public information ended 21 Jul 2026; not approved, not built'),
           ('cor', 'Future corridor Alhendín–Ogíjares–Granada: in the metropolitan transport plan (2025), mode and route undecided — drawn schematically'),
           ('', 'route traced from the Junta\'s route image (press, Jun 2026): approximate, up to ±300 m · design contract €96,860.50 (BOPA 49, 2 Oct 2026)')]
if MODE == 'plans':
    TOWNS = [  # anchor (lon, lat), callout corner (share of W, H), year, lines — figures checked in the research reports
        ('CHURRIANA DE LA VEGA', (-3.6444, 37.1497), (0.03, 0.05), '2015', ['PGOU 2015 in force (BOJA 31 Jul 2015)',
         'art. 5.30 takes over the POTAUG base zone; art. 1.6 sets up', 'a commission for an intermunicipal plan of the base land',
         'growth: 3 inherited sectors ≈ 14 ha, 562 dw + 388 dw in reforms', '29 % of the base']),
        ('ARMILLA', (-3.6250, 37.1440), (0.70, 0.05), '2007', ['PGOU 2007 in force only for built-up and rural land',
         'its growth land was refused in 2023 (BOJA 24 Aug 2023)', 'new PGOM: in drafting (diagnosis phase, Oct 2026)',
         'no model, figures or maps yet', '3 % of the base']),
        ('LAS GABIAS', (-3.6697, 37.1336), (0.03, 0.47), '1997', ['NNSS 1997, adapted to the LOUA 2009 (BOP 4 Jan 2010)',
         'capacity +5,216 dwellings, horizon 27,472 residents', '(24,135 in 2024); no new general plan, only announced',
         'base land: rural, inside the POTAUG zone', '41 % of the base']),
        ('ALHENDÍN', (-3.6458, 37.1083), (0.30, 0.74), '2005', ['PGOU 2005 in force (BOJA 21 Jul 2005)',
         'art. 5.14 restates the POTAUG zone; no new plan found', '12 housing sectors, 94.7 ha (≤ 75 dw/ha) + business park IND-01, 344 ha',
         '25 % of the base']),
        ('OGÍJARES', (-3.6064, 37.1194), (0.73, 0.36), '1993', ['NNSS 1993 still in force (2003 plan annulled)',
         'new PGOM: initial approval Jul 2024, again Apr 2026', 'draft 2023: 6 areas, 190.8 ha, 2,181 dw (PTS campus extension)',
         'none of them touches the base', '2 % of the base'])]
    fy, fn, fl = fnt('b', 120 * k), fnt('b', 34 * k), fnt('r', 27 * k)
    for name, a, (cx, cy), yr, lines in TOWNS:
        X, Y = cx * W, cy * H; ax, ay = ll(*a)
        wy = d.textlength(yr, font=fy); d.text((X, Y + 60 * k), yr, font=fy, fill=RED, anchor='lm', stroke_width=int(10 * k), stroke_fill=WHITE)
        lab(X + wy + 28 * k, Y + 38 * k, name, 34, INK, 'b')
        d.text((X + wy + 28 * k, Y + 84 * k), 'plan in force since', font=fnt('r', 26 * k), fill=GREY, anchor='lm', stroke_width=int(6 * k), stroke_fill=WHITE)
        yy = Y + 160 * k
        for i, t in enumerate(lines):
            last = i == len(lines) - 1
            d.text((X, yy), t, font=fnt('b' if last else 'r', 27 * k), fill=RED if last else INK, anchor='lm', stroke_width=int(7 * k), stroke_fill=WHITE); yy += 40 * k
    bx, by = BCX, BCY - 40 * k
    lab(bx, by - 70 * k, 'ARMILLA AIR BASE', 30, (110, 110, 110), 'b', 'mm', sp=0.25)
    for i, t in enumerate(['POTAUG 1999, art. 4.27–4.30: aim = its dismantling;', 'then one Plan Especial for the five towns;',
                           'until then, nothing may be built. No town plans it.']):
        d.text((bx, by - 10 * k + i * 40 * k), t, font=fnt('r', 27 * k), fill=INK, anchor='mm', stroke_width=int(7 * k), stroke_fill=WHITE)
    key = [('', 'Year: the general plan each town builds under today · figures from the plans themselves (BOJA / BOP / municipal documents), Nov 2026')]
    SRC = 'Plan: OSM, IGN MDT25 & PNOA · plans: BOJA, BOP Granada, municipal documents · base shares: Catastro outlines (atlas, Nov 2026)'
if MODE == 'base':
    E = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'ex21', 'easements.json')))
    ex0, ey0, ex1, ey1 = E['extent']; ah = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'ex21', 'allowed_height.png')).convert('RGBA')
    sc = ah.width / (ex1 - ex0)                                   # px per metre of the height picture
    crop = ah.crop((round((FX0 - ex0) * sc), round((ey1 - FY1) * sc), round((FX1 - ex0) * sc), round((ey1 - FY0) * sc))).resize((W, H), Image.NEAREST)
    if ONLY and ONLY.startswith('h_'):   # one height class alone
        want = [tuple(c[3]) for c in E['classes'] if 'h_' + c[2] == ONLY][0]; a_ = np.asarray(crop).copy()
        keep_ = np.all(a_[..., :3] == np.array(want[:3]), -1); a_[~keep_, 3] = 0; crop = Image.fromarray(a_)
    if ONLY and not ONLY.startswith('h_'): crop = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    im.paste(crop, (0, 0), crop); d = ImageDraw.Draw(im)
    lab(BCX, BCY - 60 * k, 'ARMILLA AIR BASE', 30, INK, 'b', 'mm', sp=0.25)
    PJ = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'ex21', 'policy.json')))
    from shapely.geometry import Polygon as _P2, MultiPolygon as _MP
    for town, coords in (PJ['base_pieces'].items() if on('towns') else []):
        mp = _MP([_P2(q[0], q[1:]) for q in coords]) if isinstance(coords[0][0][0], list) else _P2(coords[0], coords[1:])
        for q in ([mp] if mp.geom_type == 'Polygon' else list(mp.geoms)): d.line([px(x, y) for x, y in q.exterior.coords], fill=INK, width=int(3 * k), joint='curve')
        share = PJ['base_split_km2'][town] / PJ['base_km2'] * 100
        if share > 5:
            c_ = mp.representative_point(); x, y = px(c_.x, c_.y); lab(x, y + 40 * k, '%s %.0f %%' % (town.replace(' de la Vega', ''), share), 24, INK, 'b', 'mm', halo=7)
    cls = [(tuple(c[3][:3]), c[2]) for c in E['classes']]
    key = [('cls', [(col, 'none' if t == 'above' else t.replace('-', '–') + ' m') for col, t in cls]),
           ('', 'Height still allowed above the ground by the base\'s aeronautical easements (RD 118/2019); "none": the ground is already above the limit; white: over 60 m or no limit surface'),
           ('', 'Approximate: the lowest limit surface (TIN between the published 3D lines) minus IGN MDT25 ground, 25 m grid — not the legal value'),
           ('', 'Rules: any building, installation or planting in the easement areas needs Defence\'s prior agreement (RD 118/2019 art. 9.2);'),
           ('', 'since Ley 8/2025 the easements are changed by ministerial order. POTAUG art. 4.30: no building on the base until its Plan Especial.'),
           ('', 'Base land by town (black lines): Las Gabias 41 %, Churriana 29 %, Alhendín 25 %, Armilla 3 %, Ogíjares 2 % · relocation: no official plan (Nov 2026)')]
    SRC = 'Plan: OSM, IGN MDT25 & PNOA · easements: Ministerio de Defensa KMZ of RD 118/2019 ("Origen de los datos: Ministerio de Defensa") · atlas calculation'
if MODE == 'growth':   # owner, 30 Nov: planned growth from the Diputación de Granada's planning IDE (idegranada.dipgra.es, URBANISMO)
    from shapely.geometry import shape as _sh
    DG = os.path.join(G, 'src', '11_gis', 'dipgra')
    FIVE = {'18021', '18062', '18905', '18014', '18145'}
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    hat = Image.new('L', (W, H), 0); hd = ImageDraw.Draw(hat); labels = []
    polys = lambda g: [g] if g.geom_type == 'Polygon' else list(g.geoms)
    for l, kind in ((7, 'sector'), (6, 'unit')):
        for f in json.load(open(os.path.join(DG, 'CLASIFICACION_DEL_SUELO_%d.geojson' % l)))['features']:
            pr = f['properties']
            if str(pr.get('codigo_ine')) not in FIVE or not f.get('geometry'): continue
            g = _sh(f['geometry']); st = str(pr.get('SIT_PLAN') or '').upper()
            todo = (not st.strip()) or 'SIN DESARROLLAR' in st or st == 'NONE'
            for q in polys(g):
                pts = [px(x, y) for x, y in q.exterior.coords]
                if not on('line' if kind != 'sector' else 'fill' if todo else 'hatch'): continue
                if kind == 'sector' and todo: ld.polygon(pts, fill=RED + (200,))
                elif kind == 'sector': ld.polygon(pts, fill=RED + (70,)); hd.polygon(pts, fill=255)
                ld.line(pts + [pts[1]], fill=RED + (255,), width=int((5 if kind == 'sector' else 4) * k), joint='curve')
            nm = str(pr.get('NOMBRE') or '').strip()
            if kind == 'sector' and nm and nm != 'None' and g.area > 25000 and on('fill' if todo else 'hatch'):
                c_ = g.representative_point(); labels.append((px(c_.x, c_.y), nm))
    OGI = os.path.join(G, 'src', '06_ogijares', 'press', 'ogi_pgom2024_atu_traced_25830.geojson')
    ogi_labels = []
    if os.path.exists(OGI) and on('dots'):   # Ogíjares: the new PGOM's proposed areas (initial approval, not in force) — traced from the town's zoning image
        dot = Image.new('L', (W, H), 0); dd_ = ImageDraw.Draw(dot)
        for f in json.load(open(OGI))['features']:
            g = _sh(f['geometry'])
            for q in polys(g):
                pts = [px(x, y) for x, y in q.exterior.coords]; dd_.polygon(pts, fill=255); ogi_labels.append(pts)
            c_ = g.representative_point(); nm = f['properties']['name'].split(' (')[0].replace('ATU ', '').replace('Actividades Industriales', 'Industry').replace('Residencial', 'Housing').replace('SSGG EL', 'Open space')
            labels.append((px(c_.x, c_.y), nm))
        dots = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dds = ImageDraw.Draw(dots); st_ = int(22 * k)
        for yy in range(0, H, st_):
            for xx in range(((yy // st_) % 2) * st_ // 2, W, st_): dds.ellipse([xx - 3.5 * k, yy - 3.5 * k, xx + 3.5 * k, yy + 3.5 * k], fill=RED + (255,))
        dots.putalpha(Image.fromarray(np.minimum(np.asarray(dots)[..., 3], np.asarray(dot)).astype(np.uint8)))
    hh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); hdd = ImageDraw.Draw(hh)
    for xx in range(-H, W, int(16 * k)): hdd.line([(xx, H), (xx + H, 0)], fill=RED + (255,), width=max(1, int(3 * k)))
    hh.putalpha(Image.fromarray(np.minimum(np.asarray(hh)[..., 3], np.asarray(hat)).astype(np.uint8)))
    im.paste(lay, (0, 0), lay); im.paste(hh, (0, 0), hh)
    if ogi_labels: im.paste(dots, (0, 0), dots)
    d = ImageDraw.Draw(im)
    for pts in ogi_labels: line(pts + [pts[1]], RED, 5 * k, dash=(18 * k, 10 * k))
    for (x, y), nm in labels:
        if 0 < x < W and 0 < y < H: lab(x, y, nm, 22, INK, 'b', 'mm', halo=6, sp=0.04)
    lab(BCX, BCY, 'ARMILLA AIR BASE', 30, (120, 120, 120), 'b', 'mm', sp=0.25)
    _d2u = lambda dx, dy: (FX0 + dx / 1920 * (FX1 - FX0), FY1 - dy / 1080 * (FY1 - FY0))
    for (dx, dy), t in () if ONLY else (((958, 192), 'plan in force: PGOU 2015'), ((1290, 246), 'PGOU 2007 (partly); new PGOM in drafting'), ((392, 518), 'NNSS 1997, adapted 2009'),
                        ((1530, 695), 'NNSS 1993; new PGOM proposed'), ((950, 928), 'PGOU 2005')):
        x, y = px(*_d2u(dx, dy + 30)); lab(x, y, t, 24, RED, 'b', 'mm', halo=7, sp=0.02)
    key = [('fill', 'Developable land (suelo urbanizable), not developed yet — the towns\' growth reserve in their plans in force'),
           ('hatch', 'Developable land with its partial plan or urbanisation project approved (being built or built)'),
           ('line', 'Urban land still to be completed (suelo urbano no consolidado: execution units, reform areas)'),
           ('dots', 'Ogíjares, new PGOM (initial approval Jul 2024, again Apr 2026; NOT in force): proposed areas, traced from the town\'s zoning image, ±30 m'),
           ('', 'Red text under each town: its general plan in force. Population of the five towns: 91,682 (2025) → 105,109 (2040, IECA projection), +14.6 %')]
    SRC = 'Plan: OSM, IGN MDT25 & PNOA · planning: Diputación de Granada, IDE Granada (30 Nov 2026) · Ogíjares PGOM: Ayuntamiento de Ogíjares via Ahora Granada, Jul 2024'
from shapely.geometry import shape as _shp


def _polys(g): return [g] if g.geom_type == 'Polygon' else [q for q in getattr(g, 'geoms', []) if q.geom_type == 'Polygon']


def area_fill(geoms, style, alpha=150):   # style: 'fill' | 'light' | 'hatch' | 'dots' | 'outline' | 'dash'
    global d
    msk = Image.new('L', (W, H), 0); md = ImageDraw.Draw(msk)
    for g in geoms:
        for q in _polys(g): md.polygon([px(x, y) for x, y in q.exterior.coords], fill=255)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    if style in ('fill', 'light'): ld.rectangle([0, 0, W, H], fill=RED + ((200 if style == 'fill' else 80),))
    elif style == 'hatch':
        for xx in range(-H, W, int(16 * k)): ld.line([(xx, H), (xx + H, 0)], fill=RED + (255,), width=max(1, int(3 * k)))
    elif style == 'dots':
        st_ = int(22 * k)
        for yy in range(0, H, st_):
            for xx in range(((yy // st_) % 2) * st_ // 2, W, st_): ld.ellipse([xx - 3.5 * k, yy - 3.5 * k, xx + 3.5 * k, yy + 3.5 * k], fill=RED + (255,))
    lay.putalpha(Image.fromarray(np.minimum(np.asarray(lay)[..., 3], np.asarray(msk)).astype(np.uint8)))
    im.paste(lay, (0, 0), lay); d = ImageDraw.Draw(im)
    for g in geoms:
        for q in _polys(g):
            pts = [px(x, y) for x, y in q.exterior.coords]
            if style == 'dash' or style == 'dots': line(pts + [pts[1]], RED, 5 * k, dash=(18 * k, 10 * k))
            else: d.line(pts + [pts[1]], fill=RED, width=int(4 * k), joint='curve')


def gj(path): return [(_shp(f['geometry']), f['properties']) for f in json.load(open(path))['features'] if f.get('geometry')]


FIVE = {'18021', '18062', '18905', '18014', '18145'}
DG = os.path.join(G, 'src', '11_gis', 'dipgra'); EX2 = os.path.join(G, 'src', 'extra2'); OGIF = os.path.join(G, 'src', '06_ogijares', 'press', 'ogi_pgom2024_atu_traced_25830.geojson')
if MODE == 'economy':   # employment land: industrial estates (Diputación inventory), the health-science park, the big retail, proposals
    ex, plan = [], []
    for g, pr in gj(os.path.join(DG, 'SUELO_INDUSTRIAL_9.geojson')):
        if str(pr.get('codigo_ine')) not in FIVE: continue
        built = str(pr.get('URBANIZADO') or '').upper().startswith('S')
        (ex if built else plan).append(g)
        nm = str(pr.get('NOMBRE') or '')
        if nm and nm != 'None' and g.area > 40000:
            c_ = g.representative_point(); x, y = px(c_.x, c_.y)
            if 0 < x < W and 0 < y < H: lab(x, y, nm.replace('POLÍGONO INDUSTRIAL', 'P.I.').replace('Polígono Industrial', 'P.I.').replace('Polígono Tecnológico', 'P.T.'), 22, INK, 'b', 'mm', halo=6, sp=0.03)
    area_fill(ex if on('fill') else [], 'fill'); area_fill(plan if on('hatch') else [], 'hatch')
    og = [g for g, pr in gj(OGIF) if any(t in pr['name'] for t in ('Salud', 'Industr'))] if os.path.exists(OGIF) else []
    area_fill(og if on('dots') else [], 'dots')
    for g, pr in (gj(OGIF) if os.path.exists(OGIF) and on('dots') else []):
        if any(t in pr['name'] for t in ('Salud', 'Industr')):
            c_ = g.representative_point(); x, y = px(c_.x, c_.y); lab(x, y, 'PTS extension' if 'Salud' in pr['name'] else 'industry (proposed)', 24, INK, 'b', 'mm', halo=7)
    for t, (ux, uy), sub in () if ONLY else (('HEALTH SCIENCE PARK (PTS)', (446377, 4111341), '8,900 jobs, 130 firms (2024)'),):   # OSM way 365201175
        x, y = px(ux, uy); r = 16 * k; d.ellipse([x - r, y - r, x + r, y + r], fill=INK, outline=WHITE, width=int(5 * k))
        lab(x + 28 * k, y - 16 * k, t, 26, INK, 'b'); lab(x + 28 * k, y + 20 * k, sub, 22, GREY, 'r')
    ax_, ay_ = W * 0.30, H * 0.985
    if not ONLY: d.line([(ax_, ay_ - 120 * k), (ax_, ay_ - 20 * k)], fill=INK, width=int(6 * k)); d.polygon([(ax_ - 18 * k, ay_ - 40 * k), (ax_ + 18 * k, ay_ - 40 * k), (ax_, ay_ - 5 * k)], fill=INK)
    if not ONLY: lab(ax_ + 30 * k, ay_ - 100 * k, 'CITAI / IFMIF-DONES, ESCÚZAR  ↓ 10.7 km', 26, INK, 'b'); lab(ax_ + 30 * k, ay_ - 62 * k, '≈393 ha industrial-technology estate; EU €202 M for IFMIF-DONES (Jul 2025)', 22, GREY, 'r')
    lab(BCX, BCY, 'ARMILLA AIR BASE', 30, (120, 120, 120), 'b', 'mm', sp=0.25)
    key = [('fill', 'Industrial / business land, urbanised (Diputación de Granada inventory: P.I. Río Dílar, Paseo de la Habana, P.T. San Nicolás, ALÍN…)'),
           ('hatch', 'Industrial land planned or not yet urbanised (e.g. Alhendín IND-01 "ALÍN", 344 ha; Armilla P.P.F.)'),
           ('dots', 'Ogíjares new PGOM, proposed (not in force): PTS / Health Campus extension and an industrial area — traced, approximate')]
    SRC = 'Plan: OSM, IGN MDT25 & PNOA · industrial land: Diputación de Granada IDE, Suelo industrial (30 Nov 2026) · PTS, CITAI: research reports (IECA, press)'
if MODE == 'environment':   # Vega protection and open space (POTAUG 1999, ORD-3), rivers, the ring, announced parks
    POT = os.path.join(EX2, 'potaug_ord3_traced_25830.geojson'); zz = gj(POT)
    sty = {'Exceptional productive value': 'fill', 'High productive value': 'light', 'Open-space system, exceptional productive value': 'hatch', 'Open-space system, ecological value': 'dots'}
    for nm, st in sty.items(): area_fill([g for g, pr in zz if pr['name'] == nm] if on(st) else [], st)
    for f in (RING if on('ringk') else []):
        pp = f['properties']
        if f['geometry']['type'] == 'LineString' and pp.get('highway') in ('cycleway', 'path'):
            line([ll(*q[:2]) for q in f['geometry']['coordinates']], INK, 6 * k, casing=WHITE, dash=(22 * k, 14 * k))
    for ft in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'vec', 'water.json')))['features']:
        nm = (ft['properties'].get('nm') or '')
        if nm in ('Río Dílar', 'Río Genil', 'Río Monachil') and ft['geometry']['type'] == 'LineString' and ft['properties'].get('ww') == 'river':
            line([ll(*q[:2]) for q in ft['geometry']['coordinates']], (79, 110, 128), 6 * k, casing=WHITE)
    for t, (ux, uy) in (('RÍO DÍLAR', (442250, 4109050)), ('RÍO MONACHIL', (446900, 4111750))):
        x, y = px(ux, uy); lab(x, y, t, 24, (79, 110, 128), 'b', 'mm', sp=0.15)
    lab(BCX, BCY - 50 * k, 'ARMILLA AIR BASE', 30, (110, 110, 110), 'b', 'mm', sp=0.25)
    for i, t in enumerate([] if ONLY else ['"Colonia Dávila": 10.5 ha asked for a metropolitan park (Diputación,', 'Apr 2024); "Parque Aviador Luis Dávila" announced by Churriana (2025).', 'Site and decision not published — not drawn.']):
        d.text((BCX, BCY + i * 38 * k), t, font=fnt('r', 25 * k), fill=INK, anchor='mm', stroke_width=int(7 * k), stroke_fill=WHITE)
    key = [('fill', 'Vega of exceptional productive value — protected by the regional plan (POTAUG 1999, ORD-3)'),
           ('light', 'Vega of high productive value — protected (POTAUG)'),
           ('hatch', 'Metropolitan open-space system on land of exceptional productive value (POTAUG)'),
           ('dots', 'Metropolitan open-space system of ecological value (POTAUG; e.g. Dílar corridor)'),
           ('ringk', 'Cycle-pedestrian ring round the base (complete May 2026)'),
           ('', 'POTAUG zones traced from the plan\'s 1:60,000 map ORD-3 and fitted on the base: approximate, ±150 m. The Plan Especial de la Vega (2017) is only initially approved.')]
    SRC = 'Plan: OSM, IGN MDT25 & PNOA · protection: POTAUG (Decreto 244/1999) map ORD-3 · ring, rivers: OpenStreetMap (ODbL)'
if MODE == 'synthesis':   # everything at once, one symbol per category, numbered as the checklist
    EXT = {'growth': [], 'ogi': [], 'ind': [], 'vega': []}
    for l in (7,):
        for f in json.load(open(os.path.join(DG, 'CLASIFICACION_DEL_SUELO_%d.geojson' % l)))['features']:
            pr = f['properties']
            if str(pr.get('codigo_ine')) in FIVE and f.get('geometry'): EXT['growth'].append(_shp(f['geometry']))
    EXT['ogi'] = [g for g, pr in gj(OGIF)] if os.path.exists(OGIF) else []
    EXT['ind'] = [g for g, pr in gj(os.path.join(DG, 'SUELO_INDUSTRIAL_9.geojson')) if str(pr.get('codigo_ine')) in FIVE]
    EXT['vega'] = [g for g, pr in gj(os.path.join(EX2, 'potaug_ord3_traced_25830.geojson')) if 'productive value' in pr['name'] and 'Open' not in pr['name']]
    for k_, st in (('vega', 'light'), ('growth', 'fill'), ('ind', 'hatch'), ('ogi', 'dots')): area_fill(EXT[k_] if on(st) else [], st)
    for f in (RING if on('ringk') else []):
        pp = f['properties']
        if f['geometry']['type'] == 'LineString' and pp.get('highway') in ('cycleway', 'path'):
            line([ll(*q[:2]) for q in f['geometry']['coordinates']], INK, 5 * k, casing=WHITE, dash=(18 * k, 12 * k))
    for f in (C1 if on('metro') else []):
        if f['properties'].get('kind') == 'metro_construction': line([ll(*q[:2]) for q in f['geometry']['coordinates']], RED, 15 * k, casing=WHITE)
    VAU = os.path.join(EX2, 'vau5_alt1_traced_25830.geojson')
    for f in (geo(VAU) if os.path.exists(VAU) and on('vau') else []):
        pts = [px(x, y) for x, y in f['geometry']['coordinates']]; line(pts, WHITE, 26 * k); line(pts, INK, 14 * k, dash=(30 * k, 18 * k))
    bz = _P2([T.transform(*q_[:2]) for q_ in BASE]) if False else None
    from shapely.geometry import Polygon as _P3
    area_fill([_P3([T.transform(*q_[:2]) for q_ in BASE])] if on('base5') else [], 'hatch')
    E_ = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'ex21', 'easements.json')))
    lab(BCX, BCY - 60 * k, 'ARMILLA AIR BASE', 32, INK, 'b', 'mm', sp=0.25)
    for i, t in enumerate([] if not on('base5') else ['POTAUG: dismantle, then one Plan Especial', 'height limits RD 118/2019 · no relocation plan']):
        d.text((BCX, BCY - 10 * k + i * 38 * k), t, font=fnt('r', 25 * k), fill=INK, anchor='mm', stroke_width=int(7 * k), stroke_fill=WHITE)
    def badge(x, y, n):
        r = 30 * k; d.ellipse([x - r, y - r, x + r, y + r], fill=RED, outline=WHITE, width=int(5 * k)); d.text((x, y + 2 * k), n, font=fnt('b', 30 * k), fill=WHITE, anchor='mm')
    for n, (lon, lat) in () and (('01', (-3.6440, 37.1532)), ('01', (-3.6800, 37.1450)), ('02', (-3.6150, 37.1290)), ('03', (-3.6560, 37.1060)), ('04', (-3.6700, 37.1260)), ('05', (-3.6350, 37.1300))):
        x, y = ll(lon, lat)
        if 0 < x < W and 0 < y < H: badge(x, y, n)
    key = [('metro', '01 Transport: metro extension (built, testing)'), ('vau', '01 VAU-5 bypass (preliminary design, approximate route)'),
           ('ringk', '01/04 Cycle-pedestrian ring round the base (complete)'),
           ('fill', '02 Housing growth: developable land in the plans in force (Diputación)'),
           ('dots', '02/03 Ogíjares new PGOM, proposed (housing, industry, PTS extension; not in force)'),
           ('hatch', '03 Economy: industrial / business land (Diputación inventory)'),
           ('light', '04 Environment: Vega protected for its productive value (POTAUG 1999, approximate)'),
           ('base5', '05 Air base: POTAUG zona de ordenación concertada (dismantle → one Plan Especial); height limits; no relocation plan')]
    SRC = 'Plan: OSM, IGN MDT25 & PNOA · Diputación de Granada IDE · POTAUG 1999 · Junta de Andalucía · OSM (ODbL) · research Nov 2026'
if MODE == 'zoning':   # (owner, 7 Dec 2026) the towns' plans as the municipalities draw them, zoomed on the base: land class + global use
    from shapely.geometry import Polygon as _PZ, box as _bz
    VIEW = _bz(FX0, FY0, FX1, FY1).buffer(200)
    def L_(n, five=True): return [(g.buffer(0), pr) for g, pr in gj(os.path.join(DG, n + '.geojson')) if (not five or str(pr.get('codigo_ine')) in FIVE) and g.intersects(VIEW)]
    def zf(geoms, col, a=170, out=None, ow=3, hat=None):
        msk = Image.new('L', (W, H), 0); md = ImageDraw.Draw(msk)
        for g in geoms:
            for q in _polys(g.intersection(VIEW)):
                md.polygon([px(x, y) for x, y in q.exterior.coords], fill=255)
                for h_ in q.interiors: md.polygon([px(x, y) for x, y in h_.coords], fill=0)
        lay = Image.new('RGBA', (W, H), col + (a,))
        if hat:
            ld = ImageDraw.Draw(lay)
            for xx in range(-H, W, int(15 * k)): ld.line([(xx, H), (xx + H, 0)], fill=hat + (255,), width=max(1, int(3 * k)))
        lay.putalpha(Image.fromarray(np.minimum(np.asarray(lay)[..., 3], np.asarray(msk)).astype(np.uint8)))
        im.paste(lay, (0, 0), lay)
        if out:
            dd = ImageDraw.Draw(im)
            for g in geoms:
                for q in _polys(g.intersection(VIEW)): dd.line([px(x, y) for x, y in q.exterior.coords], fill=out, width=max(1, int(ow * k)), joint='curve')
    # colours after the usual convention of the Andalusian plan sheets (urban / developable / rural; residential, industrial, tertiary;
    # open space green, facilities blue)
    ZC = {'urb': (240, 200, 186), 'uzb': (248, 226, 150), 'nu': (226, 234, 204), 'res': (222, 120, 104), 'ind': (168, 132, 196),
          'ter': (214, 150, 80), 'el': (120, 176, 96), 'eq': (96, 140, 200), 'inf': (170, 170, 170)}
    EST = L_('ESTRUCTURA_GENERAL_3', False)
    for cls_, kk in (('2', 'nu'), ('1', 'urb'), ('3', 'uzb')):
        zf([g for g, pr in EST if str(pr.get('ELEM_IDENT')) == cls_] if on(kk) else [], ZC[kk], 150)
    USE = {'1': 'ind', '2': 'res', '3': 'ter'}            # UGL_SG, global use, read from the sector names (Ind-01, SI-1 industrial; S.Ub, PP residential)
    SEC = L_('CLASIFICACION_DEL_SUELO_7') + L_('CLASIFICACION_DEL_SUELO_6')
    for u, kk in USE.items():
        gs = [(g, pr) for g, pr in SEC if str(pr.get('UGL_SG')) == u]
        zf([g for g, pr in gs if 'SIN DESARROLLAR' not in str(pr.get('SIT_PLAN', '')).upper()] if on(kk) else [], ZC[kk], 190, INK, 2)
        zf([g for g, pr in gs if 'SIN DESARROLLAR' in str(pr.get('SIT_PLAN', '')).upper()] if on(kk + 'h') else [], ZC[kk], 110, INK, 2, hat=ZC[kk])
    zf([g for g, pr in L_('SUELO_INDUSTRIAL_9')] if on('ind') else [], ZC['ind'], 150, INK, 2)
    SGs = L_('CLASIFICACION_DEL_SUELO_5')
    for u, kk in (('4', 'el'), ('5', 'eq'), ('6', 'inf')): zf([g for g, pr in SGs if str(pr.get('UGL_SG')) == u] if on(kk) else [], ZC[kk], 215, INK, 1.5)
    bp = _PZ([T.transform(*q_[:2]) for q_ in BASE])
    zf([bp], (214, 212, 206), 235); fence(BASE)
    # (owner, 7 Dec) each town's municipal boundary in its own colour, its name in the same colour (Diputación, DELIMITACION_MUNICIPAL_2);
    # every line drawn just inside its own town, so two towns that meet show both colours side by side; other towns in grey
    MC = {'Las Gabias': (0, 118, 112), 'Churriana de la Vega': (142, 32, 120), 'Armilla': (40, 70, 160), 'Alhendín': (130, 96, 0), 'Ogíjares': (196, 40, 40)}
    MUN = L_('DELIMITACION_MUNICIPAL_2', False)
    if on('muni'):
        for g, pr in sorted(MUN, key=lambda z: z[1].get('Etiqueta') in MC):
            col = MC.get(pr.get('Etiqueta'), (120, 120, 120))
            for q in _polys(g.buffer(-14)):
                pts = [px(x, y) for x, y in q.exterior.coords]
                d = ImageDraw.Draw(im); d.line(pts, fill=WHITE, width=int(12 * k), joint='curve')
                line(pts, col, (7 if col != (120, 120, 120) else 4) * k, dash=(26 * k, 10 * k))
    _bx, _by = px(442050, 4110330)                    # the base's name in its open north-west part, clear of the town boundaries
    lab(_bx, _by, 'ARMILLA AIR BASE', 34, (90, 90, 90), 'b', 'mm', sp=0.25)
    lab(_bx, _by + 46 * k, 'Defence land, outside the towns\' plans', 24, (90, 90, 90), 'r', 'mm')
    if on('muni') and not ONLY:
        for g, pr in MUN:                                                      # the town's part of the base
            nm = pr.get('Etiqueta'); sl = g.intersection(bp)
            if nm in MC and sl.area > 40000:
                c_ = sl.representative_point(); x, y = px(c_.x, c_.y); lab(x, y + (90 * k if sl.area > 150000 else 0), nm.upper(), 22 if sl.area > 150000 else 17, MC[nm], 'b', 'mm', halo=6, sp=0.12)
        for nm, (tx, ty, an) in {'Las Gabias': (439728, 4109315, 'mm'), 'Churriana de la Vega': (442795, 4111088, 'mm'), 'Armilla': (444577, 4110791, 'mm'),
                                  'Alhendín': (442756, 4107098, 'mm'), 'Ogíjares': (445880, 4108357, 'mm')}.items():   # where the plan's own names stood
            x, y = px(tx, ty); lab(x, y, nm.upper(), 40, MC[nm], 'b', an, halo=10, sp=0.12)
    placed = []
    for g, pr in sorted(SEC + [(g, pr) for g, pr in SGs if str(pr.get('NOMBRE') or '').startswith('SG')], key=lambda z: -z[0].area):
        nm = str(pr.get('NOMBRE') or '').strip()
        gi = g.intersection(_bz(FX0, FY0, FX1, FY1))
        if not nm or nm == 'None' or gi.area < 9000 or ONLY: continue
        c_ = gi.representative_point(); x, y = px(c_.x, c_.y)
        if any(abs(x - a) < 110 * k and abs(y - b) < 34 * k for a, b in placed): continue
        placed.append((x, y)); lab(x, y, nm, 20, INK, 'b', 'mm', halo=6, sp=0.02)
    key = [(ZC['urb'], 'Urban land'), (ZC['uzb'], 'Land the plans open for building'), (ZC['nu'], 'Rural land, not to be built'),
           (ZC['res'], 'Residential sector'), (ZC['ind'], 'Industrial sector'), (ZC['ter'], 'Tertiary sector'),
           ('zh', 'Hatched: sector not yet developed'),
           (ZC['el'], 'Parks and open space'), (ZC['eq'], 'Public facilities'), (ZC['inf'], 'Infrastructure'), ('fence', 'Armilla air base: the fence'), ('muni', 'Municipal boundary')]
    SRC = ''   # (owner, 7 Dec) no sources on the slide; they are in the script's docstring
if ONLY:   # the key: only the shown item
    if ONLY.startswith('h_'): key = [('cls', [e for e in key[0][1] if 'h_' + ('above' if e[1] == 'none' else e[1].replace('–', '-').replace(' m', '')) == ONLY])] + key[1:3]
    elif ONLY == 'towns': key = [key[-1]]
    else: key = [e for e in key if e[0] == ONLY]
# ---- the key, bottom left, no box (small, as on the other 16:9 slides)
f_k = fnt('r', 30 * k); x0 = 70 * k; y = H - 70 * k - 52 * k * len(key)
if MODE in ('growth', 'economy', 'environment', 'synthesis'): y = 0.56 * H
if MODE == 'zoning':                                                                  # bottom left, on a white panel so the towns' land stays readable
    y = H - 90 * k - 52 * k * len(key)
    _pn = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(_pn).rectangle([40 * k, y - 20 * k, 40 * k + 780 * k, H - 70 * k], fill=(255, 255, 255, 228))
    im.paste(_pn, (0, 0), _pn); d = ImageDraw.Draw(im)                   # the key on empty land west of Las Gabias, clear of the sectors
for sym, t in key:
    cy = y + 26 * k; sx = x0
    if sym == 'metro': line([(sx, cy), (sx + 90 * k, cy)], RED, 15 * k, casing=WHITE)
    elif sym == 'vau': line([(sx, cy), (sx + 90 * k, cy)], WHITE, 26 * k); line([(sx, cy), (sx + 90 * k, cy)], INK, 14 * k, dash=(30 * k, 18 * k))
    elif sym == 'ring': line([(sx, cy), (sx + 90 * k, cy)], RED, 7 * k, casing=WHITE, dash=(22 * k, 14 * k))
    elif sym in ('stop', 'stopq'):
        r = 17 * k; d.ellipse([sx + 45 * k - r, cy - r, sx + 45 * k + r, cy + r], fill=WHITE, outline=RED, width=int(7 * k))
        if sym == 'stopq': d.text((sx + 70 * k, cy - 20 * k), '≈', font=fnt('b', 26 * k), fill=RED, anchor='lm')
    elif sym == 'fill': d.rectangle([sx, cy - 18 * k, sx + 90 * k, cy + 18 * k], fill=tuple(int(255 - (255 - v) * 0.78) for v in RED), outline=RED, width=int(4 * k))
    elif sym == 'hatch':
        d.rectangle([sx, cy - 18 * k, sx + 90 * k, cy + 18 * k], fill=tuple(int(255 - (255 - v) * 0.27) for v in RED), outline=RED, width=int(4 * k))
        for xx in range(int(sx - 40 * k), int(sx + 90 * k), int(16 * k)):
            a0, a1 = max(xx, sx), min(xx + 36 * k, sx + 90 * k)
            if a1 > a0: d.line([(a0, cy + 18 * k - (a0 - xx)), (a1, cy + 18 * k - (a1 - xx))], fill=RED, width=max(1, int(3 * k)))
    elif sym == 'dots':
        for xx in range(int(sx + 8 * k), int(sx + 90 * k), int(18 * k)):
            for yy in (cy - 8 * k, cy + 8 * k): d.ellipse([xx - 3.5 * k, yy - 3.5 * k, xx + 3.5 * k, yy + 3.5 * k], fill=RED)
        line([(sx, cy - 18 * k), (sx + 90 * k, cy - 18 * k), (sx + 90 * k, cy + 18 * k), (sx, cy + 18 * k), (sx, cy - 18 * k)], RED, 4 * k, dash=(14 * k, 8 * k))
    elif sym == 'cor': line([(sx, cy), (sx + 90 * k, cy)], (79, 110, 128), 9 * k, dash=(6 * k, 14 * k))
    elif sym == 'base5':
        d.rectangle([sx, cy - 18 * k, sx + 90 * k, cy + 18 * k], fill=WHITE, outline=INK, width=int(4 * k))
        for xx in range(int(sx - 40 * k), int(sx + 90 * k), int(14 * k)):
            a0, a1 = max(xx, sx), min(xx + 36 * k, sx + 90 * k)
            if a1 > a0: d.line([(a0, cy + 18 * k - (a0 - xx)), (a1, cy + 18 * k - (a1 - xx))], fill=RED, width=max(1, int(2 * k)))
    elif sym == 'light': d.rectangle([sx, cy - 18 * k, sx + 90 * k, cy + 18 * k], fill=tuple(int(255 - (255 - v) * 0.31) for v in RED), outline=RED, width=int(4 * k))
    elif sym == 'ringk': line([(sx, cy), (sx + 90 * k, cy)], INK, 6 * k, casing=WHITE, dash=(22 * k, 14 * k))
    elif sym == 'line': d.rectangle([sx, cy - 18 * k, sx + 90 * k, cy + 18 * k], outline=RED, width=int(4 * k))
    elif sym == 'cls':
        xx = sx
        for col, tt in t:
            d.rectangle([xx, cy - 16 * k, xx + 60 * k, cy + 16 * k], fill=col, outline=(150, 150, 150))
            d.text((xx + 74 * k, cy), tt, font=f_k, fill=INK, anchor='lm', stroke_width=int(7 * k), stroke_fill=WHITE); xx += 74 * k + d.textlength(tt, font=f_k) + 46 * k
        y += 52 * k; continue
    elif isinstance(sym, tuple): d.rectangle([sx, cy - 18 * k, sx + 90 * k, cy + 18 * k], fill=sym, outline=(110, 110, 110), width=max(1, int(2 * k)))
    elif sym == 'zh':
        d.rectangle([sx, cy - 18 * k, sx + 90 * k, cy + 18 * k], fill=WHITE, outline=INK, width=max(1, int(2 * k)))
        for xx in range(int(sx - 40 * k), int(sx + 90 * k), int(15 * k)):
            a0, a1 = max(xx, sx), min(xx + 36 * k, sx + 90 * k)
            if a1 > a0: d.line([(a0, cy + 18 * k - (a0 - xx)), (a1, cy + 18 * k - (a1 - xx))], fill=(120, 120, 120), width=max(1, int(3 * k)))
    elif sym == 'muni':
        for i_, c_ in enumerate([(0, 118, 112), (142, 32, 120), (40, 70, 160), (130, 96, 0), (196, 40, 40)]): d.line([(sx + i_ * 18 * k, cy), (sx + i_ * 18 * k + 14 * k, cy)], fill=c_, width=int(7 * k))
    elif sym == 'fence': d.line([(sx, cy), (sx + 90 * k, cy)], fill=INK, width=int(7 * k)); line([(sx, cy), (sx + 90 * k, cy)], WHITE, 2.5 * k, dash=(14 * k, 12 * k))
    d.text((sx + (120 * k if sym else 120 * k), cy), t, font=f_k if sym else fnt('r', 26 * k), fill=INK if sym else GREY, anchor='lm', stroke_width=int(7 * k), stroke_fill=WHITE)
    y += 52 * k
d.text((W - 60 * k, H - 50 * k), SRC,
       font=fnt('r', 22 * k), fill=GREY, anchor='rm', stroke_width=int(6 * k), stroke_fill=WHITE)
im.save(OUT, optimize=True)
im.resize((3840, 2160), Image.LANCZOS).save(os.path.splitext(OUT)[0] + '_3840.png', optimize=True)
print('written', OUT, im.size, '+ 3840 x 2160')
