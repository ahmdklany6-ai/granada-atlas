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
import json, os, re, sys, html, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flat_people import *
OUT, FONTS = sys.argv[1:3]
os.makedirs(OUT, exist_ok=True)
W, H = 1600, 1300
ALL = bool(os.environ.get('ALLBASE'))                            # ALLBASE=1: the alternative where we take ALL the base land (owner, 22 Dec)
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
def stand_on(c, f, fn, *a, lift=0, **k):              # a figure whose feet sit on a ribbon's centre line, turned with the line
    p, t = c.at(f)                                      # (owner, 22 Dec: "people walking on each line, true to the line")
    r = ang(t); r = r - 180 if r > 90 else r + 180 if r < -90 else r
    return '<g transform="translate(%.1f %.1f) rotate(%.1f)">%s</g>' % (p[0], p[1], r, fn(0, lift, *a, **k))

def _sq_img(env):                                                # an owner's square picture (22 Dec) filling a zoom circle; not in the repo
    if not os.environ.get(env): return None
    import base64
    p = os.environ[env]; mime = 'jpeg' if p.lower().endswith(('.jpg', '.jpeg')) else 'png'
    return 'data:image/%s;base64,%s' % (mime, base64.b64encode(open(p, 'rb').read()).decode())
LT = CREAM if DARK else RED                                    # what is red on the light version
s = ['<rect width="%d" height="%d" fill="%s"/>' % (W, H, BG)]

# =========================================================== the diagram (top, 0–830)
# Owner's drawing on the board in Map Studio (21 Dec 2026, 6 notes): thin lines with arrows, placed where they drew them —
# two metro lines, the hill between the metro and the base (a line, trees seen from the side), the park line, the shopping
# front as a straight line, the base with its runway in the bottom-right corner. Points traced from their strokes.
TOPH = 830
def smooth(*P, k=.18):                                           # a smooth curve through the traced points (Catmull–Rom)
    P = [np.array(q, float) for q in P]; segs = []
    for i in range(len(P) - 1):
        p0, p1 = P[max(i - 1, 0)], P[i]; p2, p3 = P[i + 1], P[min(i + 2, len(P) - 1)]
        segs.append((p1, p1 + (p2 - p0) * k, p2 - (p3 - p1) * k, p2))
    return Curve(*segs)
METRO1 = smooth((515, 800), (528, 745), (575, 690), (790, 620), (982, 555), (1090, 470), (1190, 330), (1321, 262), (1445, 229), (1500, 196))
METRO2 = smooth((520, 92), (591, 111), (796, 188), (1123, 198), (1208, 180), (1372, 188), (1500, 232), (1560, 280))
HILL = smooth((815, 790), (1000, 762), (1122, 717), (1210, 580), (1260, 536), (1572, 344))
SPINE = smooth((1185, 790), (1320, 700), (1460, 648), (1590, 612))   # ALL: the old runway becomes a green spine
PARK = smooth((72, 266), (186, 308), (259, 352), (481, 547), (775, 641), (992, 780), (1080, 812), (1150, 815))
FRONT = smooth((196, 660), (480, 442), (866, 100))
RIVER = Curve(((-40, 300), (150, 300), (250, 430), (300, 560)), ((300, 560), (345, 680), (440, 790), (600, 860)))
WALK = Curve(((-30, 800), (180, 810), (380, 700), (520, 620)), ((520, 620), (650, 550), (860, 590), (960, 520)),
             ((960, 520), (1050, 455), (1030, 330), (1110, 230)), ((1110, 230), (1180, 140), (1250, 80), (1300, -20)))
ARRIVE = [Curve(((x, 44), (x - 4, 74), (x - 8, 100), (x - 14, y))) for x, y in ((905, 128), (1010, 112), (1115, 128))]
S = METRO1.at(METRO1.nearest((1000, 540)))[0]                  # the stop: where the walking path meets the metro
NB = np.array([1010.0, 215.0])                                  # the quiet neighbourhood
BASE = np.array([1450.0, 585.0]); BRX, BRY = 143, 101           # the air base, as the owner drew it
LW = 9                                                          # one line weight for every principle
def ends(c, col, s=30, a=True, b=True):                        # arrowheads on both ends of a line
    out = ''
    if b: p, u = c.at(1); out += head_arrow(p + u * 4, ang(u), col, s)
    if a: p, u = c.at(0); out += head_arrow(p - u * 4, ang(-u), col, s)
    return out
R10, R5 = 200, 108

