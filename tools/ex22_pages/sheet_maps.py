"""The maps of the folded sheet, redrawn in one style and at the size they are printed (owner, 25 Dec 2026).
usage: CEIL=<ceil.npz> CEILW=<ceil_wide.npz> sheet_maps.py <step6.html> <out dir> <images of the InDesign presentation>
Writes r1..r5 (five readings, one frame), towns, deadends, opens (.svg each). Growth, economy, protected land and the towns' built area are
read back from the presentation's own maps (frame found by fitting the planning polygons: 3.535 m a pixel, about +-10 m)."""
import os, sys, cv2
from shapely.geometry import Polygon as _Pg
IMGD = sys.argv[3]
_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'street_layer.py')).read(); _a = 'CX, CY, K2 = 442560, 4109370, .66'; assert _a in _s
exec(_s.replace(_a, 'CX, CY, K2 = 443000, 4109350, .40'))
DEAD, ROWS = list(P), list(ROW); PALE, LINE = '#E6E3DE', '#C4C0BA'
MPX, MX0, MY1 = 3.535, 437622, 4112038
def trace(name, test, close=7, open_=9, least=6000, tol=4):
    im = cv2.cvtColor(cv2.imread(f'{IMGD}/{name}'), cv2.COLOR_BGR2RGB).astype(int); m = test(im[..., 0], im[..., 1], im[..., 2]).astype('uint8')
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(2, (close, close))); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(2, (open_, open_))); m[int(m.shape[0] * .53):, :int(m.shape[1] * .034)] = 0
    m = (cv2.GaussianBlur(m * 255, (0, 0), 2) > 127).astype('uint8'); cs, hi = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); out = []
    if hi is None: return _Pg()
    for i, c in enumerate(cs):
        if hi[0][i][3] < 0 and len(c) > 8:
            g = _Pg(c[:, 0], [cs[j][:, 0] for j in range(len(cs)) if hi[0][j][3] == i and len(cs[j]) > 20]).buffer(0)
            out.append(g)
    from shapely.affinity import affine_transform as af
    g = af(unary_union(out), [MPX, 0, 0, -MPX, MX0, MY1]).simplify(tol); return unary_union([_Pg(q.exterior, [i for i in q.interiors if _Pg(i).area > 45000]) for q in getattr(g, 'geoms', [g]) if q.area > least])      # small holes are the labels of the old map

class Map:
    def __init__(s, name, cx, cy, wm, w, h): s.n, s.w, s.h, s.R = name, w, h, w / wm; s.f = lambda a, b: (w / 2 + (a - cx) * s.R, h / 2 - (b - cy) * s.R); s.o = []; s.box = box(cx - wm / 2 - 60, cy - h / s.R / 2 - 60, cx + wm / 2 + 60, cy + h / s.R / 2 + 60)
    def add(s, *x): s.o += x
    def lines(s, gs, c, w, x=''): s.add(P_([g for g in gs if g.intersects(s.box)], s.f, c, w, x))
    def area(s, g, c, st='', w=0): s.add(poly(g, s.f, c, st, w)) if not g.is_empty else None
    def ground(s, k=1.0, houses=True):
        if houses: s.area(unary_union([b.buffer(0) for b in AB if b.intersects(s.box)]), PALE)
        s.lines(by('service', 'track'), '#E9E6E2', 1.2 * k); s.lines(by(*LOC), '#D5D1CC', 2 * k); s.lines(by(*MAIN), '#B5B0AA', 4.5 * k)
    def base(s, fill='none', w=5, c=INK): s.add('<path d="%sZ" fill="%s" stroke="%s" stroke-width="%s" stroke-linejoin="round"/>' % (D_(base.exterior, s.f), fill, c, w))
    def t(s, x, y, t, size, c=INK, a='middle', halo=8): s.add(text(*s.f(x, y), t, size, c, a, halo=halo))
    def save(s):
        open(os.path.join(OUT, s.n + '.svg'), 'w').write('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-family="Plex,IBM Plex Sans">%s<rect width="%d" height="%d" fill="#FCFCFB"/>%s</svg>' % (s.w, s.h, s.w, s.h, '<style>%s</style>' % font, s.w, s.h, ''.join(s.o))); print(s.n, 'ok')

