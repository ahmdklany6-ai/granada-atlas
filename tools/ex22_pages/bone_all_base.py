"""Exercise 2.2 · All the base, first draft in lines (owner, 22 Dec 2026: the 45 felt "stupid"; agreed: one strong alternative built from
the land, step by step, lines only until they approve). Steps 1–3: the land, the links, the green.
  land   IGN MDT25 (dem_mdt25.bin, light smoothing): the base falls about 50 m from the south tip to Churriana, water runs north,
         the Río Dílar is on the HIGH side; flow lines = flow_paths.json; tracks and runway = OSM.
  links  each street joins two real places (OSM / fac_*.json) and takes the existing track where there is one; the 13 dead ends open.
  green  a new water channel leaves the river and keeps to the contour (0.4 % down, traced on the DEM); below it the natural flow
         lines become planted valleys that end at Churriana.
usage: python3 -W ignore tools/ex22_pages/bone_all_base.py <zones_alt1.json> <present_layers dir> <out dir with base_B.jpg> <font dir>"""
from precedent_45 import *
import precedent_45 as Q
from shapely.ops import linemerge
from scipy.ndimage import gaussian_filter, map_coordinates
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
HALF = os.environ.get('HALF') == '1'                                              # owner, 23 Dec: the same method for half the base (the air base stays east of the fence line)
EAST = os.environ.get('HALF') == '2'                                               # step 2 (owner, 23 Dec: half the base is the beginning, later the whole base goes): the land east of the fence
if HALF: BASE = WEST
HILL = K.strip(0, 62).intersection(WEST) if HALF else Polygon()                     # green hill along the fence
OUTD = K.OUT; ROOT = K.ROOT
g_ = json.load(open(os.path.join(ROOT, 'data/manifest.json')))['terrain']['dem']
Z = gaussian_filter(np.fromfile(os.path.join(ROOT, 'data/terrain/dem_mdt25.bin'), '<i2').reshape(801, 801).astype(float), 2)
h = lambda x, y: float(map_coordinates(Z, [[(g_['oy'] - y) / g_['py'] - .5], [(x - g_['ox']) / g_['px'] - .5]], order=1)[0])
grad = lambda x, y: np.array([(h(x + 20, y) - h(x - 20, y)) / 40, (h(x, y + 20) - h(x, y - 20)) / 40])
smooth = lambda l, w=3.2: LineString(np.c_[[gaussian_filter(np.array([l.interpolate(t, normalized=True).coords[0][k] for t in np.linspace(0, 1, 160)]), w * 2, mode='nearest') for k in (0, 1)]].T)
BX = (441080, 4107880, 444700, 4111330); BXG = box(*BX)
xs, ys = g_['ox'] + g_['px'] * (np.arange(801) + .5), g_['oy'] - g_['py'] * (np.arange(801) + .5)
cn = plt.contour(xs, ys, Z, levels=range(640, 760, 5)); CON = {}
for lv, seg in zip(cn.levels, cn.allsegs): CON[int(lv)] = [q for s in seg if len(s) > 8 for q in lin(LineString(s).intersection(BXG)) if q.length > 200]

# land: flow lines inside the base
fl = linemerge(unary_union([l for _, s in load('flow_paths.json') if s.intersects(BASE) for l in lin(s)]))
FLOW = [q for q in sorted(lin(fl), key=lambda q: -q.length) if q.length > 1100 and q.distance(DIL) > 60 or q.length > 2900][:7]
FLOW = [q for q in FLOW if q.intersection(DIL.buffer(120)).length < .45 * q.length]
# green: the channel
P0 = RIV.interpolate(RIV.project(Point(442770, 4108988))); x, y = P0.x, P0.y; ch = [(x, y)]
for k in range(400):
    q = grad(x, y); m = np.linalg.norm(q); d = np.array([q[1], -q[0]]) / m; d = d if d[0] > 0 else -d; d = d - q / m * (.004 / m); d /= np.linalg.norm(d); x, y = x + d[0] * 12, y + d[1] * 12; ch.append((x, y))
    if k > 12 and not BASE.buffer(5).contains(Point(x, y)): break
