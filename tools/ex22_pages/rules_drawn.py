"""Nine principles, each on a real piece of alternative 1, drawn with a loose line (owner, 29 Dec 2026: more detail, less mechanical, a little text).
Buildings, streets, tracks, squares, trees and heights come from the model; people, cars, windows, roof boxes and shop goods are drawing only.
Usage: FONT_DIR=.. rules_drawn.py TOWN_JSON GEO_PKL OUT_HTML     841 x 594 mm"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); VIEW = (0, 0, .56, .766, .643, 1.0)
exec(open(here + '/concept_axon.py').read().split('# ==== the drawing')[0])
from shapely.prepared import prep
st.clear(); o, BG, DK = [], '#FFFFFF', '#6E1A1C'; o.append('<rect width="%d" height="%d" fill="#fff"/>' % (W, H)); ff += "@font-face{font-family:Plex;font-weight:400;src:url(data:font/ttf;base64,%s)}" % base64.b64encode(open(os.environ['FONT_DIR'] + '/IBMPlexSans-Regular.ttf', 'rb').read()).decode()
N = random.gauss; PEN = '#3A2620'
# ---- the hand: lines that bend a little and run past the corner
def ink(pts, c=PEN, w=2.4, over=0, am=1.0, x='', sm=0):
    q = list(pts)
    if len(q) < 2: return ''
    if over:
        for e, f in ((0, 1), (-1, -2)): k = math.hypot(q[e][0] - q[f][0], q[e][1] - q[f][1]) or 1; t = random.uniform(.2, 1) * min(over, k * .07); q[e] = (q[e][0] + (q[e][0] - q[f][0]) / k * t, q[e][1] + (q[e][1] - q[f][1]) / k * t)
    if sm: d = 'M%.1f %.1f' % q[0] + ''.join('Q%.1f %.1f %.1f %.1f' % (*q[i], (q[i][0] + q[i + 1][0]) / 2, (q[i][1] + q[i + 1][1]) / 2) for i in range(1, len(q) - 1)) + 'L%.1f %.1f' % q[-1]
    else: d = 'M%.1f %.1f' % q[0] + ''.join(('L%.1f %.1f' % b if math.hypot(b[0] - a[0], b[1] - a[1]) < 12 else 'Q%.1f %.1f %.1f %.1f' % ((a[0] + b[0]) / 2 + N(0, am * 1.5), (a[1] + b[1]) / 2 + N(0, am * 1.5), *b)) for a, b in zip(q, q[1:]))       # corners stay corners, each side bends once
    return '<path d="%s" fill="none" stroke="%s" stroke-width="%.1f" stroke-linecap="round" stroke-linejoin="round" %s/>' % (d, c, w * random.uniform(.82, 1.18), x)
pf = lambda q, c, x='': '<path d="M%sZ" fill="%s" %s/>' % ('L'.join('%.1f %.1f' % p for p in q), c, x)
def hatch(q, c, gap, w=1.3, ang=62, op=.55):
    g = Polygon(q).buffer(0); a, b, c_, d = g.bounds; t = math.tan(math.radians(ang)); out = []; x = a - (d - b) / t
    while x < c_:
        l = LineString([(x, d), (x + (d - b) / t, b)]).intersection(g); out += [ink(list(m.coords), c, w, 0, .5, 'opacity="%s"' % op) for m in getattr(l, 'geoms', [l]) if m.geom_type == 'LineString' and m.length > 3]; x += gap * random.uniform(.75, 1.3)
    return ''.join(out)
def edge(g, c=PEN, w=2, am=.8, x=''): return ''.join(ink([S(*a[:2]) for a in l.coords], c, w, 0, am, x) for l in getattr(g, 'geoms', [g]) if l.geom_type in ('LineString', 'LinearRing') and l.length > 1)
lines = lambda g: [l for l in getattr(g, 'geoms', [g]) if l.geom_type == 'LineString' and not l.is_empty]
def house(g, z0, z1, n, col, win=1, box_=1):
    top, side, line = col; e_ = math.sqrt(g.area) * SCL; lw = min(1, max(.22, e_ / 85)); t_ = random.uniform(-.05, .08); side = mix(side, max(0, t_), '#FFFFFF'); s = ''
    for p in polys(g):
        q = list(p.simplify(.6).exterior.coords); q = q if Polygon(q).exterior.is_ccw else q[::-1]
        w = sorted(((a, b) for a, b in zip(q, q[1:]) if (b[1] - a[1]) * RY + (a[0] - b[0]) * -RX > 0), key=lambda e: -dep((e[0][0] + e[1][0]) / 2, (e[0][1] + e[1][1]) / 2)); fh = (z1 - z0) / n; ox, oy = N(0, 1.6), N(0, 1.2)
        for a, b in w:
            L_ = math.hypot(b[0] - a[0], b[1] - a[1]); lit = (S(*b)[0] - S(*a)[0]) * (S(*b)[1] - S(*a)[1]) < 0; Q = [S(*a, z0), S(*b, z0), S(*b, z1), S(*a, z1)]; s += pf([(x + ox, y + oy) for x, y in Q], side if lit else mix(side, .2, '#3A1A18'))
            if not lit and e_ > 30: s += hatch(Q, line, 9 if SCL > 1 else 7, 1.2, 70, .4)
            at = lambda t, z: S(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z)
            for i in range(n):
                if i: s += ink([at(0, z0 + fh * i), at(1, z0 + fh * i)], line, 1.1 * lw, 0, .4, 'opacity=".75"')
                if win and fh * SCL > 3.4:
                    m = int(L_ / (5.2 if SCL > 1.4 else 7.5)); 
                    for j in range(m):
                        if random.random() < .12: continue
                        t0, t1 = (j + .24) / m, (j + .74) / m; za, zb = z0 + fh * (i + .24), z0 + fh * (i + .76); s += pf([at(t0, za), at(t1, za), at(t1, zb), at(t0, zb)], random.choice(('#FFFFFF', '#FFF6E4', '#5D6E79', '#8FA3AF', '#41505A')) if lit else random.choice(('#4B5A64', '#6E8290', '#E9DCCB')), 'opacity=".85"')
            s += ''.join(ink([S(*e, z0), S(*e, z1)], line, 2.1 * lw, 5) for e in (a, b)) + ink([S(*a, z0), S(*b, z0)], line, 2 * lw, 4)
        R0 = [S(*a, z1) for a in q]; s += pf([(x + ox, y + oy) for x, y in R0], top) + ''.join(ink([a, b], line, 2.6 * lw, 7) for a, b in zip(R0, R0[1:]))
        i_ = Polygon(q).buffer(-2.6, join_style=2)
        if i_.area > 60 and e_ > 30: s += ''.join(ink([S(*e, z1) for e in p_.exterior.coords], line, 1.1 * lw, 0, .4, 'opacity=".6"') for p_ in polys(i_))
        if box_ and i_.area > 900 and SCL > 1:
            c = Polygon(q).representative_point(); u = i_.buffer(-7)
            for k in range(3 + int(i_.area / 2500)):
                if u.is_empty: break
                a_ = u.bounds; r0 = Point(random.uniform(a_[0], a_[2]), random.uniform(a_[1], a_[3]))
                if not u.contains(r0): continue
                b_ = max(((math.atan2(f[1] - e[1], f[0] - e[0]), math.hypot(f[0] - e[0], f[1] - e[1])) for e, f in zip(q, q[1:])), key=lambda v: v[1])[0]; rr = affinity.rotate(box(r0.x - 5 - 4 * (k == 0), r0.y - 3.4, r0.x + 5 + 4 * (k == 0), r0.y + 3.4), math.degrees(b_), origin=r0); h_ = 4 if k == 0 else 1.8; B = [S(*e, z1) for e in rr.exterior.coords]; C = [S(*e, z1 + h_) for e in rr.exterior.coords]
                s += pf([(x, y) for e in (MultiPoint_(B, C),) for x, y in e], mix(side, .3, '#FFFFFF')) + pf(C, '#FFFFFF') + ink(C, line, 1.3, 0, .4) + ''.join(ink([e, f], line, 1.2, 0, .3) for e, f in zip(B[:-1], C[:-1]) if e[1] > sum(v[1] for v in B[:-1]) / 4)
        d = [dep(*a) for a in q]; st.append((min(d) + .35 * (max(d) - min(d)) - z0 / 100, s))
from shapely.geometry import MultiPoint
MultiPoint_ = lambda B, C: list(MultiPoint(B + C).convex_hull.exterior.coords)
def shade_(g, h, crop, k=.5): v = (h * k * .82, h * k * .57); u = [Polygon([a, b, (b[0] + v[0], b[1] + v[1]), (a[0] + v[0], a[1] + v[1])]).buffer(.01) for p in polys(g) for a, b in zip(p.exterior.coords, p.exterior.coords[1:])]; return U(u + [affinity.translate(g, *v)]).intersection(crop)
GRN = (('#93AE55', '#5E7F33'), ('#7E9C49', '#4B6A2A'), ('#A7BC68', '#6F8C3C'), ('#6F8F57', '#456036'), ('#B2B25C', '#7C7F2E'))
def leaf(X, Y, q):
    a, b = random.choice(GRN); n = 11; f = [random.uniform(.84, 1.14) for _ in range(n)]; f.append(f[0]); q2 = [(X + math.cos(i * 2 * math.pi / n) * q * f[i], Y + math.sin(i * 2 * math.pi / n) * q * f[i] * 1.06) for i in range(n + 1)]; m = [((u[0] + v[0]) / 2, (u[1] + v[1]) / 2) for u, v in zip(q2, q2[1:])]; d = 'M%.1f %.1f' % m[0] + ''.join('Q%.1f %.1f %.1f %.1f' % (*q2[(i + 1) % n], *m[(i + 1) % n]) for i in range(n)); s = '<path d="%s" fill="%s"/><path d="%s" fill="none" stroke="%s" stroke-width="%.1f" transform="translate(%.1f %.1f)"/>' % (d, a, d, b, max(1.1, q * .09), N(0, q * .05), N(0, q * .05))
    for i in range(3 if q > 7 else 1): e = random.uniform(-.2, 1.1); r0 = q * random.uniform(.3, .75); s += '<path d="M%.1f %.1fq%.1f %.1f %.1f %.1f" fill="none" stroke="%s" stroke-width="%.1f"/>' % (X + r0 * math.cos(e), Y + r0 * math.sin(e), -q * .1, q * .22, -q * .34, q * .24, b, max(1, q * .08))
    return s
def tre(x, y, m=4.2, h=9):                                                   # crown radius and height in metres
    X, Y = S(x, y); k = random.uniform(.8, 1.2); q = m * k * SCL; Z_ = h * .5 * k * SCL; st.append((dep(x, y), '<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="#2E2A1C" opacity=".16"/>' % (X + q * .7, Y - q * .1, q, q * .5) + ink([(X, Y), (X + N(0, 1), Y - Z_)], '#5B4030', max(1.6, q * .16), 0, .3) + leaf(X, Y - Z_ - q * .7, q)))
CL = ('#992B2A', '#1B3557', '#E08A45', '#5B7F88', '#7C7F2E', '#3A2620', '#C9705A', '#8A93B8')
def man(x, y, hgt, **kw): st.append((dep(x, y), FP.person(*S(x, y), hgt / 90, random.random() < .5, kw.pop('pose', random.choice(('walk', 'walk', 'stand'))), top=random.choice(CL), bottom=random.choice((INK, '#46505C', '#6B4A34')), skin=random.randrange(6), hair=random.randrange(6), dress=random.random() < .3, hs=random.choice(('short', 'bun', 'long')), **kw)))
def folk(g, n, hgt=17):
    if g.is_empty: return
    a = g.bounds; hit = []; i = 0; G_ = prep(g)
    while n and i < 3000:
        i += 1; p = Point(random.uniform(a[0], a[2]), random.uniform(a[1], a[3]))
        if G_.contains(p) and all(p.distance(q) > 11 / SCL for q in hit):
            hit.append(p); n -= 1; man(p.x, p.y, hgt)
            if random.random() < .35: man(p.x + 6 / SCL, p.y + 3 / SCL, hgt); hit.append(p)
def cycl(x, y, hgt=17): st.append((dep(x, y), FP.cyclist(*S(x, y), hgt / 95, random.random() < .5, top=random.choice(CL))))
def car(x, y, ang): g = affinity.rotate(box(x - 2.3, y - 1, x + 2.3, y + 1), ang, origin=(x, y)); c = random.choice(('#FFFFFF', '#C9C2BA', '#5B7F88', '#992B2A', '#46505C')); a = [S(*p) for p in g.exterior.coords]; b = [S(*p, 1.5) for p in g.exterior.coords]; o.append(pf(MultiPoint_(a, b), mix(c, .25, '#000000')) + pf(b, c) + ink(MultiPoint_(a, b), PEN, 1.2, 0, .2))
rb_ = {k: A(v) for k, v in rb.items()}; trees_ = [(t[0], t[1]) for t in D['trees']]; bp = [(P(b['p']), b) for b in D['b']]; oldp = [P(q) for q in D['old']]; sqs = A(D['squares']); pathl = U([mv(l) for l in G['wk']])
def up(): global o; o += [s for _, s in sorted(st, key=lambda t: -t[0])]; st.clear()
def view(n, x, y, rad, deg, wide=930, dx=0, dy=0, shape=None):
    global OX, OY, RX, RY, SCL; random.seed(n * 11); RX, RY = math.cos(math.radians(deg)), math.sin(math.radians(deg)); SCL = wide / 2 / rad; cx, cy = 740 + (n - 1) % 3 * 1363 + dx, 400 + (n - 1) // 3 * 965 + dy; OX, OY = cx - SCL * (RX * x + RY * y), cy + SCL * KY * (-RY * x + RX * y)
    return shape or Polygon([(x + rad * (1 + N(0, .012)) * math.cos(i * math.pi / 40), y + rad * (1 + N(0, .012)) * math.sin(i * math.pi / 40)) for i in range(80)]).buffer(-rad * .02).buffer(rad * .02)
def ground(c, det=1, zc=None, flat=0):
    global o; i = lambda g: g.intersection(c); b_ = i(base); o.append(F(c, '#F4EEE5')); o.append(F(i(rd), '#E2D8CB')); o.append(F(b_, '#F6F0DF'))
    for k, col in (zc or {}).items(): o.append(F(i(Z[k]), col))
    for j, f in enumerate(flds):
        f = i(f.buffer(-3))
        if f.is_empty: continue
        o.append(F(f, ('#E5E6B3', '#EEE6BB', '#DBE0A4')[j % 3])); m = f.centroid; g_ = 9 if SCL > 1 else 24
        for d in range(-900, 900, g_): o.append(''.join(ink([S(*e) for e in l.coords], random.choice(('#AEB362', '#C1B96A', '#96A34F')), 1.6, 0, .9, 'opacity=".8"') for l in lines(affinity.rotate(LineString([(m.x - 900, m.y + d), (m.x + 900, m.y + d)]), 12.5 if j % 2 else 102.5, origin=m).intersection(f)) if l.length > 5))
    gp = i(U([park, rp])); o.append(F(gp, '#C3D590')); o.append(F(i(gp.buffer(-3)), '#B5CA7C'))
    if det:
        a = gp.bounds if not gp.is_empty else (0, 0, 0, 0); G_ = prep(gp)
        for _ in range(int(gp.area / 60 * min(1, SCL))):
            x, y = random.uniform(a[0], a[2]), random.uniform(a[1], a[3])
            if G_.contains(Point(x, y)): X, Y = S(x, y); o.append('<path d="M%.1f %.1fl%.1f %.1f" stroke="#86A048" stroke-width="1.5" stroke-linecap="round"/>' % (X, Y, random.uniform(2, 5), -random.uniform(2, 6)))
    o.append(F(i(A(D['ghground'])), '#DFE9EA')); o.append(F(i(riv), '#8DBBD6'))
    for k, col in (('street', '#FFFFFF'), ('fieldlanes', '#FFFBEF'), ('lanes', '#FFFFFF'), ('streetwalk', '#FBF4E8'), ('walks', '#F6E7B4'), ('water', '#8DBBD6'), ('cross', '#EFDFD5'), ('main', '#F0DDD3'), ('grass', '#A9C06D'), ('cars', '#CFC6BE'), ('bikes', '#C9705A'), ('crosswalk', '#FBF4E8')): g = i(rb_[k]); o.append(F(g, col)); o.append(edge(g.boundary, '#9A8576', 1.2, .4, 'opacity=".6"') if det and k not in ('grass', 'streetwalk') else '')
    o.append(F(i(rb_['rails']), '#5B4A42')); o.append(F(i(A(D['ponds'])), '#8DBBD6')); o.append(F(i(sqs), '#F2CE7C'))
    if det:
        for p in polys(i(sqs)):
            q = p.minimum_rotated_rectangle; e = list(q.exterior.coords); u = lambda s, t: (e[0][0] + (e[1][0] - e[0][0]) * s + (e[3][0] - e[0][0]) * t, e[0][1] + (e[1][1] - e[0][1]) * s + (e[3][1] - e[0][1]) * t); o += [ink([S(*u(*a)), S(*u(*b))], '#C08A35', 1.3, 0, .5, 'opacity=".8"') for k in range(1, 9) for a, b in (((k / 9, 0), (k / 9, 1)), ((0, k / 9), (1, k / 9)))]; o.append(edge(p.boundary, '#8A6418', 2.2))
    tn = i(rb_['train'])
    if not tn.is_empty: o.append(F(tn, '#D8D0C6')); o.append(edge(tn.boundary, '#6F625B', 2.4))
    for g, f in tw:
        if c.contains(g) and not base.buffer(-5).intersects(g) and g.area > 20:
            if flat: o.append(F(g, '#EFE6DA') + edge(g.boundary, '#C4B5A5', 1.2, .4)); continue
            house(g, 0, f * 3.1, max(1, int(f)), ('#FAF6EF', '#EEE5D9', '#B5A595'), 0, 0)
def town(c, col, skip=lambda b: False, ghost=lambda g, b: False, win=1):
    bs = [(g, b) for g, b in bp if c.contains(g.centroid) and not skip(b)]; os_ = [g for g in oldp if c.contains(g.centroid)]; h_ = lambda g, b: ghost(g, b)
    o.append(F(U([shade_(g, b['z'][-1], c) for g, b in bs if not h_(g, b)] + [shade_(g, 9, c) for g in os_] + [Point(0, 0).buffer(.01)]), '#3A2A24', 'opacity=".17"'))
    for g, b in bs:
        z = b['z']
        if h_(g, b): o.append(edge(g.boundary, '#8E7F74', 2.4, .5, 'stroke-dasharray="12 9"')); continue
        if z[0] > 11 and b['k'] == 'lab': [st.append((dep(x, y), ink([S(x, y), S(x, y, z[0])], PEN, 2.2))) for x, y in D['columns'] if g.buffer(3).contains(Point(x, y))]
        cc = col(b); n = len(z) - 1
        if z[0] < 1 and z[1] > 4.4 and n > 1 and b['k'] in ('office', 'lab', 'uni'): house(g, 0, z[1], 1, (cc[0], '#F0C99C' if b['k'] == 'office' else cc[1], cc[2]), win, 0); house(g, z[1], z[-1], n - 1, cc, win); st[-1] = (st[-1][0] - .02, st[-1][1])
        else: house(g, z[0], z[-1], n, cc, win, b['k'] not in ('home', 'student'))
    for g in os_: house(g, 0, 9, 2, col(None), win, 0)
    hold_ = prep(U([g.buffer(2) for g, b in bs if not h_(g, b)] + [g.buffer(2) for g in os_] + [rb_[k] for k in ('main', 'cross', 'street', 'train')] + [Point(0, 0).buffer(.01)])); return hold_
def woods(c, hold_, d=9, m=4.2):
    s = {}; C = prep(c)
    for x, y in trees_:
        k = (int(x // d), int(y // d))
        if k in s or not C.contains(Point(x, y)) or hold_.contains(Point(x, y)): continue
        s[k] = 1; tre(x, y, m)
def rowtrees(c, off=(-9.5, 9.5), d=11, m=3.2, gap=None):
    for f in off:
        l = msl.offset_curve(f); [tre(*l.interpolate(t).coords[0], m, 8) for t in range(0, int(l.length), d) if c.contains(l.interpolate(t)) and not (gap and l.interpolate(t).distance(Point(gap)) < 42)]
def traffic(c, n=9):
    for f in (-12.7, 12.7):
        l = msl.offset_curve(f); a = [t for t in range(0, int(l.length), 8) if c.buffer(-8).contains(l.interpolate(t))]
        for t in random.sample(a, min(n, len(a))): p, q = l.interpolate(t), l.interpolate(t + 2); car(p.x, p.y, math.degrees(math.atan2(q.y - p.y, q.x - p.x)))
def train(x, y, line=None, n=4, col=(RED, '#F6F0E8'), L_=9.5, w=2.7, back=1):
    l = line or msl; t = l.project(Point(x, y))
    for i in range(n): a, b = l.interpolate(t + i * (L_ + .5)), l.interpolate(t + i * (L_ + .5) + L_); g = LineString([a, b]).buffer(w / 2, cap_style=2); house(g, .5, 4, 1, ('#FBF6EE', col[0], DK), 1, 0)
CO = 0
def note(s, to, z, dx, dy, an='start', c=INK):
    X, Y = S(*to, z); tx, ty = CO[0] + dx, CO[1] + dy; w = [a.strip() for a in s.split('|')]; n_ = len(w[0]) * 18.6; under = tx - 60 < X < tx + n_ + 170; ex = tx + n_ * .5 if under else tx + n_ + 6 if X > tx else tx - 12; ey = (ty + (len(w) - 1) * 39 + 14 if Y > ty else ty - 38) if under else ty - 11; o.append(ink([(ex, ey), (ex + (X - ex) * (.2 if under else .5), ey + (Y - ey) * (.5 if under else .25)), (X, Y)], c, 2.4, 0, 1.2, '', 1) + '<circle cx="%.1f" cy="%.1f" r="5.5" fill="%s"/>' % (X, Y, c)); o.append(''.join('<text x="%.1f" y="%.1f" font-size="34" font-weight="%d" fill="%s" text-anchor="%s" style="paint-order:stroke;stroke:#fff;stroke-width:9px;stroke-linejoin:round">%s</text>' % (tx, ty + i * 39, 600 if i == 0 else 400, c, an, a) for i, a in enumerate(w)))
def at(n, dx=0, dy=0): global CO; CO = (740 + (n - 1) % 3 * 1363 + dx, 400 + (n - 1) // 3 * 965 + dy)
W_, R3, OC, HY, OR_, GY = ('#FFFFFF', '#F4ECE1', '#8E7F74'), ('#EDB4AB', '#CF5F55', '#6E1A1C'), ('#E9D29D', '#CBA253', '#6B4E17'), ('#F8E4AC', '#EBC566', '#7D5A14'), ('#F5CDA8', '#E39A5F', '#8A4517'), ('#E3EBEF', '#B4C6D1', '#40606F')
exec(open(here + '/rules_drawn_cells.py').read())
open(sys.argv[3], 'w').write('<!doctype html><meta charset="utf-8"><style>%s@page{size:841mm 594mm;margin:0}body{margin:0}svg{display:block;width:841mm;height:594mm;font-family:Plex}</style><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d">%s</svg>' % (ff, W, H, ''.join(o)))
