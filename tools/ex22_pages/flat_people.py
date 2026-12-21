"""Flat illustrated people, bikes, a tram, a plane, trees and small icons for the Ex 2.2 principle boards.
Drawn here from simple shapes in the faceless flat style of architectural figure packs (owner, 21 Dec 2026, sent such packs
as the look to follow). Nothing is traced or copied from those packs; they may be licensed, so we draw our own.
Every function returns an SVG fragment. Figures stand with their feet at (x, y); an adult is ~100 units tall at s=1.
Skin and hair tones exist for the drawings only; clothes use the atlas palette."""
import math

RED, CREAM, LIGHTBLUE, CHART, KHAKI, OLIVE, OXBLOOD, BURG, INK = '#992B2A', '#E5E3DA', '#A9C0CB', '#BFB065', '#A49250', '#53461C', '#5A1D22', '#74362D', '#29100C'
PAPER, INK3, REDTINT, BLUEDEEP, BLUEPALE, KHAKIPALE = '#F6F5F0', '#6F625B', '#E6CBC3', '#4F6E80', '#C9D8DF', '#D6CDA6'
GREEN, GREEN2 = '#7E8B4A', '#97A15A'
SKIN = ['#E8C1A5', '#C99273', '#93624A', '#F2D5C0', '#AC7656', '#6E4634']
HAIR = [INK, '#3B2A20', BURG, CHART, OXBLOOD, '#8A8478']
SHOE = '#2B211D'

def _g(x, y, s, flip, body):
    return '<g transform="translate(%.1f %.1f) scale(%s,%s)">%s</g>' % (x, y, -s if flip else s, s, body)
def _poly(pts, fill, extra=''):
    return '<path d="M%s Z" fill="%s" %s/>' % (' L'.join('%.1f,%.1f' % p for p in pts), fill, extra)
def limb(pts, w0, w1, fill):
    """a tapered limb through 2–3 points, as one filled polygon"""
    L, R = [], []
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        a = pts[min(i + 1, n - 1)]; b = pts[max(i - 1, 0)]
        dx, dy = a[0] - b[0], a[1] - b[1]; d = math.hypot(dx, dy) or 1
        w = (w0 + (w1 - w0) * i / (n - 1)) / 2; nx, ny = -dy / d * w, dx / d * w
        L.append((x + nx, y + ny)); R.append((x - nx, y - ny))
    return _poly(L + R[::-1], fill, 'stroke="%s" stroke-width=".6" stroke-linejoin="round"' % fill)
def _circle(x, y, r, fill, extra=''):
    return '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" %s/>' % (x, y, r, fill, extra)
def _shoe(x, y, flip=False):
    return '<path d="M%.1f,%.1f q0,-4.5 4,-4.5 l%s,1.5 q2.5,.8 2.5,3 Z" fill="%s"/>' % (x - 4, y, '4' if not flip else '4', SHOE)

def head(cx, cy, skin, hair, style='short', tilt=0):
    s = ['<g transform="rotate(%s %.1f %.1f)">' % (tilt, cx, cy)]
    if style == 'long':
        s.append(_poly([(cx - 7.5, cy - 2), (cx - 9.5, cy + 15), (cx - 1, cy + 13), (cx + 1, cy + 3)], hair))
    s.append('<rect x="%.1f" y="%.1f" width="4.6" height="7" fill="%s"/>' % (cx - 2.6, cy + 4, skin))
    s.append('<ellipse cx="%.1f" cy="%.1f" rx="6.6" ry="7.6" fill="%s"/>' % (cx, cy, skin))
    if style == 'bald':
        s.append('<path d="M%.1f,%.1f a6.6,7.6 0 0 1 2,-6 q-2,4 -1.5,8 Z" fill="%s"/>' % (cx - 6.5, cy + 1, hair))
    else:
        s.append('<path d="M%.1f,%.1f A6.9,7.9 0 0 1 %.1f,%.1f Q%.1f,%.1f %.1f,%.1f Q%.1f,%.1f %.1f,%.1f Z" fill="%s"/>' % (
            cx - 6.9, cy + 1, cx + 6.6, cy - 3, cx + 2, cy - 6, cx - 1, cy - 4, cx - 3, cy - 1, cx - 6.9, cy + 3, hair))
    if style == 'bun': s.append(_circle(cx - 5.5, cy - 7, 3.6, hair))
    if style == 'cap': s.append('<path d="M%.1f,%.1f A6.9,7 0 0 1 %.1f,%.1f L%.1f,%.1f Z" fill="%s"/>' % (cx - 7, cy - 1, cx + 6.8, cy - 2, cx + 12, cy - 1, hair))
    return ''.join(s) + '</g>'