CH = smooth(LineString(ch), 2.2)
below = Polygon(list(CH.coords) + [(445500, 4112500), (440500, 4112500), (440500, 4109500)]).buffer(0)
VAL = []
for q in FLOW:
    for r in lin(smooth(q).intersection(BASE).intersection(below)):
        if r.length < 520: continue
        c = list(r.coords); c = c if h(*c[0]) > h(*c[-1]) else c[::-1]
        j = CH.interpolate(CH.project(Point(c[0])));                                        # every valley starts at the channel
        if j.distance(Point(c[0])) < 700: c = [j.coords[0]] + c
        VAL.append(smooth(LineString(c), 2.6))
keep = []
for v in sorted(VAL, key=lambda q: -q.length):
    if all(v.intersection(k_.buffer(150)).length < .5 * v.length for k_ in keep): keep.append(v)
VAL = [v for v in keep[:4] if v.coords[-1][1] > 4110400 and not (HALF and v.coords[-1][0] > 443000)]                # half: the eastern one is taken over by the fence hill
def on(v, *p): return smooth(LineString(list(v.coords)[:-14] + list(p)), 1.6)          # the same flow line, on to the town (flow_paths.json)
VAL = [on(v, (443480, 4110640), (443440, 4110790), (443375, 4110900)) if v.coords[-1][0] > 443300 else on(v, (442868, 4110668)) if v.coords[-1][0] > 442700 else on(v, (442190, 4110512)) for v in VAL]

if EAST: BASE = K.KEEP; VAL = []; CH = max(lin(CH.intersection(K.KEEP.buffer(75))), key=lambda q: q.length)
# links: real place → real place
S_ = lambda *p: smooth(S(*p), 1.2)
LK = [('Ermita square', 'the river', S_((442522, 4110850), (442590, 4110619), (442655, 4110420), (442645, 4110190), (442690, 4109800), (442717, 4109535), (442790, 4109260), (442770, 4108985)), 'c'),
      ('Las Gabias', 'Las Corrías square, Armilla', S_((441410, 4110375), (441640, 4110265), (442137, 4110200), (442640, 4110190), (443240, 4110235), (443560, 4110330), (443720, 4110366), (443935, 4110370), (444150, 4110374), (444300, 4110348)), 'c'),
      ('Santa María school', 'the river', S_((444188, 4109139), (443998, 4109205), (443540, 4109215), (443150, 4109215), (442790, 4109260), (442575, 4109262)), 'c'),
      ('Churriana health centre and schools', 'Buganvillas park', S_((443166, 4110924), (443234, 4110755), (443240, 4110225), (443275, 4109800), (443430, 4109400), (443700, 4109030), (443962, 4108876)), 'c'),
      ('Metro line', 'the river tip', LineString([(443604, 4110825), W(-60, 0), W(1250, 0), (443520, 4108900), (443640, 4108369), (443800, 4108104)]), 'w'),
      ('Camino Chirivi', 'the runway', S_((441804, 4110560), (441800, 4110428), (441955, 4110261), (442137, 4110107), (442365, 4109924), (442649, 4109926), (443000, 4109900), (443540, 4109990)), 'w')]
if HALF or EAST:                                                                    # streets 2, 3 and 6 are drawn once for both steps and cut at the foot of the hill: step 1 keeps their place free, step 2 goes on
    W2 = S_((441410, 4110375), (441640, 4110265), (442137, 4110200), (442640, 4110190), (443190, 4110215), (443420, 4110262), (443560, 4110330), (443720, 4110366), (443935, 4110370), (444150, 4110374), (444300, 4110348))
    W3 = S_((442575, 4109262), (442790, 4109262), (443080, 4109240), (443300, 4109222), (443540, 4109215), (443998, 4109205), (444188, 4109139))
    W6 = S_((441804, 4110560), (441800, 4110428), (441955, 4110261), (442137, 4110107), (442365, 4109924), (442649, 4109926), (443170, 4109915), (443540, 4109930), (443747, 4109918))
    def cut_(q): d = q.project(q.intersection(max(lin(K.FENCE.buffer(62, cap_style=2).exterior.intersection(WEST.buffer(5))), key=lambda z: z.length)).centroid); from shapely.ops import substring as ss; return ss(q, 0, d), ss(q, d, q.length)
