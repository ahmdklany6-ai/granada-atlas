# The fifteen ideas of ideas_page.py: words, then one picture each. The pieces of the plan are real; trees, people, windows and awnings are drawing.
ROWS = ('Height', 'Street', 'Size', 'Homes', 'Land')
IDEAS = [('High at the stops', ('81% of the new floor area stands within', '300 m of a train stop. The highest', 'buildings have 16 floors.')),
 ('Low beside the town', ('Within 100 m of today’s houses nothing', 'is higher than 4 floors. Most of those', 'houses have 1 to 3.')),
 ('A tall ground floor', ('Every ground floor is 5 m high, so it can', 'hold a shop, a café or a workshop.', 'Floors above: 4 m offices, 3.2 m homes.')),
 ('Shops on the main street', ('Offices open their ground floor to the', 'main street. It is 40 m wide, with the', 'train in the middle.')),
 ('A square at every stop', ('Each of the three stops has a square of', '3,800 m² beside it, where people get', 'off the train and meet.')),
 ('Green walks', ('Six green walks, 5.5 km in all, run', 'between the buildings. On foot or by', 'bike they lead to the river and fields.')),
 ('Big for work', ('A typical office is 106 m long and', 'covers about 7,800 m². Big floors', 'suit companies and labs.')),
 ('Small for homes', ('A typical house covers 530 m², one', 'fifteenth of an office. Light and air', 'reach it from every side.')),
 ('Work, study, live', ('67% of the new floor area is for work,', '24% for homes and 9% for study.', 'The three stand side by side.')),
 ('Rows by the train', ('Two dense rows of homes, 3 and 4', 'floors, stand along the railway, between', 'the trains and the homes behind.')),
 ('Open to the fields', ('Beside the fields the homes stand', 'apart, so the view of the fields passes', 'between them to the rows behind.')),
 ('Winter sun', ('The north rows stand 27 m apart. At noon', 'on 21 December the sun still reaches the', 'ground floor of 158 of the 164 homes.')),
 ('Green at every door', ('From every office, lab, school or', 'university building it is less than', '70 m to a garden or a field.')),
 ('Fields stay fields', ('Buildings cover 12% of the air base.', '40% of it, 1.5 km², is farmed: fields,', 'orchards and greenhouses.')),
 ('The old base stays', ('31 buildings of the air base stay', 'where they are and open to the public.', 'New building stops around them.'))]
o.append('<rect width="%d" height="%d" fill="#fff"/>' % (W, H)); o.append(T(150, 238, 'Building principles', 126, INK, 600, 'start')); o.append(T(152, 322, 'Fifteen rules that shape what alternative 1 builds on the air base of Armilla, and what it leaves open.', 47, GREY, 400, 'start'))
for i, s in enumerate(ROWS): o.append(T(150, ROW0 + i * PITCH + 278, s, 86, GREY, 600, 'start'))
for n, (t, ls) in enumerate(IDEAS):
    X, Y = cell(n); o.append('<rect x="%.1f" y="%.1f" width="%d" height="%d" fill="%s"/>' % (X - SQ / 2, Y - SQ / 2, SQ, SQ, SQC)); x0 = X - max(len(l) for l in ls) * 33 * .488 / 2
    o.append(T(X, Y + 282, t, 52, INK, 400)); o += [T(x0, Y + 336 + j * 44, l, 33, '#4A3A33', 400, 'start') for j, l in enumerate(ls)]
