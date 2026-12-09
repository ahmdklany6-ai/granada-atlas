"""Exercise 2.2 · the planning principles of each alternative as line symbols (owner, 9 Dec 2026: symbols like a reference image,
"in our colours and in English", then "show the PLANNING PRINCIPLES (עקרונות התכנון) of each group with these symbols").

One sheet per alternative (municipalities · residents · farmers · investors): six principles, each a line drawing, a title and one
line on how it shows in the plan; the first is the group's main demand. The principles are read from the alternative's idea and
programme (`ALTS` in alt_landuse.py: `sub`, `idea`, `programme`) and the masterplans' design moves (mp_newnet.py); nothing else is
added, and what the programme marks "to be checked" stays marked. Colours: the project palette (js/palette.js); each drawing takes
the colour its use has on the land-use maps and in the nested squares (paths for people in the pedestrian blue, water in the water
blue), outlines in the palette's dark brown. Our own simple line art (the owner's reference image only set the style); schematic.

Usage: python3 tools/ex22_pages/group_icons.py <out dir> <font dir with IBMPlexSans-{Regular,Medium,SemiBold}.ttf>
Writes icons_<n>_<group>.html; render them with tools/ex22_pages/group_icons_render.js. Not part of the site or tests."""
import os, sys, math, itertools

OUT, FONTS = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
# js/palette.js (BASE and its derived tints)
INK, INK3, RED, CREAM, PAPER, STONE = '#29100C', '#6F625B', '#992B2A', '#E5E3DA', '#F6F5F0', '#D3CFC2'
LIGHTBLUE, BLUEPALE, BLUEMID, BLUEDEEP = '#A9C0CB', '#C9D8DF', '#7F9DAE', '#4F6E80'
KHAKI, KHAKIPALE, OLIVEMID, OLIVE, CHART = '#A49250', '#D6CDA6', '#7E7B43', '#53461C', '#BFB065'
OXBLOOD, BURG, REDTINT, BLUSH = '#5A1D22', '#74362D', '#E6CBC3', '#EBD9D3'
# class → (key colour as on the land-use maps and squares, tint for secondary parts, line colour for details drawn on the key colour)
CLS = {'housing': (LIGHTBLUE, BLUEPALE, INK), 'mixed': (RED, REDTINT, PAPER), 'civic': (BLUEDEEP, BLUEPALE, PAPER),
       'square': (OXBLOOD, REDTINT, PAPER), 'work': (BURG, BLUSH, PAPER), 'park': (KHAKI, KHAKIPALE, INK), 'agri': (CHART, KHAKIPALE, INK),
       'walk': (BLUEDEEP, BLUEPALE, PAPER), 'water': (BLUEDEEP, BLUEPALE, PAPER)}
W = 3                                                            # stroke width in icon units (viewBox 240 x 180)
_ids = itertools.count(1)


def L(*pts, c=INK, w=W, dash=None):
    d = ' '.join(('M' if i == 0 else 'L') + '%.1f %.1f' % p for i, p in enumerate(pts))
    return '<path d="%s" stroke="%s" stroke-width="%s" fill="none"%s/>' % (d, c, w, ' stroke-dasharray="%s"' % dash if dash else '')
def P(d, c=INK, w=W, f='none'): return '<path d="%s" stroke="%s" stroke-width="%s" fill="%s"/>' % (d, c, w, f)
def poly(pts, c=INK, w=W, f='none'): return P('M' + ' L'.join('%.1f %.1f' % p for p in pts) + ' Z', c, w, f)
def R(x, y, w, h, c=INK, sw=W, f='none', rx=0): return '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%s" stroke="%s" stroke-width="%s" fill="%s"/>' % (x, y, w, h, rx, c, sw, f)
def C(x, y, r, c=INK, sw=W, f='none', dash=None):
    return '<circle cx="%.1f" cy="%.1f" r="%.1f" stroke="%s" stroke-width="%s" fill="%s"%s/>' % (x, y, r, c, sw, f, ' stroke-dasharray="%s"' % dash if dash else '')
def T(x, y, s, size, c=INK, weight=600): return '<text x="%.1f" y="%.1f" font-family="Plex" font-size="%s" font-weight="%s" fill="%s" text-anchor="middle">%s</text>' % (x, y, size, weight, c, s)


