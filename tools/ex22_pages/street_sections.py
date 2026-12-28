"""Unit 03: four streets of alternative 1 in section, at the widths used on the map of skeleton_town.py (28 Dec 2026). Metres; heights are ours: 3.3 m a floor, 4.5 m for the ground floor with an arcade; at most 4 floors.
Usage: python3 street_sections.py <out.html>   (FONT_DIR = folder of the IBM Plex fonts)"""
import os, sys, random
R, INK, CREAM, WALL, TILE, OL, OL2, BRK, WAT, GLS, NAVY, SK = '#992B2A', '#29100C', '#F3E6C8', '#FBF7EE', '#B8674A', '#8E9560', '#6F7F3C', '#C98A6B', '#6E9DB5', '#CFE0E4', '#1B3557', '#E9EFF0'
K = 20; rnd = random.Random(4); o = []                                                                                            # px per metre
class Sec:
    def __init__(s, x0, y0, w, h, title, sub): s.x0, s.g, s.w, s.o = x0, y0 + h, w, []; s.title, s.sub, s.h = title, sub, h
    X = lambda s, x: s.x0 + x * K
    Y = lambda s, y: s.g - y * K
    def r(s, x, y, w, h, c, st='none', sw=1.5, rx=0): s.o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" stroke="%s" stroke-width="%s" rx="%s"/>' % (s.X(x), s.Y(y + h), w * K, h * K, c, st, sw, rx))
    def p(s, d, c='none', st='none', sw=1.5): s.o.append('<path d="%s" fill="%s" stroke="%s" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round"/>' % (' '.join(k if isinstance(k, str) else '%.1f,%.1f' % (s.X(k[0]), s.Y(k[1])) for k in d), c, st, sw))
    def c(s, x, y, r, c): s.o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (s.X(x), s.Y(y), r * K, c))
    def tree(s, x, h=7, r=2.1, c=OL, fruit=None):
        s.p(['M', (x, 0), 'L', (x, h - r)], 'none', '#6B5232', 6)
        for a, b, q in ((0, 0, 1), (-.62, -.25, .68), (.62, -.2, .7), (.2, .55, .62), (-.35, .5, .6)): s.c(x + a * r, h - r * .9 + b * r, r * q, c)
        for a, b in ((-.7, -.3), (.1, -.5), (.6, .1), (-.2, .4), (.3, .75)): fruit and s.c(x + a * r, h - r * .9 + b * r, .15, fruit)
    def cypress(s, x, h=9): s.p(['M', (x - .6, 0), 'Q', (x - 1, h * .45), (x, h), 'Q', (x + 1, h * .45), (x + .6, 0), 'Z'], OL2)
    def man(s, x, c=INK, h=1.72, y=0): k = h / 1.72; s.c(x, y + 1.58 * k, .14 * k, c); s.p(['M', (x - .22 * k, y + 1.36 * k), 'Q', (x, y + 1.46 * k), (x + .22 * k, y + 1.36 * k), 'L', (x + .16 * k, y + .75 * k), 'L', (x + .2 * k, y), 'L', (x + .06 * k, y), 'L', (x, y + .7 * k), 'L', (x - .1 * k, y), 'L', (x - .24 * k, y), 'L', (x - .16 * k, y + .75 * k), 'Z'], c)
    def bike(s, x, c=NAVY):
        for a in (-.52, .52): s.o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="%s" stroke-width="2.4"/>' % (s.X(x + a), s.Y(.34), .33 * K, c))
        s.p(['M', (x - .52, .34), 'L', (x - .1, .85), 'L', (x + .4, .85), 'L', (x + .52, .34), 'M', (x - .1, .85), 'L', (x, .34), 'L', (x + .4, .85)], 'none', c, 2.4); s.c(x + .05, 1.72, .14, c); s.p(['M', (x - .15, .95), 'L', (x, 1.5), 'L', (x + .42, 1.05)], 'none', c, 6)
    def car(s, x, c): s.p(['M', (x - .9, .3), 'L', (x - .9, .95), 'L', (x - .65, 1.5), 'L', (x + .65, 1.5), 'L', (x + .9, .95), 'L', (x + .9, .3), 'Z'], c); s.p(['M', (x - .7, 1), 'L', (x - .55, 1.4), 'L', (x + .55, 1.4), 'L', (x + .7, 1), 'Z'], GLS); s.r(x - .85, 0, .3, .35, INK); s.r(x + .55, 0, .3, .35, INK)
    def tram(s, x): s.r(x - 1.3, .35, 2.6, 3.1, NAVY, rx=8); s.r(x - 1.05, 1.5, 2.1, 1.45, GLS, rx=4); s.r(x - .75, 0, .25, .4, INK); s.r(x + .5, 0, .25, .4, INK)
    def house(s, x, w, floors, side, g=3.3, shop=False, glass=False, base=0):
        H = base + g + (floors - 1) * 3.3; s.r(x, base, w, H - base, WALL, '#8C7B6E'); n = max(1, round(w / 3)); st = w / n
        if glass: s.r(x, base + g, w, H - base - g, '#DDE9EC', '#7A97A3'); [s.p(['M', (x + i * w / (3 * n), base + g), 'L', (x + i * w / (3 * n), H)], 'none', '#7A97A3', 1.2) for i in range(3 * n)]
        for f in range(1, floors):
            y = base + g + (f - 1) * 3.3
            for i in range(n):
                xx = x + i * st + st / 2
                if not glass: s.r(xx - .5, y + .35, 1, 2.2, '#5E7F6A' if (i + f) % 3 else '#46362C'); (i + f) % 3 or s.p(['M', (xx - .8, y + .35), 'L', (xx - .8, y + 1.25), 'L', (xx + .8, y + 1.25), 'L', (xx + .8, y + .35)] + [k for q in range(5) for k in ('M', (xx - .6 + q * .3, y + .35), 'L', (xx - .6 + q * .3, y + 1.25))], 'none', INK, 1.6)
            s.p(['M', (x, y), 'L', (x + w, y)], 'none', '#8C7B6E', 1.2)
        for i in range(n):
            xx = x + i * st; a = st * .8
            if shop: s.p(['M', (xx + .1 * st, base), 'L', (xx + .1 * st, base + g - 1.9), 'A 26 26 0 0 1', (xx + .9 * st, base + g - 1.9), 'L', (xx + .9 * st, base), 'Z'], '#E3CFA4', '#8C7B6E', 1.5)
            elif base == 0: s.r(xx + st / 2 - .55, 0, 1.1, 2.3, '#74543A' if i % 2 else '#5E7F6A')
        s.p(['M', (x - .45, H), 'L', (x + w + .45, H), 'L', (x + w - .6, H + 1.1), 'L', (x + .6, H + 1.1), 'Z'], TILE, '#8A4630', 1.5) if not glass else s.r(x - .2, H, w + .4, .35, '#7A97A3')
        return H
    def ground(s, a, b, c, d=.45): s.r(a, -d, b - a, d, c)
    def water(s, a, b): s.r(a, -.45, b - a, .45, '#A9A08C'); s.r(a + .15, -.35, b - a - .3, .25, WAT)
    def dim(s, xs):
        y = -2.2; s.p(['M', (xs[0][0], y), 'L', (xs[-1][1], y)], 'none', INK, 1.4)
        for a, b, t in xs:
            for q in (a, b): s.p(['M', (q, y + .18), 'L', (q, y - .18)], 'none', INK, 1.4)
            s.o.append('<text x="%.1f" y="%.1f" font-size="17" text-anchor="middle" fill="%s">%s</text>' % (s.X((a + b) / 2), s.Y(y - .95), INK, ('%.1f' % (b - a)).rstrip('0').rstrip('.')))
            if t: s.o.append('<text x="%.1f" y="%.1f" font-size="17" text-anchor="middle" fill="%s">%s</text>' % (s.X((a + b) / 2), s.Y(y - 1.95), '#6B5A50', t))
    def out(s):
        i = 'c%d' % id(s); sky = '<clipPath id="%s"><rect x="%.0f" y="%.0f" width="%.0f" height="%.0f"/></clipPath>' % (i, s.x0, s.g - s.h + 70, s.w * K, s.h + 140)
        return sky + '<text x="%.0f" y="%.0f" font-size="38" font-weight="600" fill="%s">%s</text><text x="%.0f" y="%.0f" font-size="22" fill="#6B5A50">%s</text><g clip-path="url(#%s)">%s<rect x="%.0f" y="%.0f" width="%.0f" height="30" fill="#DCCFB4"/>%s</g>' % (s.x0, s.g - s.h - 6, INK, s.title, s.x0, s.g - s.h + 28, s.sub, i, '', s.x0, s.g, s.w * K, ''.join(s.o))