o.append(T(W - 150, H - 46, 'Aerial photos: PNOA and the AMS flight of 1956–57, Instituto Geográfico Nacional (CC BY 4.0)', 22, '#9A8C83', 400, 'end'))
want = lambda n: not ONLY or n in ONLY
turn = lambda v, a: (v[0] * math.cos(math.radians(a)) - v[1] * math.sin(math.radians(a)), v[0] * math.sin(math.radians(a)) + v[1] * math.cos(math.radians(a)))
unit = lambda a, b: ((b[0] - a[0]) / (math.hypot(b[0] - a[0], b[1] - a[1]) or 1), (b[1] - a[1]) / (math.hypot(b[0] - a[0], b[1] - a[1]) or 1))
quadr = lambda c, u, n, a0, a1, b0, b1: Polygon([(c[0] + u[0] * a + n[0] * b, c[1] + u[1] * a + n[1] * b) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))])      # a rectangle along u, across n
frame = lambda c, u, n: (lambda a, b: (c[0] + u[0] * a + n[0] * b, c[1] + u[1] * a + n[1] * b))
def lw_(g): q = list(g.minimum_rotated_rectangle.exterior.coords); a, b = math.dist(q[0], q[1]), math.dist(q[1], q[2]); return max(a, b), min(a, b)
GARD, LAWN, PATH, GHG, POND, FLD = Z['Gardens and green walks'], A(D['lawns']), A(D['paths']), A(D['ghground']), A(D['ponds']), U(flds); gardp, fldp = prep(GARD), prep(FLD)
PAVE, ROADC, GRASS, CUTC = '#EFE7DC', '#D8D0C8', '#B4C987', ('#F7E6E1', '#E9E2D8')
def street_(c):                                                              # the main street as it is built up: lanes, bike lanes, grass, rails
    return ''.join(F(rb_[k].intersection(c), col) for k, col in (('main', PAVE), ('cars', '#CFC8C1'), ('bikes', '#D98B76'), ('grass', '#A9BE78'), ('rails', '#5B4A42')))
def ground(pc, th=9, c='#F5EFE5', fields='photo', grass=GRASS, main=True):
    """the ground of the plan inside the piece pc: gardens, fields (as plots of real photos), lawns, streets, lanes, water, squares"""
    s = plate(pc, c, th) + F(GARD.intersection(pc), grass)
    for f in flds:
        a = f.intersection(pc)
        if a.area > 150: s += mosaic(a, 12.5, 44, 58) if fields == 'photo' else F(a, '#E9E1B8')
    s += F(LAWN.intersection(pc), '#C5D59E') + F(PATH.intersection(pc), '#F3EAD8')
    for k, col in (('crosswalk', PAVE), ('cross', ROADC), ('streetwalk', PAVE), ('street', ROADC), ('lanes', '#E9E1D6'), ('fieldlanes', '#F3EAD8'), ('walks', '#F3E8D0'), ('train', '#BDB1A7')): s += F(rb_[k].intersection(pc), col)
    return s + F(rb_['water'].intersection(pc).buffer(.6), '#5E9DBE') + F(GHG.intersection(pc), '#E6EEEE') + F(POND.intersection(pc), '#5E9DBE') + (street_(pc) if main else '') + F(sqs.intersection(pc), '#F1D488')
def inside(pc, kinds=None): return [(g, b, i) for i, (g, b) in enumerate(bp) if pc.contains(g.centroid) and (kinds is None or b['k'] in kinds)]
def faces(pc, z, shop=0, pitch=3.4, ww=1.8, awn=RED):
    """windows on the real walls; a wall made by cutting the piece out is drawn as a cut, floors in red"""
    win = windows(z, pitch, ww, .3, .78, shop=shop, awn=awn if shop else None); ed = pc.exterior
    def deco(a, b, lit):
        if ed.distance(Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)) < .4: return quad(a, b, 0, 1, z[0], z[-1], '#F6E3DE') + ''.join(quad(a, b, 0, 1, zz - .42, zz, RED) for zz in z[1:]) + quad(a, b, 0, 1, z[0], z[0] + .3, RED)
        return win(a, b, lit)
    return deco
def plan_trees(pc, skip=None, k=1.0):                                        # the trees of the plan that stand inside the piece
    for x, y, kd in D['trees']:
        p = Point(x, y)
        if not pc.contains(p) or (skip is not None and skip.contains(p)): continue
        if fldp.contains(p): tree(x, y, 'fruit', 5.5 * k)
        elif kd == 1: tree(x, y, 'plane', 10.5 * k)
        elif gardp.contains(p): tree(x, y, *(('poplar', 18 * k) if random.random() < .16 else ('plane', 13 * k)))
        else: tree(x, y, random.choice(('fruit', 'olive')), 6 * k)
