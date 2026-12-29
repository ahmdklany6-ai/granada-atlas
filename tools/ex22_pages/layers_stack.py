"""Alternative 1 taken apart into five layers, one above the other in the same view (owner, 29 Dec 2026, after a layer diagram they sent:
the look only, own content). From the top: the buildings by use as blocks without ground; water, green and on foot, streets and train
as line drawings on a thin outline of the plan; and under them the whole plan as a white model on the town around it (with the 2040 houses of
Churriana). Thin upright lines tie the same points of all layers together.
Colours and words of the uses and lines are those of the land-use map of alternative 1 (town_plain.py): stripes mean shops or cafés below.
Every shape comes from the model (TOWN_JSON), the lines of its network (GEO_PKL, key NT) and the owner's train route (train_route.json);
the lengths and areas in the lists are measured here from the same shapes. Water levels: MDT25 along the canals (HANDOFF, version 15).
As in town_3d.html the 31 old buildings are drawn 7 m high and the greenhouses 4 m to the eaves: those two heights are assumed.
Tree tops in the model are drawing. The east branch of the new train is not in TOWN_JSON; it is drawn from the route, 7 m wide like the north one.
Usage: FONT_DIR=.. layers_stack.py TOWN_JSON GEO_PKL OUT_HTML      594 x 841 mm, upright (print with a 594 x 841 page)"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); exec(open(here + '/ideas_page.py').read().split("exec(open(here + '/ideas_page_cells.py')")[0])
from shapely.ops import nearest_points
SCL, KY = .60, .46; RX, RY = math.cos(math.radians(-30)), math.sin(math.radians(-30)); OXC, LV = 1919, (650, 1375, 2100, 2825, 3680)       # where the ground of each layer lies on the sheet
o = ['<rect width="%d" height="%d" fill="#fff"/>' % (W, H)]; st.clear(); random.seed(8); NOTES = []
def level(i):
    global OX, OY
    OX, OY = OXC, LV[i]
dash = lambda a, b: 'stroke-dasharray="%s %s"' % (a, b); segs = lambda g: [l for l in getattr(g, 'geoms', [g]) if l.geom_type == 'LineString' and l.length > 1]; ring = lambda p: [p.exterior.coords, *[i.coords for i in p.interiors]]; longest = lambda g: max(segs(g), key=lambda l: l.length)
Fz = lambda g, c, z: ''.join('<path d="%s" fill="%s" fill-rule="evenodd"/>' % (pth(ring(p), z), c) for p in polys(g)); km = lambda v, d=1: '%.*f km' % (d, v / 1000); km2 = lambda v: '%.2f km²' % (v / 1e6)
NT = G['NT']; net = {k: [mv(l) for l in NT[k].values()] for k in ('car', 'lane', 'field', 'water')}; wkm = [q for l in wk for q in segs(l.intersection(base)) if q.length > 90]; STP = [tuple(p) for p in D['stops']]
GARD, FLDZ, LAWN, PATH, GHG, POND = Z['Gardens and green walks'], Z['Fields'], A(D['lawns']), A(D['paths']), A(D['ghground']), A(D['ponds']); BRG = A([D['bridge']]); ghs = [P(q) for q in D['greenhouses']]
near_ = base.buffer(170); rv = riv.intersection(near_); trn = [longest(mv(G['TRAIN'][i]).intersection(base.buffer(70))) for i in (0, 2)]; trm = mv(G['TRAIN'][2]).intersection(near_)   # the new train where it runs along the north and the east edge
tst = [(x - 443000, y - 4109700) for x, y in json.load(open(here + '/train_route.json'))['stops']]; tst = [p for p in tst if near_.contains(Point(p)) and min(l.distance(Point(p)) for l in trn) < 5 and msl.distance(Point(p)) > 60]
blk = base.difference(U([rb_['main'], rb_['crosswalk'], rb_['streetwalk']])); edge_in = blk.boundary.difference(base.boundary.buffer(2)); thin = U(net['lane'] + net['field']).intersection(base)
def faint(c, t=.5, w=2.4):                                                    # the plan as a thin outline: the edge of the base, the blocks between the streets, the lanes
    c2 = mix(c, t, '#FFFFFF'); return L(edge_in, c2, 1.2, dash(7, 5)) + L(thin, c2, 1.2, dash(7, 5)) + L(base.boundary, c, w, dash(13, 8))
def note(s, pt, dx, dy, c=INK, an='start', size=30, z=0, lead=True):          # a word beside the drawing, with a hair line to what it names
    X, Y = S(*pt, z); x, y = X + dx, Y + dy; w = len(s) * size * .5; x0 = x if an == 'start' else x - w if an == 'end' else x - w / 2; e = (min(max(X, x0), x0 + w), y + 9 if Y > y else y - size * .78); t = ''
    if lead: t = '<path d="M%.1f %.1fL%.1f %.1f" stroke="%s" stroke-width="1.3"/><circle cx="%.1f" cy="%.1f" r="3.6" fill="%s"/>' % (*e, X, Y, c, X, Y, c)
    NOTES.append(t + '<text x="%.1f" y="%.1f" font-size="%s" font-weight="400" fill="%s" text-anchor="%s" style="paint-order:stroke;stroke:#fff;stroke-width:8px;stroke-linejoin:round">%s</text>' % (x, y, size, c, an, s))
def tip(l, d, k, c, w=None):                                                  # an arrow head lying on the ground, at d metres along the line
    t, b = l.interpolate(d), l.interpolate(d - k); n = math.hypot(t.x - b.x, t.y - b.y) or 1; ux, uy = (t.x - b.x) / n, (t.y - b.y) / n; w = w or k * .62
    return F(Polygon([(t.x, t.y), (b.x - uy * w, b.y + ux * w), (b.x + uy * w, b.y - ux * w)]), c)
def star(X, Y, k, c, w): return ''.join('<path d="M%.1f %.1fL%.1f %.1f" stroke="%s" stroke-width="%s" stroke-linecap="round"/>' % (X - k * math.cos(a), Y - k * math.sin(a), X + k * math.cos(a), Y + k * math.sin(a), c, w) for a in (math.pi / 2, math.pi / 6, -math.pi / 6))
def stop(p, r=10.5, c='#1B3557', w=5): X, Y = S(*p); return '<circle cx="%.1f" cy="%.1f" r="%s" fill="#fff" stroke="%s" stroke-width="%s"/>' % (X, Y, r, c, w)
def bands(g, w, gap):                                                         # real stripes at 45 degrees, on one lattice for the whole plan
    t = affinity.rotate(g, -45, origin=(0, 0)); x0, y0, x1, y1 = t.bounds; m = w + gap
    return affinity.rotate(U([box(x0 - 1, k * m, x1 + 1, k * m + w) for k in range(math.floor(y0 / m) - 1, math.ceil(y1 / m) + 1)]).intersection(t), 45, origin=(0, 0))
def head(i, s, rows, dy=-215):
    """the name of a layer at the left, and what it holds. A row is (sign, words): sign None = plain words, a colour = a small square, (kind, colour, ...) = stripes, a line, a dashed or dotted line, a star, a ring or three bars"""
    y = LV[i] + dy; o.append(T(150, y, s, 70, INK, 600, 'start')); y += 64; sign = any(q for q, t in rows)
    for q, t in rows:
        k, c = (q[0], q[1]) if isinstance(q, tuple) else ('sq', q)
        if q and k in ('sq', 'stripe'):
            o.append('<rect x="152" y="%.1f" width="26" height="26" fill="%s"/>' % (y - 25, c))
            if k == 'stripe': o.append(''.join('<path d="M%sZ" fill="%s"/>' % ('L'.join('%.1f %.1f' % (152 + a, y - 25 + b) for a, b in p.exterior.coords), q[2]) for p in polys(bands(box(0, 0, 26, 26), 4.6, 6.2))))
            o.append('<rect x="152" y="%.1f" width="26" height="26" fill="none" stroke="%s" stroke-width="1.6"/>' % (y - 25, q[-1] if k == 'stripe' else mix(c, .45, '#000000')))
        if q and k in ('line', 'dash', 'dot'): o.append('<path d="M150 %.1fh30" stroke="%s" stroke-width="%s" %s/>' % (y - 12, c, 6 if k == 'line' else 4.5, {'line': '', 'dash': dash(8, 5), 'dot': dash(.1, 7.4) + ' stroke-linecap="round"'}[k]))
        if q and k == 'star': o.append(star(165, y - 12, 13, c, 4))
        if q and k == 'ring': o.append('<circle cx="165" cy="%.1f" r="9" fill="#fff" stroke="%s" stroke-width="4"/>' % (y - 12, c))
        if q and k == 'bars': o.append(''.join('<path d="M%d %.1fv24" stroke="%s" stroke-width="4.5"/>' % (156 + 9 * j, y - 24, c) for j in range(3)))
        o.append(T(196 if sign else 152, y, t, 37, '#4A3A33', 400, 'start')); y += 50
# ---- the uses, in the colours of the land-use map: words, roof, wall, line, stripes on the roof (colour, width, gap in metres)
PINK, BRICK, BLUEM, YELM, ORAM, YEL2, PARKC, FIELDC, WATC, NAVY_ = '#F1D3CC', '#B65E58', '#A9C0D8', '#C9A050', '#D98C5F', '#E7CF95', '#B9C07D', '#EDEDD6', '#8DB2D2', '#1B3557'
KIND = {'office': ('Offices, shops below', ORAM, '#8FA9C3', '#34495E', (BLUEM, 9.5, 13)), 'lab': ('Labs', BLUEM, '#8FA9C3', '#34495E', None), 'uni': ('University', YELM, '#AE8A40', '#6B4F17', None), 'school': ('Schools', ORAM, '#C2774C', '#6B3A22', None),
        'home': ('Homes', PINK, '#DDB9B1', '#8E5E55', None), 'homes': ('Homes, shops below', BRICK, '#A3504A', '#5E2622', ('#F3D6CF', 4.2, 5.8)), 'student': ('Student homes, cafés below', ORAM, '#C2774C', '#6B3A22', ('#F6E3D6', 4.2, 5.8)),
        'old': ('Old base, public', YEL2, '#CFB574', '#8F6C22', None), 'glass': ('Greenhouses', '#D5E4EB', '#B3CFDB', '#4C86A1', None)}
use = lambda g, b: 'homes' if b['k'] == 'home' and Z['Homes north'].contains(g.centroid) else b['k']
def block(g, z0, z1, k, floors=(), lw=.9, white=False):
    if white: return prism(g, z0, z1, WH, floors=floors, lw=lw * .9)
    w_, roof, wall, line, stripe = KIND[k]
    prism(g, z0, z1, (roof, wall, line), floors=floors, lw=lw, cap=(lambda p, z: Fz(bands(p, stripe[1], stripe[2]), stripe[0], z) + '<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linejoin="round"/>' % (pth(ring(p), z), line, lw)) if stripe else None)
def blocks(white=False, lw=.9):                                                # everything that stands: in the colours of its use, or white for the model
    for g, b in bp: block(g, b['z'][0], b['z'][-1], use(g, b), b['z'][1:-1] if b['k'] in ('office', 'lab', 'uni') else (), lw, white)
    for g in oldp: block(g, 0, 7, 'old', (), lw, white)
    for g in ghs: prism(g, 0, 4, KIND['glass'][1:4], lw=lw * .8)
    block(BRG, D['bridgez'][0], D['bridgez'][-1], 'lab', D['bridgez'][1:-1], lw, white)
    for x, y in D['columns']: X, Y = S(x, y); st.append((dep(x, y), '<path d="M%.1f %.1fv%.1f" stroke="%s" stroke-width="1.1"/>' % (X, Y, -D['colh'] * SCL, LINE if white else KIND['lab'][3])))
# ==== 0  the buildings by use, standing in the air
level(0); blocks(); up()
# ==== 1  water
level(1); o.append(faint(RED)); o.append(F(rv, '#CFE1EC') + L(rv.boundary, '#5F92B5', 1.3)); w1, w2, w3 = net['water']; pond = POND.buffer(6)
for l in (w1, w2, w3): o.append(L(l, NAVY_, 6.5, dash(15, 8)))
o.append(F(pond, WATC) + L(pond.boundary, NAVY_, 2.2))
for l, ds in ((w1, (520, 1250, 1900, 2600)), (w2, (420, 1100)), (w3, (400, 1000))): o += [tip(l, d, 62, NAVY_) for d in ds]
for p in (w1.coords[0], w2.coords[0], w2.coords[-1], w3.coords[-1]): X, Y = S(*p[:2]); o.append('<circle cx="%.1f" cy="%.1f" r="10" fill="%s" stroke="#fff" stroke-width="2.5"/>' % (X, Y, NAVY_))
rvp = nearest_points(rv, Point(-900, -200))[0].coords[0]; note('Río Dílar', rvp, 10, 62, '#3F7396', 'middle'); note('Water in, 720 m', w1.coords[0][:2], -52, 74, NAVY_, 'end'); note('708 m', w2.coords[0][:2], 34, -22, NAVY_)
note('688 m', w2.coords[-1][:2], -34, 78, NAVY_, 'end'); note('Pool, 676 m', POND.centroid.coords[0], -6, -44, NAVY_, 'middle'); note('Water out, 671 m', w3.coords[-1][:2], -30, 74, NAVY_, 'middle')
# ==== 2  green and on foot: fields, park, the walks and the lanes without cars
level(2); GRN, WALKC, LANEC, FLC, SQC_ = '#7D8B45', '#53461C', '#B8674A', '#B9AB7C', '#F6D9C4'; o.append(F(rp, PARKC)); rpi = rp.difference(rv.buffer(14)).buffer(-7); x0, y0, x1, y1 = rpi.bounds; rpp = prep(rpi)
o.append(''.join('<circle cx="%.1f" cy="%.1f" r="2.6" fill="#97A25F"/>' % S(p.x, p.y) for i in range(int((x1 - x0) / 34) + 1) for j in range(int((y1 - y0) / 34) + 1) for p in [Point(x0 + 34 * i + (j % 2) * 17 + random.uniform(-5, 5), y0 + 34 * j + random.uniform(-5, 5))] if rpp.contains(p)))
o.append(F(FLDZ, FIELDC))
for j, f in enumerate(flds):
    m = f.centroid; o.append(''.join(L(l, '#CFCBA4', 1.0) for d in range(-900, 900, 46) for l in segs(affinity.rotate(LineString([(m.x - 900, m.y + d), (m.x + 900, m.y + d)]), 12.5 if j % 2 else 102.5, origin=m).intersection(f.buffer(-5)))))
o.append(F(GARD, PARKC) + F(GHG, '#E3ECEC') + ''.join(F(g, KIND['glass'][1]) for g in ghs)); o.append(faint(GRN, .35)); o.append(L(U([GARD, rp]).boundary, '#6F7B3C', 1.5))
o += [L(l.intersection(base), FLC, 2.6) for l in net['field']]; o += [L(l, LANEC, 4) for l in net['lane']]; o += [F(p, SQC_) + L(p.boundary, '#B98A6B', 1.4) for p in polys(sqs)]
for l in wkm: o.append(L(l, '#FFFFFF', 9) + L(substring(l, 40, l.length - 40), WALKC, 4.6, dash(17, 10)) + tip(l, l.length, 62, WALKC) + tip(LineString(l.coords[::-1]), l.length, 62, WALKC))
o += [star(*S(*p.centroid.coords[0]), 21, RED, 5.5) for p in polys(sqs)]
big = max(flds, key=lambda f: f.area).representative_point().coords[0]; note('Fields', big, 0, 10, '#6B6E22', 'middle', lead=False); note('River park', (-560, -330), -10, 74, '#56602A', 'middle'); note('Park', (960, 150), 70, -52, '#56602A')
# ==== 3  streets and train
level(3); o.append(faint('#C98A4A', .4)); o += [L(l, '#9C7A1E', 9.5) + L(l, YEL, 7) for l in net['car']]; o += [L(l, '#fff', 8) + L(l, NAVY_, 5, dash(.1, 11) + ' stroke-linecap="round"') for l in trn]
o += [L(l, '#9A5220', 13.5) + L(l, ORA, 10.5) for l in cr]; din, dout = sorted(msl.project(Point(c)) for c in (msl.intersection(base).coords[0], msl.intersection(base).coords[-1])); ms_ = substring(msl, max(0, din - 215), dout - 50)                     # ends before the bend to the bridge, so the head lies on the straight street
o.append(arrow(ms_, 40, RED, 2.4)); o.append(L(substring(ms_, 130, ms_.length - 130), '#FFFFFF', 4.6, dash(.1, 13) + ' stroke-linecap="round"'))
o += [L(Point(p).buffer(300, 48).boundary, INK, 2, dash(10, 7)) for p in STP]; o += [stop(p) for p in STP]; o += [stop(p, 8, NAVY_, 4) for p in tst]
east = lambda l: max((l.coords[0], l.coords[-1]), key=lambda c: RX * c[0] + RY * c[1])[:2]
note('Main street with train', ms_.interpolate(110).coords[0], -40, -8, RED, 'end'); note('New train', longest(trn[0]).interpolate(.42, True).coords[0], -36, -50, NAVY_, 'end'); note('Cross street', east(cr[1]), 34, 4, '#9A5220')
note('300 m around a stop', (STP[0][0] - 300 * RY * .6 + 300 * RX * .8, STP[0][1] + 300 * RX * .6 + 300 * RY * .8), 44, -86, INK)
# ==== 4  the whole plan, on the town around it
level(4); far = base.buffer(590); fd_ = lambda g: min(1, max(0, (base.distance(g) - 110) / 480)); rings_ = [base.buffer(b) for b in (120, 240, 360, 480, 590)]
for i, b in enumerate(rings_): o.append(F(rd.intersection(b.difference(rings_[i - 1] if i else base)), mix('#E9E0D4', i / 5.4, '#FFFFFF')))
tw2 = sorted([(Polygon(q[1][0] if isinstance(q[1][0][0], list) else r(q[1][0])).buffer(0), q[0], i >= len(D['town']) - 159) for i, q in enumerate(D['town'])], key=lambda t: -dep(t[0].centroid.x, t[0].centroid.y)); n40 = 0
for g, f, new in tw2:                                                          # today's buildings fade with the distance; the 2040 houses of Churriana (the last 159 of the list) do not
    if not far.intersects(g) or base.buffer(-5).intersects(g) or g.area < 25: continue
    t = 0 if new else fd_(g) * .92; n40 += new
    for p in polys(g): o.append('<path d="%s" fill="%s"/><path d="%s" fill="%s"/>' % (pth([p.exterior.coords]), mix('#CFC3B4', t, '#FFFFFF'), pth([p.exterior.coords], f * 3.3), mix('#F3EDE4', t, '#FFFFFF')))
print('2040 houses drawn: %d of 159' % n40)
o.append(F(rp, '#CBDAA2') + F(riv.intersection(base.buffer(330)), '#9CC4DC')); o.append(F(base, '#F6F1E7')); o.append(F(GARD, '#B7CC8A'))
for j, f in enumerate(flds):
    f = f.buffer(-2, join_style=2)
    if f.is_empty: continue
    m = f.centroid; o.append(F(f, ('#E9E8BE', '#F0EAC6', '#E1E4B1')[j % 3]))
    o.append(''.join(L(l, '#C7C98C', .9) for d in range(-900, 900, 24) for l in segs(affinity.rotate(LineString([(m.x - 900, m.y + d), (m.x + 900, m.y + d)]), 12.5 if j % 2 else 102.5, origin=m).intersection(f.buffer(-4)))))
o.append(F(LAWN, '#C8D8A2') + F(PATH, '#F3EAD8') + F(GHG, '#E6EEEE') + F(trm.buffer(3.5), '#BDB1A7'))
for k, c in (('crosswalk', '#EFE7DC'), ('cross', '#D6CEC6'), ('streetwalk', '#EFE7DC'), ('street', '#D6CEC6'), ('lanes', '#E6DED3'), ('fieldlanes', '#EFE6D2'), ('walks', '#F1E4C4'), ('train', '#BDB1A7')): o.append(F(rb_[k].intersection(near_ if k == 'train' else base), c))
o.append(F(rb_['water'].buffer(2.2), '#5E9DBE') + F(POND, '#5E9DBE') + ''.join(F(rb_[k], c) for k, c in (('main', '#EFE7DC'), ('cars', '#CFC8C1'), ('bikes', '#D98B76'), ('grass', '#A9BE78'), ('rails', '#5B4A42'))) + F(sqs, '#F1D488') + F(A(D['brick']), '#E3C6B3'))
o.append(L(base.boundary, '#6E1A1C', 2.2)); o.append(shadow([(g, b['z'][-1]) for g, b in bp] + [(g, 7) for g in oldp] + [(g, 4) for g in ghs], base, op=.17)); blocks(True, .8)
tk = prep(U([solid.buffer(3), rb_['main'], rb_['cross'], rb_['street']]))
for x, y, kd in D['trees']:
    if tk.contains(Point(x, y)): continue
    X, Y = S(x, y, 5); rr = random.uniform(2.6, 3.7) * (.72 if kd == 2 else 1); st.append((dep(x, y), '<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s"/>' % (X, Y, rr, rr * .92, random.choice(('#6F9A45', '#82AB55', '#5F8A3C', '#94B866')))))
up()
# ==== the same points on every layer, tied by upright lines
def tie(pt, a, b, c, za=0, w=1.5):
    level(a); p = S(*pt, za); level(b); q = S(*pt); s = '<path d="M%.1f %.1fV%.1f" stroke="%s" stroke-width="%s" opacity=".85"/>' % (*p, q[1], c, w)
    for i in range(a, b + 1): level(i); X, Y = S(*pt, za if i == a else 0); s += '<circle cx="%.1f" cy="%.1f" r="4" fill="#fff" stroke="%s" stroke-width="1.5"/>' % (X, Y, c)
    return s
vx = [(a, g, b) for g, b in bp for a in g.exterior.coords[:-1]]; ext = lambda f: max(vx, key=lambda t: f(*t[0][:2]))
for a, g, b in (ext(lambda x, y: -(RX * x + RY * y)), ext(lambda x, y: RX * x + RY * y), ext(lambda x, y: dep(x, y)), ext(lambda x, y: x)): o.append(tie(a[:2], 0, 4, '#C46A5E', b['z'][-1]))
for p in STP: o.append(tie(p, 0, 4, RED))
for p in (w1.coords[0], w2.coords[0], w2.coords[-1], POND.centroid.coords[0], w3.coords[-1]): o.append(tie(p[:2], 1, 4, '#5F92B5'))
o += NOTES
# ==== words: every number is measured here from the shapes that are drawn
inb = lambda ls: sum(l.intersection(base).length for l in ls); fa = lambda ks: sum(g.area * int(b['f']) for g, b in bp if b['k'] in ks) + (BRG.area * (len(D['bridgez']) - 1) if 'lab' in ks else 0); tot = fa(('office', 'lab', 'uni', 'school', 'home', 'student'))
print('floor area: work %.1f%%, homes %.1f%%, study %.1f%% of %.0f m2' % (100 * fa(('office', 'lab')) / tot, 100 * fa(('home', 'student')) / tot, 100 * fa(('uni', 'school')) / tot, tot))
print('canals %.0f m; walks %.0f m; brick lanes %.0f m; field lanes %.0f m; main street %.0f m; cross streets %.0f m; new streets %.0f m (inside the base); new train stops drawn %d' % (sum(l.length for l in net['water']), inb(wk), inb(net['lane']), inb(net['field']), inb([msl]), inb(cr), inb(net['car']), len(tst)))
sw = lambda k: (('stripe', KIND[k][1], KIND[k][4][0], KIND[k][3]) if KIND[k][4] else KIND[k][1], KIND[k][0])
o.append(T(150, 205, 'Alternative 1 in five layers', 104, INK, 600, 'start')); o.append(T(152, 276, 'The plan for the air base of Armilla, taken apart.', 44, GREY, 400, 'start'))
head(0, 'Buildings by use', [sw(k) for k in ('office', 'lab', 'uni', 'school', 'homes', 'home', 'student', 'old', 'glass')], -170)
head(1, 'Water', [(('dash', NAVY_), 'Open canals, %s' % km(sum(l.length for l in net['water']))), (WATC, 'Pool'), (None, 'The water falls 49 m from the'), (None, 'south tip to the river, by gravity.'), (None, 'Levels in metres above the sea.')])
head(2, 'Green and on foot', [(FIELDC, 'Fields, %s' % km2(FLDZ.area)), (PARKC, 'Park, %s' % km2(GARD.area)), (PARKC, 'River park, outside the base, %s' % km2(rp.area)), (('dash', WALKC), '%d green walks, %s' % (len(wk), km(inb(wk)))),
                                (('line', LANEC), '%d brick lanes, no cars, %s' % (len(net['lane']), km(inb(net['lane'])))), (('line', FLC), '%d field lanes, %s' % (len(net['field']), km(inb(net['field'])))), (('star', RED), 'A square at every stop')], -250)
head(3, 'Streets and train', [(('line', RED), 'Main street with train, %s,' % km(inb([msl]))), (None, '40 m wide'), (('line', ORA), '%d cross streets, %s' % (len(cr), km(inb(cr)))), (('line', YEL), 'New streets, %s' % km(inb(net['car']))),
                                (('ring', NAVY_), '%d stops, 300 m around each' % len(STP)), (('dot', NAVY_), 'New train along the edge')], -235)
head(4, 'The whole plan', [(None, 'The air base of Armilla, %s,' % km2(base.area)), (None, 'on the town around it.')], -360)
nx, ny, k_ = 250, 4070, 300; level(4); n_ = (nx + SCL * RY * k_, ny - SCL * KY * RX * k_); d_ = math.dist((nx, ny), n_); ux, uy = (n_[0] - nx) / d_, (n_[1] - ny) / d_        # north, lying on the ground
o.append('<path d="M%.1f %.1fL%.1f %.1f" stroke="%s" stroke-width="3"/>' % (nx, ny, *n_, INK) + pf([n_, (n_[0] - ux * 30 - uy * 11, n_[1] - uy * 30 + ux * 11), (n_[0] - ux * 30 + uy * 11, n_[1] - uy * 30 - ux * 11)], INK) + T(n_[0] - 24, n_[1] - 8, 'N', 36, INK, 600))
open(sys.argv[3], 'w').write('<!doctype html><meta charset="utf-8"><style>%s@page{size:594mm 841mm;margin:0}body{margin:0}svg{display:block;width:594mm;height:841mm;font-family:Plex}</style><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d"><defs>%s</defs>%s</svg>' % (ff, W, H, ''.join(defs), ''.join(o)))