def ground(x0, x1, y=160): return L((x0, y), (x1, y))
def tree(x, y=160, s=1.0, f='none'):
    r = 16 * s; cy = y - 30 * s - r
    crown = 'M%.1f %.1f a%.1f %.1f 0 0 1 %.1f %.1f a%.1f %.1f 0 0 1 %.1f %.1f a%.1f %.1f 0 0 1 %.1f %.1f a%.1f %.1f 0 0 1 %.1f %.1f z' % (
        x - r, cy + r * .7, r * .6, r * .6, r * .2, -r * 1.25, r * .75, r * .75, r * 1.3, -r * .35, r * .7, r * .7, r * .5, r * 1.6, r * .5, r * .5, -r * 2.0, 0)
    return P(crown, OLIVEMID, W, f) + L((x, y), (x, cy + r * .7), c=OLIVE) + L((x, y - 22 * s), (x - 7 * s, y - 30 * s), c=OLIVE) + L((x, y - 26 * s), (x + 6 * s, y - 33 * s), c=OLIVE)
def bush(x, y=160, s=1.0, f='none'): return P('M%.1f %.1f a%.1f %.1f 0 0 1 %.1f 0 a%.1f %.1f 0 0 1 %.1f 0 z' % (x - 12 * s, y, 7 * s, 7 * s, 12 * s, 6 * s, 6 * s, 12 * s), OLIVEMID, W, f)
def person(x, y=160, s=1.0, walk=True):
    h = 46 * s; hy = y - h; out = C(x, hy - 6 * s, 5.5 * s, f=PAPER)
    out += L((x, hy), (x - 2 * s, hy + 22 * s))
    if walk:
        out += L((x - 2 * s, hy + 22 * s), (x - 11 * s, y)) + L((x - 2 * s, hy + 22 * s), (x + 4 * s, hy + 33 * s), (x + 9 * s, y))
        out += L((x - 1 * s, hy + 6 * s), (x - 10 * s, hy + 16 * s)) + L((x - 1 * s, hy + 6 * s), (x + 8 * s, hy + 15 * s))
    else:
        out += L((x - 2 * s, hy + 22 * s), (x - 7 * s, y)) + L((x - 2 * s, hy + 22 * s), (x + 3 * s, y))
        out += L((x - 1 * s, hy + 6 * s), (x - 8 * s, hy + 18 * s)) + L((x - 1 * s, hy + 6 * s), (x + 6 * s, hy + 18 * s))
    return out
def win(x, y, w, h, cols, rows, c, ww=7, wh=9):
    return ''.join(R(x + w * (i + .5) / cols - ww / 2, y + h * (j + .5) / rows - wh / 2, ww, wh, c, 2) for i in range(cols) for j in range(rows))
def block(x, w, h, cols, rows, f, d, y=160): return R(x, y - h, w, h, f=f) + win(x + 4, y - h + 6, w - 8, h - 14, cols, rows, d)
def house(x, w, h, f, d, y=160):
    return poly([(x - 4, y - h), (x + w / 2, y - h - w * .45), (x + w + 4, y - h)], f=f) + R(x, y - h, w, h, f=f) + \
        R(x + w * .55, y - h * .55, w * .25, h * .55, d, 2) + R(x + w * .15, y - h * .7, w * .25, h * .25, d, 2)
def awning(x, y, w, n=5, f=CREAM):
    r = w / n / 2
    d = 'M%.1f %.1f ' % (x, y) + ''.join('a%.1f %.1f 0 0 0 %.1f 0 ' % (r, r, 2 * r) for _ in range(n)) + 'L%.1f %.1f L%.1f %.1f Z' % (x + w, y - 8, x, y - 8)
    return P(d, INK, 2.6, f)
def shop(x, w, h, f, d, upper=0, ucols=3, y=160):
    out = R(x, y - h, w, h, f=f)
    if upper: out += win(x + 4, y - h + 6, w - 8, h * .45 - 10, ucols, upper, d)
    out += awning(x - 3, y - h * (0.5 if upper else 0.6), w + 6, 5)
    return out + R(x + w * .1, y - h * .33, w * .35, h * .2, INK, 2, PAPER) + R(x + w * .6, y - h * .33, w * .25, h * .33, INK, 2, PAPER)