def sq_grid(p, k=8):                                                         # paving lines of a square
    e = list(p.minimum_rotated_rectangle.exterior.coords); a, b = math.dist(e[0], e[1]), math.dist(e[0], e[3]); f = lambda s, t: (e[0][0] + (e[1][0] - e[0][0]) * s + (e[3][0] - e[0][0]) * t, e[0][1] + (e[1][1] - e[0][1]) * s + (e[3][1] - e[0][1]) * t)
    return L(U([LineString([f(i * k / a, 0), f(i * k / a, 1)]) for i in range(1, int(a / k) + 1)] + [LineString([f(0, i * k / b), f(1, i * k / b)]) for i in range(1, int(b / k) + 1)]).intersection(p), '#FFFFFF', 1.3, 'opacity=".75"')
def offsets(key, m, n, at):                                                  # where the strips of a ribbon lie across the street at m, measured along n
    x = LineString([at(0, -30), at(0, 30)]).intersection(rb_[key]); return sorted((q.centroid.x - m[0]) * n[0] + (q.centroid.y - m[1]) * n[1] for q in getattr(x, 'geoms', [x]) if not q.is_empty)
def kerb_trees(at, bk, a0, a1, step=11, h=9.5):                               # a row of trees on each pavement, beside the bike lane (drawing: the plan gives the street no trees)
    for s_ in (-1, 1):
        for a in range(a0 + 5, a1 - 3, step): tree(*at(a + (3 if s_ > 0 else 0), s_ * (max(abs(v) for v in bk) + 3.1)), 'plane', h)
def sun(x, y, r_=34, c='#F0C64F'): return '<circle cx="%.1f" cy="%.1f" r="%d" fill="%s"/>' % (x, y, r_, c) + ''.join('<path d="M%.1f %.1fL%.1f %.1f" stroke="%s" stroke-width="4" stroke-linecap="round"/>' % (x + math.cos(a) * (r_ + 10), y + math.sin(a) * (r_ + 10), x + math.cos(a) * (r_ + 24), y + math.sin(a) * (r_ + 24), c) for a in [i * math.pi / 6 for i in range(12)])
# 0 ---- high at the stops
if want(0):
    cam(0, 572, 245, -35, 1.0, .5, dy=78); pc = box(395, 20, 765, 455); bs = inside(pc)
    o.append(ground(pc)); o.append(shadow([(g, b['z'][-1]) for g, b, i in bs], pc))
    for g, b, i in bs: prism(g, 0, b['z'][-1], RD2 if b['f'] >= 16 else RD1 if b['f'] >= 6 else WH, b['z'][1:-1])
    plan_trees(pc, U([g for g, b, i in bs]).buffer(3)); sign(499.5, 84.1, 20); up()
    o.append(label('16 floors', 70, -238, (590, 400, 65))); o.append(label('2 floors', 262, 20, (700, 110, 9.2), an='start'))
# 1 ---- low beside the town: the town is the real photo, its houses lifted by their number of floors
if want(1):
    pc = box(872, 892, 1128, 1100); cam(1, 1000, 994, -38, 1.52, .5, dy=34); inb, out = pc.intersection(base), pc.difference(base); src = (860, 880, 1140, 1112)
    o.append(ground(pc)); o.append(photo('arm', src, out)); hs = [(g, f) for g, f in tw if g.area > 25 and out.contains(g)]; new = inside(inb)
    o.append(L(U([g for g, f in tw if g.distance(pc) < 105]).buffer(100).boundary.intersection(inb), RED, 2.4, 'stroke-dasharray="9 7"')); o.append(shadow([(g, b['z'][-1]) for g, b, i in new], inb))
    for g, b, i in new: prism(g, 0, b['z'][-1], RD1, b['z'][1:-1])
    for g, f in hs: prism(g, 0, f * 3.1, ('#FFFFFF', '#DDD3C8', '#8E8279'), lw=.5, cap=lambda p, z: photo('arm', src, p, z=z))
    plan_trees(inb, U([g for g, b, i in new]).buffer(2)); up()
    g, b, i = max(new, key=lambda t: t[0].centroid.y - t[0].centroid.x); o.append(label('new homes: %d floors' % b['f'], -250, -215, (*g.centroid.coords[0], b['z'][-1]))); o.append(label('today’s town', 240, -150, (1085, 1040, 9), an='start'))
