"""Exercise 2.2 · new alternative "the base stays, we take half the land" — the planning-principles BOARD.
Owner, 21 Dec 2026: one schematic diagram where the principles lie over each other as crossing ribbons, ordered like the
Sasaki connectivity diagram they pointed at (inspiration only), with flat illustrated people, bikes, a tram and trees in
the style of the figure packs they sent (drawn here, flat_people.py), nothing floating, and a detailed SECTION.

Top: the diagram — metro along the base edge with its stop and walking circles, the green hill against noise, the river
park along the Dílar, the shopping front coming from Churriana, the walking & cycling path through all of them.
Bottom: a schematic section from the river to the base. Not to scale; heights are not set (homes, hill).

usage: python3 tools/ex22_pages/principles_board.py <out dir> <font dir with IBMPlexSans-*.ttf>
render: node tools/ex22_pages/group_icons_render.js <out dir> bs_board
Not part of the site or of the tests."""
import os, re, sys, html, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flat_people import *
OUT, FONTS = sys.argv[1:3]
os.makedirs(OUT, exist_ok=True)
W, H = 1600, 1300
DARK = bool(os.environ.get('DARK'))                             # DARK=1: our dark red as the background
BG = RED if DARK else REDTINT
e = html.escape

class Curve:
    def __init__(s, *segs):
        s.segs = [tuple(np.array(q, float) for q in g) for g in segs]
        pts = []
        for p0, c1, c2, p1 in s.segs:
            t = np.linspace(0, 1, 200)[:, None]
            pts.append((1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * c1 + 3 * (1 - t) * t ** 2 * c2 + t ** 3 * p1)
        s.pts = np.vstack(pts)
        s.cum = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s.pts, axis=0), axis=1))]; s.L = s.cum[-1]
    @property
    def d(s):
        out = 'M%.1f,%.1f' % tuple(s.segs[0][0])
        for _, c1, c2, p1 in s.segs: out += ' C%.1f,%.1f %.1f,%.1f %.1f,%.1f' % (*c1, *c2, *p1)
        return out
    def at(s, f):
        l = np.clip(f, 0, 1) * s.L; i = int(np.clip(np.searchsorted(s.cum, l), 1, len(s.pts) - 1))
        dv = s.pts[i] - s.pts[i - 1]; return s.pts[i], dv / (np.linalg.norm(dv) or 1)
    def off(s, o, f0=0, f1=1):
        dv = np.gradient(s.pts, axis=0); dv /= np.linalg.norm(dv, axis=1)[:, None]
        p = s.pts + np.c_[-dv[:, 1], dv[:, 0]] * o
        i0, i1 = np.searchsorted(s.cum, f0 * s.L), np.searchsorted(s.cum, f1 * s.L)
        return p[i0:i1]
    def nearest(s, q):
        i = int(np.argmin(np.linalg.norm(s.pts - np.array(q), axis=1))); return s.cum[i] / s.L
def pd(p, step=2): return 'M' + ' L'.join('%.1f,%.1f' % tuple(q) for q in p[::step])
def ang(v): return math.degrees(math.atan2(v[1], v[0]))

def T(x, y, s, size=16, fill=INK, anchor='start', weight=700, ls=1.5, rot=None):
    tr = ' transform="rotate(%.1f %.1f %.1f)"' % (rot, x, y) if rot is not None else ''
    return '<text x="%.1f" y="%.1f" font-size="%s" fill="%s" text-anchor="%s" font-weight="%s" letter-spacing="%s"%s>%s</text>' % (
        x, y, size, fill, anchor, weight, ls, tr, e(s))
PID = iter(range(10 ** 6))
def on_path(d, s, col, size=17, offset='50%', dy=6, ls=3, weight=700):
    i = 'p%d' % next(PID)
    return ('<path id="%s" d="%s" fill="none"/><text font-size="%s" font-weight="%s" fill="%s" letter-spacing="%s" dy="%s">'
            '<textPath href="#%s" startOffset="%s" text-anchor="middle">%s</textPath></text>') % (i, d, size, weight, col, ls, dy, i, offset, e(s))