W = 58
a = Sec(70, 90, W, 440, 'Main street', 'Arcades, shops, trees, the train in the middle')
a.house(0, 9, 4, 1, 4.5, True); a.house(49, 9, 4, -1, 4.5, True); a.ground(9, 49, '#E4D8BE')
a.ground(21, 37, '#B9BE8B'); a.ground(18, 21, '#8D8780'); a.ground(37, 40, '#8D8780'); a.ground(15.5, 18, BRK); a.ground(40, 42.5, BRK)
for x in (14.2, 43.8): a.tree(x, 9, 2.2)
for x in (22.4, 35.6): a.tree(x, 6.5, 1.5, OL2)
a.tram(26.9); a.tram(31.1); a.car(19.5, '#C9A050'); a.car(38.5, '#7C9AAD'); a.bike(16.7); a.bike(41.2, R)
for x, c in ((2.2, R), (6.6, NAVY), (10.6, INK), (12.2, '#74362D'), (45.4, NAVY), (46.6, INK), (52, R), (56, INK)): a.man(x, c)
a.dim([(9, 15.5, 'walk'), (15.5, 18, 'bike'), (18, 21, 'car'), (21, 37, 'train, grass'), (37, 40, 'car'), (40, 42.5, 'bike'), (42.5, 49, 'walk')])
b = Sec(70 + W * K + 90, 90, W, 440, 'Homes street', 'Homes look at the fields, the channel runs beside the walk')
b.house(0, 13, 3, 1); b.ground(13, 34.2, '#E4D8BE'); b.ground(17, 23, '#8D8780'); b.ground(25.5, 28.5, BRK); b.ground(35.8, 58, '#C9C68E'); b.water(34.2, 35.8)
b.tree(15.6, 6, 1.6, OL2, '#D9822B'); b.tree(24.2, 7.5, 2); b.tree(31.6, 8.5, 2.5); b.car(18.6, '#7C9AAD'); b.car(21.5, R); b.bike(27, NAVY)
for x, c in ((14, INK), (29.6, R), (30.4, '#74362D'), (33, NAVY)): b.man(x, c, 1.2 if c == '#74362D' else 1.72)
for x in range(38, 58, 2): b.p(['M', (x, 0), 'Q', (x - .4, .5), (x - .6, .9), 'M', (x, 0), 'Q', (x, .6), (x, 1.05), 'M', (x, 0), 'Q', (x + .4, .5), (x + .6, .9)], 'none', OL2, 3)
b.dim([(13, 17, 'walk'), (17, 23, 'cars'), (23, 25.5, 'trees'), (25.5, 28.5, 'bike'), (28.5, 34.2, 'shaded walk'), (34.2, 35.8, 'water'), (35.8, 58, 'fields')])
c = Sec(70, 720, W, 440, 'Brick lane between labs and offices', 'No cars, orange trees, a thin line of water, cloth shade')
c.house(0, 23, 3, 1, 4.5, True); c.house(35, 23, 3, -1, 4.5, True, True); c.ground(23, 35, BRK); c.water(28.6, 29.4)
c.p(['M', (23, 7.6), 'Q', (29, 5.6), (35, 7.6), 'L', (35, 7.3), 'Q', (29, 5.3), (23, 7.3), 'Z'], CREAM, '#B79F6E', 1.4)
for x in (26, 32.2): c.tree(x, 4.6, 1.35, OL2, '#D9822B')
c.r(23.8, .42, 1.6, .1, '#74543A'); c.r(24, 0, .1, .45, INK); c.r(25.1, 0, .1, .45, INK)
for x, k in ((5, INK), (12, R), (24.6, NAVY), (27.6, R), (30.6, INK), (33.7, '#74362D'), (45, NAVY)): c.man(x, k)
c.dim([(23, 28.6, 'brick'), (28.6, 29.4, 'water'), (29.4, 35, 'brick')])
d = Sec(70 + W * K + 90, 720, W, 440, 'Building on columns', 'The green walk goes under it, shade and seats below')
d.ground(0, 58, '#B9BE8B'); d.ground(9, 49, BRK); d.house(17, 24, 3, 1, 3.3, False, True, 5)
d.r(17, 5, 24, 3.3, '#DDE9EC', '#7A97A3'); [d.p(['M', (17 + i, 5), 'L', (17 + i, 8.3)], 'none', '#7A97A3', 1.2) for i in range(1, 24)]; d.r(16.6, 4.6, 24.8, .5, WALL, '#8C7B6E')
for x in (18.5, 25.5, 32.5, 39.5): d.r(x - .25, 0, .5, 4.6, WALL, '#8C7B6E')
d.water(10, 11.4); d.tree(5.5, 8.5, 2.5); d.tree(52.5, 8, 2.4); d.cypress(13.8, 8); d.cypress(45, 9)
for x in (21, 35): d.r(x, .42, 2.4, .12, '#74543A'); d.r(x + .2, 0, .1, .45, INK); d.r(x + 2.1, 0, .1, .45, INK)
for x, k in ((2.6, INK), (15.8, R), (20.4, NAVY), (27.5, INK), (28.5, R), (34, '#74362D'), (43, NAVY), (47.4, INK)): d.man(x, k)
d.bike(30.6, NAVY)
d.dim([(9, 17, 'brick'), (17, 41, 'under the building, 4.6 high'), (41, 49, 'brick')])
ff = ''.join("@font-face{font-family:P;font-weight:%d;src:url('file://%s/%s')}" % (w, os.environ['FONT_DIR'], f) for w, f in ((400, 'IBMPlexSans-Regular.ttf'), (600, 'IBMPlexSans-SemiBold.ttf')))
VW, VH = 2 * W * K + 230, 1360; sc = '<path d="M%d,%dh%d" stroke="%s" stroke-width="4"/><text x="%d" y="%d" font-size="20" text-anchor="middle">10 m</text>' % (VW - 70 - 10 * K, 1335, 10 * K, INK, VW - 70 - 5 * K, 1325)
open(sys.argv[1], 'w').write('<!doctype html><meta charset="utf-8"><style>%s@page{size:%dpx %dpx;margin:0}*{margin:0}svg{display:block;font-family:P}</style><svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d"><rect width="100%%" height="100%%" fill="#fff"/>%s%s</svg>' % (ff, VW, VH, VW, VH, VW, VH, ''.join(q.out() for q in (a, b, c, d)), sc))
