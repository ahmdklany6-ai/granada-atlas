"""Exercise 2.2 · the west corner, one ZONING DIAGRAM per group (owner, 2 Dec 2026: "for each alternative a map that shows how the
area is divided, write on each zone what it is, and draw the crossings like this, with arrows" — after campus-plan diagrams: a pale
grey plan, each zone a soft glow with its name along its edge, main roads as grey arrows, crossings as ticks; clarity only, not copied).
Zones come from west_groups.build (the same geometry as the 3D plans); the walks to the metro from west_groups.movement.
Usage: python3 tools/ex22_pages/west_zones.py <group> data/ex22/frame_NW.json <out.png>   env FONT_DIR
Not part of the site or of the tests."""
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from shapely.geometry import Point, LineString, box
from shapely.ops import unary_union, linemerge
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import west_design as wd, west_groups as wg
from axo import fnt, mix, polys, lines, PAPER, RED, RDK, ROSE, RTINT, BLUSH, INK, DARK, WHITE, G1, G2, G3, G4, G5, G6, BLUE_K, BLUE_D, BLUE_M, BLUE_P, WATER, SAND, KHAKI, OLIVE_M, LAWN, LAWN_D

GROUP, FRAME, OUT = sys.argv[1:4]
D = wd.load(FRAME); G = wd.design(D); R = wg.build(D, G, GROUP); M = wg.movement(D, G, R, GROUP)
chop, term, base, Q = D['chop'], D['term'], D['base'], G['quarter']
W, H, SS = 3840, 2160, 2
TEAL = (98, 140, 140)
NAME = {'farmers': 'FARMERS', 'residents': 'RESIDENTS', 'municipality': 'MUNICIPALITY', 'investor': 'INVESTORS', 'defence': 'MINISTRY OF DEFENCE'}
ACC = {'farmers': OLIVE_M, 'residents': RED, 'municipality': BLUE_D, 'investor': RDK, 'defence': (83, 70, 28)}[GROUP]
C = {'home': RED, 'school': BLUE_D, 'public': BLUE_D, 'green': (191, 176, 101), 'farm': (214, 205, 166), 'square': (196, 150, 60), 'money': RDK, 'military': (83, 70, 28), 'later': ROSE, 'walk': RED}

# ---------------------------------------------------------------- zones: (geometry, label, colour key, buildings to show strong)
S_ = lambda kinds: [s['g'] for s in R['solids'] if s['kind'] in kinds]
grd = lambda kinds: unary_union([g for g, k in R['grounds'] if k in kinds and not g.is_empty])
lots = unary_union([p.buffer(0.5, join_style=2) for p in G['lots']]).buffer(-0.5, join_style=2)   # the empty plots themselves (they lie among existing homes)
walk = G['walk'].buffer(14)
Z = []
if GROUP == 'farmers':
    Z += [(grd(('fields', 'fields_alt')).difference(grd(('allot',))), 'FIELDS · ACEQUIAS', 'farm', []), (grd(('orchard_ground',)), 'OLIVE GROVE', 'green', []),
          (unary_union(S_(('farm',))).buffer(14), 'FARM SHED', 'farm', S_(('farm',))), (grd(('allot',)), 'ALLOTMENTS', 'green', []),
          (G['station_sq'].buffer(6), 'MARKET STALLS', 'square', S_(('kiosk',)))]
if GROUP == 'residents':
    Z += [(lots, 'HOUSES · 2 FLOORS', 'home', S_(('villa',))), (G['school_plot'].buffer(4), 'SCHOOL', 'school', [s['g'] for s in G['school']]),
          (Q, 'PARK FOR LOS LLANOS', 'green', []), (G['station_sq'].buffer(6), 'STATION SQUARE', 'square', []), (walk, 'METRO WALK', 'walk', [])]
