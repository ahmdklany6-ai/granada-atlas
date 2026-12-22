"""Exercise 2.2 · URBAN SKELETON, the three alternatives in the style the owner picked (22 Dec 2026, Sasaki's Changchun
framework maps "J"): three maps side by side, thin light context lines, coloured areas, big arrows and nodes; no legend and no
notes, only a short title under each map. Our own drawing and the atlas palette.
Real geometry from skeleton_board.py (base, rivers, streets, buildings, town cores, planned metro L1); the coloured areas,
arrows and nodes are our planning hypothesis.

usage: python3 tools/ex22_pages/skeleton_j.py <zones_alt1.json> <out dir> <font dir>
render: node tools/ex22_pages/group_icons_render.js <out dir> skelj_
Not part of the site or of the tests."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'skeleton_board.py'), encoding='utf-8').read()
exec(_src.split('# ---------------------------------------------------------------- the board')[0])

W = 1600
c0 = np.array(BASE.centroid.coords[0])
WIN = box(c0[0] - 2900, c0[1] - 2750, c0[0] + 2900, c0[1] + 3050)   # square, the base and its edges
PW, GAP, X0, PY = 486, 36, 35, 170
HAIR, HAIR2 = '#D9D5CE', '#C6C0B7'                             # thin light context lines
TOWN = '#EEEBE6'                                               # built-up patches
SOFTBLUE = '#DCE6EA'


def soft(g, r=90):                                             # rounded, calm outlines
    return g.buffer(r, join_style=1).buffer(-r * 1.4, join_style=1).buffer(r * .4, join_style=1)


def curve(pts, n=160):
    return smooth_open(pts, n)


def fat_arrow(F, ln, col, w, op=.9):
    c = np.array(ln.coords); a, b = F.p(c[-6] if len(c) > 6 else c[-2]), F.p(c[-1])
    ang = math.atan2(b[1] - a[1], b[0] - a[0]); hl = w * 2.2
    body = substring(ln, 0, max(ln.length - hl * .8 / F.k, 1))
    tip = [(b[0], b[1])]
    for s_ in (1, -1):
        tip.append((b[0] - hl * math.cos(ang) + s_ * w * 1.25 * math.sin(ang), b[1] - hl * math.sin(ang) - s_ * w * 1.25 * math.cos(ang)))
    return (F.line(body, col, w, None, op, 'round') +
            '<path d="M%.1f,%.1f L%.1f,%.1f L%.1f,%.1f Z" fill="%s" fill-opacity="%s" stroke="%s" stroke-width="1.5" stroke-linejoin="round" stroke-opacity="%s"/>' % (
                *tip[0], *tip[1], *tip[2], col, op, col, op))


def node(F, pt, r, col):
    x, y = F.p(pt.coords[0] if hasattr(pt, 'coords') else pt)
    return ('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" fill-opacity=".22"/>' % (x, y, r * 1.9, col) +
            '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" stroke="#FFFFFF" stroke-width="2"/>' % (x, y, r, col))


ALLST = loadw(os.path.join(VEC, 'streets_major.json'), lambda p: True, WIN.buffer(300))
TERT = unary_union([g for p, g in ALLST if p.get('hw', '').startswith('tertiary')])
TOWNS = soft(BLD.buffer(35).buffer(-20), 40).intersection(WIN.buffer(200))
TOWNS = unary_union([g for g in getattr(TOWNS, 'geoms', [TOWNS]) if g.area > 25000]).difference(BASE.buffer(20))
BASE_S = soft(BASE, 60)
DIL = DILAR


def light(F):
    o = [F.open(), '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#FFFFFF"/>' % (F.x, F.y, F.w, F.h)]
    o.append(F.fill(TOWNS, TOWN, 1))
    o.append(F.line(TERT, HAIR, .7) + F.line(MAJOR, HAIR, 1.1) + F.line(MOTOR, HAIR2, 1.8))
    for nm, g in RIVERS.items():
        o.append(F.line(g, SOFTBLUE, 9, None, .9) + F.line(g, '#9DB5C1', 1.3))
    return ''.join(o)


def metro(F, ln, extra=()):
    o = F.line(ln, BLUEPALE, 13, None, .9) + F.line(ln, BLUEDEEP, 2.6)
    for e_ in extra: o += F.line(e_, BLUEDEEP, 2.6, None, .55)
    return o


def towns(F):
    return ''.join(node(F, c, 4.5, '#A79C93') for c in CC.values())


s = ['<rect width="%d" height="100%%" fill="#FFFFFF"/>' % W]
s.append(Tx(W / 2, 76, 'URBAN SKELETON', 30, OXBLOOD, 'middle', 600, 7))
s.append('<text x="%.1f" y="116" font-size="20" fill="%s" font-weight="600" style="font-family:PlexHe" text-anchor="middle" direction="rtl">%s</text>' % (W / 2, INK3, 'שלד עירוני'))
P = [Frame(WIN, X0 + i * (PW + GAP), PY, PW) for i in range(3)]

# 1 · the base stays, we take half
F = P[0]; o = [light(F)]
o.append(F.fill(BASE_S, REDTINT, .45) + F.line(BASE_S.exterior, RED, 1.1, '2 4', .7))
o.append(F.fill(soft(OURS, 30), KHAKIPALE, .85))
o.append(F.fill(soft(PARK.buffer(40), 30), GREEN2, .85) + F.fill(soft(BERM.buffer(20), 15), GREEN, .9) + F.fill(soft(FRONT.buffer(25), 15), RED, .75))
o.append(metro(F, TRAIN, (L1_EAST,)) + F.line(TO_GABIAS, BLUEDEEP, 2, '5 5', .7))
for f, dx in ((.22, -60), (.58, 40)):                          # Churriana's streets carry on into the half
    a = np.array(FRONT_LINE.interpolate(f, normalized=True).coords[0])
    o.append(fat_arrow(F, curve([tuple(a + [dx, 650]), tuple(a + [dx * .3, 150]), tuple(a - [40, 650])]), RED, 6, .85))
rv = substring(DIL, DIL.project(Point(441000, 4110700)), DIL.project(Point(443300, 4107700)))
rv = rv if rv.coords[0][1] > rv.coords[-1][1] else LineString(rv.coords[::-1])
o.append(fat_arrow(F, rv.parallel_offset(230, 'left') if rv.parallel_offset(230, 'left').geom_type == 'LineString' else rv, GREEN, 7, .8))
o.append(''.join(node(F, p, r, BLUEDEEP) for p, r in zip(STATIONS, (10, 7.5, 7.5))))
o.append(towns(F))
o.append('</g>'); P[0].body = ''.join(o)

# 2 · all the base
F = P[1]; o = [light(F)]
o.append(F.fill(BASE_S, KHAKIPALE, .8) + F.line(BASE_S.exterior, KHAKI, 1.1, '2 4', .8))
o.append(F.fill(soft(DIL.buffer(170).intersection(BASE.buffer(700)), 60), GREEN2, .85))
o.append(F.fill(RWY.buffer(85, cap_style=1), GREEN, .9))
mid = c0
M2 = smooth_open([tuple(j), tuple(NEC + np.array([-40, -25])), (mid[0] - 300, mid[1] + 600), (mid[0] - 250, mid[1] - 200),
                  (mid[0] - 120, BASE.bounds[1] + 380), (mid[0] - 60, BASE.bounds[1] - 400)])
o.append(metro(F, M2, (L1_EAST,)))
for pts in ([(c0[0] - 2600, c0[1] - 900), (c0[0] - 1900, c0[1] - 650), (c0[0] - 1250, c0[1] - 300)],
            [(c0[0] - 2500, c0[1] + 1900), (c0[0] - 1800, c0[1] + 1500), (c0[0] - 1200, c0[1] + 1000)],
            [(c0[0] + 600, c0[1] - 2600), (c0[0] + 450, c0[1] - 2000), (c0[0] + 250, c0[1] - 1400)]):
    o.append(fat_arrow(F, curve(pts), GREEN, 7, .8))
o.append(''.join(node(F, M2.interpolate(f, normalized=True), r, BLUEDEEP) for f, r in ((.3, 7.5), (.55, 10), (.78, 7.5))))
o.append(node(F, OLD, 11, BURG) + towns(F))
o.append('</g>'); P[1].body = ''.join(o)

# 3 · rings around the base
F = P[2]; o = [light(F)]
RINGS = [soft(BASE.buffer(d), 250) for d in (1500, 1000, 550)]
for g, op in zip(RINGS, (.25, .4, .6)):
    o.append(F.fill(g, KHAKIPALE, op))
o.append(F.fill(soft(BASE.buffer(240), 120), REDTINT, 1) + F.fill(BASE_S, '#FFFFFF', 1) + F.fill(BASE_S, REDTINT, .35))
o.append(F.line(BASE_S.exterior, RED, 1.1, '2 4', .7))
o.append(F.fill(soft(DIL.buffer(150).intersection(BASE.buffer(1000)).difference(BASE.buffer(180)), 40), GREEN2, .9))
RING = soft(BASE.buffer(430), 200).exterior
o.append(F.line(RING, GREEN, 2.2, '7 5'))
ARC = soft(BASE.buffer(120), 80).exterior
MA = ARC.difference(DIL.buffer(330)); MA = max(getattr(MA, 'geoms', [MA]), key=lambda g: g.length)
o.append(metro(F, MA, (L1_EAST,)))
for ang in (95, 25, 320):                                      # building grows outward
    v = np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang))])
    a0 = np.array(BASE.exterior.interpolate(BASE.exterior.project(Point(c0 + v * 4000))).coords[0])
    o.append(fat_arrow(F, LineString([tuple(a0 + v * 650), tuple(a0 + v * 1450)]), KHAKI, 6, .85))
o.append(''.join(node(F, MA.interpolate(f, normalized=True), 8, BLUEDEEP) for f in (.3, .7)))
o.append(towns(F))
o.append('</g>'); P[2].body = ''.join(o)

TITLES = [('THE BASE STAYS', 'half the land · a new edge'), ('ALL THE BASE', 'a green spine · the metro through'),
          ('RINGS', 'a belt around the base · growth outward')]
for F, (t, sub) in zip(P, TITLES):
    s.append(F.body)
    s.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="none" stroke="%s" stroke-width="1"/>' % (F.x, F.y, F.w, F.h, '#8C827B'))
    s.append(Tx(F.x + F.w / 2, F.y + F.h + 42, t, 17, INK, 'middle', 600, 2.2))
    s.append(Tx(F.x + F.w / 2, F.y + F.h + 64, sub.upper(), 11, '#9A8F88', 'middle', 500, 1.6))
H = int(PY + P[0].h + 110)

HEF = os.environ.get('HE_FONT', '')
FONT_CSS = ("@font-face{font-family:PlexHe;src:url('file://%s') format('woff')}" % HEF if HEF else '') + ''.join(
    "@font-face{font-family:Plex;src:url('file://%s') format('truetype');font-weight:%d}" % (os.path.join(FONTS, f), w)
    for f, w in (('IBMPlexSans-Regular.ttf', 400), ('IBMPlexSans-Medium.ttf', 500), ('IBMPlexSans-SemiBold.ttf', 600), ('IBMPlexSans-SemiBold.ttf', 700)))
svg = '<svg width="%d" height="%d" viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg" style="font-family:Plex,sans-serif">%s</svg>' % (W, H, W, H, ''.join(s))
NAME = 'skelj_board'
open(os.path.join(OUT, NAME + '.html'), 'w', encoding='utf-8').write(
    '<!doctype html><html><head><meta charset="utf-8"><style>%s*{margin:0;padding:0}body{width:%dpx;height:%dpx;overflow:hidden}</style></head><body>%s</body></html>' % (FONT_CSS, W, H, svg))
print(NAME + '.html', W, H)
