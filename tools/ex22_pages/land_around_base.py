"""Exercise 2.2 · the land around the Armilla air base, as the five towns' plans divide it (owner, 2 Dec 2026: "give me all the maps like
this one, all the design and the division of the land around the base"). One map from the Diputación de Granada planning GIS
(dipgra layers, EPSG:25830): ESTRUCTURA_GENERAL_3 (urban / urbanizable / rural land), CLASIFICACION_DEL_SUELO_7 (urbanizable sectors,
with name and stage), _6 (urban units still to be developed), _5 (general systems: parks, facilities), SUELO_INDUSTRIAL_9; the base
(OSM), the metro extension (OSM). The town plans' own sheets are not redrawn here (they are collected beside this map).
Usage: python3 tools/ex22_pages/land_around_base.py <dipgra dir> <out.png>   env FONT_DIR
Not part of the site or of the tests."""
import os, sys, json, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import shape, box, Point, Polygon, LineString
from shapely.ops import unary_union
from pyproj import Transformer
DIP, OUT = sys.argv[1:3]
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
FD = os.environ.get('FONT_DIR', '')
fnt = lambda w, s: ImageFont.truetype(os.path.join(FD, {'b': 'IBMPlexSans-SemiBold.ttf', 'r': 'IBMPlexSans-Regular.ttf'}[w]) if FD else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', int(s))
T = Transformer.from_crs(4326, 25830, always_xy=True)
_P = json.loads(subprocess.check_output(['node', '-e', "const P=require('./js/palette.js');console.log(JSON.stringify({base:P.base,rose:P.rose,blush:P.blush,red:P.red,ink:P.ink,ink2:P.ink2,ink3:P.ink3,grey:P.grey,line2:P.line2,olive:P.olive,blue:P.blue,paper:P.paper,bm:P.basemap}))"], cwd=ROOT))
hx = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
RED, RDK, ROSE, BLUSH = hx(_P['red']), hx(_P['base']['oxblood']), hx(_P['rose']), hx(_P['blush'])
INK, INK2, GREY, WGREY, LINE2, OLIVE, BLUE, PAPER = (hx(_P[k]) for k in ('ink', 'ink2', 'ink3', 'grey', 'line2', 'olive', 'blue', 'paper'))
KHAKI, OLP = hx(_P['base']['khaki']), hx(_P['bm']['green']); WHITE = (255, 255, 255)
W, H, SS = 3840, 2160, 2

def load(name):
    out = []
    for f in json.load(open(os.path.join(DIP, name + '.geojson')))['features']:
        if f['geometry']:
            g = shape(f['geometry']).buffer(0)
            if not g.is_empty: out.append((g, f['properties']))
    return out
BE = json.load(open(os.path.join(ROOT, 'data/vec/base_edge.json')))['features']
base = [Polygon([T.transform(*c) for c in f['geometry']['coordinates'][0]]) for f in BE if f['properties'].get('k') == 'base'][0]
towns = {f['properties']['nm']: Point(T.transform(*f['geometry']['coordinates'])) for f in BE if f['properties'].get('k') == 'town'}
SM = json.load(open(os.path.join(ROOT, 'data/vec/south_metro.json')))['features']
metro = [LineString([T.transform(*c) for c in f['geometry']['coordinates']]) for f in SM if f['properties'].get('k') == 'track'][0]
FR = base.buffer(1900).envelope
FIVE = {'18021', '18062', '18905', '18014', '18145'}
EST = [(g, p) for g, p in load('ESTRUCTURA_GENERAL_3') if g.intersects(FR)]
SEC = [(g, p) for g, p in load('CLASIFICACION_DEL_SUELO_7') if g.intersects(FR) and p.get('codigo_ine') in FIVE]
UE = [(g, p) for g, p in load('CLASIFICACION_DEL_SUELO_6') if g.intersects(FR) and p.get('codigo_ine') in FIVE]
SG = [(g, p) for g, p in load('CLASIFICACION_DEL_SUELO_5') if g.intersects(FR) and p.get('codigo_ine') in FIVE]
IND = [(g, p) for g, p in load('SUELO_INDUSTRIAL_9') if g.intersects(FR) and p.get('codigo_ine') in FIVE]
ST = json.load(open(os.path.join(ROOT, 'data/vec/streets_major.json')))['features']
roads = [LineString([T.transform(*c) for c in f['geometry']['coordinates']]) for f in ST if f['properties'].get('hw') in ('motorway', 'trunk', 'primary', 'secondary', 'tertiary')]
roads = [l for l in roads if l.intersects(FR)]

# ---------------------------------------------------------------- view
MX0, MY0, MW, MH = 60, 220, 2560, H - 290
x0, y0, x1, y1 = FR.bounds; s = min(MW / (x1 - x0), MH / (y1 - y0))
ox, oy = MX0 + (MW - (x1 - x0) * s) / 2, MY0 + (MH - (y1 - y0) * s) / 2
P = lambda x, y: ((ox + (x - x0) * s) * SS, (oy + (y1 - y) * s) * SS)
Pf = lambda x, y: (ox + (x - x0) * s, oy + (y1 - y) * s)
big = Image.new('RGB', (W * SS, H * SS), WHITE); d = ImageDraw.Draw(big, 'RGBA')
def polys(g): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon']
def fill(g, col, a=255, outline=None, w=1):
    for q in polys(g.intersection(FR)):
        d.polygon([P(*c) for c in q.exterior.coords], fill=tuple(col) + (a,), outline=(tuple(outline) + (255,)) if outline else None, width=w * SS)
        for h in q.interiors: d.polygon([P(*c) for c in h.coords], fill=(255, 255, 255, 0))
def hatch(g, col, step=9.0, w=1):
    gg = g.intersection(FR)
    if gg.is_empty: return
    bx0, by0, bx1, by1 = gg.bounds; R = (bx1 - bx0) + (by1 - by0)
    for t in np.arange(-R, R, step / s):
        l = LineString([(bx0 + t, by0), (bx0 + t + R, by0 + R)]).intersection(gg)
        for q in (l.geoms if hasattr(l, 'geoms') else [l]):
            if q.geom_type == 'LineString': d.line([P(*c) for c in q.coords], fill=tuple(col) + (230,), width=w * SS)
def line(l, col, w):
    for q in (l.geoms if hasattr(l, 'geoms') else [l]):
        if q.geom_type == 'LineString': d.line([P(*c) for c in q.coords], fill=col, width=int(w * SS), joint='curve')

# land classes (ESTRUCTURA_GENERAL: 1 urban, 2 rural, 3 urbanizable)
CLS = {'1': ((236, 214, 210), 'Urban land (suelo urbano)'), '3': ((222, 170, 160), 'Land planned for building (suelo urbanizable)'), '2': ((241, 240, 230), 'Rural land, not to be built (suelo no urbanizable)')}
for k in ('2', '1', '3'):
    for g, p in EST:
        if str(p.get('ELEM_IDENT')) == k: fill(g, CLS[k][0])
for l in roads: line(l.intersection(FR), (200, 196, 190, 255), 2.2)
# general systems: green (parks) and facilities
for g, p in SG:
    u = str(p.get('UGL_SG'))
    if u == '4': fill(g, (196, 202, 150), 255)
    elif u == '5': fill(g, (127, 157, 174), 255)
# industrial land
for g, p in IND: fill(g, (160, 150, 140), 200)
# urbanizable sectors and urban units still to be developed: outlined, hatched when not developed
for g, p in SEC:
    fill(g, RED, 40, RED, 2)
    if 'SIN' in str(p.get('SIT_PLAN', '')).upper() or 'DESARROLLAR' in str(p.get('SIT_PLAN', '')).upper() or p.get('CLAS_SU') in ('3', 3): hatch(g, RED, 10)
for g, p in UE:
    fill(g, RDK, 30, RDK, 1)
    if 'SIN' in str(p.get('SIT_PLAN', '')).upper(): hatch(g, RDK, 8)
# the base, the metro
fill(base, (210, 208, 200), 255, INK, 4)
line(metro, WHITE + (255,), 14); line(metro, RDK + (255,), 8)
img = big.resize((W, H), Image.LANCZOS); d = ImageDraw.Draw(img, 'RGBA')
# labels: sectors with a name, if large enough
placed = []
for g, p in sorted(SEC, key=lambda z: -z[0].area):
    nm = str(p.get('NOMBRE') or '').strip()
    if not nm or nm == 'None' or g.intersection(FR).area < 25000: continue
    c = g.intersection(FR).representative_point(); x, y = Pf(c.x, c.y)
    if any(abs(x - a) < 90 and abs(y - b) < 26 for a, b in placed): continue
    placed.append((x, y)); d.text((x, y), nm, font=fnt('b', 20), fill=RDK, anchor='mm', stroke_width=4, stroke_fill=WHITE)
for nm, p in towns.items():
    x, y = Pf(p.x, p.y); d.text((x, y - 40), nm.upper(), font=fnt('b', 42), fill=INK, anchor='ms', stroke_width=8, stroke_fill=WHITE)
c = base.representative_point(); x, y = Pf(c.x, c.y); d.text((x, y), 'ARMILLA AIR BASE', font=fnt('b', 44), fill=INK2, anchor='mm', stroke_width=7, stroke_fill=WHITE)
d.rectangle([MX0, MY0, MX0 + MW, MY0 + MH], outline=LINE2, width=2)
sb = 1000 * s; sx, sy = MX0 + 50, MY0 + MH - 60
d.rectangle([sx, sy, sx + sb, sy + 14], fill=INK); d.rectangle([sx + sb / 2, sy, sx + sb, sy + 14], fill=WHITE, outline=INK, width=2)
d.text((sx, sy - 12), '0', font=fnt('r', 26), fill=INK, anchor='ms'); d.text((sx + sb, sy - 12), '1 km', font=fnt('r', 26), fill=INK, anchor='ms')
# key
RX = MX0 + MW + 70; y = MY0 + 30
def key(col, t, kind='box', a=255):
    global y
    if kind == 'box': d.rectangle([RX, y - 26, RX + 56, y + 6], fill=tuple(col) + (a,), outline=LINE2)
    elif kind == 'hatch':
        d.rectangle([RX, y - 26, RX + 56, y + 6], fill=tuple(col) + (40,), outline=col, width=3)
        for i in range(-30, 60, 10): d.line([(RX + max(0, i), y + 6 - max(0, -i)), (RX + min(56, i + 32), y + 6 - min(32, 32 - (i + 32 - 56) if i + 32 > 56 else 32))], fill=col, width=2)
    elif kind == 'line': d.line([(RX, y - 10), (RX + 56, y - 10)], fill=col, width=8)
    d.text((RX + 76, y), t, font=fnt('r', 28), fill=INK, anchor='ls'); y += 52
d.text((RX, y), 'LAND CLASS', font=fnt('b', 30), fill=RED, anchor='ls'); y += 50
for k in ('1', '3', '2'): key(CLS[k][0], CLS[k][1])
y += 20; d.text((RX, y), 'WHAT THE PLANS SET OUT', font=fnt('b', 30), fill=RED, anchor='ls'); y += 50
key(RED, 'Sector to be built (urbanizable)', 'hatch'); key(RDK, 'Urban unit still to be developed', 'hatch')
key((196, 202, 150), 'General system: park, green'); key((127, 157, 174), 'General system: facility')
key((160, 150, 140), 'Industrial land', 'box', 200)
y += 20; key((210, 208, 200), 'Armilla air base (Defence)'); key(RDK, 'Metro extension (built, not yet in service)', 'line')
y += 30
for t in ['Hatched: not yet developed (Diputación data).',
          'Sector names as in the plans (S.Ub, PP, UE, API…).',
          'Each town has its own plan and dates:',
          'Las Gabias NNSS 2001/2009 · Alhendín PGOU 2005 ·',
          'Churriana PGOU 2013 · Ogíjares PGOM in progress ·',
          'Armilla PGOM in progress.']:
    d.text((RX, y), t, font=fnt('r', 25), fill=GREY, anchor='ls'); y += 38
d.text((60, 110), 'THE LAND AROUND THE BASE', font=fnt('b', 84), fill=RED, anchor='ls')
d.text((62, 168), 'How the five towns\' plans divide the land: urban, to be built, rural — and the sectors still waiting', font=fnt('r', 32), fill=GREY, anchor='ls')
d.text((W - 60, H - 30), 'Planning: Diputación de Granada GIS (Estructura general, Clasificación del suelo, Suelo industrial) · base and metro: OSM · roads: OSM · the plans\' own sheets are the legal reference',
       font=fnt('r', 22), fill=GREY, anchor='rs')
img.save(OUT, optimize=True); print('written', OUT, len(EST), len(SEC), len(UE), len(SG), len(IND))