# 2 ---- a tall ground floor: a slice of an office on the main street, cut open at the side
if want(2):
    g, b = bp[189]; z = b['z']; e = list(g.exterior.coords); p, q = min((w for w in zip(e, e[1:]) if math.dist(*w) > 30), key=lambda w: msl.distance(Point((w[0][0] + w[1][0]) / 2, (w[0][1] + w[1][1]) / 2))); m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); u = unit(p, q); c = g.centroid; n = (-u[1], u[0]); n = n if (m[0] - c.x) * n[0] + (m[1] - c.y) * n[1] > 0 else (-n[0], -n[1])
    cam(2, *m, look=turn((-n[0], -n[1]), 33), scl=12.5, dy=128, dx=-12); u = u if RX * u[0] + RY * u[1] > 0 else (-u[0], -u[1]); at = frame(m, u, n); sl = quadr(m, u, n, -12.5, 12.5, -11, 0).intersection(g.buffer(.2)); pv = quadr(m, u, n, -17, 18, -11, 8.5)
    o.append(plate(pv, PAVE, 7)); o.append(F(quadr(m, u, n, -17, 18, 5.2, 8.5), '#D98B76')); o.append(shadow([(sl, z[-1])], pv))
    prism(sl, 0, z[-1], WH, (), 1.2, faces(quadr(m, u, n, -12.5, 12.5, -11, 30), z, 1, 3.1, 1.7))
    tree(*at(13.5, 3.6), 'plane', 10.5); man(*at(-6, 2.6), 'walk', False); man(*at(-4.9, 2.9), 'child', False); man(*at(3.5, 1.4), 'stand2'); man(*at(8.2, 4.2), 'walk3', True); man(*at(-13, 6.8), 'bike', False); up()
    x0 = at(-13.4, .5); o.append(measure((*x0, 0), (*x0, 5)) + measure((*x0, 5), (*x0, 9), GREY)); o.append(lab_at('5 m', (*x0, 2.5), -14, 10, c=RED, an='end')); o.append(lab_at('4 m', (*x0, 7), -14, 10, c=GREY, an='end'))
# 3 ---- shops on the main street: the east side of the street cut two floors high
if want(3):
    t0 = msl.project(Point(518, 392)); m = msl.interpolate(t0).coords[0]; u = unit(msl.interpolate(t0 - 5).coords[0], msl.interpolate(t0 + 5).coords[0]); u = u if u[1] > 0 else (-u[0], -u[1]); n = (u[1], -u[0]); at = frame(m, u, n)
    cam(3, *at(0, 8), look=turn(u, -33), scl=5.0, dy=52); pc = quadr(m, u, n, -44, 44, -24.5, 41); o.append(plate(pc, PAVE, 8)); o.append(street_(pc))
    cut = [(g.intersection(pc), b) for g, b in bp if g.intersection(pc).area > 30]; o.append(shadow([(g, b['z'][2]) for g, b in cut], pc))
    for g, b in cut: prism(g, 0, b['z'][2], CUTC, (), 1.1, faces(pc, b['z'][:3], 1))
    r4 = offsets('rails', m, n, at); bk = offsets('bikes', m, n, at); tram(LineString([at(-60, (r4[2] + r4[3]) / 2), at(60, (r4[2] + r4[3]) / 2)]), 38); kerb_trees(at, bk, -44, 44)
    pav = rb_['main'].intersection(pc).difference(U([rb_[k] for k in ('cars', 'bikes', 'grass')]).buffer(.6)).difference(U([g for g, b in cut]).buffer(.5)); folk(pav.buffer(-.8), 30); [man(*at(a, bk[i]), 'bike') for a, i in ((-30, 0), (12, 0), (-8, -1), (30, -1))]; up()
    o.append(measure((*at(-45.5, -20), 0), (*at(-45.5, 20), 0))); o.append(lab_at('40 m', (*at(-45.5, 0), 0), -6, 52, c=RED))
