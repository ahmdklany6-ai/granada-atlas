"""Exercise 2.2 · new alternative "the base stays" — ALL basic planning principles in ONE schematic diagram, laid over
each other as crossing ribbons (owner, 21 Dec 2026: "do it like this and put them on top of each other", pointing at a
Sasaki connectivity diagram). Inspiration only: our own composition, our principles, the atlas palette; no copied
identity, no clip-art. Not to scale — a diagram of ideas; the real lines are in principles_base_stays.py (bs_1_map).

Layers (bottom to top): the air base and its noise · the river park along the Dílar · the green hill · the metro along
the base edge with its stations and five-minute walks · the commercial front on Churriana's edge · the walking and
cycling path that ties them together · small circles that zoom into each move.

usage: python3 tools/ex22_pages/principles_overlay.py <out dir> <font dir with IBMPlexSans-*.ttf>
render: node tools/ex22_pages/group_icons_render.js <out dir> bs_overlay
Not part of the site or of the tests."""
import os, sys, html, math
import numpy as np
OUT, FONTS = sys.argv[1:3]
os.makedirs(OUT, exist_ok=True)

# palette (js/palette.js)
RED, CREAM, LIGHTBLUE, CHART, KHAKI, OLIVE, OXBLOOD, BURG, INK = '#992B2A', '#E5E3DA', '#A9C0CB', '#BFB065', '#A49250', '#53461C', '#5A1D22', '#74362D', '#29100C'
PAPER, INK3, REDTINT, BLUEDEEP, BLUEPALE, KHAKIPALE = '#F6F5F0', '#6F625B', '#E6CBC3', '#4F6E80', '#C9D8DF', '#D6CDA6'
GREEN = '#7E8B4A'                                              # tree green (olive mixed with chartreuse), drawing only
W, H = 1600, 1000
e = html.escape

# ---------------------------------------------------------------- geometry: piecewise cubic curves
class Curve:
    def __init__(s, *segs):                                     # segs: (p0, c1, c2, p1), consecutive
        s.segs = [tuple(np.array(q, float) for q in g) for g in segs]
        pts = []
        for p0, c1, c2, p1 in s.segs:
            t = np.linspace(0, 1, 120)[:, None]
            pts.append((1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * c1 + 3 * (1 - t) * t ** 2 * c2 + t ** 3 * p1)
        s.pts = np.vstack(pts)
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s.pts, axis=0), axis=1))]; s.L = d[-1]; s.cum = d
    @property
    def d(s):
        p0 = s.segs[0][0]; out = 'M%.1f,%.1f' % tuple(p0)
        for _, c1, c2, p1 in s.segs: out += ' C%.1f,%.1f %.1f,%.1f %.1f,%.1f' % (*c1, *c2, *p1)
        return out
    def at(s, f):                                               # point and unit direction at fraction f of the length
        l = np.clip(f, 0, 1) * s.L; i = min(np.searchsorted(s.cum, l), len(s.pts) - 1); i = max(i, 1)
        dv = s.pts[i] - s.pts[i - 1]; return s.pts[i], dv / (np.linalg.norm(dv) or 1)
    def offset(s, o):                                           # a polyline parallel to the curve, o px to the right
        dv = np.gradient(s.pts, axis=0); dv /= np.linalg.norm(dv, axis=1)[:, None]
        n = np.c_[-dv[:, 1], dv[:, 0]]; return s.pts + n * o
def poly_d(p): return 'M' + ' L'.join('%.1f,%.1f' % tuple(q) for q in p[::3])
def ang(v): return math.degrees(math.atan2(v[1], v[0]))

# ---------------------------------------------------------------- drawing helpers
def T(x, y, s, size=16, fill=INK, anchor='start', weight=700, ls=1.5, rot=None):
    tr = ' transform="rotate(%.1f %.1f %.1f)"' % (rot, x, y) if rot is not None else ''
    return '<text x="%.1f" y="%.1f" font-size="%s" fill="%s" text-anchor="%s" font-weight="%s" letter-spacing="%s"%s>%s</text>' % (
        x, y, size, fill, anchor, weight, ls, tr, e(s))
