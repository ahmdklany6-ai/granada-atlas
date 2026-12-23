"""Exercise 2.2 · All the base, step 4, the centres (owner approved the lines draft on 22 Dec 2026). Same usage as bone_all_base.py.
Rule agreed with the owner: a centre only where a main street meets a metro station. Measured: only street 4 does (La Paz, about 90 m), so there is
ONE centre, drawn as a street and not a circle: from La Paz down street 4, then along street 2 to the kept base buildings. Where the
stations are too far to walk, a small daily place sits on an existing crossing. Walks are measured along the drawn lines, not by radius."""
from bone_all_base import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
from shapely.ops import substring
import matplotlib.pyplot as plt
C24 = LK[1][2].intersection(LK[3][2]).centroid; C12 = LK[1][2].intersection(LK[0][2]).centroid; C34 = LK[2][2].intersection(LK[3][2]).centroid
if HALF: C24, C12 = C12, C24                                                       # the base stays: the centre moves to street 1, far from the fence; the crossing near the fence is a small daily place
s4, s2 = LK[0 if HALF else 3][2], LK[1][2]; LP, SC = STOPS[0 if EAST else 1], STOPS[0]
top = s4.project(LP); a2 = s2.project(C24); b2 = s2.project(C12 if HALF or EAST else Point(443905, 4110370))
M4 = substring(s4, top, s4.project(C24)); M2 = substring(s2, min(a2, b2), max(a2, b2))
if HALF: top = s4.project(Point(442640, 4110600)); M4 = substring(s4, top, s4.project(C24)); M2 = substring(s2, a2 - 300, a2 + 330)
MAIN = [M4, M2]; LINKP = LineString([LP.coords[0], s4.interpolate(top).coords[0]])
# ---- walk along the lines
net = unary_union([q for *_, q, _k in LK] + OPEN + VAL + [CH] + MAIN); P_, E_ = [], []
for l in lin(net):
    n = max(2, int(l.length / 10) + 1); i0 = len(P_); P_ += [l.interpolate(t, normalized=True).coords[0] for t in np.linspace(0, 1, n)]; E_ += [(i0 + k, i0 + k + 1, l.length / (n - 1)) for k in range(n - 1)]
P_ = np.array(P_); tr = cKDTree(P_); E_ += [(i, j, max(.01, float(np.hypot(*(P_[i] - P_[j]))))) for i, j in tr.query_pairs(4)]
E_ = np.array(E_); G = coo_matrix((E_[:, 2], (E_[:, 0].astype(int), E_[:, 1].astype(int))), shape=(len(P_),) * 2).tocsr()
gx = np.arange(441380, 444240, 20); gy = np.arange(4108060, 4110860, 20); GX, GY = np.meshgrid(gx, gy); off, idx = tr.query(np.c_[GX.ravel(), GY.ravel()])
inb = np.array([BASE.contains(Point(a, b)) for a, b in zip(GX.ravel(), GY.ravel())])
def walk(src):
    s_ = [i for i, p in enumerate(P_) if src.distance(Point(p)) < 6]; assert s_
    return dijkstra(G, directed=False, indices=s_, min_only=True)[idx] + off
MAINU = unary_union(MAIN); D = {'main': walk(MAINU), 'west': walk(C12), 'south': walk(C34)}
ALL = np.min(list(D.values()), axis=0); share = lambda d, m=800: 100 * (d[inb] <= m).mean()
print('main street %.0f + %.0f m; La Paz to street %.0f m' % (M4.length, M2.length, LINKP.length)); print('10 min walk: main %.0f %%, with the two daily places %.0f %%' % (share(D['main']), share(ALL)), 'south walks to La Paz %.0f m' % D['main'][idx.size and int(np.argmin((GX.ravel() - C34.x) ** 2 + (GY.ravel() - C34.y) ** 2))])
def iso(d, m=800):
    f_ = np.where(inb, d, np.nan); f_ = np.where(np.isnan(f_), d, f_).reshape(GX.shape); cs = plt.contourf(gx, gy, gaussian_filter(f_, 1), levels=[-1, m]); o = []
    for p in cs.get_paths():
        for q in p.to_polygons(): o.append(Polygon(q).buffer(0)) if len(q) > 3 else None
    r = Polygon()
    for q in sorted(o, key=lambda q: -q.area): r = r.symmetric_difference(q)
    return r.intersection(BASE)