# 4 ---- a square at every stop: the square of the north stop
if want(4):
    sq = max(polys(sqs), key=lambda p: p.centroid.y); pc = box(512, 648, 630, 744); cam(4, 571, 694, -35, 3.0, .5, dy=34); t0 = msl.project(Point(535.9, 689.5)); m = msl.interpolate(t0).coords[0]; u = unit(msl.interpolate(t0 - 5).coords[0], msl.interpolate(t0 + 5).coords[0]); u = u if u[1] > 0 else (-u[0], -u[1]); n = (u[1], -u[0]); at = frame(m, u, n)
    o.append(plate(pc, PAVE, 8)); o.append(street_(pc)); o.append(F(sq, '#F1D488') + sq_grid(sq)); cut = [(g.intersection(pc), b) for g, b in bp if g.intersection(pc).area > 30]; o.append(shadow([(g, b['z'][2]) for g, b in cut], pc))
    for g, b in cut: prism(g, 0, b['z'][2], CUTC, (), 1.1, faces(pc, b['z'][:3], 1))
    r4 = offsets('rails', m, n, at); tram(LineString([at(-70, (r4[2] + r4[3]) / 2), at(70, (r4[2] + r4[3]) / 2)]), 52); plan_trees(pc, U([g for g, b in cut]).buffer(1)); sign(*at(-2, r4[3] + 3.2), 9, r=15); bk = offsets('bikes', m, n, at); [tree(*at(a, -(max(abs(v) for v in bk) + 3.1)), 'plane', 9.5) for a in range(-38, 50, 11)]
    folk(sq.buffer(-3), 34); folk(rb_['main'].intersection(pc).difference(U([rb_[k] for k in ('cars', 'bikes', 'grass')]).buffer(.6)).buffer(-.8), 12); up()
    o.append(lab_at('3,800 m²', (*sq.centroid.coords[0], 0), 190, 96, an='start', to=(sq.centroid.x + 14, sq.centroid.y - 22, 0)))
# 5 ---- green walks: a few metres of a walk, close
if want(5):
    l = wk[0]; t0 = next(t for t in range(300, int(l.length), 20) if GARD.buffer(-22).contains(l.interpolate(t)) and not solid.buffer(30).contains(l.interpolate(t))); m = l.interpolate(t0).coords[0]; u = unit(l.interpolate(t0 - 5).coords[0], l.interpolate(t0 + 5).coords[0]); n = (-u[1], u[0]); at = frame(m, u, n)
    cam(5, *m, look=turn(u, 28), scl=10, dy=92); pc = quadr(m, u, n, -19, 19, -13, 13); o.append(plate(pc, '#AFC680', 7)); o.append(tex('grass', pc, 20, 1.0) if False else '')
    o.append(F(quadr(m, u, n, -19, 19, -3.4, .2), '#F1E7D3') + F(quadr(m, u, n, -19, 19, .9, 3.5), '#D98B76') + L(LineString([at(-19, 2.2), at(19, 2.2)]), '#FFFFFF', 1.6, 'stroke-dasharray="14 12" opacity=".8"'))
    for a, b_, k in ((-15, -9.5, 13), (-2.5, -10, 14.5), (10.5, -9, 12.5), (-9, 9.6, 13.5), (4.5, 10.2, 12), (16, 9.4, 14)): tree(*at(a, b_), 'plane', k)
    for a, b_, ps, fl in ((-13, -1.6, 'walk', False), (-11.9, -1.2, 'child', False), (-4, -2.4, 'walk3', True), (3.5, -.8, 'walk2', False), (4.4, -1.5, 'walk', False), (12.5, -2.2, 'stand2', None), (-7.5, 2.2, 'bike', False), (9, 2.3, 'bike', True), (-1, -7.2, 'stand3', None), (14.5, 6.6, 'stand', None), (15.4, 6.9, 'child', None)): man(*at(a, b_), ps, fl)
    up()
# 6 ---- big for work: one real office, whole
if want(6):
    g, b = bp[178]; c = g.centroid; pc = g.buffer(15, join_style=2); cam(6, c.x, c.y, -38, 2.35, .5, dy=28); o.append(ground(pc)); o.append(shadow([(g, b['z'][-1])], pc))
    prism(g, 0, b['z'][-1], WH, (), 1.1, windows(b['z'], 3.6, 2.0, .28, .8, shop=1)); plan_trees(pc, g.buffer(3)); folk(pc.difference(g.buffer(1.5)).difference(GARD).buffer(-1), 26)
    e = list(g.minimum_rotated_rectangle.exterior.coords); a_, b_ = max((w for w in zip(e, e[1:]) if ((w[1][1] - w[0][1]) * RY + (w[0][0] - w[1][0]) * -RX > 0) == Polygon(e).exterior.is_ccw), key=lambda w: math.dist(*w)); nx, ny = unit((c.x, c.y), ((a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2)); up()
    p1, p2 = (a_[0] + nx * 7, a_[1] + ny * 7, 0), (b_[0] + nx * 7, b_[1] + ny * 7, 0); o.append(measure(p1, p2)); o.append(lab_at('%d m' % round(math.dist(a_, b_)), ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2, 0), -54, 44, c=RED))