PID = iter(range(10 ** 6))
def on_path(d, s, col, size=19, offset='50%', dy=7, ls=3, weight=700):
    i = 'p%d' % next(PID)
    return ('<path id="%s" d="%s" fill="none"/><text font-size="%s" font-weight="%s" fill="%s" letter-spacing="%s" dy="%s">'
            '<textPath href="#%s" startOffset="%s" text-anchor="middle">%s</textPath></text>') % (i, d, size, weight, col, ls, dy, i, offset, e(s))
def stroke(d, col, w, op=1, cap='round', dash=None, extra=''):
    return '<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="%s" stroke-linejoin="round" opacity="%s"%s %s/>' % (
        d, col, w, cap, op, ' stroke-dasharray="%s"' % dash if dash else '', extra)
def rail(d, col, w=34):
    return (stroke(d, col, w) + stroke(d, '#FFFFFF', w * .6, 1, 'butt', '3 %.0f' % (w * .45)) + stroke(d, col, w * .18, 1, 'butt'))
def head(p, a, col, s=46):
    a = math.radians(a); u = np.array([math.cos(a), math.sin(a)]); n = np.array([-u[1], u[0]]); p = np.array(p, float)
    q = [p + u * s * .55, p - u * s * .45 + n * s * .6, p - u * s * .45 - n * s * .6]
    return '<path d="M%s Z" fill="%s"/>' % (' L'.join('%.1f,%.1f' % tuple(x) for x in q), col)
def circle(x, y, r, fill='none', stroke_='none', sw=0, extra=''):
    return '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" stroke="%s" stroke-width="%s" %s/>' % (x, y, r, fill, stroke_, sw, extra)
def tree(x, y, r=12, col=GREEN):                                # a tree seen from above (plan)
    return circle(x, y, r, col) + circle(x - r * .32, y - r * .32, r * .38, '#FFFFFF', 'none', 0, 'opacity=".22"')
def waves(x, y, col, n=4, step=16, r0=16, op=1, rot=0):       # arcs opening towards -x, rotated by rot
    s = ['<g transform="rotate(%s %.1f %.1f)">' % (rot, x, y)]
    for k in range(n):
        r = r0 + k * step
        s.append('<path d="M%.1f,%.1f A%.1f,%.1f 0 0 0 %.1f,%.1f" fill="none" stroke="%s" stroke-width="4.5" stroke-linecap="round" opacity="%.2f"/>' % (
            x + k * 2, y - r, r * .75, r, x + k * 2, y + r, col, op * (1 - k * .2)))
    return ''.join(s) + '</g>'
# flat illustrated figures, drawn here (not traced from anyone's library). Skin and hair tones are for the drawing only.
SKIN = ['#E4BB9E', '#C48D6C', '#8F5D44', '#F1D2BA', '#A8714F']
HAIR = [INK, BURG, OXBLOOD, '#3B2A20', OLIVE]
def ptree(x, y, s=1.0, k=0):                                    # a tree in elevation: trunk and a round crown
    c1, c2, c3 = [(GREEN, CHART, OLIVE), (OLIVE, GREEN, CHART), (GREEN, KHAKI, OLIVE)][k % 3]
    return ('<g transform="translate(%.1f %.1f) scale(%s)"><rect x="-2.6" y="-26" width="5.2" height="26" rx="2" fill="%s"/>'
            '<path d="M0,-14 L-8,-22 M0,-18 L7,-25" stroke="%s" stroke-width="2.4" stroke-linecap="round"/>'
            '<circle cx="0" cy="-40" r="17" fill="%s"/><circle cx="-11" cy="-31" r="11" fill="%s"/><circle cx="11" cy="-33" r="12" fill="%s"/>'
            '<circle cx="5" cy="-46" r="8" fill="%s" opacity=".55"/></g>') % (x, y, s, BURG, BURG, c1, c3, c1, c2)
