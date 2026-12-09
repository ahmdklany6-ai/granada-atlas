"""Exercise 2.2 · what each stakeholder group wants, as line symbols (owner, 9 Dec 2026: "symbols like this, in colour: what each group
wants exactly and what it asks for most, to put before each programme; four, one per group").

One sheet per alternative (municipalities · residents · farmers · investors): six line drawings with a Hebrew label, in the order of
how much of the planning area (1.69 km²) the use takes on that alternative's programme sheet; the first is what the group asks for
most. Items and shares come from the programme sheets ("Programme base · draw the streets on the map") and their land-use balance;
nothing else is added. The drawings are our own simple line art (ink, sage, sand; the reference image the owner sent only set the
style), schematic, not designs.

Usage: python3 tools/ex22_pages/group_icons.py <out dir> <hebrew font dir (ibm-plex-sans-hebrew-hebrew-{400,500,600}-normal.woff2)>
Writes icons_<n>_<group>.html; render them with tools/ex22_pages/group_icons_render.js. Not part of the site or tests."""
import os, sys, math

OUT, FONTS = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
K, S, G, R = '#3b3a2a', '#7f8e85', '#c4a36c', '#992b2a'          # ink · sage · sand · red (palette.js primary)
W = 3                                                            # stroke width in icon units (viewBox 240 x 180)


def ln(*pts, c=K, w=W, dash=None):
    d = ' '.join(('M' if i == 0 else 'L') + '%.1f %.1f' % p for i, p in enumerate(pts))
    return '<path d="%s" stroke="%s" stroke-width="%s"%s/>' % (d, c, w, ' stroke-dasharray="%s"' % dash if dash else '')
def path(d, c=K, w=W, fill='none'): return '<path d="%s" stroke="%s" stroke-width="%s" fill="%s"/>' % (d, c, w, fill)
def rect(x, y, w, h, c=K, sw=W, rx=0, fill='none'): return '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%s" stroke="%s" stroke-width="%s" fill="%s"/>' % (x, y, w, h, rx, c, sw, fill)
def circ(x, y, r, c=K, sw=W, fill='none'): return '<circle cx="%.1f" cy="%.1f" r="%.1f" stroke="%s" stroke-width="%s" fill="%s"/>' % (x, y, r, c, sw, fill)


def ground(x0, x1, y=160, c=K): return ln((x0, y), (x1, y), c=c)
def tree(x, y=160, s=1.0, c=S, trunk=G):
    r = 16 * s; cy = y - 30 * s - r
    crown = 'M%.1f %.1f a%.1f %.1f 0 0 1 %.1f %.1f a%.1f %.1f 0 0 1 %.1f %.1f a%.1f %.1f 0 0 1 %.1f %.1f a%.1f %.1f 0 0 1 %.1f %.1f z' % (
        x - r, cy + r * .7, r * .6, r * .6, r * .2, -r * 1.25, r * .75, r * .75, r * 1.3, -r * .35, r * .7, r * .7, r * .5, r * 1.6, r * .5, r * .5, -r * 2.0, 0)
    return path(crown, c) + ln((x, y), (x, cy + r * .7), c=trunk) + ln((x, y - 22 * s), (x - 7 * s, y - 30 * s), c=trunk) + ln((x, y - 26 * s), (x + 6 * s, y - 33 * s), c=trunk)
def bush(x, y=160, s=1.0, c=S): return path('M%.1f %.1f a%.1f %.1f 0 0 1 %.1f 0 a%.1f %.1f 0 0 1 %.1f 0' % (x - 12 * s, y, 7 * s, 7 * s, 12 * s, 6 * s, 6 * s, 12 * s), c)
def person(x, y=160, s=1.0, c=K, walk=True):
    h = 46 * s; hy = y - h; out = circ(x, hy - 6 * s, 5.5 * s, c)
    out += ln((x, hy), (x - 2 * s, hy + 22 * s), c=c)                                  # body
    if walk:
        out += ln((x - 2 * s, hy + 22 * s), (x - 11 * s, y), c=c) + ln((x - 2 * s, hy + 22 * s), (x + 4 * s, hy + 33 * s), (x + 9 * s, y), c=c)
        out += ln((x - 1 * s, hy + 6 * s), (x - 10 * s, hy + 16 * s), c=c) + ln((x - 1 * s, hy + 6 * s), (x + 8 * s, hy + 15 * s), c=c)
    else:
        out += ln((x - 2 * s, hy + 22 * s), (x - 7 * s, y), c=c) + ln((x - 2 * s, hy + 22 * s), (x + 3 * s, y), c=c)
        out += ln((x - 1 * s, hy + 6 * s), (x - 8 * s, hy + 18 * s), c=c) + ln((x - 1 * s, hy + 6 * s), (x + 6 * s, hy + 18 * s), c=c)
    return out