def stroke(d, col, w, op=1, cap='round', dash=None, extra=''):
    return '<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="%s" stroke-linejoin="round" opacity="%s"%s %s/>' % (
        d, col, w, cap, op, ' stroke-dasharray="%s"' % dash if dash else '', extra)
def head_arrow(p, a, col, s=46):
    a = math.radians(a); u = np.array([math.cos(a), math.sin(a)]); n = np.array([-u[1], u[0]]); p = np.array(p, float)
    q = [p + u * s * .55, p - u * s * .45 + n * s * .62, p - u * s * .45 - n * s * .62]
    return '<path d="M%s Z" fill="%s"/>' % (' L'.join('%.1f,%.1f' % tuple(x) for x in q), col)
def rail(d, col, w):
    return stroke(d, col, w) + stroke(d, PAPER, w * .62, 1, 'butt', '3 %.1f' % (w * .42)) + stroke(d, col, w * .16, 1, 'butt')
def stand_on(c, f, fn, *a, lift=0, **k):              # a figure whose feet sit exactly on a ribbon's centre line
    p, _ = c.at(f); return fn(p[0], p[1] + lift, *a, **k)

LT = CREAM if DARK else RED                                    # what is red on the light version
s = ['<rect width="%d" height="%d" fill="%s"/>' % (W, H, BG)]

# =========================================================== the diagram (top, 0–830)
TOPH = 830
S = np.array([770.0, 470.0])                                   # the metro stop at the heart of the quarter
NB = np.array([1010.0, 215.0])                                 # the quiet neighbourhood
METRO = Curve(((-30, 720), (240, 660), (520, 520), S), (S, (960, 425), (1160, 300), (1330, 205)), ((1330, 205), (1430, 150), (1500, 128), (1590, 105)))
HILLP = METRO.off(78, .5, 1)                                    # the hill runs beside the metro, on the base side
PARK = Curve(((-40, 300), (150, 300), (250, 430), (300, 560)), ((300, 560), (345, 680), (440, 790), (600, 860)))
FRONT = Curve(((640, -20), (650, 140), (700, 300), S + np.array([-12, -28])))
WALK = Curve(((-30, 800), (180, 810), (380, 700), (520, 620)), ((520, 620), (650, 550), (860, 590), (960, 520)),
             ((960, 520), (1050, 455), (1030, 330), (1110, 230)), ((1110, 230), (1180, 140), (1250, 80), (1300, -20)))
ARRIVE = [Curve(((x, 44), (x - 4, 74), (x - 8, 100), (x - 14, y))) for x, y in ((905, 128), (1010, 112), (1115, 128))]

# walking circles (under everything)
s.append('<circle cx="%.1f" cy="%.1f" r="228" fill="%s" fill-opacity=".10" stroke="%s" stroke-width="2.4" stroke-dasharray="9 8"/>' % (*S, BLUEDEEP, BLUEDEEP))
s.append('<circle cx="%.1f" cy="%.1f" r="122" fill="%s" fill-opacity=".14" stroke="%s" stroke-width="2.4" stroke-dasharray="9 8"/>' % (*S, BLUEDEEP, BLUEDEEP))
s.append('<circle cx="%.1f" cy="%.1f" r="150" fill="%s" fill-opacity=".45" stroke="%s" stroke-width="2.4" stroke-dasharray="3 7"/>' % (*NB, PAPER, OXBLOOD))
s.append(T(S[0] - 168, S[1] - 168, '10 MIN WALK', 14, BLUEDEEP, 'end', 700, 2.5))
s.append(T(694, 342, '5 MIN WALK', 14, BLUEDEEP, 'end', 700, 2.5))
s.append(T(NB[0] - 30, NB[1] - 4, 'QUIET', 16, OXBLOOD, 'middle', 700, 2.5) + T(NB[0] - 30, NB[1] + 16, 'NEIGHBOURHOOD', 16, OXBLOOD, 'middle', 700, 2.5))
for a, k in zip(np.linspace(28, 152, 6), ('shops', 'cafe', 'health', 'school', 'market', 'stop')):     # everyday places, ≤ 10 min
    q = S + 228 * np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]); s.append(icon(*q, k, 17))
