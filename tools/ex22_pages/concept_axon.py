"""Alternative 1 as one tilted concept drawing (owner, 29 Dec 2026, after a park diagram they sent: the look only, own drawing):
pale town, coloured streets and walks as arrows on the ground, a few key buildings, tags, small icons and people in one dark colour.
Usage: FONT_DIR=.. concept_axon.py TOWN_JSON GEO_PKL OUT_HTML     841 x 594 mm, 5 units = 1 mm, 1 unit = 1 m on the ground"""
import sys, os, re, json, math, pickle, base64, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union as U, substring
from shapely import affinity
import flat_people as FP
D = json.load(open(sys.argv[1])); G = pickle.load(open(sys.argv[2], 'rb')); W, H = 4205, 2970; OX, OY, KY, RX, RY, SCL = globals().get('VIEW') or (2230, 1590, .57, .92, -.39, 1)                      # RX, RY: the ground direction that points right on the paper
BG, INK, NAVY, SOFT, RED, TER, YEL, ORA = '#F8F1E8', '#29100C', '#1B3557', '#9DB0BF', '#992B2A', '#C9705A', '#F0C64F', '#E08A45'; GR, GR2, GRD, RIV = '#8FB04E', '#C7D59A', '#4F7A3A', '#7DB2D3'
S = lambda x, y, z=0: (OX + SCL * (RX * x + RY * y), OY - SCL * (KY * (-RY * x + RX * y) + z)); dep = lambda x, y: -RY * x + RX * y; r = lambda q: list(zip(q[::2], q[1::2])); random.seed(4); o = []
def pth(rings, z=0): return ''.join('M' + 'L'.join('%.1f %.1f' % S(a[0], a[1], z) for a in q) + 'Z' for q in rings)
def polys(g): return [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and p.area > 1]
def F(g, c, x=''): return ''.join('<path d="%s" fill="%s" fill-rule="evenodd" %s/>' % (pth([p.exterior.coords, *[i.coords for i in p.interiors]]), c, x) for p in polys(g))
def L(g, c, w, x=''): return ''.join('<path d="M%s" fill="none" stroke="%s" stroke-width="%s" stroke-linejoin="round" %s/>' % ('L'.join('%.1f %.1f' % S(*a[:2]) for a in l.coords), c, w, x) for l in getattr(g, 'geoms', [g]) if l.geom_type == 'LineString')
P = lambda q: Polygon(r(q[0]) if isinstance(q[0], list) else r(q), [r(h) for h in q[1:]] if isinstance(q[0], list) else None).buffer(0); A = lambda v: U([P(q) for q in v]); mv = lambda g: affinity.translate(g, -443000, -4109700)
def mix(c, t, bg=BG): f = lambda h: [int(h[i:i + 2], 16) for i in (1, 3, 5)]; return '#%02X%02X%02X' % tuple(round(a + (b - a) * t) for a, b in zip(f(c), f(bg)))
def arrow(l, w, c, hd=2.4, both=True, x=''):                                # a flat arrow lying on the ground
    n = hd * w * 1.15; a = n if both else 0; body = substring(l, a * .9, l.length - n * .9).buffer(w / 2, cap_style=2); hs = []
    for d0, d1 in ([(l.length, l.length - n)] + ([(0, n)] if both else [])):
        t, b = l.interpolate(d0), l.interpolate(d1); k = math.hypot(t.x - b.x, t.y - b.y); ux, uy = (t.x - b.x) / k, (t.y - b.y) / k; hs.append(Polygon([(t.x, t.y), (b.x - uy * w * hd / 2, b.y + ux * w * hd / 2), (b.x + uy * w * hd / 2, b.y - ux * w * hd / 2)]))
    return F(U([body] + hs), c, x)
def GT(x, y, ang, s, size, c, w=700, an='middle', ls=0):                                # words lying on the ground
    ux, uy = math.cos(math.radians(ang)), math.sin(math.radians(ang)); V = lambda a, b: (RX * a + RY * b, -KY * (-RY * a + RX * b)); a, b = V(ux, uy); e, f = V(-uy, ux); X, Y = S(x, y)
    return '<text transform="matrix(%.3f %.3f %.3f %.3f %.1f %.1f)" font-size="%s" font-weight="%s" fill="%s" text-anchor="%s" letter-spacing="%s">%s</text>' % (a, b, -e, -f, X, Y, size, w, c, an, ls, s)
