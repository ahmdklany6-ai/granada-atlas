"""Exercise 2.2 · URBAN SKELETON, the three alternatives as white plans with a green park (owner, 22 Dec 2026: "the white map
and the green park"). The city is white with fine lines and soft shadows; only what makes the skeleton has colour: the park
green, the metro red, the river blue. A few words on thin pins. Style taken from a reference, our own drawing.
Real geometry from skeleton_board.py (base, runway, rivers, streets, buildings, planned metro L1). The new blocks, the park
strips, the metro routes in and around the base and the stops are our planning hypothesis.

usage: HE_FONT=<woff> python3 tools/ex22_pages/skeleton_w.py <zones_alt1.json> <out dir> <font dir>
CLEAN=1 leaves out every word, pin and frame and writes the three maps as separate sheets (skelc_1..3) and side by side (skelc_all).
render: node tools/ex22_pages/group_icons_render.js <out dir> skelw_   (or skelc_)
Not part of the site or of the tests."""
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'skeleton_board.py'), encoding='utf-8').read().split('# ---------------------------------------------------------------- the board')[0])
from shapely.affinity import rotate, translate
from shapely.ops import split
random.seed(22)

W, PW, GAP, X0, PY = 2500, 770, 45, 50, 210
bx0, by0, bx1, by1 = BASE.bounds
cx, cy, HALF = (bx0 + bx1) / 2 + 10, (by0 + by1) / 2 + 60, 1800
WIN = box(cx - HALF, cy - HALF, cx + HALF, cy + HALF); WIN3 = translate(WIN, 270, 240)   # the rings need room to the north-east
ALLW = WIN.union(WIN3).envelope
LAWN, LAWN2, LAWN3, TREE, TREE2 = '#A8BD7D', '#BACB93', '#97AE6B', '#6F8747', '#8CA35E'
COURT, SHADOW, EDGE, HAIR, WATER = '#DFE8CD', '#8FA3B0', '#A9B2B6', '#D3D8DA', '#A9C6D3'
BIGGEST = lambda g: max(getattr(g, 'geoms', [g]), key=lambda q: q.length if 'Line' in q.geom_type else q.area)
polys = lambda g: [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and not q.is_empty]


def soft(g, r=60):
    return g.buffer(r, join_style=1).buffer(-2 * r, join_style=1).buffer(r, join_style=1)


def built(F, g, m, op=.4, fill='#FFFFFF', edge='#C2CACD', sw=.35):
    """white roofs with a shadow m metres long, to the south-west"""
    if g.is_empty: return ''
    d = F.d(g); L = m * F.k; n = max(2, int(L / .8))
    sh = ''.join('<path d="%s" transform="translate(%.2f,%.2f)"/>' % (d, -L * i / n * .55, L * i / n * .85) for i in range(1, n + 1))
    return '<g fill="%s" fill-rule="evenodd" opacity="%s">%s</g><path d="%s" fill="%s" fill-rule="evenodd" stroke="%s" stroke-width="%s"/>' % (SHADOW, op, sh, d, fill, edge, sw)


def blocks(area, ang, bw=124, bh=96, st=24):
    """courtyard blocks on a grid; returns the roofs and the courts"""
    o = area.centroid; a = rotate(area, -ang, origin=o); x0, y0, x1, y1 = a.bounds; R, C = [], []
    y = y0
    while y < y1:
        x = x0
        while x < x1:
            c = BIGGEST(box(x, y, x + bw, y + bh).intersection(a)) if box(x, y, x + bw, y + bh).intersects(a) else None
            if c is not None and c.geom_type == 'Polygon' and c.area > .5 * bw * bh:
                c = c.buffer(-6, join_style=2).buffer(6, join_style=2)
                if not c.is_empty and c.geom_type == 'Polygon':
                    inn = c.buffer(-20, join_style=2); r = c.difference(inn); u = random.random(); b = c.bounds
                    if u < .3: r = r.difference(box(b[0] + bw * .4, b[1] - 1, b[0] + bw * .4 + 16, b[1] + 16))
                    elif u < .55: r = r.difference(box(b[2] - 16, b[1] + bh * .35, b[2] + 1, b[1] + bh * .35 + 18))
                    R += polys(r); C += polys(inn)
            x += bw + st
        y += bh + st
    f = lambda L: rotate(unary_union(L), ang, origin=o) if L else Polygon()
    return f(R), f(C)


def tree(F, c, r):
    x, y = F.p(c); r *= F.k
    return ('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#4E6233" opacity=".28"/><circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/><circle cx="%.1f" cy="%.1f" r="%.1f" fill="#C3D29F" opacity=".55"/>' % (
        x - r * .5, y + r * .75, r, x, y, r, random.choice((TREE, TREE2)), x + r * .25, y - r * .28, r * .5))