for a, k in zip(np.linspace(120, 200, 4), ('homes', 'play', 'garden', 'community')):
    q = NB + 150 * np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]); s.append(icon(*q, k, 16, OXBLOOD))
LAB = {'shops': 'shops', 'cafe': 'café', 'health': 'health', 'school': 'school', 'market': 'market', 'stop': 'bus'}
for a, k in zip(np.linspace(28, 152, 6), ('shops', 'cafe', 'health', 'school', 'market', 'stop')):
    q = S + 262 * np.array([math.cos(math.radians(a)), math.sin(math.radians(a))])
    s.append(T(q[0], q[1] + 5, LAB[k], 13, BLUEDEEP, 'middle', 700, .5))

# 1 · river park
s.append(stroke(PARK.d, KHAKI, 128, .8))
s.append(stroke(PARK.d, LIGHTBLUE, 16))
s.append(head_arrow(PARK.at(0)[0] + np.array([18, 0]), 180, KHAKI, 74))
p, u = PARK.at(1); s.append(head_arrow(p - u * 10, ang(u), KHAKI, 74))
s.append(on_path(pd(PARK.off(-46, .03, .5)), 'RIVER PARK · RÍO DÍLAR', OLIVE, 18, '55%', 6))
s.append(T(30, 445, 'CONTINUES', 14, OLIVE, 'start', 700, 2.5) + T(30, 463, 'up the river', 13, OLIVE, 'start', 600, .3))
s.append(T(640, 826, 'CONTINUES', 14, OLIVE, 'start', 700, 2.5) + T(640, 844, 'down the river', 13, OLIVE, 'start', 600, .3))

# 2 · green hill (beside the metro, base side) and the noise it stops
s.append(stroke(pd(HILLP), OLIVE, 54))
s.append(on_path(pd(METRO.off(86, .55, .95)), 'GREEN HILL AGAINST NOISE', KHAKIPALE, 15, '55%', 5, 2.5))
for k, f in enumerate(np.linspace(.53, .98, 13)):
    q = METRO.off(64, f, min(f + .01, 1))[0]; s.append(tree(q[0], q[1] + 4, .42 + .06 * (k % 3), ('round', 'cone', 'tall')[k % 3], k))
for f in (.62, .74, .86):
    q = METRO.off(150, f, f + .01)[0]; _, u = METRO.at(f); a = ang(u) + 90
    s.append('<g transform="rotate(%.1f %.1f %.1f)">' % (a, *q) + ''.join(
        '<path d="M%.1f,%.1f a%.1f,%.1f 0 0 1 0,%.1f" fill="none" stroke="%s" stroke-width="4" stroke-linecap="round" opacity="%.2f" transform="rotate(180 %.1f %.1f)"/>' % (
            q[0] + 10 + r * .1, q[1] - r, r * .7, r, 2 * r, LT, 1 - i * .25, q[0] + 10, q[1]) for i, r in enumerate((12, 24, 36))) + '</g>')
s.append(T(1490, 420, 'NOISE FROM', 14, LT, 'middle', 700, 2.5) + T(1490, 438, 'THE AIR BASE', 14, LT, 'middle', 700, 2.5))
s.append(T(1490, 456, 'stopped by the hill', 13, LT, 'middle', 600, .3))

