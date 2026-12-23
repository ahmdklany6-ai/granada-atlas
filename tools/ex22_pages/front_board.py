"""Exercise 2.2 · All the base with a shopping front on the Churriana edge and a metro running through it (owner's red and blue lines, 23 Dec 2026),
as a board in the language of civic_corridor.py, with sections. Plan geometry: bone_blocks.py with FRONT=1. Measured on OSM: the
street today runs about 11 m from the fence, Churriana's houses stand about 30 m from it. The new metro street is 24 m, inside the base.
HALF=1: the same board for half the base (the air base stays): no crossing of the fence, a green hill along it, section 2, public buildings new.
BASE_CUT=<cut-out picture of the air base> optional for section 2.
usage: FRONT=1 python3 -W ignore tools/ex22_pages/front_board.py <zones_alt1.json> <present_layers dir> <out dir with base_B.jpg> <font dir>"""
import os; os.environ['FRONT'] = '1'
import bone_blocks as B
import civic_corridor as C
from civic_corridor import *
from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union, substring
HALF = B.HALF; H = 2548 if HALF else H
DK5, C4, C3, C2, SCH, OLDC, FLD = '#5E1A22', '#C27A69', '#DFAE92', '#F1D9CA', '#C9A24B', '#7F9FB0', '#D5DAB0'
FC = {6: SHOPC, 5: DK5, 4: C4, 3: C3, 2: C2, 9: SCH}
tr_ = B.EDGE.parallel_offset(10, 'right'); tr_ = max(lin(tr_), key=lambda q: q.length); tr_ = tr_ if tr_.coords[0][0] < tr_.coords[-1][0] else LineString(list(tr_.coords)[::-1])
LC = B.STOPS[5]; SC_ = B.STOPS[0]; tc = [c for c in tr_.simplify(3).coords]
WLINK = K.S((LC.x, LC.y), (441250, 4110732), (441362, 4110745), (441443, 4110722), (441440, 4110600), (441440, 4110450), (441470, 4110372), tc[0])
NEW = LineString(list(WLINK.coords) + tc[1:] + [(443604, 4110826)])
if HALF:                                                                       # past the fence line the metro moves out to the street, clear of the air base
    cutp = tr_.project(Point(443385, 4110765)); NEW = LineString(list(WLINK.coords) + list(substring(tr_, 0, cutp).simplify(3).coords)[1:] + list(K.S((443425, 4110791), (443500, 4110811), (443604, 4110827)).coords)); assert NEW.intersection(K.KEEP.buffer(-2)).length < 1
hit = K.BLD.intersection(NEW.buffer(4)); print('new line %.0f m, houses hit %.0f m2' % (NEW.length, hit.area)); assert hit.area < 1
on = lambda q: tr_.interpolate(tr_.project(q.intersection(tr_.buffer(3)).centroid))
ST = [on(B.LK[3][2]), on(B.LK[0][2]), on(B.LK[5][2])]; d_ = sorted([NEW.project(p) for p in ST] + [0, NEW.length]); print('between stops', [round(b - a) for a, b in zip(d_, d_[1:])], 'San Cayetano', round(SC_.distance(ST[0])))

# ================================================================ the plan
# public places on whole blocks (owner, 23 Dec: homes white, add hospitals and services). Each spot has a reason: hospital at the west station,
# health centres at the two daily places (today's ones are in Churriana and Armilla, north and east), fire station on the Armilla road.
HOMEW, GRD, GOLD, GOLDL = '#FFFFFF', '#E3DDD3', '#CFA548', '#F0DFB4'
used = set(); PL = []; OBI = [] if HALF else [min(polys(B.OLDB), key=lambda q: q.centroid.distance(Point(c))).centroid for c in ((443846, 4110485), (443810, 4110294), (443961, 4110458))]
free = lambda q: all(q.centroid.distance(z.centroid) > 125 for _, z in PL) and all(q.centroid.distance(z) > 125 for z in OBI + [B.C24, B.C12, B.C34])
def place(kind, c, n=1, amin=3600):
    z = sorted([i for i, r in enumerate(B.R) if r[1] in (2, 3, 4) and i not in used and r[0].area > amin and free(r[0])], key=lambda i: B.R[i][0].centroid.distance(Point(c)))[:1]
    while len(z) < n: z.append(min((i for i, r in enumerate(B.R) if r[1] in (2, 3, 4) and i not in used and i not in z and r[0].area > 1500 and r[0].distance(B.R[z[0]][0]) < 16), key=lambda i: B.R[i][0].centroid.distance(B.R[z[0]][0].centroid)))
    used.update(z); lot = unary_union([B.R[i][0].buffer(6.5, join_style=2) for i in z]).buffer(-6.5, join_style=2); PL.append((kind, lot))
for q in B.PUB: PL.append(('school', q))
if HALF:
    place('hospital', (441990, 4110370), 3); place('health', (442980, 4110330)); place('health', (442900, 4109130))
    place('town', (442790, 4110060)); place('library', (442520, 4110330)); place('museum', (443270, 4110420))
    for c in ((441990, 4109960), (442930, 4109800), (442950, 4110520)): place('school', c, 1, 4200)
    for c in ((442330, 4109800), (442960, 4109560)): place('nursery', c)
    place('elderly', (442480, 4109930)); place('community', (443060, 4109010)); place('community', (442760, 4109800)); place('fire', (443300, 4110600))
    g_ = sorted([i for i, r in enumerate(B.R) if r[1] == 8], key=lambda i: B.R[i][0].centroid.distance(Point(443230, 4109640)))[:1]; PL.append(('sport', B.R[g_[0]][0])); used.update(g_)
else:
    place('hospital', (442040, 4110385), 3); place('health', (443660, 4109330)); place('health', (442520, 4110290)); place('health', (443730, 4110050))
    for c in ((441990, 4109960), (443860, 4109640), (443230, 4108860), (443790, 4110620)): place('school', c, 1, 4200)
    for c in ((442860, 4109800), (443780, 4108960), (442330, 4110480)): place('nursery', c)
    place('sport', (443010, 4109200), 2); place('elderly', (442440, 4110130)); place('community', (443790, 4109130)); place('community', (442790, 4110060)); place('fire', (443960, 4110640))
for i in used: B.R[i][1] = 9
OB = lambda x, y: min(polys(B.OLDB), key=lambda q: q.centroid.distance(Point(x, y)))
ICON = [(k_, lot.centroid) for k_, lot in PL]
ICON += [('market', Point(B.SQ[0].centroid))] if HALF else [('museum', OB(443846, 4110485).centroid), ('library', OB(443810, 4110294).centroid), ('town', OB(443961, 4110458).centroid), ('market', Point(B.SQ[0].centroid))]
near = sorted((round(a[1].distance(b[1])), a[0], b[0]) for i, a in enumerate(ICON) for b in ICON[:i])[:3]; print('closest icons', near)
_pp = B.PP; hm = [r for r in B.R if r[1] in (2, 3, 4, 5, 6)]
def reach(kinds, extra=()):
    src = unary_union([l.buffer(14) for k_, l in PL if k_ in kinds]); w = B.wk(src); d = np.array([min([w[i] for i in B.tp.query_ball_point((r[0].centroid.x, r[0].centroid.y), 95)] or [9e9]) for r in hm]); a = np.array([r[0].area for r in hm]); return round(100 * a[d <= 800].sum() / a.sum())
