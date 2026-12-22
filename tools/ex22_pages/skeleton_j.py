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
WIN = box(439700, 4107250, 445300, 4112050)                    # the base, its edges and the five towns
PW, GAP, X0, PY = 490, 25, 35, 150
LINE = '#CFCAC2'                                               # thin light context
BUILT = '#E9E6E0'


def fat_arrow(F, ln, col, w, op=.75):
    c = np.array(ln.coords); a, b = F.p(c[-4] if len(c) > 4 else c[-2]), F.p(c[-1])
    ang = math.atan2(b[1] - a[1], b[0] - a[0]); hl = w * 1.9
    body = substring(ln, 0, ln.length - hl / F.k)
    tip = [(b[0] + .2 * hl * math.cos(ang), b[1] + .2 * hl * math.sin(ang))]
    for s_ in (1, -1):
        tip.append((b[0] - hl * math.cos(ang) + s_ * w * 1.15 * math.sin(ang), b[1] - hl * math.sin(ang) - s_ * w * 1.15 * math.cos(ang)))
    return (F.line(body, col, w, None, op, 'butt') +
            '<path d="M%.1f,%.1f L%.1f,%.1f L%.1f,%.1f Z" fill="%s" fill-opacity="%s"/>' % (*tip[0], *tip[1], *tip[2], col, op))


def node(F, pt, r, col, op=.95):
    x, y = F.p(pt.coords[0] if hasattr(pt, 'coords') else pt)
    return ('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" fill-opacity=".28"/>' % (x, y, r * 1.7, col) +
            '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" fill-opacity="%s" stroke="%s" stroke-width="1.5"/>' % (x, y, r, col, op, PAPER))


def light(F):
    o = [F.open(), '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#FFFFFF"/>' % (F.x, F.y, F.w, F.h)]
    o.append(F.fill(BLD, BUILT, 1))
    o.append(F.line(MAJOR, LINE, 1) + F.line(MOTOR, LINE, 2.2))
    for nm, g in RIVERS.items():
        o.append(F.line(g, '#B7C9D2', 1.6))
    return ''.join(o)


def town_dots(F):
    return ''.join(node(F, c, 5, INK3, .7) for c in CC.values())


s = ['<rect width="%d" height="100%%" fill="#FFFFFF"/>' % W]
s.append(Tx(W / 2, 70, 'URBAN SKELETON', 34, OXBLOOD, 'middle', 700, 3))
s.append('<text x="%.1f" y="108" font-size="22" fill="%s" font-weight="600" style="font-family:PlexHe" text-anchor="middle" direction="rtl">%s</text>' % (W / 2, INK3, 'שלד עירוני'))
P = [Frame(WIN, X0 + i * (PW + GAP), PY, PW) for i in range(3)]
DIL = RIVERS['Río Dílar']

# 1 · the base stays, we take half
F = P[0]; o = [light(F)]
o.append(F.fill(BASE, REDTINT, .55) + F.fill(OURS, CHART, .38))
o.append(F.fill(PARK.buffer(30), GREEN, .85) + F.fill(BERM.buffer(15), OLIVE, .8) + F.fill(FRONT.buffer(10), RED, .85))
o.append(F.line(TRAIN, BLUEDEEP, 12, None, .45) + F.line(TRAIN, BLUEDEEP, 3) + F.line(L1_EAST, BLUEDEEP, 3) + F.line(TO_GABIAS, BLUEDEEP, 3, '6 5'))
for f in (.25, .6):                                            # Churriana's streets carry on into the half
    a = np.array(FRONT_LINE.interpolate(f, normalized=True).coords[0])
    o.append(fat_arrow(F, LineString([tuple(a + np.array([60, 420])), tuple(a - np.array([110, 700]))]), RED, 11))
rv = substring(DILAR, DILAR.project(Point(441000, 4110600)), DILAR.project(Point(442900, 4108200)))
o.append(fat_arrow(F, rv if Point(rv.coords[0]).y > Point(rv.coords[-1]).y else LineString(rv.coords[::-1]), GREEN, 12, .6))
o.append(''.join(node(F, p, r, BLUEDEEP) for p, r in zip(STATIONS, (13, 9, 9))))
o.append(node(F, FRONT.centroid, 11, RED) + town_dots(F))
o.append(F.line(FENCE, OXBLOOD, 2.5, '7 5'))
o.append('</g>'); P[0].body = ''.join(o)

# 2 · all the base
F = P[1]; o = [light(F)]
o.append(F.fill(BASE, CHART, .38))
o.append(F.fill(DIL.buffer(130).intersection(BASE.buffer(600)), GREEN, .85))
o.append(F.fill(RWY.buffer(70, cap_style=1), OLIVE, .85))
for fg in FINGERS:
    g = fg.intersection(WIN)
    if not g.is_empty and g.length > 300: o.append(fat_arrow(F, g, GREEN, 12, .7))
