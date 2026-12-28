"""Unit 03: six building principles for alternative 1 (owner, 28 Dec 2026), one tilted drawing of the whole base and one close view for each.
Shapes of the areas come from the plan itself (geo.json: areas, main, cross, walks, hangars, river ... as GeoJSON geometries in EPSG:25830). The new buildings are a
schematic massing laid out here by rules (rows along the nearest street, floors by distance from the main street); the towns are OSM footprints; heights are drawn x3 in the wide view.
usage: FONT_DIR=<IBM Plex woff/ttf dir> HE_FONT=<IBM Plex Sans Hebrew dir> building_principles.py <geo.json> <towns.shp> <en|he> <out.html>"""
import sys, os, json, math, glob, base64
import numpy as np, geopandas as gpd, shapely
from shapely.geometry import shape, Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely.affinity import rotate, translate
J = json.load(open(sys.argv[1])); LANG = sys.argv[3]; HE = LANG == 'he'
A = {k: shape(v).buffer(0) for k, v in J['areas'].items()}; base = shape(J['base']); main = shape(J['main']); U = unary_union
if main.geom_type != 'LineString': main = max(main.geoms, key=lambda z: z.length)
cross, walks, hang = [[shape(z) for z in J[k]] for k in ('cross', 'walks', 'hangars')]; river = U([shape(z) for z in J['river']]); park = shape(J['river_park'])
FI, GA, HO, ST, OF, LA, UN, OL = [A[k] for k in ('Fields', 'Gardens and green walks', 'Homes', 'Student homes, cafés below', 'Offices, shops below', 'Labs', 'University', 'Hangars and old base, public')]
parts = lambda g: [z for z in getattr(g, 'geoms', [g]) if z.geom_type == 'Polygon']
main_in = main.intersection(base.buffer(5)); main_in = main_in if main_in.geom_type == 'LineString' else max(main_in.geoms, key=lambda z: z.length)
NOBUILD = U([main.buffer(21)] + [c.buffer(10) for c in cross] + [w.buffer(9) for w in walks])
hu = U(hang).buffer(14)
B = []                                                                                                    # polygon, floors, kind
def rows(zone, ang, dep, gap, ln, pas, kind, fl, inset=7, big=.72, off=0):
    """buildings dep deep and ln long in rows at angle ang (degrees), gap between the rows, pas between two buildings"""
    c = zone.centroid; z = rotate(zone, -ang, origin=c); free = rotate(zone.buffer(-inset).difference(NOBUILD).difference(hu), -ang, origin=c); x0, y0, x1, y1 = z.bounds
    y = y0 + inset + off
    while y < y1:
        x = x0 + inset
        while x < x1:
            q = box(x, y, x + ln, y + dep); g = q.intersection(free)
            for g in parts(g):
                if g.area > big * q.area or (g.area > .4 * q.area and g.minimum_rotated_rectangle.area < 1.12 * g.area):
                    g = rotate(g, ang, origin=c); B.append((g, fl(g), kind))
            x += ln + pas
        y += dep + gap
azi = lambda l: math.degrees(math.atan2(l.coords[-1][1] - l.coords[0][1], l.coords[-1][0] - l.coords[0][0]))
mA = azi(LineString([main_in.interpolate(0), main_in.interpolate(main_in.length * .6)]))
bx = list(base.exterior.coords); W_ = min(bx); N_ = max(bx, key=lambda p: p[1]); S_ = min(bx, key=lambda p: p[1]); E_ = max(bx, key=lambda p: p[0])
nA = azi(LineString([(441750, 4110220), N_])); eA = azi(LineString([S_, (E_[0] - 30, 4110100)]))
dm = lambda g: g.distance(main)
for z in parts(OF): rows(z, mA, 19, 17, 58, 15, 'office', lambda g: 5 if dm(g) < 34 else 4 if dm(g) < 110 else 3)
for z in parts(LA): rows(z, mA, 34, 20, 54, 20, 'lab', lambda g: 3 if g.distance(OF) < 90 else 2)
for z in parts(UN): rows(z, mA, 24, 26, 62, 22, 'uni', lambda g: 3)
north = [z for z in parts(HO) if z.centroid.x < 443400]; ne = [z for z in parts(HO) if z.centroid.x >= 443400]
rim = base.boundary
for z in north: rows(z, nA, 13, 21, 42, 14, 'homes_shop', lambda g: 3 if g.distance(rim) > 40 else 2)
for z in ne:
    a = nA if z.centroid.y > 4110350 else eA; rows(z, a, 13, 21, 40, 14, 'homes', lambda g: 2 if g.distance(rim) < 45 else 4 if dm(g) < 60 else 3)
