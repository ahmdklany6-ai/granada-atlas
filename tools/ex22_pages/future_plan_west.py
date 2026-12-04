"""Exercise 2.2 · the west corner: what the plans in force will build, and what is being built (owner, 4 Dec 2026: "where you made the
alternatives, show me the future plan from what I sent you — what will be built there, and has the land been divided and sold as the
municipality planned"). Plan facts: Diputación de Granada planning GIS (sector / unit outlines and their stage) and the Las Gabias plan
(PGOU-Adaptación Parcial 2009, Memoria Anexo IV: areas, homes, protected share). Building facts: Catastro (year of each building).
Ownership and sales are not public (Catastro owners are protected data): new buildings by year are shown as the visible sign.
Usage: python3 tools/ex22_pages/future_plan_west.py data/ex22/frame_NW.json <dipgra dir> <out.png>   env FONT_DIR
Not part of the site or of the tests."""
import os, sys, json, math, subprocess
import numpy as np
from PIL import Image, ImageDraw
from shapely.geometry import shape, box, Point
from shapely.ops import unary_union
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import west_design as wd
from axo import fnt, mix, polys, lines, PAPER, RED, RDK, ROSE, BLUSH, INK, DARK, WHITE, G1, G2, G3, G4, G5, G6, OLIVE_M, BLUE_D, BLUE_M, BLUE_P, BLUE_K, KHAKI
# owner, 4 Dec 2026: no pinks — one family per kind of piece, red kept for what has been built since 2020
C_PP, C_UE, C_LOT, C_BASE, C_ST = BLUE_D, OLIVE_M, (127, 157, 174), (95, 95, 95), (191, 176, 101)
FRAME, DIP, OUT = sys.argv[1:4]
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
BM = {k: tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) for k, v in json.loads(subprocess.check_output(['node', '-e', "console.log(JSON.stringify(require('./js/palette.js').basemap))"], cwd=ROOT)).items() if v.startswith('#')}
D = wd.load(FRAME); G = wd.design(D)
FR = box(440990, 4109900, 442060, 4110900)
load = lambda n: [(shape(f['geometry']).buffer(0), f['properties']) for f in json.load(open(os.path.join(DIP, n + '.geojson')))['features'] if f['geometry']]
UNITS = [(g, p) for g, p in load('CLASIFICACION_DEL_SUELO_6') + load('CLASIFICACION_DEL_SUELO_7') if g.intersects(FR) and g.intersection(FR).area > 3000 and p.get('codigo_ine') == '18905']
# the Las Gabias plan's figures (Memoria Anexo IV, as read and checked on 2 Dec 2026)
FACT = {'PP-6': ('Sector PP-6 · approved 2015', '28,800 m² · 99 homes (≈ 38 protected)'),
        'UE-3': ('Unit UE-3 · not developed', '20,900 m² · 209 homes · 30 % protected'),
        'UE-4': ('Unit UE-4 · not developed', '24,840 m² · 248 homes · 30 % protected'),
        'UE-8': ('Unit UE-8 · not developed', '21,490 m² · 215 homes · 30 % protected')}
W, H, SS = 3840, 2160, 2
MX0, MY0, MW, MH = 60, 230, 2480, H - 300
x0, y0, x1, y1 = FR.bounds; s = min(MW / (x1 - x0), MH / (y1 - y0)); ox, oy = MX0, MY0 + (MH - (y1 - y0) * s) / 2
P = lambda x, y: ((ox + (x - x0) * s) * SS, (oy + (y1 - y) * s) * SS); Pf = lambda x, y: (ox + (x - x0) * s, oy + (y1 - y) * s)
big = Image.new('RGB', (W * SS, H * SS), WHITE); d = ImageDraw.Draw(big, 'RGBA')
def fill(g, col, a=255, outline=None, w=1):
    for q in polys(g.intersection(FR)): d.polygon([P(*c) for c in q.exterior.coords], fill=tuple(col) + (a,), outline=(tuple(outline) + (255,)) if outline else None, width=w * SS)
def hatch(g, col, step=10):
    gg = g.intersection(FR); bx0, by0, bx1, by1 = gg.bounds; R = (bx1 - bx0) + (by1 - by0)
    for t in np.arange(-R, R, step / s):
        l = Point(0, 0).buffer(0)
        from shapely.geometry import LineString
        l = LineString([(bx0 + t, by0), (bx0 + t + R, by0 + R)]).intersection(gg)
        for q in lines(l): d.line([P(*c) for c in q.coords], fill=tuple(col) + (220,), width=2 * SS)
fill(FR, BM['land'])
for g, lu in D['landuse']:
    if lu in ('farmland', 'orchard', 'meadow'): fill(g, BM['agri'])
fill(D['base'], BM['block'])
for g, nm in D['parks']: fill(g, BM['green'])
for g, sd_ in D['streets']:
    if g.intersects(FR):
        for q in lines(g.intersection(FR)): d.line([P(*c) for c in q.coords], fill=BM['road'] + (255,), width=int(wd.WID.get(sd_.get('hw'), 6) * s * SS))
# plan pieces
fill(G['quarter'], G2, 255, C_BASE, 3); hatch(G['quarter'], C_BASE, 14)
fill(G['station_sq'], C_ST, 255, KHAKI, 2)
for p in G['lots']: fill(p, BLUE_P, 255, C_LOT, 1)
for g, p in UNITS:
    nm = (p.get('NOMBRE') or '').strip()
    if nm == 'PP-6': fill(g, C_PP, 70, C_PP, 4)
    else: fill(g, (214, 205, 166), 140, C_UE, 4); hatch(g, C_UE, 9)