def trees(F, area, n, r=(8, 15)):
    x0, y0, x1, y1 = area.bounds; P_ = []; k = 0
    while len(P_) < n and k < n * 60:
        k += 1; q = (random.uniform(x0, x1), random.uniform(y0, y1))
        if area.contains(Point(q)): P_.append(q)
    return ''.join(tree(F, q, random.uniform(*r)) for q in sorted(P_, key=lambda q: -q[1]))


def park(F, area, axis, n, amp=.3, wl=420):
    """lawns in soft tones, two white paths weaving round the axis, trees between them"""
    area = area.buffer(0); o = [F.fill(area, LAWN)]
    L = axis.length; w = area.area / max(L, 1); T_ = np.arange(0, L, 12); pa = []
    def at(t, off):
        a, b = np.array(axis.interpolate(max(t - 60, 0)).coords[0]), np.array(axis.interpolate(min(t + 60, L)).coords[0])
        u = (b - a) / (np.linalg.norm(b - a) + 1e-9); return tuple(np.array(axis.interpolate(t).coords[0]) + np.array([-u[1], u[0]]) * off)
    for ph, k_, sg in ((0, 1.7, 1), (.9, 2.6, -1)):
        pa.append(LineString([at(t, sg * w * amp * (.55 + .6 * math.sin(2 * math.pi * t / (wl * k_) + ph))) for t in T_]))
    for i, t in enumerate(np.arange(wl * .5, L, wl)):
        z = w * (.9 if i % 2 else -.9); pa.append(LineString([at(max(t - z * .5, 0), -w * 2), at(t, 0), at(min(max(t + z * .5, 0), L), w * 2)]))
    eyes = [e_ for e_ in polys(area.difference(unary_union(pa).buffer(5)))]
    for i, q in enumerate(sorted(eyes, key=lambda q: q.centroid.y)):
        o.append(F.fill(q, (LAWN, LAWN2, LAWN3)[i % 3]))
    ways = unary_union(pa).buffer(5).intersection(area)
    o.append(F.fill(ways, '#FFFFFF'))
    o.append(trees(F, area.buffer(-8).difference(unary_union(pa).buffer(13)), n))
    return ''.join(o)


def metro(F, ln, op=1):
    return F.line(ln, '#FFFFFF', 9, None, .95 * op) + F.line(ln, RED, 4.2, None, op)


def stop(F, pt, r=8.5):
    x, y = F.p(pt.coords[0]); return '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#FFFFFF" stroke="%s" stroke-width="4"/>' % (x, y, r, RED)


def pin(F, at, fx, fy, t, col=INK):
    """a dot on the thing, a thin line, a word or two"""
    x, y = F.p(at); X, Y = F.x + fx * F.w, F.y + fy * F.h; dx, dy = X - x, Y - y
    a = 'start' if dx > 5 else 'end' if dx < -5 else 'middle'
    tx = X + (6 if dx > 5 else -6 if dx < -5 else 0); ty = Y + (5 if abs(dx) > 5 else -9 if dy < 0 else 19)
    return ('<path d="M%.1f,%.1f L%.1f,%.1f" stroke="%s" stroke-width="1.2"/><circle cx="%.1f" cy="%.1f" r="4" fill="%s" stroke="#FFFFFF" stroke-width="1.4"/>' % (x, y, X, Y, col, x, y, col) +
            Tx(tx, ty, t, 16.5, col, a, 600, .3, 'stroke="#FFFFFF" stroke-width="5" stroke-linejoin="round" paint-order="stroke"'))


CLEAN = bool(os.environ.get('CLEAN'))
if CLEAN:
    Tx = pin = lambda *a, **k: ''

TERT = unary_union([g for p, g in loadw(os.path.join(VEC, 'streets_major.json'), lambda p: p.get('hw', '').startswith('tertiary'), ALLW.buffer(300))])
CITY = BLD.intersection(ALLW.buffer(60)); TOWN = CITY.difference(BASE.buffer(5)); INB = CITY.intersection(BASE)
FRONT_LINE = BIGGEST(FRONT_LINE)
NEAR = unary_union([q for q in polys(TOWN) if q.distance(BASE) < 1300])
N8 = NEAR.buffer(9, quad_segs=1); FREE = NEAR.buffer(26, quad_segs=1)                              # keep new blocks off existing buildings
DIL = BIGGEST(RIVERS['Río Dílar'].intersection(ALLW.buffer(400)) if RIVERS['Río Dílar'].geom_type == 'LineString' else DILAR)
ROADS_ = unary_union([MAJOR, MOTOR, TERT]).intersection(ALLW)
RIV_ALL = unary_union(list(RIVERS.values()))


