"""Exercise 2.2 · the EXISTING SITUATION as a sheet like the four programme bases (owner, 9 Dec 2026: "make me one like them, but for the
current situation"). A3 landscape: the map on the left in the same language as the programme bases (light ground, OSM streets in
white with grey casings, the air base in grey with its fence in red, the river in blue), and on the right the numbered list —
here not a programme but WHAT IS THERE TODAY, each item with its figures and a line for notes.

Every figure is read from the site's own data (data/vec/base_edge.json, south_metro.json, tour_area.json, streets, water) or from
the masterplan sheets (planning area, vacant plot); sources are named on the sheet. Nothing about the future is drawn except the
outline of the land the alternatives plan on (dashed), so the two sets compare.

Usage: python3 tools/ex22_pages/existing_sheet.py <zones.json from landuse_from_sheet.py DUMP=…> <out.png>   env FONT_DIR · DPI 200
Writes <out>.png and <out>.pdf (A3 landscape). Not part of the site or of the tests."""
import json, os, sys, glob, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import shape, box, LineString, Point
from shapely.ops import unary_union
import shapely
from pyproj import Transformer

ZJ, OUT = sys.argv[1:3]; OUT = os.path.splitext(OUT)[0]
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
FD = os.environ.get('FONT_DIR', ''); DPI = float(os.environ.get('DPI', 200))
def F(sz, w='r'):
    nm = {'r': 'IBMPlexSans-Regular.ttf', 'm': 'IBMPlexSans-Medium.ttf', 'b': 'IBMPlexSans-SemiBold.ttf'}[w]
    p = os.path.join(FD, nm); return ImageFont.truetype(p, int(round(sz))) if os.path.exists(p) else ImageFont.load_default()

T = Transformer.from_crs('EPSG:4326', 'EPSG:25830', always_xy=True).transform
utm = lambda g: shapely.transform(g, lambda c: np.column_stack(T(c[:, 0], c[:, 1])))
def feats(path):
    for f in json.load(open(path))['features']:
        try: yield f['properties'], utm(shape(f['geometry']))
        except Exception: pass

# ---- page: A3 landscape
mm = DPI / 25.4; W, H = int(420 * mm), int(297 * mm)
SS = 2
MX0, MY0 = int(10 * mm), int(10 * mm); MW = int(292 * mm); MH = H - 2 * MY0
MPP = float(os.environ.get('MAP_W', 4300)) / MW                     # metres per page pixel: the map is 4.3 km wide, like the programme bases
FX0, FY1 = 440800.0, 4111450.0; FX1, FY0 = FX0 + MW * MPP, FY1 - MH * MPP
FRB = box(FX0, FY0, FX1, FY1)
P = lambda x, y: ((x - FX0) / MPP * SS, (FY1 - y) / MPP * SS)
scale_txt = '1:%s' % format(round(MPP * 1000 / (25.4 / DPI) / 100) * 100, ',.0f')

# ---- data
Zd = json.load(open(ZJ)); PA = shape(Zd['planning_area']); PLOT = shape(Zd['outside']['civic']) if 'civic' in Zd.get('outside', {}) else None
RUNWAY = shape(Zd['runway']) if Zd.get('runway') else None
BE = list(feats(os.path.join(ROOT, 'data/vec/base_edge.json')))
BASE = [g for p, g in BE if p.get('k') == 'base'][0]
FENCE = [(p['c'], g) for p, g in BE if p.get('k') == 'fence']
DEAD = [g for p, g in BE if p.get('k') == 'deadend']
TOWNS = {p['nm']: g for p, g in BE if p.get('k') == 'town'}
BAND = [g for p, g in BE if p.get('k') == 'band'][0]
SM = list(feats(os.path.join(ROOT, 'data/vec/south_metro.json')))
TRACK = [g for p, g in SM if p.get('k') == 'track']; ST_NOW = [g for p, g in SM if p.get('k') == 'station_now']
TERM = [g for p, g in SM if p.get('k') == 'terminus']
WATER = [(p, g) for p, g in feats(os.path.join(ROOT, 'data/vec/water.json')) if g.intersects(FRB.buffer(200))]
STREETS = []
for f in glob.glob(os.path.join(ROOT, 'data/vec/streets/[0-9]*_[0-9]*.json')):
    ex, ny = (int(v) for v in os.path.basename(f)[:-5].split('_'))
    if FX0 / 1000 - 1 <= ex <= FX1 / 1000 and FY0 / 1000 - 1 <= ny <= FY1 / 1000:
        STREETS += [(p.get('hw'), g) for p, g in feats(f) if g.intersects(FRB)]
