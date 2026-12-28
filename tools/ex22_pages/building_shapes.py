"""Unit 03: building shapes to choose from, for each use of alternative 1 (owner, 28 Dec 2026: "agree on the shape of the buildings"). Every drawing is the same piece of land, 100 x 80 m, at the same scale; A is the shape drawn so far.
Schematic options, not a design. usage: FONT_DIR=<IBM Plex Sans ttf dir> building_shapes.py <out.html>"""
import sys, os, math, base64
FL = 3.3; C, SN = math.cos(math.radians(30)), math.sin(math.radians(30)) * .92; K = 3.35
RED, INK = '#992B2A', '#29100C'; COL = {'off': '#A9C0CB', 'home': '#DDB8A8', 'lab': '#C3D3DB', 'stu': '#C78E7E', 'uni': '#D9B872'}
def mix(a, b, t): f = lambda c: [int(c[i:i + 2], 16) for i in (1, 3, 5)]; return '#%02x%02x%02x' % tuple(round(p + (q - p) * t) for p, q in zip(f(a), f(b)))
OX, OY = 318, 492
def P(x, y, z=0): return OX + (x - y) * C * K - 30, OY - (x + y) * SN * K - z * K
def pg(pts, c, st='', w=.7): return '<path d="M%sZ" fill="%s" %s/>' % ('L'.join('%.1f %.1f' % P(*p) for p in pts), c, 'stroke="%s" stroke-width="%s" stroke-linejoin="round"' % (st or c, w))
def flat(x0, y0, x1, y1, c): return pg([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], c)
def box_(b):                                                                                              # x0, y0, x1, y1, floor from, floor to, use, sides of the ground floor open to the public
    x0, y0, x1, y1, f0, f1, u, op = b; z0, z1 = f0 * FL, f1 * FL; c = COL[u]; L, R, T = mix(c, INK, .20), mix(c, INK, .07), mix(c, '#FFFFFF', .45); o = pg([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], T)
    for side, col, ln, at in (('x', L, y1 - y0, lambda s, z: (x0, y0 + s, z)), ('y', R, x1 - x0, lambda s, z: (x0 + s, y0, z))):
        o += pg([at(0, z0), at(ln, z0), at(ln, z1), at(0, z1)], col); big = u in ('lab',)
        for f in range(int(f0), int(f1)):
            z = f * FL
            if f == 0 and side in op: o += pg([at(0, .0), at(ln, .0), at(ln, 3.0), at(0, 3.0)], RED if side == 'y' else mix(RED, INK, .28)); continue
            n = max(1, int((ln - 1.2) // (6 if big else 3.6))); st = ln / n; w = st * (.72 if big else .46)
            for i in range(n): s = i * st + (st - w) / 2; o += '<path d="M%sZ" fill="%s"/>' % ('L'.join('%.1f %.1f' % P(*at(s + a, z + h)) for a, h in ((0, .9), (w, .9), (w, 2.6), (0, 2.6))), mix(col, '#3B4A55', .55))
    return o
def tree(x, y, r=2.6): (a, b), c = P(x, y, 4.2), '#7E8B4E'; g = P(x, y); return '<path d="M%.1f %.1fL%.1f %.1f" stroke="#6b5a45" stroke-width="1.4"/><circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/><circle cx="%.1f" cy="%.1f" r="%.1f" fill="#A3AE74"/>' % (*g, a, b, a, b, r * K, c, a - r, b - r * 1.1, r * K * .55)
def order(items):                                                                                         # far first; boxes that stand on others after them
    out = []; it = list(items)
    def before(a, b):                                                                                     # a must be drawn before b
        if a[4] >= b[5] : return False
        if b[4] >= a[5] and a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]: return True
        return a[0] >= b[2] or a[1] >= b[3]
    while it:
        k = next((i for i, a in enumerate(it) if not any(before(b, a) and not before(a, b) for j, b in enumerate(it) if j != i)), 0); out.append(it.pop(k))
    return out
t_ = lambda x, y: (x - .5, y - .5, x + .5, y + .5, 0, 1.5, 'tree', '')
def scene(front, bs, ground, trees):
    o = flat(-6, -26, 106, 86, '#F1EEE6'); g = {'street': '#D9BDB5', 'road': '#DAD6CC', 'fields': '#DDD8AE', 'garden': '#C9CFA6'}[front]; o += flat(-6, -26, 106, -6, g)
    if front == 'fields': o += ''.join('<path d="M%.1f %.1fL%.1f %.1f" stroke="#C4BD84" stroke-width="1.6"/>' % (*P(-6, y), *P(106, y)) for y in range(-24, -6, 3))
    if front == 'street': o += flat(-6, -21, 106, -13, RED) + ''.join('<circle cx="%.1f" cy="%.1f" r="2.2" fill="#fff"/>' % P(x, -17) for x in range(-2, 106, 6))
    o += flat(0, 0, 100, 80, '#E7E2D6') + ''.join(flat(*q) for q in ground); L = [tuple(b) for b in bs] + [t_(*q) for q in trees] + ([t_(x, -9) for x in range(4, 100, 12)] if front == 'street' else [])
    return o + ''.join(tree(b[0] + .5, b[1] + .5) if b[6] == 'tree' else box_(b) for b in order(L))
G = '#B9C08C'
def bars(u, l, d, fl, ys, xs, op=''): return [(x, y, x + l, y + d, 0, f, u, op) for y, f in zip(ys, fl) for x in xs]
USE = [('1', 'Offices, shops below', 'on the main street', 'street', [
   ('Rows', '', bars('off', 45, 18, (5, 4, 3), (0, 31, 62), (0, 55), 'y'), [], [(50, 24), (20, 56), (76, 56)]),
   ('U around a garden', '', [(0, 0, 44, 18, 0, 5, 'off', 'y'), (56, 0, 100, 18, 0, 5, 'off', 'y'), (44, 0, 56, 18, 2, 5, 'off', ''), (0, 18, 16, 72, 0, 4, 'off', ''), (84, 18, 100, 72, 0, 3, 'off', '')], [(20, 22, 80, 80, G)], [(32, 34), (50, 48), (68, 34), (34, 62), (66, 64), (50, 74)]),
   ('Towers on a base', '', [(0, 0, 100, 60, 0, 1, 'off', 'xy'), (4, 4, 24, 52, 1, 5, 'off', ''), (40, 4, 60, 52, 1, 5, 'off', ''), (76, 4, 96, 52, 1, 5, 'off', '')], [(0, 64, 100, 80, G)], [(12, 72), (36, 72), (60, 72), (84, 72)])]),
  ('2', 'Homes', 'beside Churriana and Armilla', 'road', [
   ('Rows', '', bars('home', 42, 13, (3, 3, 3), (0, 33, 66), (2, 56), 'y'), [], [(24, 23), (76, 23), (24, 56), (76, 56)]),
   ('Block around a yard', '', [(2, 2, 98, 14, 0, 3, 'home', 'y'), (2, 14, 14, 66, 0, 3, 'home', ''), (86, 14, 98, 66, 0, 3, 'home', ''), (2, 66, 42, 78, 0, 2, 'home', ''), (58, 66, 98, 78, 0, 2, 'home', '')], [(18, 18, 82, 62, G)], [(30, 28), (50, 36), (70, 28), (32, 52), (68, 52)]),
   ('Row houses', '', [(x, y, x + 6.6, y + 11, 0, 2, 'home', '') for y in (2, 34, 66) for x in [2 + 8.1 * i for i in range(12)]], [(2, 14, 98, 24, G), (2, 46, 98, 56, G)], [(12, 19), (44, 19), (76, 19), (28, 51), (60, 51), (92, 51)])]),
  ('3', 'Labs', 'behind the offices', 'garden', [
   ('Separate boxes', '', bars('lab', 44, 32, (2, 2), (2, 46), (2, 54)), [], [(50, 40)]),
   ('Comb with test yards', '', [(0, 0, 100, 14, 0, 3, 'lab', ''), (4, 14, 24, 72, 0, 2, 'lab', ''), (40, 14, 60, 72, 0, 2, 'lab', ''), (76, 14, 96, 72, 0, 2, 'lab', '')], [(26, 18, 38, 78, '#DDD8AE'), (62, 18, 74, 78, '#DDD8AE')], []),
   ('One big house', '', [(4, 4, 96, 18, 0, 2, 'lab', ''), (4, 58, 96, 72, 0, 2, 'lab', ''), (4, 18, 22, 58, 0, 2, 'lab', ''), (41, 18, 59, 58, 0, 2, 'lab', ''), (78, 18, 96, 58, 0, 2, 'lab', '')], [(22, 18, 41, 58, G), (59, 18, 78, 58, G)], [(31, 38), (68, 38)])]),
  ('4', 'Student homes', 'beside the south field', 'fields', [
   ('Rows', '', bars('stu', 44, 14, (3, 3, 3), (0, 33, 66), (2, 54), 'y'), [], [(24, 24), (76, 24), (24, 57), (76, 57)]),
   ('Fingers to the field', '', [(0, 62, 100, 76, 0, 3, 'stu', ''), (0, 14, 14, 62, 0, 3, 'stu', 'y'), (43, 14, 57, 62, 0, 3, 'stu', 'y'), (86, 14, 100, 62, 0, 3, 'stu', 'y')], [(16, 4, 41, 60, G), (59, 4, 84, 60, G)], [(28, 18), (28, 44), (72, 18), (72, 44)]),
   ('Small houses', '', [(x, y, x + 17, y + 17, 0, 3, 'stu', '') for x, y in ((4, 6), (36, 2), (70, 8), (14, 34), (50, 32), (82, 38), (2, 60), (34, 60), (66, 62))], [], [(28, 28), (62, 24), (26, 56), (92, 30)])]),
  ('5', 'University', 'between the street and the fields', 'fields', [
   ('Rows', '', bars('uni', 62, 22, (3, 3), (4, 50), (19,)), [], [(10, 38), (50, 38), (90, 38)]),
   ('Around a square', '', [(0, 60, 100, 80, 0, 3, 'uni', 'y'), (0, 12, 18, 60, 0, 3, 'uni', ''), (82, 12, 100, 60, 0, 2, 'uni', '')], [(18, 0, 82, 60, '#F6F3EC'), (26, 6, 74, 20, G)], [(32, 12), (44, 12), (56, 12), (68, 12)]),
   ('Closed block', '', [(4, 4, 96, 20, 0, 3, 'uni', ''), (4, 60, 96, 76, 0, 3, 'uni', ''), (4, 20, 20, 60, 0, 3, 'uni', ''), (80, 20, 96, 60, 0, 3, 'uni', '')], [(20, 20, 80, 60, G)], [(34, 32), (50, 44), (66, 32)])])]
WHY = {('1', 0): 'Backs and fronts look the same.', ('1', 1): 'Shops on the street, a quiet garden behind, a gate through the middle.', ('1', 2): 'Most floor space. Looks heavy beside two-floor towns.',
  ('2', 0): 'Open land between the rows belongs to nobody.', ('2', 1): 'Shops on the road, a yard for the neighbours, open to the fields.', ('2', 2): 'Like the old houses. Fits few homes.',
  ('3', 0): 'Easy to build, no place to work outside.', ('3', 1): 'Offices in front, halls behind, test plots between the halls.', ('3', 2): 'Everything under one roof. Hard to build in stages.',
  ('4', 0): 'Only the first row sees the field.', ('4', 1): 'All yards open to the field, cafés at the ends.', ('4', 2): 'Light on all sides. Many stairs, little shared space.',
  ('5', 0): 'No centre to meet in.', ('5', 1): 'One square, open to the fields, where people meet.', ('5', 2): 'The square is hidden inside.'}
cells = ''; print('floor space per m2 of land (100 x 80 m)')
for r in range(3):
    for u in USE:
        n, t, w, fr, op = u; nm, _, bs, gr, tr = op[r]; far = sum((b[2] - b[0]) * (b[3] - b[1]) * (b[5] - b[4]) for b in bs) / 8000; fl = sorted({int(b[5]) for b in bs}); print(n, 'ABC'[r], nm, round(far, 2), fl)
        cells += '<div class="c%s"><svg viewBox="14 146 664 398">%s</svg><h3><b>%s%s</b>%s%s</h3><p>%s</p><small>%s floors · %.1f m² of floor per m² of land</small></div>' % (' on' if r == 1 else '', scene(fr, bs, gr, tr), n, 'ABC'[r], nm, '<i>my pick</i>' if r == 1 else '', WHY[(n, r)], '%d' % fl[0] if len(fl) == 1 else '%d to %d' % (fl[0], fl[-1]), far)
ff = ''.join('@font-face{font-family:P;font-weight:%d;src:url(data:font/ttf;base64,%s)}' % (w, base64.b64encode(open(os.path.join(os.environ['FONT_DIR'], 'IBMPlexSans-%s.ttf' % n), 'rb').read()).decode()) for w, n in ((400, 'Regular'), (600, 'SemiBold')))
css = ff + '''*{box-sizing:border-box;margin:0}body{width:3364px;height:2376px;background:#fff;color:#29100C;font-family:P;padding:70px 80px 40px;display:flex;flex-direction:column}
.top{display:flex;justify-content:space-between;align-items:baseline;border-bottom:3px solid #29100C;padding-bottom:18px}h1{font-size:70px}.top span{font-size:32px}
main{flex:1;display:grid;grid-template-columns:repeat(5,1fr);grid-template-rows:auto repeat(3,auto);align-content:space-between;gap:16px 22px;padding-top:22px}h2{font-size:38px;line-height:1.15}h2 b{color:#992B2A;margin-right:14px}h2 em{display:block;font-style:normal;font-weight:400;font-size:27px;color:#5d534a;padding-left:36px}
.c1,.c{padding:22px 16px 18px;border-radius:0;border:3px solid transparent}.c.on{border-color:#992B2A}svg{display:block;width:100%;height:352px}h3{font-size:33px;font-weight:600;display:flex;align-items:baseline;gap:14px}h3 b{color:#992B2A}h3 i{margin-left:auto;font-style:normal;font-size:24px;color:#992B2A;font-weight:600}
p{font-size:26px;line-height:1.28;min-height:67px;margin-top:3px}small{font-size:22px;color:#5d534a}'''
open(sys.argv[1], 'w').write('<!doctype html><html lang="en"><meta charset="utf-8"><style>%s</style><body><div class="top"><h1>Building shapes</h1><span>Alternative 1 · each drawing is the same land, 100 × 80 m</span></div><main>%s%s</main></body></html>' % (css, ''.join('<h2><b>%s</b>%s<em>%s</em></h2>' % (u[0], u[1], u[2]) for u in USE), cells))
