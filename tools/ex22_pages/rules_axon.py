"""Building principles of alternative 1 on one tilted piece of the plan, with a ring of six round pictures (owner, 29 Dec 2026, after an
open-space diagram they sent: the look only, own drawing). Each principle has one colour, in its picture and on the buildings.
Usage: FONT_DIR=.. rules_axon.py TOWN_JSON GEO_PKL OUT_HTML     841 x 594 mm"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); VIEW = (1511, 1440, .55, .766, .643, 1.6)
exec(open(here + '/concept_axon.py').read().split('# ==== the drawing')[0])
o, crop = [], base.intersection(box(-500, -760, 1400, 1300)); st.clear(); seen.clear(); BG = '#F7EFE4'
TALL, SHOP, HOME, ROW, GRN, OLD = '#A8322D', '#E08A45', '#F0C64F', '#C9705A', '#7FA444', '#C99F4C'; crop_line = lambda: L(base.boundary.intersection(crop.buffer(1)), '#992B2A', 8, 'stroke-dasharray="34 14 8 14"')   # only the real edge of the base
o.append('<rect width="%d" height="%d" fill="%s"/>' % (W, H, BG)); CX, CY, AX, AY = 2100, 1470, 1610, 1115
fd = lambda g: min(1, max(0, (crop.distance(g) - 40) / 900)); zz = [crop.buffer(b) for b in (150, 350, 550, 750, 940)]; rd_ = U([rd, A(D['around']).boundary.buffer(.1)])
for i, b in enumerate(zz): o.append(F(rd.intersection(b if i == 0 else b.difference(zz[i - 1])), mix('#EADCCB', (i + .5) / 5.5)))
for g, f in sorted(tw, key=lambda t: -dep(t[0].centroid.x, t[0].centroid.y)):
    t = fd(g)
    if t < 1 and g.area > 20: o.append(''.join('<path d="%s" fill="%s"/>' % (pth([p.exterior.coords], a), mix(c, t, BG)) for p in polys(g) for a, c in ((0, '#DCCBB8'), (f * 3.3, '#F1E6D8'))))
o.append('<ellipse cx="%d" cy="%d" rx="%d" ry="%d" fill="none" stroke="#fff" stroke-width="42"/>' % (CX, CY, AX, AY)); inn = lambda g: g.intersection(crop)
o.append(F(affinity.translate(crop, 10, -22), '#29100C', 'opacity=".10"')); o.append(F(crop, '#F3EAD8'))
for i, f in enumerate(flds):
    f = inn(f.buffer(-4, join_style=2)); c = f.centroid
    if f.is_empty: continue
    o.append(F(f, ('#E6E7B6', '#EEE7BE', '#DDE2A8')[i % 3])); o.append(''.join(L(affinity.rotate(LineString([(c.x - 900, c.y + d), (c.x + 900, c.y + d)]), 12.5 if i % 2 else 102.5, origin=c).intersection(f.buffer(-8)), '#C3C77A', 2.4) for d in range(-700, 700, 26)))
for k, c in (('Offices, shops below', '#F6E0CD'), ('Labs', '#E6EAE8'), ('University', '#EFE4CB'), ('Hangars and old base, public', '#F5E4B8'), ('Homes', '#F6EBCB'), ('Homes north', '#F6EBCB'), ('Student homes, cafés below', '#F6EBCB'), ('Schools', '#EFE4CB')): o.append(F(inn(Z[k]), c))
o.append(F(inn(park), '#A9C46C')); o.append(F(inn(park.buffer(-10)), '#8FB04E')); o.append(F(inn(A(D['ghground'])), '#DCE8EA'))
for k, c in (('street', '#FFFFFF'), ('fieldlanes', '#FFFDF4'), ('lanes', '#FFFFFF'), ('water', RIV)): o.append(F(inn(A(rb[k])), c))
o.append(F(inn(A(D['ponds'])), RIV)); o.append(F(inn(A(D['squares']).buffer(8)), '#D9764F'))
o += [L(inn(l), '#FFFFFF', 17, 'stroke-linecap="round"') + L(inn(l), '#F2DE9A', 10, 'stroke-linecap="round"') for l in wk]; o += [L(inn(l), '#FFFFFF', 34) + L(inn(l), '#D9A898', 24) for l in cr]
m_ = inn(msl); o.append(L(m_, '#FFFFFF', 74) + L(m_, RED, 60) + L(m_, '#FFFFFF', 13, 'stroke-dasharray="1 34" stroke-linecap="round"')); o.append(crop_line())
# trees, then buildings one by one
hold = U([msl.buffer(32)] + [l.buffer(16) for l in cr] + [U([affinity.translate(l, RY * -k, -RX * k).buffer(12) for k in (0, 14, 28)]) for l in wk]); gz = inn(park)
[try_tree(t[0], t[1], .8, 24) for t in D['trees'] if gz.contains(Point(t[0], t[1]))]
def put(g, z0, z1, top, side, line, op, lw=2.0, floors=()):
    n = len(st); solid_(g, z0, z1, top, side, line, lw, floors); st[n:] = [(a, '<g opacity="%s">%s</g>' % (op, b)) for a, b in st[n:]]
tot = [b['f'] + (2 if b['k'] == 'home' and b['z'][0] > 5 else 0) for b in D['b']]
for b, n in zip(D['b'], tot):
    g = P(b['p'])
    if not crop.contains(g.centroid): continue
    z, k = b['z'], b['k']; fl_ = z[1:-1]
    if k in ('home', 'student') and z[0] < 1: c = ROW if b.get('t') == 'rows' and g.centroid.y > 600 and g.centroid.x < 200 else HOME; put(g, 0, z[-1], mix(c, .25, '#FFFFFF'), c, mix(c, .45, '#000000'), 1, 2.2)
    elif n >= 6: put(g, 5, z[-1], '#E9B7AE', '#C9665C', '#6E1A1C', .88, 2.6, fl_[1:])
    else: put(g, 5 if z[0] < 1 else z[0], z[-1], '#FFFFFF', '#F3E9DD', '#9A8576', .86, 2.0, fl_[1:] if z[0] < 1 else fl_)
    if z[0] < 1 and k not in ('home', 'student'): c = SHOP if k == 'office' else '#EFE3D6'; q = len(st); solid_(g, 0, 5.2, c, c, '#A9561F' if k == 'office' else '#9A8576', 1.6); st[q:] = [(a + 30, b_) for a, b_ in st[q:]]
for q in D['old']:
    if crop.contains(P(q).centroid): put(P(q), 0, 9, mix(OLD, .2, '#FFFFFF'), OLD, '#6B4E17', 1, 2.4)
put(A([D['bridge']]), D['bridgez'][0], D['bridgez'][-1], '#FFFFFF', '#F3E9DD', '#9A8576', .9)
for q in D['greenhouses']: put(P(q), 0, 9, '#DDEFF5', '#A9CFDE', '#5C93AB', .9, 1.8)
# short arrows from work buildings to the nearest green
for b in D['b']:
    g = P(b['p'])
    if b['k'] not in ('office', 'lab', 'uni') or b['z'][0] > 1 or not crop.contains(g.centroid): continue
    from shapely.ops import nearest_points
    p, q = nearest_points(g, gz)
    if 22 < p.distance(q) < 71 and LineString([p, q]).distance(msl) > 45: k = (p.distance(q) + 26) / p.distance(q); o.append(arrow(LineString([p, (p.x + (q.x - p.x) * k, p.y + (q.y - p.y) * k)]), 8, '#2F5A26', 2.8, False))
o += [s for _, s in sorted(st, key=lambda t: -t[0])]
o += [ic('train', *p, 120) for p in D['stops']]
gt = lambda x, y, a, s, z, c, w=700, h='#fff': GT(x, y, a, s, z, c, w, 'middle', 2).replace('<text', '<text style="paint-order:stroke;stroke:%s;stroke-width:%spx;stroke-linejoin:round"' % (h, 9))
o += [gt(-60, 520, 12.5, 'FIELDS', 84, '#7C7F2E', h='#E6E7B6')]
# ---- the ring of six pictures
def ring(t, s, col, pale, body, low):
    cx, cy = CX + AX * math.cos(math.radians(t)), CY + AY * math.sin(math.radians(t)); r_ = 232; q = r_ + (62 if low else 24); i = 'r%d' % t
    path = 'M%.1f %.1fa%d %d 0 0 0 %d 0' % (cx - q, cy, q, q, 2 * q) if low else 'M%.1f %.1fa%d %d 0 0 1 %d 0' % (cx - q, cy, q, q, 2 * q)
    return '<circle cx="%.1f" cy="%.1f" r="%d" fill="#fff"/><clipPath id="c%s"><circle cx="%.1f" cy="%.1f" r="%d"/></clipPath><circle cx="%.1f" cy="%.1f" r="%d" fill="%s"/><g clip-path="url(#c%s)"><g transform="translate(%.1f %.1f)">%s</g></g><circle cx="%.1f" cy="%.1f" r="%d" fill="none" stroke="%s" stroke-width="9"/><path id="p%s" d="%s" fill="none"/><text font-size="50" font-weight="600" letter-spacing="1.5" fill="%s" text-anchor="middle"><textPath href="#p%s" startOffset="50%%">%s</textPath></text>' % (cx, cy, r_ + 18, i, cx, cy, r_, cx, cy, r_, pale, i, cx, cy, body, cx, cy, r_, col, i, path, mix(col, .15, '#000000'), i, s)
B_ = lambda x, y, w, h, c: '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (x, y, w, h, c); G_ = lambda y, c: B_(-240, y, 480, 300, c)
def tower(x, y, w, n, c, wc, fh=19): return B_(x, y - n * fh, w, n * fh, c) + ''.join(B_(x + 7, y - n * fh + 6 + i * fh, w - 14, 8, wc) for i in range(n))
def roof(x, y, w, h, c, wc): return '<path d="M%d %dv%dh%dv%dz" fill="%s"/>' % (x, y, -h, w, h, c) + ''.join(B_(x + 9 + i * 26, y - h + 10 + j * 28, 13, 15, wc) for i in range(int((w - 10) // 26)) for j in range(int(h // 28)))
pp = lambda s, c: dark(s, c); shade = lambda c, t: mix(c, t, '#FFFFFF')
w1 = shade(TALL, .82); a1 = shade(TALL, .5)
p1 = G_(120, a1) + tower(-60, 120, 84, 15, TALL, w1) + tower(34, 120, 74, 9, TALL, w1) + tower(-146, 120, 76, 8, TALL, w1) + tower(118, 120, 60, 4, a1, w1) + tower(-218, 120, 62, 4, a1, w1) + pp(FP.tram(-140, 178, 1.05, length=250), '#6E1A1C') + ''.join(B_(-124 + i * 45, 118, 33, 19, w1) for i in range(5))
w2, a2 = shade(SHOP, .8), shade(SHOP, .45); d2 = '#A9561F'
p2 = B_(-240, -240, 480, 180, a2) + ''.join(B_(-205 + i * 84, y, 50, 40, w2) for i in range(5) for y in (-190, -122)) + B_(-240, -60, 480, 16, d2) + ''.join(B_(-215 + i * 146, -38, 118, 158, '#fff') for i in range(3)) + ''.join('<path d="M%d -44h42l-5 34h-42z" fill="%s"/>' % (-240 + i * 42, d2 if i % 2 else '#fff') for i in range(12)) + G_(120, a2) + pp(FP.person(-130, 152, 1.45, bag=INK), d2) + pp(FP.person(-20, 152, 1.45, pose='stand', dress=True, hs='bun'), d2) + pp(FP.person(34, 152, 1.45, True, 'stand', cup=True), d2) + pp(FP.person(140, 152, 1.45, True), d2)
d3 = '#8A6418'; w3, a3 = shade(HOME, .75), HOME
p3 = G_(110, shade(HOME, .35)) + roof(-205, 110, 236, 190, d3, w3) + ''.join(roof(x, y, 62, 62, '#C8932B', w3) for x, y in ((62, 110), (146, 110))) + ''.join(pp(FP.tree(x, 116, 1.3), '#A98435') for x in (48, 136, 214)) + pp(FP.person(-70, 196, 1.0), d3) + pp(FP.person(92, 168, 1.15, pose='walk', flip=True), d3) + pp(FP.child(130, 168, 1.15, flip=True), d3)
w4, a4 = shade(ROW, .75), shade(ROW, .45); d4 = '#8E3F2E'
p4 = G_(90, a4) + pp(FP.tram(-330, 92, 1.0, length=250), d4) + ''.join(B_(-222 + i * 42, 34, 31, 18, w4) for i in range(3)) + ''.join(roof(x, 90, 58, 118 + (i % 2) * 10, ROW, w4) for i, x in enumerate((-66, -8, 50))) + ''.join(roof(x, 90, 46, 60, d4, w4) for x in (140,)) + ''.join('<path d="M-240 %dh480" stroke="%s" stroke-width="7"/>' % (y, shade(ROW, .2)) for y in (122, 146, 170, 194)) + pp(FP.tree(212, 94, 1.3), d4)
d5 = '#3F6A2C'; a5 = shade(GRN, .35)
p5 = G_(104, a5) + roof(-232, 104, 110, 170, shade(GRN, .45), '#fff') + ''.join(pp(FP.tree(x, 112, k, kd), GRN) for x, k, kd in ((-86, 2.4, 'round'), (24, 2.7, 'tall'), (190, 2.8, 'round'))) + pp(FP.bench(105, 148, 1.5), d5) + pp(FP.person(86, 148, 1.5, True, 'sit'), d5) + pp(FP.person(128, 148, 1.5, False, 'sit', hs='bun'), d5) + pp(FP.person(-60, 152, 1.5), d5) + pp(FP.dog(10, 158, 1.3), d5)
d6 = '#6B4E17'; a6 = shade(OLD, .4)
p6 = G_(100, a6) + '<path d="M-190 100V-20Q-20 -150 150 -20V100z" fill="%s"/><path d="M-130 100V6Q-20 -78 90 6V100z" fill="#FFF8E4"/><path d="M-76 100V-26M-20 100V-36M36 100V-26" stroke="%s" stroke-width="6"/>' % (OLD, OLD) + pp(FP.tree(196, 106, 2.2), GRN) + pp(FP.person(-96, 146, 1.4), d6) + pp(FP.person(-10, 146, 1.4, pose='stand', dress=True, hs='long'), d6) + pp(FP.child(34, 146, 1.4), d6) + pp(FP.person(116, 146, 1.4, True), d6)
o += [ring(207, 'ROWS BY THE TRAIN', ROW, shade(ROW, .88), p4, 0), ring(246, 'HIGH BY THE STOPS', TALL, shade(TALL, .9), p1, 0), ring(296, 'SHOPS AT STREET LEVEL', SHOP, shade(SHOP, .85), p2, 0), ring(28, 'OLD BASE STAYS', OLD, shade(OLD, .85), p6, 1), ring(62, 'BIG WORK, SMALL HOMES', '#D9A92F', shade(HOME, .8), p3, 1), ring(150, 'GREEN CLOSE TO WORK', GRN, shade(GRN, .82), p5, 1)]
open(sys.argv[3], 'w').write('<!doctype html><meta charset="utf-8"><style>%s@page{size:841mm 594mm;margin:0}body{margin:0}svg{display:block;width:841mm;height:594mm;font-family:Plex}</style><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d">%s</svg>' % (ff, W, H, ''.join(o)))