if GROUP == 'municipality':
    pub = unary_union(S_(('public',))).buffer(16); front = unary_union([s['g'] for s in R['solids'] if s.get('shop')]).buffer(10)
    Z += [(lots, 'HOUSES AS ZONED', 'home', S_(('villa',))), (G['school_plot'].buffer(4), 'SCHOOL', 'school', [s['g'] for s in G['school']]),
          (grd(('lawn', 'pitch')).difference(pub).difference(front), 'PARK', 'green', []), (pub, 'PUBLIC FACILITIES', 'public', S_(('public',))),
          (front, 'HOMES + SHOPS', 'home', []), (G['corner_square'].buffer(4), 'MARKET SQUARE', 'square', []), (walk, 'METRO WALK', 'walk', [])]
if GROUP == 'investor':
    homes = [s['g'] for s in R['solids'] if s['kind'] == 'home']
    Z += [(lots, 'ROWS · +1 FLOOR', 'money', [g for g in homes if g.intersects(lots)]), (G['school_plot'].buffer(4), 'FLATS · NO SCHOOL', 'money', [g for g in homes if g.within(G['school_plot'].buffer(2))]),
          (G['station_sq'].buffer(6), 'BLOCK AT THE STOP', 'money', [g for g in homes if g.intersects(G['station_sq'])]), (Q, 'NEW QUARTER · 4–5 FLOORS', 'money', [g for g in homes if g.within(Q.buffer(2))]),
          (unary_union([b['g'] for b in G['later']]).buffer(14), 'LATER', 'later', [])]
if GROUP == 'defence':
    Z += [(grd(('clear', 'road')).buffer(4), 'SECURITY BAND', 'military', []), (grd(('buffer',)), 'CORNER KEPT EMPTY', 'green', []),
          (unary_union(S_(('military',))).buffer(10), 'GUARD POST', 'military', S_(('military',)))]
Z = [(g, t, k, b) for g, t, k, b in Z if not g.is_empty]
# one clean area per zone: close the gaps between its pieces (tracks, plot edges), and no two zones on top of each other
# (smaller zones keep their ground, larger ones give it up)
CLOSE = {'home': 2.0, 'money': 2.0, 'farm': 4.0, 'green': 4.0}
Z = [(g.buffer(CLOSE.get(k, 2.0), join_style=2).buffer(-CLOSE.get(k, 2.0), join_style=2).buffer(0), t, k, b) for g, t, k, b in Z]
_acc = None; _Z = []
for g, t, k, b in sorted(Z, key=lambda z: z[0].area):
    g2 = g if _acc is None else g.difference(_acc.buffer(0.5))
    g2 = unary_union([q for q in polys(g2) if q.area > 60])
    if not g2.is_empty: _Z.append((g2, t, k, b)); _acc = g2 if _acc is None else unary_union([_acc, g2])
Z = sorted(_Z, key=lambda z: -z[0].area)

# ---------------------------------------------------------------- view (north up)
fit = unary_union([p for p in G['lots'] if p.distance(D['corner']) < 450] + [Q, G['station_sq'], G['school_plot'], chop.buffer(80)]).buffer(60)   # the same view in all five
FX0, FY0, FX1, FY1 = D['FR'].bounds; TOP, BOT, SIDE = 0, 0, 0
x0, y0, x1, y1 = fit.bounds
s = W / (FX1 - FX0)                                                  # the whole width of the frame: the data reach the sheet's edges
if os.environ.get('BASE_PDF'): s = W / 1800.0                       # on the owner's 1:25,000 sheet: a little wider (the sheet is enlarged less)
vw, vh = W / s, H / s
cx = min(max((x0 + x1) / 2, FX0 + vw / 2), FX1 - vw / 2); cy = min(max((y0 + y1) / 2 + 60, FY0 + vh / 2), FY1 - vh / 2)
if os.environ.get('BASE_PDF'): cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 + 60
ox, oy = W / 2, H / 2
P = lambda x, y: ((ox + (x - cx) * s) * SS, (oy - (y - cy) * s) * SS)
Pf = lambda x, y: (ox + (x - cx) * s, oy - (y - cy) * s)
V = box(cx - (W / 2) / s, cy - (H - oy) / s, cx + (W / 2) / s, cy + oy / s)
big = Image.new('RGB', (W * SS, H * SS), (244, 243, 238)); d = ImageDraw.Draw(big, 'RGBA')
px = lambda m: max(1, int(m * s * SS))
def split(g, step=40.0):
    """polygons with holes (a band round the base) cut into tiles without holes, so a fill does not cover the hole"""
    out = []
    for q in polys(g):
        if not len(q.interiors): out.append(q); continue
        x0_, y0_, x1_, y1_ = q.bounds
        for x in np.arange(x0_, x1_, step):
            for y in np.arange(y0_, y1_, step): out += [r for r in polys(q.intersection(box(x, y, x + step, y + step))) if not len(r.interiors)]
    return out