if HALF:                                                                            # nothing crosses the fence: street 2 ends on street 4, street 4 runs down to the river, the fence hill has the long walk
    fx = lambda y, d: K.FENCE.interpolate(K.FENCE.project(Point(443400, y))).x - d
    s4 = S_((443166, 4110924), (443226, 4110755), (443215, 4110480), (443190, 4110215), (443165, 4109800), (443105, 4109420), (443060, 4109130), (443010, 4108880))
    LK = [LK[0], ('Las Gabias', 'market square and the hill', cut_(W2)[0], 'c'), ('the river', 'the south square and the hill', cut_(W3)[0], 'c'), ('La Paz station', 'the river', s4, 'c'),
          ('Metro', 'the river, along the fence hill', S_(*[(fx(y, 30), y) for y in (4110745, 4110400, 4110000, 4109600, 4109200, 4108900, 4108640)]), 'w'), ('Camino Chirivi', 'the hill', cut_(W6)[0], 'w')]
if EAST:                                                                            # every street starts where step 1 left it and goes on to a real place in Armilla
    _rx = lambda y: RL.interpolate(RL.project(Point(443540, y))).x; run = S_((443590, 4110800), (_rx(4110400), 4110400), (_rx(4110000), 4110000), (_rx(4109600), 4109600), (_rx(4109200), 4109200), (443500, 4108900), (443560, 4108560))
    LK = [('Metro', 'the river, on the old runway', run, 'w'), ('Market square', 'Las Corrías square, Armilla', cut_(W2)[1], 'c'),
          ('the south square', 'Santa María school', cut_(W3)[1], 'c'),
          ('San Cayetano station', 'Buganvillas park', S_((443720, 4110860), (443702, 4110700), (443690, 4110366), (443745, 4109900), (443820, 4109400), (443962, 4108876)), 'c'), ('Metro', 'the river, on the old runway', run, 'w'),
          ('Camino Chirivi', 'the street of San Cayetano', cut_(W6)[1], 'w')]
OLDB = unary_union([q for q in polys(BLD.intersection(BASE)) if q.area > 60])
for a_, b_, q_, k_ in LK: print(a_, 'clear of the old buildings by %.1f m' % q_.distance(OLDB)); assert OLDB.is_empty or q_.distance(OLDB) > 5
NETW = unary_union([q for *_, q, _k in LK])
from shapely.ops import nearest_points
OPEN = []
for i, q in enumerate(DE, 1):
    if HALF and Point(q).distance(WEST) > 150 or HALF and i not in (1, 2, 3): continue
    if EAST and i in (1, 2, 3): continue
    if NETW.distance(Point(q)) < 6: continue
    if i == 3: OPEN.append(L(q, (442520, 4110420), (442560, 4110196)))
    elif i == 2: OPEN.append(L(q, nearest_points(Point(q), LK[5][2])[1].coords[0]))
    elif i in (5, 10): OPEN.append(L(q, (443900, 4108735), nearest_points(Point(443800, 4108790), LK[3][2])[1].coords[0]))
    elif i == 13: OPEN.append(L(q, nearest_points(Point(q[0] - 60, q[1] + 60), LK[1][2])[1].coords[0]))
    else: OPEN.append(L(q, nearest_points(Point(q), NETW)[1].coords[0]))