POP = {p['name']: p for p, g in feats(os.path.join(ROOT, 'data/vec/tour_area.json')) if p.get('name')}
print('data: %d streets, %d water, %d fence pieces, %d dead ends' % (len(STREETS), len(WATER), len(FENCE), len(DEAD)))

# ---- colours (studio palette, as the programme bases)
RED, INK, INK2, GROUND = (153, 43, 42), (41, 16, 12), (110, 104, 98), (243, 242, 238)
BASEF, BLUE = (225, 224, 221), (79, 110, 128)
FENCE_C = {'housing': (120, 150, 166), 'open': (191, 176, 101), 'road': (70, 66, 62), 'green': (110, 122, 60), 'industry': (116, 54, 45)}

# ---------------------------------------------------------------- map
M = Image.new('RGB', (MW * SS, MH * SS), GROUND); D = ImageDraw.Draw(M)
def px(m): return max(1, int(round(m / MPP * SS)))
def lines(g):
    for l in getattr(g, 'geoms', [g]):
        if l.geom_type == 'LineString': yield [P(*c) for c in l.coords]
        elif l.geom_type in ('Polygon',): yield [P(*c) for c in l.exterior.coords]
        elif l.geom_type in ('MultiLineString', 'GeometryCollection', 'MultiPolygon'): yield from lines(l)
def polys(g): return [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and not q.is_empty]
def fillp(g, col, outline=None, w=0):
    for q in polys(g):
        D.polygon([P(*c) for c in q.exterior.coords], fill=col, outline=outline, width=w)
        for r in q.interiors: D.polygon([P(*c) for c in r.coords], fill=GROUND)
def stroke(g, col, w):
    for l in lines(g):
        if len(l) > 1: D.line(l, fill=col, width=w, joint='curve')
def dashed(g, col, w, on, off):
    for l in getattr(g, 'geoms', [g]):
        if l.geom_type == 'Polygon': l = l.exterior
        if l.geom_type != 'LineString' and l.geom_type != 'LinearRing': continue
        L = l.length; t = 0.0
        while t < L:
            a, b = l.interpolate(t), l.interpolate(min(L, t + on))
            seg = shapely.ops.substring(LineString(l.coords), t, min(L, t + on)) if hasattr(shapely.ops, 'substring') else LineString([a, b])
            stroke(seg, col, w); t += on + off
import shapely.ops

# the base, the 300 m band
fillp(BASE, BASEF)
dashed(BAND.exterior, (176, 160, 140), px(2.0), 18, 12)
# streets: major grey, minor white with casings
MAJOR = ('motorway', 'trunk', 'primary', 'secondary', 'motorway_link', 'trunk_link', 'primary_link', 'secondary_link')
MINOR = ('tertiary', 'tertiary_link', 'residential', 'unclassified', 'living_street', 'service', 'pedestrian')
for hw, g in STREETS:
    if hw in MINOR: stroke(g, (186, 184, 178), px(9 if hw != 'service' else 6))
for hw, g in STREETS:
    if hw in MAJOR: stroke(g, (150, 148, 142), px(16))
for hw, g in STREETS:
    if hw in MINOR: stroke(g, (255, 255, 255), px(6 if hw != 'service' else 3.6))
    elif hw == 'track': stroke(g, (205, 202, 195), px(2))