for z in parts(ST): rows(z, eA, 14, 22, 44, 14, 'student', lambda g: 3)
for z in parts(OL): rows(z, eA, 18, 24, 40, 22, 'infill', lambda g: 2)
old = [(g, 2, 'old') for g in hang]
T = gpd.read_file(sys.argv[2]); T = T[T.centroid.distance(base) < 900]; T = T[~T.centroid.within(base)]; town = list(T.geometry); near = T.centroid.distance(base).values < 260; tfl = T.floors.astype(float).values
tt = shapely.STRtree(town); nx_ = {i for i in tt.query([g for g, _, _ in B], predicate='dwithin', distance=45)[0]}; rimt = LineString([W_, N_, E_, S_])
B = [(g, min(f, 3) if g.distance(rimt) < 50 or i in nx_ else f, k) for i, (g, f, k) in enumerate(B)]     # never more than 3 floors beside the towns
foot = sum(g.area for g, _, _ in B); print(len(B), 'buildings, footprint km2', round(foot / 1e6, 3), {k: sum(1 for b in B if b[2] == k) for k in {b[2] for b in B}}, 'floors', {f: sum(1 for b in B if b[1] == f) for f in (2, 3, 4, 5)})
gr = U([GA, FI, park]); s100 = sum(g.area for g, _, _ in B if g.distance(gr) < 150) / foot; print('footprint within 150 m of a garden or the fields', round(s100, 2)); wv = [min(g.distance(o) for o, _, _ in B if o is not g) for g, _, k in B if k == 'office']; print('fields share', round(FI.area / base.area, 3), 'gardens', round(GA.area / base.area, 3))
# ---- the fields (owner, 28 Dec): plots of different crops, trees and greenhouses, each kind where it makes sense: the greenhouses in one place in the middle of the fields (marked by the owner),
# poplars along the river, fruit trees beside the homes and in the whole south field (marked by the owner), grain and vegetables in the middle. The plots are schematic.
FF = FI.difference(U([c.buffer(9) for c in cross] + [w.buffer(11) for w in walks] + [main.buffer(20)])); c0 = FI.centroid; gx, gy = 442528, 4110000; GH = rotate(box(gx - 200, gy - 118, gx + 200, gy + 118), nA, origin=(gx, gy)).intersection(FF)
r0 = rotate(FF.difference(GH.buffer(4, join_style=2)), -nA, origin=c0); x0, y0, x1, y1 = r0.bounds; PLOT = []; SO = max(parts(FI), key=lambda z: (z.centroid.x - z.centroid.y))
xs = [x0]; k = 0
while xs[-1] < x1: xs.append(xs[-1] + (150, 190, 130, 170)[k % 4]); k += 1
for a, xa in enumerate(xs[:-1]):
    y = y0 - 60 * (a % 2); b = 0
    while y < y1:
        dy = (170, 130, 200)[(a + b) % 3]
        for g in parts(rotate(box(xa, y, xs[a + 1], y + dy).intersection(r0), nA, origin=c0).buffer(-3.5, join_style=2)):
            if g.area < 1500: continue
            c = g.centroid; k = 'poplar' if c.distance(river) < 150 else 'fruit' if c.distance(HO) < 130 or SO.contains(c) else ('grain', 'veg', 'grain2')[(a * 2 + b) % 3]; PLOT.append((g, k))
        y += dy; b += 1