def civic(x, w, h, f, d, y=160):
    out = P('M%.1f %.1f a%.1f %.1f 0 0 1 %.1f 0 z' % (x + w * .2, y - h - 3, w * .3, w * .28, w * .6), f=f)
    out += R(x, y - h, w, h, f=f) + L((x - 6, y - h), (x + w + 6, y - h)) + L((x - 6, y), (x + w + 6, y))
    out += ''.join(L((x + w * (i + .5) / 4, y - h + 6), (x + w * (i + .5) / 4, y - 4), c=d, w=2.6) for i in range(4))
    top = y - h - w * .28 - 3
    return out + L((x + w / 2, top), (x + w / 2, top - 19), w=2) + P('M%.1f %.1f l12 3 l-12 4z' % (x + w / 2, top - 19), RED, 2, RED)
def clinic(x, w, h, f, cc, y=160):
    return R(x, y - h, w, h, f=f) + L((x + w / 2, y - h * .8), (x + w / 2, y - h * .44), c=cc, w=5) + L((x + w / 2 - 9, y - h * .62), (x + w / 2 + 9, y - h * .62), c=cc, w=5) + R(x + w * .38, y - h * .25, w * .24, h * .25, INK, 2, PAPER)
def school(x, w, h, f, d, y=160):
    out = poly([(x - 5, y - h), (x + w / 2, y - h - 26), (x + w + 5, y - h)], f=f) + R(x, y - h, w, h, f=f)
    out += C(x + w / 2, y - h - 8, 6.5, INK, 2, PAPER) + L((x + w / 2, y - h - 12), (x + w / 2, y - h - 8), (x + w / 2 + 3, y - h - 6), w=1.6)
    out += win(x + 4, y - h + 6, w - 8, h * .45, 4, 1, d) + R(x + w * .4, y - h * .38, w * .2, h * .38, INK, 2, PAPER)
    return out + L((x + w / 2, y - h - 26), (x + w / 2, y - h - 46), w=2) + P('M%.1f %.1f l14 4 l-14 5z' % (x + w / 2, y - h - 46), RED, 2, RED)
def bench(x, y=160): return L((x, y - 14), (x + 34, y - 14), c=BURG) + L((x + 2, y - 24), (x + 32, y - 24), c=BURG) + L((x + 4, y - 14), (x + 4, y), c=BURG) + L((x + 30, y - 14), (x + 30, y), c=BURG)
def fountain(x, y=148): return P('M%.1f %.1f q22 -10 44 0 z' % (x - 22, y), INK, W, PAPER) + L((x, y - 4), (x, y - 26)) + P('M%.1f %.1f q-12 -6 -14 6 M%.1f %.1f q12 -6 14 6' % (x, y - 26, x, y - 26), BLUEMID, 2.6)
def plaza(x0, x1, f, y=162): return poly([(x0 + 20, y - 16), (x1 - 20, y - 16), (x1, y), (x0, y)], f=f) + L((x0 + 46, y - 8), (x1 - 46, y - 8), c=PAPER, w=1.6, dash='4 5')
def gear(x, y, r=11, c=BURG):
    out = C(x, y, r, c, 2.6) + C(x, y, r * .45, c, 2.4)
    return out + ''.join(L((x + r * math.cos(k * math.pi / 4), y + r * math.sin(k * math.pi / 4)), (x + (r + 5) * math.cos(k * math.pi / 4), y + (r + 5) * math.sin(k * math.pi / 4)), c=c, w=3.4) for k in range(8))
def key(x, y, c=KHAKI): return C(x, y, 8, c, 2.8) + L((x + 8, y), (x + 32, y), c=c, w=2.8) + L((x + 24, y), (x + 24, y + 7), c=c, w=2.8) + L((x + 30, y), (x + 30, y + 6), c=c, w=2.8)
def sawtooth(x, w, h, f, y=160, n=3):
    s = w / n; pts = [(x, y), (x, y - h)]
    for i in range(n):
        pts += [(x + s * (i + 1), y - h - 14)] + ([(x + s * (i + 1), y - h)] if i < n - 1 else [])
    return poly(pts + [(x + w, y)], f=f)
def roller(x, w, h, f, y=160):
    out = R(x, y - h, w, h, f=f) + R(x + w * .15, y - h * .7, w * .7, h * .7, INK, 2.4, CREAM)
    return out + ''.join(L((x + w * .15, y - h * .7 + h * .7 * i / 5), (x + w * .85, y - h * .7 + h * .7 * i / 5), c=INK3, w=1.4) for i in range(1, 5))
