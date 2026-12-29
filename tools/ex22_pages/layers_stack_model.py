"""A plan for the base taken apart into five layers, one above the other: the sheet of layers_stack.py, drawn from a Rhino model (read by
model_from_rhino.py) instead of the model of alternative 1 (owner, 30 Dec 2026, for the team's alternative and its land-use map).
From the top: the buildings by use (every run of floors a block), water, green and on foot, streets and train, and the whole plan as a
white model on the town around it with the 2040 houses of Churriana. Ground, buildings and trees are the model's own; the pale town around
it is that of TOWN_JSON. Colours and words are those of the land-use map of that alternative.
Read from that map, because the model does not hold them (the map lies on the model with x = 1.802 px - 1627.5, y = 1231.5 - 1.802 px):
  the three stops of the main street (STOPS_Y, the white discs, to about 2 m), the use of each of the 31 old buildings (OLD_USE, the
  colour at its place), the words Theatre and Market, and the bridge of today. The model holds the light rail of the north edge only; the
  one along the east edge, down to the bridge, is line 3 of train_route.json: it lies on the black line of the map (211 of 215 points).
The lanes that the model calls "Lanes for people and bikes" are white on the map ("Small streets"); here they follow the model.
Homes whose ground floor is a shop in the model have the striped roof of "Shops below, homes above".
Lines (main street, light rail) are the middle of the model's surfaces; streets, lanes and canals are drawn a little wider than they are.
Areas: the model's blocks do not include their streets, so every piece of ground is counted with the nearest use (2 m grid), as on the sheets
of alternative 1 where the areas run on under the streets. The surface of the main street is counted with the blocks along it, not with the
strips of green right beside it: in the zone shapes of alternatives 1 to 4 only 12 to 15 % of the main street lies in the park; the plain
nearest use would give the park 62 % of it. Printed at the end for futures_chart.py, with the blocks alone beside them.
No water levels and no flow arrows: they are not known for this plan. Tree tops are drawn larger than in the model.
Usage: FONT_DIR=.. MODEL=model.json [NAME='Our alternative'] layers_stack_model.py TOWN_JSON GEO_PKL OUT_HTML      594 x 841 mm, upright"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); exec(open(here + '/layers_stack.py').read().split('# ---- the uses, in the colours of the land-use map')[0])   # the view, the helpers, the town around the base
import numpy as np, shapely
from shapely.geometry import MultiLineString
from shapely.strtree import STRtree
M = json.load(open(os.environ['MODEL'])); NAME = os.environ.get('NAME', 'Our alternative'); STOPS_Y = (774, 81, -612); GR = {k: U([P(q) for q in v]) for k, v in M['ground'].items()}
OLD_USE = {'school': [(962, 765), (1060, 377), (1023, 254), (1056, 646), (1102, 607), (893, 192), (898, 215), (923, 251), (891, 248), (894, 259), (920, 241)],     # the middle of the corners of each old building
           'public': [(810, 594), (846, 785), (1018, 515), (1109, 645), (1016, 570), (1023, 607), (1036, 784), (1092, 536), (1067, 439), (1070, 454), (1063, 425)],
           'work': [(904, 478), (997, 463), (957, 524), (882, 545), (961, 582), (969, 619), (758, 475), (846, 545), (910, 505)]}
ZON = ('Fields', 'Gardens and green walks', 'Homes, land', 'Shops and homes, land', 'Offices, land', 'Public, land', 'Old base, land', 'Farming school, land')
base = GR['Base']; near_ = base.buffer(170); riv, rp = GR['River'], GR['River park']; rv = riv.intersection(near_); blk = U([GR[k] for k in ZON]); edge_in = blk.boundary.difference(base.boundary.buffer(3)); thin = MultiLineString([])
def middle(g, axis, step=20):                                                 # the middle line of a street surface: the middles of cuts across it
    x0, y0, x1, y1 = g.bounds; out = []
    for t in (np.arange(y1 - 1, y0, -step) if axis == 'y' else np.arange(x0 + 1, x1, step)):
        parts = segs(g.intersection(LineString([(x0 - 9, t), (x1 + 9, t)] if axis == 'y' else [(t, y0 - 9), (t, y1 + 9)])))
        if parts: l = max(parts, key=lambda l: l.length); out.append((l.centroid.x, l.centroid.y, l.length))
    return LineString([q[:2] for q in out]).simplify(.2), out
ms, cuts = middle(GR['Main street'].buffer(1.5), 'y'); tl = middle(GR['Train'], 'x', 40)[0]; trn = longest(tl.intersection(near_)); trm = mv(G['TRAIN'][2]).intersection(near_); tre = longest(mv(G['TRAIN'][2]).intersection(base.buffer(70)).intersection(box(0, -3000, 990, 3000)))
def at_y(l, y): c = l.intersection(LineString([(l.bounds[0] - 50, y), (l.bounds[2] + 50, y)])); p = c if c.geom_type == 'Point' else list(c.geoms)[0]; return (p.x, p.y)
STP = [at_y(ms, y) for y in STOPS_Y]; mi = longest(ms.intersection(base)); d0, d1 = sorted(ms.project(Point(c)) for c in (mi.coords[0], mi.coords[-1])); brg = longest(ms.intersection(riv.buffer(4))).centroid
k_ = [(a, b) for a, b in zip(cuts, cuts[1:]) if 0 < a[1] < 900]; wid = float(np.median([a[2] * abs(a[1] - b[1]) / math.dist(a[:2], b[:2]) for a, b in k_])) - 3     # the cut across, turned square to the street, without the 1.5 m added on each side
# ---- every piece of ground counted with the nearest use
def shares(step=2):
    x0, y0, x1, y1 = base.bounds; xs, ys = np.meshgrid(np.arange(x0 + step / 2, x1, step), np.arange(y0 + step / 2, y1, step)); pts = shapely.points(xs.ravel(), ys.ravel()); pts = pts[shapely.contains(base, pts)]
    gs = [(p, k) for k in ZON for p in polys(GR[k])]; near = lambda gs, pts: np.array([k for p, k in gs])[STRtree([p for p, k in gs]).nearest(pts)]; own = near(gs, pts)
    side = lambda p: min(math.dist(*c) for c in zip(p.minimum_rotated_rectangle.exterior.coords[:2], p.minimum_rotated_rectangle.exterior.coords[1:3])); on = shapely.contains(GR['Main street'], pts)
    own[on] = near([(p, k) for p, k in gs if not (k == 'Gardens and green walks' and p.distance(GR['Main street']) < 1 and side(p) < 16)], pts[on])      # the green strips beside the main street are 13 m wide
    hm = np.isin(own, ('Homes, land', 'Shops and homes, land')); d = np.min([shapely.distance(pts, Point(s)) for s in STP], axis=0)
    return {k: float((own == k).sum()) * step * step for k in ZON}, 100 * float((hm & (d <= 400)).sum()) / float(hm.sum())
gross, h400 = shares()
# ---- the uses, in the colours of the land-use map: words, roof, wall, line, stripes on the roof (colour, width, gap in metres)
PINK, BRICK, BLUEM, ORAM, ORAP, YELS, PARKC, LAWNC, FIELDC, WATC, NAVY_, GREENW, SQC_, PLZ, LANEC, FLANE = '#F1D3CC', '#B65E58', '#A9C0D8', '#D98C5F', '#E7885B', '#EBC85D', '#B9C07D', '#DDE5BC', '#EDEDD6', '#8DB2D2', '#1B3557', '#548249', '#F6D9C4', '#FBEDE3', '#A5C095', '#CFC393'
KIND = {'home': ('Homes', PINK, '#DDB9B1', '#8E5E55', None), 'homeshop': ('Shops below, homes above', BRICK, '#DDB9B1', '#5E2622', ('#F3D6CF', 4.2, 5.8)), 'shop': ('Shops', BRICK, '#A3504A', '#5E2622', None),
        'office': ('Offices and public services', ORAM, '#8FA9C3', '#34495E', (BLUEM, 9.5, 13)), 'public': ('Market, theatre, sport, library', ORAP, '#C96F45', '#6B3A22', None), 'school': ('Schools', YELS, '#CDA83F', '#7A5A12', None),
        'work': ('Offices, workshops', BLUEM, '#8FA9C3', '#34495E', None)}
BL = [(Polygon(r(b['p'])).buffer(0), b) for b in M['buildings']]; shops = U([g for g, b in BL if b['k'] == 'shop']); mean = lambda g: tuple(sum(c[i] for c in g.exterior.coords[:-1]) / (len(g.exterior.coords) - 1) for i in (0, 1))
for g, b in BL:
    if b['k'] == 'home' and b['z'][0] > 0 and g.intersection(shops).area > .5 * g.area: b['k'] = 'homeshop'
    if b['k'] == 'old': m_ = mean(max(polys(g), key=lambda p: p.area)); b['k'] = min(((math.dist(m_, q), k) for k, v in OLD_USE.items() for q in v))[1]; assert min(math.dist(m_, q) for v in OLD_USE.values() for q in v) < 3, b['n']
def blocks(white=False, lw=.6):
    for g, b in BL:
        if not white and b['n'].startswith('cafe'): continue                  # the small house of the park is no market or theatre: only on the whole plan
        z = b['z']; w_, roof, wall, line, stripe = KIND[b['k']]; fl = z[1:-1] if b['k'] in ('office', 'public', 'school') else ()
        if white: prism(g, z[0], z[-1], WH, floors=fl, lw=lw * .9)
        else: prism(g, z[0], z[-1], (roof, wall, line), floors=fl, lw=lw, cap=(lambda p, zz, s=stripe, ln=line: Fz(bands(p, s[1], s[2]), s[0], zz) + '<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linejoin="round"/>' % (pth(ring(p), zz), ln, lw)) if stripe else None)
wide = lambda g, d: g.buffer(d, join_style=2)
def on(k, pt):                                                                # the block of use k nearest to a place: a point on its roof and its height
    g, b = min(((g, b) for g, b in BL if b['k'] == k), key=lambda t: t[0].distance(Point(pt))); return g.representative_point().coords[0], b['z'][-1]
def clean(s, X, Y, an, size=30):                                             # white under a word beside the drawing, so that the upright lines pass behind it
    w = _fw(s, size); x = X if an == 'start' else X - w if an == 'end' else X - w / 2; NOTES.insert(0, '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#fff"/>' % (x - 7, Y - size * .82, w + 14, size * 1.12))
from PIL import ImageFont
_ft = ImageFont.truetype(os.environ['FONT_DIR'] + '/IBMPlexSans-Regular.ttf', 200); _fw = lambda s, size: _ft.getlength(s) * size / 200
def note_(s, pt, dx, dy, c=INK, an='start', **k): X, Y = S(*pt, k.get('z', 0)); note(s, pt, dx, dy, c, an, **k); clean(s, X + dx, Y + dy, an, k.get('size', 30))
# ==== 0  the buildings by use, standing in the air
level(0); blocks(); up()
for s, k, pt, dx, dy, an in (('Theatre', 'public', (650, 925), -60, -96, 'end'), ('Market', 'public', (640, 600), 20, -178, 'start'), ('The old base stays', 'school', (962, 765), 150, -96, 'start'), ('Farming school', 'school', (930, -420), 110, 44, 'start')):
    p, z = on(k, pt); note(s, p, dx, dy, INK if 'old' in s else KIND[k][3], an, z=z)
# ==== 1  water
level(1); o.append(faint(RED)); o.append(F(rv, '#CFE1EC') + L(rv.boundary, '#5F92B5', 1.3)); wat = GR['Water channels and pool']; pool = max(polys(wat), key=lambda p: p.area / p.length); canals = wat.difference(pool.buffer(1))
o.append(F(wide(canals, 1.7), NAVY_) + F(pool, WATC) + L(pool.boundary, NAVY_, 2.2) + F(wide(GR['Water in the squares'], 2), WATC) + L(wide(GR['Water in the squares'], 2).boundary, NAVY_, 1.2))
cpt = [c for p in polys(canals) for c in p.exterior.coords]; cw, cs_ = min(cpt, key=lambda c: RX * c[0] + RY * c[1]), min(cpt, key=lambda c: dep(*c[:2])); fc = max(polys(GR['Fields']), key=lambda p: p.area).centroid
rvp = nearest_points(rv, Point(-900, -200))[0].coords[0]; note('Río Dílar', rvp, 10, 62, '#3F7396', 'middle'); note('Water pool', pool.centroid.coords[0], 163, -45, NAVY_); note('Water canals for the fields', nearest_points(canals, Point(-520, -40))[0].coords[0], -50, -120, NAVY_, 'end')
note('Water in the squares', max(polys(GR['Water in the squares']), key=lambda p: p.centroid.y).centroid.coords[0], -104, -112, NAVY_, 'end')
# ==== 2  green and on foot
level(2); o.append(F(rp, PARKC)); rpi = rp.difference(rv.buffer(14)).buffer(-7); x0, y0, x1, y1 = rpi.bounds; rpp = prep(rpi)
o.append(''.join('<circle cx="%.1f" cy="%.1f" r="2.6" fill="#97A25F"/>' % S(p.x, p.y) for i in range(int((x1 - x0) / 34) + 1) for j in range(int((y1 - y0) / 34) + 1) for p in [Point(x0 + 34 * i + (j % 2) * 17 + random.uniform(-5, 5), y0 + 34 * j + random.uniform(-5, 5))] if rpp.contains(p)))
o.append(F(GR['Fields'], FIELDC) + F(GR['Field lanes'], FLANE) + F(GR['Test fields'], '#D3CF7E') + L(GR['Test fields'].boundary, '#8A8437', .9) + F(GR['Lawns'], LAWNC) + F(GR['Gardens and green walks'], PARKC) + F(U([GR['Paths'], GR['Park, ways for people']]), '#F7F3E6')); o.append(faint('#7D8B45', .35))
o.append(L(U([GR['Gardens and green walks'], rp]).boundary, '#6F7B3C', 1.2)); o.append(F(GR['Plazas'], PLZ) + L(GR['Plazas'].boundary, '#D9B49C', .8) + F(GR['Squares'], SQC_) + L(U(polys(GR['Squares'])).buffer(2).buffer(-2).boundary, '#B98A6B', 1.4))
o.append(F(GR['Lanes for people and bikes'], LANEC) + F(wide(GR['Green walk'], 1.3), GREENW)); bigsq = max(polys(GR['Squares']), key=lambda p: p.area); o.append(star(*S(*bigsq.centroid.coords[0]), 21, RED, 5.5)); park = GR['Park, middle square'].centroid.coords[0]
note('Fields', fc.coords[0], 84, 10, '#6B6E22', 'middle', lead=False); note('River park', nearest_points(rp, Point(-560, -330))[0].coords[0], -10, 74, '#56602A', 'middle'); note('Park', park, -40, -92, '#56602A', 'end')
note('Square at the north stop', bigsq.centroid.coords[0], -98, -138, RED, 'end'); note('Test fields', max(polys(GR['Test fields']), key=lambda p: p.centroid.x).centroid.coords[0], 142, 30, '#6B6E22')
# ==== 3  streets and train
level(3); o.append(faint('#C98A4A', .4)); sm = wide(U([GR['New streets'], GR['Old base, streets']]), 2.2); o.append(F(sm, YEL) + L(sm.boundary, '#9C7A1E', 1.0))
o += [L(l, '#fff', 8) + L(l, NAVY_, 5, dash(.1, 11) + ' stroke-linecap="round"') for l in (trn, tre)]; cx = wide(GR['Cross streets'], 3.4); o.append(F(cx, ORA) + L(cx.boundary, '#9A5220', 1.2))
ms_ = substring(ms, d0, ms.project(brg) + 45); o.append(arrow(ms_, wid + 5, RED, 2.6)); o.append(L(substring(ms_, 110, ms_.length - 110), '#FFFFFF', 4.2, dash(.1, 13) + ' stroke-linecap="round"'))
o += [L(Point(p).buffer(300, 48).boundary, INK, 2, dash(10, 7)) for p in STP]; o += [stop(p) for p in STP]
def crossings(ks): return [p.centroid for p in polys(U([GR[k] for k in ks]).intersection(GR['Train'].buffer(1.5)).buffer(5)) if near_.contains(p.centroid)]
xs_, xw_ = crossings(('New streets', 'Cross streets')), crossings(('Green walk', 'Lanes for people and bikes')); xw_ = [c for c in xw_ if min(c.distance(q) for q in xs_) > 30]
for c in xs_ + xw_:                                                           # where a street or a walk crosses the light rail: three short strokes across it, as on the map
    d = tl.project(c); a, b = tl.interpolate(d - 8), tl.interpolate(d + 8); n = math.dist((a.x, a.y), (b.x, b.y)); ux, uy = (b.x - a.x) / n, (b.y - a.y) / n; q = tl.interpolate(d)
    o += [L(LineString([(q.x + ux * e - uy * 17, q.y + uy * e + ux * 17), (q.x + ux * e + uy * 17, q.y + uy * e - ux * 17)]), RED, 3.4) for e in (-10, 0, 10)]
east = lambda g: max(g.exterior.coords, key=lambda c: RX * c[0] + RY * c[1])[:2]; long_ = max(polys(GR['Cross streets']), key=lambda p: p.area)
note('Main street with rail', ms_.interpolate(90).coords[0], -66, -46, RED, 'end'); note('Light rail along the edge', trn.interpolate(.5, True).coords[0], -98, -122, NAVY_); note_('Cross street', east(long_), 34, 4, '#9A5220')
note_('300 m around a stop', (STP[0][0] - 300 * RY * .6 + 300 * RX * .8, STP[0][1] + 300 * RX * .6 + 300 * RY * .8), 44, -86, INK); note_('The bridge of today, used by the train', brg.coords[0], -84, 26, RED, 'end')
for s, p, dx, dy, an in (('North stop', STP[0], 24, -12, 'start'), ('Centre stop', STP[1], 24, -12, 'start'), ('River stop', STP[2], -26, 36, 'end')): note(s, p, dx, dy, NAVY_, an, size=26, lead=False)
# ==== 4  the whole plan, on the town around it
level(4); far = base.buffer(590); fd_ = lambda g: min(1, max(0, (base.distance(g) - 110) / 480)); rings_ = [base.buffer(b) for b in (120, 240, 360, 480, 590)]
for i, b in enumerate(rings_): o.append(F(rd.intersection(b.difference(rings_[i - 1] if i else base)), mix('#E9E0D4', i / 5.4, '#FFFFFF')))
tw2 = sorted([(Polygon(q[1][0] if isinstance(q[1][0][0], list) else r(q[1][0])).buffer(0), q[0], i >= len(D['town']) - 159) for i, q in enumerate(D['town'])], key=lambda t: -dep(t[0].centroid.x, t[0].centroid.y)); n40 = 0
for g, f, new in tw2:                                                          # today's buildings fade with the distance; the 2040 houses of Churriana (the last 159 of the list) do not
    if not far.intersects(g) or base.buffer(-5).intersects(g) or g.area < 25: continue
    t = 0 if new else fd_(g) * .92; n40 += new
    for p in polys(g): o.append('<path d="%s" fill="%s"/><path d="%s" fill="%s"/>' % (pth([p.exterior.coords]), mix('#CFC3B4', t, '#FFFFFF'), pth([p.exterior.coords], f * 3.3), mix('#F3EDE4', t, '#FFFFFF')))
print('2040 houses drawn: %d of 159' % n40)
o.append(F(rp, '#CBDAA2') + F(riv.intersection(base.buffer(330)), '#9CC4DC') + F(U([GR['Train'].intersection(near_), trm.buffer(3.5, cap_style=2)]), '#BDB1A7')); o.append(F(base, '#F6F1E7'))
for k, c in (('Fields', '#E9E8BE'), ('Field lanes', '#F3ECD3'), ('Water channels and pool', '#5E9DBE'), ('Test fields', '#DDE3AE'), ('Gardens and green walks', '#B7CC8A'), ('Lawns', '#C8D8A2'), ('Paths', '#F3EAD8'), ('Green walk', '#F1E4C4'),
             ('Lanes for people and bikes', '#EFE6D2'), ('Pavements', '#EFE7DC'), ('Old base, streets', '#D6CEC6'), ('New streets', '#D6CEC6'), ('Cross streets', '#CFC8C1'), ('Parking and loading', '#CFC8C1'), ('Plazas', '#EBD9CC'), ('Squares', '#F0CDB5'),
             ('Square lawns', '#C8D8A2'), ('Water in the squares', '#5E9DBE'), ('Park, ways for people', '#F3EAD8'), ('Park, middle square', '#EBD9CC'), ('Park, play areas', '#E8BA60'), ('Park, water play', '#5E9DBE'), ('Park, sport field', '#BE6E54'),
             ('Main street', '#EFE7DC'), ('Main street, cars', '#CFC8C1'), ('Main street, grass', '#A9BE78'), ('Main street, rails', '#5B4A42')): o.append(F(GR[k].intersection(near_) if k.startswith('Main street') else GR[k], c))
o.append(L(base.boundary, '#6E1A1C', 2.2)); o.append(shadow([(g, b['z'][-1]) for g, b in BL if b['k'] != 'shop'], base, op=.17)); blocks(True, .55); nearp = prep(near_); nt = 0
for x, y, rad in M['trees']:
    if not nearp.contains(Point(x, y)): continue
    X, Y = S(x, y, 5); rr = max(1.9, rad * SCL * 1.5); nt += 1; st.append((dep(x, y), '<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s"/>' % (X, Y, rr, rr * .92, random.choice(('#6F9A45', '#82AB55', '#5F8A3C', '#94B866')))))
up()
# ==== the same points on every layer, tied by upright lines
def tie(pt, a, b, c, za=0, w=1.5):
    level(a); p = S(*pt, za); level(b); q = S(*pt); s = '<path d="M%.1f %.1fV%.1f" stroke="%s" stroke-width="%s" opacity=".85"/>' % (*p, q[1], c, w)
    for i in range(a, b + 1): level(i); X, Y = S(*pt, za if i == a else 0); s += '<circle cx="%.1f" cy="%.1f" r="4" fill="#fff" stroke="%s" stroke-width="1.5"/>' % (X, Y, c)
    return s
vx = [(a, b) for g, b in BL for p in polys(g) for a in p.exterior.coords[:-1]]; ext = lambda f: max(vx, key=lambda t: f(*t[0][:2]))
for a, b in (ext(lambda x, y: -(RX * x + RY * y)), ext(lambda x, y: RX * x + RY * y), ext(lambda x, y: dep(x, y)), ext(lambda x, y: -dep(x, y))): o.append(tie(a[:2], 0, 4, '#C46A5E', b['z'][-1]))
for p in STP: o.append(tie(p, 0, 4, RED))
for p in (pool.centroid.coords[0], cw, cs_): o.append(tie(p[:2], 1, 4, '#5F92B5'))
o += NOTES
# ==== words: every number is measured here on the model
fa = lambda ks: sum(g.area * (len(b['z']) - 1) for g, b in BL if b['k'] in ks); tot = fa(KIND); sw = lambda k: (('stripe', KIND[k][1], KIND[k][4][0], KIND[k][3]) if KIND[k][4] else KIND[k][1], KIND[k][0])
print('counted with the nearest use, km2:', {k: round(v / 1e6, 4) for k, v in gross.items()}, '| blocks alone:', {k: round(GR[k].area / 1e6, 4) for k in ZON})
print('for futures_chart.py: fields %.4f, park %.4f, work %.4f, homes %.4f, homes ground within 400 m of a stop %.2f %%' % (gross['Fields'] / 1e6, gross['Gardens and green walks'] / 1e6, gross['Offices, land'] / 1e6, (gross['Homes, land'] + gross['Shops and homes, land']) / 1e6, h400))
print('main street: %.0f m inside the base, %.1f m wide; stops %s; river park %.0f m2, of it inside the base %.0f; pool %.0f m2; the light rail is crossed by %d streets and %d walks; blocks %d, trees drawn %d of %d' % (mi.length, wid, [tuple(round(v) for v in p) for p in STP], rp.area, rp.intersection(base).area, pool.area, len(xs_), len(xw_), len(BL), nt, len(M['trees'])))
print('floor area %.0f m2 (old buildings as one floor): homes %.1f%%, shops %.1f%%, offices %.1f%%, public %.1f%%, schools %.1f%%, workshops %.1f%%; highest %.1f m; homes over a shop: %d blocks' % (tot, *[100 * fa(k) / tot for k in (('home', 'homeshop'), ('shop',), ('office',), ('public',), ('school',), ('work',))], max(b['z'][-1] for g, b in BL), sum(b['k'] == 'homeshop' for g, b in BL)))
o.append(T(150, 205, NAME + ' in five layers', 104, INK, 600, 'start')); o.append(T(152, 276, 'The plan for the air base of Armilla, taken apart.', 44, GREY, 400, 'start'))
head(0, 'Buildings by use', [sw(k) for k in ('home', 'homeshop', 'office', 'public', 'school', 'work')], -170)
head(1, 'Water', [(('line', NAVY_), 'Water canals for the fields'), (WATC, 'Water pool, {:,.0f} m²'.format(round(pool.area, -2))), (WATC, 'Water in the squares')])
head(2, 'Green and on foot', [(FIELDC, 'Fields, %s' % km2(gross['Fields'])), (('line', FLANE), 'Field lanes'), (PARKC, 'Park and gardens, %s' % km2(gross['Gardens and green walks'])), (PARKC, 'River park, outside the base, %s' % km2(rp.difference(base).area)), (LAWNC, 'Lawns between the buildings'),
                                (('line', GREENW), 'Bikes and walking, no cars'), (('line', LANEC), 'Lanes for people and bikes'), (PLZ, 'Small squares between the buildings'), (('star', RED), 'The square at the north stop')], -250)
head(3, 'Streets and train', [(('line', RED), 'Main street with rail, %s,' % km(mi.length)), (None, '%.0f m wide' % wid), (('line', ORA), 'Cross streets'), (('line', YEL), 'Small streets'), (('ring', NAVY_), '%d stops, 300 m around each' % len(STP)),
                                (('dot', NAVY_), 'Light rail along the edge'), (('bars', RED), 'Crossed by %d streets and %d green walks' % (len(xs_), len(xw_)))], -235)
head(4, 'The whole plan', [(None, 'The air base of Armilla, %s,' % km2(base.area)), (None, 'on the town around it.')], -360)
nx, ny, kk = 250, 4070, 300; level(4); n_ = (nx + SCL * RY * kk, ny - SCL * KY * RX * kk); dd = math.dist((nx, ny), n_); ux, uy = (n_[0] - nx) / dd, (n_[1] - ny) / dd        # north, lying on the ground
o.append('<path d="M%.1f %.1fL%.1f %.1f" stroke="%s" stroke-width="3"/>' % (nx, ny, *n_, INK) + pf([n_, (n_[0] - ux * 30 - uy * 11, n_[1] - uy * 30 + ux * 11), (n_[0] - ux * 30 + uy * 11, n_[1] - uy * 30 - ux * 11)], INK) + T(n_[0] - 24, n_[1] - 8, 'N', 36, INK, 600))
open(sys.argv[3], 'w').write('<!doctype html><meta charset="utf-8"><style>%s@page{size:594mm 841mm;margin:0}body{margin:0}svg{display:block;width:594mm;height:841mm;font-family:Plex}</style><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d"><defs>%s</defs>%s</svg>' % (ff, W, H, ''.join(defs), ''.join(o)))