PLOT += [(g, 'green') for w in (rotate(box(gx - 200, gy - 118, gx - 4, gy + 118), nA, origin=(gx, gy)), rotate(box(gx + 4, gy - 118, gx + 200, gy + 118), nA, origin=(gx, gy))) for g in parts(w.intersection(GH))]
FC = {'grain': '#D9CB86', 'grain2': '#E3D9A6', 'veg': '#A9B665', 'fruit': '#C9CB9A', 'poplar': '#B5BC86', 'green': '#DDE3D6'}; ROW = {'grain': '#C4B369', 'veg': '#7F8F43'}
TREE, GLASS, FUR = [], [], []                                                                              # x, y, kind; greenhouse polygons; furrow lines
def grid(g, sx, sy, off=6):
    z = rotate(g.buffer(-off), -nA, origin=c0); x0, y0, x1, y1 = z.bounds; z = shapely.prepared.prep(z); P = [Point(x, y) for x in np.arange(x0 + 2, x1, sx) for y in np.arange(y0 + 2, y1, sy)]
    return [rotate(p, nA, origin=c0) for p in P if z.contains(p)]
for g, k in PLOT:
    if k in ('fruit', 'poplar'): TREE += [(p.x, p.y, k) for p in (grid(g, 21, 21) if k == 'fruit' else grid(g, 17, 24))]
    if k == 'green':
        z = rotate(g.buffer(-7), -nA, origin=c0); a0, b0, a1, b1 = z.bounds; y = b0
        while y < b1:
            x = a0
            while x < a1:
                q = box(x, y, x + 58, y + 13)
                if z.contains(q): GLASS.append(rotate(q, nA, origin=c0))
                elif z.intersection(q).area > .6 * q.area:
                    w = z.intersection(box(x, y, x + 58, y + 13)); w = box(*w.bounds); GLASS += [rotate(w, nA, origin=c0)] if z.contains(w.buffer(-.5)) and w.bounds[3] - w.bounds[1] > 12 else []
                x += 65
            y += 21
    if k in ROW:
        z = rotate(g.buffer(-5), -nA, origin=c0); a0, b0, a1, b1 = z.bounds
        for y in np.arange(b0 + 4, b1, 9 if k == 'veg' else 13): q = z.intersection(LineString([(a0, y), (a1, y)])); FUR += [(rotate(q, nA, origin=c0), k)] if q.length > 12 else []
for l in walks:                                                                                           # a row of trees on both sides of the green walks, one on each side of the main street
    for d in np.arange(12, l.length, 26): TREE += [(p.x, p.y, 'walk') for o in (9, -9) for p in [l.parallel_offset(abs(o), 'left' if o > 0 else 'right').interpolate(d)] if base.contains(p) and p.distance(U([g for g, _, _ in B if g.distance(p) < 30] or [Point(0, 0)])) > 4]