def windows(x, y, w, h, cols, rows, c=K, ww=7, wh=9):
    out = ''
    for i in range(cols):
        for j in range(rows):
            cx = x + w * (i + .5) / cols; cy = y + h * (j + .5) / rows
            out += rect(cx - ww / 2, cy - wh / 2, ww, wh, c, 2)
    return out
def block(x, w, h, cols, rows, y=160, c=K, wc=None):
    return rect(x, y - h, w, h, c) + windows(x + 4, y - h + 6, w - 8, h - 14, cols, rows, wc or c)
def house(x, w, h, y=160, c=K, roof=None):
    out = rect(x, y - h, w, h, c) + ln((x - 4, y - h), (x + w / 2, y - h - w * .45), (x + w + 4, y - h), c=roof or c)
    out += rect(x + w * .55, y - h * .55, w * .25, h * .55, c, 2) + rect(x + w * .15, y - h * .7, w * .25, h * .25, c, 2)
    return out
def awning(x, y, w, n=5, c=G):
    out = ln((x, y), (x + w, y), c=c); r = w / n / 2
    out += path(''.join('M%.1f %.1f a%.1f %.1f 0 0 0 %.1f 0 ' % (x + i * 2 * r, y, r, r, 2 * r) for i in range(n)), c)
    return out
def shop(x, w, h, y=160, c=K, upper=0, ucols=3):
    out = rect(x, y - h, w, h, c) + awning(x - 2, y - h * (0.55 if upper else 0.62), w + 4, 5)
    if upper: out += windows(x + 4, y - h + 6, w - 8, h * .45 - 10, ucols, upper, c)
    out += rect(x + w * .1, y - h * .35, w * .35, h * .35 * .6, c, 2) + rect(x + w * .6, y - h * .35, w * .25, h * .35, c, 2)
    return out
def civic(x, w, h, y=160, c=K, dome=G):
    out = rect(x, y - h, w, h, c) + ln((x - 6, y - h), (x + w + 6, y - h), c=c) + ln((x - 6, y), (x + w + 6, y), c=c)
    for i in range(4): out += ln((x + w * (i + .5) / 4, y - h + 5), (x + w * (i + .5) / 4, y - 3), c=c, w=2.4)
    out += path('M%.1f %.1f a%.1f %.1f 0 0 1 %.1f 0' % (x + w * .2, y - h - 3, w * .3, w * .28, w * .6), dome)
    out += ln((x + w / 2, y - h - w * .28 - 3), (x + w / 2, y - h - w * .28 - 22), c=c, w=2) + path('M%.1f %.1f l12 3 l-12 4z' % (x + w / 2, y - h - w * .28 - 22), dome, 2)
    return out
def cross_bldg(x, w, h, y=160, c=K, cc=R):
    return rect(x, y - h, w, h, c) + ln((x + w / 2, y - h * .78), (x + w / 2, y - h * .42), c=cc, w=4) + ln((x + w / 2 - 9, y - h * .6), (x + w / 2 + 9, y - h * .6), c=cc, w=4) + rect(x + w * .38, y - h * .25, w * .24, h * .25, c, 2)