for i, q in enumerate(DE, 1): assert HALF and i > 3 or EAST and i < 4 or unary_union(OPEN + [NETW]).distance(Point(q)) < 7, i
print('channel %.0f m, %.1f → %.1f' % (CH.length, h(*CH.coords[0]), h(*CH.coords[-1])), 'valleys', [(round(v.length), round(h(*v.coords[0]), 1), round(h(*v.coords[-1]), 1), [round(z) for z in v.coords[-1]]) for v in VAL])
for a, b, q, _ in LK: hh = [h(*c) for c in q.coords]; print(a, '→', b, round(q.length), 'm', round(hh[0], 1), round(hh[-1], 1), 'mean %.1f %%' % (100 * abs(hh[-1] - hh[0]) / q.length))
zz = [h(px_, py_) for px_ in np.arange(441400, 444200, 25) for py_ in np.arange(4108050, 4110850, 25) if BASE.contains(Point(px_, py_))]; print('base', round(min(zz)), round(max(zz)))
print('contours cross', len(CON))

# ---------------------------------------------------------------- drawing
BLUE, OLIVE, SAND, GREY = '#4A8FA6', '#7E9A4E', '#C9A98C', '#8A817A'
wx0, wy0, wx1, wy1 = K.WINS['B']
def pane(x, y, w, kind, z=1):
    H_ = w * (BX[3] - BX[1]) / (BX[2] - BX[0]); f = w / (BX[2] - BX[0]); pen = Pen(BX[0], BX[3], f); o = []
    o.append('<image href="base_B.jpg" x="%.1f" y="%.1f" width="%.1f" height="%.1f" opacity="%s"/>' % ((wx0 - BX[0]) * f, (BX[3] - wy1) * f, (wx1 - wx0) * f, (wy1 - wy0) * f, .8 if kind != 'all' else 1))
    o.append(pen.fill(BASE, '#FBFAF6', .82)); o.append(pen.line(LineString(BASE.exterior.coords), GREY, 7 * z ** .3, '26 20'))
    o.append(pen.line(RL, '#D9D4CC', 46)) if kind in ('land', 'all') else None
    if kind in ('land', 'all'):
        for lv, seg in CON.items():
            for q in seg: o.append(pen.line(q, SAND, 7 if lv % 10 == 0 else 3.6, '', .95 if kind == 'land' else .55))
    if kind == 'land':
        for q in FLOW:
            o += [pen.line(smooth(q), BLUE, 11 * z ** .3)]
            c = list(smooth(q).coords); c = c if h(*c[0]) > h(*c[-1]) else c[::-1]; o.append(pen.head(LineString(c[-9:]), BLUE, 60))
    if kind in ('green', 'all'):
        pk = PARK0.intersection(BXG)
        o += [pen.fill(pk, '#DCE8C6', .9)] + [pen.fill(v.buffer(34), '#DCE8C6', .95) for v in VAL] + [pen.fill(CH.buffer(20), '#DCE8C6', .95)]
        o += [pen.line(v, BLUE, 7) for v in VAL] + [pen.line(CH, BLUE, 17 if kind == 'all' else 22)]
        for v in VAL: o.append(pen.head(LineString(list(v.coords)[-9:]), BLUE, 52))
        for l, st, off in [(CH, 34, 17)] + [(v, 46, 24) for v in VAL]:
            for k_, d in enumerate(np.arange(20, l.length, st)):
                a, b = np.array(l.interpolate(d).coords[0]), np.array(l.interpolate(min(d + 5, l.length)).coords[0]); u = (b - a) / (np.linalg.norm(b - a) + 1e-9); s = (-1) ** k_
                o.append(pen.dot(tuple(a + np.array([-u[1], u[0]]) * off * s), 10, OLIVE))
    o.append(pen.line(RIV.intersection(BXG), BLUE, 24 if kind != 'links' else 14))
    if kind in ('links', 'all'):
        o += [pen.fill(KEPTB, '#B08A84')]; o += [pen.line(L1, '#FFFFFF', 22), pen.line(L1, INK, 10)] + [pen.dot((q.x, q.y), 15, '#FFFFFF', INK, 8) for q in STOPS]
        op = [q for q in OPEN]
        o += [pen.line(q, '#FFFFFF', 32) for q in op] + [pen.line(q, CAR, 21) for q in op]
        o += [pen.line(q, '#FFFFFF', 50 if k_ == 'c' else 38) for *_, q, k_ in LK]
        o += [pen.line(q, RED, 32) if k_ == 'c' else pen.line(q, RED, 17, '46 26') for *_, q, k_ in LK]
        o += [pen.dot(q, 24 * z ** .35, INK, '#FFFFFF', 8) for q in DE]
    return H_, f, pen, o