def recycle(x, y, r=13, c=OLIVEMID):
    out = ''
    for k in range(3):
        a0 = k * 2 * math.pi / 3 - math.pi / 2; a1 = a0 + 1.6
        p0 = (x + r * math.cos(a0), y + r * math.sin(a0)); p1 = (x + r * math.cos(a1), y + r * math.sin(a1))
        out += P('M%.1f %.1f A%.1f %.1f 0 0 1 %.1f %.1f' % (p0 + (r, r) + p1), c, 2.8) + P('M%.1f %.1f l%.1f %.1f' % (p1[0], p1[1], -6 * math.cos(a1 - .9), -6 * math.sin(a1 - .9)), c, 2.8)
    return out
def field(x0, x1, f1, f2, y=160, top=112, n=6, base=True):
    out = ''
    for i in range(n):
        a = (x0 + 30 + (x1 - x0 - 60) * i / n, top); b = (x0 + 30 + (x1 - x0 - 60) * (i + 1) / n, top)
        out += poly([a, b, (x0 + (x1 - x0) * (i + 1) / n, y), (x0 + (x1 - x0) * i / n, y)], INK, 1.6, f1 if i % 2 == 0 else f2)
    return out + (L((x0, y), (x1, y)) if base else '')
def sun(x, y, r=10, c=KHAKI):
    return C(x, y, r, c, 2.8) + ''.join(L((x + (r + 5) * math.cos(k * math.pi / 4), y + (r + 5) * math.sin(k * math.pi / 4)), (x + (r + 10) * math.cos(k * math.pi / 4), y + (r + 10) * math.sin(k * math.pi / 4)), c=c, w=2.6) for k in range(8))
def greenhouse(x, w, h, f, ribs, y=160):
    out = P('M%.1f %.1f L%.1f %.1f A%.1f %.1f 0 0 1 %.1f %.1f L%.1f %.1f Z' % (x, y, x, y - h * .5, w / 2, h * .5, x + w, y - h * .5, x + w, y), INK, W, f)
    for i in range(1, 4):
        xx = x + w * i / 4; yy = y - h * .5 - math.sqrt(max(0, (w / 2) ** 2 - (xx - x - w / 2) ** 2)) * (h * .5) / (w / 2)
        out += L((xx, y - 1.5), (xx, yy + 1.5), c=ribs, w=2)
    return out
def seedling(x, y=160): return L((x, y), (x, y - 16), c=OLIVEMID) + P('M%.1f %.1f q-12 -2 -12 -12 q12 0 12 12 M%.1f %.1f q10 -2 12 -10 q-11 -1 -12 10' % (x, y - 12, x, y - 16), OLIVEMID, 2.4, KHAKIPALE)
def crates(x, y=160, f=KHAKI, prod=CHART, n=2):
    return ''.join(''.join(C(x + i * 26 + 6 + j * 6, y - 21, 3.6, INK, 1.6, prod) for j in range(3)) + R(x + i * 26, y - 18, 24, 18, INK, 2.4, f) for i in range(n))
def stall(x, w, cover, y=148):
    out = L((x, y), (x, y - 44)) + L((x + w, y), (x + w, y - 44)) + poly([(x - 6, y - 44), (x + 6, y - 58), (x + w - 6, y - 58), (x + w + 6, y - 44)], f=cover)
    return out + ''.join(C(x + 8 + j * (w - 16) / 3, y - 25, 3.6, INK, 1.6, CHART if j % 2 else KHAKI) for j in range(4)) + R(x + 2, y - 22, w - 4, 10, INK, 2.4, PAPER)
def train(x, w, y=150):
    out = R(x, y - 26, w, 26, INK, W, PAPER, 6) + win(x + 4, y - 22, w - 8, 12, max(3, int(w / 24)), 1, BLUEDEEP, 10, 7)
    return out + L((x - 10, y + 8), (x + w + 10, y + 8), w=2) + ''.join(L((x - 4 + i * 14, y + 4), (x - 4 + i * 14, y + 12), c=KHAKI, w=2) for i in range(int(w / 14) + 2))