# 7 ---- small for homes: houses at the scale of the office beside it, and the outline of that office laid on them
if want(7):
    ids = (54, 55, 56, 59, 60, 61, 62); c = U([bp[i][0] for i in ids]).centroid; u = unit(bp[54][0].centroid.coords[0], bp[56][0].centroid.coords[0]); n = (-u[1], u[0]); rot = math.degrees(math.atan2(u[1], u[0])) - 90
    pc = quadr((c.x, c.y), u, n, -80, 80, -60, 60); cam(7, c.x, c.y, -38 + rot, 2.35, .5, dy=30); o.append(ground(pc)); hs = inside(pc); g8 = bp[178][0]; fo = affinity.translate(affinity.rotate(g8, rot, origin=g8.centroid), c.x - g8.centroid.x, c.y - g8.centroid.y)
    o.append(F(fo, RED, 'opacity=".10"') + L(LineString(fo.exterior.coords), RED, 3, 'stroke-dasharray="12 8"')); o.append(shadow([(g, b['z'][-1]) for g, b, i in hs], pc))
    for g, b, i in hs: prism(g, 0, b['z'][-1], WH, b['z'][1:-1], 1.0, windows(b['z'], 3.3, 1.5, .3, .76))
    plan_trees(pc, U([g for g, b, i in hs]).buffer(2)); folk(pc.difference(U([g for g, b, i in hs]).buffer(1.5)).buffer(-2), 12); up()
    q = max(fo.exterior.coords, key=lambda a: S(*a)[0]); o.append(label('one office', 262, 96, (*q, 0), c=RED, an='start')); g, b, i = max(hs, key=lambda t: -S(*t[0].centroid.coords[0])[0]); o.append(label('a house', -262, -120, (*g.centroid.coords[0], b['z'][-1]), an='end'))
# 8 ---- work, study, live: the piece of the plan round the south stop
if want(8):
    pc = box(175, -688, 952, -398); cam(8, 563, -543, -22, .565, .6, dy=30); bs = inside(pc); o.append(ground(pc)); o.append(shadow([(g, b['z'][-1]) for g, b, i in bs], pc)); col = {'office': RD2, 'lab': RD2, 'uni': YL, 'school': YL, 'home': WH, 'student': WH}
    for g, b, i in bs: prism(g, b['z'][0], b['z'][-1], col[b['k']], b['z'][1:-1], .9)
    plan_trees(pc, U([g for g, b, i in bs]).buffer(3)); sign(462.9, -613.6, 22, r=20); up()
    o.append(label('study', -235, -150, (*bp[170][0].centroid.coords[0], bp[170][1]['z'][-1]))); o.append(label('work', 20, -205, (*bp[178][0].centroid.coords[0], bp[178][1]['z'][-1]))); o.append(label('live', 268, -120, (*bp[129][0].centroid.coords[0], bp[129][1]['z'][-1]), an='start'))
# 9 ---- rows by the train: the north-west homes, seen from the railway
if want(9):
    rl = mv(G['TRAIN'][0]); t0 = rl.project(Point(-898, 760)); m = rl.interpolate(t0).coords[0]; u = unit(rl.interpolate(t0 - 10).coords[0], rl.interpolate(t0 + 10).coords[0]); u = u if u[0] > 0 else (-u[0], -u[1]); n = (u[1], -u[0]); at = frame(m, u, n)
    pc = quadr(m, u, n, -132, 132, -15, 186); cam(9, *at(0, 84), look=turn(n, 26), scl=1.46, dy=34); bs = inside(pc); o.append(ground(pc)); o.append(L(U([LineString([at(-132, d), at(132, d)]) for d in (-.75, .75)]), '#5B4A42', 1.1)); o.append(shadow([(g, b['z'][-1]) for g, b, i in bs], pc))
    for g, b, i in bs: prism(g, 0, b['z'][-1], RD1 if b['t'] == 'rows' else WH, b['z'][1:-1], .9)
    tram(LineString([at(-136, 0), at(136, 0)]), 62, 4, 23, 3.0, RED, 3.9, ('#B8443C', '#A63A33', '#6E1A1C')); plan_trees(pc, U([g for g, b, i in bs]).buffer(2)); up()
    r4 = max((t for t in bs if t[1]['f'] == 4), key=lambda t: S(*t[0].centroid.coords[0])[0]); r3 = min((t for t in bs if t[1]['t'] == 'rows' and t[1]['f'] == 3), key=lambda t: S(*t[0].centroid.coords[0])[0])
    o.append(label('4 floors', 262, 40, (*r4[0].centroid.coords[0], 14.6), an='start')); o.append(label('3 floors', -262, -70, (*r3[0].centroid.coords[0], 11.4), an='end'))