def person(x, y, s=1.0, flip=False, pose='walk', top=BLUEDEEP, bottom=INK, skin=0, hair=0, hs='short',
           dress=False, coat=None, bag=None, phone=False, cup=False, cane=False):
    """pose: walk · stand · run · sit (sitting on a seat 40 units high) · push (pushing something ahead)"""
    sk, hr = SKIN[skin % 6], HAIR[hair % 6]; b = []
    if pose == 'sit':
        b.append(limb([(-3, -42), (15, -41), (16, -4)], 10, 7, bottom if not dress else sk))
        b.append(limb([(1, -43), (18, -44), (21, -5)], 10, 7, bottom if not dress else sk))
        b += [_shoe(17, -1), _shoe(22, -2)]
        if dress: b.append(_poly([(-8, -64), (7, -64), (20, -46), (18, -36), (-6, -38)], top))
        b.append(_poly([(-8, -76), (7, -76), (6, -42), (-8, -42)], top))
        b.append(limb([(4, -73), (10, -58), (16, -50)], 5.5, 4.5, top) + _circle(16.5, -49, 2.6, sk))
        b.append(head(1, -85, sk, hr, hs))
        return _g(x, y, s, flip, ''.join(b))
    if pose == 'walk':  bl, fl = [(-1, -50), (-6, -26), (-13, -4)], [(2, -50), (7, -26), (12, -4)]
    elif pose == 'run': bl, fl = [(-1, -50), (-13, -34), (-21, -18)], [(2, -50), (14, -38), (12, -14)]
    elif pose == 'push': bl, fl = [(-1, -50), (-7, -26), (-14, -4)], [(2, -50), (6, -26), (9, -4)]
    else:               bl, fl = [(-3, -50), (-3.5, -26), (-4, -4)], [(3, -50), (3.5, -26), (4, -4)]
    legc = sk if dress else bottom
    b.append(limb(bl, 10, 6.5, legc)); b.append(limb(fl, 10, 6.5, legc))
    b += [_shoe(bl[-1][0] + 1, bl[-1][1] + 3), _shoe(fl[-1][0] + 2, fl[-1][1] + 3)]
    lean = {'run': 8, 'push': 6}.get(pose, 0)
    up = []
    # back arm
    if pose == 'run': ba = [(-3, -81), (-12, -70), (-8, -60)]
    elif pose == 'walk': ba = [(-3, -81), (-8, -68), (-12, -57)]
    else: ba = [(-4, -81), (-6, -67), (-6, -55)]
    up.append(limb(ba, 6, 5, top if not coat else coat) + _circle(ba[-1][0], ba[-1][1] + 1, 2.6, sk))
    if dress: up.append(_poly([(-8, -60), (8, -60), (13, -28), (-12, -28)], top))
    up.append(_poly([(-8, -84), (8, -84), (7.5, -50), (-7.5, -50)], top))
    if coat: up.append(_poly([(-9, -85), (9, -85), (11, -34), (2, -34), (1, -70), (-1, -70), (-2, -34), (-11, -34)], coat))
    # front arm
    if phone: fa = [(5, -81), (10, -70), (5, -88)]
    elif cup: fa = [(5, -81), (9, -68), (15, -64)]
    elif pose == 'run': fa = [(5, -81), (14, -72), (18, -80)]
    elif pose == 'push': fa = [(5, -81), (14, -70), (24, -64)]
    elif pose == 'walk': fa = [(5, -81), (10, -68), (13, -56)]
    else: fa = [(5, -81), (7, -67), (7, -55)]
    up.append(limb(fa, 6, 5, top if not coat else coat) + _circle(fa[-1][0], fa[-1][1] + 1, 2.6, sk))
    if phone: up.append('<rect x="%.1f" y="%.1f" width="3.5" height="7" rx="1" fill="%s"/>' % (fa[-1][0] - 1, fa[-1][1] - 4, INK))
    if cup: up.append('<rect x="%.1f" y="%.1f" width="5" height="7" rx="1" fill="%s"/>' % (fa[-1][0] - 1, fa[-1][1] - 7, PAPER))
    if bag: up.append('<path d="M%.1f,%.1f l-3,8 h12 l-3,-8 Z" fill="%s"/><path d="M%.1f,%.1f q3,-6 6,0" fill="none" stroke="%s" stroke-width="1.4"/>' % (
        ba[-1][0] - 3, ba[-1][1] + 3, bag, ba[-1][0] - 3, ba[-1][1] + 3, bag))
    up.append(head(1.5, -95, sk, hr, hs, tilt=lean * .6))
    b.append('<g transform="rotate(%s 0 -50)">%s</g>' % (lean, ''.join(up)))
    if cane: b.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="0" stroke="%s" stroke-width="2.2" stroke-linecap="round"/>' % (fa[-1][0], fa[-1][1], fa[-1][0] + 3, INK))
    return _g(x, y, s, flip, ''.join(b))

