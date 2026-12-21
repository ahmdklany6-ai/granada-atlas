"""Exercise 2.2 · new alternative "the base stays" — the four basic planning principles as SCHEMATIC slides, one
principle per slide (owner, 21 Dec 2026: "schematic, the way they did it" — inspired by how Sasaki presents design
principles; our own composition, the atlas palette, no copied identity). Nothing here is to scale or measured: these are
diagrams of ideas. The real lines are in principles_base_stays.py (bs_1_map).

usage: python3 tools/ex22_pages/principles_schematic.py <out dir> <font dir with IBMPlexSans-*.ttf>
render: node tools/ex22_pages/group_icons_render.js <out dir> bs_s
Not part of the site or of the tests."""
import os, sys, html, math
OUT, FONTS = sys.argv[1:3]
os.makedirs(OUT, exist_ok=True)

# palette (js/palette.js)
RED, CREAM, LIGHTBLUE, CHART, KHAKI, OLIVE, OXBLOOD, BURG, INK = '#992B2A', '#E5E3DA', '#A9C0CB', '#BFB065', '#A49250', '#53461C', '#5A1D22', '#74362D', '#29100C'
PAPER, INK3, REDTINT, BLUEDEEP, BLUEPALE, KHAKIPALE = '#F6F5F0', '#6F625B', '#E6CBC3', '#4F6E80', '#C9D8DF', '#D6CDA6'
W, H = 1600, 1000
e = html.escape

def T(x, y, s, size=16, fill=INK, anchor='start', weight=600, ls=1.5, extra=''):
    return '<text x="%s" y="%s" font-size="%s" fill="%s" text-anchor="%s" font-weight="%s" letter-spacing="%s" %s>%s</text>' % (
        x, y, size, fill, anchor, weight, ls, extra, e(s))
PID = iter(range(10 ** 6))
def on_path(d, s, col, size=17, offset='50%', dy=6, ls=2.5, weight=700):
    i = 'p%d' % next(PID)
    return ('<path id="%s" d="%s" fill="none"/><text font-size="%s" font-weight="%s" fill="%s" letter-spacing="%s" dy="%s">'
            '<textPath href="#%s" startOffset="%s" text-anchor="middle">%s</textPath></text>') % (i, d, size, weight, col, ls, dy, i, offset, e(s))
def rail(d, col, w=30):                                       # a rail ribbon: band, white sleepers, centre line
    return ('<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round"/>' % (d, col, w) +
            '<path d="%s" fill="none" stroke="#FFFFFF" stroke-width="%s" stroke-dasharray="3 %s"/>' % (d, w * .62, w * .5) +
            '<path d="%s" fill="none" stroke="%s" stroke-width="%s"/>' % (d, col, w * .2))
def ribbon(d, col, w, op=1, cap='round', dash=None):
    return '<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="%s" stroke-linejoin="round" opacity="%s"%s/>' % (
        d, col, w, cap, op, ' stroke-dasharray="%s"' % dash if dash else '')
def head(x, y, ang, col, s=34):                               # an arrow head at (x, y) pointing at angle ang (deg)
    a = math.radians(ang); ux, uy = math.cos(a), math.sin(a); nx, ny = -uy, ux
    pts = [(x + ux * s * .5, y + uy * s * .5), (x - ux * s * .5 + nx * s * .55, y - uy * s * .5 + ny * s * .55), (x - ux * s * .5 - nx * s * .55, y - uy * s * .5 - ny * s * .55)]
    return '<path d="M%s Z" fill="%s"/>' % (' L'.join('%.1f,%.1f' % p for p in pts), col)
def circle(x, y, r, fill='none', stroke='none', sw=0, extra=''):
    return '<circle cx="%s" cy="%s" r="%s" fill="%s" stroke="%s" stroke-width="%s" %s/>' % (x, y, r, fill, stroke, sw, extra)