for d in np.arange(10, main_in.length - 10, 28): TREE += [(p.x, p.y, 'street') for q in ('left', 'right') for p in [main_in.parallel_offset(14, q).interpolate(d)]]
for z in parts(GA): TREE += [(p.x, p.y, 'garden') for j, p in enumerate(grid(z, 34, 31, 12)) if j % 5 not in (1, 3) and min(p.distance(w) for w in walks) > 16]
print('plots', len(PLOT), {k: round(sum(g.area for g, q in PLOT if q == k) / 1e6, 3) for k in FC}, 'greenhouses', len(GLASS), 'm2 of glass', round(sum(g.area for g in GLASS)), 'trees', len(TREE))
# ---- drawing: turn the plan, press it down, lift the buildings
TH = math.radians(13); CT, SN = math.cos(TH), math.sin(TH); CX, CY = base.centroid.x, base.centroid.y; TI = .60
class V:
    def __init__(s, scale, cx, cy, w, h, zx, clip=None): s.k, s.cx, s.cy, s.w, s.h, s.zx, s.o = scale, cx, cy, w, h, zx, []; s.clip = clip
    def p(s, x, y, z=0): X, Y = x - s.cx, y - s.cy; return s.w / 2 + (X * CT - Y * SN) * s.k, s.h / 2 - (X * SN + Y * CT) * TI * s.k - z * s.zx * s.k * .8
    def ring(s, c, z=0): return 'M' + 'L'.join('%.1f %.1f' % s.p(x, y, z) for x, y in [q[:2] for q in c]) + 'Z'
    def flat(s, g, c, st='', w=0, x=''):
        g = g if s.clip is None else g.intersection(s.clip)
        for q in parts(g): s.o.append('<path d="%s" fill="%s" fill-rule="evenodd" %s %s/>' % (s.ring(q.exterior.coords) + ''.join(s.ring(i.coords) for i in q.interiors), c, 'stroke="%s" stroke-width="%s"' % (st, w) if st else '', x))
    def line(s, l, c, w, x=''):
        l = l if s.clip is None else l.intersection(s.clip)
        for q in getattr(l, 'geoms', [l]):
            if q.geom_type == 'LineString' and len(q.coords) > 1: s.o.append('<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round" %s/>' % ('M' + 'L'.join('%.1f %.1f' % s.p(*k[:2]) for k in q.coords), c, w, x))
    def solids(s, L):                                                                                    # L: polygon, [(z0, z1, wall light, wall dark, roof)], edge
        L = [l for l in L if s.clip is None or s.clip.contains(l[0].centroid)]; L.sort(key=lambda l: -((l[0].centroid.x - s.cx) * SN + (l[0].centroid.y - s.cy) * CT))
        for g, lev, ed in L:
            g = shapely.geometry.polygon.orient(g.simplify(.4)); c = [q[:2] for q in g.exterior.coords]
            for z0, z1, wl, wd, rf in lev:
                for a, b in zip(c, c[1:]):
                    nx, ny = b[1] - a[1], a[0] - b[0]; d = nx * SN + ny * CT                              # outward normal; seen when it looks to us
                    if d >= 0: continue
                    side = (nx * CT - ny * SN) > 0; s.o.append('<path d="M%s" fill="%s"/>' % ('L'.join('%.1f %.1f' % q for q in (s.p(*a, z0), s.p(*b, z0), s.p(*b, z1), s.p(*a, z1))) + 'Z', wd if side else wl))
                s.o.append('<path d="%s" fill="%s" %s/>' % (s.ring(c, z1), rf, 'stroke="%s" stroke-width="%s"' % ed if ed else ''))
    def trees(s, n, close):
        z = {'fruit': (4.2, 4), 'poplar': (3.6, 13), 'walk': (4.6, 7), 'street': (4.4, 7), 'garden': (5.2, 7)}; ku = 1 if close else 1.25; D, M = {}, {}
        for x, y, k in sorted(TREE, key=lambda t: -((t[0] - s.cx) * SN + (t[1] - s.cy) * CT)):
            if s.clip is not None and not s.clip.contains(Point(x, y)): continue
            r_, h = z[k]; a, b = s.p(x, y); rr = r_ * s.k * ku; hh = h * s.k * .8 * (1.7 if close else 2.2); ry = rr * (1.9 if k == 'poplar' else .95); q = 'field' if k in ('fruit', 'poplar') else 'town'
            e = lambda cx, cy, rx, ry: 'M%.1f %.1fa%.1f %.1f 0 1 0 %.1f 0a%.1f %.1f 0 1 0 %.1f 0Z' % (cx - rx, cy, rx, ry, 2 * rx, rx, ry, -2 * rx)
            D.setdefault((q, k), []).append((e(a, b - hh * .75, rr, ry), e(a - rr * .28, b - hh * .75 - ry * .25, rr * .55, ry * .55)))
        for (q, k), v in D.items():
            on = n == 5 or (n == 1 and q == 'field'); c = {'fruit': '#7E8B3F', 'poplar': '#5C6B33'}.get(k, '#46531F' if n == 5 else '#5F6E33') if on else '#CDD0B6'
            s.o.append(''.join('<path d="%s" fill="%s"/><path d="%s" fill="%s"/>' % (d, c, l, mix(c, '#FFFFFF', .22)) for d, l in v))