def child(x, y, s=1.0, flip=False, pose='walk', **k):
    return person(x, y, s * .58, flip, pose, **k)

def stroller(x, y, s=1.0, flip=False, col=INK3, **k):
    """a pram, pushed by a person walking behind it (the person stands at x)"""
    body = ('<g transform="translate(26 0)"><circle cx="0" cy="-6" r="6" fill="none" stroke="%s" stroke-width="2.4"/><circle cx="24" cy="-6" r="6" fill="none" stroke="%s" stroke-width="2.4"/>'
            '<path d="M-2,-14 L22,-14 Q32,-16 32,-30 Q32,-42 18,-44 L2,-44 Q-6,-40 -4,-26 Z" fill="%s"/>'
            '<path d="M2,-44 Q14,-56 30,-36 L22,-36 Z" fill="%s" opacity=".8"/>'
            '<path d="M-2,-26 L-12,-44 L-16,-44" fill="none" stroke="%s" stroke-width="2.4" stroke-linecap="round"/></g>') % (INK, INK, col, col, INK)
    return _g(x, y, s, flip, body) + person(x, y, s, flip, 'push', **k)

def dog(x, y, s=1.0, flip=False, col='#B07A4F'):
    return _g(x, y, s, flip, ('<path d="M-14,-12 Q-14,-20 -6,-21 L8,-21 L13,-28 L19,-28 L22,-23 L17,-20 L15,-12 Z" fill="%s"/>'
                              '<path d="M-13,-12 L-14,0 M-8,-12 L-8,0 M9,-13 L9,0 M14,-13 L15,0" stroke="%s" stroke-width="3" stroke-linecap="round"/>'
                              '<path d="M-14,-19 Q-20,-24 -22,-30" fill="none" stroke="%s" stroke-width="2.6" stroke-linecap="round"/>'
                              '<path d="M14,-28 L13,-33 L17,-29 Z" fill="%s"/>') % (col, col, col, INK))