def city(F):
    o = [F.open(), F.fill(ALLW, '#FFFFFF')]
    o.append(F.fill(FARM.intersection(ALLW), '#FAFBF7', 1, 0, '#E7EADF', .7))
    for g, w in ((TERT, 3.2), (MAJOR, 4.6), (MOTOR, 7)):
        o.append(F.line(g, HAIR, w) + F.line(g, '#FFFFFF', w - 1.3))
    o.append(F.line(RIV_ALL, WATER, 4))
    return ''.join(o)


def base_stays(F, keep):
    return (F.fill(keep, '#F1EFEC') + F.fill(RWY.buffer(24, cap_style=2).intersection(keep), '#FFFFFF', 1, 0, '#CFC9C3', .8) +
            F.line(BIGGEST(RWY) if 'Line' in RWY.geom_type else LineString([RWY.centroid, RWY.centroid.buffer(1).exterior.coords[0]]), '#CFC9C3', 1, '7 7') +
            built(F, INB.intersection(keep), 9, .35, '#FBFAF8', '#BDB6B0') + F.line(keep.exterior, '#8C827B', 1.3, '5 4'))


Fs = [Frame((WIN, WIN, WIN3)[i], X0 + i * (PW + GAP), PY, PW) for i in range(3)]
rn = np.array(RWY.minimum_rotated_rectangle.exterior.coords) if RWY.geom_type == 'Polygon' else np.array([RWY.coords[0], RWY.coords[-1]] * 2)
ed = max(zip(rn[:-1], rn[1:]), key=lambda q: np.hypot(*(q[1] - q[0]))); ANG = math.degrees(math.atan2(*(ed[1] - ed[0])[::-1])) - 90
riv = lambda a, b: substring(DIL, *sorted((DIL.project(Point(a)), DIL.project(Point(b)))))
north, tip = tuple(NWC + np.array([-120, 500])), tuple(STIP + np.array([250, -350]))

# 1 · the base stays, we take half
F = Fs[0]; keep = BASE.difference(OURS.buffer(1)); keep = BIGGEST(keep); o = [city(F), base_stays(F, keep)]
fang = math.degrees(math.atan2(*(np.array(FENCE.coords[0]) - np.array(FENCE.coords[-1]))[::-1])) - 90
pk = soft(OURS.intersection(DIL.buffer(230)).union(riv(north, fb).buffer(85).difference(keep.buffer(5))), 20)
pk = BIGGEST(pk.difference(N8))
hill = BERM.buffer(12)
o.append(built(F, TOWN, 12, .4))
o.append(park(F, pk, riv(north, fb), 230, .24) + F.line(riv(north, fb), WATER, 5))
o.append(F.fill(hill, LAWN3) + trees(F, hill, 70, (9, 15)))
land = OURS.difference(unary_union([pk.buffer(16), hill.buffer(14), TRAIN.buffer(26), FRONT.buffer(16), FREE]))
r, c = blocks(land, fang, 92, 72, 18); o.append(F.fill(c, COURT) + built(F, r, 22, .6, edge='#7F8B91', sw=.8))
fr = FRONT.difference(TRAIN.buffer(24)); fr = unary_union([q for q in polys(fr.difference(unary_union([FRONT_LINE.interpolate(t).buffer(9) for t in range(80, int(FRONT_LINE.length), 95)])))])
o.append(built(F, fr.buffer(-3), 14, .6, '#E6CBC3', RED, .8))
o.append(metro(F, L1_EAST, .45) + metro(F, TRAIN) + ''.join(stop(F, q) for q in STATIONS))
o += [pin(F, riv(north, fb).interpolate(.30, normalized=True).coords[0], .20, .64, 'River park'), pin(F, FRONT_LINE.interpolate(.5, normalized=True).coords[0], .24, .10, 'Shops'),
      pin(F, STATIONS[1].coords[0], .55, .27, 'Metro', RED), pin(F, hill.centroid.coords[0], .55, .42, 'Green hill'), '</g>']
F.body = ''.join(o)