def station(x, y, col, r=17):
    return circle(x, y, r, '#FFFFFF', col, r * .45)
def walk(x, y, r, col, label=None):
    s = circle(x, y, r, col, col, 2, 'fill-opacity=".10" stroke-dasharray="7 6"')
    if label: s += T(x, y + r - 14, label, 15, col, 'middle', 700, 1.2)
    return s
def waves(x, y, col, n=3, step=16, r0=18, flip=False, op=1):  # noise: arcs opening towards -x (or +x if flip)
    s = []
    for k in range(n):
        r = r0 + k * step; sweep = 1 if flip else 0
        s.append('<path d="M%.1f,%.1f A%s,%s 0 0 %d %.1f,%.1f" fill="none" stroke="%s" stroke-width="4" stroke-linecap="round" opacity="%.2f"/>' % (
            x, y - r, r * .8, r, sweep, x, y + r, col, op * (.4 + .6 * (n - k) / n)))
    return ''.join(s)
def tree(x, y, r=13, col=OLIVE):
    return circle(x, y, r, col, 'none', 0, 'opacity=".9"') + circle(x - r * .3, y - r * .3, r * .35, '#FFFFFF', 'none', 0, 'opacity=".18"')
def pill(x, y, s, col, fill='#FFFFFF', size=14):
    w = len(s) * size * .62 + 26
    return ('<rect x="%.1f" y="%.1f" width="%.1f" height="%s" rx="%s" fill="%s" stroke="%s" stroke-width="2"/>' % (x - w / 2, y - 15, w, 30, 15, fill, col) +
            T(x, y + 5, s, size, col, 'middle', 600, .6))
def house(x, y, w=34, h=28, fill='#FFFFFF', stroke=INK3):
    return '<path d="M%s,%s h%s v-%s l-%s,-%s l-%s,%s Z" fill="%s" stroke="%s" stroke-width="2" stroke-linejoin="round"/>' % (
        x, y, w, h, w / 2, h * .45, w / 2, h * .45, fill, stroke)
def plane(x, y, s=1, col=INK3):                               # a small aircraft silhouette, schematic
    return ('<g transform="translate(%s %s) scale(%s)" fill="%s"><path d="M-46,0 Q-40,-6 30,-5 Q46,-3 50,0 Q46,3 30,5 Q-40,6 -46,0 Z"/>'
            '<path d="M-2,-4 L-14,-40 L-4,-40 L16,-4 Z M-2,4 L-14,40 L-4,40 L16,4 Z M-40,-3 L-48,-18 L-42,-18 L-30,-3 Z M-40,3 L-48,18 L-42,18 L-30,3 Z"/></g>') % (x, y, s, col)

FONT_CSS = ''.join("@font-face{font-family:Plex;src:url('file://%s') format('truetype');font-weight:%d}" % (os.path.join(FONTS, f), w)
                   for f, w in (('IBMPlexSans-Regular.ttf', 400), ('IBMPlexSans-Medium.ttf', 500), ('IBMPlexSans-SemiBold.ttf', 600), ('IBMPlexSans-SemiBold.ttf', 700)))
def page(n, bg, col, t1, t2, body, caption, fname):
    svg = ('<svg width="%d" height="%d" viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg" style="font-family:Plex,sans-serif">'
           '<rect width="%d" height="%d" fill="%s"/>%s'
           '%s%s%s'
           '<foreignObject x="70" y="862" width="640" height="90"><div xmlns="http://www.w3.org/1999/xhtml" style="font:400 19px/1.4 Plex,sans-serif;color:%s">%s</div></foreignObject>'
           '%s%s</svg>') % (W, H, W, H, W, H, bg, body,
                            T(72, 82, 'NEW ALTERNATIVE · THE BASE STAYS · PRINCIPLE %02d' % n, 15, col, weight=600, ls=2.4),
                            T(68, 150, t1, 64, col, weight=700, ls=-1), T(68, 214, t2, 64, col, weight=700, ls=-1),
                            INK, e(caption),
                            T(1530, 960, 'Schematic — a planning hypothesis, not to scale.', 13, INK3, 'end', 400, .3),
                            T(1530, 940, '%02d / 04' % n, 15, col, 'end', 700, 1.5))
    doc = '<!doctype html><html><head><meta charset="utf-8"><style>%s*{margin:0;padding:0}body{width:%dpx;height:%dpx;overflow:hidden}</style></head><body>%s</body></html>' % (FONT_CSS, W, H, svg)
    open(os.path.join(OUT, fname), 'w', encoding='utf-8').write(doc)