def school(x, w, h, y=160, c=K, acc=G):
    out = rect(x, y - h, w, h, c) + ln((x - 5, y - h), (x + w / 2, y - h - 26), (x + w + 5, y - h), c=c)
    out += circ(x + w / 2, y - h - 6, 7, acc, 2.4) + ln((x + w / 2, y - h - 10), (x + w / 2, y - h - 6), (x + w / 2 + 3, y - h - 4), c=acc, w=2)
    out += windows(x + 4, y - h + 6, w - 8, h * .45, 4, 1, c) + rect(x + w * .4, y - h * .38, w * .2, h * .38, c, 2)
    out += ln((x + w / 2, y - h - 26), (x + w / 2, y - h - 46), c=c, w=2) + path('M%.1f %.1f l14 4 l-14 5z' % (x + w / 2, y - h - 46), acc, 2)
    return out
def bench(x, y=160, c=G):
    return ln((x, y - 14), (x + 34, y - 14), c=c) + ln((x + 2, y - 24), (x + 32, y - 24), c=c) + ln((x + 4, y - 14), (x + 4, y), c=c) + ln((x + 30, y - 14), (x + 30, y), c=c)
def books(x, y=160, c=K, a=G):
    return rect(x, y - 10, 30, 10, c, 2.4) + rect(x + 3, y - 20, 26, 10, a, 2.4) + rect(x - 1, y - 30, 28, 10, S, 2.4)
def ball(x, y, r=12, c=K, a=G): return circ(x, y, r, c, 2.4) + path('M%.1f %.1f q%.1f %.1f %.1f 0 M%.1f %.1f q%.1f %.1f 0 %.1f' % (x - r, y, r, r * .5, 2 * r, x, y - r, -r * .5, r, 2 * r), a, 2)
def fountain(x, y=160, c=K, a=S):
    return path('M%.1f %.1f q22 -10 44 0' % (x - 22, y), c) + ln((x, y - 4), (x, y - 26), c=c) + path('M%.1f %.1f q-12 -6 -14 6 M%.1f %.1f q12 -6 14 6' % (x, y - 26, x, y - 26), a, 2.4)
def plaza(x0, x1, y=162, c=S): return path('M%.1f %.1f L%.1f %.1f L%.1f %.1f L%.1f %.1f' % (x0 + 20, y - 18, x1 - 20, y - 18, x1, y, x0, y), c) + ln((x0 + 50, y - 9), (x1 - 50, y - 9), c=c, w=1.6, dash='4 5')
def gear(x, y, r=11, c=G):
    out = circ(x, y, r * .45, c, 2.4) + circ(x, y, r, c, 2.4)
    for k in range(8):
        a = k * math.pi / 4; out += ln((x + r * math.cos(a), y + r * math.sin(a)), (x + (r + 5) * math.cos(a), y + (r + 5) * math.sin(a)), c=c, w=3.2)
    return out
def key(x, y, c=G): return circ(x, y, 8, c, 2.6) + ln((x + 8, y), (x + 32, y), c=c, w=2.6) + ln((x + 24, y), (x + 24, y + 7), c=c, w=2.6) + ln((x + 30, y), (x + 30, y + 6), c=c, w=2.6)
def sawtooth(x, w, h, y=160, c=K, n=3):
    out = ln((x, y), (x, y - h), c=c) + ln((x + w, y), (x + w, y - h - 14), c=c); s = w / n
    pts = [(x, y - h)]
    for i in range(n): pts += [(x + s * i + s, y - h - 14), (x + s * i + s, y - h)] if i < n - 1 else [(x + w, y - h - 14)]
    return out + ln(*pts, c=c)
def roller(x, w, h, y=160, c=K, a=G):
    out = rect(x, y - h, w, h, c) + rect(x + w * .15, y - h * .7, w * .7, h * .7, a, 2.4)
    for i in range(1, 5): out += ln((x + w * .15, y - h * .7 + h * .7 * i / 5), (x + w * .85, y - h * .7 + h * .7 * i / 5), c=a, w=1.6)
    return out