W_, H0 = 3000, 2090; s = []; e_ = lambda t: t.replace('&', '&amp;')
s.append(tx(60, 118, 'All the base', 84, INK, 700, ls=-1.5)); s.append(tx(60, 168, 'The land draws first: water comes in at the top and runs down to Churriana', 32, RED, 600))
MW = 1880; H_, f, pen, o = pane(0, 0, MW, 'all'); s.append('<svg x="60" y="215" width="%d" height="%d">' % (MW, H_) + ''.join(o))
def lab(c, t, dx, dy, an='start', col=INK, z=25, w=600):
    X_, Y_ = pen.p(c); return ''.join(tx(X_ + dx, Y_ + dy + i * z * 1.18, q, z, col, w, an, 0, K.HALO % 7) for i, q in enumerate(t.split('|')))
num = {0: (442676, 4109960), 1: (442200, 4110203), 2: (443330, 4109214), 3: (443257, 4109985), 4: W(560, 0), 5: (442243, 4110020)}
for i, c in num.items():
    q = LK[i][2].interpolate(LK[i][2].project(Point(c))).coords[0]; X_, Y_ = pen.p(q); s.append('<circle cx="%.1f" cy="%.1f" r="21" fill="#FFFFFF" stroke="%s" stroke-width="4"/>' % (X_, Y_, RED) + tx(X_, Y_ + 9.5, str(i + 1), 27, RED, 700, 'middle'))
for c, t, dx, dy, an in (((442522, 4110850), 'Ermita square', 0, -24, 'middle'), ((441410, 4110375), 'Las Gabias', -12, -26, 'middle'), ((444300, 4110348), 'Las Corrías|square', 18, -4, 'start'), ((444188, 4109139), 'Santa María|school', 18, -4, 'start'), ((443166, 4110924), 'Health centre, schools', 0, -24, 'middle'), ((444010, 4108876), 'Buganvillas|park', 26, -2, 'start'), ((443604, 4110825), 'Metro line', 30, 44, 'start'), ((441804, 4110560), 'Camino Chirivi', 0, -20, 'middle'), ((443800, 4108104), 'River tip', 30, 10, 'start')): s.append(lab(c, t, dx, dy, an))
for c in ((442522, 4110850), (444300, 4110348), (444188, 4109139), (443166, 4110924)): s.append(pen.dot(c, 26, '#FFFFFF', RED, 13))
s.append(lab((443870, 4110130), 'Old base|buildings', 0, 62, 'middle', '#7A4A44', 22)); s.append(lab((442380, 4109190), 'Río Dílar', 0, 0, 'end', BLUE, 27)); s.append(lab((442770, 4108985), 'Water leaves the river|at %d m' % round(h(*CH.coords[0])), -30, 62, 'end', BLUE, 25))
s.append(lab(CH.interpolate(.80, normalized=True).coords[0], 'New channel,|%.1f km' % (CH.length / 1000), 26, 40, 'start', BLUE, 25))
for lv in (670, 680, 690, 700, 710):
    q = max(CON[lv], key=lambda l: l.length); z_ = q.intersection(L((442330 if lv < 680 else 442980, 4107000), (442330 if lv < 680 else 442980, 4112000)))
    if not z_.is_empty: c = z_.coords[0] if z_.geom_type == 'Point' else z_.geoms[0].coords[0]; s.append(lab(c, '%d m' % lv, 0, 7, 'middle', '#A07D5C', 19))