# walking circles and the quiet neighbourhood (under everything)
s.append('<circle cx="%.1f" cy="%.1f" r="%d" fill="%s" fill-opacity=".10" stroke="%s" stroke-width="2.4" stroke-dasharray="9 8"/>' % (*S, R10, BLUEDEEP, BLUEDEEP))
s.append('<circle cx="%.1f" cy="%.1f" r="%d" fill="%s" fill-opacity=".14" stroke="%s" stroke-width="2.4" stroke-dasharray="9 8"/>' % (*S, R5, BLUEDEEP, BLUEDEEP))
s.append('<circle cx="%.1f" cy="%.1f" r="150" fill="%s" fill-opacity=".45" stroke="%s" stroke-width="2.4" stroke-dasharray="3 7"/>' % (*NB, PAPER, OXBLOOD))
s.append(T(NB[0] - 30, NB[1] + 50, 'QUIET', 16, OXBLOOD, 'middle', 700, 2.5) + T(NB[0] - 30, NB[1] + 70, 'NEIGHBOURHOOD', 16, OXBLOOD, 'middle', 700, 2.5))
for a, k in zip(np.linspace(120, 200, 4), ('homes', 'play', 'garden', 'community')):
    q = NB + 150 * np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]); s.append(icon(*q, k, 16, OXBLOOD))
RING = (('shops', 200), ('cafe', 300), ('health', 132), ('school', 110), ('market', 64), ('stop', 232))
LAB = {'shops': 'shops', 'cafe': 'café', 'health': 'health', 'school': 'school', 'market': 'market', 'stop': 'bus'}
_LINES = np.vstack([c.pts for c in (PARK, WALK, METRO1, METRO2, SPINE if ALL else HILL, FRONT)] + [PARK.off(36)] + ([] if ALL else [HILL.off(24)]))
def _clear(a, r=R10):                                           # how far a ring point (icon + its label) is from every line
    u = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))])
    return min(min(np.min(np.linalg.norm(_LINES - (S + rr * u), axis=1)), np.linalg.norm(NB - (S + rr * u)) - 150) for rr in (r - 18, r, r + 18, r + 36))
_ring = dict(RING); PLACE = {}
_busy = [S + R10 * np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]) for k, a in RING if k not in ('health', 'school', 'market')]
_busy += [(SPINE if ALL else HILL).at(f)[0] - (0, h) for f in np.linspace(.3, .92, 6) for h in (20, 45, 70)]   # the trees standing on the hill / spine
_busy += [S + (40, 25), S + (120, 25), S + (80, 25), S + (0, 85), S + (-130, -120), S]           # METRO STOP · 5 MIN WALK · 10 MIN WALK labels, the stop
def _free(p):                                                    # clearance of an icon (and its label below) from lines, labels, other icons
    q = [p, p + (0, 22), p + (-22, 30), p + (22, 30)]
    return min(min(np.min(np.linalg.norm(_LINES - x, axis=1)) for x in q), np.linalg.norm(NB - p) - 170,
               min(np.linalg.norm(b - p) for b in _busy) - 46)
for k in ('health', 'school', 'market'):                        # moved off the lines to where they can be seen (owner, 22 Dec)
    a = _ring[k]; home = S + R10 * np.array([math.cos(math.radians(a)), math.sin(math.radians(a))])
    if _free(home) > 22: PLACE[k] = home; _busy.append(home); continue
    cand = [S + (x, y) for x in range(-200, 201, 6) for y in range(-200, 201, 6) if R5 + 24 < math.hypot(x, y) < R10 - 4]
    cand = [p for p in cand if _free(p) > 22]
    PLACE[k] = min(cand, key=lambda p: np.linalg.norm(p - home)); _busy.append(PLACE[k])
RING = tuple((k, _ring[k]) for k, _ in RING)
for k, a in RING:                                               # everyday places, ≤ 10 min
    u = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))])
    if k in PLACE:                                              # inside the circle, label under the icon
        q = PLACE[k]; s.append(icon(*q, k, 17)); s.append(T(q[0], q[1] + 37, LAB[k], 13, BLUEDEEP, 'middle', 700, .5)); continue
    q = S + R10 * u; s.append(icon(*q, k, 17)); q = S + (R10 + 34) * u; s.append(T(q[0], q[1] + 5, LAB[k], 13, BLUEDEEP, 'middle', 700, .5))
s.append(T(S[0] - 130, S[1] - 118, '10 MIN WALK', 14, BLUEDEEP, 'middle', 700, 2.5))
s.append(T(S[0], S[1] + 88, '5 MIN WALK', 14, BLUEDEEP, 'middle', 700, 2.5))