base, riv, rp, flds = A(D['base']), A(D['river']), A(D['riverpark']), [P(q) for q in D['fields']]; Z = {k: A(v) for k, v in D['zones'].items()}; msl = LineString(r(D['main'])); q0 = msl.project(Point(575, 1360)); msl = substring(msl, q0, msl.length); cr, wk = [mv(l) for l in G['cr']], [mv(l) for l in G['wk']]
# ---- pale town, fading outwards
o.append('<rect width="%d" height="%d" fill="%s"/>' % (W, H, BG))
fade = lambda g: min(1, max(0, (base.distance(g) - 120) / 1000)); rd = U([P(q) for q in D['roads']]); rings_ = [base.buffer(b) for b in (150, 350, 550, 750, 950, 1100)]
for i, b in enumerate(rings_): z = b if i == 0 else b.difference(rings_[i - 1]); o.append(F(rd.intersection(z), mix('#EADCCB', i / 6)))
tw = [(Polygon(q[1][0] if isinstance(q[1][0][0], list) else r(q[1][0])).buffer(0), q[0]) for q in D['town']]; tw.sort(key=lambda t: -dep(t[0].centroid.x, t[0].centroid.y))
for g, f in tw:
    t = fade(g)
    if t < 1 and g.area > 20: z = f * 3.3; m = affinity.translate(g, 0, 0); o.append(''.join('<path d="%s" fill="%s"/>' % (pth([p.exterior.coords], a), mix(c, t)) for p in polys(m) for a, c in ((0, '#DCCBB8'), (z, '#F1E6D8'))))
# ---- ground of the plan
o.append(F(base, '#F2E9D6')); o.append(F(rp, GR2)); rn = [Point(p) for p in ()]
for i, f in enumerate(flds):
    c = f.centroid; o.append(F(f.buffer(-5, join_style=2), ('#E3E3AE', '#ECE4B4', '#D8DD9E')[i % 3])); rows = [affinity.rotate(LineString([(c.x - 900, c.y + d), (c.x + 900, c.y + d)]), 12.5 if i % 2 else 102.5, origin=c).intersection(f.buffer(-12)) for d in range(-600, 600, 26)]
    o.append(''.join(L(q, '#B9BE6B', 2.6, 'stroke-linecap="round"' + (' stroke-dasharray="1 9" stroke-width="6"' if i % 3 == 0 else '')) for q in rows if not q.is_empty))
for k, c in (('Offices, shops below', '#F3DCC6'), ('Labs', '#DCE6EC'), ('University', '#F1DDB0'), ('Hangars and old base, public', '#F6E2B0'), ('Homes', '#F4DCD3'), ('Homes north', '#F4DCD3'), ('Student homes, cafés below', '#F4DCD3'), ('Schools', '#F0CDB2'), ('Gardens and green walks', GR2)): o.append(F(Z[k], c))
park = Z['Gardens and green walks']; o.append(F(park.buffer(-14), '#B4CB7C')); o.append(F(A(D['ghground']), '#D5E6EC')); o.append(F(riv, RIV)); rb = D['ribbons']
for k, c in (('street', '#FFFFFF'), ('fieldlanes', '#FFFDF4'), ('lanes', '#FFFFFF'), ('water', RIV)): o.append(F(A(rb[k]), c))
o.append(F(A(D['ponds']), RIV)); o.append(F(A(D['squares']).buffer(6), YEL)); o.append(L(base.exterior if base.geom_type == 'Polygon' else base.boundary, '#8A7A6A', 4, 'stroke-dasharray="18 12"'))
# ---- streets and walks: arrows on the ground
o += [arrow(l, 24, '#FFFFFF', 2.7, i in (0, 1)) + arrow(l, 14, GRD, 3.7, i in (0, 1)) for i, l in enumerate(wk)]
o += [arrow(l, 24, TER, 3.1, i < 2) + L(substring(l, 60, l.length - 60), '#F7DCCF', 3, 'stroke-dasharray="14 12"') for i, l in enumerate(cr)]
o.append(arrow(msl, 46, RED, 2.9)); mid = substring(msl, 150, msl.length - 150); o.append(L(mid, '#FFFFFF', 11, 'stroke-dasharray="1 30" stroke-linecap="round"'))
# ---- standing things, far ones first
st = []; hold = U([msl.buffer(30)] + [l.buffer(16) for l in cr] + [U([affinity.translate(l, RY * k, -RX * k).buffer(17) for k in (0, 18, 36, 50)]) for l in wk] + [Point(l.coords[e]).buffer(75) for l in wk for e in (-1,)] + [riv]); solid = U([P(b['p']) for b in D['b']])      # nothing stands between the eye and a walk
def tree(x, y, k=1.0):
    X, Y = S(x, y); c = random.choice(('#5F8A3C', '#75A046', '#4F7A3A', '#8DB455')); rr = 13 * k * random.uniform(.85, 1.15); st.append((dep(x, y), '<path d="M%.1f %.1fv%.1f" stroke="#6B4A34" stroke-width="3"/><ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s"/><path d="M%.1f %.1fa%.1f %.1f 0 0 1 0 %.1fz" fill="#29501F" opacity=".22"/>' % (X, Y, -rr * 1.2, X, Y - rr * 2, rr, rr * 1.25, c, X, Y - rr * 3.25, rr, rr * 1.25, rr * 2.5)))