def recycle(x, y, r=13, c=S):
    out = ''
    for k in range(3):
        a0 = k * 2 * math.pi / 3 - math.pi / 2; a1 = a0 + 1.6
        p0 = (x + r * math.cos(a0), y + r * math.sin(a0)); p1 = (x + r * math.cos(a1), y + r * math.sin(a1))
        out += path('M%.1f %.1f A%.1f %.1f 0 0 1 %.1f %.1f' % (p0 + (r, r) + p1), c, 2.6)
        out += path('M%.1f %.1f l%.1f %.1f' % (p1[0], p1[1], -6 * math.cos(a1 - .9), -6 * math.sin(a1 - .9)), c, 2.6)
    return out
def field(x0, x1, y=160, top=112, c=G, n=6):
    out = ln((x0, y), (x1, y), c=K) + ln((x0 + 30, top), (x1 - 30, top), c=c, w=2)
    for i in range(n + 1):
        out += ln((x0 + 30 + (x1 - x0 - 60) * i / n, top), (x0 + (x1 - x0) * i / n, y), c=c if i % 2 else S, w=2.2)
    return out
def sun(x, y, r=10, c=G):
    out = circ(x, y, r, c, 2.6)
    for k in range(8):
        a = k * math.pi / 4; out += ln((x + (r + 5) * math.cos(a), y + (r + 5) * math.sin(a)), (x + (r + 10) * math.cos(a), y + (r + 10) * math.sin(a)), c=c, w=2.4)
    return out
def greenhouse(x, w, h, y=160, c=S, k=K):
    out = path('M%.1f %.1f L%.1f %.1f A%.1f %.1f 0 0 1 %.1f %.1f L%.1f %.1f' % (x, y, x, y - h * .5, w / 2, h * .5, x + w, y - h * .5, x + w, y), k)
    for i in range(1, 4):
        xx = x + w * i / 4; yy = y - h * .5 - math.sqrt(max(0, (w / 2) ** 2 - (xx - x - w / 2) ** 2)) * (h * .5) / (w / 2)
        out += ln((xx, y), (xx, yy), c=c, w=2)
    return out
def seedling(x, y=160, c=S): return ln((x, y), (x, y - 16), c=c) + path('M%.1f %.1f q-12 -2 -12 -12 q12 0 12 12 M%.1f %.1f q10 -2 12 -10 q-11 -1 -12 10' % (x, y - 12, x, y - 16), c, 2.4)
def crates(x, y=160, c=K, a=G, n=2):
    out = ''
    for i in range(n):
        out += rect(x + i * 26, y - 18, 24, 18, c, 2.4) + ''.join(circ(x + i * 26 + 6 + j * 6, y - 21, 3.4, a, 2) for j in range(3))
    return out
def stall(x, w, y=160, c=K, a=G, cover=S):
    out = ln((x, y), (x, y - 44), c=c) + ln((x + w, y), (x + w, y - 44), c=c) + path('M%.1f %.1f L%.1f %.1f L%.1f %.1f L%.1f %.1f z' % (x - 6, y - 44, x + 6, y - 58, x + w - 6, y - 58, x + w + 6, y - 44), cover)
    out += rect(x + 2, y - 22, w - 4, 10, c, 2.4) + ''.join(circ(x + 8 + j * (w - 16) / 3, y - 25, 3.4, a, 2) for j in range(4))
    return out
def train(x, w, y=150, c=K, a=S):
    out = rect(x, y - 26, w, 26, c, W, 6) + windows(x + 4, y - 22, w - 8, 12, 4, 1, a, 10, 7)
    out += ln((x - 10, y + 8), (x + w + 10, y + 8), c=c, w=2) + ''.join(ln((x - 4 + i * 14, y + 4), (x - 4 + i * 14, y + 12), c=G, w=2) for i in range(int(w / 14) + 2))
    return out
def river(x0, x1, y, c=S): return ''.join(path('M%.1f %.1f q15 -6 30 0 t30 0 t30 0 t30 0 t30 0' % (x0, y + k * 9), c, 2.4) for k in range(2))
def gate(x, y=160, c=K, a=G): return ln((x, y), (x, y - 50), c=c) + ln((x + 40, y), (x + 40, y - 50), c=c) + path('M%.1f %.1f q20 -16 40 0' % (x, y - 50), a)
def tower(x, w, h, y=160, c=K, a=S, cols=3):
    out = rect(x, y - h, w, h, c)
    for i in range(1, cols): out += ln((x + w * i / cols, y - h + 4), (x + w * i / cols, y - 4), c=a, w=1.8)
    for j in range(1, int(h / 16)): out += ln((x + 3, y - h + j * 16), (x + w - 3, y - h + j * 16), c=a, w=1.8)
    return out