# 2 · all the base
F = Fs[1]; o = [city(F)]
axis = riv(north, tip); pk = BIGGEST(soft(axis.buffer(120), 25).difference(N8))
S1, S2 = (.56, 1.05) if ed[1][1] < ed[0][1] else (1.05, .56)          # the spine runs on south to the river park
ax2 = LineString([(ed[0] + ed[1]) / 2 + (ed[0] - ed[1]) * S1, (ed[0] + ed[1]) / 2 + (ed[1] - ed[0]) * S2]); spine = BIGGEST(ax2.buffer(75, cap_style=1).difference(axis.buffer(3000, single_sided=True) if not axis.buffer(3000, single_sided=True).contains(BC) else axis.buffer(-3000, single_sided=True)))
M2 = smooth_open([tuple(j), tuple(NEC + np.array([-40, -25])), (c0x := BC.x - 330, BC.y + 560), (BC.x - 270, BC.y - 100), (BC.x - 80, BC.y - 620), tuple(np.array(tip) + [-150, 150])])
KEEPB = [g for g in polys(INB) if g.area > 350]; KEPT_ = unary_union([g for g in KEEPB if g.distance(OLD) < 420])
o.append(built(F, TOWN, 12, .4) + park(F, pk, axis, 420, .24) + F.line(axis, WATER, 5) + park(F, spine, ax2, 110, .3, 360))
land = BASE.difference(unary_union([pk.buffer(18), spine.buffer(20), M2.buffer(24), KEPT_.buffer(22), FREE]))
r, c = blocks(land, ANG, 104, 80, 20); o.append(F.fill(c, COURT) + built(F, r, 24, .6, edge='#7F8B91', sw=.8))
o.append(built(F, KEPT_, 15, .6, '#C98F84', BURG, .8) + metro(F, L1_EAST, .45) + metro(F, M2))
ST2 = [M2.interpolate(f, normalized=True) for f in (.3, .56, .82)]; o.append(''.join(stop(F, q) for q in ST2))
o += [pin(F, axis.interpolate(.5, normalized=True).coords[0], .22, .60, 'River park'), pin(F, ax2.interpolate(.8, normalized=True).coords[0], .86, .78, 'Green spine'),
      pin(F, ST2[0].coords[0], .36, .13, 'Metro', RED), pin(F, KEPT_.centroid.coords[0], .808, .13, 'Kept buildings', BURG), '</g>']
F.body = ''.join(o)

# 3 · rings around the base: the belt, then buildings that rise with distance (the roofs and the shadows deepen ring by ring)
F = Fs[2]; o = [city(F)]
side = max(split(ALLW, DIL).geoms, key=lambda g: g.intersection(BASE).area)
axis = riv(north, tip); pk = BIGGEST(soft(axis.buffer(130), 25).difference(unary_union([BASE.buffer(12), N8])))
circ = lambda d: BASE.convex_hull.buffer(d).intersection(side)
OUTS = (200, 440, 740, 1100); TINT = ('#FAF1EE', '#F3E0DA', '#EACBC2'); LONG = (13, 22, 34)
o.append(''.join(F.fill(circ(OUTS[i + 1]), TINT[i]) for i in (2, 1, 0)) + ''.join(F.line(g, '#FFFFFF', w) for g, w in ((TERT, 2.4), (MAJOR, 3.6), (MOTOR, 6))) + F.line(RIV_ALL, WATER, 4))
o.append(built(F, unary_union([q for q in polys(TOWN) if not circ(OUTS[-1]).contains(q.centroid)]), 12, .4))
for i in range(3)[::-1]:
    band = circ(OUTS[i + 1]).difference(circ(OUTS[i] if i else 0)); inn = unary_union([q for q in polys(TOWN) if band.contains(q.centroid)])
    land = band.difference(unary_union([circ(OUTS[0]), pk.buffer(18), FREE, ROADS_.buffer(16), RIV_ALL.buffer(60), L1_EAST.buffer(20)]))
    rs, cs = [], []
    for q in polys(land.buffer(-20).buffer(20)):
        if q.area > 16000:
            r, c = blocks(q, ANG, 124 - 8 * i, 96 - 4 * i); rs.append(r); cs.append(c)
    o.append(F.fill(unary_union(cs), COURT) + built(F, unary_union(rs + [inn]), LONG[i], .5, '#FFFFFF', '#B9A29B', .35))