def wheel(cx, cy, r, tyre=INK, rim=INK3, spokes=10):
    s = ['<circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="%s" stroke-width="%.1f"/>' % (cx, cy, r, tyre, r * .17)]
    for k in range(spokes):
        a = math.pi * k / spokes
        s.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width=".7"/>' % (
            cx + math.cos(a) * r * .9, cy + math.sin(a) * r * .9, cx - math.cos(a) * r * .9, cy - math.sin(a) * r * .9, rim))
    return ''.join(s) + _circle(cx, cy, r * .14, rim)

def cyclist(x, y, s=1.0, flip=False, frame=RED, top=CHART, bottom=BLUEDEEP, skin=0, hair=0, hs='long', tyre=INK, basket=False, backpack=None):
    sk, hr = SKIN[skin % 6], HAIR[hair % 6]
    b = [wheel(-25, -17, 17, tyre), wheel(25, -17, 17, tyre)]
    b.append('<path d="M-25,-17 L-3,-15 L-10,-40 Z M-3,-15 L16,-37 L-10,-40 M16,-37 L25,-17 M16,-37 L18,-46 L13,-47" fill="none" stroke="%s" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>' % frame)
    b.append('<ellipse cx="-11" cy="-42" rx="5" ry="2" fill="%s"/>' % INK + _circle(-3, -15, 4, 'none', 'stroke="%s" stroke-width="1.6"' % INK))
    if basket: b.append('<path d="M18,-48 h12 l-2,10 h-9 Z" fill="none" stroke="%s" stroke-width="1.5"/>' % INK3)
    if hs == 'long': b.append(_poly([(4, -84), (-14, -80), (-20, -72), (-4, -74)], hr))
    b.append(limb([(-10, -46), (4, -38), (1, -12)], 10, 6.5, bottom) + _shoe(3, -9))
    b.append(limb([(-9, -46), (-1, -32), (-8, -21)], 10, 6.5, bottom) + _shoe(-6, -18))
    b.append(_poly([(-14, -47), (-4, -46), (8, -72), (-3, -76)], top))
    if backpack: b.append('<path d="M-6,-74 q-12,2 -12,14 q0,8 8,8 l6,-18 Z" fill="%s"/>' % backpack)
    b.append(limb([(2, -72), (12, -58), (16, -48)], 5.5, 4.5, top) + _circle(16, -47, 2.6, sk))
    b.append(head(4, -84, sk, hr, 'short' if hs == 'long' else hs, tilt=10))
    return _g(x, y, s, flip, ''.join(b))

def tram(x, y, s=1.0, flip=False, body=PAPER, band=BLUEDEEP, glass=LIGHTBLUE, length=250):
    L = length; b = []
    b.append('<line x1="-10" y1="-96" x2="%d" y2="-96" stroke="%s" stroke-width="1.6"/>' % (L + 10, INK3))
    b.append('<path d="M%d,-74 L%d,-86 L%d,-96 M%d,-74 L%d,-86 L%d,-96" fill="none" stroke="%s" stroke-width="2"/>' % (L * .45, L * .40, L * .46, L * .55, L * .60, L * .54, INK3))
    b.append('<rect x="%d" y="-78" width="%d" height="6" rx="2" fill="%s"/>' % (L * .3, L * .4, INK3))
    b.append('<path d="M10,-72 L%d,-72 Q%d,-72 %d,-46 L%d,-14 L0,-14 L0,-50 Q0,-72 10,-72 Z" fill="%s"/>' % (L - 14, L - 2, L, L, body))
    b.append('<rect x="0" y="-30" width="%d" height="8" fill="%s"/>' % (L, band))
    for k, xx in enumerate(range(18, L - 30, 46)):
        if k % 2: b.append('<rect x="%d" y="-62" width="22" height="46" fill="%s"/><line x1="%d" y1="-62" x2="%d" y2="-16" stroke="%s" stroke-width="1.2"/>' % (xx, INK3, xx + 11, xx + 11, body))
        else: b.append('<rect x="%d" y="-62" width="34" height="22" rx="2" fill="%s"/>' % (xx - 6, glass))
    b.append('<path d="M%d,-64 L%d,-64 Q%d,-60 %d,-46 L%d,-46 Z" fill="%s"/>' % (L - 22, L - 12, L - 5, L - 2, L - 22, glass))
    b.append('<rect x="20" y="-14" width="40" height="7" rx="2" fill="%s"/><rect x="%d" y="-14" width="40" height="7" rx="2" fill="%s"/>' % (INK, L - 60, INK))
    return _g(x, y, s, flip, ''.join(b))