def walker(x, y, shirt=RED, pants=INK, skin=0, hair=0, s=1.0, flip=False, pose='walk', bag=None):
    lf, rf = ((-10, 0), (10, 0)) if pose == 'walk' else ((-4, 0), (4, 0)) if pose == 'stand' else ((-14, -2), (13, -6))
    la, ra = ((-12, -31), (12, -33)) if pose != 'stand' else ((-10, -30), (10, -30))
    sk, hr = SKIN[skin % 5], HAIR[hair % 5]
    g = ['<g transform="translate(%.1f %.1f) scale(%s,%s)">' % (x, y, -s if flip else s, s)]
    g.append('<path d="M-2,-30 L%d,%d M2,-30 L%d,%d" stroke="%s" stroke-width="7.5" stroke-linecap="round" fill="none"/>' % (*lf, *rf, pants))
    g.append('<ellipse cx="%d" cy="%d" rx="5.5" ry="3" fill="%s"/><ellipse cx="%d" cy="%d" rx="5.5" ry="3" fill="%s"/>' % (lf[0] + 2, lf[1] + 1, INK, rf[0] + 2, rf[1] + 1, INK))
    g.append('<path d="M-6,-48 L%d,%d M6,-48 L%d,%d" stroke="%s" stroke-width="5" stroke-linecap="round" fill="none"/>' % (*la, *ra, sk))
    g.append('<path d="M-9,-31 L-8,-49 Q0,-54 8,-49 L9,-31 Z" fill="%s"/>' % shirt)
    g.append('<path d="M-7,-49 L-10,-40 M7,-49 L10,-40" stroke="%s" stroke-width="6" stroke-linecap="round"/>' % shirt)
    if bag: g.append('<rect x="8" y="-36" width="9" height="11" rx="2" fill="%s"/>' % bag)
    g.append('<rect x="-2.5" y="-56" width="5" height="6" fill="%s"/><circle cx="0" cy="-61" r="7.5" fill="%s"/>' % (sk, sk))
    g.append('<path d="M-7.8,-61 A7.8,7.8 0 0 1 7.8,-62 Q4,-66 0,-65 Q-3,-62 -7.8,-61 Z" fill="%s"/>' % hr)
    return ''.join(g) + '</g>'
def child(x, y, shirt=CHART, skin=0, hair=0, s=1.0, flip=False):
    return walker(x, y, shirt, BLUEDEEP, skin, hair, s * .62, flip, 'walk')
def rider(x, y, frame=BLUEDEEP, shirt=CHART, pants=INK, skin=0, hair=0, s=1.0, flip=False):
    sk, hr = SKIN[skin % 5], HAIR[hair % 5]
    return ('<g transform="translate(%.1f %.1f) scale(%s,%s)">' % (x, y, -s if flip else s, s) +
            '<circle cx="-21" cy="-13" r="13" fill="none" stroke="%s" stroke-width="3.2"/><circle cx="21" cy="-13" r="13" fill="none" stroke="%s" stroke-width="3.2"/>' % (INK, INK) +
            '<path d="M-21,-13 L-4,-14 L-9,-33 L13,-33 L21,-13 M-4,-14 L13,-33 M13,-33 L16,-41 L22,-41 M-12,-35 L-5,-35" fill="none" stroke="%s" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>' % frame +
            '<path d="M-8,-36 L4,-29 L0,-17 M-8,-36 L-3,-22 L-6,-14" fill="none" stroke="%s" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>' % pants +
            '<path d="M-10,-36 L-1,-58 Q5,-61 9,-56 L1,-35 Z" fill="%s"/>' % shirt +
            '<path d="M5,-55 L18,-42" stroke="%s" stroke-width="5" stroke-linecap="round"/>' % sk +
            '<rect x="3" y="-66" width="5" height="7" fill="%s" transform="rotate(25 5 -62)"/><circle cx="8" cy="-69" r="7.2" fill="%s"/>' % (sk, sk) +
            '<path d="M0.8,-69 A7.4,7.4 0 0 1 15,-70 Q11,-75 6,-75 Q2,-73 0.8,-69 Z" fill="%s"/></g>' % hr)
def plane(x, y, s=1.0, col=INK3):
    return ('<g transform="translate(%s %s) scale(%s)" fill="%s"><path d="M-46,0 Q-40,-6 30,-5 Q46,-3 50,0 Q46,3 30,5 Q-40,6 -46,0 Z"/>'
            '<path d="M-2,-4 L-14,-40 L-4,-40 L16,-4 Z M-2,4 L-14,40 L-4,40 L16,4 Z M-40,-3 L-48,-18 L-42,-18 L-30,-3 Z M-40,3 L-48,18 L-42,18 L-30,3 Z"/></g>') % (x, y, s, col)