# ------------------------------------------------------------------ 01 · the train by the base
s = []
s.append('<path d="M1210,0 C1170,300 1190,700 1230,1000 L1600,1000 L1600,0 Z" fill="#B7C8D1"/>')       # the air base
s.append(ribbon('M1420,250 L1440,860', '#94A9B5', 46, 1, 'round') + ribbon('M1420,250 L1440,860', '#B7C8D1', 3, 1, 'butt', '22 18'))
s.append(plane(1330, 600, 1.1, '#7E96A3'))
s.append(T(1440, 900, 'AIR BASE', 18, '#5E7887', 'middle', 700, 3))
for y in (360, 520, 680):                                                                       # noise, towards the train
    s.append(waves(1185, y, RED, 3, 15, 16, False, .9))
s.append(T(1215, 250, 'NOISE', 16, RED, 'start', 700, 2.5))
s.append('<path d="M60,330 C300,300 700,330 930,360 L1010,1000 L60,1000 Z" fill="#FFFFFF" opacity=".35"/>')  # quiet side
for i, (x, y) in enumerate([(170, 480), (240, 470), (310, 488), (170, 560), (250, 575), (330, 560), (420, 520), (500, 505), (440, 600),
                            (520, 590), (600, 540), (210, 650), (300, 660), (390, 680), (480, 690), (580, 660), (660, 610), (680, 700)]):
    s.append(house(x, y, 34, 26, '#FFFFFF', '#8EA4B0'))
s.append(T(420, 790, 'HOMES ON THE QUIET SIDE', 18, BLUEDEEP, 'middle', 700, 3))
TR = 'M1560,120 C1320,170 1110,200 1050,330 C1015,410 1030,620 1040,780'
s.append(walk(1047, 395, 140, BLUEDEEP) + walk(1036, 640, 140, BLUEDEEP) + T(880, 760, '5 MIN WALK', 15, BLUEDEEP, 'end', 700, 1.2))
s.append(rail(TR, BLUEDEEP, 34))
s.append(ribbon('M1040,780 C1045,880 900,930 760,940', BLUEDEEP, 6, 1, 'round', '4 12'))
s.append(T(770, 975, 'to Las Gabias? — to be studied', 15, BLUEDEEP, 'start', 600, .4))
s.append(head(1580, 116, -8, BLUEDEEP, 48))
s.append(T(1540, 100, 'TO ARMILLA · GRANADA', 16, BLUEDEEP, 'end', 700, 2))
s.append(station(1047, 395, BLUEDEEP, 20) + station(1036, 640, BLUEDEEP, 20) + station(1040, 780, BLUEDEEP, 16))
s.append(on_path('M1000,770 C995,620 990,450 1010,330', 'METRO L1 · ALONG THE BASE EDGE', BLUEDEEP, 16, '50%', -30))
page(1, BLUEPALE, BLUEDEEP, 'THE TRAIN', 'RUNS BY THE BASE', ''.join(s),
     'The metro takes the noisiest strip, along the base fence. Stations within a five-minute walk; the quiet side is left for homes.',
     'bs_s1_train.html')