def mix(a, b, t): f = lambda c: [int(c[i:i + 2], 16) for i in (1, 3, 5)]; return '#%02x%02x%02x' % tuple(round(p + (q - p) * t) for p, q in zip(f(a), f(b)))
def sol(c, z1, z0=0): return (z0, z1, mix(c, '#29100C', .13), mix(c, '#29100C', .27), c)
RED, INK, CRE, OLV, FLD, BLU, GLD = '#992B2A', '#29100C', '#F4F1EA', '#6E7A3C', '#CFC98F', '#4F6E80', '#C99A3F'
PAL = '#FAF8F3'; F_ = 3.3; STEP = {2: '#F0DCD2', 3: '#DDB0A2', 4: '#BE6A60', 5: '#992B2A'}
def scene(v, n, close):
    e = .7 if close else .35; ew = ('#9A9184' if close else '#A79E91', e)
    c = v.clip; q = 1 if close else 0
    for g in town:
        if c is None or c.intersects(g): v.flat(g, '#E9E5DC')
    v.flat(park, '#DDE0C6' if n != 5 else '#8E9A56'); v.flat(base, '#F6F3EC', '#29100C' if not close else '', 1.5)
    v.flat(FI, {1: '#EFEBD3', 5: '#E6E2C4'}.get(n, '#F1EFE1'))
    for g, k in PLOT: v.flat(g, FC[k] if n == 1 else mix(FC[k], '#EFEDE0', .45 if n == 5 else .8))
    if n == 1 or close:
        for l, k in FUR: v.line(l, ROW[k] if n == 1 else mix(ROW[k], '#EFEDE0', .75), .9 if close else .45)
    v.flat(GA, {5: '#7C8A45', 1: '#D9DBC0'}.get(n, '#E3E4D2'))
    if n == 6: v.flat(OL, '#F0DDB0')
    v.line(river, '#7FA9BD', 9 if close else 4.5)
    for s in cross: v.line(s.intersection(base), '#DDD6C9' if n != 4 else GLD, 7 if close else (3 if n != 4 else 3.4))
    for s in walks: v.line(s.intersection(base), {5: '#3F4A1D'}.get(n, '#D3D5BD'), (3.4 if close else 1.7), 'stroke-dasharray="%s"' % ('9 7' if close else '4.5 3.5'))
    v.line(main_in, RED if n in (2, 3) else '#D9BDB5' if n != 4 else GLD, 15 if close else 6)
    if n == 4: v.flat(ALLEY, '#EFD596')
    if close: v.o.append('<g>'); 
    L = []
    if close or 1:
        for g, k, f in zip(town, near, tfl):
            if (close and (c is None or c.intersects(g))) or (n == 2 and k): L.append((max(parts(g), key=lambda z: z.area) if parts(g) else g, [sol('#E9E5DC' if n != 2 else '#ECE3D8', F_ * (f if f == f else 1))], None))
    for g, f, k in B + old:
        h = F_ * f; col = PAL
        if n == 1: col = '#8FA9B7'
        if n == 2: col = STEP[f] if k != 'old' else '#F0DCD2'
        if n == 6: col = RED if k == 'old' else '#F6EBD2' if k == 'infill' else PAL
        lev = [sol(col, h)]
        if n == 3 and k in ('office', 'homes_shop', 'student'):
            cc = {'office': '#7C9AAD', 'homes_shop': '#E7C6B9', 'student': '#E7C6B9'}[k]; g0 = 4.8 if close else 7; lev = [sol(RED, g0), sol(cc, h, g0)]
        L.append((g, lev, ew))
    gc = '#F1F8FA' if n == 1 else '#EEF1EE'
    for g in GLASS: L.append((g, [sol(gc, 4.5 if close else 9)], ('#6F93A3' if n == 1 else '#B9BDB6', .8 if close else .4)))
    v.solids(L); v.trees(n, close)
    if close: v.o.append('</g>')