mid = np.array(BASE.centroid.coords[0])
M2 = smooth_open([tuple(j), tuple(NEC + np.array([-40, -25])), (mid[0] - 300, mid[1] + 600), (mid[0] - 250, mid[1] - 200),
                  (mid[0] - 120, BASE.bounds[1] + 380), (mid[0] - 60, BASE.bounds[1] - 400)])
o.append(F.line(M2, BLUEDEEP, 12, None, .45) + F.line(M2, BLUEDEEP, 3) + F.line(L1_EAST, BLUEDEEP, 3))
o.append(''.join(node(F, M2.interpolate(f, normalized=True), r, BLUEDEEP) for f, r in ((.3, 10), (.55, 14), (.78, 10))))
o.append(node(F, OLD, 15, BURG) + town_dots(F))
o.append('</g>'); P[1].body = ''.join(o)

# 3 · rings around the base
F = P[2]; o = [light(F)]
for d, op in ((1400, .14), (900, .22), (430, .32)):
    o.append(F.fill(BASE.buffer(d).difference(BASE.buffer(d - 470 if d > 430 else 0)), CHART, op))
o.append(F.fill(BASE.buffer(220).difference(BASE), RED, .55) + F.fill(BASE, REDTINT, .55))
o.append(F.fill(DIL.buffer(120).intersection(BASE.buffer(1300)).difference(BASE.buffer(150)), GREEN, .85))
RING = BASE.buffer(430).exterior
o.append(F.line(RING, OLIVE, 4, '10 6'))
ARC = BASE.buffer(120).exterior
MA = ARC.difference(DIL.buffer(330)); MA = max(getattr(MA, 'geoms', [MA]), key=lambda g: g.length)
o.append(F.line(MA, BLUEDEEP, 12, None, .45) + F.line(MA, BLUEDEEP, 3) + F.line(L1_EAST, BLUEDEEP, 3))
bc = np.array(BASE.centroid.coords[0])
for ang in (100, 20, 300, 200):                                # building grows outward
    v = np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang))])
    st = Point(bc + v * 10).buffer(1).boundary
    a0 = np.array(BASE.exterior.interpolate(BASE.exterior.project(Point(bc + v * 3000))).coords[0])
    p0 = a0 + v * 500
    o.append(fat_arrow(F, LineString([tuple(p0), tuple(p0 + v * 900)]), CHART, 11, .85))
o.append(''.join(node(F, MA.interpolate(f, normalized=True), 11, BLUEDEEP) for f in (.3, .7)))
o.append(town_dots(F))
o.append('</g>'); P[2].body = ''.join(o)

TITLES = [('THE BASE STAYS · HALF', 'new edge · hill · front'), ('ALL THE BASE', 'green spine · metro through'),
          ('RINGS', 'belt · bike ring · growth outward')]
for F, (t, sub) in zip(P, TITLES):
    s.append(F.body)
    s.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="none" stroke="%s" stroke-width="1.2"/>' % (F.x, F.y, F.w, F.h, INK3))
    s.append(Tx(F.x + F.w / 2, F.y + F.h + 40, t, 18, INK, 'middle', 700, 1.6))
    s.append(Tx(F.x + F.w / 2, F.y + F.h + 62, sub.upper(), 12, INK3, 'middle', 500, 1.4))
H = int(PY + P[0].h + 100)

HEF = os.environ.get('HE_FONT', '')
FONT_CSS = ("@font-face{font-family:PlexHe;src:url('file://%s') format('woff')}" % HEF if HEF else '') + ''.join(
    "@font-face{font-family:Plex;src:url('file://%s') format('truetype');font-weight:%d}" % (os.path.join(FONTS, f), w)
    for f, w in (('IBMPlexSans-Regular.ttf', 400), ('IBMPlexSans-Medium.ttf', 500), ('IBMPlexSans-SemiBold.ttf', 600), ('IBMPlexSans-SemiBold.ttf', 700)))
svg = '<svg width="%d" height="%d" viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg" style="font-family:Plex,sans-serif">%s</svg>' % (W, H, W, H, ''.join(s))
NAME = 'skelj_board'
open(os.path.join(OUT, NAME + '.html'), 'w', encoding='utf-8').write(
    '<!doctype html><html><head><meta charset="utf-8"><style>%s*{margin:0;padding:0}body{width:%dpx;height:%dpx;overflow:hidden}</style></head><body>%s</body></html>' % (FONT_CSS, W, H, svg))
print(NAME + '.html', W, H)