def plane(x, y, s=1.0, flip=False, body=PAPER, trim=INK3, on_ground=True):
    b = ['<path d="M-80,-22 Q-84,-32 -70,-34 L60,-34 Q86,-33 92,-24 Q86,-16 60,-15 L-70,-15 Q-80,-16 -80,-22 Z" fill="%s"/>' % body,
         '<path d="M-60,-34 L-76,-62 L-64,-62 L-40,-34 Z" fill="%s"/>' % trim,
         '<path d="M-10,-22 L-30,-2 L-18,-2 L18,-22 Z" fill="%s" opacity=".85"/>' % trim,
         '<path d="M76,-30 L86,-27 L80,-25 Z" fill="%s"/>' % INK3]
    b += ['<circle cx="%d" cy="-27" r="1.6" fill="%s"/>' % (xx, INK3) for xx in range(-50, 60, 9)]
    if on_ground: b.append('<path d="M60,-15 L60,-6 M-20,-15 L-20,-6 M-30,-15 L-30,-6" stroke="%s" stroke-width="2.4"/>' % INK + _circle(60, -4, 4, INK) + _circle(-20, -4, 4, INK) + _circle(-30, -4, 4, INK))
    return _g(x, y, s, flip, ''.join(b))

def tree(x, y, s=1.0, kind='round', k=0):
    c1, c2 = [(GREEN, GREEN2), (OLIVE, GREEN), (GREEN2, CHART), (KHAKI, GREEN2)][k % 4]
    t = '<rect x="-2.4" y="-30" width="4.8" height="30" rx="2" fill="%s"/>' % BURG
    if kind == 'round':
        c = '<circle cx="0" cy="-48" r="20" fill="%s"/><path d="M0,-68 A20,20 0 0 1 20,-48 L0,-48 Z" fill="%s" opacity=".6"/>' % (c1, c2)
    elif kind == 'tall':
        c = '<ellipse cx="0" cy="-58" rx="12" ry="30" fill="%s"/><path d="M0,-88 A12,30 0 0 1 12,-58 L0,-58 Z" fill="%s" opacity=".6"/>' % (c1, c2)
    elif kind == 'cone':
        c = '<path d="M0,-92 Q14,-50 16,-30 L-16,-30 Q-14,-50 0,-92 Z" fill="%s"/><path d="M0,-92 Q14,-50 16,-30 L0,-30 Z" fill="%s" opacity=".6"/>' % (c1, c2)
    else:   # bush
        t = ''; c = '<path d="M-18,0 Q-22,-16 -8,-18 Q-4,-28 8,-22 Q20,-22 18,0 Z" fill="%s"/>' % c1
    return _g(x, y, s, False, t + c)

def bench(x, y, s=1.0, col=BURG):
    return _g(x, y, s, False, '<rect x="-24" y="-40" width="48" height="5" rx="1.5" fill="%s"/><rect x="-24" y="-56" width="48" height="4" rx="1.5" fill="%s"/>'
              '<path d="M-20,-35 V0 M20,-35 V0 M-20,-52 V-40 M20,-52 V-40" stroke="%s" stroke-width="3"/>' % (col, col, INK))