def on_curve(c, f, lift=0):                                     # a point on a curve, lifted a little so a figure stands on it
    p, u = c.at(f); return p[0], p[1] + lift

# ---------------------------------------------------------------- the composition
DARK = bool(os.environ.get('DARK'))                             # DARK=1: our dark red as the background
BG = RED if DARK else REDTINT
LT = CREAM if DARK else RED                                    # what is red on the light version
s = ['<rect width="%d" height="%d" fill="%s"/>' % (W, H, BG)]

# the air base: the right-hand side, below Armilla
s.append(plane(1490, 470, 1.25, OXBLOOD))
s.append(T(1530, 975, 'AIR BASE · STAYS', 16, OXBLOOD, 'end', 700, 3))
for y in (560, 700, 840):
    s.append(waves(1318, y, LT, 4, 15, 16, 1))
s.append(T(1395, 640, 'NOISE', 15, LT, 'middle', 700, 3, rot=-90))

# 1 · the river park along the Dílar, from the top-left down to the south tip
PARK = Curve(((-40, 360), (230, 330), (360, 560), (520, 690)), ((520, 690), (680, 820), (900, 860), (1160, 990)))
s.append(stroke(PARK.d, KHAKI, 150, .9 if DARK else .55))
s.append(stroke(PARK.d, LIGHTBLUE, 18))
for k, f in enumerate(np.linspace(.03, .97, 26)):
    p, u = PARK.at(f); n = np.array([-u[1], u[0]]); side = 1 if k % 2 else -1
    if f < .2: continue
    q = p + n * side * (40 + (k * 13) % 26) + np.array([0, 22]); s.append(ptree(*q, .8 + (k % 3) * .12, k))
p, u = PARK.at(.0); s.append(head(p + u * -10, ang(-u), KHAKI, 70))
s.append(on_path(PARK.d, 'RIVER PARK · RÍO DÍLAR', OLIVE, 20, '17%', -52))
s.append(T(40, 460, 'CONTINUES', 15, OLIVE, 'start', 700, 3) + T(40, 480, 'along the river', 15, OLIVE, 'start', 400, .4))

# 2 · the green hill, between the base and the train
HILL = Curve(((1260, 1030), (1230, 880), (1215, 700), (1225, 560)), ((1225, 560), (1240, 430), (1330, 330), (1470, 290)))
s.append(stroke(HILL.d, OLIVE, 58))
for f in np.linspace(.05, .95, 17):
    p, u = HILL.at(f); n = np.array([-u[1], u[0]])
    s.append(ptree(*(p + n * ((f * 97) % 1 - .5) * 26 + np.array([0, 16])), .62 + (int(f * 50) % 3) * .08, int(f * 40)))
s.append(on_path(HILL.d, 'GREEN HILL AGAINST NOISE', OLIVE, 18, '33%', 48))
s.append(stroke('M1255,1000 C1220,990 1180,985 1150,990', OLIVE, 20, .9))        # hill and park meet at the south tip

# 3 · the metro along the base edge, with stations and five-minute walks
TRAIN = Curve(((1150, 1040), (1140, 880), (1125, 700), (1135, 560)), ((1135, 560), (1150, 380), (1300, 240), (1560, 170)))
S1, _ = TRAIN.at(.47); S2, _ = TRAIN.at(.24)
for p in (S1, S2):
    s.append(circle(*p, 165, BLUEPALE if DARK else BLUEDEEP, BLUEPALE if DARK else BLUEDEEP, 2.2, 'fill-opacity=".09" stroke-dasharray="8 7"'))
