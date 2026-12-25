"""Unit 03, urban skeleton 1:5,000, whole base, laid out by the rules of Berlin Adlershof (owner, 25 Dec 2026): one big open heart with a clear edge, one curved
main street from the station, a grid of small blocks with many kinds of building. The heart is fields, not a park. DRAFT.
usage: CEIL=<ceil.npz> skeleton_berlin.py <step6.html> <out dir>; writes skeleton_berlin.html, A1 landscape, 1 px = 1 m"""
import os
_f = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'skeleton_fields.py')).read(); exec(_f[_f.index('import os'):_f.index('# ---- the built part')])
def _take(a, b): return _f[_f.index(a):_f.index(b, _f.index(a))]
exec(_take('def plots(', 'near = '))
def trees(area, st): x0, y0, x1, y1 = area.bounds; a = area.buffer(-6); return [(x, y) for i in range(int((x1 - x0) / st) + 1) for j in range(int((y1 - y0) / st) + 1) for x, y in [(x0 + 8 + i * st, y0 + 8 + j * st)] if a.contains(Point(x, y))]
camp = unary_union([U(HG).buffer(75).buffer(-50), U([g for g in HG if g.centroid.y > 4110130]).convex_hull.buffer(10)])
WORK, SHOPF, FOOD = '#7C6CA8', '#54457D', '#C98A1B'; rnd = random.Random(11)
def strip_(line, d0, d1, step, gap):                                                                                  # plots along a town edge, on its west side
    out = []; d = 0
    while d + step - gap <= line.length:
        a, b = line.interpolate(d), line.interpolate(d + step - gap); vx, vy = b.x - a.x, b.y - a.y; L = math.hypot(vx, vy); nx, ny = vy / L, -vx / L
        out.append(Polygon([(a.x + nx * d0, a.y + ny * d0), (b.x + nx * d0, b.y + ny * d0), (b.x + nx * d1, b.y + ny * d1), (a.x + nx * d1, a.y + ny * d1)])); d += step
    return out
def smooth(p, n=4):
    for _ in range(n): p = [p[0]] + [q for a, b in zip(p, p[1:]) for q in ((a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25), (a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75))] + [p[-1]]
    return LineString(p)
# ---- the grid lies along the Churriana edge; two of its streets pass the two north stops of the train
G0, AN = (443156, 4110404), math.radians(12.65); PU, PV, ST = 142, 118.8, 15; cu, su = math.cos(AN), math.sin(AN)
g2 = lambda u, v: (G0[0] + u * cu - v * su, G0[1] + u * su + v * cu); uv = lambda x, y: ((x - G0[0]) * cu + (y - G0[1]) * su, -(x - G0[0]) * su + (y - G0[1]) * cu)
MS = smooth([sp(4110790), sp(4110400), sp(4109800), sp(4109420), (443470, 4109090), (443210, 4108930), (442963, 4108827)])
hit = lambda v: LineString([g2(-50, v), g2(900, v)]).intersection(MS); C1, C2 = hit(0), hit(-5 * PV); C3 = MS.interpolate(MS.project(Point(443350, 4109030)))
CARX = [LineString([(442970, 4110694), (442985, 4110580), (443050, 4110460), G0, (C1.x, C1.y), g2(590, 0)]), LineString([*R2.coords[:-1], (443158, 4109795), (C2.x, C2.y), g2(600, -5 * PV)]), LineString([(C3.x, C3.y), (443640, 4109030), (444001, 4109035), (444033, 4109017)])]
vF = -2.5 * PV; FING = LineString([g2(-10, vF), g2(500, vF)])                                                       # green finger, fields to hangars
WK = [LineString([(442535, 4110602), (442660, 4110200), (443156, 4109800)]), LineString([(443604, 4110810), sp(4110700)]), LineString([g2(0, vF), g2(500, vF), (443700, 4110100), (443800, 4110085), (444010, 4110100), (444060, 4110212), (444125, 4110220), (444187, 4110211)]),
      LineString([(443800, 4108104), (443775, 4108140), (443639, 4108369)]), LineString([(443545, 4109033), (443545, 4108780), (443565, 4108600), (443639, 4108369)]), LineString([(443829, 4109033), (443808, 4108925), (443774, 4108712), (443744, 4108505), (443668, 4108352)])]