def fill(g, col, a=255, outline=None, w=1):
    for q in split(g):
        d.polygon([P(*c) for c in q.exterior.coords], fill=tuple(col) + (a,), outline=outline, width=w)
        pass
def stroke(g, col, w, a=255):
    for l in lines(g) + [q.exterior for q in polys(g)]: d.line([P(*c) for c in l.coords], fill=tuple(col) + (a,), width=w, joint='curve')
def dashed(g, col, w, on=10, off=7):
    for l in lines(g) + [q.exterior for q in polys(g)]:
        t = 0.0
        while t < l.length:
            a, b = l.interpolate(t), l.interpolate(min(l.length, t + on)); d.line([P(a.x, a.y), P(b.x, b.y)], fill=col, width=w); t += on + off

# ---------------------------------------------------------------- the atlas's own base map (js/palette.js basemap: land, farmland, green,
# water, buildings, white streets with a casing, rail), as on the website (owner, 2 Dec 2026: "use our base map")
import json as _j, subprocess as _sp
_BM = _j.loads(_sp.check_output(['node', '-e', "console.log(JSON.stringify(require('./js/palette.js').basemap))"], cwd=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')))
hx = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)); BM = {k: hx(v) for k, v in _BM.items() if v.startswith('#')}
import pdf_base
if pdf_base.enabled():                     # the owner's 1:25,000 sheet as the ground (BASE_PDF), registered to EPSG:25830
    big.paste(pdf_base.warp(big.size, P, lighten=0.12)); d = ImageDraw.Draw(big, 'RGBA')
else:
    fill(V, BM['land'])
    for g, lu in D['landuse']:
        if lu in ('farmland', 'orchard', 'meadow') and g.intersects(V): fill(g, BM['agri'])
        elif lu in ('grass', 'recreation_ground') and g.intersects(V): fill(g, BM['green'])
    fill(base.intersection(V), BM['block'])
    for g, nm in D['parks']:
        if g.intersects(V): fill(g, BM['green'])
    for g, w_ in D['water']:
        if g.intersects(V): stroke(g, BM['water'], px({'river': 7, 'stream': 3}.get(w_.get('ww'), 2))); stroke(g, BM['waterLine'], max(2, px(1)))
    MAJ = ('primary', 'secondary', 'tertiary', 'trunk')
    for pass_ in ('casing', 'road'):
        for g, sd in D['streets']:
            if not g.intersects(V): continue
            hw = sd.get('hw'); wdt = px(wd.WID.get(hw, 6)); gg = g.intersection(V.buffer(50))
            if pass_ == 'casing': stroke(gg, BM['casingMajor'] if hw in MAJ else BM['casing'], wdt + 3 * SS)
            else: stroke(gg, BM['road'], wdt)
    for g, b in D['blds']:
        if g.intersects(V): fill(g, BM['bld'], 255, BM['bldLine'] + (255,), 1)
    tr = D['track']; stroke(tr, BM['rail'], px(3.5)); dashed(tr, BM['land'] + (255,), 2, 4, 4)
    # the base's fence: black with white dashes (the analysis style)
    stroke(D['fence'].intersection(V), INK, 4 * SS); dashed(D['fence'].intersection(V), WHITE + (255,), 2 * SS, 6, 6)