# ------------------------------------------------------------------ 02 · a hill against noise (section)
s = []
G = 720
s.append('<rect x="0" y="%d" width="%d" height="%d" fill="#C4B987"/>' % (G, W, H - G))                   # ground
s.append('<line x1="0" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="3"/>' % (G, W, G, OLIVE))
for x, h in ((90, 150), (170, 190), (250, 150), (330, 120)):                                              # homes
    s.append('<rect x="%d" y="%d" width="66" height="%d" fill="#FFFFFF" stroke="%s" stroke-width="2.5"/>' % (x, G - h, h, INK3))
    for wy in range(G - h + 18, G - 20, 30):
        s.append('<rect x="%d" y="%d" width="14" height="12" fill="%s"/><rect x="%d" y="%d" width="14" height="12" fill="%s"/>' % (x + 12, wy, BLUEPALE, x + 38, wy, BLUEPALE))
s.append('<path d="M440,%d C470,%d 500,%d 540,%d" fill="none" stroke="%s" stroke-width="2"/>' % (G - 10, G - 30, G - 30, G - 10, INK3))
for x in (470, 520): s.append(tree(x, G - 52, 22, '#7E8B4A') + '<rect x="%d" y="%d" width="4" height="34" fill="%s"/>' % (x - 2, G - 34, OLIVE))
s.append('<rect x="600" y="%d" width="230" height="46" rx="8" fill="%s"/>' % (G - 62, BLUEDEEP))         # train
for x in range(616, 820, 34): s.append('<rect x="%d" y="%d" width="22" height="16" rx="2" fill="#FFFFFF" opacity=".85"/>' % (x, G - 54))
s.append('<rect x="590" y="%d" width="250" height="8" fill="%s"/>' % (G - 14, INK3))
s.append('<path d="M870,%d C930,%d 1000,%d 1060,%d C1110,%d 1160,%d 1220,%d Z" fill="%s"/>' % (G, G - 110, G - 160, G - 160, G - 160, G - 100, G, OLIVE))   # the hill
for x, y in ((950, G - 125), (1010, G - 160), (1070, G - 175), (1130, G - 150), (1180, G - 105), (980, G - 145), (1100, G - 172)):
    s.append(tree(x, y, 18, '#7E8B4A'))
s.append('<line x1="1250" y1="%d" x2="1250" y2="%d" stroke="%s" stroke-width="3" stroke-dasharray="6 6"/>' % (G - 110, G, INK))
s.append('<rect x="1280" y="%d" width="320" height="10" fill="#8A8478"/>' % (G - 10))
s.append(plane(1500, G - 40, 1.3, INK3))
for y in (G - 70, G - 130):
    s.append(waves(1385, y, RED, 4, 18, 18, False, 1))
s.append('<path d="M1300,%d C1260,%d 1210,%d 1140,%d" fill="none" stroke="%s" stroke-width="4" stroke-dasharray="2 10" stroke-linecap="round"/>' % (G - 150, G - 200, G - 290, G - 360, RED))
s.append(head(1140, G - 360, 205, RED, 26))
s.append(T(1150, G - 380, 'noise goes over the homes', 16, RED, 'end', 600, .4))
for x, lab, sub, c in ((205, 'HOMES', 'quiet side', INK), (490, 'STREET', '', INK3), (715, 'TRAIN', 'metro L1', BLUEDEEP),
                       (1045, 'GREEN HILL', 'height to be set', OLIVE), (1250, 'FENCE', '', INK), (1440, 'AIR BASE', 'runway', INK)):
    s.append(T(x, G + 60, lab, 18, c, 'middle', 700, 2.5))
    if sub: s.append(T(x, G + 84, sub, 15, INK3, 'middle', 400, .4))
s.append(T(72, 470, 'SECTION', 15, OLIVE, 'start', 700, 2.5))
# plan key: the order of the strips
kx, ky = 1180, 110
for i, (c, lab) in enumerate(((CREAM, 'homes'), (BLUEDEEP, 'train'), (OLIVE, 'hill'), ('#8A8478', 'base'))):
    s.append('<rect x="%d" y="%d" width="%d" height="110" fill="%s"/>' % (kx + i * 95, ky, 95 if i != 1 else 30, c) if i != 1 else
             '<rect x="%d" y="%d" width="30" height="110" fill="%s"/>' % (kx + 95, ky, c))