ISO = iso(ALL); GOLD, BUR = '#C9A24B', '#5E1A22'
def sq(c, along, w=78, d=78):                                                        # a square turned to its street
    t = along.project(c); a, b = np.array(along.interpolate(t - 20).coords[0]), np.array(along.interpolate(t + 20).coords[0]); u = (b - a) / np.linalg.norm(b - a); v = np.array([-u[1], u[0]]); m = np.array([c.x, c.y])
    return Polygon([m + u * w / 2 * i + v * d / 2 * j for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
SQ = [sq(C24, s2, 110, 90), sq(C12, s2), sq(C34, LK[2][2])]
def plan(pen, big=False, walkmap=False):
    o = [pen.fill(BASE, '#FBFAF6', .85), pen.line(LineString(BASE.exterior.coords), GREY, 7, '26 20')]
    if walkmap: o.append(pen.fill(ISO, '#EAD9A8', .85))
    o += [pen.fill(PARK0.intersection(BXG), '#E4EDD3', .9)] + [pen.fill(v.buffer(34), '#E4EDD3', .95) for v in VAL] + [pen.fill(CH.buffer(20), '#E4EDD3', .95)] + [pen.line(v, '#8DB6C4', 7) for v in VAL] + [pen.line(CH, '#8DB6C4', 13), pen.line(RIV.intersection(BXG), '#8DB6C4', 22)]
    o += [pen.line(q, '#D9A9A3', 13) for q in OPEN] + [pen.line(q, '#FFFFFF', 38) for *_, q, k in LK] + [pen.line(q, '#CF8F89', 22) if k == 'c' else pen.line(q, '#CF8F89', 13, '46 26') for *_, q, k in LK]
    o += [pen.fill(KEPTB, BUR if not walkmap else '#B08A84')]
    if not walkmap: o += [pen.line(q, '#FFFFFF', 74) for q in MAIN] + [pen.line(q, GOLD, 58) for q in MAIN] + [pen.line(q, RED, 22) for q in MAIN] + [pen.line(LINKP, RED, 14, '18 12')]
    else: o += [pen.line(q, RED, 44) for q in MAIN]
    for q in SQ: o += [pen.fill(q.buffer(9, join_style=2), '#FFFFFF'), pen.fill(q, RED), pen.fill(q.buffer(-17), '#FFFFFF')]
    o += [pen.line(L1, '#FFFFFF', 24), pen.line(L1, INK, 12)] + [pen.dot((q.x, q.y), 27, '#FFFFFF', INK, 12) for q in STOPS]
    return o
def crop(x0, y0, x1, y1, w, **k):
    f = w / (x1 - x0); pen = Pen(x0, y1, f); o = ['<image href="base_B.jpg" x="%.1f" y="%.1f" width="%.1f" height="%.1f"/>' % ((wx0 - x0) * f, (y1 - wy1) * f, (wx1 - wx0) * f, (wy1 - wy0) * f)] + plan(pen, **k); return pen, o, f, (y1 - y0) * f
def lb(pen, c, t, dx=0, dy=0, an='start', col=INK, z=25, w=600): X, Y = pen.p(c); return ''.join(tx(X + dx, Y + dy + i * z * 1.18, q, z, col, w, an, 0, K.HALO % 7) for i, q in enumerate(t.split('|')))
s = [tx(60, 118, 'All the base', 84, INK, 700, ls=-1.5), tx(60, 168, 'One centre, and it is a street: from La Paz station to the old base buildings', 32, RED, 600)]
pen, o, f, H = crop(*BX, 1880)
o += [lb(pen, LP.coords[0], 'La Paz', 0, -26, 'middle'), lb(pen, SC.coords[0], 'San Cayetano', 20, -22), lb(pen, STOPS[2].coords[0], 'Churriana', 18, -16), lb(pen, STOPS[5].coords[0], 'Los Chopos', -22, -28, 'start'),
      lb(pen, (C24.x, C24.y), 'Main street|and square', -56, -62, 'end', RED, 29, 700), lb(pen, (443960, 4110110), 'Culture and|town offices', -10, 30, 'end', BUR, 25, 700), lb(pen, (C12.x, C12.y), 'Daily place', -42, 62, 'end', RED, 27, 700), lb(pen, (C34.x, C34.y), 'Daily place', -44, 62, 'end', RED, 27, 700),
      lb(pen, (442522, 4110850), 'Ermita square', 0, -24, 'middle'), lb(pen, (444188, 4109139), 'Santa María|school', 18, 0), lb(pen, (444010, 4108876), 'Buganvillas|park', 26, -2), lb(pen, (444300, 4110348), 'Las Corrías|square', 14, -4), lb(pen, (441410, 4110375), 'Las Gabias', -12, -26, 'middle'), lb(pen, (442380, 4109190), 'Río Dílar', 0, 0, 'end', BLUE, 27)]
o.append('<path d="M40,%.0fh%.1f" stroke="%s" stroke-width="7"/>' % (H - 40, 500 * f, INK) + tx(40, H - 56, '500 m', 24, INK, 600)); s.append('<svg x="60" y="215" width="1880" height="%.0f">' % H + ''.join(o) + '</svg>')
cx = 2030; pen, o, f, H2 = crop(443020, 4110030, 444180, 4111000, 910)
o += [lb(pen, LP.coords[0], 'La Paz station', 34, -14, z=27), lb(pen, SC.coords[0], 'San Cayetano', 0, -36, 'middle', z=27), lb(pen, M4.interpolate(.5, normalized=True).coords[0], 'Shops|below,|homes|above', 42, -40, col='#7A5A12', z=27, w=700), lb(pen, (C24.x, C24.y), 'Market square', 60, 62, 'start', RED, 27, 700), lb(pen, (443860, 4110085), 'Museum, library,|town offices', 0, -14, 'end', BUR, 27, 700), lb(pen, W(-60, 0), 'Runway', 22, 98, z=24)]
o.append('<path d="M24,%.0fh%.1f" stroke="%s" stroke-width="7"/>' % (H2 - 24, 200 * f, INK) + tx(24, H2 - 40, '200 m', 24, INK, 600)); s.append('<svg x="%d" y="215" width="910" height="%.0f">' % (cx, H2) + ''.join(o) + '</svg>')
y = 215 + H2 + 56; s.append(tx(cx, y, 'The main street, %d m' % (round((M4.length + M2.length) / 10) * 10), 36, RED, 700)); s += [tx(cx, y + 46 + j * 34, q, 26, '#4D3D37', 400) for j, q in enumerate(('Only one street meets a station, %d m from La Paz. The shops start' % round(LINKP.length, -1), 'there, turn at the market square and end at the old buildings.'))]
y2 = y + 122; pen, o, f, H3 = crop(441200, 4108000, 444600, 4111000, 640, walkmap=True); s.append('<svg x="%d" y="%.0f" width="640" height="%.0f">' % (cx, y2, H3) + ''.join(o) + '</svg>'); y3 = y2 + H3 + 50
s.append(tx(cx, y3, '10 minutes on foot', 36, RED, 700)); s += [tx(cx, y3 + 46 + j * 34, q, 26, '#4D3D37', 400) for j, q in enumerate(('The main street reaches %d%% of the base. The south is %.1f km from a' % (round(share(D['main'])), min(q.distance(C34) for q in STOPS) / 1000), 'station, so two crossings get a daily place: food shop, nursery,', 'café, bus stop. Together they reach %d%%.' % round(share(ALL))))]
print('bottom', y3 + 114); lx, ly = 60, 2056
for t, col, w, da in (('Main street with shops', GOLD, 18, ''), ('Square', None, 0, ''), ('Old base building, kept', BUR, 20, ''), ('Other streets', '#CF8F89', 8, ''), ('Metro, south extension', INK, 5, ''), ('10 minutes on foot', '#EAD9A8', 22, '')):
    s.append('<path d="M%d,%dh56" stroke="%s" stroke-width="%d"/>' % (lx, ly - 9, col, w) + ('<path d="M%d,%dh56" stroke="%s" stroke-width="7"/>' % (lx, ly - 9, RED) if col == GOLD else '') if col else '<rect x="%d" y="%d" width="22" height="22" fill="#FFF" stroke="%s" stroke-width="7"/>' % (lx + 18, ly - 21, RED)); s.append(tx(lx + 70, ly, t, 25, '#4D3D37', 400)); lx += 70 + len(t) * 13.2 + 44
open(os.path.join(OUTD, 'centres.html'), 'w').write(page(3000, 2090, ''.join(s)))