for hw, g in STREETS:
    if hw in MAJOR: stroke(g, (214, 212, 206), px(12))
# water
for p, g in WATER:
    ww = p.get('ww')
    if p.get('nm') == 'Río Dílar' or ww == 'river': stroke(g, BLUE, px(7))
    elif ww in ('stream', 'canal'): stroke(g, (150, 178, 196), px(2.5))
# the runway axis (dashed, schematic)
if RUNWAY is not None: dashed(RUNWAY, (110, 106, 100), px(9), 70, 45)
# the fence, coloured by what lies outside it
stroke(BASE.exterior, RED, px(4))
for c, g in FENCE: stroke(g.parallel_offset(9, 'left') if False else g, FENCE_C[c], px(10))
stroke(BASE.exterior, RED, px(2.5))
# the land the alternatives plan on: dashed outline
dashed(PA.exterior, RED, px(5), 30, 18)
# the vacant plot in Las Gabias
if PLOT is not None: fillp(PLOT, (196, 208, 214), outline=BLUE, w=px(3))
# the metro: L1 extension (under construction) — a dark line with white ties
for g in TRACK: stroke(g, INK, px(11)); dashed(g, (255, 255, 255), px(5), 10, 14)
for g in DEAD:
    x, y = P(g.x, g.y); r = px(14); D.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255), outline=INK, width=px(4))
    D.line((x - r * 0.6, y, x + r * 0.6, y), fill=INK, width=px(5))
for g in ST_NOW + TERM:
    x, y = P(g.x, g.y); r = px(22); D.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255), outline=INK, width=px(6))
M = M.resize((MW, MH), Image.LANCZOS)

# ---------------------------------------------------------------- page
Sh = Image.new('RGB', (W, H), 'white'); Sh.paste(M, (MX0, MY0)); DD = ImageDraw.Draw(Sh)
DD.rectangle((MX0, MY0, MX0 + MW - 1, MY0 + MH - 1), outline=(150, 146, 140), width=2)
Q = lambda x, y: (MX0 + (x - FX0) / MPP, MY0 + (FY1 - y) / MPP)
fs = 2.9 * mm                                                       # base text size on the map
def halo(xy, t, font, fill, anchor='mm', align='center'):
    DD.multiline_text(xy, t, font=font, fill=fill, anchor=anchor, align=align, stroke_width=max(2, int(font.size * 0.18)), stroke_fill=(255, 255, 255), spacing=2)
# towns (labels inside the frame, arrows for those outside)
TPOS = {'Churriana de la Vega': (441900, 4110950), 'Las Gabias': (441120, 4110060)}
if 'Armilla' in TOWNS and FRB.contains(TOWNS['Armilla']): TPOS['Armilla'] = (TOWNS['Armilla'].x + 260, TOWNS['Armilla'].y - 230)
else: TPOS['Armilla'] = (444300, 4110950)
for nm, (x, y) in TPOS.items(): halo(Q(x, y), nm.upper(), F(fs * 1.25, 'b'), INK)
halo((MX0 + MW - 3 * mm, Q(0, 4108700)[1]), 'OGÍJARES →', F(fs * 1.1, 'b'), INK, 'rm')
halo((Q(442300, 0)[0], MY0 + MH - 6 * mm), 'ALHENDÍN ↓', F(fs * 1.1, 'b'), INK)
# the base, the planning area, the river, the metro, the plot
bx, by = Q(443650, 4109250); halo((bx, by), 'ARMILLA\nAIR BASE\n(active)', F(fs * 1.5, 'b'), RED)
if RUNWAY is not None: x, y = Q(*RUNWAY.interpolate(0.62, normalized=True).coords[0]); halo((x + 8 * mm, y), 'runway', F(fs * 0.85), INK2, 'lm')
cx, cy = Q(*PA.representative_point().coords[0])
halo(Q(442380, 4109750), 'LAND THE ALTERNATIVES\nPLAN ON — today inside\nthe base, behind the fence\n1.69 km²', F(fs * 1.05, 'b'), RED)
_rv = unary_union([g for p, g in WATER if p.get('nm') == 'Río Dílar']).intersection(FRB)
_rp = _rv.interpolate(0.42, normalized=True) if not _rv.is_empty else Point(441700, 4109200)
halo((Q(_rp.x, _rp.y)[0] - 4 * mm, Q(_rp.x, _rp.y)[1]), 'RÍO DÍLAR', F(fs * 0.95, 'm'), BLUE, 'rm')
halo(Q(442950, 4108350), '300 m band round\nthe base (1981 BOE —\nstill in force? to confirm)', F(fs * 0.8), (140, 122, 100))
if PLOT is not None:
    x, y = Q(*PLOT.centroid.coords[0]); halo((x - 3 * mm, y - 13 * mm), 'VACANT PLOT\ntoday ≈ 12,100 m²', F(fs * 0.85, 'b'), BLUE)
