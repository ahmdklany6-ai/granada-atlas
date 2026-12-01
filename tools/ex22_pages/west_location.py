"""Exercise 2.2 · where we worked: the west corner (owner, 2 Dec 2026: "make a big map and draw the place you dealt with").
16:9, two panels, as "where the sections are" (scen_location.py): left, the air base, the five towns and the metro extension on the
A1 full-page base (the same plan as the owner's sheet "Granada, 1:25,000"), the worked area in red with the frame of the right panel;
right, the west corner drawn from data/ex22/frame_NW.json on the atlas base map (js/palette.js basemap), with every piece the five
group plans deal with: the station plot, the school plot, the 122 empty plots of Los Llanos, the 96 low homes near the stops, the
base's north-west corner and its west edge — areas from Catastro / OSM geometry (west_design.py), in m².
Usage: python3 tools/ex22_pages/west_location.py <A1F.json> <base_plan_noscale.png> data/ex22/frame_NW.json <out.png>   env FONT_DIR
Not part of the site or of the tests."""
import os, sys, json, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import shape, Point, Polygon, LineString, box
from shapely.ops import unary_union
from pyproj import Transformer
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import west_design as wd
Image.MAX_IMAGE_PIXELS = None
A1F, BASE, FRAME, OUT = sys.argv[1:5]
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
FD = os.environ.get('FONT_DIR', '')
fnt = lambda w, s: ImageFont.truetype(os.path.join(FD, {'b': 'IBMPlexSans-SemiBold.ttf', 'r': 'IBMPlexSans-Regular.ttf'}[w]) if FD else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', int(s))
T = Transformer.from_crs(4326, 25830, always_xy=True)
_P = json.loads(subprocess.check_output(['node', '-e', "const P=require('./js/palette.js');console.log(JSON.stringify({b:P.basemap,base:P.base,rose:P.rose,blush:P.blush,red:P.red,ink:P.ink,ink2:P.ink2,ink3:P.ink3,grey:P.grey,line2:P.line2}))"], cwd=ROOT))
hx = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
BM = {k: hx(v) for k, v in _P['b'].items() if v.startswith('#')}
INK, WHITE, GREY = hx(_P['ink']), (255, 255, 255), hx(_P['ink3']); INK2, WGREY, LINE2 = hx(_P['ink2']), hx(_P['grey']), hx(_P['line2'])
RED, RDK, ROSE, BLUSH = hx(_P['red']), hx(_P['base']['oxblood']), hx(_P['rose']), hx(_P['blush'])
W, H = 3840, 2160
im = Image.new('RGB', (W, H), WHITE); d = ImageDraw.Draw(im, 'RGBA')

D = wd.load(FRAME); G = wd.design(D)
chop, term, gloria = D['chop'], D['term'], D['gloria']
STATION = [p for p in D['parcels'] if p.contains(Point(441300, 4110650))][0]     # the Catastro parcel itself
PIECES = dict(station=STATION, school=G['school_plot'], lots=unary_union(G['lots']), low=unary_union([a['g'] for a in G['add']]),
              corner=G['quarter'], west=G['later_area'].intersection(D['fence'].buffer(230)))   # along the real fence only
WORKED = unary_union(list(PIECES.values()))

# ---------------------------------------------------------------- left panel: the base, the towns, the metro, on the A1 base plan
AX0, AY0, AX1, AY1 = json.load(open(A1F))['frame']
bp = Image.open(BASE).convert('L'); AR = (AX1 - AX0) / bp.width
BE = json.load(open(os.path.join(ROOT, 'data/vec/base_edge.json')))['features']
base_poly = [Polygon([T.transform(*c) for c in f['geometry']['coordinates'][0]]) for f in BE if f['properties'].get('k') == 'base'][0]
towns = [(f['properties']['nm'], Point(T.transform(*f['geometry']['coordinates']))) for f in BE if f['properties'].get('k') == 'town']
SM = json.load(open(os.path.join(ROOT, 'data/vec/south_metro.json')))['features']
metro = [LineString([T.transform(*c) for c in f['geometry']['coordinates']]) for f in SM if f['properties'].get('k') == 'track'][0]
armilla_st = [Point(T.transform(*f['geometry']['coordinates'])) for f in SM if f['properties'].get('k') == 'station_now'][0]
PX0, PY0, PW, PH = 60, 230, 2200, H - 300
ux0, uy0, ux1, uy1 = unary_union([base_poly, box(*D['FR'].bounds), metro.envelope]).bounds
cx, cy = (ux0 + ux1) / 2, (uy0 + uy1) / 2 + 250
mpp = max((ux1 - ux0 + 2400) / PW, (uy1 - uy0 + 1800) / PH)
LX0, LY1 = cx - PW / 2 * mpp, cy + PH / 2 * mpp
crop = bp.crop((round((LX0 - AX0) / AR), round((AY1 - LY1) / AR), round((LX0 + PW * mpp - AX0) / AR), round((AY1 - (LY1 - PH * mpp)) / AR))).resize((PW, PH), Image.LANCZOS)
crop = Image.fromarray((255 - (255 - np.asarray(crop, np.float32)) * 0.55).astype(np.uint8)).convert('RGB')
im.paste(crop, (PX0, PY0))
lp = lambda x, y: (PX0 + (x - LX0) / mpp, PY0 + (LY1 - y) / mpp)
inL = lambda x, y: PX0 + 40 < x < PX0 + PW - 40 and PY0 + 40 < y < PY0 + PH - 40
d.polygon([lp(*c) for c in base_poly.exterior.coords], fill=WGREY + (45,), outline=INK, width=5)
# the worked area: every piece in red, and the frame of the right panel
NOW = unary_union([v for k, v in PIECES.items() if k != 'west'])
for q in (PIECES['west'].geoms if hasattr(PIECES['west'], 'geoms') else [PIECES['west']]):        # later (phase C, if released): pale
    if q.geom_type == 'Polygon': d.polygon([lp(*c) for c in q.exterior.coords], fill=RED + (45,), outline=RED + (160,), width=2)
for q in (NOW.geoms if hasattr(NOW, 'geoms') else [NOW]):
    if q.geom_type == 'Polygon': d.polygon([lp(*c) for c in q.exterior.coords], fill=RED + (190,), outline=RED + (255,), width=2)
fx0, fy0, fx1, fy1 = D['FR'].bounds
d.rectangle([lp(fx0, fy1), lp(fx1, fy0)], outline=RED, width=7)
x, y = lp(fx0, fy0); d.text((x, y + 52), 'THE WEST CORNER', font=fnt('b', 46), fill=RED, anchor='ls', stroke_width=8, stroke_fill=WHITE)
# the metro extension (OSM, one track of the double line) and its stops
ml = [lp(*c) for c in metro.coords]; d.line(ml, fill=WHITE, width=16, joint='curve'); d.line(ml, fill=RDK, width=8, joint='curve')
_ml = LineString(ml); _t = 0.0
while _t < _ml.length:                                                     # white dashes: built, not yet in service (tests 2026)
    _a, _b = _ml.interpolate(_t), _ml.interpolate(min(_ml.length, _t + 14)); d.line([(_a.x, _a.y), (_b.x, _b.y)], fill=WHITE, width=3); _t += 34
_mp = _ml.interpolate(0.62, normalized=True); d.text((_mp.x + 10, _mp.y + 40), 'metro extension · not yet in service', font=fnt('r', 28), fill=RDK, anchor='lm', stroke_width=6, stroke_fill=WHITE)
for p, t, dx, dy, anc in ((armilla_st, 'Armilla (metro now)', 22, -26, 'ls'), (gloria, 'La Gloria (approx.)', -24, -30, 'rs'), (chop, 'Los Chopos (approx.)', -30, -90, 'rs'),
                          (term, 'metro end', 26, 48, 'ls')):
    x, y = lp(p.x, p.y); d.ellipse([x - 15, y - 15, x + 15, y + 15], fill=RDK, outline=WHITE, width=4)
    d.text((x + dx, y + dy), t, font=fnt('b', 30), fill=RDK, anchor=anc, stroke_width=6, stroke_fill=WHITE)
# towns (OSM place nodes; Las Gabias = Gabia Grande) and the base
for nm, p in towns:
    x, y = lp(p.x, p.y)
    if inL(x, y): d.text((x, y + (30 if nm == 'Armilla' else 0)), nm.upper(), font=fnt('b', 40), fill=INK, anchor='mm', stroke_width=7, stroke_fill=WHITE)
    else:                                                                  # beyond the panel: named at its edge, with an arrow towards it
        ex_, ey_ = min(max(x, PX0 + 220), PX0 + PW - 220), min(max(y, PY0 + 70), PY0 + PH - 70)
        a_ = math.atan2(y - ey_, x - ex_); tx_, ty_ = ex_ + 40 * math.cos(a_), ey_ + 40 * math.sin(a_)
        d.polygon([(tx_ + 16 * math.cos(a_), ty_ + 16 * math.sin(a_)), (tx_ - 12 * math.cos(a_) - 12 * math.sin(a_), ty_ - 12 * math.sin(a_) + 12 * math.cos(a_)),
                   (tx_ - 12 * math.cos(a_) + 12 * math.sin(a_), ty_ - 12 * math.sin(a_) - 12 * math.cos(a_))], fill=INK)
        d.text((ex_ - 30 * math.cos(a_), ey_ - 30 * math.sin(a_)), nm.upper(), font=fnt('b', 36), fill=INK, anchor='rm' if math.cos(a_) > 0.5 else 'mm', stroke_width=7, stroke_fill=WHITE)
c0 = base_poly.representative_point(); x, y = lp(c0.x, c0.y)
d.text((x, y), 'ARMILLA AIR BASE', font=fnt('b', 44), fill=INK2, anchor='mm', stroke_width=7, stroke_fill=WHITE)
d.text((x, y + 52), '%s m² inside the fence' % f"{int(round(base_poly.area, -4)):,}", font=fnt('r', 32), fill=INK2, anchor='mm', stroke_width=6, stroke_fill=WHITE)
# towards Granada (Plaza Nueva), straight line from the corner
gx, gy = T.transform(-3.5974, 37.1764); dist = math.hypot(gx - D['corner'].x, gy - D['corner'].y)
ang = math.atan2(-(gy - D['corner'].y), gx - D['corner'].x); ex, ey = PX0 + PW - 70, PY0 + 70
d.line([(ex - 150 * math.cos(ang), ey - 150 * math.sin(ang)), (ex, ey)], fill=INK, width=6)
d.polygon([(ex + 18 * math.cos(ang), ey + 18 * math.sin(ang)), (ex - 22 * math.cos(ang) - 14 * math.sin(ang), ey - 22 * math.sin(ang) + 14 * math.cos(ang)),
           (ex - 22 * math.cos(ang) + 14 * math.sin(ang), ey - 22 * math.sin(ang) - 14 * math.cos(ang))], fill=INK)
d.text((ex - 170 * math.cos(ang), ey - 150 * math.sin(ang) + 44), 'GRANADA CENTRE · %.1f km from the corner' % (dist / 1000), font=fnt('b', 30), fill=INK, anchor='rm', stroke_width=6, stroke_fill=WHITE)
d.rectangle([PX0, PY0, PX0 + PW, PY0 + PH], outline=LINE2, width=2)
sb = 1000 / mpp; sx, sy = PX0 + 60, PY0 + PH - 70
d.rectangle([sx, sy, sx + sb, sy + 14], fill=INK); d.rectangle([sx + sb / 2, sy, sx + sb, sy + 14], fill=WHITE, outline=INK, width=2)
d.text((sx, sy - 12), '0', font=fnt('r', 28), fill=INK, anchor='ms'); d.text((sx + sb, sy - 12), '1 km', font=fnt('r', 28), fill=INK, anchor='ms')
nx, ny = PX0 + 90, PY0 + 110
d.polygon([(nx, ny - 60), (nx + 22, ny + 10), (nx, ny - 6), (nx - 22, ny + 10)], fill=INK); d.text((nx, ny - 80), 'N', font=fnt('b', 34), fill=INK, anchor='mm')

# ---------------------------------------------------------------- right panel: the west corner on the atlas base map
RX0, RY0 = PX0 + PW + 90, 230; RW, RH = W - RX0 - 60, H - 300
zx0, zy0, zx1, zy1 = fx0, fy0, fx1, fy1
zs = min(RW / (zx1 - zx0), RH / (zy1 - zy0)); ox_, oy_ = (RW - (zx1 - zx0) * zs) / 2, 0.0
rp = lambda x, y: (RX0 + ox_ + (x - zx0) * zs, RY0 + oy_ + (zy1 - y) * zs)
PB = [int(v) for v in (*rp(zx0, zy1), *rp(zx1, zy0))]
SS = 2; pan = Image.new('RGB', (W * SS, H * SS), BM['land']); pd = ImageDraw.Draw(pan, 'RGBA')
rps = lambda x, y: tuple(v * SS for v in rp(x, y))
def pfill(g, col, a=255, outline=None, w=1):
    for q in (g.geoms if hasattr(g, 'geoms') else [g]):
        if q.geom_type == 'Polygon' and not q.is_empty:
            pd.polygon([rps(*c) for c in q.exterior.coords], fill=tuple(col) + (a,), outline=(tuple(outline) + (255,)) if outline else None, width=w * SS)
            for h in q.interiors: pd.polygon([rps(*c) for c in h.coords], fill=BM['land'] + (a,))
def pline(g, col, w, a=255):
    for l in (g.geoms if hasattr(g, 'geoms') else [g]):
        if l.geom_type in ('LineString', 'LinearRing'): pd.line([rps(*c) for c in l.coords], fill=tuple(col) + (a,), width=max(1, int(w * SS)), joint='curve')
def pdash(g, col, w, on=10, off=7):
    for l in (g.geoms if hasattr(g, 'geoms') else [g]):
        if l.geom_type not in ('LineString', 'LinearRing'): continue
        t = 0.0
        while t < l.length:
            a, b = l.interpolate(t), l.interpolate(min(l.length, t + on)); pd.line([rps(a.x, a.y), rps(b.x, b.y)], fill=col, width=max(1, int(w * SS))); t += on + off
FRb = D['FR']
for g, lu in D['landuse']:
    if lu in ('farmland', 'orchard', 'meadow'): pfill(g.intersection(FRb), BM['agri'])
    elif lu in ('grass', 'recreation_ground'): pfill(g.intersection(FRb), BM['green'])
pfill(D['base'].intersection(FRb), BM['block'])
for g, nm in D['parks']: pfill(g.intersection(FRb), BM['green'])
for g, w_ in D['water']: pline(g.intersection(FRb), BM['water'], {'river': 7, 'stream': 3}.get(w_.get('ww'), 2) * zs); pline(g.intersection(FRb), BM['waterLine'], 1)
MAJ = ('primary', 'secondary', 'tertiary', 'trunk')
for pass_ in ('casing', 'road'):
    for g, sd in D['streets']:
        hw = sd.get('hw'); wdt = wd.WID.get(hw, 6) * zs
        pline(g.intersection(FRb), (BM['casingMajor'] if hw in MAJ else BM['casing']) if pass_ == 'casing' else BM['road'], wdt + (2.5 if pass_ == 'casing' else 0))
for g, b in D['blds']: pfill(g, BM['bld'], 255, BM['bldLine'], 1)
# the pieces of the five plans (the west edge: phase C of every plan, if the base releases it)
pfill(PIECES['west'], RED, 28); pdash(PIECES['west'].boundary, RED + (255,), 2.2, 9, 6)
pfill(PIECES['corner'], RED, 70, RED, 3)
pfill(PIECES['lots'], RED, 165, RDK, 1)
pfill(PIECES['school'], RED, 165, RDK, 2)
pfill(PIECES['station'], RED, 200, RDK, 2)
pfill(PIECES['low'], RDK, 235)
# the metro, its stops, 500 m around Los Chopos
tr = D['track']; pline(tr, WHITE, 7); pline(tr, RDK, 3.5)
for _s in (chop, term): pdash(Point(_s.x, _s.y).buffer(500).exterior, ROSE + (255,), 2.2, 12, 9)
fen = D['fence'].intersection(FRb); pline(fen, INK, 3.5); pdash(fen, WHITE + (255,), 1.6, 6, 6)
for p in (chop, term):
    x, y = rps(p.x, p.y); r = 16 * SS; pd.ellipse([x - r, y - r, x + r, y + r], fill=RDK, outline=WHITE, width=4 * SS)
pan = pan.resize((W, H), Image.LANCZOS)
im.paste(pan.crop(PB), PB[:2]); d = ImageDraw.Draw(im, 'RGBA')
d.rectangle([rp(zx0, zy1), rp(zx1, zy0)], outline=LINE2, width=2)
# tags: what each piece is, and its size (m²)
f_ = lambda v: f"{int(round(v, -1)):,}"
def lab(p, t, sub, col, dx, dy, size=30):
    tx, ty = p[0] + dx, p[1] + dy
    f, f2 = fnt('b', size), fnt('r', size * 0.8); tw = max(d.textlength(t, font=f), d.textlength(sub, font=f2) if sub else 0)
    x0 = tx - tw - 12 if dx < 0 else tx - 12; hh = size * (1.55 if not sub else 2.5)
    x0 = min(max(x0, PB[0] + 14), PB[2] - 14 - (tw + 24)); ty = min(max(ty, PB[1] + 14 + size), PB[3] - 14 - hh + size); tx = min(max(tx, x0), x0 + tw + 24)
    d.line([p, (tx, ty - size * 0.4)], fill=col, width=3); d.ellipse([p[0] - 6, p[1] - 6, p[0] + 6, p[1] + 6], fill=col)
    d.rectangle([x0, ty - size, x0 + tw + 24, ty - size + hh], fill=WHITE, outline=col, width=3)
    d.text((x0 + 12, ty), t, font=f, fill=col, anchor='ls')
    if sub: d.text((x0 + 12, ty + size * 1.0), sub, font=f2, fill=GREY, anchor='ls')
c = PIECES['station'].representative_point(); lab(rp(c.x, c.y), 'STATION PLOT · %s m²' % f_(PIECES['station'].area), 'rural land', RED, -160, -60)
c = PIECES['school'].representative_point(); lab(rp(c.x, c.y), 'SCHOOL PLOT · %s m²' % f_(PIECES['school'].area), 'urban land', RED, -60, 170)
lp_ = max(G['lots'], key=lambda q: q.area * (q.centroid.y > 4110600)); c = lp_.representative_point()
lab(rp(c.x, c.y), '122 EMPTY PLOTS · %s m²' % f_(sum(q.area for q in G['lots'])), 'Los Llanos · mostly urban (13 % in PP-6)', RED, 40, -150)
lo = max(G['add'], key=lambda a: a['g'].area * (a['g'].centroid.x > 441560))['g'].representative_point()
lab(rp(lo.x, lo.y), '%d LOW BUILDINGS' % len(G['add']), '1–2 floors (Catastro)', RDK, 270, 190)
c = PIECES['corner'].representative_point(); lab(rp(c.x, c.y), 'BASE CORNER · ≈%s m²' % f"{int(round(PIECES['corner'].area, -3)):,}", 'Defence land (rural)', RED, 260, 80)
wq = max(PIECES['west'].geoms, key=lambda q: q.area) if hasattr(PIECES['west'], 'geoms') else PIECES['west']; c = wq.representative_point()
lab(rp(c.x, c.y), 'BASE EDGE · ≈%s m²' % f"{int(round(PIECES['west'].area, -3)):,}", 'Defence land · later, if released', RED, -120, 100)
lab(rp(chop.x, chop.y), 'LOS CHOPOS STOP', 'position approximate', RDK, 150, -40)
x, y = rp(chop.x + 500 * math.cos(math.radians(-104)), chop.y + 500 * math.sin(math.radians(-104)))
d.text((x + 12, y), '500 m from a stop', font=fnt('r', 28), fill=RDK, anchor='lm', stroke_width=5, stroke_fill=WHITE)
_bl = D['base'].intersection(D['FR']).difference(WORKED.buffer(80)); _bl = max(_bl.geoms, key=lambda q: q.area) if hasattr(_bl, 'geoms') else _bl
from shapely.ops import polylabel as _pl
_q = Point(442270, 4110120); x, y = rp(_q.x, _q.y); d.text((x, y), 'ARMILLA AIR BASE', font=fnt('b', 34), fill=INK2, anchor='mm', stroke_width=6, stroke_fill=WHITE)
sb = 200 * zs; sx, sy = RX0 + ox_ + 40, RY0 + oy_ + (zy1 - zy0) * zs - 50
d.rectangle([sx, sy, sx + sb, sy + 12], fill=INK); d.rectangle([sx + sb / 2, sy, sx + sb, sy + 12], fill=WHITE, outline=INK, width=2)
d.text((sx, sy - 10), '0', font=fnt('r', 26), fill=INK, anchor='ms'); d.text((sx + sb, sy - 10), '200 m', font=fnt('r', 26), fill=INK, anchor='ms')
# titles and notes
d.text((60, 110), 'WHERE WE WORKED', font=fnt('b', 84), fill=INK, anchor='ls')
d.text((62, 160), 'The west corner: Los Llanos (Las Gabias), the Los Chopos metro stop and the north-west corner of the Armilla air base',
       font=fnt('r', 32), fill=GREY, anchor='ls')
d.text((PX0, PY0 - 18), 'The base, the five towns and the metro', font=fnt('b', 36), fill=INK, anchor='ls')
d.text((RX0 + ox_, PY0 - 18), 'The west corner (red frame on the left)', font=fnt('b', 36), fill=INK, anchor='ls')
d.text((W - 60, H - 30), 'Plan: OSM, IGN MDT25 · plots and buildings: Catastro · base outline: OSM (way 130984030) · metro: OSM; Los Chopos and La Gloria placed by us · pieces: ours; ≈ = our outline',
       font=fnt('r', 24), fill=GREY, anchor='rs')
im.save(OUT, optimize=True)
print('written', OUT, json.dumps({k: round(v.area) for k, v in PIECES.items()}), 'granada_km', round(dist / 1000, 2))