# buildings: grey, new ones (built 2020 or later, Catastro) in red
for g, b in D['blds']:
    if not g.intersects(FR): continue
    y = b.get('y') or 0
    col = RED if y >= 2020 else (G3 if y >= 2000 else G4)
    fill(g, col, 255)
fen = D['fence'].intersection(FR)
for q in lines(fen): d.line([P(*c) for c in q.coords], fill=INK + (255,), width=4 * SS)
tr = D['track'].intersection(FR)
for q in lines(tr): d.line([P(*c) for c in q.coords], fill=WHITE + (255,), width=10 * SS); d.line([P(*c) for c in q.coords], fill=RDK + (255,), width=5 * SS)
img = big.resize((W, H), Image.LANCZOS); d = ImageDraw.Draw(img, 'RGBA')
def tag(pt, t1, t2, col, dx, dy):
    x, y = Pf(*pt); tx, ty = x + dx, y + dy; d.line([(x, y), (tx, ty)], fill=col, width=3); d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=col)
    f1, f2 = fnt('b', 28), fnt('r', 23); tw = max(d.textlength(t1, font=f1), d.textlength(t2, font=f2)) + 24
    bx = tx - tw if dx < 0 else tx; d.rectangle([bx, ty - 30, bx + tw, ty + 40], fill=WHITE, outline=col, width=3)
    d.text((bx + 12, ty - 4), t1, font=f1, fill=col, anchor='ls'); d.text((bx + 12, ty + 28), t2, font=f2, fill=G6, anchor='ls')
offs = {'PP-6': (-40, -170), 'UE-3': (140, -120), 'UE-4': (160, 90), 'UE-8': (260, -60)}
for g, p in UNITS:
    nm = (p.get('NOMBRE') or '').strip()
    if nm in FACT: c = g.intersection(FR).representative_point(); tag((c.x, c.y), *FACT[nm], C_PP if nm == 'PP-6' else C_UE, *offs.get(nm, (100, 100)))
    elif g.intersection(FR).area > 10000: c = g.intersection(FR).representative_point(); tag((c.x, c.y), 'Urban unit · not developed', '%s m² · no name in the data' % f"{round(g.intersection(FR).area, -2):,.0f}", C_UE, 260, 40)
_pp6 = unary_union([g for g, p in UNITS if (p.get('NOMBRE') or '').strip() == 'PP-6'])
c = max([q for q in G['lots'] if not q.intersects(_pp6)], key=lambda q: q.area * (q.centroid.y > 4110700)).representative_point(); tag((c.x, c.y), '122 EMPTY PLOTS · already divided', 'Residencial A: detached, 2 floors, 7 m', BLUE_K, 200, -40)
c = G['quarter'].representative_point(); tag((c.x, c.y), 'BASE CORNER · Defence land', 'POTAUG 4.27: homes + services if released', INK, 150, 60)
c = G['station_sq'].representative_point(); tag((c.x, c.y), 'STATION PLOT · rural land', 'nothing planned', KHAKI, 40, -130)
# right column
RX = MX0 + MW + 70; y = MY0 + 20
d.text((RX, y), 'WHAT THE PLAN WILL BUILD', font=fnt('b', 32), fill=RED, anchor='ls'); y += 52
for t, v in [('PP-6 (approved 2015)', '99 homes'), ('UE-3 + UE-4 + UE-8 (not started)', '672 homes'), ('122 empty plots (Residencial A)', '≈ 110–145 houses'), ('Base corner (only if released)', 'no figure yet')]:
    d.text((RX, y), t, font=fnt('r', 27), fill=INK, anchor='ls'); d.text((W - 60, y), v, font=fnt('b', 27), fill=INK, anchor='rs'); y += 44
y += 30; d.text((RX, y), 'IS IT DIVIDED AND SOLD?', font=fnt('b', 32), fill=RED, anchor='ls'); y += 52
for t in ['Divided: yes. The 122 plots are separate Catastro', 'parcels (median 500 m²) on built streets.',
          'Being built: yes. 140 new buildings round them', 'since 2020; PP-6 got 29 buildings in 2024.',
          'Not started: UE-3, UE-4, UE-8 — still 1–9 parcels', 'each, no reparcelling registered here.',
          'Sold: unknown — owners are not public', '(Catastro protects them; Registro de la Propiedad).']:
    d.text((RX, y), t, font=fnt('r', 26), fill=INK, anchor='ls'); y += 38
y += 30; d.text((RX, y), 'KEY', font=fnt('b', 30), fill=RED, anchor='ls'); y += 46
for col, t, a in [(RED, 'building from 2020 on (Catastro)', 255), (G3, 'building 2000–2019', 255), (G4, 'building before 2000', 255), (C_PP, 'approved sector (PP-6)', 90), (C_UE, 'unit not developed (hatched)', 140), (BLUE_P, 'empty plot', 255), (C_ST, 'station plot', 255), (C_BASE, 'base corner (hatched)', 120)]:
    d.rectangle([RX, y - 26, RX + 50, y + 4], fill=tuple(col) + (a,), outline=G4); d.text((RX + 70, y), t, font=fnt('r', 26), fill=INK, anchor='ls'); y += 44
d.text((60, 110), 'WHAT THE PLANS WILL BUILD', font=fnt('b', 84), fill=RED, anchor='ls')
d.text((62, 168), 'The west corner, Las Gabias (Los Llanos): sectors and units of the plan in force, and what has been built since 2020', font=fnt('r', 32), fill=G6, anchor='ls')
d.text((W - 60, H - 30), 'Plan: Diputación de Granada GIS; Las Gabias PGOU-Adaptación Parcial 2009 (Memoria, Anexo IV) · buildings and years: Catastro · ownership not public · unit positions from the GIS',
       font=fnt('r', 22), fill=G5, anchor='rs')
img.save(OUT, optimize=True); print('written', OUT)