s.append(rail(TRAIN.d, BLUEDEEP, 34))
p, u = TRAIN.at(1); s.append(head(p, ang(u), BLUEDEEP, 64))
s.append(T(1545, 140, 'TO ARMILLA · GRANADA', 16, BLUEDEEP, 'end', 700, 2.5))
s.append(on_path(TRAIN.d, 'METRO L1 · BY THE BASE', BLUEDEEP, 18, '78%', -30))
s.append(stroke('M1150,1040 C1150,1010 1060,1000 1000,1000', BLUEDEEP, 6, 1, 'round', '3 12'))
for p in (S1, S2): s.append(circle(*p, 21, '#FFFFFF', BLUEDEEP, 9))
s.append(T(S2[0] - 175, S2[1] + 5, '5 min walk', 15, BLUEDEEP, 'end', 700, .6))
# everyday places on the station's five-minute circle
for a, lab in zip(np.linspace(172, 238, 4), ('shops', 'café', 'health', 'school')):
    q = S1 + 165 * np.array([math.cos(math.radians(a)), math.sin(math.radians(a))])
    s.append(circle(*q, 13, '#FFFFFF', BLUEDEEP, 3) + circle(*q, 5, BLUEDEEP))
    s.append(T(q[0] - 22, q[1] + 5, lab, 14, BLUEDEEP, 'end', 700, .4))

# 4 · the commercial front on Churriana's edge, leading to the station
FRONT = Curve(((560, 330), (760, 270), (930, 250), (1040, 330)), ((1040, 330), (1100, 370), (1120, 450), S1 + np.array([-8, -20])))
for x0 in (640, 800, 960):                                          # Churriana's streets carried across the front
    s.append(stroke('M%d,330 L%d,470' % (x0 - 19, x0 - 40), '#FFFFFF', 10, .95, 'butt', '16 9'))
    s.append(head((x0 - 40, 480), 96, '#FFFFFF', 28))
s.append(stroke(FRONT.d, LT, 40))
for f in np.linspace(.05, .55, 13):                                  # shop units: white cuts across the band
    p, u = FRONT.at(f); n = np.array([-u[1], u[0]])
    s.append(stroke('M%.1f,%.1f L%.1f,%.1f' % (*(p - n * 22), *(p + n * 22)), BG, 4, 1, 'butt'))
p, u = FRONT.at(1); s.append(head(p - u * 6, ang(u), LT, 40))
s.append(on_path(FRONT.d, 'SHOPPING FRONT · SHOPS · CAFÉS', LT, 17, '64%', -30))
s.append(T(760, 515, 'streets carry on', 14, INK3, 'middle', 700, .4))

s.append(T(740, 650, 'HOMES · QUIET SIDE', 17, INK, 'middle', 700, 3))

# the walking & cycling path that ties everything together
WALK = Curve(((-30, 700), (160, 720), (300, 600), (420, 560)), ((420, 560), (560, 510), (640, 400), (700, 320)),
             ((700, 320), (760, 240), (800, 160), (860, 60)))