hard = U([MS.buffer(27)] + [g.buffer(10) for g in CARX] + [g.buffer(7) for g in WK] + [g.buffer(17) for g in TRAIN] + [FING.buffer(30, cap_style=2)])
east_ = inb.intersection(Polygon([(tx_(4110900) + 17, 4110950), (444400, 4110950), (444400, 4109035), (C3.x, C3.y), (443175, 4108975)])).difference(camp)
nband = inb.intersection(U([Polygon([g2(a, b), g2(c, b), g2(c, 500), g2(a, 500)]) for a, c, b in ((-1720, -620, PV), (-620, -10, 0))])).intersection(box(441000, 4100000, 443140, 4120000))
sqs = {(2, 0): 1, (3, -4): 1, (4, -7): 1, (-3, 1): 1, (-8, 1): 1}; B_, SQ_ = [], []
def bar(b, w, gap, turn=False):
    c = b.centroid; r = rot(b, -12.65, origin=c); x0, y0, x1, y1 = r.bounds; out = []; t = (y0 if not turn else x0) + 5; e = (y1 if not turn else x1) - 5; n = max(1, int((e - t + gap) // (w + gap))); gap = (e - t - n * w) / max(1, n - 1) if n > 1 else 0
    for k in range(n): out.append(box(x0, t + k * (w + gap), x1, t + k * (w + gap) + w) if not turn else box(t + k * (w + gap), y0, t + k * (w + gap) + w, y1))
    return [rot(z, 12.65, origin=c) for z in out]
def houses(b, kind):
    i = b.buffer(-5, join_style=2)
    if i.is_empty: return []
    if kind == 'ring':                                                                                                # closed edge, open court, one or two gates
        c = b.centroid; g = i.difference(i.buffer(-15, join_style=2)); a = rnd.choice((12.65, 102.65)); return parts(g.difference(rot(box(c.x - 200, c.y - 6, c.x + (200 if rnd.random() < .5 else 0), c.y + 6), a, origin=c)))
    if kind == 'bars': return [z for s in bar(b, 17, 17, rnd.random() < .5) for z in parts(s.intersection(i))]
    if kind == 'comb': s = bar(b, 15, 20, True); c = b.centroid; return parts(U([z.intersection(i) for z in s] + [rot(box(c.x - 300, c.y - 7, c.x + 300, c.y + 7), 12.65, origin=c).intersection(i)]))
    if kind == 'cubes': return [z for s in bar(b, 19, 14) for t in bar(b, 19, 14, True) for z in parts(s.intersection(t).intersection(i)) if z.area > 230]
    if kind == 'hall': return parts(b.buffer(-13, join_style=2))
    if kind == 'ell': c = b.centroid; q = i.difference(rot(box(c.x - 22, c.y - 14, c.x + 300, c.y + 300), 12.65, origin=c)); s = [z for z in bar(b, 24, 40, True)][-1:]; return parts(q.difference(rot(box(c.x - 300, c.y - 300, c.x - 40, c.y - 24), 12.65, origin=c))) + [z for t in s for z in parts(t.intersection(rot(box(c.x + 0, c.y + 8, c.x + 300, c.y + 300), 12.65, origin=c)).intersection(i)) if z.area > 200]
RING_C = g2(1.0 * PU - 24, -5.5 * PV - 4); GLR = Point(RING_C).buffer(58, 48).difference(Point(RING_C).buffer(30, 48))
last = None
for i in range(-13, 9):
    for j in range(-14, 5):
        cell = Polygon([g2(i * PU + ST / 2 + 24, j * PV + ST / 2), g2((i + 1) * PU - ST / 2 + 24, j * PV + ST / 2), g2((i + 1) * PU - ST / 2 + 24, (j + 1) * PV - ST / 2), g2(i * PU + ST / 2 + 24, (j + 1) * PV - ST / 2)]) if i >= 0 else Polygon([g2(i * PU + ST / 2 - 24, j * PV + ST / 2), g2((i + 1) * PU - ST / 2 - 24, j * PV + ST / 2), g2((i + 1) * PU - ST / 2 - 24, (j + 1) * PV - ST / 2), g2(i * PU + ST / 2 - 24, (j + 1) * PV - ST / 2)])
        for z, side in ((east_, 'e'), (nband, 'n')):
            if not cell.intersects(z): continue
            for b in parts(cell.intersection(z).difference(hard).buffer(-4, join_style=2).buffer(4, join_style=2)):
                if b.area < 1500: continue
                c = b.centroid
                if (i, j) in sqs: SQ_.append(b); continue
                if side == 'e' and b.distance(Point(RING_C)) < 40: SQ_.append(b); continue
                d = c.distance(MS); hm = side == 'n' or (c.x > 443800 and c.y < 4109760) or (c.x > sx(c.y) and c.y > 4110600)
                if hm: use, ks = 'home', (('ring', 'bars', 'ring', 'cubes') if b.distance(box(0, 0, 1, 1)) and (j > 1 if side == 'n' else True) else ('cubes', 'cubes', 'bars'))
                elif b.distance(MS) < 34: use, ks = 'front', ('ring', 'comb', 'ring', 'ell')
                elif c.distance(camp) < 200 and c.x > sx(c.y): use, ks = 'food', ('hall', 'bars', 'hall')
                else: use, ks = 'work', ('bars', 'ell', 'comb', 'hall', 'ring')
                if b.area < 4200: ks = ('bars',) if min(math.dist(*s) for s in zip(b.minimum_rotated_rectangle.exterior.coords, list(b.minimum_rotated_rectangle.exterior.coords)[1:])) > 26 else ('solid',)
                ks = [k for k in ks if k != last] or ks; k = rnd.choice(ks); last = k; hs = [x for x in (parts(b.buffer(-4, join_style=2)) if k == 'solid' else houses(b, k)) if x.area > 120]
                B_.append((b, use, k, hs))
# ---- the south corner (owner, 25 Dec): the farming college at the bend of the main street, student homes on the Ogíjares edge, the orchards are its teaching land
def add_(b, use, hs): B_.append((b, use, 'own', [z for h_ in hs for z in parts(h_.difference(hard))]))
QUAD = box(443470, 4108850, 443620, 4108985); MB = box(443448, 4108850, 443642, 4109006).difference(box(443470, 4108840, 443620, 4108984)).difference(box(443536, 4108980, 443554, 4109010))
add_(box(443436, 4108842, 443654, 4109012).difference(QUAD), 'coll', [MB]); add_(box(443330, 4108842, 443424, 4108985).difference(MS.buffer(30)), 'coll', [box(443346, 4108856, 443410, 4108902), box(443362, 4108922, 443410, 4108972)]); SQ_ += parts(QUAD.difference(box(443538, 4108840, 443552, 4109000)))
PITCH = box(443680, 4108896, 443782, 4108962); EL = LineString([(443952, 4109012), (443934, 4108916), (443900, 4108702), (443868, 4108490)])
for y_ in (4108400, 4108300, 4108170, base.bounds[1] + 12):                                                                                # homes all the way to the south tip (owner's green mark)
    EL = LineString(list(EL.coords) + [(base.intersection(LineString([(443000, y_), (444500, y_)])).bounds[2], y_)])
IN_ = base.buffer(-30)
# the university between the main street, the train and the river (owner's orange mark): three plots stepping down to the river, courts open to it
UZ = IN_.difference(MS.buffer(34)).difference(U(TRAIN).buffer(20))
for x0, y0, x1, y1, cx0, cy0, cx1, cy1 in ((443150, 4108842, 443314, 4108960, 443150, 4108842, 443292, 4108862), (443150, 4108738, 443424, 4108826, 443150, 4108738, 443392, 4108806), (443150, 4108632, 443424, 4108722, 443150, 4108632, 443392, 4108702)):
    q_ = box(x0, y0, x1, y1).intersection(UZ); k_ = q_.buffer(-6, join_style=2); first = y0 == 4108842
    c_ = k_.buffer(-15, join_style=2).union(box(443262, 4108830, 443276, 4108880)) if first else box(cx0, cy0, cx1, cy1); g_ = k_.intersection(c_).buffer(-5, join_style=2).buffer(0)
    add_(q_.difference(g_), 'coll', [z for z in parts(k_.difference(c_)) if z.area > 150]); SQ_ += [z for z in parts(g_) if z.area > 300]
for i_, b in enumerate(strip_(EL, 30, 112, 87, 15)):
    b = b.intersection(IN_)
    if b.area < 1500: continue
    q_ = b.buffer(-4, join_style=2); k_ = b.minimum_rotated_rectangle.exterior.coords; a_ = math.degrees(math.atan2(EL.coords[-2][1] - EL.coords[1][1], EL.coords[-2][0] - EL.coords[1][0])) ; c_ = b.centroid
    cut_ = rot(box(c_.x - 200, c_.y - 7, c_.x + 200, c_.y + 7), a_ + 90, origin=c_); court = q_.difference(q_.buffer(-14, join_style=2)).difference(cut_.intersection(rot(box(c_.x - 200, c_.y - 90, c_.x + 200, c_.y + 90), a_, origin=c_)))
    add_(b, 'stud', [court] if i_ % 2 == 0 else [rot(box(c_.x + d_ - 7, c_.y - 37, c_.x + d_ + 7, c_.y + 37), a_ + 90, origin=c_).intersection(q_) for d_ in (-29, 0, 29)])
town = U([b for b, *_ in B_] + SQ_ + [PITCH])
REST = [z for z in parts(U([east_, nband]).difference(U([town.buffer(9), hard])).buffer(-8).buffer(8)) if z.area > 450]                      # corners too small for a house are gardens
# ---- the heart: fields to the river, and orchards and plots in the south point
free = inb.difference(U([hard, camp, RP.buffer(6), town.buffer(13)] + [r.buffer(14) for r in river] + [g.buffer(9) for g in NEW[1]])).difference(nband.buffer(10)).difference(U([east_.buffer(4)])).buffer(-4).buffer(4)
west = free.intersection(box(441000, 4108000, tx_(N2) - 5, 4111000)); south = free.difference(west); towns_ = base.exterior.buffer(230).intersection(box(443560, 4108000, 444300, 4108760)); gard, orch = south.intersection(towns_), south.difference(towns_)
near = rot(box(442800 - 384, 4107000, 444800, 4112000), 12.65, origin=(442800, 4109500))
pt_ = plots(west.intersection(near), 128, 84, 8, 12.65, 3, 900); pf = plots(west.difference(near), 192, 126, 8, 12.65, 4, 1500); pr = plots(gard, 62, 42, 6, -8, 6, 420); po = plots(orch, 170, 112, 9, 12.65, 7, 700); A_ = lambda ps: sum(p[0].area for p in ps) / 1e6
# ---- drawing
F5 = lambda g, c, st='', w=0: poly(g, q5, c, st, w); L5 = lambda gs, c, w, x='': P_(gs, q5, c, w, x); o = []
exec(_take('grp = lambda', 'o += [F5(base, OPEN)'))
o += [F5(base, OPEN), F5(RP, '#A9BF62'), L5(river, '#3FA7D0', 16)]
exec(_take('for p, r in pf:', 'for p, r in pr:'))
for p, r in pr: o.append(F5(p, FR[int(r * 2)]))
dots = lambda ps, c, r: '<g fill="%s">%s</g>' % (c, ''.join('<circle cx="%.0f" cy="%.0f" r="%s"/>' % (*q5(*p), r) for p in ps))
for p, r in po: o += [F5(p, ('#EEF0E0', '#E6EAD3')[int(r * 2)]), dots(trees(p, 17), '#8FA866', 4.6)]
fg = FING.buffer(28, cap_style=2).difference(MS.buffer(24)).difference(U([g.buffer(17) for g in TRAIN])); o += [F5(fg, '#C9D39A'), dots([c for c in trees(fg, 16) if FING.distance(Point(c)) > 10], '#7F9A4E', 5)]
for b in SQ_ + REST: o += [F5(b, '#CFDDA6'), dots([c for c in trees(b, 19) if b.exterior.distance(Point(c)) < 17 and Point(c).distance(Point(RING_C)) > 66], '#7F9A4E', 5.5)]
COL = {'home': (HOME, '#F5EBE7'), 'front': (SHOPF, '#ECE9F3'), 'work': (WORK, '#F0EDF5'), 'food': (FOOD, '#F8EFDC'), 'coll': ('#2F6B5E', '#E1ECE8'), 'stud': ('#DE8468', '#FAEAE4')}
o += [F5(b, COL[u][1]) for b, u, *_ in B_] + [F5(U(hs), COL[u][0]) for b, u, k, hs in B_ if hs] + [F5(Point(RING_C).buffer(58), '#CFDDA6'), F5(GLR, '#5FA3B8')] + [F5(U(OLD), '#E2B866')] + [F5(b, '#A86E0C') for b in BIG_]
o += [F5(PITCH, '#9CC06A', '#fff', 4)]
CC = [(C1.x, C1.y), (C2.x, C2.y), (C3.x, C3.y)]
o += ['<circle cx="%.1f" cy="%.1f" r="400" fill="none" stroke="%s" stroke-width="5" stroke-dasharray="4 20" stroke-linecap="round"/>' % (*q5(*c), RED) for c in CC]
W_ = USE + NEW[1] + WK; o += [L5(W_, '#fff', 17), '<path d="%sZ" fill="none" stroke="%s" stroke-width="4"/>' % (D_(base.exterior, q5), INK), L5(W_, WALK, 8, 'stroke-dasharray="1 17"')]
o.append('<g opacity=".42">' + mv(grp('Metro') + re.sub('<text.*?</text>', '', grp('Stations'), flags=re.S)) + '</g>')
o += [L5(TRAIN, '#fff', 24), L5(TRAIN, BLUE, 12, 'stroke-dasharray="34 20" style="stroke-linecap:butt"'), L5(hold, '#fff', 20), L5(hold, HOLD, 11), L5(CARX, '#fff', 26), L5(CARX, RED, 14), L5([MS], '#fff', 54), L5([MS], RED, 26)]
o.append(dots([(p.x, p.y) for s in ('left', 'right') for w_ in (17, 24) for l in [MS.parallel_offset(w_, s)] for d in range(8, int(l.length), 11) for p in [l.interpolate(d)] if all(p.distance(Point(c)) > 52 for c in CC) and base.contains(p) and all(p.distance(g) > 15 for g in CARX + TRAIN)], '#5E8438', 3.4))
o += ['<circle cx="%.1f" cy="%.1f" r="17" fill="#fff" stroke="%s" stroke-width="9"/>' % (*q5(*p), BLUE) for p in J['stops']] + ['<circle cx="%.1f" cy="%.1f" r="40" fill="#fff" stroke="%s" stroke-width="15"/>' % (*q5(*c), RED) for c in CC]
exec(_take('opened = {', "o += [tag(442300"))
o += [tag(442300, 4110870, 'CHURRIANA DE LA VEGA', '#8A8784', 54), tag(444500, 4110420, 'ARMILLA', '#8A8784', 54), tag(441130, 4109900, 'LAS GABIAS', '#8A8784', 54), tag(444440, 4108700, 'OGÍJARES', '#8A8784', 54), tag(443330, 4108060, 'ALHENDÍN', '#8A8784', 54),
      tag(442080, 4109990, 'FARM FIELDS', '#5B6B22', 54), tag(442790, 4109560, 'TEST FIELDS', '#5B6B22', 54), tag(442060, 4109480, 'RIVER PARK', '#4F6A1C'), tag(443280, 4108761, 'UNIVERSITY', '#2F6B5E', 36), tag(443480, 4108575, 'ORCHARDS', '#5B6B22', 44), tag(443545, 4108790, 'COLLEGE', '#2F6B5E', 46)]
exec(_take('ln = lambda', 'key = ['))
key = [(ln(RED, 26), 'Main street, 44 m, four rows of trees'), (ln(RED, 14), 'Cross street, cars'), (ln(HOLD, 11), 'Street today that we join'), (ln(WALK, 9, 'stroke-dasharray="1 17" stroke-linecap="round"'), 'Walk and bike'), (ln(BLUE, 12, 'stroke-dasharray="26 14"'), 'New train'), ('<g opacity=".42">%s</g>' % ln(RED, 26), 'New metro line'),
       ('<circle cx="43" r="24" fill="none" stroke="%s" stroke-width="5" stroke-dasharray="3 11" stroke-linecap="round"/>' % RED, 'Centre, 400 m around it'), (sw(SHOPF), 'Offices, shops below'), (sw(WORK), 'Labs'), (sw(FOOD), 'Food workshops'), (sw('#A86E0C'), 'Hangars, food hall'), (sw('#E2B866'), 'Old base buildings'), (sw(HOME), 'Homes'), (sw('#2F6B5E'), 'University, farming college'), (sw('#DE8468'), 'Student homes, cafés below'), (sw('#5FA3B8'), 'Glasshouse'), (sw(FT[0]), 'Test fields'), (sw(FF[2]), 'Farm fields'), (sw(FR[0]), 'Plots for residents')]
_k = _take('ky = H5', "allb = U(HG)").replace("'Fields and labs'", "'A town around the fields'").replace("104, INK", "92, INK").replace('skeleton_fields.html', 'skeleton_berlin.html').replace('width="1330"', 'width="1400"').replace('Urban skeleton, the whole base', 'Urban skeleton, the whole base, after Adlershof'); exec(_k)
allb = U(HG); S1 = lambda *u: sum(sum(x.area for x in hs) for b, w, k, hs in B_ if w in u) / 1e6; nw = CARX + WK + [MS]
print('=== main street %.0f m; blocks %d, median %.0f m2; footprints: front %.3f, labs %.3f, food %.3f, homes %.3f, college %.4f, student homes %.4f km2; built area with its streets %.2f km2; squares %d' % (MS.length, len(B_), sorted(b.area for b, *_ in B_)[len(B_) // 2], S1('front'), S1('work'), S1('food'), S1('home'), S1('coll'), S1('stud'), U([east_, nband]).area / 1e6, len(SQ_)))
print('fields: test %.2f, farm %.2f, residents %.2f, orchards %.2f km2; heart (west) %.2f' % (A_(pt_), A_(pf), A_(pr), A_(po), west.area / 1e6)); print('new lines through base buildings %.0f m, town buildings %.0f m; new buildings on old ones %.0f m2; outside the base %.0f m2' % (sum(g.intersection(allb).length for g in nw), sum(g.intersection(U(vis)).length for g in nw), U([x for *_, hs in B_ for x in hs]).intersection(allb).area, U([x for *_, hs in B_ for x in hs]).difference(base).area))
# ---- the same drawing as volumes (skeleton_berlin_3d.js); DUMP=<file.json> BAU=<bau.json>. Floors of the new buildings are our proposal; hangars and old base
# buildings have no height in the data, a height is assumed for the picture only; town buildings use the floors of the atlas (2 where unknown)
if os.environ.get('DUMP'):
    OX, OY = 443000, 4109400; R1 = lambda c: [round(c[0] - OX, 1), round(c[1] - OY, 1)]
    def PG(g, tol=0): return [[[R1(c) for c in r.coords[:-1]] for r in [z.exterior, *z.interiors]] for z in parts(g.simplify(tol) if tol else g) if z.area > 4]
    LS = lambda gs, tol=.5: [[R1(c) for c in z.simplify(tol).coords] for g in gs for z in getattr(g, 'geoms', [g]) if z.geom_type == 'LineString' and z.length > 1]
    WB = box(439200, 4106000, 447400, 4114600); town3, unk, land3, road3 = [], 0, [], []
    for kind in ('buildings', 'landuse', 'streets'):
        seen_ = set()
        for fn in glob.glob('data/vec/%s/4*_*.json' % kind):
            x, y = (int(v) * 1000 for v in os.path.basename(fn)[:-5].split('_')[:2]); y = y if y > 10 ** 6 else y * 1000
            for q in (json.load(open(fn)).get('features') or []) if box(x, y, x + 1000, y + 1000).buffer(1000).intersects(WB) else []:
                k_ = json.dumps(q['geometry']); gm = None if k_ in seen_ else tr(q['geometry']); seen_.add(k_)
                if gm is None or not gm.intersects(WB): continue
                p_ = q['properties']
                if kind == 'buildings':
                    if gm.buffer(0).centroid.within(base): continue
                    lv = p_.get('lv'); unk += lv is None; town3 += [[z, 3.2 * float(lv) if lv else 6.4] for z in PG(gm.buffer(0), .6)]
                elif kind == 'streets': road3 += [[LS([gm], 1.5), 11 if p_['hw'] in MAIN else 6]] if p_['hw'] in MAIN + LOC else []
                else:
                    t_ = str(p_); c_ = '#DCE2BC' if 'farmland' in t_ or 'meadow' in t_ else '#CBD6A2' if any(w in t_ for w in ('orchard', 'olive', 'vineyard', 'greenhouse', 'park', 'forest', 'wood', 'grass', 'scrub')) else None
                    if c_: land3 += [[z, c_] for z in PG(gm.buffer(0).difference(base), 2)]
    if os.environ.get('BAU'): town3 += [[[[R1(c) for c in o_['r']]], 7.0] for o_ in json.load(open(os.environ['BAU'])) if len(o_['r']) > 3]      # 2040 houses
    new3 = []
    for b, u, k, hs in B_:
        n = {'front': 5, 'work': 2 if k == 'hall' else rnd.choice((3, 4)), 'food': 2, 'home': 3 if k in ('cubes', 'bars') else 4, 'coll': 3, 'stud': 4}[u]; fh = {'front': 3.7, 'work': 4.0, 'food': 4.5, 'home': 3.2, 'coll': 4.2, 'stud': 3.2}[u]
        new3 += [[z, round(n * fh + .8, 1), u, fh] for x in hs for z in PG(x)]
    rows = [z for p, r in pt_ for m in [list(p.minimum_rotated_rectangle.exterior.coords)] for e in [sorted(zip(m, m[1:]), key=lambda s: -math.dist(*s))[:2]] for (a, b), (d, c) in [(e[0], e[1])] for k in range(1, 12) for z in [LineString([(a[0] + (c[0] - a[0]) * k / 12, a[1] + (c[1] - a[1]) * k / 12), (b[0] + (d[0] - b[0]) * k / 12, b[1] + (d[1] - b[1]) * k / 12)]).intersection(p.buffer(-4))] if z.length > 12]
    R9 = random.Random(9); tree3 = [R1(c) for p, r in po for c in trees(p, 11)]; big3 = [R1(c) for b in SQ_ + REST for c in trees(b, 13) if b.exterior.distance(Point(c)) < 17 and Point(c).distance(Point(RING_C)) > 66] + [R1(c) for c in trees(fg, 12) if FING.distance(Point(c)) > 9]
    big3 += [R1((p.x, p.y)) for w_ in (14, 20) for s in ('left', 'right') for l in [MS.parallel_offset(w_, s)] for d in range(6, int(l.length), 12) for p in [l.interpolate(d)] if base.contains(p) and all(p.distance(g) > 12 for g in CARX + TRAIN)]
    rp_ = RP.buffer(-4); big3 += [R1(c) for c in ((x + R9.uniform(-7, 7), y + R9.uniform(-7, 7)) for x, y in trees(rp_, 17)) if rp_.contains(Point(c)) and all(Point(c).distance(r) > 13 for r in river) and R9.random() < .75]
    json.dump(dict(town=town3, land=land3, road=road3, new=new3, blocks=[[z, COL[u][1]] for b, u, *_ in B_ for z in PG(b)], green=[z for b in SQ_ + REST for z in PG(b)] + PG(fg), base=PG(base), river=LS(river), rpark=PG(RP), ring=PG(GLR),
              hang=[[R1(c) for c in b.minimum_rotated_rectangle.exterior.coords[:-1]] for b in BIG_], old=PG(U(OLD)), pitch=PG(PITCH), fields=[[z, c] for ps, cs in ((pf, FF), (pt_, FT), (pr, FR), (po, ('#E3E9CC', '#DAE2BE'))) for p, r in ps for c in [cs[int(r * len(cs))]] for z in PG(p)],
              rows=LS(rows), trees=tree3, big=big3, ms=LS([MS]), car=LS(CARX), hold=LS(hold), walk=LS(W_), train=LS(TRAIN), stops=[R1(c) for c in J['stops']]), open(os.environ['DUMP'], 'w'), separators=(',', ':'))
    print('3d: town %d (floors unknown %d), new %d, land %d, trees %d, new floor area %.2f km2' % (len(town3), unk, len(new3), len(land3), len(tree3) + len(big3), sum(sum(x.area for x in hs) * {'front': 5, 'work': 2 if k == 'hall' else 3.5, 'food': 2, 'home': 3 if k in ('cubes', 'bars') else 4, 'coll': 3, 'stud': 4}[u] for b, u, k, hs in B_) / 1e6))