# ---------------------------------------------------------------- zones: flat areas with a clear edge, nothing else (owner, 2 Dec 2026:
# "no glow, just mark the areas")
for g, t, k, b in Z:
    fill(g, mix(C[k], WHITE, 0.3), 150)
    for q in polys(g): d.line([P(*c) for c in q.exterior.coords] , fill=tuple(mix(C[k], DARK, 0.15)) + (255,), width=3 * SS, joint='curve')

# ---------------------------------------------------------------- movement: grey arrows on the main roads, red walks to the metro
def arrowhead(p_end, p_prev, col, size):
    ux, uy = p_end[0] - p_prev[0], p_end[1] - p_prev[1]; n = math.hypot(ux, uy) or 1; ux, uy = ux / n, uy / n
    d.polygon([(p_end[0] + ux * size, p_end[1] + uy * size), (p_end[0] - uy * size * 0.7, p_end[1] + ux * size * 0.7), (p_end[0] + uy * size * 0.7, p_end[1] - ux * size * 0.7)], fill=col)
CARL = linemerge(unary_union([g for g, sd in D['streets'] if sd.get('hw') in wg.CAR]).intersection(V.buffer(-120)))
for l in sorted(lines(CARL), key=lambda l: -l.length)[:7]:
    if l.length < 250: continue
    pts = [P(*c) for c in l.simplify(4).coords]
    d.line(pts, fill=(255, 255, 255, 230), width=19 * SS, joint='curve'); d.line(pts, fill=(140, 140, 140, 255), width=11 * SS, joint='curve')
    for (a_, b_), cw in (((pts[-1], pts[-2]), l.coords[-1]), ((pts[0], pts[1]), l.coords[0])):
        e = (a_[0] / SS, a_[1] / SS); at_frame = Point(cw).distance(D['FR'].exterior) < 150   # the road leaves the drawn data
        if e[0] < 420 or e[0] > W - 420 or e[1] < 420 or e[1] > H - 420 or at_frame:
            arrowhead(a_, b_, (255, 255, 255, 230), 44 * SS); arrowhead(a_, b_, (140, 140, 140, 255), 34 * SS)
import networkx as nx
from scipy.spatial import cKDTree
Gr = M['graph']; nodes = list(Gr.nodes); kd = cKDTree(np.array(nodes)); near = lambda p: nodes[kd.query([p[0], p[1]])[1]]
ORIG = [(441481.0 + 160 * wg.E[0], 4110337.0 + 160 * wg.E[1]), (441515, 4110628), G['school_plot'].centroid.coords[0]] + ([wg.W_(160, 140)] if GROUP != 'defence' else [])
for o in ORIG:
    best = None
    for st in (chop, term):
        try:
            p_ = nx.shortest_path(Gr, near(o), near((st.x, st.y)), weight='w'); L_ = sum(math.dist(a, b) for a, b in zip(p_, p_[1:]))
            if best is None or L_ < best[1]: best = (p_, L_)
        except nx.NetworkXNoPath: pass
    if best and len(best[0]) > 2:
        pts = [P(*c) for c in LineString(best[0]).simplify(2).coords]
        d.line(pts, fill=tuple(RTINT) + (230,), width=16 * SS, joint='curve'); d.line(pts, fill=RED + (255,), width=6 * SS, joint='curve')
        k = max(0, len(pts) - 2); arrowhead(pts[-1], pts[k - 1] if k else pts[0], RED + (255,), 20 * SS)