# the river and its park line
s.append(stroke(pd(PARK.off(36, 0, 1)), LIGHTBLUE, 6))              # the river runs with the park (owner, 22 Dec)
s.append(on_path(pd(PARK.off(52, .10, .30)), 'RÍO DÍLAR', LIGHTBLUE, 13, '50%', 4, 2.5))
s.append(stroke(PARK.d, KHAKI, LW) + ends(PARK, KHAKI))
for k, f in enumerate(np.linspace(.04, .96, 16)):               # trees along the park line, seen from the side
    p, _ = PARK.at(f)
    if np.linalg.norm(p - S) < R10 + 24: continue               # keep the walking circle clear
    s.append(tree(p[0], p[1] - LW / 2 + 1, .5 + .08 * (k % 2), ('round', 'tall', 'round', 'cone')[k % 4], k))
s.append(on_path(pd(PARK.off(22, .06, .3)), 'PARK · ALONG THE RIVER', KHAKIPALE if DARK else OLIVE, 16, '50%', 6, 3))

# the hill: a line between the metro and the base, trees standing on it, HILL written above it
if ALL:                                                         # no hill, no fence: the runway becomes a green spine through the new neighbourhood
    s.append(stroke(SPINE.d, GREEN, LW + 4) + ends(SPINE, GREEN, 32))
    for k, f in enumerate(np.linspace(.12, .9, 6)):
        p, _ = SPINE.at(f); s.append(tree(p[0], p[1] - LW / 2 - 1, .8 + .15 * (k % 2), ('round', 'tall')[k % 2], k))
    s.append(on_path(pd(SPINE.off(24, .0, .8)), 'GREEN SPINE · ON THE OLD RUNWAY', KHAKIPALE if DARK else OLIVE, 13, '50%', 5, 2))
    FENCE_LAB = ''
else:
    s.append(stroke(HILL.d, OLIVE if not DARK else '#3E3415', LW + 2) + ends(HILL, OLIVE if not DARK else '#3E3415', 32))
    for k, f in enumerate(np.linspace(.3, .92, 6)):
        p, _ = HILL.at(f); s.append(tree(p[0], p[1] - LW / 2, 1.0 + .15 * (k % 2), ('round', 'tall')[k % 2], k))
    FEN = HILL.off(24, .02, .98)                                     # the base fence: a thin line along the hill, on the base side (owner, 22 Dec)
    FCL = CREAM if DARK else INK
    s.append(stroke(pd(FEN), FCL, 2.2) + ''.join('<circle cx="%.1f" cy="%.1f" r="3" fill="%s"/>' % (*q, FCL) for q in FEN[::28]))
    FENCE_LAB = on_path(pd(HILL.off(38, .14, .26)), 'FENCE', FCL, 11, '50%', 4, 3)   # drawn after the base
    s.append(on_path(pd(HILL.off(-74, .5, .98)), 'HILL', KHAKIPALE if DARK else OLIVE, 20, '50%', 0, 6))

# ALL: the base land becomes a new neighbourhood; its old buildings are kept and reused (owner, 22 Dec)
if ALL:
    NB2 = np.array([1392.0, 468.0])
    s.append('<circle cx="%.1f" cy="%.1f" r="108" fill="%s" fill-opacity=".45" stroke="%s" stroke-width="2.4" stroke-dasharray="3 7"/>' % (*NB2, PAPER, OXBLOOD))
    s.append(T(NB2[0] + 10, NB2[1] - 6, 'NEW', 16, OXBLOOD, 'middle', 700, 2.5) + T(NB2[0] + 10, NB2[1] + 14, 'NEIGHBOURHOOD', 16, OXBLOOD, 'middle', 700, 2.5) +
             T(NB2[0] + 10, NB2[1] + 34, 'on the base land', 12, OXBLOOD, 'middle', 600, .3))
    for a, k in zip(np.linspace(150, 240, 4), ('homes', 'play', 'garden', 'community')):
        q = NB2 + 108 * np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]); s.append(icon(*q, k, 16, OXBLOOD))
    KEPT_SRC = _sq_img('KEPT_IMG')                               # the owner's historic-building picture (22 Dec), not in the repo
    KC, KR = np.array([1505.0, 768.0]), 56
    s.append('<path d="M%.1f,%.1f L%.1f,%.1f" stroke="%s" stroke-width="2" stroke-dasharray="2 5" stroke-linecap="round"/>' % (*(KC + (0, -KR)), *SPINE.at(.74)[0], LT))
    s.append('<circle cx="%.1f" cy="%.1f" r="7" fill="%s" stroke="%s" stroke-width="3"/>' % (*SPINE.at(.74)[0], PAPER, OXBLOOD))
    if KEPT_SRC:
        s.append('<clipPath id="keptclip"><circle cx="%.1f" cy="%.1f" r="%d"/></clipPath>' % (*KC, KR))
        s.append('<circle cx="%.1f" cy="%.1f" r="%d" fill="%s"/>' % (*KC, KR + 5, PAPER))
        s.append('<image href="%s" x="%.1f" y="%.1f" width="%d" height="%d" preserveAspectRatio="xMidYMid slice" clip-path="url(#keptclip)"/>' % (KEPT_SRC, KC[0] - KR, KC[1] - KR, 2 * KR, 2 * KR))
    else:
        s.append('<circle cx="%.1f" cy="%.1f" r="%d" fill="%s"/>' % (*KC, KR, CREAM))
    s.append('<circle cx="%.1f" cy="%.1f" r="%d" fill="none" stroke="%s" stroke-width="3.5"/>' % (*KC, KR, OXBLOOD if not DARK else CREAM))
    s.append(on_path('M%.1f,%.1f A%.1f,%.1f 0 0 0 %.1f,%.1f' % (KC[0] - KR - 13, KC[1], KR + 13, KR + 13, KC[0] + KR + 13, KC[1]), 'KEPT & REUSED', LT, 12, '50%', 4, 2.2))