seen = []
def try_tree(x, y, k=1.0, d=19):
    p = Point(x, y)
    if hold.contains(p) or solid.contains(p) or any(abs(x - a) < d and abs(y - b) < d for a, b in seen): return
    seen.append((x, y)); tree(x, y, k)
for l in wk:
    for s_ in (-27, 27):
        q = l.offset_curve(s_); [try_tree(*q.interpolate(d).coords[0]) for d in range(20, int(q.length) - 30, 27)]
gz = U([park, rp]); [try_tree(t[0], t[1], 1.0, 23) for t in D['trees'] if gz.contains(Point(t[0], t[1]))]
q = [msl.offset_curve(s_) for s_ in (-38, 38)]; [try_tree(*l.interpolate(d).coords[0], .85) for l in q for d in range(190, int(l.length) - 190, 40)]
WALL = globals().get('WALL') or (lambda a, b, p: None)                      # climate_axon.py colours walls by the way they face
def solid_(g, z0, z1, top, side, line, lw=2.2, floors=()):
    for p in polys(g):
        q = list(p.exterior.coords); q = q if p.exterior.is_ccw else q[::-1]; s = '<path d="%s" fill="%s"/>' % (pth([q], z0), side)
        w = sorted(((a, b) for a, b in zip(q, q[1:]) if (b[1] - a[1]) * RY + (a[0] - b[0]) * -RX > 0), key=lambda e: -dep((e[0][0] + e[1][0]) / 2, (e[0][1] + e[1][1]) / 2))
        for a, b in w: lit = abs(b[0] - a[0]) > abs(b[1] - a[1]); s += '<path d="M%.1f %.1fL%.1f %.1fL%.1f %.1fL%.1f %.1fZ" fill="%s" stroke="%s" stroke-width="%s" stroke-linejoin="round"/>' % (*S(*a, z0), *S(*b, z0), *S(*b, z1), *S(*a, z1), WALL(a, b, p) or (side if lit else mix(side, .18, '#000000')), line, lw * .6) + ''.join('<path d="M%.1f %.1fL%.1f %.1f" stroke="%s" stroke-width=".9"/>' % (*S(*a, z), *S(*b, z), line) for z in floors)
        c = p.centroid; st.append((min(dep(*a) for a in q) + .35 * (max(dep(*a) for a in q) - min(dep(*a) for a in q)) - z0 / 100, s + '<path d="%s" fill="%s" stroke="%s" stroke-width="%s" stroke-linejoin="round"/>' % (pth([q, *[i.coords for i in p.interiors]], z1), top, line, lw)))
KEY = {'uni': ('#C9554A', '#A63A33', '#6E1A1C')}
for b in D['b']:
    a = KEY.get(b['k'], ('#FFFFFF', '#EBDDCF', '#A88E7E')); solid_(P(b['p']), b['z'][0], b['z'][-1], *a, 2.6 if b['k'] in KEY else 1.5, b['z'][1:-1] if b['k'] in ('office', 'lab') else ())