# crossings: two ticks across the road, as on a plan
CAR = unary_union([g for g, sd in D['streets'] if sd.get('hw') in wg.CAR])
for c in M['crossings']:
    pc = Point(c); t0 = CAR.project(pc) if CAR.geom_type == 'LineString' else None
    nl = min(lines(CAR), key=lambda l: l.distance(pc)); t = nl.project(pc); a, b = nl.interpolate(max(0, t - 3)), nl.interpolate(min(nl.length, t + 3))
    ux, uy = b.x - a.x, b.y - a.y; n = math.hypot(ux, uy) or 1; ux, uy = ux / n, uy / n
    for off in (-3.0, 3.0):
        m = (c[0] + ux * off, c[1] + uy * off); d.line([P(m[0] - uy * 10, m[1] + ux * 10), P(m[0] + uy * 10, m[1] - ux * 10)], fill=DARK + (255,), width=4 * SS)
for st in (chop, term):
    x, y = P(st.x, st.y); r = 16 * SS; d.ellipse([x - r, y - r, x + r, y + r], fill=RDK, outline=WHITE, width=3 * SS)
img = big.resize((W, H), Image.LANCZOS)
mk = Image.new('L', (W, H), 0); ImageDraw.Draw(mk).rounded_rectangle([60, 60, W - 60, H - 60], radius=60, fill=255); mk = mk.filter(ImageFilter.GaussianBlur(45))
img = Image.composite(img, Image.new('RGB', (W, H), PAPER), mk); d = ImageDraw.Draw(img, 'RGBA')