def waves(x0, y, n=6, c=BLUEDEEP, rows=2): return ''.join(P('M%.1f %.1f q15 -6 30 0' % (x0, y + k * 9) + ' t30 0' * (n - 1), c, 2.6) for k in range(rows))
def tower(x, w, h, f, a, y=160, cols=3):
    out = R(x, y - h, w, h, f=f) + ''.join(L((x + w * i / cols, y - h + 4), (x + w * i / cols, y - 4), c=a, w=1.8) for i in range(1, cols))
    return out + ''.join(L((x + 3, y - h + j * 16), (x + w - 3, y - h + j * 16), c=a, w=1.8) for j in range(1, int(h / 16)))
def cafe(x, y=160): return poly([(x, y - 48), (x + 46, y - 48), (x + 32, y - 62), (x + 14, y - 62)], RED, 2.6, REDTINT) + L((x + 23, y - 48), (x + 23, y)) + L((x + 8, y - 22), (x + 38, y - 22)) + L((x + 12, y - 22), (x + 10, y), w=2) + L((x + 34, y - 22), (x + 36, y), w=2)
def plane(x, y, s=1.0, rot=0, f=PAPER):
    pts = [(0, -20), (3, -15), (3, -4), (20, 4), (20, 8), (3, 4), (3, 12), (9, 17), (9, 20), (0, 18), (-9, 20), (-9, 17), (-3, 12), (-3, 4), (-20, 8), (-20, 4), (-3, -4), (-3, -15)]
    return '<g transform="rotate(%s %.1f %.1f)">%s</g>' % (rot, x, y, poly([(x + px * s, y + py * s) for px, py in pts], INK, 2.2, f))
def arrow2(p0, p1, c=INK3, w=2.2):
    (x0, y0), (x1, y1) = p0, p1; a = math.atan2(y1 - y0, x1 - x0); h = 8
    head = lambda x, y, b: L((x + h * math.cos(b + 2.6), y + h * math.sin(b + 2.6)), (x, y), (x + h * math.cos(b - 2.6), y + h * math.sin(b - 2.6)), c=c, w=w)
    return L(p0, p1, c=c, w=w) + head(x1, y1, a) + head(x0, y0, a + math.pi)
def hatch(x, y, w, h, c=KHAKI, step=9, f=CREAM):
    i = next(_ids)
    lines = ''.join(L((x + k, y + h), (x + k + h, y), c=c, w=1.6) for k in range(-int(h), int(w), step))
    return '<clipPath id="hc%d"><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f"/></clipPath>' % (i, x, y, w, h) + R(x, y, w, h, INK, 1.6, f) + '<g clip-path="url(#hc%d)">%s</g>' % (i, lines) + R(x, y, w, h, INK, 1.6)
def fence(x0, x1, y=160, gap=None, h=34):
    segs = [(x0, gap[0]), (gap[1], x1)] if gap else [(x0, x1)]; out = ''
    for a, b in segs:
        n = max(1, int((b - a) / 18)); xs = [a + (b - a) * i / n for i in range(n + 1)]
        out += ''.join(L((xx, y), (xx, y - h), c=INK, w=2.4) for xx in xs) + L((a, y - h + 6), (b, y - h + 6), c=INK3, w=1.6) + L((a, y - h + 18), (b, y - h + 18), c=INK3, w=1.6)
    return out
def drop(x, y, s=1.0): return P('M%.1f %.1f q%.1f %.1f 0 %.1f q%.1f %.1f 0 %.1f z' % (x, y - 14 * s, 11 * s, 13 * s, 20 * s, -11 * s, -7 * s, -20 * s), BLUEDEEP, 2.6, BLUEPALE)
def pickets(x0, x1, y=160, h=12, c=OLIVEMID): return ''.join(L((xx, y), (xx, y - h), c=c, w=2) for xx in range(int(x0), int(x1) + 1, 7)) + L((x0, y - h + 4), (x1, y - h + 4), c=c, w=2)


def svg(body): return '<svg viewBox="0 0 240 180" stroke-linecap="round" stroke-linejoin="round" xmlns="http://www.w3.org/2000/svg">%s</svg>' % body