ALLEY = U([OF, LA, UN, HO, ST, OL]).buffer(-3).difference(U([main.buffer(16)] + [c.buffer(6) for c in cross]))
TXT = {
 'en': ('Building principles', 'Alternative 1 · one main street, fields beside it', [
  ('Build beside the towns,<br>keep the fields open', '<nobr>1.54 km²</nobr> of different fields, 41% of the base. The greenhouses stand together in the middle.'),
  ('High on the main street,<br>low beside the towns', '5 floors on the main street, 2 to 3 beside the old houses.'),
  ('Shops below,<br>work and homes above', 'The ground floor is open to the street: shops and cafés.'),
  ('Short buildings,<br>a way through between them', 'No new building is longer than <nobr>62 m</nobr>, so you can always walk across.'),
  ('Green between<br>the buildings', 'Gardens and walks take <nobr>0.63 km²</nobr> and lead to the fields.'),
  ('Keep the old base,<br>build around it', 'The 31 old buildings stay and open to the public.')],
  ['2 floors', '3', '4', '5'], 'Heights in the wide drawings ×3. New buildings are schematic.'),
 'he': ('עקרונות בינוי', 'חלופה 1 · רחוב ראשי אחד ולידו השדות', [
  ('בונים ליד העיירות,<br>השדות נשארים פתוחים', '<bdi>1.54</bdi> קמ״ר של שדות מסוגים שונים, <bdi>41%</bdi> מהבסיס. החממות מרוכזות באמצע.'),
  ('גבוה ברחוב הראשי,<br>נמוך ליד העיירות', '5 קומות ברחוב הראשי, 2 עד 3 ליד הבתים הקיימים.'),
  ('מסחר למטה,<br>עבודה ומגורים למעלה', 'קומת הקרקע פתוחה לרחוב: חנויות ובתי קפה.'),
  ('בניינים קצרים<br>ומעבר ביניהם', 'אין בניין חדש ארוך מ־<bdi>62</bdi> מ׳, ותמיד אפשר לחצות ברגל.'),
  ('ירוק בין<br>הבניינים', 'גנים ושבילים על <bdi>0.63</bdi> קמ״ר, והם מובילים אל השדות.'),
  ('שומרים על הבסיס הישן<br>ובונים סביבו', '31 המבנים הישנים נשארים ונפתחים לציבור.')],
  ['2 קומות', '3', '4', '5'], 'הגבהים בציור הרחב ×3. הבניינים החדשים סכמטיים.')}[LANG]
hc = lambda gs: U(gs).centroid; hx, hy = hc(hang).x, hc(hang).y; mp = lambda t: main_in.interpolate(t, normalized=True)
CL = {1: (442640, 4109880, 470), 2: (mp(.05).x + 40, mp(.05).y - 40, 520), 3: (mp(.33).x, mp(.33).y - 30, 230), 4: (mp(.45).x + 60, mp(.45).y, 330), 5: (mp(.5).x + 160, mp(.5).y + 30, 560), 6: (hx, hy, 480)}
CW, OH, DW, DH = 1040, 600, 560, 310; cells = ''
for n in range(1, 7):
    b = base.bounds; v = V(1, CX, CY, 0, 0, 3); q_ = [v.p(*c[:2]) for c in base.exterior.coords]; ax, bx_, ay, by_ = [f(q[i] for q in q_) for i in (0, 1) for f in (min, max)]; sc = min((CW - 24) / (bx_ - ax), (OH - 60) / (by_ - ay)); v.k = sc; v.w = CW - (ax + bx_) * sc; v.h = OH + 34 - (ay + by_) * sc; scene(v, n, False)
    x, y, r = CL[n]; k = DW / r / .98; d = V(k, x, y, DW, DH, 1.7, Point(x, y).buffer(r * .98)); scene(d, n, True)
    if n == 1: key = '<div class="k f">%s</div>' % ''.join('<em><i style="background:%s"></i><span>%s</span></em>' % (c, t) for c, t in zip(('#D9CB86', '#A9B665', '#7E8B3F', '#5C6B33', '#F1F8FA; box-shadow:inset 0 0 0 3px #6F93A3'), (('Grain', 'Vegetables', 'Fruit trees', 'Poplars', 'Greenhouses') if not HE else ('דגנים', 'ירקות', 'עצי פרי', 'צפצפות', 'חממות'))))
    else: key = '' if n != 2 else '<div class="k">%s</div>' % ''.join('<i style="background:%s"></i><span>%s</span>' % (STEP[f], t) for f, t in zip((2, 3, 4, 5), TXT[3]))
    cells += '<section><header><b>%d</b><h2>%s</h2></header><svg class="w" viewBox="0 0 %d %d">%s</svg><div class="r"><svg class="d" viewBox="0 0 %d %d">%s</svg><div class="t"><p>%s</p>%s</div></div></section>' % (n, TXT[2][n - 1][0], CW, OH, ''.join(v.o), DW, DH, ''.join(d.o), TXT[2][n - 1][1], key)