print('homes within 10 min walk: health %s %%, school %s %%, nursery or school %s %%' % (reach(('health', 'hospital')), reach(('school',)), reach(('school', 'nursery'))))
assert near[0][0] > 95, near
G5 = unary_union([B.HILL, B.PARK0.intersection(box(441000, 4107800, 444600, 4111000))] + [v.buffer(36) for v in B.VAL] + [B.CH.buffer(26)])
def blocks(q, f_):
    if q.area < 2300: return q, Polygon()
    return ring_block(q, {6: 13, 5: 13, 4: 13, 3: 12, 2: 11}[f_])
RB = {k_: [blocks(r[0], k_) for r in B.R if r[1] == k_] for k_ in (6, 5, 4, 3, 2)}
BU = {k_: U([a for a, _ in v]) for k_, v in RB.items()}; YD = U([b for v in RB.values() for _, b in v if not b.is_empty]); PUBS = U([q for k_, q in PL if not (HALF and k_ == 'sport')]); WORK = U([blocks(r[0], 2)[0] for r in B.R if r[1] == 7]); GARD = U([r[0] for r in B.R if r[1] == 8] + [q for k_, q in PL if HALF and k_ == 'sport'])
WORKC = '#8FA9B5'
s = [rect(0, 0, W, H, GROUND), '<image href="data:image/jpeg;base64,%s" x="0" y="0" width="%d" height="%d"/>' % (raster(), MW, BAND_Y)]
s.append('<defs><linearGradient id="gt" x1="0" y1="0" x2="0" y2="1"><stop offset=".62" stop-color="%s"/><stop offset="1" stop-color="%s" stop-opacity="0"/></linearGradient><linearGradient id="gr" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="%s" stop-opacity="0"/><stop offset="1" stop-color="%s"/></linearGradient></defs>' % ((GROUND,) * 4))
s.append(pen.line(K.DIL, GROUND, 40) + pen.line(K.DIL, LIGHTBLUE, 24) + rect(0, 0, MW, 300, 'url(#gt)') + rect(MW - 130, 0, 132, BAND_Y, 'url(#gr)'))
BASE_EL = len(s); s.append((F(K.KEEP, '#ECE8E0') + F(K.RWY.buffer(22, cap_style=2) if K.RWY.geom_type != 'Polygon' else K.RWY, '#D2CCC3') + F(K.BLD.intersection(K.KEEP), '#C4BCB2')) if HALF else '')
s.append(F(B.BASE, GRD) + F(G5, LAWNC) + F(B.OPENL, FLD) + plan_trees(B.PARK0.intersection(B.BXG).difference(K.RIV.buffer(20)), 40, 4))
s.append(F(B.HILL, '#97A15A') + plan_trees(B.HILL, 34, 9) if HALF else '')
s.append(pen.line(K.RIV, PAPER, 38) + pen.line(K.RIV, LIGHTBLUE, 25))
s += [pen.line(v, LIGHTBLUE, 11) for v in B.VAL] + [pen.line(B.CH, LIGHTBLUE, 17)]
for l, step, o_ in [(B.CH, 30, 17)] + [(v, 32, 23) for v in B.VAL]:
    for i, d in enumerate(np.arange(14, l.length, step)):
        a, b = np.array(l.interpolate(d).coords[0]), np.array(l.interpolate(min(d + 5, l.length)).coords[0]); u = (b - a) / (np.linalg.norm(b - a) + 1e-9); x, y = pt(a + np.array([-u[1], u[0]]) * o_ * (-1) ** i); s.append('<circle cx="%.1f" cy="%.1f" r="4.6" fill="%s"/>' % (x, y, TREEC))
HB_ = unary_union([BU[2], BU[3], BU[4]]); PB_ = U([blocks(q, 6)[0] if q.area > 2300 else q.buffer(-5) for k_, q in PL if not (HALF and k_ == 'sport')])
if HALF:
    gap = B.HILL.buffer(75).intersection(B.BASE).difference(unary_union([B.HILL] + [z[0].buffer(9) for z in B.R] + [q.buffer(10) for *_, q, _k in B.LK])).buffer(-9).buffer(9); s.append(F(gap, '#CDD79B') + plan_trees(gap.buffer(-5), 24, 12))
    s.append(F(GARD, '#CDD79B') + plan_trees(GARD.buffer(-4), 24, 11))
    for i in g_:                                                           # sport fields
        q = B.R[i][0]; m_ = list(q.minimum_rotated_rectangle.buffer(-12, join_style=2).exterior.coords); s.append(F(q, '#8FA35A') + poly([pt(c) for c in m_], 'none', 'stroke="%s" stroke-width="2.2"' % PAPER))
    s.append(F(translate(WORK, 4, -4), INK, .16) + F(WORK, WORKC))
s.append(F(YD, '#DADFBE') + F(translate(HB_, 4, -4), INK, .16) + F(HB_, HOMEW) + F(PUBS, GOLDL) + shadow(PB_, 6) + F(PB_, GOLD) + ('' if HALF else shadow(B.OLDB, 5) + F(B.OLDB, GOLD)) + shadow(BU[5], 7) + F(BU[5], DK5) + shadow(BU[6], 7) + F(BU[6], SHOPC))
s += [pen.line(z, GROUND, 34) + pen.line(z, '#E3A58E', 16) for *_, q, k_ in B.LK if k_ == 'c' for z in lin(q.difference(B.BASE.union(B.PARK0)))]
FENCE_EL = len(s)
if HALF: fp = [pt(c) for c in K.FENCE.intersection(K.BASE).coords]; s.append(line(fp, INK, 2.4) + line(fp, INK, 7, '0.1 17'))
s += [line([pt(c) for c in q.coords], '#E3A58E', 5) for *_, q, k_ in B.LK if k_ == 'c'] + [line([pt(c) for c in q.coords], RED, 2.6, '9 7', 'butt') for *_, q, k_ in B.LK if k_ == 'w']
s += [F(q, PAPER) + pen.line(LineString(q.exterior.coords), RED, 10) for q in B.SQ]
def icon(k_, x, y, R_=16):
    f = R_ / 17; w_ = PAPER; P_ = lambda pts: poly([(x + a * f, y + b * f) for a, b in pts], w_); Q = lambda a, b, c, d, col=w_: rect(x + a * f, y + b * f, c * f, d * f, col); D = lambda a, b, r_, col=w_: '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (x + a * f, y + b * f, r_ * f, col); Ln = lambda pts, w=2.2: line([(x + a * f, y + b * f) for a, b in pts], w_, w * f)
    bg = {'hospital': RED, 'health': RED}.get(k_, DK5); o = ['<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" stroke="%s" stroke-width="%.1f"/>' % (x, y, R_, bg, PAPER, 2.6 * f)]
    o.append({'hospital': lambda: Q(-8, -9, 4, 18) + Q(4, -9, 4, 18) + Q(-5, -2, 10, 4), 'health': lambda: Q(-2.8, -9, 5.6, 18) + Q(-9, -2.8, 18, 5.6),
              'school': lambda: P_([(0, -8), (12, -2.5), (0, 3), (-12, -2.5)]) + P_([(-6.5, 1.5), (0, 4.7), (6.5, 1.5), (6.5, 6), (0, 8.6), (-6.5, 6)]) + Ln([(10, -2), (10, 5)], 1.6),
              'nursery': lambda: Q(-9, 0, 8, 8) + Q(1, 0, 8, 8) + Q(-4, -9.5, 8, 8), 'sport': lambda: Q(-6, -1.4, 12, 2.8) + Q(-8.6, -6, 3.2, 12) + Q(5.4, -6, 3.2, 12) + Q(-11.4, -3.4, 2, 6.8) + Q(9.4, -3.4, 2, 6.8),
              'elderly': lambda: D(-2, -8, 3) + P_([(-5.5, -4), (.5, -4), (2, 2), (1, 9.5), (-1.5, 9.5), (-1.8, 4), (-4, 9.5), (-6.6, 9.5), (-4.6, 2)]) + Ln([(1, -2), (6, 1)], 2) + Ln([(6.4, .6), (6.4, 9.4)], 1.7),
              'community': lambda: ''.join(D(a, b, q) for a, b, q in ((-7, -4, 2.7), (7, -4, 2.7), (0, -6.5, 3.4))) + P_([(-11, 7), (-10, -.4), (-4.4, -.4), (-5, 7)]) + P_([(11, 7), (10, -.4), (4.4, -.4), (5, 7)]) + P_([(-3.8, 8.5), (-3.8, -2), (3.8, -2), (3.8, 8.5)]),
              'fire': lambda: '<path d="M%.1f,%.1f c%.1f,%.1f %.1f,%.1f %.1f,%.1f c%.1f,%.1f %.1f,%.1f %.1f,%.1f c%.1f,%.1f %.1f,%.1f %.1f,%.1f c%.1f,%.1f %.1f,%.1f %.1f,%.1f Z" fill="%s"/>' % (x + 1 * f, y - 11 * f, 1 * f, 6 * f, 7 * f, 7 * f, 7 * f, 13 * f, 0, 5 * f, -3.5 * f, 8 * f, -8 * f, 8 * f, -4.6 * f, 0, -8 * f, -3 * f, -8 * f, -7.6 * f, 0, -5 * f, 7 * f, -6 * f, 9 * f, -13.4 * f, w_),
              'museum': lambda: P_([(0, -10), (10, -4.5), (-10, -4.5)]) + ''.join(Q(a, -3, 2.6, 8.5) for a in (-8, -3.6, 1, 5.4)) + Q(-10, 6.4, 20, 2.6),
              'library': lambda: P_([(-10, -6.5), (-1, -4), (-1, 8), (-10, 5.5)]) + P_([(10, -6.5), (1, -4), (1, 8), (10, 5.5)]),
              'town': lambda: Q(-9.5, -1.5, 19, 10) + Q(-3, -7, 6, 6) + Ln([(0, -7), (0, -12)], 1.5) + P_([(0, -12.4), (6, -10.6), (0, -8.8)]) + ''.join(Q(a, 1, 2.4, 3.4, bg) for a in (-7.2, -1.2, 4.8)),
              'market': lambda: P_([(-9, -8), (9, -8), (11, -1.5), (-11, -1.5)]) + Q(-8.6, 0, 2, 8.5) + Q(6.6, 0, 2, 8.5) + Q(-8.6, 3, 17, 5.5)}[k_]()); return ''.join(o)