def lane(k, t):                                                  # a street for people between two rows of houses, in perspective
    out = poly([(10, 30), (84, 76), (84, 138), (10, 160)], f=LIGHTBLUE) + poly([(230, 30), (156, 76), (156, 138), (230, 160)], f=LIGHTBLUE)
    out += ''.join(L((x, 48 + (x - 10) * .55 + 6), (x, 118 + (x - 10) * .2 - 6), c=INK, w=2) for x in (30, 52, 70)) + ''.join(L((x, 48 + (230 - x) * .55 + 6), (x, 118 + (230 - x) * .2 - 6), c=INK, w=2) for x in (210, 188, 170))
    out += poly([(10, 160), (84, 138), (156, 138), (230, 160)], INK, 2, PAPER) + L((120, 141), (120, 158), c=k, w=3, dash='5 5')
    return out + tree(120, 136, .55, f=KHAKIPALE) + person(98, 154, .6) + person(146, 157, .7, walk=False)


# (title, how it shows in the plan, colour class, drawing(key colour, tint, detail colour)); the first is the group's main demand
GROUPS = [
 ('1_municipalities', 'Alternative 1 · Municipalities', 'A shared civic centre for the five towns', [
   ('Share what no town can build alone', 'The five municipalities pool land and money for a school, a health centre, culture and sport.', 'civic',
    lambda k, t, d: ''.join(L(p, (120, 110), c=BLUEMID, w=2.4, dash='5 6') for p in [(29, 52), (211, 52), (35, 150), (205, 150), (120, 166)]) +
                    house(16, 26, 20, CREAM, INK, 64) + house(198, 26, 20, CREAM, INK, 64) + house(22, 26, 20, CREAM, INK, 160) + house(192, 26, 20, CREAM, INK, 160) +
                    house(107, 26, 18, CREAM, INK, 178) + civic(90, 60, 40, k, d, 132)),
   ('Public buildings far from the runway', 'The civic centre stands by the river and Las Gabias; offices and the buffer face the base.', 'civic',
    lambda k, t, d: ground(10, 156) + civic(24, 70, 50, k, d) + person(124, s=.75) + hatch(158, 14, 30, 146) + R(194, 14, 34, 146, INK, 2.4, STONE) +
                    L((211, 24), (211, 152), c=PAPER, w=2.4, dash='8 7') + plane(211, 44, .72) + arrow2((106, 88), (150, 88))),
   ('Affordable homes for young families', 'Mainly affordable homes; the protected-housing quota of Andalusian law to be checked.', 'housing',
    lambda k, t, d: ground(10, 230) + block(20, 58, 100, 3, 5, k, d) + block(84, 46, 72, 2, 4, t, INK) + key(140, 58) + person(160, s=.85) + person(182, s=.5) + person(204, s=.85, walk=False)),
   ('Local jobs and municipal services', 'Offices, workshops, a depot, a recycling point and a fire station in the north-east corner.', 'work',
    lambda k, t, d: ground(10, 230) + sawtooth(18, 96, 60, k) + R(36, 122, 24, 38, INK, 2.4, CREAM) + R(76, 122, 24, 38, INK, 2.4, CREAM) + roller(126, 54, 56, k) + gear(208, 84) + recycle(208, 138)),
   ('Link the five towns', 'Foot and cycle links between the towns; Churriana\'s streets continue into the site.', 'walk',
    lambda k, t, d: ground(10, 230) + house(8, 26, 22, CREAM, INK) + house(206, 26, 22, CREAM, INK) + fence(42, 198, gap=(98, 142)) +
                    L((14, 170), (226, 170), c=k, w=3.2, dash='7 6') + person(120, s=.85)),
   ('Green for all five towns', 'A river park, a green link from Churriana to the river and two neighbourhood parks.', 'park',
    lambda k, t, d: ground(10, 230, 150) + tree(40, 150, 1.15, f=k) + tree(98, 150, .8, f=k) + bench(126, 150) + tree(200, 150, 1.0, f=k) + waves(20, 164, 6)),
 ]),
 ('2_residents', 'Alternative 2 · Residents', 'Homes and a central park for the people of the five towns', [
   ('Homes people can afford', 'Rented and cooperative homes of 4–5 floors round shared gardens, near their families.', 'housing',
    lambda k, t, d: ground(10, 230) + block(16, 52, 92, 3, 5, k, d) + tree(100, s=.75, f=KHAKIPALE) + block(124, 52, 92, 3, 5, k, d) + key(184, 54) + person(206, s=.8)),
   ('Everyday services within a short walk', 'School, health centre, community centre and sports round the park.', 'civic',
    lambda k, t, d: C(124, 100, 68, BLUEMID, 2.4, dash='5 6') + ground(10, 230, 150) + school(66, 56, 40, k, d, 150) + clinic(140, 38, 48, k, PAPER, 150) + person(28, 150, .8)),
   ('A big park at the heart', 'A central park on the green link: lawns, a grove, play areas.', 'park',
    lambda k, t, d: ground(10, 230) + tree(40, s=1.25, f=k) + tree(110, s=1.0, f=k) + tree(198, s=1.15, f=k) + bench(140) + person(76, s=.55)),
   ('Streets for people', 'Car-free lanes on Churriana\'s street lines: a block can be crossed on foot about every 150 m.', 'walk',
    lambda k, t, d: lane(k, t)),
   ('Work close to home', 'Small workshops and business units along the buffer.', 'work',
    lambda k, t, d: ground(10, 230) + house(16, 48, 42, LIGHTBLUE, INK) + P('M78 118 q42 -40 84 0', k, 2.6) + P('M156 110 l6 8 l-10 2', k, 2.6) + person(120, s=.75) + roller(166, 60, 62, k)),
   ('A place to meet', 'A neighbourhood square with market days and cafés at the entrance to the park.', 'square',
    lambda k, t, d: plaza(14, 226, k) + bench(24, 146) + person(80, 148, .8) + person(104, 148, .8, walk=False) + cafe(150, 148)),
 ]),
 ('3_farmers', 'Alternative 3 · Farmers', 'The Vega comes back: farmland, food and a farming quarter', [
   ('Give the land back to farming', 'All of the site south of the boulevard becomes irrigated fields and orchards again.', 'agri',
    lambda k, t, d: field(10, 176, k, t) + ground(176, 230) + tree(208, s=.85, f=KHAKIPALE) + sun(52, 40)),
   ('Water from the acequias', 'Fields watered from the irrigation channels round the site (to be checked).', 'water',
    lambda k, t, d: field(10, 230, CHART, KHAKIPALE, 130, 84, 6, False) + L((10, 140), (230, 140)) + L((10, 168), (230, 168)) + waves(16, 152, 7, k) + drop(208, 40)),
   ('From field to market by train', 'Cooperative, packing house, cold store and market hall by the train line.', 'work',
    lambda k, t, d: ground(10, 230) + sawtooth(12, 88, 54, k) + R(32, 126, 30, 34, INK, 2.4, CREAM) + crates(110) + crates(123, 142, n=1) + train(122, 100, 108)),
   ('Learn farming here', 'A farm school with test fields and greenhouses, with a health and a community centre.', 'civic',
    lambda k, t, d: ground(10, 230) + greenhouse(16, 92, 70, t, BLUEDEEP) + school(126, 74, 50, k, d) + seedling(220)),
   ('Live next to the fields', 'Two-floor homes with gardens for farming families, next to Churriana.', 'housing',
    lambda k, t, d: ground(10, 230) + house(18, 52, 42, k, d) + house(94, 46, 36, k, d) + pickets(150, 228) + tree(190, s=.8, f=KHAKIPALE)),
   ('Sell local', 'A weekly farmers\' market on the market square; shops for local produce.', 'square',
    lambda k, t, d: plaza(14, 226, k) + stall(30, 56, CREAM) + stall(104, 56, CREAM) + person(190, 148, .75) + person(210, 148, .6, walk=False)),
 ]),
 ('4_investors', 'Alternative 4 · Investors', 'A new town quarter by the train: flats, offices and shops', [
   ('A dense quarter by the train', 'Courtyard blocks of 6–7 floors with flats for sale and rent near the train.', 'housing',
    lambda k, t, d: ground(10, 230, 136) + block(20, 64, 110, 4, 7, k, d, 136) + block(90, 54, 88, 3, 5, t, INK, 136) + block(150, 56, 100, 3, 6, k, d, 136) + train(26, 188, 166)),
   ('A shopping street facing Churriana', 'Two rows of blocks: shops, cafés and offices below, flats above.', 'mixed',
    lambda k, t, d: P('M80 160 L106 122 M160 160 L134 122', BLUEMID, 2.4) + shop(14, 62, 92, k, d, upper=2) + shop(164, 62, 92, k, d, upper=2) + person(120, 152, .7) + ground(10, 230)),
   ('Offices where the access is', 'A business park of offices, showrooms and light industry by the train line.', 'work',
    lambda k, t, d: ground(10, 230) + tower(18, 38, 116, k, d) + tower(62, 30, 84, t, INK) + sawtooth(100, 58, 44, k) + train(166, 62, 152)),
   ('As much floor area as the rules allow', 'Blocks rise up to the flight height limit (our approximation, to be checked).', 'housing',
    lambda k, t, d: L((10, 56), (176, 56), c=RED, w=2.6, dash='7 6') + plane(206, 52, .75, -90) + ground(10, 230) + block(18, 46, 98, 3, 6, k, d) + block(70, 46, 98, 3, 6, k, d) +
                    block(122, 46, 98, 3, 6, k, d) + arrow2((196, 156), (196, 70))),
   ('Public land as the law requires', 'A school and a health centre on the land the planning law reserves (shares to be checked).', 'civic',
    lambda k, t, d: ground(10, 230) + school(18, 84, 52, k, d) + clinic(120, 48, 58, k, PAPER) + C(204, 96, 22, KHAKI, 2.8, PAPER) + T(204, 107, '§', 32)),
   ('A central plaza', 'A plaza at the head of the shopping street.', 'square',
    lambda k, t, d: tower(20, 34, 100, PAPER, BLUEMID, 144) + tower(186, 34, 86, PAPER, BLUEMID, 144) + plaza(40, 200, k) + fountain(120) + person(72, 148, .7) + person(168, 148, .7, walk=False)),
 ]),
]