s = s[:-4] + [
    '<rect x="%d" y="%d" width="120" height="110" fill="#FFFFFF"/>' % (kx, ky),
    '<rect x="%d" y="%d" width="34" height="110" fill="%s"/>' % (kx + 120, ky, BLUEDEEP),
    '<rect x="%d" y="%d" width="70" height="110" fill="%s"/>' % (kx + 154, ky, OLIVE),
    '<rect x="%d" y="%d" width="110" height="110" fill="#8A8478"/>' % (kx + 224, ky),
    T(kx + 60, ky + 135, 'homes', 14, INK3, 'middle', 600, .4), T(kx + 137, ky + 135, 'train', 14, BLUEDEEP, 'middle', 600, .4),
    T(kx + 189, ky + 135, 'hill', 14, OLIVE, 'middle', 600, .4), T(kx + 279, ky + 135, 'base', 14, INK3, 'middle', 600, .4),
    T(kx, ky - 14, 'PLAN · THE ORDER OF THE STRIPS', 13, OLIVE, 'start', 700, 2)]
page(2, KHAKIPALE, OLIVE, 'A GREEN HILL', 'AGAINST NOISE', ''.join(s),
     'A low planted berm between the base and the train screens the noise and the view of the base. Its height is not set yet.',
     'bs_s2_hill.html')

# ------------------------------------------------------------------ 03 · the river park goes on
s = []
RV = 'M-20,330 C200,300 330,420 520,470 C720,520 820,430 1010,520 C1200,610 1300,760 1620,800'
s.append(ribbon(RV, KHAKI, 230, .45))
s.append('<path id="site" d="M520,470 C720,520 820,430 1010,520" fill="none" stroke="%s" stroke-width="230" opacity=".55"/>' % KHAKI)
s.append(ribbon(RV, LIGHTBLUE, 20))
s.append(ribbon('M-20,250 C200,215 330,330 520,380 C720,430 820,345 1010,425 C1200,510 1300,670 1620,700', '#FFFFFF', 4, 1, 'round', '2 11'))
for x, y in ((120, 380), (160, 260), (300, 420), (420, 525), (610, 560), (700, 420), (860, 520), (900, 390), (1080, 610), (1150, 480),
             (1290, 760), (1350, 640), (1500, 860), (1480, 700), (240, 330), (780, 470), (1220, 590)):
    s.append(tree(x, y, 15))
s.append(head(40, 318, 190, KHAKI, 60) + head(1570, 795, 10, KHAKI, 60))
s.append(T(90, 255, 'CONTINUES UPSTREAM', 16, OLIVE, 'start', 700, 2) if False else '')
s.append(T(70, 470, 'CONTINUES', 16, OLIVE, 'start', 700, 2.5) + T(70, 492, 'upstream, along the Dílar', 15, OLIVE, 'start', 400, .3))
s.append(T(1530, 650, 'CONTINUES', 16, OLIVE, 'end', 700, 2.5) + T(1530, 672, 'downstream', 15, OLIVE, 'end', 400, .3))
s.append(on_path(RV, 'RÍO DÍLAR', BLUEDEEP, 17, '24%', 6))
s.append(T(765, 600, 'OUR SITE', 18, OLIVE, 'middle', 700, 3))
for x, y, lab in ((330, 560, 'walking & cycling path'), (640, 360, 'shade'), (900, 620, 'play'), (1290, 560, 'orchards · acequias (to check)'),
                  (1120, 790, 'room for floods')):
    s.append(pill(x, y, lab, OLIVE))
