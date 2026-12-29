"""Building principles of alternative 1 as nine small drawings on one white A1 sheet (owner, 29 Dec 2026, after a page of small diagrams they
sent: the look only, own drawing). 1-6 are the six principles of building_rules_poster.json, 7-9 come from the same plan. Schematic, not pieces of the map.
Usage: FONT_DIR=.. rules_nine.py TOWN_JSON GEO_PKL OUT_HTML     841 x 594 mm"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); VIEW = (0, 0, .56, .7071, -.7071, 1.75)
exec(open(here + '/concept_axon.py').read().split('# ==== the drawing')[0])
st.clear(); o, BG, DK, OLD = [], '#FFFFFF', '#6E1A1C', '#C99F4C'; o.append('<rect width="%d" height="%d" fill="#fff"/>' % (W, H)); gid = [0]
R_ = lambda x, y, a, b: box(x, y, x + a, y + b); RND = lambda x, y, a, b, r_=24: box(x + r_, y + r_, x + a - r_, y + b - r_).buffer(r_)
WHITE, REDB, OLDB, YELB, ORB, PLN = ('#FFFFFF', '#FBF0E2', '#CDB393'), ('#E9A29C', '#D8605A', '#8E1F24'), ('#E7CE95', OLD, '#7A5718'), ('#F9E3A0', '#EFC652', '#8A6418'), ('#F4C39C', '#E58F4C', '#9A4F1C'), ('#E5EDF1', '#B9CEDA', '#4F7488')
def bld(g, h, c, n=0, z0=0, lw=2.6): solid_(g, z0, z0 + h, *c, lw, [z0 + h * i / n for i in range(1, n)])
def grad(p, q, c, a=0, b=1): gid[0] += 1; o.append('<linearGradient id="g%d" gradientUnits="userSpaceOnUse" x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"><stop offset="0" stop-color="%s" stop-opacity="%s"/><stop offset=".75" stop-color="%s" stop-opacity="%s"/></linearGradient>' % (gid[0], *S(*p), *S(*q), c, a, c, b)); return 'url(#g%d)' % gid[0]
def fade_arrow(pts, w, c, hd=2.5): l = LineString(pts); return arrow(l, w, grad(pts[0], pts[-1], c), hd, False)
def curve(a, m, b): return [((1 - t) ** 2 * a[0] + 2 * t * (1 - t) * m[0] + t * t * b[0], (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * m[1] + t * t * b[1]) for t in [i / 24 for i in range(25)]]
def tr_(x, y, k=1.0):
    X, Y = S(x, y); q = 27 * k * random.uniform(.88, 1.12); c = random.choice((('#8FB04E', '#A9C46C', '#6E9440'), ('#5F8A3C', '#7DA350', '#4B7030'), ('#7C9A62', '#9CB583', '#5F7D49')))
    st.append((dep(x, y), '<path d="M%.1f %.1fv%.1f" stroke="#6B4A34" stroke-width="%.1f"/>' % (X, Y, -q * 1.6, 4 * k) + ''.join('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity=".93"/>' % (X + a * q, Y - q * b, q * e, c[i]) for a, b, e, i in ((-.5, 1.7, .72, 2), (.52, 1.75, .72, 0), (0, 2.35, .85, 0), (-.2, 2.5, .5, 1)))))
def pp_(x, y, k=.42, c=INK, **kw): st.append((dep(x, y), dark(FP.person(*S(x, y), k, random.random() < .5, random.choice(('walk', 'stand')), **kw), c)))
def crowd(g, n, k=.42, c=INK):
    a = g.bounds; i = 0; hit = []
    while n and i < 900:
        i += 1; p = Point(random.uniform(a[0], a[2]), random.uniform(a[1], a[3]))
        if g.contains(p) and all(p.distance(q) > 13 for q in hit): hit.append(p); pp_(p.x, p.y, k, c, dress=random.random() < .35, hs=random.choice(('short', 'bun', 'long'))); n -= 1
def word(x, y, s, size, c, ang=0, z=0, an='middle'): return '<g transform="translate(0 %.1f)">%s</g>' % (-z * SCL, GT(x, y, ang, s, size, c, 700, an, 2))
def burst(x, y, z, c=DK): X, Y = S(x, y, z); return ''.join('<path d="M%.1f %.1fL%.1f %.1f" stroke="%s" stroke-width="11"/>' % (X + 34 * math.cos(a), Y - 34 * math.sin(a), X + 72 * math.cos(a), Y - 72 * math.sin(a), c) for a in [math.radians(v) for v in (35, 65, 95, 125)])
def badge(X, Y, k, c=NAVY, q=40): return '<circle cx="%.1f" cy="%.1f" r="%d" fill="#fff" stroke="%s" stroke-width="5"/><g transform="translate(%.1f %.1f) scale(%.2f)">%s</g>' % (X, Y, q, c, X, Y, q / 19, IC[k].replace('%s', c))
def pin(x, y, k, z=70, c=NAVY): X, Y = S(x, y); st.append((dep(x, y) - 1, '<path d="M%.1f %.1fv%.1f" stroke="%s" stroke-width="4"/>' % (X, Y, -z, c) + badge(X, Y - z - 38, k, c)))
def up(): global o; o += [s for _, s in sorted(st, key=lambda t: -t[0])]; st.clear()
def dim(a, b, s, z=0, dy=0, c=INK):
    p, q = S(*a, z), S(*b, z); k = math.hypot(q[0] - p[0], q[1] - p[1]); ux, uy = (q[0] - p[0]) / k, (q[1] - p[1]) / k; g = math.degrees(math.atan2(uy, ux)); mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
    return '<path d="M%.1f %.1fL%.1f %.1f" stroke="%s" stroke-width="4"/>' % (*p, *q, c) + ''.join('<path d="M%.1f %.1fL%.1f %.1f" stroke="%s" stroke-width="4"/>' % (e[0] - uy * 13, e[1] + ux * 13, e[0] + uy * 13, e[1] - ux * 13, c) for e in (p, q)) + '<text transform="translate(%.1f %.1f) rotate(%.1f)" y="%d" font-size="42" font-weight="600" fill="%s" text-anchor="middle">%s</text>' % (mx, my, g, dy or 50, c, s)
def cell(n, dx=0, dy=0, sc=1.75): global OX, OY, SCL; OX, OY, SCL = 740 + (n - 1) % 3 * 1363 + dx, 455 + (n - 1) // 3 * 965 + dy, sc; random.seed(n * 7)
# 1 ---- high by the stops
cell(1, 0, 130); ms = LineString([(-300, 0), (300, 0)]); o += [F(R_(-270, 16, 540, 106), '#F8E7D8'), arrow(ms, 40, RED, 2.3), L(LineString([(-225, 0), (225, 0)]), '#fff', 6, 'stroke-dasharray="1 24" stroke-linecap="round"')]
for x, h, n, c in ((-32, 190, 16, REDB), (-112, 105, 9, REDB), (48, 105, 9, REDB), (-186, 58, 5, ORB), (122, 58, 5, ORB), (-250, 30, 3, YELB), (194, 30, 3, YELB)): bld(R_(x, 46, 62 if n > 5 else 56, 60), h, c, n)
[tr_(x, 30, .8) for x in range(-250, 251, 38) if abs(x) > 30]; [tr_(x, -32, .8) for x in range(-250, 251, 38) if abs(x) > 40]; pin(0, -12, 'train', 60); crowd(R_(-60, 24, 120, 14), 7); up(); o += [burst(30, 76, 190), T(*[a + b for a, b in zip(S(-1, 76, 190), (-92, 6))], '16 floors', 46, DK, 600, 'end'), T(*[a + b for a, b in zip(S(-222, 76, 30), (-92, -62))], '3 floors', 42, '#8A6418', 600)]
# 2 ---- rows by the train
cell(2, 20, 85); o += [F(RND(-88, -205, 330, 410, 40), '#F7ECCB'), F(RND(196, -205, 100, 410, 40), '#C9D98F')] + [L(LineString([(212 + i * 15, -180), (212 + i * 15, 180)]), '#9DB35C', 3) for i in range(5)]
for i, q in enumerate((34, 62, 90)): c_ = Point(-150, 0).buffer(q); o.append(F(c_.difference(Point(-150, 0).buffer(q - 13)), '#5B7F88', 'opacity="%s"' % (.5 - i * .14)))
tl = LineString([(-150, 245), (-150, -245)]); o += [arrow(tl, 46, '#C9C2BA', 2.0), L(LineString([(-157, 195), (-157, -195)]), '#6F625B', 4), L(LineString([(-143, 195), (-143, -195)]), '#6F625B', 4), L(LineString([(-150, 195), (-150, -195)]), '#6F625B', 16, 'stroke-dasharray="4 14"')]
bld(R_(-160, -60, 20, 120), 20, ('#FFFFFF', RED, DK), 0, 3)
for y in (-190, -92, 6, 104): bld(R_(-82, y, 34, 84), 52, REDB, 5); bld(R_(-28, y, 34, 84), 52, REDB, 5)
for x in (50, 104, 158):
    for y in (-180, -110, -40, 30, 100, 158): bld(R_(x, y, 30, 34), 24, YELB, 2)
[tr_(-112, y, .7) for y in range(-190, 191, 34)]; [tr_(28, y, .7) for y in range(-170, 180, 48)]; up(); o += [word(-212, -120, 'TRAIN', 62, '#6F625B', -90), word(246, 0, 'FIELDS', 66, '#4F6A25', -90)]
# 3 ---- green close to work
cell(3, 0, 95); gl = LineString([(-280, -105), (280, -105)]); o += [F(RND(-210, -76, 420, 236, 30), '#F8E7D8'), arrow(gl, 58, '#A9C46C', 2.0), F(R_(-62, -78, 124, 128), '#8FB04E'), F(R_(-50, -66, 100, 104), '#A9C46C')]
bld(R_(-196, -46, 104, 90), 74, REDB, 6); bld(R_(92, -46, 104, 90), 74, REDB, 6); bld(R_(-52, 82, 104, 62), 100, REDB, 8)
[tr_(x, y, .95) for x, y in ((-40, 20), (36, 24), (0, -30))]; [tr_(x, -88, .85) for x in range(-220, 221, 40) if abs(x) > 50]; [tr_(x, -126, .85) for x in range(-220, 221, 40)]; crowd(R_(-46, -60, 92, 90), 9); crowd(R_(-200, -114, 400, 14), 9)
o += [fade_arrow([(-120, 60), (-70, 60)], 1, '#fff')]; up(); o += [word(0, -192, 'LESS THAN 70 M TO GREEN', 56, GRD)] + [arrow(LineString(a), 9, GRD, 2.6, False) for a in ([(-88, 0), (-44, 0)], [(88, 0), (44, 0)], [(0, 78), (0, 36)])]
# 4 ---- old and new
cell(4, 0, 20); o += [F(RND(-190, -190, 380, 380, 50), '#EEF0C8')] + [fade_arrow(a, 34, YEL) for a in ([(0, 0), (0, 262)], [(0, 0), (262, 0)], [(0, 0), (0, -262)], [(0, 0), (-262, 0)])] + [F(R_(-72, -72, 144, 144), '#8FB04E'), F(R_(-60, -60, 120, 120), '#A9C46C')]
bld(R_(84, -150, 62, 128), 34, OLDB); bld(R_(-160, 84, 138, 60), 34, OLDB); bld(R_(26, 84, 120, 62), 96, REDB, 7); bld(R_(-150, -150, 62, 128), 44, REDB, 3)
[tr_(x, y, 1.0) for x, y in ((-44, 44), (44, 40), (-46, -10), (46, -44), (0, 8), (-14, -48))]; crowd(R_(-56, -56, 112, 112), 10); up(); o += [word(115, -86, 'OLD', 58, '#fff', -90, 35), word(-91, 103, 'OLD', 58, '#fff', 0, 35), word(86, 104, 'NEW', 56, '#fff', 0, 97), word(-131, -86, 'NEW', 58, '#fff', -90, 45)]
# 5 ---- shops below, work above: a section through the main street
cell(5); X0, Y0 = OX - 610, OY + 330; q_ = lambda x, y, w, h, c, z='': '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" %s/>' % (X0 + x, Y0 - y - h, w, h, c, z); o.append(''.join(q_(x, -26, w, 26, c) for x, w, c in ((0, 330, '#F3DCC6'), (330, 110, YEL), (440, 60, '#8FB04E'), (500, 220, '#D8B0A8'), (720, 60, '#8FB04E'), (780, 110, YEL), (890, 330, '#F3DCC6'))))
for x, e in ((0, 1), (890, -1)):
    o.append(q_(x + 14, 0, 302, 104, '#D8605A')); o.append(''.join(q_(x + 14, 116 + i * 78, 302, 66, '#B9CEDA') + q_(x + 14 + (190 if e > 0 else 52), 116 + i * 78, 60, 66, '#E5EDF1') for i in range(5))); o.append(''.join(q_(x, 104 + i * 78, 330, 12, '#4F5560') for i in range(6)))
    o.append(''.join(dark(FP.person(X0 + x + 60 + j * 62, Y0 - 116 - i * 78, .66, (i + j) % 2 == 0, 'stand' if j % 2 else 'walk', hs=('short', 'bun', 'long')[(i + j) % 3], dress=(i * j) % 3 == 1), '#3C5566') for i in range(5) for j in range(4) if (i * 3 + j) % 4)); o.append(''.join(dark(FP.person(X0 + x + 50 + j * 58, Y0, .86, j % 2 == 0, 'stand', bag=INK if j % 2 else None, dress=j == 2), DK) for j in range(5)))
    xa = X0 + (336 if e > 0 else 884); o.append(''.join('<path d="M%.1f %.1fh%.1fl%.1f 22h%.1fz" fill="%s"/>' % (xa + e * i * 14, Y0 - 112, e * 14, e * 3, -e * 14, RED if i % 2 == 0 else '#F3CFC6') for i in range(6)))
o += [dark(FP.tree(X0 + x, Y0, k), c) for x, k, c in ((470, 2.5, '#7DA350'), (750, 2.5, '#7DA350'))] + [FP.tram(X0 + 522, Y0, .72, body='#992B2A', band='#6E1A1C', length=250)] + [dark(FP.person(X0 + x, Y0, .86, x > 600, 'walk', dress=d), INK) for x, d in ((404, 0), (438, 1), (786, 1), (820, 0))]
o += ['<path d="M%.1f %.1fh%d" stroke="%s" stroke-width="9"/><path d="M%.1f %.1fl%d -17v34z" fill="%s"/>' % (X0 + x, Y0 - 52, 110 * e, DK, X0 + x + 136 * e, Y0 - 52, -30 * e, DK) for x, e in ((250, 1), (970, -1))]
o += [T(X0 + 610, Y0 + 86, 'MAIN STREET', 46, RED, 700), T(X0 + 165, Y0 + 86, 'SHOPS, 5 M HIGH', 38, '#B8473A', 700), T(X0 + 165, Y0 - 540, 'OFFICES', 42, '#4F7488', 700), T(X0 + 1055, Y0 - 540, 'OFFICES', 42, '#4F7488', 700)]
# 6 ---- large for work, small for homes: one scale, 2 units = 1 m
cell(6, 0, 20, 1.6); o += [F(RND(-250, -92, 268, 200, 30), '#F8E7D8'), F(RND(46, -160, 230, 330, 30), '#F7ECCB')]; bld(R_(-224, -40, 212, 106), 84, REDB, 6)
for i, x in enumerate((70, 134, 198)):
    for j in range(4): bld(R_(x, -132 + j * 74, 44, 52), 24, YELB, 2)
[tr_(x, -70, .7) for x in range(-230, 0, 34)]; [tr_(x, y, .6) for x in (58, 124, 188, 252) for y in (-68, 6, 80)]; up(); o += [word(-118, 10, 'WORK', 84, '#fff', 0, 85), dim((-224, -98), (-12, -98), '106 m')] + [word(158, -185, 'HOMES, 26 M', 54, '#8A6418')]
# 7 ---- green walks between the buildings
cell(7, 0, 20); gw = LineString([(-315, 0), (315, 0)]); o += [F(RND(x, y, 120, 80, 18), '#E3E3AE') for x, y in ((-190, 20), (60, 20), (-70, -100), (140, -100))] + [arrow(gw, 74, '#8FB04E', 1.9)]
for x, y, a, b, h in ((-236, 104, 130, 54, 34), (-60, 52, 100, 80, 46), (62, 104, 130, 54, 38), (206, 48, 54, 90, 34), (-250, -158, 90, 70, 18), (-150, -158, 66, 70, 18), (62, -158, 66, 70, 18), (-70, -176, 118, 48, 16)): bld(R_(x, y, a, b), h, WHITE, 3)
[tr_(x, y, 1.1) for x, y in ((-205, 22), (-150, 26), (-95, 20), (-20, 26), (40, 22), (90, 26), (140, 20), (190, 26), (235, 20))]; crowd(R_(-220, 6, 440, 22), 12); crowd(R_(-60, -92, 100, 46), 5); crowd(R_(-180, 40, 100, 50), 5); crowd(R_(70, 40, 100, 50), 5); up()
o += [word(-60, -24, 'GREEN WALK', 74, '#fff')] + [arrow(LineString(a), 13, GRD, 2.5, False) for a in ([(-28, -40), (-28, -96)], [(185, -34), (185, -92)])]
# 8 ---- every stop is a square
cell(8, 0, 110, 1.6); o += [arrow(LineString([(-310, 0), (310, 0)]), 40, mix(RED, .45), 2.2), F(Point(0, 0).buffer(128), '#FBE7AE'), F(Point(0, 0).buffer(112), YEL)] + [fade_arrow(curve(a, m, b), 17, RED, 2.8) for a, m, b in (((-60, 262), (-20, 160), (-28, 64)), ((110, 250), (110, 150), (52, 58)), ((-60, -262), (-20, -160), (-28, -64)), ((120, -250), (110, -150), (54, -58)), ((-240, 150), (-150, 110), (-70, 40)), ((-240, -150), (-150, -110), (-72, -40)), ((250, 110), (170, 90), (80, 32)), ((250, -110), (170, -90), (80, -32)))]
for x, y, a, b in ((-196, 128, 104, 54), (130, 132, 104, 54), (-196, -180, 104, 54), (134, -186, 104, 54), (-44, 142, 84, 54)): bld(R_(x, y, a, b), 36 if y > 0 else 22, WHITE, 3 if y > 0 else 2)
bld(R_(-62, -7, 124, 15), 21, ('#FFFFFF', RED, DK), 0, 3, 3); [tr_(x, y, .85) for x, y in ((-86, 54), (0, 92), (86, 54), (-88, -52), (88, -52))]; crowd(Point(0, 0).buffer(104).difference(box(-130, -16, 130, 18)), 30); pin(0, 24, 'train', 96, RED); up()
ac = [(OX + 470 * math.cos(math.radians(t)), OY - 60 - 355 * math.sin(math.radians(t))) for t in range(168, 11, -2)]; o += ['<path d="M%s" fill="none" stroke="#5B7F88" stroke-width="10"/>' % 'L'.join('%.1f %.1f' % p for p in ac)] + ['<path d="M%.1f %.1fl-24 -34h48z" fill="#5B7F88"/>' % (p[0], p[1] + 26) for p in (ac[0], ac[-1])] + [badge(OX + 470 * math.cos(math.radians(t)), OY - 60 - 355 * math.sin(math.radians(t)), k, '#3F6570', 46) for t, k in ((138, 'home'), (114, 'cup'), (90, 'train'), (66, 'bike'), (42, 'walk'))]
# 9 ---- study, work and live next to each other
cell(9, 0, 40, 1.6); ov = [((-100, 118), '#D8605A'), ((118, -100), '#4F7488'), ((-108, -108), YEL)]; o += [F(Point(*p).buffer(150), c, 'opacity=".22"') for p, c in ov]
B9 = [((-150, 130, 84, 50), REDB, 30, 3), ((-40, 150, 60, 60), REDB, 40, 4), ((130, -60, 60, 80), PLN, 74, 7), ((70, -160, 100, 50), PLN, 34, 3), ((190, -150, 50, 60), PLN, 28, 3)] + [((x, y, 30, 34), YELB, 22, 2) for x, y in ((-200, -110), (-150, -110), (-200, -170), (-150, -170), (-100, -170), (-100, -110))]
[bld(R_(*g), h, c, n) for g, c, h, n in B9]; [tr_(x, y, .8) for x, y in ((0, 30), (30, 0), (-36, 10), (0, -36), (-60, -50), (50, 50), (-176, 70), (240, -60), (-40, -210))]; crowd(Point(0, 0).buffer(70), 16); up()
def hop(a, b, h, c): p, q = S(*a), S(*b); m = ((p[0] + q[0]) / 2, min(p[1], q[1]) - h); return '<path d="M%.1f %.1fQ%.1f %.1f %.1f %.1f" fill="none" stroke="%s" stroke-width="8" stroke-linecap="round" opacity=".9"/>' % (*p, *m, *q, c) + ''.join('<circle cx="%.1f" cy="%.1f" r="12" fill="%s"/>' % (*e, c) for e in (p, q))
o += [hop((-108, 155, 30), (160, -20, 74), 230, DK), hop((160, -20, 74), (-135, -93, 22), 190, DK), hop((-135, -93, 22), (-108, 155, 30), 250, DK)]
for (x, y), dx, dy, s, c in (((-100, 118), -250, -120, 'STUDY', '#A8322D'), ((118, -100), 235, -128, 'WORK', '#3F6570'), ((-108, -108), 0, 205, 'LIVE', '#A97B12')): X, Y = S(x, y); o.append(T(X + dx, Y + dy, s, 54, c, 700))
# ---- numbers and names
for i, s in enumerate(('High by the stops', 'Rows by the train, homes behind', 'Green close to work', 'Old base stays, new around it', 'Shops below, work above', 'Large for work, small for homes', 'Green walks between buildings', 'Every stop is a square', 'Study, work and live together')):
    x, y = 122 + i % 3 * 1363, 968 + i // 3 * 965; o.append('<circle cx="%d" cy="%d" r="31" fill="%s"/>' % (x + 31, y - 14, RED) + T(x + 31, y + 1, str(i + 1), 42, '#fff', 700) + T(x + 84, y + 2, s, 50, INK, 600, 'start'))
open(sys.argv[3], 'w').write('<!doctype html><meta charset="utf-8"><style>%s@page{size:841mm 594mm;margin:0}body{margin:0}svg{display:block;width:841mm;height:594mm;font-family:Plex}</style><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d">%s</svg>' % (ff, W, H, ''.join(o)))