# 3 · metro along the base edge, stop at the heart, tram on the line
s.append(rail(METRO.d, BLUEDEEP, 30))
s.append(stroke('M-30,720 L-60,730', BLUEDEEP, 6))
p, u = METRO.at(1); s.append(head_arrow(p, ang(u), BLUEDEEP, 62))
s.append(T(1555, 70, 'TO ARMILLA · GRANADA', 15, BLUEDEEP, 'end', 700, 2.5))
s.append(on_path(pd(METRO.off(-30, .06, .36)), 'METRO L1 · ALONG THE BASE EDGE', BLUEDEEP, 16, '50%', 6, 2.5))
s.append('<g transform="rotate(-17.1 14 748)">' + T(14, 748, '← Las Gabias (to be studied)', 13, BLUEDEEP, 'start', 600, .3) + '</g>')
p, u = METRO.at(.80)
s.append('<g transform="translate(%.1f %.1f) rotate(%.1f)">%s</g>' % (*p, ang(u), tram(-70, 12, .55)))
s.append('<circle cx="%.1f" cy="%.1f" r="22" fill="%s" stroke="%s" stroke-width="9"/>' % (*S, PAPER, BLUEDEEP))
s.append(T(S[0] - 80, S[1] - 26, 'METRO STOP', 14, BLUEDEEP, 'end', 700, 2))

# 4 · shopping front from Churriana into the stop
s.append(stroke(FRONT.d, LT, 38))
for f in np.linspace(.06, .82, 15):
    p, u = FRONT.at(f); n = np.array([-u[1], u[0]])
    s.append(stroke('M%.1f,%.1f L%.1f,%.1f' % (*(p - n * 20), *(p + n * 20)), BG, 3.5, 1, 'butt'))
s.append(on_path(pd(FRONT.off(-36, .02, .9)), 'SHOPPING FRONT', LT, 16, '42%', 6, 2.5))
s.append(T(668, 30, 'FROM CHURRIANA', 14, LT, 'start', 700, 2.5))
for c in ARRIVE:                                                 # Churriana's streets carried into the quarter
    s.append(stroke(c.d, PAPER, 8, 1, 'butt', '14 8'))
    p, u = c.at(1); s.append(head_arrow(p, ang(u), PAPER, 24))
s.append(T(1010, 28, "CHURRIANA'S STREETS CARRY ON", 13, OXBLOOD, 'middle', 700, 1.5))

# the walking & cycling path
s.append(stroke(WALK.d, CHART, 18) + stroke(WALK.d, PAPER, 2.6, 1, 'round', '2 9'))
p, u = WALK.at(1); s.append(head_arrow(p, ang(u), CHART, 44))
p, u = WALK.at(0); s.append(head_arrow(p + u * 6, ang(-u), CHART, 44))
s.append(on_path(pd(WALK.off(-28, .02, .3)), 'WALK & CYCLE', '#6F6430', 15, '50%', 6, 2.5))
s.append(T(1262, 52, 'to Churriana', 13, '#6F6430', 'end', 700, .3))

# people, standing exactly on the ribbons
F = []
F.append(stand_on(WALK, .03, cyclist, .5, False, RED, CHART, BLUEDEEP, 0, 2, 'long'))
F.append(stand_on(WALK, .22, person, .5, False, 'walk', BLUEDEEP, KHAKI, 2, 0, 'short', bag=CHART))
F.append(stand_on(WALK, .30, stroller, .5, False, KHAKI, top=RED, bottom=INK, skin=1, hair=2, hs='long'))
F.append(stand_on(WALK, .50, person, .5, False, 'run', CHART, INK, 4, 0))
F.append(stand_on(WALK, .64, cyclist, .5, False, BLUEDEEP, RED, INK, 2, 1, 'cap', backpack=OLIVE))
F.append(stand_on(WALK, .80, person, .5, False, 'walk', OXBLOOD, BLUEDEEP, 3, 3, 'bun'))
F.append(stand_on(FRONT, .25, person, .48, False, 'walk', CHART, INK, 1, 1, 'long', dress=False, bag=OXBLOOD))
F.append(stand_on(FRONT, .45, person, .48, True, 'stand', BLUEDEEP, KHAKI, 3, 0, 'short', cup=True))
F.append(stand_on(FRONT, .62, person, .48, False, 'walk', PAPER, BLUEDEEP, 0, 3, 'bun', dress=True, bag=RED))
F.append(person(S[0] - 52, S[1] + 6, .5, False, 'stand', RED, INK, 2, 1, 'long', phone=True) + child(S[0] - 36, S[1] + 6, .5, False, top=CHART, bottom=BLUEDEEP, skin=2))
F.append(person(S[0] + 52, S[1] + 4, .5, True, 'stand', OLIVE, INK3, 5, 5, 'bald', coat=BURG, cane=True))
F.append(person(*(METRO.off(78, .7, .71)[0] + np.array([0, 4])), .45, False, 'run', RED, INK, 0, 0))
F.append(stand_on(PARK, .30, person, .5, True, 'walk', CHART, OLIVE, 3, 4, 'long') + stand_on(PARK, .30, dog, .5, True, lift=0) if False else
         stand_on(PARK, .40, person, .5, True, 'walk', CHART, OLIVE, 3, 4, 'long'))