s.append('<path d="M40,%.0fh%.1f" stroke="%s" stroke-width="7"/>' % (H_ - 40, 500 * f, INK) + tx(40, H_ - 56, '500 m', 24, INK, 600)); s.append('</svg>')
# steps
cx = 2030; cw = 440; y0 = 215
for i, (k_, t, ls_) in enumerate((('land', '1  The land', ('The ground falls %d m, from the south' % round(max(zz) - min(zz)), 'tip to Churriana. The river is on the', 'high side, so water runs to the town.')), ('links', '2  The links', ('Every street joins two real places.', 'Streets 1 and 6 use the old patrol', 'tracks, 5 is the runway. Street 2 goes', 'between the old base buildings.', 'All 13 dead ends open.')), ('green', '3  The green', ('A channel leaves the river and stays', 'almost level to the Armilla side. Below', 'it the natural valleys carry water and', 'trees down to Churriana.')))):
    y = y0 + i * 462; hh, ff, p2, o2 = pane(0, 0, cw, k_, 2.6); s.append('<svg x="%d" y="%d" width="%d" height="%.0f">' % (cx, y, cw, hh) + ''.join(o2) + '</svg>')
    s.append(tx(cx + cw + 36, y + 40, t, 36, RED, 700)); s += [tx(cx + cw + 36, y + 88 + j * 34, q, 25.5, '#4D3D37', 400) for j, q in enumerate(ls_)]
# section along street 1, from the river down to the square
q = LineString(list(LK[0][2].coords)[::-1]); n_ = 160; d_ = np.linspace(0, q.length, n_); hh = np.array([h(*q.interpolate(v).coords[0]) for v in d_]); sx, sy = 880 / q.length, 880 / q.length * 14; bx, by = cx, 2000; low = hh.min() - 6
pt = lambda a, b: (bx + a * sx, by - (b - low) * sy); P_ = [pt(a, b) for a, b in zip(d_, hh)]
s.append(tx(cx, 1632, 'Street 1, from the river down to Ermita square', 30, RED, 700)); s.append('<path d="M%s L%.1f,%.1f L%.1f,%.1f Z" fill="#EFE6DA"/>' % (' L'.join('%.1f,%.1f' % c for c in P_), P_[-1][0], by, P_[0][0], by) + '<path d="M%s" fill="none" stroke="%s" stroke-width="5"/>' % (' L'.join('%.1f,%.1f' % c for c in P_), INK))
for a, t, an in ((0, 'River, %d m' % round(hh[0]), 'start'), (n_ - 1, 'Ermita square, %d m' % round(hh[-1]), 'end')): s.append(tx(P_[a][0], P_[a][1] - (26 if a == 0 else 62), t, 25, INK, 600, an))
xx = lambda l: [q.project(Point(c)) for g in [q.intersection(l)] if not g.is_empty for c in (g.coords if hasattr(g, 'coords') else [z.coords[0] for z in getattr(g, 'geoms', [])])]
s.append(tx(cx + 440, by - 14, 'falls %d m in %.1f km, heights ×14' % (round(hh[0] - hh[-1]), q.length / 1000), 23, GREY, 400, 'middle'))
# legend
lx, ly = 60, 2056
for t, col, w_, da in (('Main street', RED, 10, ''), ('Walk and bike', RED, 6, '14 8'), ('Opened dead end', None, 0, ''), ('Water', BLUE, 8, ''), ('Metro, south extension', INK, 5, ''), ('Height line, every 5 m', SAND, 3, '')):
    s.append('<path d="M%d,%dh56" stroke="%s" stroke-width="%d" stroke-dasharray="%s"/>' % (lx, ly - 9, col, w_, da) if col else '<path d="M%d,%dh56" stroke="%s" stroke-width="5"/><circle cx="%d" cy="%d" r="10" fill="%s"/>' % (lx, ly - 9, CAR, lx + 8, ly - 9, INK)); s.append(tx(lx + 70, ly, t, 25, '#4D3D37', 400)); lx += 70 + len(t) * 13.6 + 56
open(os.path.join(OUTD, 'bone.html'), 'w').write(page(W_, H0, ''.join(s)))