for q in D['old']: solid_(P(q), 0, 9, '#C9554A', '#A63A33', '#6E1A1C', 2.4)
solid_(A([D['bridge']]), D['bridgez'][0], D['bridgez'][-1], '#C9554A', '#A63A33', '#6E1A1C', 2.6)
for q in D['greenhouses']: solid_(P(q), 0, 9, '#CDE6F0', '#9CC7DA', '#4C86A1', 2)
o += [s for _, s in sorted(st, key=lambda t: -t[0])]
# ---- helpers: words, tags, icons, people
T = lambda x, y, s, size, c=INK, w=600, an='middle': '<text x="%.1f" y="%.1f" font-size="%s" font-weight="%s" fill="%s" text-anchor="%s">%s</text>' % (x, y, size, w, c, an, s)
def tag(x, y, s, to, z=0):
    n = len(s) * 25 + 44; X, Y = S(*to, z); e = -34 if Y < y else 34; a = min(max(X, x - n / 2 + 30), x + n / 2 - 30); return '<path d="M%.1f %.1fL%.1f %.1fL%.1f %.1fZ" fill="%s"/><circle cx="%.1f" cy="%.1f" r="8" fill="%s"/>' % (a - 9, y + e * .8, a + 9, y + e * .8, X, Y, NAVY, X, Y, NAVY) + '<rect x="%.1f" y="%.1f" width="%.1f" height="68" fill="%s"/>' % (x - n / 2, y - 34, n, NAVY) + T(x, y + 14, s, 39, '#FFFFFF')
IC = {'train': '<rect x="-7" y="-9" width="14" height="14" rx="3" fill="%s"/><path d="M-4.500 -5.500h9v5h-9z" fill="#fff"/><path d="M-5 9l2.500-4M5 9l-2.500-4" stroke="%s" stroke-width="1.800"/>', 'walk': '<circle cx="1" cy="-8" r="2.400" fill="%s"/><path d="M1 -5l-1 6l4 8M0 1l-4 8M1 -4l-5 3v4M1 -4l4 4l3 1" fill="none" stroke="%s" stroke-width="2.100" stroke-linecap="round" stroke-linejoin="round"/>',
 'bike': '<circle cx="-5.500" cy="3" r="4" fill="none" stroke="%s" stroke-width="1.600"/><circle cx="5.500" cy="3" r="4" fill="none" stroke="%s" stroke-width="1.600"/><path d="M-5.500 3l3.500-7h5l2.500 7M-2 -4l3 7l2-7M2 -7h3" fill="none" stroke="%s" stroke-width="1.500"/>', 'lab': '<path d="M-3 -9h6M-2 -9v6l-6 10q0 2 2 2h12q2 0 2-2l-6-10v-6" fill="none" stroke="%s" stroke-width="1.800" stroke-linejoin="round"/><path d="M-5 4h10l2 4h-14z" fill="%s"/>',
 'wheat': '<path d="M0 10v-16" stroke="%s" stroke-width="1.700"/><path d="M0 -10q3 3 0 6q-3-3 0-6M1 -2q0-4 5-4q0 4-5 4M-1 -2q0-4-5-4q0 4 5 4M1 4q0-4 5-4q0 4-5 4M-1 4q0-4-5-4q0 4 5 4" fill="%s"/>', 'drop': '<path d="M0 -10q7 9 7 13a7 7 0 0 1-14 0q0-4 7-13z" fill="%s"/>', 'cap': '<path d="M-10 -3l10-5l10 5l-10 5z" fill="%s"/><path d="M-5.500 1v5q5.500 4 11 0v-5M9 -2v7" fill="none" stroke="%s" stroke-width="1.700"/>', 'cup': '<path d="M-7 -5h11v7q0 6-5.500 6t-5.500-6z" fill="%s"/><path d="M4 -3q5 0 3 4q-1 2-3 1" fill="none" stroke="%s" stroke-width="1.600"/>', 'home': '<path d="M-9 0l9-8l9 8h-2.500v8h-13v-8z" fill="%s"/>'}