# 10 ---- open to the fields: the houses at the edge, seen from the fields
if want(10):
    c = U([bp[i][0] for i in (53, 54, 55, 56)]).centroid.coords[0]; u = unit(bp[53][0].centroid.coords[0], bp[56][0].centroid.coords[0]); n = (-u[1], u[0]); at = frame(c, u, n)
    pc = quadr(c, u, n, -128, 100, -118, 150); cam(10, *at(-14, 14), look=turn(n, -24), scl=1.42, dy=30); bs = inside(pc); o.append(ground(pc))
    gaps = [(a[0].centroid.x - c[0]) * u[0] + (a[0].centroid.y - c[1]) * u[1] for a in bs if a[1]['t'] == 'villas' and abs((a[0].centroid.x - c[0]) * n[0] + (a[0].centroid.y - c[1]) * n[1]) < 12]; gaps = sorted(gaps); mids = [(a + b) / 2 for a, b in zip(gaps, gaps[1:])]
    o += [arrow(LineString([at(a, -96), at(a, 80)]), 2.6, RED, 3.4, False) for a in mids if abs(a) < 92]; o.append(shadow([(g, b['z'][-1]) for g, b, i in bs], pc))
    for g, b, i in bs: prism(g, 0, b['z'][-1], WH, b['z'][1:-1], .9)
    plan_trees(pc, U([g for g, b, i in bs]).buffer(2)); up()
    o.append(label('fields', -240, 150, (*at(-60, -80), 0), an='end')); o.append(label('rows behind', 150, -228, (*max((t for t in bs if t[1]['t'] == 'rows'), key=lambda t: S(*t[0].centroid.coords[0])[0])[0].centroid.coords[0], 11.4), an='start'))
# 11 ---- winter sun: a slice through two rows, with the true ray of noon on 21 December (sun due south, 29.4 degrees high)
if want(11):
    gs, gn = bp[35][0], bp[32][0]; e = list(gs.minimum_rotated_rectangle.exterior.coords); a_, b_ = max(zip(e, e[1:]), key=lambda w: math.dist(*w)); u = unit(a_, b_); u = u if u[0] > 0 else (-u[0], -u[1]); n = (-u[1], u[0]); c = ((gs.centroid.x + gn.centroid.x) / 2, (gs.centroid.y + gn.centroid.y) / 2); at = frame(c, u, n)
    sl = quadr(c, u, n, -7, 7, -41, 41); cam(11, *c, look=(-u[0] * math.cos(math.radians(24)) + n[0] * math.sin(math.radians(24)), -u[1] * math.cos(math.radians(24)) + n[1] * math.sin(math.radians(24))), scl=5.4, ky=.36, dy=96)
    ps, pn = gs.intersection(sl), gn.intersection(sl); zs, zn = bp[35][1]['z'], bp[32][1]['z']; b1 = max((x - c[0]) * n[0] + (y - c[1]) * n[1] for x, y in ps.exterior.coords); b2 = min((x - c[0]) * n[0] + (y - c[1]) * n[1] for x, y in pn.exterior.coords); k = 1 / math.tan(math.radians(29.4))
    o.append(plate(sl, '#EFE7DC', 7)); o.append(F(quadr(c, u, n, -7, 7, b1 + 1.5, b2 - 1.5), '#BFD196')); o.append(shadow([(ps, zs[-1]), (pn, zn[-1])], sl, (0, k), .26))
    prism(ps, 0, zs[-1], WH, (), 1.1, faces(sl, zs, 0, 3.0, 1.5)); prism(pn, 0, zn[-1], WH, (), 1.1, faces(sl, zn, 0, 3.0, 1.5))
    A0 = at(2.2, b1); B0 = (A0[0], A0[1] + zs[-1] * k); S0 = (A0[0], A0[1] - 30, zs[-1] + 30 / k); man(*at(1, b1 + 15.5), 'stand2'); man(*at(-2.5, b1 + 17), 'child'); man(*at(4.5, b2 - 2.6), 'walk', True); tree(*at(-4.2, b1 + 8), 'fruit', 4.6); up()
    sx, sy = S(*S0); o.append('<path d="M%.1f %.1fL%.1f %.1f" stroke="#D9A21E" stroke-width="3.2" stroke-dasharray="11 7"/>' % (sx, sy, *S(*B0, 0)) + sun(sx, sy)); o.append(measure((*at(7.6, b1), 0), (*at(7.6, b2), 0)))
    o.append(lab_at('%d m' % round(b2 - b1), (*at(7.6, (b1 + b2) / 2), 0), 0, 50, c=RED)); o.append(label('noon, 21 December', sx - CX + 30, sy - CY - 66, c='#8A6418', an='start')); o.append(label('sun 29° high', sx - CX + 30, sy - CY - 24, c='#8A6418', an='start')); print('winter sun: gap %.1f m, shadow reaches %.1f m' % (b2 - b1, (B0[1] - A0[1]) * n[1]))