def sign(x, y=160, c=K, a=G): return ln((x, y), (x, y - 44), c=c) + rect(x - 2, y - 62, 34, 22, a, 2.6) + path('M%.1f %.1f l8 -7 l8 7 v8 h-16z' % (x + 7, y - 47), c, 2)
def crane(x, y=160, c=G): return ln((x, y), (x, y - 110), c=c) + ln((x - 20, y - 104), (x + 60, y - 104), c=c) + ln((x, y - 122), (x - 20, y - 104), c=c, w=2) + ln((x, y - 122), (x + 60, y - 104), c=c, w=2) + ln((x + 46, y - 104), (x + 46, y - 80), c=c, w=2)
def link(x0, y0, x1, y1, c=S): return ln((x0, y0), (x1, y1), c=c, dash='6 6')


def svg(body): return '<svg viewBox="0 0 240 180" fill="none" stroke-linecap="round" stroke-linejoin="round" xmlns="http://www.w3.org/2000/svg">%s</svg>' % body


GROUPS = [
 ('1_municipalities', 'הרשויות המקומיות', 'חלופה 1', [
   ('מרכז אזרחי משותף', 'ספרייה ותרבות, מרכז בריאות, ספורט, מרכזי נוער וקשישים', '24%',
    ground(10, 230) + civic(80, 80, 56) + books(30) + ball(184, 147) + person(206, s=.8) + tree(226, s=.55)),
   ('דיור', 'בניינים של 4–5 קומות · כ־5,100 דירות (הערכה)', '22%',
    ground(10, 230) + block(40, 52, 96, 3, 5) + block(98, 44, 70, 2, 4, c=S) + house(150, 40, 34) + tree(208, s=.8)),
   ('תעסוקה ושירותים עירוניים', 'תחנת כיבוי, מחסן עירוני, נקודת מחזור, משרדים ואולמות מלאכה', '20%',
    ground(10, 230) + sawtooth(26, 96, 60) + rect(44, 120, 24, 40, K, 2.4) + rect(84, 120, 24, 40, K, 2.4) + roller(132, 52, 54) + recycle(208, 132)),
   ('פארקים שכונתיים', 'שני פארקים, על הרצועה הירוקה', '8%',
    ground(10, 230) + tree(46, s=1.1) + tree(190, s=.9) + bench(98) + bush(150) + person(160, s=.85) + link(10, 172, 230, 172)),
   ('חזית מעורבת', 'חנויות למטה, דירות למעלה', '6%',
    ground(10, 230) + shop(50, 110, 110, upper=3, ucols=4) + tree(196, s=.8)),
   ('כיכר אזרחית', 'מקום מפגש מרכזי לכל העיירות', '2%',
    plaza(20, 220) + fountain(120, 150) + person(58, 150, .75) + person(180, 150, .75, walk=False) + tree(30, 144, .55) + tree(212, 144, .55)),
 ]),
 ('2_residents', 'התושבים', 'חלופה 2', [
   ('דיור בר־השגה', 'דירות להשכרה וקואופרטיבים · 4–5 קומות · כ־7,000 דירות (הערכה)', '35%',
    ground(10, 230) + block(30, 56, 92, 3, 5) + block(94, 50, 74, 3, 4, c=S) + key(166, 96) + person(190, s=.85) + person(214, s=.75, walk=False)),
   ('פארק מרכזי על הרצועה הירוקה', 'ושני פארקים קטנים', '16%',
    ground(10, 230) + tree(40, s=1.2) + tree(92, s=.8) + tree(208, s=1.0) + bench(128) + person(170, s=.8)),
   ('סדנאות ועסקים קטנים', 'יחידות קטנות לעבודה ולמלאכה', '13%',
    ground(10, 230) + roller(24, 58, 58) + roller(86, 58, 58) + roller(148, 58, 58) + gear(200, 74)),
   ('מבני ציבור מקומיים', 'בית ספר יסודי ותיכון, מרכז בריאות, מרכז קהילתי וספרייה, ספורט', '9%',
    ground(10, 230) + school(24, 96, 58) + cross_bldg(140, 56, 64) + ball(212, 144, 10)),
   ('חנויות קטנות ובתי קפה', 'חזית מעורבת: מסחר למטה, דירות למעלה', '8%',
    ground(10, 230) + shop(30, 100, 104, upper=3, ucols=4) + path('M150 112 L196 112 L182 98 L164 98 z', G, 2.6) + ln((173, 112), (173, 160)) + ln((158, 138), (188, 138)) + ln((162, 138), (160, 160), w=2) + ln((184, 138), (186, 160), w=2) + person(214, s=.8)),
   ('כיכר שכונתית', 'מקום קטן למפגש ליד הבית', '1.5%',
    plaza(30, 210) + tree(70, 148, .7) + bench(110, 150) + person(176, 150, .8) + person(196, 150, .65, walk=False)),
 ]),
 ('3_farmers', 'החקלאים', 'חלופה 3', [
   ('אדמה חקלאית ובתי חקלאים', 'שדות ומטעים, בתים בין החלקות, תעלות השקיה ודרכי עפר (לבדיקה)', '36%',
    field(10, 160) + house(166, 42, 36) + tree(222, s=.55) + sun(50, 42)),
   ('בית ספר חקלאי', 'חממות, שדות ניסוי וכיתות; ולידו מבני ציבור: מרכז בריאות, מרכז קהילתי, ספורט', '25%',
    ground(10, 230) + greenhouse(24, 90, 70) + school(132, 74, 50) + seedling(220)),
   ('פארק ליד השער לנהר', 'עם הרצועה הירוקה', '12%',
    ground(10, 230, 150) + gate(30, 150) + tree(110, 150, .9) + tree(200, 150, .8) + person(150, 150, .8) + river(30, 210, 166)),
   ('חנויות לתוצרת מקומית', 'חזית מעורבת: חנויות למטה, דירות למעלה', '6%',
    ground(10, 230) + shop(30, 100, 104, upper=3, ucols=4) + crates(148) + crates(160, 142, n=1) + person(214, s=.8)),
   ('מרכז מזון־חקלאי', 'קואופרטיב, בית אריזה, אולם שוק וקירור ליד הרכבת', '2.4%',
    ground(10, 230, 160) + sawtooth(20, 90, 54) + rect(40, 126, 30, 34, K, 2.4) + crates(122) + train(130, 92, 112)),
   ('כיכר השוק', 'שוק איכרים שבועי', '1.8%',
    plaza(14, 226) + stall(34, 56, 150) + stall(110, 56, 150) + person(196, 150, .75) + person(212, 150, .65, walk=False)),
 ]),
 ('4_investors', 'המשקיעים', 'חלופה 4', [
   ('דיור למכירה ולהשכרה', 'בלוקים עם חצר פנימית · 6–7 קומות · כ־13,100 דירות עם רחוב הקניות (הערכה)', '41%',
    ground(10, 230) + block(30, 64, 118, 4, 7) + block(100, 54, 100, 3, 6, c=S) + crane(170, 160) + sign(204)),
   ('רחוב קניות', 'שתי שורות: חנויות ומשרדים למטה, דירות למעלה', '20%',
    path('M80 160 L106 122 M160 160 L134 122', S, 2.4) + shop(14, 62, 92, upper=2) + shop(164, 62, 92, upper=2) + person(120, 150, .7) + ground(10, 230)),
   ('פארק עסקים', 'משרדים ליד הרכבת, אולמות תצוגה ותעשייה קלה', '12%',
    ground(10, 230) + tower(18, 38, 116) + tower(62, 30, 84, a=G) + sawtooth(100, 58, 44) + train(166, 62, 152)),
   ('עתודה ציבורית', 'בית ספר, מרכז בריאות, אולם ספורט (השטחים הנדרשים בחוק – לבדיקה)', '6%',
    ground(10, 230) + school(24, 90, 54) + cross_bldg(130, 50, 58) + ball(208, 144, 10)),
   ('פארקים קטנים', 'שני פארקים', '2.2%',
    ground(60, 180) + tree(90, s=.8) + bench(116) + tree(166, s=.7)),
   ('כיכר מרכזית', 'כיכר ליד רחוב הקניות', '2.1%',
    tower(20, 34, 100, 142) + tower(186, 34, 86, 142) + plaza(40, 200) + fountain(120, 150) + person(70, 150, .7) + person(170, 150, .7, walk=False)),
 ]),
]