else:
    # the air base and its runway, a plane coming in to land
    BASE_SRC = _sq_img('BASE_IMG')                                 # the owner's air-base picture (22 Dec), not in the repo
    if BASE_SRC:                                                    # the picture fills the base ellipse; the name sits under it
        BR = 108; BC = BASE + (26, 14)                              # a circle, like the other zooms (owner, 22 Dec)
        s.append('<clipPath id="baseclip"><circle cx="%.1f" cy="%.1f" r="%d"/></clipPath>' % (*BC, BR))
        s.append('<circle cx="%.1f" cy="%.1f" r="%d" fill="%s"/>' % (*BC, BR + 5, PAPER))
        s.append('<image href="%s" x="%.1f" y="%.1f" width="%d" height="%d" preserveAspectRatio="xMidYMid slice" clip-path="url(#baseclip)"/>' % (BASE_SRC, BC[0] - BR, BC[1] - BR, 2 * BR, 2 * BR))
        s.append('<circle cx="%.1f" cy="%.1f" r="%d" fill="none" stroke="%s" stroke-width="3.5"/>' % (*BC, BR, LT))
        s.append(on_path('M%.1f,%.1f A%.1f,%.1f 0 0 0 %.1f,%.1f' % (BC[0] - BR - 16, BC[1], BR + 16, BR + 16, BC[0] + BR + 16, BC[1]), 'AIR BASE · STAYS', LT, 15, '50%', 5, 3))
    else:
        s.append('<ellipse cx="%.1f" cy="%.1f" rx="%d" ry="%d" fill="%s" stroke="%s" stroke-width="2.4" stroke-dasharray="6 6"/>' % (*BASE, BRX, BRY, OXBLOOD if DARK else KHAKIPALE, LT))
        s.append('<g transform="rotate(-12 %.1f %.1f)"><rect x="%.1f" y="%.1f" width="220" height="26" fill="%s"/>' % (*BASE, BASE[0] - 110, BASE[1] - 4, '#8A8478') +
                 '<path d="M%.1f,%.1f h204" stroke="%s" stroke-width="2.4" stroke-dasharray="12 9"/></g>' % (BASE[0] - 102, BASE[1] + 9, PAPER))
        s.append('<path d="M%.1f,%.1f L%.1f,%.1f" stroke="%s" stroke-width="2" stroke-dasharray="2 7" stroke-linecap="round"/>' % (BASE[0] + 150, BASE[1] - 110, BASE[0] + 10, BASE[1] - 2, LT))
        s.append('<g transform="translate(%.1f %.1f) rotate(-20)">%s</g>' % (BASE[0] + 62, BASE[1] - 36, plane(0, 0, .62, True, PAPER, BLUEDEEP, False)))
        s.append(T(BASE[0] - 30, BASE[1] + 64, 'AIR BASE', 16, LT, 'middle', 700, 3) + T(BASE[0] - 30, BASE[1] + 82, 'stays · runway', 13, LT, 'middle', 600, .3))
    for q, a in (((1330, 470), -128), ((1236, 676), -150)):        # noise from the base, stopped by the hill
        s.append('<g transform="rotate(%.1f %.1f %.1f)">' % (a, *q) + ''.join('<path d="M%.1f,%.1f a%.1f,%.1f 0 0 1 0,%.1f" fill="none" stroke="%s" stroke-width="3.5" stroke-linecap="round" opacity="%.2f"/>' % (
            q[0] + r * .2, q[1] - r, r * .7, r, 2 * r, LT, 1 - i * .25) for i, r in enumerate((10, 20, 30))) + '</g>')
    s.append(T(1530, 430, 'NOISE FROM', 13, LT, 'middle', 700, 2.5) + T(1530, 447, 'THE AIR BASE', 13, LT, 'middle', 700, 2.5) + T(1530, 464, 'stopped by the hill', 12, LT, 'middle', 600, .3))