CSS = '''@font-face{font-family:Plex;src:url("%(f)s/IBMPlexSans-Regular.ttf");font-weight:400}
@font-face{font-family:Plex;src:url("%(f)s/IBMPlexSans-Medium.ttf");font-weight:500}
@font-face{font-family:Plex;src:url("%(f)s/IBMPlexSans-SemiBold.ttf");font-weight:600}
*{box-sizing:border-box;margin:0}
body{width:1600px;height:1000px;position:relative;background:#fff;font-family:Plex,sans-serif;color:%(ink)s;padding:50px 70px}
h1{font-size:22px;font-weight:600;color:%(red)s;letter-spacing:1px;text-transform:uppercase}
h2{font-size:44px;font-weight:600;margin-top:2px;letter-spacing:.3px}
.sub{font-size:19px;color:%(ink3)s;margin-top:4px}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:20px 40px;margin-top:24px}
.c{position:relative;text-align:center;padding:8px 10px 0}
.c svg{width:330px;height:248px}
.n{position:absolute;top:6px;left:18px;width:34px;height:34px;border-radius:50%%;border:2px solid %(ink)s;font-size:18px;font-weight:600;line-height:30px;text-align:center}
.c.top .n{background:%(red)s;border-color:%(red)s;color:#fff}
.tag{position:absolute;top:12px;right:18px;font-size:13px;font-weight:600;letter-spacing:.8px;color:%(red)s;border:1.5px solid %(red)s;border-radius:14px;padding:2px 12px}
.t{font-size:24px;font-weight:600;margin-top:2px}
.d{font-size:16px;color:%(ink3)s;margin-top:5px;line-height:1.38;padding:0 18px}
.foot{position:absolute;bottom:28px;left:70px;right:70px;font-size:13px;color:%(ink3)s}
'''
for gkey, title, sub, items in GROUPS:
    cells = ''
    for i, (t, d, cls, draw) in enumerate(items):
        k, tint, det = CLS[cls]
        cells += '<div class="c%s"><div class="n">%d</div>%s%s<div class="t">%s</div><div class="d">%s</div></div>' % (
            ' top' if i == 0 else '', i + 1, '<div class="tag">MAIN DEMAND</div>' if i == 0 else '', svg(draw(k, tint, det)), t, d)
    html = '<!doctype html><html lang="en"><head><meta charset="utf-8"><style>%s</style></head><body>' % (
        CSS % {'f': 'file://' + os.path.abspath(FONTS), 'red': RED, 'ink': INK, 'ink3': INK3})
    html += '<h1>%s</h1><h2>Planning principles</h2><div class="sub">%s</div><div class="grid">%s</div>' % (title, sub, cells)
    html += ('<div class="foot">Principles read from the alternative\'s programme and land-use diagram; colours as on the land-use maps. '
             'A planning hypothesis: what is marked "to be checked" is not verified. Schematic drawings, not a design.</div></body></html>')
    open(os.path.join(OUT, 'icons_%s.html' % gkey), 'w', encoding='utf-8').write(html)
    print(gkey, ' · '.join(it[0] for it in items))