s.append(ribbon('M1010,520 C1060,420 1120,330 1190,300', OLIVE, 26, .8))
s.append(head(1195, 298, -25, OLIVE, 40))
s.append(T(1210, 290, 'joins the green hill', 16, OLIVE, 'start', 700, .5))
page(3, '#E4E6D6', OLIVE, 'THE RIVER PARK', 'GOES ON', ''.join(s),
     'The park follows the Río Dílar beyond the site in both directions, and meets the green hill at the site\'s southern tip.',
     'bs_s3_park.html')

# ------------------------------------------------------------------ 04 · a shopping front
s = []
import random; random.seed(4)
s.append('<rect x="0" y="260" width="%d" height="230" fill="%s"/>' % (W, CREAM))                         # Churriana: the existing fabric
for col_ in range(16):
    for row in range(2):
        x = 30 + col_ * 92 + random.randint(-6, 6); y = 285 + row * 100
        if col_ in (3, 7, 11): continue
        s.append('<rect x="%d" y="%d" width="%d" height="%d" fill="#CFC9BB" rx="2"/>' % (x, y, 70 + random.randint(-8, 6), 70 + random.randint(-10, 4)))
s.append(T(70, 250, 'CHURRIANA DE LA VEGA · TODAY', 15, INK3, 'start', 700, 2.5))
s.append(ribbon('M0,540 L1600,540', '#FFFFFF', 46, 1, 'butt'))                                        # the street on the edge
s.append(ribbon('M0,540 L1600,540', CREAM, 2, 1, 'butt', '16 14'))
for x in (318, 686, 1054):                                                                            # streets continued
    s.append(ribbon('M%d,260 L%d,810' % (x + 30, x + 30), '#FFFFFF', 22, 1, 'butt'))
    s.append(head(x + 30, 815, 90, RED, 30))
s.append(T(1530, 830, 'Churriana\'s streets continue into the new quarter', 15, RED, 'end', 600, .4))
for i in range(15):                                                                                    # shop units
    x = 40 + i * 92
    if any(abs(x + 36 - (c + 30)) < 50 for c in (318, 686, 1054)): continue
    s.append('<rect x="%d" y="572" width="74" height="64" fill="%s"/>' % (x, RED))
    s.append('<path d="M%d,572 h74 l-6,16 h-62 Z" fill="%s"/>' % (x, OXBLOOD))
    s.append('<rect x="%d" y="604" width="26" height="32" fill="#FFFFFF" opacity=".85"/>' % (x + 10))
    if i % 3 == 0: s.append(circle(x + 55, 655, 7, '#FFFFFF', RED, 2) + circle(x + 30, 660, 7, '#FFFFFF', RED, 2))
for x in range(60, 1560, 115):                                                                       # new homes behind
    if any(abs(x + 35 - (c + 30)) < 55 for c in (318, 686, 1054)): continue
    s.append('<rect x="%d" y="700" width="70" height="70" fill="#FFFFFF" opacity=".7" rx="2"/>' % x)
s.append(T(70, 815, 'NEW HOMES', 15, INK3, 'start', 700, 2.5))
s.append(on_path('M150,540 L1150,540', 'SHOPS · CAFÉS · SERVICES — ON THE EDGE WITH CHURRIANA', RED, 17, '50%', 6))
s.append(station(1480, 540, BLUEDEEP, 30) + T(1480, 600, 'STATION', 17, BLUEDEEP, 'middle', 700, 2.5) + T(1480, 622, 'metro L1', 15, BLUEDEEP, 'middle', 400, .3))
s.append(ribbon('M1250,540 L1420,540', RED, 6, 1, 'round', '3 10') + head(1430, 540, 0, RED, 30))
page(4, REDTINT, RED, 'A SHOPPING FRONT', 'STITCHES THE TOWNS', ''.join(s),
     "Shops, cafés and services along Churriana's edge join the old town to the new quarter and lead to the station.",
     'bs_s4_front.html')
print('4 slides written')