s.append(FENCE_LAB)
# two metro lines, the tram drawn on line 1, the stop where the walking path crosses
for c, lab, off in ((METRO1, 'METRO · LINE 1', (.02, .3)), (METRO2, 'METRO · LINE 2', (.0, .3))):
    s.append(stroke(c.d, BLUEDEEP, LW) + stroke(c.d, PAPER, 2, 1, 'butt', '2 10') + ends(c, BLUEDEEP, 30))
    s.append(on_path(pd(c.off(-20, *off)), lab, BLUEPALE if DARK else BLUEDEEP, 15, '50%', 0, 3))
f = METRO1.nearest((1330, 258)); p, u = METRO1.at(f)
s.append('<g transform="translate(%.1f %.1f) rotate(%.1f)">%s</g>' % (*p, ang(u), tram(-66, LW / 2, .52)))
f = METRO2.nearest((1290, 182)); p, u = METRO2.at(f)
s.append('<g transform="translate(%.1f %.1f) rotate(%.1f)">%s</g>' % (*p, ang(u), tram(-66, LW / 2, .52)))
s.append('<circle cx="%.1f" cy="%.1f" r="16" fill="%s" stroke="%s" stroke-width="7"/>' % (*S, PAPER, BLUEDEEP))
s.append(T(S[0] + 26, S[1] + 34, 'METRO STOP', 14, BLUEPALE if DARK else BLUEDEEP, 'start', 700, 2))