def face(fam, d, w, pat):
    f = sorted(glob.glob(os.path.join(d, pat)))
    return '@font-face{font-family:"%s";font-weight:%d;src:url(data:font/%s;base64,%s)}' % (fam, w, f[0].rsplit('.', 1)[1], base64.b64encode(open(f[0], 'rb').read()).decode()) if f else print('no font', pat) or ''
FD, HD = os.environ['FONT_DIR'], os.environ.get('HE_FONT', ''); css = ''.join(face('P', FD, w, 'IBMPlexSans-%s.ttf' % n) for w, n in ((400, 'Regular'), (600, 'SemiBold'))) + (''.join(face('H', HD, w, '*ebrew*%s.*' % n) for w, n in ((400, 'Regular'), (600, 'SemiBold'))) if HE else '')
css += '''*{box-sizing:border-box;margin:0}body{width:3364px;height:2376px;background:#fff;color:#29100C;font-family:%s;padding:84px 88px 60px;display:flex;flex-direction:column}
.top{display:flex;justify-content:space-between;align-items:baseline;border-bottom:3px solid #29100C;padding-bottom:22px}h1{font-size:76px;font-weight:600}.top span{font-size:34px}
main{flex:1;display:grid;grid-template-columns:repeat(3,1fr);grid-template-rows:1fr 1fr;gap:34px 34px;padding-top:32px}section{display:flex;flex-direction:column;min-width:0}
header{display:flex;gap:22px;align-items:flex-start;height:104px}header b{font-size:78px;line-height:.98;color:#992B2A;font-weight:600;min-width:52px}h2{font-size:41px;line-height:1.2;font-weight:600}
svg{display:block}.w{width:100%%;height:auto;margin-top:-2px}.r{display:flex;gap:26px;align-items:flex-end;margin-top:0}.d{width:520px;height:288px;border:2px solid #29100C;flex:none;background:#fff}.t{flex:1;align-self:flex-start;padding-top:2px}.t p{font-size:31px;line-height:1.36}
.k{display:flex;align-items:center;gap:9px;font-size:26px;margin-top:24px;white-space:nowrap}.k i{width:34px;height:34px;display:block}.k span{margin-inline-end:9px}.f{flex-wrap:wrap;gap:8px 12px;margin-top:16px}.f em{font-style:normal;display:flex;align-items:center;gap:9px}footer{font-size:22px;color:#6b6258;padding-top:12px}''' % ("H,P,sans-serif" if HE else "P,sans-serif")
open(sys.argv[4], 'w').write('<!doctype html><html lang="%s" dir="%s"><meta charset="utf-8"><style>%s</style><body><svg width="0" height="0" style="position:absolute"><filter id="sh" x="-5%%" y="-5%%" width="110%%" height="110%%"><feDropShadow dx="0" dy="0" stdDeviation="0"/></filter></svg><div class="top"><h1>%s</h1><span>%s</span></div><main>%s</main><!-- %s --></body></html>' % (LANG, 'rtl' if HE else 'ltr', css, TXT[0], TXT[1], cells, TXT[4]))