s.append(stroke(WALK.d, CHART, 16) + stroke(WALK.d, '#FFFFFF', 2.5, 1, 'round', '2 9'))
p, u = WALK.at(1); s.append(head(p, ang(u), CHART, 44))
p, u = WALK.at(0); s.append(head(p + u * 8, ang(-u), CHART, 44))
LOOP = Curve(((420, 560), (620, 640), (860, 600), (1000, 470)), ((1000, 470), (1100, 380), (1180, 470), (1215, 600)))
s.append(stroke(LOOP.d, CHART, 12) + stroke(LOOP.d, '#FFFFFF', 2.5, 1, 'round', '2 9'))
s.append(stroke(HILL.d, CHART, 6, 1, 'round', '1 11', 'transform="translate(0 0)"'))
s.append(on_path(WALK.d, 'WALK & CYCLE', '#6F6430', 15, '18%', -16))
s.append(T(880, 52, 'to Churriana', 14, '#6F6430', 'start', 700, .4))
s.append(T(1185, 600, 'path on the hill', 13, '#6F6430', 'end', 700, .3, rot=-84))
P = []
x, y = on_curve(WALK, .10, 4); P.append(rider(x, y, BLUEDEEP, CHART, INK, 1, 0, .9))
x, y = on_curve(WALK, .26, 4); P.append(walker(x, y, BLUEDEEP, OLIVE, 2, 0, .9))
x, y = on_curve(WALK, .40, 4); P.append(walker(x, y, LT, INK, 0, 1, .95) + child(x + 20, y + 2, CHART, 3, 2))
x, y = on_curve(WALK, .55, 4); P.append(walker(x, y, CHART, BLUEDEEP, 4, 0, .9, True))
x, y = on_curve(WALK, .86, 4); P.append(rider(x, y, LT, LIGHTBLUE, OLIVE, 3, 3, .85, True))
x, y = on_curve(LOOP, .18, 4); P.append(walker(x, y, OXBLOOD, KHAKI, 1, 2, .9) + walker(x + 22, y + 3, LIGHTBLUE, INK, 3, 4, .88))
x, y = on_curve(LOOP, .45, 4); P.append(rider(x, y, OLIVE, LT, INK, 2, 0, .85))
x, y = on_curve(LOOP, .8, 4); P.append(walker(x, y, BLUEDEEP, INK, 0, 3, .85, pose='run'))
x, y = on_curve(FRONT, .30, -6); P.append(walker(x, y, CHART, INK, 1, 1, .85, bag=OXBLOOD) + walker(x + 26, y + 2, BLUEDEEP, OLIVE, 4, 0, .85, True))
x, y = on_curve(FRONT, .13, -6); P.append(walker(x, y, LIGHTBLUE, INK, 3, 2, .85, pose='stand'))
x, y = S1[0] - 62, S1[1] + 40; P.append(walker(x, y, LT, BLUEDEEP, 2, 1, .9, pose='stand') + child(x - 22, y + 1, LIGHTBLUE, 0, 0, 1, True))
x, y = on_curve(HILL, .62, 6); P.append(walker(x + 8, y, LT, INK, 4, 2, .7, pose='run'))
x, y = on_curve(PARK, .35, 30); P.append(walker(x, y, OXBLOOD, INK, 0, 0, .85, True) + rider(x - 60, y + 22, BLUEDEEP, CHART, INK, 2, 1, .8))
x, y = on_curve(PARK, .70, 24); P.append(walker(x, y, CHART, OLIVE, 3, 4, .85) + child(x + 20, y + 1, LT, 1, 1))
s.append(''.join(P))

# zoom circles: one small drawing per move
def zoom(cx, cy, r, inner, label, col, la=0):
    cid = 'c%d' % next(PID)
    return ('<clipPath id="%s"><circle cx="%s" cy="%s" r="%s"/></clipPath>' % (cid, cx, cy, r) +
            circle(cx, cy, r + 5, '#FFFFFF') + '<g clip-path="url(#%s)">%s</g>' % (cid, inner) + circle(cx, cy, r, 'none', col, 4) +
            on_path('M%.1f,%.1f A%.1f,%.1f 0 0 0 %.1f,%.1f' % (cx - r - 16, cy, r + 16, r + 16, cx + r + 16, cy), label, col, 14, '50%', 5, 2.5))
def z_hill(cx, cy):
    g = cy + 30
    return ('<rect x="%d" y="%d" width="200" height="200" fill="%s"/>' % (cx - 100, cy - 100, BLUEPALE) +
            '<rect x="%d" y="%d" width="200" height="60" fill="#C4B987"/>' % (cx - 100, g) +
            '<rect x="%d" y="%d" width="18" height="44" fill="#FFFFFF" stroke="%s" stroke-width="2"/>' % (cx - 78, g - 44, INK3) +
            '<rect x="%d" y="%d" width="40" height="16" rx="3" fill="%s"/>' % (cx - 46, g - 18, BLUEDEEP) +
            '<path d="M%d,%d Q%d,%d %d,%d Z" fill="%s"/>' % (cx + 2, g, cx + 26, g - 62, cx + 50, g, OLIVE) + ptree(cx + 18, g - 36, .35) + ptree(cx + 32, g - 40, .38, 1) +
            waves(cx + 78, g - 22, RED, 3, 9, 9, 1))