p, _ = PARK.at(.40); F.append(dog(p[0] - 30, p[1], .5, True))
for k, f in enumerate(np.linspace(.05, .95, 12)):            # trees along both banks
    for side in (-1, 1):
        if (f < .45 and side == -1) or (f > .55 and f < .7 and side == 1): continue
        q = PARK.off(side * (40 + (k % 3) * 8), f, f + .01)[0]
        F.append(tree(q[0], q[1] + 4, .5 + .08 * (k % 2), ('round', 'tall', 'round', 'cone')[(k + side) % 4], k))
p, _ = PARK.at(.72); F.append(bench(p[0] - 50, p[1] - 30, .5) + person(p[0] - 54, p[1] - 30, .5, False, 'sit', OXBLOOD, BLUEDEEP, 4, 0))
p, _ = PARK.at(.6); F.append(cyclist(p[0] + 36, p[1] + 44, .45, False, OLIVE, PAPER, INK, 1, 3, 'long'))
s.append(''.join(F))

# zoom circles, each tied to its ribbon by a leader line
def zoom(cx, cy, r, inner, label, col, anchor):
    cid = 'c%d' % next(PID)
    return ('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1.6"/>' % (cx, cy, *anchor, col) + '<circle cx="%.1f" cy="%.1f" r="4" fill="%s"/>' % (*anchor, col) +
            '<clipPath id="%s"><circle cx="%s" cy="%s" r="%s"/></clipPath>' % (cid, cx, cy, r) + '<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (cx, cy, r + 6, PAPER) +
            '<g clip-path="url(#%s)">%s</g>' % (cid, inner) + '<circle cx="%s" cy="%s" r="%s" fill="none" stroke="%s" stroke-width="4"/>' % (cx, cy, r, col) +
            on_path('M%.1f,%.1f A%.1f,%.1f 0 0 0 %.1f,%.1f' % (cx - r - 14, cy, r + 14, r + 14, cx + r + 14, cy), label, col, 13, '50%', 4, 2.4))
def z_stop(cx, cy):
    g = cy + 34
    return ('<rect x="%d" y="%d" width="200" height="200" fill="%s"/>' % (cx - 100, cy - 100, BLUEPALE) + '<rect x="%d" y="%d" width="200" height="80" fill="%s"/>' % (cx - 100, g, '#B9B2A6') +
            tram(cx - 90, g, .5) + '<rect x="%d" y="%d" width="80" height="6" fill="%s"/>' % (cx - 5, g - 1, INK3) +
            person(cx + 20, g, .55, True, 'stand', RED, INK, 1, 2, 'long', phone=True) + person(cx + 42, g, .55, False, 'stand', CHART, BLUEDEEP, 3, 0) + child(cx + 56, g, .55, top=BLUEDEEP, bottom=INK, skin=3))
def z_shops(cx, cy):
    g = cy + 40
    return ('<rect x="%d" y="%d" width="200" height="200" fill="%s"/>' % (cx - 100, cy - 100, PAPER) + awning_shop(cx - 95, g, 62, 72, CREAM, RED) + awning_shop(cx - 31, g, 62, 72, KHAKIPALE, OLIVE) +
            awning_shop(cx + 33, g, 62, 72, CREAM, BLUEDEEP) + '<rect x="%d" y="%d" width="200" height="60" fill="%s"/>' % (cx - 100, g, '#D8D2C4') +
            person(cx - 50, g + 14, .55, False, 'walk', BLUEDEEP, INK, 0, 1, 'long', bag=RED) + stroller(cx - 10, g + 16, .5, False, INK3, top=CHART, bottom=INK, skin=2, hs='bun', hair=3) +
            person(cx + 60, g + 12, .55, True, 'stand', OXBLOOD, KHAKI, 4, 0, cup=True))