o.append(''.join(F.line(circ(d).exterior.difference(side.exterior.buffer(5)), RED, 1.3, '2 7', .8) for d in OUTS[1:]))
belt = soft(BASE.buffer(175), 60).difference(unary_union([BASE.buffer(8), pk.buffer(4), N8])).intersection(side)
belt = unary_union([q for q in polys(belt.buffer(-6).buffer(6)) if q.area > 2500])
o.append(park(F, pk, axis, 300, .22) + F.line(axis, WATER, 5) + base_stays(F, BASE))
o.append(F.fill(belt, LAWN) + F.fill(belt.intersection(BASE.buffer(50)), LAWN2) + trees(F, belt.difference(BASE.buffer(105).exterior.buffer(22)), 330))
cut = unary_union([pk.buffer(20), ALLW.difference(side).buffer(140)])
BR = BIGGEST(soft(BASE.buffer(185), 80).exterior.difference(cut)); MA = BIGGEST(soft(BASE.buffer(105), 60).exterior.difference(cut))
o.append(F.line(BR, '#FFFFFF', 6) + F.line(BR, TREE, 2.8, '9 6') + metro(F, L1_EAST, .45) + metro(F, MA))
ST3 = [MA.interpolate(f, normalized=True) for f in (.2, .5, .8)]; o.append(''.join(stop(F, q) for q in ST3))
def lab(d, t):
    y = BC.y
    while circ(d).contains(Point(BC.x - 150, y)): y += 10
    return Tx(*np.add(F.p((BC.x - 150, y)), (0, 6)), t, 16.5, RED, 'middle', 600, .3, 'stroke="#FFFFFF" stroke-width="5" stroke-linejoin="round" paint-order="stroke"')
o += [lab(340, 'Low'), lab(590, 'Higher'), lab(795, 'Highest'), pin(F, axis.interpolate(.5, normalized=True).coords[0], .14, .76, 'River park'),
      pin(F, min(ST3, key=lambda q: q.y).coords[0], .56, .62, 'Metro ring', RED), pin(F, max(BR.coords, key=lambda q: q[0]), .56, .42, 'Bike ring'),
      Tx(*F.p((BC.x - 350, BC.y + 60)), 'Air base', 19, INK3, 'middle', 600, .5), '</g>']
F.body = ''.join(o)
F0 = Fs[0]; q = keep.centroid
s = ['<rect width="%d" height="100%%" fill="#FFFFFF"/>' % W, Tx(X0, 96, 'Urban skeleton', 50, INK, 'start', 600, -.5),
     '<text x="%d" y="96" font-size="40" fill="%s" font-weight="600" style="font-family:PlexHe" text-anchor="end">%s</text>' % (W - X0, INK3, 'שלד עירוני')]
for F, t in zip(Fs, ('The base stays', 'All the base', 'Rings around the base')):
    s.append(Tx(F.x, F.y - 24, t, 27, RED, 'start', 600, 0) + F.body)
    s.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="none" stroke="#C9CED0" stroke-width="1.2"/>' % (F.x, F.y, F.w, F.h))
s.append(Tx(*F0.p((q.x + 60, q.y - 250)), 'Air base', 19, INK3, 'middle', 600, .5))
if CLEAN:
    def sheet(name, x, y, w, h, z, body):
        open(os.path.join(OUT, name), 'w', encoding='utf-8').write('<!doctype html><html><head><meta charset="utf-8"><style>*{margin:0;padding:0}body{width:%dpx;height:%dpx;overflow:hidden}</style></head><body><svg width="%d" height="%d" viewBox="%s %s %s %s" xmlns="http://www.w3.org/2000/svg" style="display:block"><rect x="%s" y="%s" width="%s" height="%s" fill="#FFFFFF"/>%s</svg></body></html>' % (w * z, h * z, w * z, h * z, x, y, w, h, x, y, w, h, body))
    for i, F in enumerate(Fs): sheet('skelc_%d.html' % (i + 1), F.x, F.y, F.w, F.h, 2.6, F.body)
    sheet('skelc_all.html', X0, PY, W - 2 * X0, PW, 1.6, ''.join(F.body for F in Fs))
    sys.exit()
H = int(PY + PW + 60)
HEF = os.environ.get('HE_FONT', '')
FONT_CSS = ("@font-face{font-family:PlexHe;src:url('file://%s') format('woff')}" % HEF if HEF else '') + ''.join(
    "@font-face{font-family:Plex;src:url('file://%s') format('truetype');font-weight:%d}" % (os.path.join(FONTS, f), w)
    for f, w in (('IBMPlexSans-Regular.ttf', 400), ('IBMPlexSans-SemiBold.ttf', 600)))
open(os.path.join(OUT, 'skelw_board.html'), 'w', encoding='utf-8').write(
    '<!doctype html><html><head><meta charset="utf-8"><style>%s*{margin:0;padding:0}body{width:%dpx;height:%dpx;overflow:hidden}</style></head><body><svg width="%d" height="%d" xmlns="http://www.w3.org/2000/svg" style="font-family:Plex,sans-serif;display:block">%s</svg></body></html>' % (FONT_CSS, W, H, W, H, ''.join(s)))
print('skelw_board.html', W, H)