for g in ST_NOW:
    x, y = Q(g.x, g.y); halo((x, y - 6.5 * mm), 'Armilla station\n(metro today)', F(fs * 0.8, 'b'), INK)
for g in TERM:
    x, y = Q(g.x, g.y); halo((x + 4 * mm, y + 6 * mm), 'Las Gabias: end of\nthe metro extension', F(fs * 0.8, 'b'), INK, 'lm', 'left')
if TRACK:
    tl = unary_union(TRACK).intersection(FRB.buffer(-400)); m_ = tl.interpolate(float(os.environ.get('METRO_AT', 0.62)), normalized=True)
    x, y = Q(m_.x, m_.y); halo((x + 4 * mm, y), 'metro L1 extension\nunder construction', F(fs * 0.8, 'm'), INK, 'lm', 'left')
# north arrow + scale bar
nx, ny = MX0 + MW - 12 * mm, MY0 + 14 * mm
DD.polygon([(nx, ny - 7 * mm), (nx - 2.6 * mm, ny + 2 * mm), (nx, ny), (nx + 2.6 * mm, ny + 2 * mm)], fill=INK)
DD.text((nx, ny + 3.5 * mm), 'N', font=F(fs, 'b'), fill=INK, anchor='mt')
sb = 500 / MPP; sx, sy = MX0 + 8 * mm, MY0 + MH - 8 * mm
for i in range(4): DD.rectangle((sx + i * sb / 4, sy, sx + (i + 1) * sb / 4, sy + 1.4 * mm), fill=INK if i % 2 == 0 else 'white', outline=INK)
for t_, xx in ((0, 0), (250, sb / 2), (500, sb)): DD.text((sx + xx, sy - 1.2 * mm), ('%d m' % t_) if t_ == 500 else str(t_), font=F(fs * 0.8), fill=INK, anchor='mb')
# legend box
lx0, ly0 = MX0 + 8 * mm, MY0 + MH - 100 * mm; lw, lh = 92 * mm, 84 * mm
DD.rectangle((lx0, ly0, lx0 + lw, ly0 + lh), fill='white', outline=(170, 166, 160), width=2)
DD.text((lx0 + 4 * mm, ly0 + 4 * mm), 'THE MAP · EXISTING SITUATION', font=F(fs * 0.95, 'b'), fill=RED)
yy = ly0 + 11 * mm; sw = 9 * mm
def lrow(draw_sym, text):
    global yy
    draw_sym(lx0 + 4 * mm, yy + 2 * mm); DD.text((lx0 + 4 * mm + sw + 3 * mm, yy + 2 * mm), text, font=F(fs * 0.85), fill=INK, anchor='lm'); yy += 5.3 * mm
lrow(lambda x, y: DD.rectangle((x, y - 1.6 * mm, x + sw, y + 1.6 * mm), fill=BASEF, outline=RED, width=3), 'Air base (active), fence in red')
lrow(lambda x, y: [DD.line((x + k * 2.4 * mm, y, x + k * 2.4 * mm + 1.4 * mm, y), fill=RED, width=4) for k in range(4)], 'Land the alternatives plan on (1.69 km²)')
for c, nm in (('housing', 'homes'), ('open', 'open land'), ('road', 'a road'), ('green', 'green'), ('industry', 'industry')):
    lrow(lambda x, y, c=c: DD.line((x, y, x + sw, y), fill=FENCE_C[c], width=int(1.5 * mm)), 'Fence: outside it, %s' % nm)