# 12 ---- green at every door: a lab and the garden beside it
if want(12):
    g, b = bp[181]; pc = box(330, 645, 506, 838); cam(12, 418, 741, -35, 1.8, .5, dy=30); o.append(ground(pc)); o.append(shadow([(g, b['z'][-1])], pc)); prism(g, 0, b['z'][-1], WH, (), 1.0, windows(b['z'], 3.6, 2.0, .28, .8, shop=1))
    plan_trees(pc, g.buffer(3)); folk(GARD.intersection(pc).buffer(-3), 26); up(); o.append(label('garden', -250, -160, (380, 815, 0), an='end')); o.append(label('lab', 255, 30, (g.centroid.x + 40, g.centroid.y - 30, b['z'][-1]), an='start'))
# 13 ---- fields stay fields: plots of real photos on our own field parcels, with the greenhouses
if want(13):
    cam(13, 15, -190, -30, 1.42, .5, dy=6); pc = box(-150, -338, 172, -38); o.append(ground(pc))
    gh = [P(q) for q in D['greenhouses'] if pc.contains(P(q).centroid)]; o.append(shadow([(g, 4.5) for g in gh], pc, op=.16)); [prism(g, 0, 4.5, ('#EEF7F9', '#C4DCE4', '#6FA3B7'), lw=.8) for g in gh]
    plan_trees(pc, U(gh).buffer(3)); up(); o.append(label('greenhouses', 215, -150, (121, -64, 4.5), an='start')); o.append(label('green walk', -250, 150, (-40, -250, 0), an='end'))
# 14 ---- the old base stays: the photo of 1956 cut to the old base, its buildings standing on it
if want(14):
    zone = Z['Hangars and old base, public']; pc = box(550, 150, 1160, 915).intersection(base); cam(14, 860, 535, -30, .57, .55, dy=30); o.append(ground(pc)); zc = zone.intersection(pc); o.append(photo('base56', (700, 120, 1164, 918), zc, gray=1)); o.append(L(zc.boundary, '#FFFFFF', 2.2))
    old = [g for g in oldp if pc.contains(g.centroid)]; new = inside(pc); o.append(shadow([(g, 8) for g in old] + [(g, b['z'][-1]) for g, b, i in new], pc, op=.24))
    for g in old: prism(g, 0, 8, RD2, (), .8)
    for g, b, i in new: prism(g, 0, b['z'][-1], WH, b['z'][1:-1], .8)
    plan_trees(pc.difference(zc), U([g for g, b, i in new]).buffer(3)); up(); print('old buildings drawn', len(old), 'of', len(oldp))
    o.append(label('photo of 1956', 150, -232, (1040, 700, 0))); o.append(label('new', -262, 60, (*bp[195][0].centroid.coords[0], bp[195][1]['z'][-1]), an='end'))