def awning_shop(x, y, w=70, h=70, wall=CREAM, awn=RED, sign=None):
    s = ['<rect x="%.1f" y="%.1f" width="%d" height="%d" fill="%s"/>' % (x, y - h, w, h, wall),
         '<rect x="%.1f" y="%.1f" width="%d" height="%d" fill="%s"/>' % (x + 6, y - h * .55, w * .55, h * .55, LIGHTBLUE),
         '<rect x="%.1f" y="%.1f" width="%d" height="%d" fill="%s"/>' % (x + w * .68, y - h * .55, w * .24, h * .55, INK3)]
    for k in range(5):
        s.append('<path d="M%.1f,%.1f h%.1f l-1,%d h-%.1f Z" fill="%s"/>' % (x + k * w / 5, y - h * .62, w / 5, 10, w / 5 - 2, awn if k % 2 == 0 else PAPER))
    return ''.join(s)

def icon(cx, cy, kind, r=15, bg=BLUEDEEP, fg=PAPER):
    """a small round icon: shops · cafe · health · school · market · play · homes · sport · garden · community · stop"""
    g = {'shops': '<path d="M-6,-3 h12 l-1,10 h-10 Z" fill="%s"/><path d="M-3,-3 q3,-7 6,0" fill="none" stroke="%s" stroke-width="1.6"/>',
         'cafe': '<path d="M-6,-4 h10 v6 q0,5 -5,5 q-5,0 -5,-5 Z" fill="%s"/><path d="M4,-2 q5,0 3,4 q-1,2 -3,1" fill="none" stroke="%s" stroke-width="1.6"/>',
         'health': '<path d="M-2.5,-8 h5 v5.5 h5.5 v5 h-5.5 v5.5 h-5 v-5.5 h-5.5 v-5 h5.5 Z" fill="%s"/>',
         'school': '<path d="M-9,-2 L0,-7 L9,-2 L0,3 Z" fill="%s"/><path d="M-5,0 v5 q5,3 10,0 v-5" fill="none" stroke="%s" stroke-width="1.6"/>',
         'market': '<path d="M-8,-6 h16 l-2,4 h-12 Z M-6,-2 v9 h12 v-9" fill="%s" stroke="%s" stroke-width="1"/>',
         'play': '<path d="M-8,8 L-4,-8 L4,-8 L8,8 M-4,-8 h8" fill="none" stroke="%s" stroke-width="1.8"/><path d="M-1,-8 v8 M1,-8 v8 M-3,0 h6" stroke="%s" stroke-width="1.4"/>',
         'homes': '<path d="M-8,0 L0,-7 L8,0 v8 h-16 Z" fill="%s"/><rect x="-2" y="2" width="4" height="6" fill="%s"/>' % ('%s', bg),
         'sport': '<circle cx="0" cy="0" r="7" fill="none" stroke="%s" stroke-width="1.8"/><path d="M-7,0 h14 M0,-7 q5,7 0,14 M0,-7 q-5,7 0,14" fill="none" stroke="%s" stroke-width="1.2"/>',
         'garden': '<path d="M0,8 v-10 M0,-2 q-7,0 -7,-7 q7,0 7,7 M0,0 q7,0 7,-7 q-7,0 -7,7" fill="%s" stroke="%s" stroke-width="1.4"/>',
         'community': '<circle cx="-4" cy="-3" r="3" fill="%s"/><circle cx="4" cy="-3" r="3" fill="%s"/><path d="M-9,7 q5,-9 10,0 M-1,7 q5,-9 10,0" fill="%s"/>',
         'stop': '<rect x="-6" y="-8" width="12" height="13" rx="3" fill="%s"/><rect x="-4" y="-6" width="8" height="5" fill="%s"/>' % ('%s', bg)}[kind]
    n = g.count('%s')
    return ('<g transform="translate(%.1f %.1f)">' % (cx, cy) + '<circle r="%s" fill="%s" stroke="%s" stroke-width="2.5"/>' % (r, bg, PAPER) +
            '<g transform="scale(%.2f)">%s</g></g>' % (r / 15, g % tuple([fg] * n)))