def _dead(x, y):
    r = 1.4 * mm; DD.ellipse((x + sw / 2 - r, y - r, x + sw / 2 + r, y + r), fill='white', outline=INK, width=2); DD.line((x + sw / 2 - r * 0.6, y, x + sw / 2 + r * 0.6, y), fill=INK, width=3)
lrow(_dead, 'Street that ends at the fence (13)')
def _metro(x, y):
    DD.line((x, y, x + sw, y), fill=INK, width=int(1.1 * mm))
    for k in range(4): DD.line((x + 1 * mm + k * 2.2 * mm, y, x + 2 * mm + k * 2.2 * mm, y), fill='white', width=int(0.5 * mm))
lrow(_metro, 'Metro L1 extension, under construction')
lrow(lambda x, y: DD.line((x, y, x + sw, y), fill=BLUE, width=int(0.8 * mm)), 'Río Dílar')
lrow(lambda x, y: [DD.line((x + k * 2.6 * mm, y, x + k * 2.6 * mm + 1.6 * mm, y), fill=(176, 160, 140), width=3) for k in range(4)], '300 m band round the base (to confirm)')
lrow(lambda x, y: [DD.line((x + k * 3.4 * mm, y, x + k * 3.4 * mm + 2 * mm, y), fill=(110, 106, 100), width=5) for k in range(3)], 'Runway axis (schematic)')
DD.text((lx0 + 4 * mm, ly0 + lh - 4 * mm), 'Streets, river, base outline, fence and metro: OpenStreetMap contributors (ODbL).', font=F(fs * 0.68), fill=INK2, anchor='lb')

# ---------------------------------------------------------------- the list on the right
RX0 = MX0 + MW + 9 * mm; RW = W - RX0 - 10 * mm; y = MY0 + 2 * mm
DD.text((RX0, y), 'EXISTING SITUATION', font=F(6.2 * mm, 'b'), fill=RED); y += 9 * mm
DD.text((RX0, y), 'The site today · before any alternative', font=F(3.6 * mm, 'b'), fill=INK); y += 6.2 * mm
def wrap(t, font, width):
    out, line = [], ''
    for w_ in t.split():
        s_ = (line + ' ' + w_).strip()
        if DD.textlength(s_, font=font) <= width: line = s_
        else: out.append(line); line = w_
    return out + ([line] if line else [])
intro = ('What is on and around the land the four alternatives plan on, today. The air base is active; the land is military, '
         'behind the fence. Figures from open data (sources under each item); a reading of the present, for discussion.')