def z_park(cx, cy):
    g = cy + 34
    return ('<rect x="%d" y="%d" width="200" height="200" fill="%s"/>' % (cx - 100, cy - 100, KHAKIPALE) + '<rect x="%d" y="%d" width="200" height="80" fill="%s"/>' % (cx - 100, g, GREEN2) +
            stroke('M%d,%d C%d,%d %d,%d %d,%d' % (cx - 100, g + 40, cx - 40, g + 30, cx + 20, g + 56, cx + 100, g + 44), LIGHTBLUE, 14) +
            tree(cx - 70, g, .7, 'round', 0) + tree(cx + 70, g, .75, 'tall', 1) + tree(cx + 40, g - 2, .55, 'cone', 2) +
            bench(cx - 22, g, .55) + person(cx - 26, g, .55, False, 'sit', RED, BLUEDEEP, 2, 0) + cyclist(cx + 10, g + 20, .48, False, BLUEDEEP, CHART, INK, 0, 2, 'long') +
            person(cx - 62, g + 22, .5, False, 'walk', OXBLOOD, INK, 3, 1) + dog(cx - 38, g + 22, .45))
s.append(zoom(1230, 762, 66, z_stop(1230, 762), 'THE STOP', BLUEDEEP, tuple(S + np.array([60, 60]))))
s.append(zoom(1420, 762, 66, z_shops(1420, 762), 'SHOPS ON THE EDGE', LT, (735, 400)))
s.append(zoom(1040, 762, 66, z_park(1040, 762), 'PARK LIFE', OLIVE, tuple(PARK.at(.88)[0])))

# title
s.append(T(64, 70, 'NEW ALTERNATIVE · THE BASE STAYS, WE TAKE HALF THE LAND', 14, OXBLOOD, 'start', 700, 2.4))
s.append(T(60, 140, 'PLANNING', 64, OXBLOOD, 'start', 700, -1) + T(60, 204, 'PRINCIPLES', 64, OXBLOOD, 'start', 700, -1))
s.append(T(64, 240, 'Four moves over each other — schematic, not to scale.', 15, OXBLOOD, 'start', 400, .3))

# =========================================================== the section (bottom, 860–1300)
Y0, G = 860, 1215                                                 # band top, ground line
s.append('<rect x="0" y="%d" width="%d" height="%d" fill="%s"/>' % (Y0, W, H - Y0, OXBLOOD if DARK else PAPER))
s.append(T(60, Y0 + 40, 'SECTION · FROM THE RIVER TO THE AIR BASE', 15, OXBLOOD, 'start', 700, 2.4))
s.append(T(60, Y0 + 60, 'Schematic: no heights are set yet — homes, hill and fence are drawn to explain the order, not their size.', 13, INK3, 'start', 400, .3))
s.append('<rect x="0" y="%d" width="%d" height="%d" fill="%s"/>' % (G, W, H - G, '#C9BFA9'))
# river and park (0–330)
s.append('<path d="M60,%d Q90,%d 130,%d Q170,%d 200,%d Z" fill="%s"/>' % (G, G + 34, G + 34, G + 34, G, LIGHTBLUE))
for x, k in ((28, 'round'), (232, 'tall'), (300, 'round')): s.append(tree(x, G, 1.05, k, x % 4))
s.append(bench(262, G, .8) + person(258, G, .8, False, 'sit', CHART, BLUEDEEP, 1, 2, 'long'))
s.append(person(195, G, .8, True, 'walk', BLUEDEEP, INK, 2, 0) + dog(170, G, .7, True))
# homes (340–700)
for x0, fl in ((350, 4), (470, 5), (590, 4)):
    h = fl * 34 + 10
    s.append('<rect x="%d" y="%d" width="104" height="%d" fill="%s"/>' % (x0, G - h, h, CREAM))
    s.append('<rect x="%d" y="%d" width="104" height="5" fill="%s"/>' % (x0, G - h, INK3))
    for k in range(fl):
        y = G - 34 * (k + 1)
        for wx in (10, 42, 74):
            s.append('<rect x="%d" y="%d" width="20" height="18" fill="%s"/>' % (x0 + wx, y + 6, LIGHTBLUE))
        if k: s.append('<rect x="%d" y="%d" width="40" height="3" fill="%s"/><path d="M%d,%d v-10 M%d,%d v-10" stroke="%s" stroke-width="1.2"/>' % (x0 + 64, y + 30, INK3, x0 + 66, y + 30, x0 + 102, y + 30, INK3))
    s.append('<rect x="%d" y="%d" width="18" height="26" fill="%s"/>' % (x0 + 12, G - 26, OXBLOOD))