def z_shops(cx, cy):
    out = '<rect x="%d" y="%d" width="200" height="200" fill="%s"/>' % (cx - 100, cy - 100, PAPER)
    for i in range(4):
        x = cx - 70 + i * 36
        out += '<rect x="%d" y="%d" width="30" height="38" fill="%s"/><path d="M%d,%d h30 l-3,9 h-24 Z" fill="%s"/><rect x="%d" y="%d" width="11" height="16" fill="#FFFFFF"/>' % (
            x, cy - 14, RED, x, cy - 14, OXBLOOD, x + 4, cy + 8)
    return out + '<rect x="%d" y="%d" width="200" height="8" fill="#FFFFFF"/>' % (cx - 100, cy + 24) + walker(cx - 34, cy + 66, BLUEDEEP, INK, 1, 0, .62, bag=CHART) + walker(cx + 22, cy + 68, CHART, OLIVE, 3, 2, .62, True)
def z_river(cx, cy):
    out = '<rect x="%d" y="%d" width="200" height="200" fill="%s"/>' % (cx - 100, cy - 100, KHAKIPALE)
    out += stroke('M%d,%d C%d,%d %d,%d %d,%d' % (cx - 100, cy + 30, cx - 30, cy + 10, cx + 20, cy + 50, cx + 100, cy + 30), LIGHTBLUE, 16)
    out += stroke('M%d,%d L%d,%d' % (cx - 100, cy - 2, cx + 100, cy - 8), CHART, 7)
    for i, x in enumerate((-72, -42, -8, 30, 64)): out += ptree(cx + x, cy - 4 + (i % 2) * 3, .62, i)
    return out + rider(cx - 12, cy - 2, RED, LIGHTBLUE, INK, 1, 0, .55) + walker(cx + 44, cy - 2, BLUEDEEP, INK, 3, 1, .55, True)
s.append(zoom(200, 880, 78, z_river(200, 880), 'ALONG THE RIVER', OLIVE))
s.append(zoom(1030, 140, 0, '', '', RED) if False else '')
s.append(zoom(430, 900, 64, z_shops(430, 900), 'ON THE EDGE', LT))
s.append(zoom(1460, 560 - 210, 0, '', '', OLIVE) if False else '')
s.append(zoom(1000, 860, 0, '', '', OLIVE) if False else '')
s.append(zoom(1460, 745, 70, z_hill(1460, 745), 'HILL · SECTION', OLIVE))

# title
s.append(T(64, 76, 'NEW ALTERNATIVE · THE BASE STAYS, WE TAKE HALF THE LAND', 14, OXBLOOD, 'start', 700, 2.4))
s.append(T(60, 148, 'FOUR MOVES,', 62, OXBLOOD, 'start', 700, -1) + T(60, 210, 'ONE PLACE', 62, OXBLOOD, 'start', 700, -1))
s.append(T(64, 248, 'Planning principles — schematic, not to scale; the hill\'s height is not set.', 15, OXBLOOD, 'start', 400, .3))

FONT_CSS = ''.join("@font-face{font-family:Plex;src:url('file://%s') format('truetype');font-weight:%d}" % (os.path.join(FONTS, f), w)
                   for f, w in (('IBMPlexSans-Regular.ttf', 400), ('IBMPlexSans-Medium.ttf', 500), ('IBMPlexSans-SemiBold.ttf', 600), ('IBMPlexSans-SemiBold.ttf', 700)))
if DARK:                                                        # texts on the dark red: light versions of the same hues
    TXT = {OLIVE: KHAKIPALE, BLUEDEEP: BLUEPALE, INK3: REDTINT, '#6F6430': KHAKIPALE, OXBLOOD: PAPER, INK: PAPER}
    import re
    s = [re.sub(r'(<text[^>]*?fill=")(#[0-9A-Fa-f]{6})', lambda m: m.group(1) + TXT.get(m.group(2), m.group(2)), x) for x in s]
svg = '<svg width="%d" height="%d" viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg" style="font-family:Plex,sans-serif">%s</svg>' % (W, H, W, H, ''.join(s))
open(os.path.join(OUT, 'bs_overlay_dark.html' if DARK else 'bs_overlay.html'), 'w', encoding='utf-8').write(
    '<!doctype html><html><head><meta charset="utf-8"><style>%s*{margin:0;padding:0}body{width:%dpx;height:%dpx;overflow:hidden}</style></head><body>%s</body></html>' % (FONT_CSS, W, H, svg))
print('bs_overlay_dark.html' if DARK else 'bs_overlay.html')