NAMES = {'hospital': 'Hospital', 'health': 'Health centre', 'school': 'School', 'nursery': 'Nursery', 'elderly': 'Elderly centre', 'community': 'Community centre', 'sport': 'Sports centre', 'fire': 'Fire station', 'museum': 'Museum', 'library': 'Library', 'town': 'Town hall', 'market': 'Market'}
if HALF:                                                                      # one walk and bike loop: river park, fence hill, metro front
    rl = K.BASE.exterior.intersection(B.PARK0.buffer(30)); rl = max(lin(rl), key=lambda q: q.length); s.append(line([pt(c) for c in rl.simplify(2).coords], RED, 2.6, '9 7', 'butt') + line([pt(c) for c in K.BASE.exterior.difference(rl.buffer(3)).intersection(K.KEEP.buffer(4)).coords] if K.BASE.exterior.difference(rl.buffer(3)).intersection(K.KEEP.buffer(4)).geom_type == 'LineString' else [], INK3, 2, '9 7', 'butt')); print('river path %.0f m' % rl.length)
else: s.append(line([pt(c) for c in K.BASE.exterior.coords], INK3, 2, '9 7', 'butt'))
s.append(rail(K.L1) + rail(NEW, new=True))
s += [stop((q.x, q.y)) for q in K.STOPS] + [stop(K.ARM)] + [stop((q.x, q.y), 13) for q in ST]
s += [icon(k_, *pt((q.x, q.y))) for k_, q in ICON]
LEG0 = len(s); s.append('<filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="22"/></filter>' + rect(-40, 1085, 570, 330, GROUND, 'opacity=".95" filter="url(#soft)"') + T(60, 1122, 'PUBLIC PLACES', 19, OXBLOOD, 'start', 700, 3) + ''.join(icon(k_, 78 + (i // 6) * 228, 1160 + (i % 6) * 43, 16) + T(106 + (i // 6) * 228, 1166 + (i % 6) * 43, n, 18, INK, 'start', 500, 0) for i, (k_, n) in enumerate(NAMES.items())))
LEG1 = len(s); s.append(on_line([pt(c) for c in K.S((441900, 4109600), (442250, 4109330), (442560, 4108960), (442950, 4108640)).coords], 'RIVER PARK', OLIVE, 21, 8, 5, '46%', (GROUND, 6)))
for n, c in (('CHURRIANA', (442650, 4111560)), ('ARMILLA', (444250, 4111330)), ('LAS GABIAS', (440920, 4109990))): s.append(T(*pt(c), n, 19, OXBLOOD, 'middle', 700, 3, (GROUND, 7)))
for n, c, an in (('SAN CAYETANO', (443745, 4110930), 'start'), ('LOS CHOPOS', (441120, 4110590), 'end')): s.append(T(*pt(c), n, 14, MET, an, 700, 1.4, (GROUND, 6)))
NAME_EL = len(s)
if HALF: b_ = pt((443770, 4109350)); s.append('<g transform="translate(%.1f %.1f) rotate(-90)">%s</g>' % (b_[0] + 4, b_[1], T(0, 0, 'AIR BASE STAYS', 19, OXBLOOD, 'middle', 700, 4)))
MAP1 = len(s); s.append(T(60, 84, 'HALF THE BASE' if HALF else 'ALL THE BASE', 27, OXBLOOD, 'start', 700, 6) + T(56, 176, 'THE METRO FRONT', 92, OXBLOOD, 'start', 700, -1.5))
sb = lambda m: 60 + m * k; y = 1462; s.append(''.join(rect(sb(a), y, (b - a) * k, 9, c, 'stroke="%s" stroke-width="1.6"' % INK) for a, b, c in ((0, 250, INK), (250, 500, PAPER), (500, 1000, INK))) + ''.join(T(sb(m), y - 12, t, 18, INK, 'middle', 600, 0) for m, t in ((0, '0'), (250, '250'), (500, '500'), (1000, '1,000 m'))))
s.append('<g transform="translate(%.0f %d)"><circle r="21" fill="none" stroke="%s" stroke-width="2.4"/><path d="M0,-32 L8,6 L0,1 L-8,6 Z" fill="%s"/></g>' % (sb(1000) + 90, y - 4, INK, INK) + T(sb(1000) + 90, y - 42, 'N', 17, INK, 'middle', 700, 0))
if HALF: s += [rect(655, y - 96 + i * 32, 24, 18, c, 'stroke="%s" stroke-width="1.4"' % INK3) + T(704, y - 81 + i * 32, n, 18, INK, 'start', 600, 0, (GROUND, 6)) for i, (n, c) in enumerate((('Work', WORKC), ('Gardens and sport', '#CDD79B')))]
for i, (t_, new_) in enumerate((('Metro, south extension', False), ('New metro front line', True))):
    yy_ = y - 24 + i * 32; s.append(line([(620, yy_), (690, yy_)], MET, 9, '19 10' if new_ else '', 'butt') + ('' if new_ else line([(624, yy_), (690, yy_)], PAPER, 3.4, '1 11')) + T(704, yy_ + 6, t_, 18, INK, 'start', 600, 0, (GROUND, 6)))
def mark(p, u, L_, t, both=True):                                                  # where a section is cut
    p, u = np.array(p, float), np.array(u, float) / np.linalg.norm(u); a, b = pt(p - u * L_), pt(p + u * L_); r = 15
    return line([a, b], INK, 3) + ''.join('<circle cx="%.1f" cy="%.1f" r="%d" fill="%s"/>' % (*q, r, INK) + T(q[0], q[1] + 7, t, 19, PAPER, 'middle', 700, 0) for q in ((a, b) if both else (b,)))
e0 = B.EDGE.interpolate(1270); e1 = B.EDGE.interpolate(1280); nv = (e1.y - e0.y, -(e1.x - e0.x)); m0 = (e0.x + nv[0] * 2, e0.y + nv[1] * 2)
if HALF: f0 = K.FENCE.interpolate(K.FENCE.project(Point(443380, 4108880))); s.append(mark(m0, nv, 105, '1') + mark((f0.x - 75, f0.y), (1, 0), 130, '2') + mark(B.M4.interpolate(.74, normalized=True).coords[0], (1, -.05), 84, 'A', False) + mark((443010, 4110020), (1, 0), 55, 'B', False) + mark(B.LK[5][2].interpolate(620).coords[0], (.55, .83), 95, 'C', False))
else: s.append(mark(m0, nv, 150, '1') + mark(B.M4.interpolate(.72, normalized=True).coords[0], (1, -.05), 125, 'A', False) + mark((443340, 4109700), (1, 0), 95, 'B', False) + mark(B.LK[5][2].interpolate(620).coords[0], (.55, .83), 95, 'C', False))

# ================================================================ layers
LX = 1418; s.append(T(LX, 84, 'BUILDING PRINCIPLES' if HALF else 'LAYERS', 27, OXBLOOD, 'start', 700, 6))
class Ob:
    def __init__(o, x, y): o.x, o.y, o.k = x, y, .13
    def p(o, c): u, v = c[0] - 441400, 4110850 - c[1]; return o.x + u * .118 + (2800 - v) * .022, o.y + v * .062 + u * .006
    d, fill, line = K.Pen.d, K.Pen.fill, K.Pen.line
BS = B.BASE; clip = lambda g_: g_.intersection(BS.buffer(60))
LAY = LAY0 = [('METRO', 'three new stations', MET, lambda o: o.line(NEW, MET, 34, '60 26') + ''.join('<circle cx="%.1f" cy="%.1f" r="6" fill="%s" stroke="%s" stroke-width="3.5"/>' % (*o.p((q.x, q.y)), PAPER, MET) for q in ST)),
       ('SHOPPING FRONT', '4 floors, shops below', SHOPC, lambda o: o.fill(BU[6], SHOPC)),
       ('MAIN STREET', '5 floors, shops below', DK5, lambda o: o.fill(BU[5], DK5)),
       ('HOMES', '4, 3 and 2 floors', None, lambda o: o.fill(BU[2], '#D9D3CA') + o.fill(BU[3], '#B5ADA3') + o.fill(BU[4], '#8A8178')),
       ('GREEN AND WATER', 'river park, valleys, fence hill' if HALF else 'river park, valleys, channel', LAWNC, lambda o: o.fill(clip(G5), '#A9B277') + o.fill(B.OPENL, FLD) + ''.join(o.line(v, MET, 12) for v in B.VAL + [B.CH, clip(K.RIV)])),
       ('PUBLIC PLACES', 'health, schools, culture', GOLD, lambda o: ('' if HALF else o.fill(B.OLDB, GOLD)) + o.fill(PUBS, GOLD) + o.fill(U(B.SQ), RED))]
if HALF:
    hts = lambda o: o.fill(BU[2], '#E9B9AC') + o.fill(BU[3], '#D0806F') + o.fill(BU[4], '#A83E38') + o.fill(BU[6], '#A83E38') + o.fill(BU[5], DK5)
    LAY = [('METRO AND SHOPS', 'on the edge of Churriana', SHOPC, lambda o: o.fill(BU[6], SHOPC) + LAY0[0][3](o)),
           ('THE STREETS GO ON', 'from the towns to the river', '#D98F77', lambda o: ''.join(o.line(q, '#D98F77', 26) for *_, q, k_ in B.LK if k_ == 'c') + ''.join(o.line(q, '#D98F77', 13) for q in B.OPEN if q.distance(BS) < 5) + o.fill(U(B.SQ), RED)),
           ('HIGHER FAR AWAY', '2 floors by the base, up to 5', DK5, hts),
           ('A HILL STOPS NOISE', 'work behind it, then homes', '#97A15A', lambda o: o.fill(B.HILL, '#97A15A') + o.fill(WORK, WORKC) + o.fill(GARD, '#CDD79B') + o.line(K.FENCE.intersection(K.BASE), INK, 12)),
           ('THE PARK GOES ON', 'with one walk and bike loop', LAWNC, lambda o: o.fill(clip(G5), '#A9B277') + o.fill(B.OPENL, FLD) + ''.join(o.line(v, MET, 12) for v in B.VAL + [B.CH, clip(K.RIV)])),
           ('DAILY LIFE NEARBY', 'school and health in 10 min', GOLD, lambda o: o.fill(PUBS, GOLD) + o.fill(U(B.SQ), RED))]
for i, (n, sub, c, f) in enumerate(LAY):
    y = 116 + i * 232; o = Ob(LX + 4, y); s.append(o.fill(translate(BS, 20, -50), INK, .13) + o.fill(BS, '#FFFFFF') + f(o) + o.fill(BS, 'none', 1, OXBLOOD, 12))
    if i: s.append(line([(LX + 380, y - 20), (LX + 640, y - 20)], '#CFC8BE', 1.6, '2 7'))
    x = LX + 392; s.append((rect(x, y + 52, 30, 30, c) if c else ''.join(rect(x + j * 10, y + 52, 10, 30, q) for j, q in enumerate(('#8A8178', '#B5ADA3', '#D9D3CA')))) + T(x + 44, y + 75, n, 20, INK, 'start', 700, 1.4) + T(x + 44, y + 100, sub, 17, INK3, 'start', 500, 0))

# ================================================================ the front, seen from above
RX = 2130; s.append(rect(RX - 40, 0, W - RX + 40, H, PAPER) + rect(0, BAND_Y, W, H - BAND_Y, PAPER) + T(RX, 84, 'THE SHOPPING FRONT', 27, OXBLOOD, 'start', 700, 6))
YT = 35; C.kk = kk = 9.35; C.ox, C.oy = RX + YT * .866 * kk + 6, 236; LEN = 62; o = []; fl = lambda y0, y1, f, x0=0, x1=LEN: flat(y0, y1, f, x0, x1)
o.append(q4((0, YT, 0), (LEN, YT, 0), (LEN, YT, -1.6), (0, YT, -1.6), '#C9AFA5') + q4((LEN, 0, 0), (LEN, YT, 0), (LEN, YT, -1.6), (LEN, 0, -1.6), '#B2958A'))
# across, from the shops: walking 5.5, bikes 2.5, platform 3, metro 7, platform 3, green 3
o.append(fl(0, YT, '#EFD9CF') + fl(15.7, 17.8, '#B4524A') + ''.join(fl(16.7, 16.8, PAPER, a, a + 1.5) for a in np.arange(1, LEN, 4)) + fl(21, 28, '#C5CA98') + fl(31, 34.6, '#C9CC9E') + ''.join(fl(a, a + .16, INK3) for a in (22.1, 23.5, 25.5, 26.9)))
o.append(fl(18.2, 21, '#DCC5BA', 14, 48) + fl(28, 30.8, '#DCC5BA', 14, 48) + ''.join(fl(21.2 + i * 1.02, 21.8 + i * 1.02, PAPER, 51.5, 55) for i in range(7)))
for x0, x1, h in ((0, 15, 13), (15, 31, 13), (31, 47, 13), (47, 62, 13)):
    o.append(q4((x0, 0, h), (x1, 0, h), (x1, 10, h), (x0, 10, h), '#FBFAF7', 'stroke="%s" stroke-width="2.4" stroke-linejoin="round"' % RED) + q4((x1, 0, 0), (x1, 10, 0), (x1, 10, h), (x1, 0, h), '#DDD3CC') + q4((x0, 10, 0), (x1, 10, 0), (x1, 10, h), (x0, 10, h), '#F1EAE4' if x0 in (0, 31) else '#EBDDD3'))
    o.append(q4((x0, 10, h - .7), (x1, 10, h - .7), (x1, 10, h), (x0, 10, h), RED) + q4((x1, 0, h - .7), (x1, 10, h - .7), (x1, 10, h), (x1, 0, h), '#7E2322') + q4((x0 + .5, 10, .2), (x1 - .5, 10, .2), (x1 - .5, 10, 3), (x0 + .5, 10, 3), '#7D949F') + ''.join(q4((a, 10, .2), (a + .25, 10, .2), (a + .25, 10, 3), (a, 10, 3), INK3) for a in np.arange(x0 + 2.5, x1 - 1, 2.6)))
    n = int((x1 - x0) / 2.9); mm = (x1 - x0) / n
    for z in (4.4, 7.3, 10.1):
        for i in range(n):
            a = x0 + mm * i + mm * .28; o.append(q4((a, 10, z), (a + mm * .44, 10, z), (a + mm * .44, 10, z + 1.75), (a, 10, z + 1.75), '#8FA3AC') + (q4((a - .3, 10.7, z - .2), (a + mm * .44 + .3, 10.7, z - .2), (a + mm * .44 + .3, 10.7, z + .7), (a - .3, 10.7, z + .7), 'none', 'stroke="%s" stroke-width="1.3"' % INK3) if (i + int(z)) % 2 == 0 else ''))
        if x1 == LEN: o += [q4((x1, b, z), (x1, b + 1.7, z), (x1, b + 1.7, z + 1.75), (x1, b, z + 1.75), '#8395A0') for b in (2, 5.4)]
    na = int(x1 - x0 - .6)
    for i in range(na):
        a = x0 + .3 + i * (x1 - x0 - .6) / na; b = a + (x1 - x0 - .6) / na; o.append(q4((a, 10, 3.6), (b, 10, 3.6), (b, 12.2, 2.7), (a, 12.2, 2.7), RED if i % 2 == 0 else PAPER) + q4((a, 12.2, 2.7), (b, 12.2, 2.7), (b, 12.2, 2.35), (a, 12.2, 2.35), '#7E2322' if i % 2 == 0 else '#E5DDD5'))
def tram(x, y, n=3):
    r_ = []; L_ = 9.2
    for i in range(n):
        a = x + i * (L_ + .35); r_.append(ibox(a, a + L_, y, y + 2.4, .35, 3.4, '#FFFFFF', '#F6F5F0', '#E2DAD3') + q4((a, y + 2.4, .35), (a + L_, y + 2.4, .35), (a + L_, y + 2.4, 1.15), (a, y + 2.4, 1.15), RED) + q4((a + .4, y + 2.4, 1.6), (a + L_ - .4, y + 2.4, 1.6), (a + L_ - .4, y + 2.4, 2.9), (a + .4, y + 2.4, 2.9), '#4A5F6B') + ''.join(q4((a + z, y + 2.4, .5), (a + z + 1.2, y + 2.4, .5), (a + z + 1.2, y + 2.4, 2.9), (a + z, y + 2.4, 2.9), '#5D7482', 'stroke="%s" stroke-width="1.2"' % PAPER) for z in (2, 6)))
    e_ = x + n * (L_ + .35) - .35; r_.append(q4((e_, y + .2, 1.4), (e_, y + 2.2, 1.4), (e_, y + 2.2, 3), (e_, y + .2, 3), '#3E4B53') + q4((e_, y, .35), (e_, y + 2.4, .35), (e_, y + 2.4, 1.1), (e_, y, 1.1), RED)); return ''.join(r_)
def shelter(x, y): return ''.join(line([I(a, y, 0), I(a, y, 2.8)], RED, 3) for a in (x + .4, x + 7.6)) + q4((x + .4, y, .6), (x + 7.6, y, .6), (x + 7.6, y, 2.3), (x + .4, y, 2.3), '#DCE5E9', 'opacity=".75"') + q4((x, y - .5, 3), (x + 8, y - .5, 3), (x + 8, y + 1.5, 2.8), (x, y + 1.5, 2.8), RED) + q4((x, y + 1.5, 2.8), (x + 8, y + 1.5, 2.8), (x + 8, y + 1.5, 2.55), (x, y + 1.5, 2.55), '#7E2322')
ps = kk * 1.95 / 100; items = []; add = lambda x, y, sv: items.append((x * .35 + y, sv)); tops = [RED, BLUEDEEP, CHART, PAPER, OXBLOOD, KHAKI]
at = lambda fn, x, y, sc=ps, **kw: fn(*I(x, y), sc, **kw)
def put(y, sv): items.append((y, sv))
for i, x in enumerate((4, 12, 24, 36, 50, 59)): put(15.3, vtree(*I(x, 15.3), 6.6 * kk, i))
for i, x in enumerate((3, 9.5, 19.5, 29, 33, 41, 46, 55)): put(13.2 + (i % 3) * .5, at(person, x, 13.2 + (i % 3) * .5, top=tops[i % 6], skin=i, hair=i, hs=('long', 'short', 'bun')[i % 3], flip=i % 2 == 1))
for i, x in enumerate((15.5, 27, 44, 53)):
    a, b = I(x, 13.4); put(13.45, line([(a, b), (a, b - 21)], INK3, 1.6) + poly([(a - 14, b - 19), (a, b - 28), (a + 14, b - 19)], (RED, PAPER, RED, PAPER)[i]) + line([(a - 6, b - 7), (a + 6, b - 7)], BURG, 2.4) + at(person, x - .8, 13.0, ps * .95, pose='sit', top=tops[i + 1], skin=i + 2) + at(person, x + 1, 13.8, ps * .95, pose='sit', top=tops[i + 2], skin=i, flip=True))
put(16.9, at(cyclist, 21, 17, ps * .95, top=RED, frame=INK)); put(16.9, at(cyclist, 46, 17, ps * .95))
put(18.6, shelter(18, 18.7)); put(18.6, shelter(36, 18.7))
for i, x in enumerate((17, 28.5, 31, 34, 46)): put(20.2, at(person, x, 20.2, top=tops[(i + 1) % 6], skin=i, hs=('short', 'long')[i % 2]))
put(23, tram(1, 21.6)); put(26, tram(30.5, 25))
put(29.5, shelter(24, 29.6)); put(29.9, at(person, 21, 30.2, top=RED, hs='long', dress=True)); put(29.9, at(person, 40, 30.2, top=CHART, skin=3))
for i, x in enumerate((4, 13, 36, 46, 57)): put(33, vtree(*I(x, 33), 6.2 * kk, i + 1)); put(33.1, shrub(*I(x + 3, 33.2), 17, i))
s += o + [v for _, v in sorted(items, key=lambda q: q[0])]

# ================================================================ street sections A, B, C at one scale
M = 26; pp = M * 1.72 / 100; GA = 1062; s.append(T(RX, 790, 'STREET SECTIONS', 27, OXBLOOD, 'start', 700, 6)); bw = (830 - 20 * M) / 2; xa = RX + bw
def letter(x, y, t): return '<circle cx="%.1f" cy="%.1f" r="15" fill="%s"/>' % (x, y - 7, INK) + T(x, y, t, 19, PAPER, 'middle', 700, 0)
def cutc(x, w, h, right, c, y=None, shops=True): return cut(x, y, w, h, M, right, shops) + rect(x, y - h, w, 9, c)
s.append(cutc(RX, bw, 9 * M, False, DK5, GA) + cutc(xa + 20 * M, bw, 9 * M, True, DK5, GA)); g = lambda m: xa + m * M
def brk(x, w, yt): n = 9; return poly([(x - 2, yt - 16), (x + w + 2, yt - 16)] + [(x + w + 2 - i * (w + 4) / n, yt + (14 if i % 2 else 2)) for i in range(n + 1)], PAPER) + line([(x + w - i * w / n, yt + (14 if i % 2 else 2)) for i in range(n + 1)], INK3, 2) + T(x + w / 2, yt + 44, '5 floors', 18, INK, 'middle', 600, 0)
s.append(brk(RX, bw, GA - 9 * M) + brk(xa + 20 * M, bw, GA - 9 * M))
s.append(vtree(g(5.2), GA, 7.4 * M, 0) + vtree(g(14.8), GA, 7.4 * M, 1) + shrub(g(4.7), GA, 26, 0) + shrub(g(15.3), GA, 26, 1) + lamp(g(6.3), GA, M) + lamp(g(13.7), GA, M, -1) + bus_f(g(8.25), GA, M) + car_f(g(11.75), GA, M))
s.append(person(g(.9), GA, pp, top=RED, hs='long', dress=True) + person(g(1.9), GA, pp, top=BLUEDEEP, bag=RED, skin=2, flip=True) + person(g(3.1), GA, pp, top=CHART, skin=1, hair=1) + person(g(17.2), GA, pp, top=KHAKI, bottom=BURG, skin=4, hs='bun') + stroller(g(18.3), GA, pp, True, top=RED, skin=3))
s.append(line([(RX, GA), (RX + 830, GA)], INK, 3, cap='butt') + strip_(xa, GA + 6, M, [(4, 'walk'), (2.5, 'green'), (3.5, 'road'), (3.5, 'road'), (2.5, 'green'), (4, 'walk')], 19) + dim(xa, xa + 20 * M, GA + 62, '20.0 m') + letter(RX + 290, GA + 102, 'A') + T(RX + 430, GA + 102, 'MAIN STREET', 20, INK, 'middle', 700, 1.6))
GB = 1398; bw = (398 - 12 * M) / 2
for j, (nm, x) in enumerate((('HOMES STREET', RX), ('WALK AND BIKE', RX + 432))):
    xa = x + bw; g = lambda m: xa + m * M; s.append(cutc(x, bw, 6.6 * M, False, '#B5ADA3', GB, False) + cutc(xa + 12 * M, bw, 6.6 * M, True, '#B5ADA3', GB, False))
    if j == 0: s.append(vtree(g(2.1), GB, 6 * M, 2) + vtree(g(9.9), GB, 6 * M, 0) + car_f(g(4.5), GB, M, BLUEDEEP) + car_f(g(7.5), GB, M, CHART) + person(g(.8), GB, pp, top=BLUEDEEP, skin=1) + person(g(11.2), GB, pp, top=RED, hs='long', skin=3, flip=True) + dog(g(10.5), GB, pp * 1.1, True))
    else: s.append(vtree(g(2.7), GB, 6 * M, 1) + vtree(g(9.3), GB, 6 * M, 2) + cyclist(g(5.1), GB, pp) + child(g(7.2), GB, pp, top=RED, skin=2) + person(g(7.9), GB, pp, top=CHART, hs='long', dress=True, skin=2) + person(g(.9), GB, pp, top=OXBLOOD, cup=True) + person(g(11), GB, pp, top=BLUEDEEP, skin=4, flip=True))
    s.append(line([(x, GB), (x + 398, GB)], INK, 3, cap='butt') + strip_(xa, GB + 6, M, [(3, 'walk'), (3, 'road'), (3, 'road'), (3, 'walk')] if j == 0 else [(3, 'walk'), (6, 'green'), (3, 'walk')], 19) + dim(xa, xa + 12 * M, GB + 62, '12.0 m') + letter(x + 92, GB + 102, 'BC'[j]) + T(x + 214, GB + 102, nm, 20, INK, 'middle', 700, 1.6))

# ================================================================ section 1, across the front (north on the left)
G, m = 1976, 31.6; pp = m * 1.72 / 100; s.append(line([(60, BAND_Y + 8), (W - 60, BAND_Y + 8)], RED, 3) + '<circle cx="75" cy="%d" r="17" fill="%s"/>' % (BAND_Y + 52, INK) + T(75, BAND_Y + 60, '1', 21, PAPER, 'middle', 700, 0) + T(108, BAND_Y + 62, 'THE METRO FRONT', 27, OXBLOOD, 'start', 700, 6))
x0 = 60; hw = 7.2; xs_ = x0 + hw * m; xf = xs_ + 30 * m; g = lambda a: xf + a * m                              # house of today, 30 m, then the fence line = 0
def house(x, w, h, right):
    o = [rect(x, G - h, w, h, '#E4DED6'), poly([(x - 8, G - h), (x + w + 8, G - h), (x + w * .5, G - h - 1.7 * m)], '#BDB3A8')]
    o += [rect(x + w * a, G - z * m, .95 * m, 1.3 * m, '#A9B7BD', 'stroke="%s" stroke-width="2"' % PAPER) for a in (.14, .44, .74) for z in (5.3, 2.4)]; return ''.join(o)
s.append(house(x0, hw * m, 6 * m, False) + vtree(g(-26.5), G, 5.6 * m, 2) + shrub(g(-28.3), G, 44, 1) + shrub(g(-24.6), G, 40, 0) + vtree(g(-18.6), G, 6 * m, 0))
s.append(car_f(g(-12.9), G, m, '#A9C0CB') + car_f(g(-9.2), G, m, RED) + person(g(-21.5), G, pp, top=BLUEDEEP, skin=1, bag=RED) + person(g(-16.6), G, pp, top=CHART, skin=3, hs='long', dress=True) + dog(g(-15.7), G, pp * 1.1, True) + person(g(-5), G, pp, True, top=OXBLOOD, skin=2) + vtree(g(-3), G, 5.4 * m, 1))
def tram2(x):                                                                       # the tram of the civic board, at this scale
    C.G, C.m = G, m; r_ = tram_f(x); return r_
s.append(vtree(g(1.5), G, 7.2 * m, 0) + shrub(g(2.4), G, 34, 0) + tram2(g(7.85)) + tram2(g(11.15)) + line([(g(6), G - 4.9 * m), (g(13), G - 4.9 * m)], INK3, 1.4))
for d, a0 in ((1, 3.85), (-1, 15.15)):
    X = lambda a: g(a0) + d * a * m
    s.append(rect(min(X(0), X(2.1)), G - .3 * m, 2.1 * m, .3 * m, '#D9C4BA') + rect(min(X(2.0), X(2.1)), G - .3 * m, .1 * m, .3 * m, RED) + rect(min(X(.2), X(.32)), G - 3.1 * m, .12 * m, 2.8 * m, RED) + rect(min(X(.32), X(1)), G - 2.5 * m, .68 * m, 1.9 * m, '#DCE5E9', 'opacity=".8"') + poly([(X(-.15), G - 3.15 * m), (X(2.0), G - 3.6 * m), (X(2.0), G - 3.42 * m), (X(-.15), G - 2.95 * m)], RED) + person(X(1.35), G - .3 * m, pp * .97, d < 0, 'stand', top=(RED, BLUEDEEP)[d < 0], hs=('long', 'short')[d < 0], dress=d > 0, skin=1 + (d < 0) * 3))
s.append(cyclist(g(17.2), G, pp, frame=INK, top=RED, skin=3) + vtree(g(18.9), G, 7.2 * m, 2) + person(g(19.9), G, pp, top=CHART, skin=4, hs='bun') + person(g(21), G, pp, True, top=BLUEDEEP, skin=2, bag=RED) + stroller(g(22.6), G, pp, True, top=OXBLOOD, skin=1))
def front(x, w, y=G):                                                               # the shop building, cut: rooms, people and furniture on four floors
    zs = [0, 4, 7.1, 10.2, 13.2]; o = [rect(x, y - zs[-1] * m, w, zs[-1] * m, '#F3E9E2')]
    for i in range(4):
        z0, z1 = zs[i], zs[i + 1]; o += [rect(x, y - z1 * m, w, 6, DK5 if i < 3 else RED), rect(x, y - z1 * m + 8, 6, (z1 - z0) * m - 8, LIGHTBLUE if i == 0 else DK5), rect(x + w - 6, y - z1 * m + 6, 6, (z1 - z0) * m - 6, DK5)]
        if i: o += [rect(x, y - z0 * m - 2.3 * m, 6, 1.7 * m, LIGHTBLUE), rect(x + w - 6, y - z0 * m - 2.3 * m, 6, 1.7 * m, LIGHTBLUE), rect(x + w * .5 - 2, y - z1 * m, 4, (z1 - z0) * m, DK5), rect(x - 1.1 * m, y - z0 * m - 4, 1.1 * m, 5, DK5), line([(x - 1.1 * m, y - z0 * m - 4), (x - 1.1 * m, y - z0 * m - 1.05 * m), (x, y - z0 * m - 1.05 * m)], INK3, 2)]
    o.append(rect(x, y - zs[-1] * m, w, 10, RED) + poly([(x, y - 3.7 * m), (x - 1.9 * m, y - 2.9 * m), (x - 1.9 * m, y - 2.6 * m), (x, y - 3.4 * m)], RED))
    o.append(''.join(rect(x + (4.6 + j * 2.2) * m, y - 2.4 * m, 1.7 * m, 2.4 * m, '#DDBFB2') + ''.join(rect(x + (4.6 + j * 2.2) * m, y - z * m, 1.7 * m, 3, DK5) for z in (.8, 1.6, 2.4)) + ''.join(rect(x + (4.7 + j * 2.2 + a) * m, y - (z + .45) * m, .25 * m, .42 * m, c) for z in (.03, .85, 1.65) for a, c in ((0, RED), (.4, CHART), (.8, BLUEDEEP), (1.2, KHAKI))) for j in range(3)))
    o.append(rect(x + 1.6 * m, y - 1.05 * m, 1.7 * m, 1.05 * m, DK5) + person(x + 1.1 * m, y, pp, top=RED, skin=2, hs='long', dress=True) + person(x + 3.8 * m, y, pp, True, 'stand', top=KHAKI, skin=1))
    for i, (a, t, sk) in enumerate(((2.2, BLUEDEEP, 1), (9.4, RED, 3), (3.4, CHART, 4), (8.4, OXBLOOD, 0), (2.4, KHAKI, 2), (10, BLUEDEEP, 1))):
        z = zs[1 + i // 2]; b = 4.3 if a < 6 else 7.2; o.append(person(x + a * m, y - z * m, pp, i % 2 == 1, 'stand', top=t, skin=sk, hs=('long', 'short', 'bun')[i % 3]) + rect(x + b * m, y - z * m - .5 * m, 1.5 * m, .5 * m, ('#B9C7CE', '#D59A8E', '#C9CC9E')[i % 3], 'rx="4"') + rect(x + b * m, y - z * m - .95 * m, .35 * m, .95 * m, ('#B9C7CE', '#D59A8E', '#C9CC9E')[i % 3], 'rx="4"'))
    return ''.join(o)
fw = 13; s.append(front(g(24), fw * m)); yx = 24 + fw
s.append(vtree(g(yx + 3.2), G, 6.4 * m, 1) + shrub(g(yx + 1.4), G, 40, 0) + child(g(yx + 5.6), G, pp, top=RED, skin=2) + child(g(yx + 6.8), G, pp, top=CHART, skin=4, flip=True) + person(g(yx + 8.2), G, pp, top=BLUEDEEP, skin=1, hs='bun') + vtree(g(yx + 10.6), G, 5.8 * m, 2))
xe = W - 60; s.append(line([(60, G), (xe, G)], INK, 3.4, cap='butt') + line([(xf, G + 4), (xf, G - 8.2 * m)], INK3, 2.4, '10 8', 'butt') + T(xf, G - 8.2 * m - 12, 'FENCE TODAY', 17, INK3, 'middle', 700, 1))
s.append(strip_(xf, G + 6, m, [(3, 'green', 'Trees'), (3, 'green', 'Platform'), (7, 'rail', 'Metro, two tracks'), (3, 'green', 'Platform'), (2.5, 'bike', 'Bikes'), (5.5, 'walk', 'Walking, cafés')], 23, True) + dim(xf, g(24), G + 104, '24.0 m', 20))
def lab(xc, t): return rect(xc - 20, G + 18, 40, 5, INK3) + T(xc, G + 54, t, 21, INK, 'middle', 700, 2)
s.append(lab(x0 + hw * m / 2, 'CHURRIANA') + lab(g(-11), 'STREET TODAY') + rect(g(24), G + 6, fw * m, 5, SHOPC) + T(g(24 + fw / 2), G + 54, 'SHOPS, HOMES ABOVE', 21, INK, 'middle', 700, 2) + lab(g(yx) + (xe - g(yx)) / 2, 'COURTYARD'))
if HALF:                                                                      # section 2: from the homes to the fence, under the flight ceiling measured along the cut
    G2 = 2424; Y2 = 2116; s.append(line([(60, Y2), (W - 60, Y2)], RED, 3) + '<circle cx="75" cy="%d" r="17" fill="%s"/>' % (Y2 + 44, INK) + T(75, Y2 + 52, '2', 21, PAPER, 'middle', 700, 0) + T(108, Y2 + 54, 'HIGHER WHEN FARTHER FROM THE FENCE', 27, OXBLOOD, 'start', 700, 6))
    TOT = 206; n_ = (W - 120) / TOT; X_ = lambda a: 60 + a * n_; pq = pp * n_ / m * 1.12; FX = 186                      # FX: the fence, metres from the left end
    # west to east: yard 8, homes 3 floors 12, street 12, homes 2 floors 11, yard 20, homes 2 floors 11, street 12, work 26, street 12, hill 62, fence
    e_ = [0]
    for w_ in (8, 12, 12, 11, 20, 11, 12, 26, 12, 62): e_.append(e_[-1] + w_)
    assert e_[-1] == FX
    cl = lambda a: B.ceil_(f0.x - (FX - a), f0.y)                                 # allowed height above the ground at this distance
    cp = [(a, cl(a)) for a in range(0, FX + 1, 20)]; print('ceiling along section 2', [round(v, 1) for _, v in cp])
    s.append(line([(X_(a), G2 - v * n_) for a, v in cp], BLUEDEEP, 3, '13 9', 'butt') + T(X_(52), G2 - cl(52) * n_ - 16, 'FLIGHT CEILING', 19, BLUEDEEP, 'middle', 700, 2))
    def house(a, w, fl, roof, k_=0):
        h_ = {3: 10.5, 2: 7.5}[fl]; assert h_ < min(cl(a), cl(a + w)); o = [rect(X_(a), G2 - h_ * n_, w * n_, h_ * n_, '#EFE3DC'), rect(X_(a) - 4, G2 - h_ * n_ - 3, w * n_ + 8, 8, roof)]
        for z in range(fl):
            y0 = G2 - (z * 3.2 + .3) * n_; o.append(rect(X_(a), y0 - 3.1 * n_, w * n_, 3.5, OXBLOOD) if z < fl - 1 else '')
            for j, wx in enumerate(np.linspace(a + 1.6, a + w - 3.0, 3 if w < 20 else 6)): o.append(rect(X_(wx), y0 - 2.5 * n_, 1.4 * n_, 1.7 * n_, LIGHTBLUE) if (j + z + k_) % 3 else person(X_(wx + .7), y0, pq, j % 2 == 0, 'stand', top=(RED, BLUEDEEP, CHART)[(j + z) % 3], skin=(j + 2 * z + k_) % 5, hs=('long', 'short', 'bun')[(j + z) % 3]))
        return ''.join(o)
    s.append(house(e_[1], 12, 3, '#8A8178') + house(e_[3], 11, 2, '#B5ADA3', 1) + house(e_[5], 11, 2, '#B5ADA3', 2) + house(e_[7], 26, 2, WORKC, 1))
    for a in (e_[2], e_[6], e_[8]): s.append(vtree(X_(a + 1.6), G2, 5.4 * n_, int(a) % 3) + person(X_(a + 2.6), G2, pq, a > 60, top=RED if a > 60 else CHART, skin=2, hs='long') + car_f(X_(a + 5.6), G2, n_, BLUEDEEP if a < 90 else CHART) + car_f(X_(a + 8.4), G2, n_, RED))
    s.append(vtree(X_(3.5), G2, 6 * n_, 1) + vtree(X_(e_[4] + 4), G2, 5.6 * n_, 0) + vtree(X_(e_[4] + 15.5), G2, 6 * n_, 2) + child(X_(e_[4] + 8), G2, pq, top=RED, skin=2) + child(X_(e_[4] + 9.4), G2, pq, top=CHART, skin=4, flip=True) + person(X_(e_[4] + 11.4), G2, pq, top=BLUEDEEP, skin=1, hs='bun'))
    HP = [(0, 0), (6, .35), (15, 1.9), (24, 4.2), (31, 5), (38, 4.5), (49, 1.9), (57, .3), (62, 0)]; hb = lambda a: float(np.interp(a, HX, HY)); hc = list(K.S(*[(a * 10, z * 10) for a, z in HP]).coords); HX, HY = [c[0] / 10 for c in hc], [max(0, c[1] / 10) for c in hc]; h0 = e_[9]
    s.append(poly([(X_(h0 + a), G2 - z * n_) for a, z in zip(HX, HY)], '#A4A765'))
    for i, (a, z) in enumerate(((3, 4.6), (8, 4.8), (13, 4.6), (18, 4.2), (46, 4), (51, 4.4), (56, 4.4))): assert hb(a) + z < cl(h0 + a); s.append(vtree(X_(h0 + a), G2 - hb(a) * n_ + 2, z * n_, i))
    s += [shrub(X_(h0 + a), G2 - hb(a) * n_ + 2, 24, i) for i, a in enumerate((21.5, 25, 38.5, 42))]
    s.append(cyclist(X_(h0 + 28.6), G2 - hb(28.6) * n_, pq, frame=INK, top=RED) + person(X_(h0 + 31.4), G2 - hb(31.4) * n_, pq, top=BLUEDEEP, skin=3) + person(X_(h0 + 32.6), G2 - hb(32.6) * n_, pq, top=CHART, hs='long', dress=True, skin=1) + stroller(X_(h0 + 35), G2 - hb(35) * n_, pq, True, top=OXBLOOD, skin=2))
    for i in range(3): x = X_(FX + .5) + i * 11; s.append(line([(x, G2), (x, G2 - 3 * n_), (x - 6, G2 - 3.5 * n_)], RED, 3))
    if os.environ.get('BASE_CUT'):
        im = Image.open(os.environ['BASE_CUT']); b = io.BytesIO(); im.save(b, 'PNG'); x = X_(FX + 4.5); w = W - 60 - x; h = w * im.height / im.width; s.append('<image href="data:image/png;base64,%s" x="%.1f" y="%.1f" width="%.1f" height="%.1f"/>' % (base64.b64encode(b.getvalue()).decode(), x, G2 - h + 2, w, h))
    s.append(line([(60, G2), (xe, G2)], INK, 3.4, cap='butt'))
    for a, b_, k_, t_ in ((e_[2], e_[3], 'walk', '12 m'), (e_[6], e_[7], 'walk', '12 m'), (e_[8], e_[9], 'walk', '12 m'), (e_[9], e_[10], 'green', '62 m')): s.append(rect(X_(a), G2 + 6, (b_ - a) * n_, 30, SWC[k_]) + T(X_((a + b_) / 2), G2 + 28, t_, 19, INK, 'middle', 700, 0))
    s += [T(X_(a), G2 + 66, t_, 20, INK, 'middle', 700, 2) for a, t_ in ((e_[1] + 6, '3 FLOORS'), ((e_[3] + e_[6]) / 2, 'HOMES, 2 FLOORS'), (e_[7] + 13, 'WORK'), (h0 + 31, 'GREEN HILL'), (FX + 1.4, 'FENCE'), (FX + 12.8, 'AIR BASE'))]
SVG = ''.join(s); open(os.path.join(OUT, 'front.svg'), 'w').write('<svg width="%d" height="%d" viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" style="font-family:\'IBM Plex Sans\',sans-serif">%s</svg>' % (W, H, W, H, SVG.replace('<image href', '<image xlink:href').replace('<textPath href', '<textPath xlink:href')))
open(os.path.join(OUT, 'front.html'), 'w').write('<!doctype html><html><head><meta charset="utf-8"><style>%s*{margin:0;padding:0}body{width:%dpx;height:%dpx;overflow:hidden}@page{size:%dpx %dpx;margin:0}</style></head><body><svg width="%d" height="%d" viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg" style="font-family:Plex,sans-serif;display:block">%s</svg></body></html>' % (CSS, W, H, W, H, W, H, W, H, SVG))