s.append(tree(462, G, .9, 'round', 1) + tree(582, G, .9, 'round', 2))
s.append(person(420, G, .8, False, 'walk', RED, INK, 0, 1, 'long', bag=CHART) + child(440, G, .8, top=CHART, bottom=BLUEDEEP, skin=0))
s.append(stroller(530, G, .8, False, INK3, top=BLUEDEEP, bottom=KHAKI, skin=4, hair=0))
# street (700–860)
s.append('<rect x="700" y="%d" width="170" height="6" fill="%s"/>' % (G - 4, INK3))
s.append(tree(720, G, 1.0, 'tall', 2) + cyclist(785, G - 2, .8, False, BLUEDEEP, CHART, INK, 2, 3, 'long') + person(850, G, .8, True, 'walk', OXBLOOD, BLUEDEEP, 3, 1, 'bun'))
# metro stop (880–1080)
s.append('<rect x="880" y="%d" width="210" height="12" fill="%s"/>' % (G - 12, '#A79F90'))
s.append('<path d="M900,%d V%d M1070,%d V%d M886,%d H1084" stroke="%s" stroke-width="3"/>' % (G - 12, G - 120, G - 12, G - 120, G - 120, INK3))
s.append('<rect x="886" y="%d" width="198" height="8" fill="%s"/>' % (G - 126, BLUEDEEP))
s.append(tram(905, G - 2, .64, False, PAPER, BLUEDEEP))
s.append(person(1078, G - 12, .8, True, 'stand', CHART, INK, 2, 0, phone=True))
# green hill (1090–1340), path on top
s.append('<path d="M1090,%d C1140,%d 1180,%d 1220,%d C1260,%d 1300,%d 1345,%d Z" fill="%s"/>' % (G, G - 120, G - 150, G - 150, G - 150, G - 110, G, OLIVE))
s.append('<path d="M1185,%d h70" stroke="%s" stroke-width="5" stroke-linecap="round"/>' % (G - 148, CHART))
for x, y, k in ((1130, G - 66, 'round'), (1165, G - 116, 'cone'), (1275, G - 128, 'round'), (1310, G - 70, 'tall'), (1150, G - 92, 'bush')):
    s.append(tree(x, y + 4, .85, k, x % 4))
s.append(person(1220, G - 150, .7, False, 'run', RED, INK, 1, 0) + person(1250, G - 150, .7, True, 'walk', BLUEDEEP, KHAKI, 4, 2, 'long'))
# fence and base
FC = CREAM if DARK else INK                                     # fence: two posts, a mesh panel, a top wire
s.append(''.join('<path d="M%d,%d V%d" stroke="%s" stroke-width="3"/>' % (x, G, G - 72, FC) for x in (1346, 1374)) +
         '<path d="M1346,%d L1374,%d" stroke="%s" stroke-width="1.5"/>' % (G - 66, G - 66, FC) +
         '<clipPath id="mesh"><rect x="1346" y="%d" width="28" height="66"/></clipPath><g clip-path="url(#mesh)">' % (G - 66) +
         ''.join('<path d="M%d,%d l14,66 M%d,%d l-14,66" stroke="%s" stroke-width=".8" opacity=".7"/>' % (1346 + k, G - 66, 1346 + k, G - 66, FC) for k in range(-14, 43, 7)) + '</g>' +
         '<path d="M1340,%d L1352,%d M1368,%d L1380,%d" stroke="%s" stroke-width="2"/>' % (G - 72, G - 80, G - 72, G - 80, FC))