def ic(k, x, y, z=95): X, Y = S(x, y); return '<path d="M%.1f %.1fV%.1f" stroke="%s" stroke-width="3.5"/><circle cx="%.1f" cy="%.1f" r="6" fill="%s"/><g transform="translate(%.1f %.1f)"><circle r="33" fill="#fff" stroke="%s" stroke-width="3"/><g transform="scale(1.75)">%s</g></g>' % (X, Y, Y - z, NAVY, X, Y, NAVY, X, Y - z - 30, NAVY, IC[k].replace('%s', NAVY))
def dark(s, c): return re.sub(r'#[0-9A-Fa-f]{6}\b', c, s)                                # one colour per figure
pr = lambda x, y, s=2.4, c=NAVY, f=FP.person, **k: dark(f(x, y, s, **k), c); ln = lambda d, w=6, c=NAVY: '<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round"/>' % (d, c, w); tr = lambda x, y, s, c=SOFT, k='round': dark(FP.tree(x, y, s, k), c)
def bend(x, y, s=2.4, f=False, c=NAVY): return dark(FP._g(x, y, s, f, FP.limb([(-4, -46), (-7, -24), (-9, -3)], 10, 7, INK) + FP.limb([(-1, -46), (5, -24), (3, -3)], 10, 7, INK) + FP._shoe(-7, 0) + FP._shoe(5, 0) + FP._poly([(-9, -52), (0, -43), (30, -54), (25, -67)], INK) + FP.limb([(26, -58), (30, -38), (36, -20)], 6, 5, INK) + FP._circle(36, -61, 7.5, INK) + FP._poly([(25, -66), (46, -72), (47, -69), (28, -61)], INK)), c)
plant = lambda x, y, s=1.0, c=NAVY: '<path d="M%.1f %.1fq%.1f %.1f %.1f %.1fq%.1f %.1f %.1f %.1fm0 0q%.1f %.1f %.1f %.1fq%.1f %.1f %.1f %.1f" fill="%s"/>' % (x, y, -30 * s, -4 * s, -26 * s, -40 * s, 24 * s, 6 * s, 26 * s, 40 * s, 30 * s, -4 * s, 26 * s, -46 * s, -24 * s, 8 * s, -26 * s, 46 * s, c)
ff = ''.join("@font-face{font-family:Plex;font-weight:%s;src:url(data:font/ttf;base64,%s)}" % (w, base64.b64encode(open('%s/IBMPlexSans-%s.ttf' % (os.environ['FONT_DIR'], n), 'rb').read()).decode()) for w, n in (('600 700', 'SemiBold'),))
# ==== the drawing of the idea (climate_axon.py takes everything above this line)
# ---- words on the ground
o += [GT(-690, 400, 12.5, 'Fields', 165, '#7C7F2E'), GT(452, -1035, -69, 'Main street', 62, RED, 700), GT(-870, -430, -40, 'River park', 105, GRD), GT(-560, 82, -6, 'Cross street', 50, '#A84E3A', 600), GT(-110, 205, -36, 'Green walk', 44, GRD, 600), GT(-190, -400, 14, 'Green walk', 44, GRD, 600)]
# ---- tags with a pointer, icons on stems, people
o += [ic('train', *p) for p in D['stops']] + [ic('bike', -60, 262, 90), ic('wheat', -1180, 430), ic('drop', -375, 675, 150), ic('lab', 270, 940, 120), ic('home', -1230, 700, 80), ic('home', 890, -480, 80), ic('cap', 230, -560, 90), ic('cup', 585, -90, 110), ic('walk', -240, -300, 80)]
o += [tag(800, 1010, 'NORTH HOMES', (-900, 740), 12), tag(3130, 760, 'OLD BASE, PUBLIC', (930, 640), 9), tag(3730, 1560, 'STUDENT HOMES', (850, -930), 13), tag(1760, 800, 'BUILDING ON COLUMNS', (290, 330), 14), tag(2560, 2480, 'UNIVERSITY', (300, -470), 16), tag(2040, 2240, 'GREENHOUSES', (120, -478), 9)]
# families at the north homes
o += [tr(470, 930, 3.6), tr(1190, 930, 3.0, k='tall'), dark(FP.stroller(620, 935, 2.4, col=INK), NAVY), pr(800, 940, dress=True, hs='long', pose='walk'), pr(880, 940, f=FP.child), pr(1010, 935, 2.4, SOFT, pose='stand', hs='short'), dark(FP.dog(1090, 945, 2.2), NAVY)]
# market at the old base: stalls, lights, people
def stall(x, y, c): return '<path d="M%d %dv-210M%d %dv-210" stroke="%s" stroke-width="8"/><path d="M%d %dl40 -75h170l40 75z" fill="%s"/><rect x="%d" y="%d" width="210" height="78" fill="%s"/>' % (x, y, x + 210, y, c, x - 20, y - 200, c, x, y - 85, c)
o += [stall(3330, 680, SOFT), stall(3660, 690, SOFT), ln('M3190 330Q3400 440 3600 340Q3800 440 3990 320', 5), ln('M3190 330V690M3990 320V700', 6)] + ['<circle cx="%.0f" cy="%.0f" r="11" fill="%s"/>' % (x, y, ORA) for x, y in ((3260, 372), (3330, 395), (3400, 397), (3470, 392), (3540, 368), (3665, 368), (3735, 390), (3800, 388), (3865, 378), (3930, 353))]
o += [pr(3270, 712, bag=INK), pr(3560, 715, dress=True, hs='bun', pose='stand'), pr(3630, 715, pose='stand', flip=True, cup=True), pr(3900, 715, pose='walk', flip=True, hs='long'), pr(3960, 715, f=FP.child, flip=True)]
# the train and the café on the main street
o += [dark(FP.tram(1620, 610, 2.5, length=250), NAVY).replace('fill="none" stroke="' + NAVY, 'fill="none" stroke="' + NAVY), pr(1520, 612, bag=INK), pr(2330, 612, pose='run', flip=True)] + ['<rect x="%d" y="455" width="%d" height="52" rx="6" fill="%s"/>' % (x, w, BG) for x, w in ((1650, 90), (1765, 90), (1880, 90), (1995, 90), (2110, 80))]
# students
o += [tr(4030, 1470, 3.0), dark(FP.bench(3830, 1470, 2.4), NAVY), pr(3786, 1472, pose='sit', hs='bun', flip=True), pr(3874, 1472, pose='sit'), dark(FP.cyclist(3560, 1475, 2.3, backpack=INK), NAVY)]
# farmers
o += [bend(900, 2600), bend(1130, 2640, 2.4, True), pr(1330, 2600, pose='push', hs='cap')] + [ln('M1385 2446L1450 2600l-34 -6', 7)] + [plant(x, 2612 + (x % 3) * 9, .9) for x in (640, 830, 1010, 1240, 1500, 1580)] + [dark(FP.tree(560, 2620, 3.0, 'round'), SOFT), '<path d="M690 2620h100v-46h-100z" fill="%s"/>' % NAVY]
# the river park
o += [tr(3930, 2830, 4.2), tr(3260, 2820, 3.4, k='tall'), tr(3110, 2820, 2.8), dark(FP.cyclist(3420, 2835, 2.4), NAVY), pr(3620, 2835, pose='walk', hs='cap'), dark(FP.dog(3710, 2842, 2.1), NAVY), pr(3860, 2835, pose='run', hs='long', flip=True)] + [ln('M%d %dq14 -20 26 0q14 -20 26 0' % p, 5) for p in ((3700, 2420), (3790, 2370), (3840, 2440))]
# graduates
o += [pr(2300, 2830, pose='stand', cup=True), pr(2400, 2830, dress=True, hs='long', pose='stand', phone=True), pr(2520, 2830, pose='walk', flip=True, hs='bun', bag=INK), tr(2650, 2830, 3.0), tr(2190, 2830, 2.4)] + ['<path d="M%d %dl38 -16l38 16l-38 16z" fill="%s"/>' % (x, y, NAVY) for x, y in ((2264, 2576), (2364, 2576))]
open(sys.argv[3], 'w').write('<!doctype html><meta charset="utf-8"><style>%s@page{size:841mm 594mm;margin:0}body{margin:0}svg{display:block;width:841mm;height:594mm;font-family:Plex}</style><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d">%s</svg>' % (ff, W, H, ''.join(o)))