# ---------------------------------------------------------------- names along the zones' edges
def text_on_path(text, pts, size, col):
    f = fnt('b', size); L = LineString(pts); widths = [d.textlength(ch, font=f) + size * 0.12 for ch in text]; tot = sum(widths)
    t = max(0, (L.length - tot) / 2)
    for ch, w_ in zip(text, widths):
        a, b = L.interpolate(t), L.interpolate(min(L.length, t + w_)); ang = math.degrees(math.atan2(-(b.y - a.y), b.x - a.x))
        ci = Image.new('RGBA', (int(size * 1.6), int(size * 1.6)), (0, 0, 0, 0)); cd = ImageDraw.Draw(ci)
        cd.text((size * 0.8, size * 0.8), ch, font=f, fill=tuple(col) + (255,), anchor='mm', stroke_width=max(2, size // 9), stroke_fill=(255, 255, 255, 235))
        ci = ci.rotate(ang, resample=Image.BICUBIC); m = L.interpolate(t + w_ / 2); img.paste(ci, (int(m.x - ci.width / 2), int(m.y - ci.height / 2)), ci); t += w_
def label(g, text, col, size):
    ring = max(polys(g.buffer(60).buffer(-30).simplify(6)), key=lambda q: q.area).exterior; pts = [Pf(*c) for c in ring.coords]; L = LineString(pts)
    tot = sum(d.textlength(ch, font=fnt('b', size)) + size * 0.12 for ch in text) + 20
    if L.length < tot * 1.05:
        c = g.representative_point(); x, y = Pf(c.x, c.y); d.text((x, y), text, font=fnt('b', size), fill=col, anchor='mm', stroke_width=5, stroke_fill=WHITE); return
    top = min(range(len(pts)), key=lambda i: pts[i][1])                  # first try the top of the zone, then round its edge
    t_top = L.project(Point(pts[top])); cands = []
    for k in range(48):
        t0 = (t_top + ((k + 1) // 2) * (1 if k % 2 else -1) * L.length / 48) % L.length
        seg = [(p.x, p.y) for p in (L.interpolate((t0 + u) % L.length) for u in np.linspace(-tot / 2, tot / 2, 40))]
        if seg[-1][0] < seg[0][0]: seg = seg[::-1]
        bx = (min(p[0] for p in seg) - size * 0.6, min(p[1] for p in seg) - size * 0.6, max(p[0] for p in seg) + size * 0.6, max(p[1] for p in seg) + size * 0.6)
        ok = bx[1] > 270 and bx[0] > 20 and bx[2] < W - 20 and bx[3] < H - 50 and all(bx[2] < q[0] or bx[0] > q[2] or bx[3] < q[1] or bx[1] > q[3] for q in PLACED)
        ang = abs(math.degrees(math.atan2(seg[-1][1] - seg[0][1], seg[-1][0] - seg[0][0])))
        straight = math.dist(seg[0], seg[-1]) / max(1.0, LineString(seg).length)
        cands.append((ok, ang, seg, bx, straight))
    pick = (next((c for c in cands if c[0] and c[1] <= 32 and c[4] > 0.97), None) or next((c for c in cands if c[0] and c[4] > 0.97), None)
            or next((c for c in cands if c[0] and c[1] <= 32), None) or next((c for c in cands if c[0]), None) or cands[0])   # readable first: level, no bend
    _, _, seg, bx, _ = pick
    PLACED.append(bx); text_on_path(text, seg, size, col)
PLACED = [(W - 600, 0, W, 300)]
for g, t, k, b in sorted(Z, key=lambda z: z[0].area): label(g, t, mix(C[k], DARK, 0.25), 50 if g.area > 20000 else 40)

from shapely.ops import polylabel
_free = base.intersection(V.buffer(-260)).difference(unary_union([g for g, *_ in Z]).buffer(80))
_free = max(polys(_free), key=lambda q: q.area) if not _free.is_empty else base.intersection(V)
_lp = polylabel(_free, 5.0); bp = Pf(_lp.x, _lp.y); d.text(bp, 'ARMILLA AIR BASE', font=fnt('b', 56), fill=(120, 120, 120), anchor='mm', stroke_width=6, stroke_fill=WHITE)
# ---------------------------------------------------------------- page
d.text((70, 130), NAME[GROUP], font=fnt('b', 110), fill=ACC, anchor='ls', stroke_width=8, stroke_fill=WHITE)
d.text((74, 196), 'ZONES AND MOVEMENT · THE WEST CORNER, LAS GABIAS · NORTH UP', font=fnt('b', 32), fill=G6, anchor='ls', stroke_width=5, stroke_fill=WHITE)
kx, ky, fk = W - 560, 80, fnt('r', 28)
d.line([(kx, ky - 12), (kx + 40, ky - 12)], fill=(170, 170, 170), width=9); d.polygon([(kx + 52, ky - 12), (kx + 38, ky - 22), (kx + 38, ky - 2)], fill=(170, 170, 170)); d.text((kx + 70, ky), 'main road', font=fk, fill=INK, anchor='ls', stroke_width=5, stroke_fill=WHITE); ky += 50
d.line([(kx, ky - 12), (kx + 40, ky - 12)], fill=RED, width=6); d.polygon([(kx + 52, ky - 12), (kx + 38, ky - 22), (kx + 38, ky - 2)], fill=RED); d.text((kx + 70, ky), 'walk to the metro', font=fk, fill=INK, anchor='ls', stroke_width=5, stroke_fill=WHITE); ky += 50
for o in (14, 26): d.line([(kx + o, ky - 24), (kx + o, ky)], fill=DARK, width=3)
d.text((kx + 70, ky), 'crossing', font=fk, fill=INK, anchor='ls', stroke_width=5, stroke_fill=WHITE); ky += 50
d.ellipse([kx + 6, ky - 28, kx + 34, ky], fill=RDK, outline=WHITE, width=3); d.text((kx + 70, ky), 'metro stop', font=fk, fill=INK, anchor='ls', stroke_width=5, stroke_fill=WHITE)
d.text((70, H - 24), 'Catastro · OSM · Diputación de Granada · schematic, ours', font=fnt('r', 20), fill=G5, anchor='ls')
img.save(OUT, optimize=True); print('written', OUT, [t for _, t, *_ in Z])