for ln in wrap(intro, F(2.55 * mm), RW): DD.text((RX0, y), ln, font=F(2.55 * mm), fill=INK2); y += 3.5 * mm
y += 3 * mm
pop = lambda n: format(int(POP[n]['pop2025']), ',') if n in POP else '—'
chg = lambda n: '%+.1f %%' % POP[n]['chg'] if n in POP else ''
SECTIONS = [
 ('THE BASE AND ITS EDGE', [
  ((150, 148, 142), 'Armilla Air Base — active', '3.71 km² inside the fence, 8.73 km of fence (OSM outline; Wikipedia gives 3.69 km²). Runway north–south.'),
  (RED, 'The land the alternatives plan on', 'the north-west part of the base: 1.69 km² — today military land behind the fence, between Churriana, Las Gabias and the Río Dílar.'),
  ((120, 150, 166), 'What lies outside the fence', 'homes along 42 % of it · open land 33 % · roads 18 % · green 5 % · industry 2 % (OSM, read every 25 m).'),
  (INK, 'Streets that end at the fence', '13 dead ends: walkable streets that stop within 80 m of the fence (OSM).'),
  ((90, 29, 34), 'Walking round the base', 'Churriana → Alhendín: 5.8 km on foot for 3.9 km in a straight line (× 1.49); Las Gabias → Ogíjares: 6.9 km for 5.4 km (× 1.29).'),
  ((176, 160, 140), '300 m band round the base', '2.87 km² (1981 BOE — still in force? to confirm). Inside it: homes on 1.31 km², farmland 0.53 km², green 0.19 km², industry 0.08 km² (OSM land use).'),
 ]),
 ('AROUND THE SITE', [
  (INK, 'Metro L1 southern extension', 'under construction: 4.7 km from Armilla to Las Gabias (OSM). Seven stops named by the Junta; their positions are not published. Test runs June 2026, no opening date.'),
  (BLUE, 'Río Dílar', 'along the base\'s west and south side; at the south tip only 18–21 m between the fence and the river.'),
  ((164, 146, 80), 'The five towns are growing', '79,355 → 91,476 residents, 2015–2025 (+15.3 %%); Granada city −0.8 %% (INE padrón). Churriana %s (%s) · Las Gabias %s (%s) · Armilla %s (%s) · Ogíjares %s (%s) · Alhendín %s (%s).'
   % (pop('Churriana de la Vega'), chg('Churriana de la Vega'), pop('Las Gabias'), chg('Las Gabias'), pop('Armilla'), chg('Armilla'), pop('Ogíjares'), chg('Ogíjares'), pop('Alhendín'), chg('Alhendín'))),
  (BLUE, 'Vacant plot in Las Gabias', 'by the river, next to the base: ≈ 12,100 m² (traced on the PNOA aerial, ±3 m).'),
  ((116, 54, 45), 'Height limits for aircraft', 'the approach and take-off surfaces of RD 118/2019 limit what can be built near the runway ends (our approximation — to check).'),
 ]),
]
n = 1; fT, fD, fN = F(2.75 * mm, 'b'), F(2.45 * mm), F(2.3 * mm)
for title, items in SECTIONS:
    DD.text((RX0, y), title, font=F(2.8 * mm, 'b'), fill=INK2); y += 4.6 * mm
    for col, head, det in items:
        dl = wrap(det, fD, RW - 13 * mm); hgt = 5.2 * mm + len(dl) * 3.25 * mm + 4.4 * mm
        tint = tuple(int(255 - (255 - c) * 0.22) for c in col)
        DD.rectangle((RX0, y, RX0 + RW, y + hgt), fill=tint); DD.rectangle((RX0, y, RX0 + 1.1 * mm, y + hgt), fill=col)
        r = 2.2 * mm; cxn, cyn = RX0 + 5.2 * mm, y + 3.6 * mm
        DD.ellipse((cxn - r, cyn - r, cxn + r, cyn + r), fill='white', outline=col, width=3)
        DD.text((cxn, cyn), str(n), font=F(2.3 * mm, 'b'), fill=INK, anchor='mm')
        DD.text((RX0 + 10 * mm, y + 1.4 * mm), head, font=fT, fill=INK); yy2 = y + 5.2 * mm
        for ln in dl: DD.text((RX0 + 10 * mm, yy2), ln, font=fD, fill=INK2); yy2 += 3.25 * mm
        DD.text((RX0 + 10 * mm, yy2 + 0.4 * mm), 'notes:', font=fN, fill=(150, 144, 138))
        DD.line((RX0 + 19 * mm, yy2 + 3.2 * mm, RX0 + RW - 3 * mm, yy2 + 3.2 * mm), fill=(190, 184, 178), width=1)
        y += hgt + 1.2 * mm; n += 1
    y += 3 * mm
print('list ends at %.0f mm of 287' % (y / mm))
Sh.save(OUT + '.png', dpi=(DPI, DPI))
Sh.save(OUT + '.pdf', resolution=DPI)
print('wrote', OUT + '.png', Sh.size, 'map scale', scale_txt)