rd = lambda n: Map(n, 443000, 4109350, 4900, 1000, 1000)
_u = h[h.index('<g id="Metro"'):]; _u = _u[:_u.index('<g id="', 20) if '<g id="' in _u[20:] else None]
# 1 transport: the metro of the present map (Granada line blue, new line red), bus stops, the path round the base
m = rd('r1'); m.ground(1.2)
bus = [tr(q['geometry']) for q in json.load(open('data/vec/bus_stops.json'))['features']]; m.add(''.join('<circle cx="%.1f" cy="%.1f" r="5" fill="#8A8784"/>' % m.f(p.x, p.y) for p in bus if p.within(m.box)))
s_ = m.R / K; m.base('#fff', 0); m.lines(USE, WALK, 10); m.add('<g transform="translate(%.3f %.3f) scale(%.5f)">' % (*m.f(X0, Y1), s_) + re.sub('<text.*?</text>', '', re.sub(r'stroke-width="([\d.]+)"', lambda z: 'stroke-width="%.1f"' % (float(z.group(1)) * 1.9), h[h.index('<g id="Metro"'):h.index('</g>', h.index('<g id="Metro"')) + 4] + h[h.index('<g id="Stations"'):h.index('</g>', h.index('<g id="Stations"')) + 4]), flags=re.S) + '</g>'); m.save()
# 2 growth, 3 economy, 4 protected farmland
grow = trace('234.png', lambda r, g, b: (b - r > 12) & (r < 225), 7, 11); m = rd('r2'); m.ground(1.2); m.area(grow, '#6E93A8', '#4F6C80', 3); m.base('#fff'); m.save()
eco = trace('251.png', lambda r, g, b: (r - b > 14) & (r < 215), 7, 9); m = rd('r3'); m.ground(1.2); m.area(eco, '#7A6330', '#544420', 3); m.base('#fff'); m.save()
hi = trace('268.png', lambda r, g, b: (r - b > 38) & (r < 200), 5, 9); lo_ = trace('268.png', lambda r, g, b: (r - b > 13) & (r < 236), 9, 9); m = rd('r4'); m.ground(1.2); m.area(lo_.difference(hi.buffer(2)), '#D6CFA0'); m.area(hi, '#A3914B'); m.base('none'); m.save()
# 5 flight limits: height allowed above the ground (approximate, RD 118/2019)
z = np.load(os.environ['CEILW']); m = rd('r5'); m.ground(1.2); A_ = cv2.GaussianBlur(np.clip(z['A'], -5, 120).astype('float32'), (0, 0), 2)
for lim, c in ((45, '#B9C6CF'), (30, '#7F95A3'), (15, '#48606F'), (5, '#1F2F3A')):
    M_ = cv2.resize((A_ <= lim).astype('float32'), None, fx=4, fy=4, interpolation=cv2.INTER_LINEAR); cs, hh = cv2.findContours((M_ > .5).astype('uint8'), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    d_ = ''.join('M' + 'L'.join('%.1f %.1f' % m.f(z['xs'][0] + (a / 4 - .375) * 20, z['ys'][0] + (b / 4 - .375) * 20) for a, b in cs[i][:, 0][::3]) + 'Z' for i in range(len(cs)) if len(cs[i]) > 24); m.add('<path d="%s" fill="%s" fill-rule="evenodd" opacity=".88"/>' % (d_, c))
m.lines(by(*MAIN), '#fff', 2.5, 'opacity=".5"'); m.base('none', 7, RED); m.save()

# 04 the five towns: towns grey, only the base red
tw = trace('178.png', lambda r, g, b: (r - b > 10) & (r > 150), 7, 9).difference(base.buffer(4)); m = Map('towns', 443000, 4109150, 7300, 1800, 1245); m.ground(1.3, False); m.area(tw, '#CFCAC4'); m.lines(by(*LOC), '#fff', 1.6); m.lines(by(*MAIN), '#9A958F', 5); m.base(RED, 0)
m.t(442950, 4109620, 'AIR BASE', 48, '#fff', halo=0)
for x, y, t in ((442100, 4111130, 'CHURRIANA DE LA VEGA'), (444560, 4110700, 'ARMILLA'), (440250, 4109700, 'LAS GABIAS'), (442330, 4107000, 'ALHENDÍN'), (445650, 4108250, 'OGÍJARES')): m.t(x, y, t, 38)
m.save()

# 05 the thirteen dead ends today; 08 which of them open
def nums(m, col, r=31, fs=38):
    for i, p, *_ in ROWS:
        (x, y), c = m.f(p.x, p.y), col(i); dx, dy = {1: (-70, 40), 2: (-20, -78), 3: (0, -78), 4: (0, -78), 5: (82, 0), 12: (80, 0), 13: (-74, 18)}.get(i, (0, 0))
        u, v = (x + dx, y + dy) if i not in range(6, 12) else (m.f(DEAD[6].x, 0)[0] + 150, m.f(0, DEAD[5].y)[1] - 62 + (i - 6) * 72)
        cl = c.lstrip('~'); m.add('<path d="M%.1f %.1fL%.1f %.1f" stroke="%s" stroke-width="5"/><circle cx="%.1f" cy="%.1f" r="11" fill="#fff" stroke="%s" stroke-width="7"/>' % (x, y, u, v, cl, x, y, cl))
        m.add('<circle cx="%.1f" cy="%.1f" r="%d" fill="%s" stroke="%s" stroke-width="5" %s/><text x="%.1f" y="%.1f" font-size="%d" font-weight="600" text-anchor="middle" fill="%s">%d</text>' % (u, v, r, '#fff' if c[0] == '~' else c, cl, 'stroke-dasharray="10 7"' if c[0] == '~' else '', u, v + fs * .36, fs, cl if c[0] == '~' else '#fff', i))
m = Map('deadends', 442890, 4109420, 3700, 1100, 1180); m.ground(1.6); m.base('#fff', 9, RED); nums(m, lambda i: INK); m.t(442350, 4109800, 'AIR BASE', 44, RED, 'start'); m.save()
m = Map('opens', 442900, 4109590, 4450, 1800, 1290); m.ground(1.7); m.area(FREE, '#F6E3DF'); m.area(NB, '#E9E5DC'); m.area(RP, '#D3DBA8'); m.lines(river, '#3FA7D0', 9); m.base('none', 5)
m.lines(TRAIN, '#fff', 14); m.lines(TRAIN, BLUE, 7, 'stroke-dasharray="20 12" style="stroke-linecap:butt"'); m.lines(NEW[1] + NEW[4], WALK, 8, 'stroke-dasharray="1 15"')
m.lines(hold, '#fff', 22); m.lines(hold, HOLD, 14); m.lines(CROSS + new_, '#fff', 24); m.lines(CROSS, RED, 7); m.lines(new_, RED, 15)
nums(m, lambda i: CAR if i in CARS and i in NOW else WALK if i in NOW else '~' + (CAR if i in CARS else WALK) if i in LATER else '#8A8682')
for (p, t, d_, a) in JOIN: m.add(ring_(p, m.f, 12))
m.t(444700, 4110250, 'ARMILLA', 36, '#8A8784'); m.t(443650, 4109350, 'AIR BASE', 36); m.save()