CSS = '''@font-face{font-family:PlexHe;src:url("%(f)s/ibm-plex-sans-hebrew-hebrew-400-normal.woff2");font-weight:400}
@font-face{font-family:PlexHe;src:url("%(f)s/ibm-plex-sans-hebrew-hebrew-500-normal.woff2");font-weight:500}
@font-face{font-family:PlexHe;src:url("%(f)s/ibm-plex-sans-hebrew-hebrew-600-normal.woff2");font-weight:600}
*{box-sizing:border-box;margin:0}
body{width:1600px;height:1000px;position:relative;background:#fff;font-family:PlexHe,sans-serif;color:#2a2620;direction:rtl;padding:54px 70px}
h1{font-size:40px;font-weight:600;color:%(r)s;letter-spacing:.5px}
h1 span{font-weight:400;color:#8a8278;font-size:28px;margin-inline-start:14px}
.sub{font-size:19px;color:#6e6862;margin-top:8px}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:26px 40px;margin-top:34px}
.c{position:relative;text-align:center;padding:10px 10px 0}
.c svg{width:330px;height:248px}
.n{position:absolute;top:6px;right:18px;width:34px;height:34px;border-radius:50%%;border:2px solid #3b3a2a;font-size:18px;font-weight:600;line-height:30px;text-align:center}
.c.top .n{background:%(r)s;border-color:%(r)s;color:#fff}
.tag{position:absolute;top:12px;left:18px;font-size:15px;font-weight:600;color:%(r)s;border:1.5px solid %(r)s;border-radius:14px;padding:1px 12px}
.t{font-size:25px;font-weight:600;margin-top:4px}
.p{font-size:22px;font-weight:600;color:#b08f55;direction:ltr;unicode-bidi:isolate;margin-right:12px}
.d{font-size:16px;color:#6e6862;margin-top:5px;line-height:1.35;padding:0 14px}
.foot{position:absolute;bottom:30px;right:70px;left:70px;font-size:14px;color:#8a8278}
'''
for key, name, alt, items in GROUPS:
    cells = ''
    for i, (t, d, p, body) in enumerate(items):
        cells += '<div class="c%s"><div class="n">%d</div>%s%s<div class="t">%s<span class="p">%s</span></div><div class="d">%s</div></div>' % (
            ' top' if i == 0 else '', i + 1, '<div class="tag">מה שהם הכי מבקשים</div>' if i == 0 else '', svg(body), t, p, d)
    html = '<!doctype html><html lang="he" dir="rtl"><head><meta charset="utf-8"><style>%s</style></head><body>' % (CSS % {'f': 'file://' + os.path.abspath(FONTS), 'r': R})
    html += '<h1>מה %s רוצים<span>%s</span></h1>' % (name, alt)
    html += '<div class="sub">לפי סדר החשיבות: כמה מכל שימוש תופס משטח התכנון (<span dir="ltr">1.69 km²</span>), לפי מאזן שימושי הקרקע של התוכנית</div>'
    html += '<div class="grid">%s</div>' % cells
    html += '<div class="foot">האחוזים: מאזן שימושי הקרקע בגיליון התוכנית של החלופה. מספרי הדירות הם הערכה. איורים סכמטיים, לא תכנון.</div></body></html>'
    open(os.path.join(OUT, 'icons_%s.html' % key), 'w', encoding='utf-8').write(html)
    print(key, len(items))