# the shopping front: a straight line, arrows both ways
s.append(stroke(FRONT.d, LT, LW) + ends(FRONT, LT, 30))
s.append(on_path(pd(FRONT.off(22, .3, .9)), 'SHOPPING FRONT · SHOPS ONLY', LT, 16, '50%', 6, 3))
def big_shop(w, h):                                             # one large shop, its front on the shopping front (owner's sketch, 22 Dec)
    a = h * .14; out = ['<rect x="0" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (-h, w, h, CREAM),
                        '<rect x="0" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (-h, w, h * .16, OXBLOOD),
                        '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (w * .06, -h * .58, w * .62, h * .58, LIGHTBLUE),
                        '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (w * .74, -h * .58, w * .2, h * .58, INK3)]
    for k in range(9):
        out.append('<path d="M%.1f,%.1f h%.1f l-2,%.1f h-%.1f Z" fill="%s"/>' % (k * w / 9, -h * .7, w / 9, a, w / 9 - 3, RED if k % 2 == 0 else PAPER))
    out.append('<text x="%.1f" y="%.1f" font-size="%.1f" fill="%s" text-anchor="middle" font-weight="700" letter-spacing="3">SHOPS</text>' % (w / 2, -h * .87, h * .1, PAPER))
    return ''.join(out)
SA, SD = np.array([496.0, 421.0]), np.array([660.0, 281.0])     # the owner's blue rectangle: its front side on the line
s.append('<g transform="translate(%.1f %.1f) rotate(%.1f)">%s</g>' % (*SA, ang(SD - SA), big_shop(np.linalg.norm(SD - SA), 167)))
for c in ARRIVE:                                                 # Churriana's streets carried into the quarter
    s.append(stroke(c.d, PAPER, 6, 1, 'butt', '12 8'))
    p, u = c.at(1); s.append(head_arrow(p, ang(u), PAPER, 20))
s.append(T(1010, 28, "CHURRIANA'S STREETS CARRY ON", 13, OXBLOOD, 'middle', 700, 1.5))

# the walking & cycling path
s.append(stroke(WALK.d, CHART, 12) + stroke(WALK.d, PAPER, 2.2, 1, 'round', '2 9'))
p, u = WALK.at(1); s.append(head_arrow(p, ang(u), CHART, 32))
p, u = WALK.at(0); s.append(head_arrow(p + u * 6, ang(-u), CHART, 32))
s.append(on_path(pd(WALK.off(-22, .02, .3)), 'WALK & CYCLE', '#6F6430', 15, '50%', 0, 2.5))

# people, standing exactly on the lines
F = []
F.append(stand_on(WALK, .03, cyclist, .5, False, RED, CHART, BLUEDEEP, 0, 2, 'long'))
F.append(stand_on(WALK, .22, person, .5, False, 'walk', BLUEDEEP, KHAKI, 2, 0, 'short', bag=CHART))
F.append(stand_on(WALK, .34, stroller, .5, False, KHAKI, top=RED, bottom=INK, skin=1, hair=2, hs='long'))
F.append(stand_on(WALK, .74, cyclist, .5, False, BLUEDEEP, RED, INK, 2, 1, 'cap', backpack=OLIVE))
F.append(stand_on(FRONT, .32, person, .48, False, 'walk', CHART, INK, 1, 1, 'long', bag=OXBLOOD, lift=-LW / 2))
F.append(stand_on(FRONT, .735, person, .48, True, 'walk', BLUEDEEP, KHAKI, 3, 0, 'short', cup=True, lift=-LW / 2))
F.append(person(S[0] - 40, S[1] - 8, .5, False, 'stand', RED, INK, 2, 1, 'long', phone=True) + child(S[0] - 24, S[1] - 6, .5, False, top=CHART, bottom=BLUEDEEP, skin=2))
F.append(stand_on(SPINE, .35, person, .48, False, 'run', RED, INK, 0, 0, lift=-LW / 2 - 2) if ALL else stand_on(HILL, .44, person, .48, False, 'run', RED, INK, 0, 0, lift=-LW / 2))
F.append(stand_on(PARK, .52, person, .5, False, 'walk', CHART, OLIVE, 3, 4, 'long', lift=-LW / 2))
F.append(stand_on(PARK, .535, dog, .5, lift=-LW / 2))
F.append(stand_on(PARK, .2, cyclist, .45, False, OLIVE, PAPER, INK, 1, 3, 'long', lift=-LW / 2))
s.append(''.join(F))

# zoom circles (now in the section band: the bottom-right corner is the base)
def zoom(cx, cy, r, inner, label, col, anchor=None):
    cid = 'c%d' % next(PID)
    return ('<clipPath id="%s"><circle cx="%s" cy="%s" r="%s"/></clipPath>' % (cid, cx, cy, r) + '<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (cx, cy, r + 5, PAPER) +
            '<g clip-path="url(#%s)">%s</g>' % (cid, inner) + '<circle cx="%s" cy="%s" r="%s" fill="none" stroke="%s" stroke-width="3.5"/>' % (cx, cy, r, col) +
            on_path('M%.1f,%.1f A%.1f,%.1f 0 0 0 %.1f,%.1f' % (cx - r - 13, cy, r + 13, r + 13, cx + r + 13, cy), label, col, 12, '50%', 4, 2.2))
TRAM_B64 = None
if os.environ.get('TRAM_IMG'):                                  # the owner's own tram-stop picture (22 Dec), cut out; not in the repo
    import base64
    TRAM_B64 = base64.b64encode(open(os.environ['TRAM_IMG'], 'rb').read()).decode()
def z_stop(cx, cy):
    if TRAM_B64:
        return ('<rect x="%d" y="%d" width="200" height="200" fill="%s"/>' % (cx - 100, cy - 100, PAPER) +
                '<image href="data:image/png;base64,%s" x="%d" y="%d" width="190" height="77"/>' % (TRAM_B64, cx - 112, cy - 40))
    g = cy + 34
    return ('<rect x="%d" y="%d" width="200" height="200" fill="%s"/>' % (cx - 100, cy - 100, BLUEPALE) + '<rect x="%d" y="%d" width="200" height="80" fill="%s"/>' % (cx - 100, g, '#B9B2A6') +
            tram(cx - 90, g, .5) + '<rect x="%d" y="%d" width="80" height="6" fill="%s"/>' % (cx - 5, g - 1, INK3) +
            person(cx + 20, g, .55, True, 'stand', RED, INK, 1, 2, 'long', phone=True) + person(cx + 42, g, .55, False, 'stand', CHART, BLUEDEEP, 3, 0) + child(cx + 56, g, .55, top=BLUEDEEP, bottom=INK, skin=3))
SHOPS_SRC, PARK_SRC = _sq_img('SHOPS_IMG'), _sq_img('PARK_IMG')
def _circle_img(src, cx, cy): return '<image href="%s" x="%d" y="%d" width="106" height="106"/>' % (src, cx - 53, cy - 53)
def z_shops(cx, cy):
    if SHOPS_SRC: return _circle_img(SHOPS_SRC, cx, cy)
    g = cy + 40
    return ('<rect x="%d" y="%d" width="200" height="200" fill="%s"/>' % (cx - 100, cy - 100, PAPER) + awning_shop(cx - 95, g, 62, 72, CREAM, RED) + awning_shop(cx - 31, g, 62, 72, KHAKIPALE, OLIVE) +
            awning_shop(cx + 33, g, 62, 72, CREAM, BLUEDEEP) + '<rect x="%d" y="%d" width="200" height="60" fill="%s"/>' % (cx - 100, g, '#D8D2C4') +
            person(cx - 50, g + 14, .55, False, 'walk', BLUEDEEP, INK, 0, 1, 'long', bag=RED) + stroller(cx - 10, g + 16, .5, False, INK3, top=CHART, bottom=INK, skin=2, hs='bun', hair=3) +
            person(cx + 60, g + 12, .55, True, 'stand', OXBLOOD, KHAKI, 4, 0, cup=True))
def z_park(cx, cy):
    if PARK_SRC: return _circle_img(PARK_SRC, cx, cy)
    g = cy + 34
    return ('<rect x="%d" y="%d" width="200" height="200" fill="%s"/>' % (cx - 100, cy - 100, KHAKIPALE) + '<rect x="%d" y="%d" width="200" height="80" fill="%s"/>' % (cx - 100, g, GREEN2) +
            stroke('M%d,%d C%d,%d %d,%d %d,%d' % (cx - 100, g + 40, cx - 40, g + 30, cx + 20, g + 56, cx + 100, g + 44), LIGHTBLUE, 14) +
            tree(cx - 70, g, .7, 'round', 0) + tree(cx + 70, g, .75, 'tall', 1) + tree(cx + 40, g - 2, .55, 'cone', 2) +
            bench(cx - 22, g, .55) + person(cx - 26, g, .55, False, 'sit', RED, BLUEDEEP, 2, 0) + cyclist(cx + 10, g + 20, .48, False, BLUEDEEP, CHART, INK, 0, 2, 'long') +
            person(cx - 62, g + 22, .5, False, 'walk', OXBLOOD, INK, 3, 1) + dog(cx - 38, g + 22, .45))
# zoom circles, each over the principle it shows (owner, 22 Dec: raise them onto the programme)
def leader(a, b, col): return '<path d="M%.1f,%.1f L%.1f,%.1f" stroke="%s" stroke-width="2" stroke-dasharray="2 5" stroke-linecap="round"/>' % (*a, *b, col)
ZP, ZS, ZF = (120, 440), (680, 395), (236, 515)
s.append(leader(ZP, PARK.at(.2)[0], LT) + leader(ZS, S, LT) + leader(ZF, FRONT.at(.42)[0], LT))
s.append(zoom(*ZP, 50, z_park(*ZP), 'PARK LIFE', OLIVE))
s.append(zoom(*ZS, 50, z_stop(*ZS), 'THE STOP', BLUEDEEP))
s.append(zoom(*ZF, 50, z_shops(*ZF), 'SHOPS ON THE FRONT', RED))
# title
s.append(T(64, 70, 'NEW ALTERNATIVE · THE BASE GOES, WE TAKE ALL THE LAND' if ALL else 'NEW ALTERNATIVE · THE BASE STAYS, WE TAKE HALF THE LAND', 14, OXBLOOD, 'start', 700, 2.4))
s.append(T(60, 140, 'PLANNING', 64, OXBLOOD, 'start', 700, -1) + T(60, 204, 'PRINCIPLES', 64, OXBLOOD, 'start', 700, -1))

# =========================================================== the section (bottom, 860–1300)
Y0, G = 860, 1215                                                 # band top, ground line
s.append('<rect x="0" y="%d" width="%d" height="%d" fill="%s"/>' % (Y0, W, H - Y0, OXBLOOD if DARK else PAPER))
s.append(T(60, Y0 + 40, 'SECTION · FROM THE RIVER ACROSS THE BASE LAND' if ALL else 'SECTION · FROM THE RIVER TO THE AIR BASE', 15, OXBLOOD, 'start', 700, 2.4))
s.append('<rect x="0" y="%d" width="%d" height="%d" fill="%s"/>' % (G, W, H - G, '#C9BFA9'))
_sec0 = len(s)                                                  # our drawn section starts here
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
if TRAM_B64:
    _b = TRAM_B64
    s.append('<image href="data:image/png;base64,%s" x="866" y="%d" width="232" height="%d" preserveAspectRatio="xMidYMax meet"/>' % (_b, G - 96, 96))
else:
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
SEC_B64 = None
if os.environ.get('SECTION_IMG'):                               # the owner's own section pictures (22 Dec), cut out; not in the repo
    import base64
    SEC_B64 = base64.b64encode(open(os.environ['SECTION_IMG'], 'rb').read()).decode()
    del s[_sec0:]
    _sj = json.load(open(os.path.splitext(os.environ['SECTION_IMG'])[0] + '.json'))   # written by section_strip.py
    SEC_X, _sh = _sj['centres'], _sj['height']
    s.append('<image href="data:image/png;base64,%s" x="0" y="%.1f" width="1600" height="%.1f"/>' % (SEC_B64, G - _sh + 2, _sh))
if not ALL:                                                     # no base, no noise
    s.append('<path d="M1375,%d C1330,%d 1250,%d 1160,%d" fill="none" stroke="%s" stroke-width="3" stroke-dasharray="2 8" stroke-linecap="round"/>' % (G - 110, G - 190, G - 230, G - 225, RED))
    s.append(head_arrow((1160, G - 225), 182, LT, 20))
    s.append(T(1172, G - 246, 'noise passes over the homes', 13, LT, 'start', 700, .3))
# labels under the ground
N_GROUND = len(s)
LABS = ((160, 'RIVER PARK', 'Río Dílar', OLIVE), (520, 'HOMES', 'quiet side · heights not set', INK), (785, 'STREET', 'trees · bikes', INK3),
        (985, 'METRO STOP', 'line 1', BLUEDEEP), (1220, 'GREEN HILL', 'height to be set', OLIVE), (1362, 'FENCE', '', INK), (1500, 'AIR BASE', 'stays', OXBLOOD))
if SEC_B64:                                                     # under each of the owner's pictures
    LABS = tuple(zip(SEC_X, ('RIVER PARK', 'HOMES', 'STREET', 'METRO STOP', 'METRO', 'GREEN HILL', 'FENCE', 'AIR BASE'),
                     ('Río Dílar', 'quiet side', 'trees · bikes', 'line 1', 'line 1', '', 'base edge', 'stays'),
                     (OLIVE, BURG, INK3, BLUEDEEP, BLUEDEEP, OLIVE, INK, RED)))
    if ALL:
        LABS = tuple(zip(SEC_X, ('RIVER PARK', 'HOMES', 'STREET', 'METRO STOP', 'METRO', 'NEW HOMES', 'KEPT BUILDING', 'GREEN SPINE'),
                         ('Río Dílar', 'quiet side', 'trees · bikes', 'line 1', 'line 1', 'on the base land', 'museum · municipal', 'on the old runway'),
                         (OLIVE, BURG, INK3, BLUEDEEP, BLUEDEEP, BURG, OXBLOOD, OLIVE)))
    s.append('<rect x="0" y="%d" width="%d" height="%d" fill="%s"/>' % (G, W, H - G, PAPER))          # a clean, light label band
    s.append('<path d="M20,%d H1580" stroke="%s" stroke-width="2"/>' % (G, INK))                     # one shared ground line
    for a, b in zip(SEC_X, SEC_X[1:]):                                                               # thin dividers between columns
        s.append('<path d="M%.1f,%d V%d" stroke="%s" stroke-width="1" stroke-dasharray="3 4"/>' % ((a + b) / 2, G + 12, G + 66, INK3))
for x, lab, sub, col in LABS:
    if SEC_B64:
        s.append('<rect x="%.1f" y="%d" width="28" height="4" fill="%s"/>' % (x - 14, G + 12, col))
        s.append(T(x, G + 38, lab, 17, INK, 'middle', 700, 1.6))
        if sub: s.append(T(x, G + 58, sub, 13, INK3, 'middle', 500, .2))
        continue
    s.append(T(x, G + 34, lab, 14, col, 'middle', 700, 2.2))
    if sub: s.append(T(x, G + 52, sub, 12, INK3, 'middle', 400, .3))
# no credit / disclaimer lines on the board (owner, 22 Dec: no filler text)

if DARK:                                                        # texts on the dark reds: light versions of the same hues
    TXT = {OLIVE: KHAKIPALE, BLUEDEEP: BLUEPALE, INK3: REDTINT, '#6F6430': KHAKIPALE, OXBLOOD: PAPER, INK: PAPER, RED: CREAM}
    s = [re.sub(r'(<text[^>]*?fill=")(#[0-9A-Fa-f]{6})', lambda m: m.group(1) + TXT.get(m.group(2), m.group(2)), x) if i < N_GROUND else x for i, x in enumerate(s)]

FONT_CSS = ''.join("@font-face{font-family:Plex;src:url('file://%s') format('truetype');font-weight:%d}" % (os.path.join(FONTS, f), w)
                   for f, w in (('IBMPlexSans-Regular.ttf', 400), ('IBMPlexSans-Medium.ttf', 500), ('IBMPlexSans-SemiBold.ttf', 600), ('IBMPlexSans-SemiBold.ttf', 700)))
svg = '<svg width="%d" height="%d" viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg" style="font-family:Plex,sans-serif">%s</svg>' % (W, H, W, H, ''.join(s))
NAME = ('bs_board_dark' if DARK else 'bs_board') + ('_all' if ALL else '')
open(os.path.join(OUT, NAME + '.html'), 'w', encoding='utf-8').write(
    '<!doctype html><html><head><meta charset="utf-8"><style>%s*{margin:0;padding:0}body{width:%dpx;height:%dpx;overflow:hidden}</style></head><body>%s</body></html>' % (FONT_CSS, W, H, svg))
print(NAME + '.html')