s.append('<rect x="1372" y="%d" width="228" height="8" fill="%s"/>' % (G - 6, '#8A8478'))
s.append(plane(1480, G - 2, .95, True, PAPER if DARK else LIGHTBLUE, BLUEDEEP))
for i, r in enumerate((16, 30, 44)):
    s.append('<path d="M1405,%d a%d,%d 0 0 0 0,%d" fill="none" stroke="%s" stroke-width="4" stroke-linecap="round" opacity="%.2f"/>' % (G - 60 - r, r * .7, r, 2 * r, LT, 1 - i * .25))
s.append('<path d="M1375,%d C1330,%d 1250,%d 1160,%d" fill="none" stroke="%s" stroke-width="3" stroke-dasharray="2 8" stroke-linecap="round"/>' % (G - 110, G - 190, G - 230, G - 225, RED))
s.append(head_arrow((1160, G - 225), 182, LT, 20))
s.append(T(1150, G - 236, 'noise passes over the homes', 13, LT, 'end', 700, .3))
# labels under the ground
N_GROUND = len(s)
for x, lab, sub, col in ((160, 'RIVER PARK', 'Río Dílar', OLIVE), (520, 'HOMES', 'quiet side · heights not set', INK), (785, 'STREET', 'trees · bikes', INK3),
                         (985, 'METRO STOP', 'L1 along the base edge', BLUEDEEP), (1220, 'GREEN HILL', 'height to be set', OLIVE), (1362, 'FENCE', '', INK), (1500, 'AIR BASE', 'stays', OXBLOOD)):
    s.append(T(x, G + 34, lab, 14, col, 'middle', 700, 2.2))
    if sub: s.append(T(x, G + 52, sub, 12, INK3, 'middle', 400, .3))
s.append(T(1540, H - 14, 'Figures and drawings: our own, in a flat style. Planning hypothesis — not a design.', 11, INK3, 'end', 400, .3))

if DARK:                                                        # texts on the dark reds: light versions of the same hues
    TXT = {OLIVE: KHAKIPALE, BLUEDEEP: BLUEPALE, INK3: REDTINT, '#6F6430': KHAKIPALE, OXBLOOD: PAPER, INK: PAPER, RED: CREAM}
    s = [re.sub(r'(<text[^>]*?fill=")(#[0-9A-Fa-f]{6})', lambda m: m.group(1) + TXT.get(m.group(2), m.group(2)), x) if i < N_GROUND else x for i, x in enumerate(s)]

FONT_CSS = ''.join("@font-face{font-family:Plex;src:url('file://%s') format('truetype');font-weight:%d}" % (os.path.join(FONTS, f), w)
                   for f, w in (('IBMPlexSans-Regular.ttf', 400), ('IBMPlexSans-Medium.ttf', 500), ('IBMPlexSans-SemiBold.ttf', 600), ('IBMPlexSans-SemiBold.ttf', 700)))
svg = '<svg width="%d" height="%d" viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg" style="font-family:Plex,sans-serif">%s</svg>' % (W, H, W, H, ''.join(s))
NAME = 'bs_board_dark' if DARK else 'bs_board'
open(os.path.join(OUT, NAME + '.html'), 'w', encoding='utf-8').write(
    '<!doctype html><html><head><meta charset="utf-8"><style>%s*{margin:0;padding:0}body{width:%dpx;height:%dpx;overflow:hidden}</style></head><body>%s</body></html>' % (FONT_CSS, W, H, svg))
print(NAME + '.html')
