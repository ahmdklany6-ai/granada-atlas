"""Unit 03: nine identities of alternative 1, each seen from above in 3D; the shapes are those of the map (town_types.py), 3.3 m a floor. Schematic. Usage: python3 type_board.py <out.html> (FONT_DIR)."""
import math, os, sys
import town_types as TT
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
C, Sn = math.cos(math.radians(30)), .5; CW, CH, K = 800, 560, 4.3
def shade(c, k): return '#%02X%02X%02X' % tuple(max(0, min(255, round(int(c[i:i + 2], 16) * k))) for i in (1, 3, 5))
def draw(t, ox, oy, wall, shut, roof, pitched, shop, bays):
    P = lambda x, y, z=0: (ox + (x - y) * C * K, oy - (x + y) * Sn * K - z * K); o = []
    path = lambda pts, c, st='none', w=1, x='': '<path d="M%sZ" fill="%s" stroke="%s" stroke-width="%s" stroke-linejoin="round" %s/>' % ('L'.join('%.1f,%.1f' % p for p in pts), c, st, w, x)
    def flat(g, c, z=0, st='none', w=1):
        r = ''
        for q in getattr(g, 'geoms', [g]): r += '<path fill-rule="evenodd" d="%s" fill="%s" stroke="%s" stroke-width="%s"/>' % (''.join('M' + 'L'.join('%.1f,%.1f' % P(x, y, z) for x, y in k.coords) + 'Z' for k in [q.exterior] + list(q.interiors)), c, st, w)
        return r
    allb = TT.U([g for g, n in t['b']] + t['path'] + t['lawn'] + t['water']); o.append(flat(allb.convex_hull.buffer(9), '#E3E0C2'))
    o += [flat(g, '#B4BA7C') for g in t['lawn']] + [flat(g, '#F6EAD0') for g in t['path']] + [flat(g, '#6E9DB5', 0, '#FBF6EA', 2) for g in t['water']]
    for g, n in t['b']: h = n * 3.3; o.append(flat(TT.translate(g, h * .42, -h * .3).union(g), '#BDB994'))
    items = []
    for g, n in t['b']: items.append((max(x + y for x, y in g.exterior.coords) * .5 + min(x + y for x, y in g.exterior.coords) * .5, 'b', g, n))
    for g in t['glass']: items.append((g.centroid.x + g.centroid.y, 'g', g, 0))
    for x, y in t['tree']: items.append((x + y, 't', (x, y), 0))
    for _, k, g, n in sorted(items, key=lambda q: -q[0]):
        if k == 't':
            a, b = P(*g); o.append('<path d="M%.1f,%.1fv%.1f" stroke="#6B5232" stroke-width="3"/>' % (a, b, -3 * K)); o += ['<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (a + dx * K, b - (4.6 + dz) * K, q * K, c) for dx, dz, q, c in ((0, 0, 2.5, '#76853F'), (-.7, .8, 1.5, '#94A35A'))]; continue
        if k == 'g':
            hs = (3.3, 6.6) if g.area < 120 else ((9.9,) if n == 0 and g.area < 900 else (9.9,))
            for h in hs: q = list(orient(g.simplify(.1)).exterior.coords)[:-1]; o.append(path([P(x, y, h) for x, y in q], '#CFE3E8', '#7A97A3', 1.2, 'opacity=".9"'))
            continue
        g = orient(g.simplify(.05)); H = n * 3.3; W = []
        for ring in [g.exterior] + list(g.interiors):
            c = list(ring.coords)
            for a, b in zip(c, c[1:]):
                dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy)
                if L > .05 and (dy - dx) / L < -.02: W.append((-(a[0] + b[0] + a[1] + b[1]) / 2, a, b, L, (dy, -dx)))
        for _, a, b, L, nn in sorted(W):
            c = shade(wall, 1 if nn[1] < nn[0] else .86); o.append(path([P(*a), P(*b), P(*b, H), P(*a, H)], c, shade(wall, .72), .8)); m = int(L // 3.6) or (L > 1.3); at = lambda s: (a[0] + (b[0] - a[0]) * s / L, a[1] + (b[1] - a[1]) * s / L)
            for i in range(m):
                s = (i + .5) * L / m
                for f in range(n):
                    z = f * 3.3; w, z0, z1 = (1.25, .1, 2.6) if f == 0 and shop else ((.95, .8, 2.7) if bays == 'glass' else (.6, .7, 2.6)); col = '#C9A96A' if f == 0 and shop else ('#8FB3C2' if bays == 'glass' else (shut if (i * 7 + f * 3) % 5 < 3 else '#54463D'))
                    w = min(w, L * .36); o.append(path([P(*at(s - w), z + z0), P(*at(s + w), z + z0), P(*at(s + w), z + z1), P(*at(s - w), z + z1)], col))
                    if bays == 'balcony' and f and (i + f) % 3 == 0: o.append(path([P(*at(s - 1.2), z + .5), P(*at(s + 1.2), z + .5), P(*at(s + 1.2), z + 1.4), P(*at(s - 1.2), z + 1.4)], 'none', '#29100C', 1.1))
        c = list(g.exterior.coords)[:-1]
        if pitched and len(c) == 4 and not g.interiors:
            L = [math.dist(c[i], c[(i + 1) % 4]) for i in range(4)]; i = 0 if L[0] < L[1] else 1; p = [c[(i + j) % 4] for j in range(4)]; d = min(L) * .5; mid = lambda u, v: ((u[0] + v[0]) / 2, (u[1] + v[1]) / 2); m1, m2 = mid(p[0], p[1]), mid(p[2], p[3]); l = math.dist(m1, m2); go = lambda u, v, s: (u[0] + (v[0] - u[0]) * s / l, u[1] + (v[1] - u[1]) * s / l); r1, r2 = go(m1, m2, d), go(m2, m1, d); z = H + 2.4
            F = [([p[0], p[1]], [r1]), ([p[1], p[2]], [r2, r1]), ([p[2], p[3]], [r2]), ([p[3], p[0]], [r1, r2])]
            for e, rr in sorted(F, key=lambda q: -(q[0][0][0] + q[0][1][0] + q[0][0][1] + q[0][1][1])): v = (e[1][1] - e[0][1], -(e[1][0] - e[0][0])); q = math.hypot(*v); o.append(path([P(*e[0], H), P(*e[1], H)] + [P(*u, z) for u in rr], shade(roof, 1.02 - .13 * (v[0] - v[1]) / q / 1.4 if v[0] + v[1] < 0 else .9), shade(roof, .75), .8))
        else: o.append(flat(g, roof, H, shade(roof, .72), 1.2)); q = g.buffer(-1.1); q.is_empty or o.append(flat(q, shade(roof, 1.08), H))
    return ''.join(o)
W1, TI = '#FBF6EC', '#BC6A4C'
B = [('House village', 'Small houses turned to one another round a gravel square, stairs between them', TT.village(6), W1, '#5E8F62', TI, True, False, ''),
     ('Garden rows', 'Broken rows, a shared garden behind each one', TT.rows(3), '#F4E2C6', '#7C9AAD', TI, False, False, 'balcony'), ('Long garden', 'Two rows with one long garden between', TT.green(96, 70), W1, '#992B2A', TI, False, False, 'balcony'),
     ('Free houses', 'Single houses standing in one garden', TT.villas(3, 2), '#EFD3BF', '#5E7F6A', TI, True, False, 'balcony'), ('Open corners', 'Two corner houses, the walk cuts through', TT.corners(), W1, '#C9A050', TI, False, True, 'balcony'),
     ('Patio house', 'Only a few: a closed patio with water, as in the old city', TT.patio(), W1, '#74362D', TI, False, False, 'balcony'),
     ('Labs', 'A soft building beside long ribs joined by glass bridges', dict(b=TT.put(TT.ribs(78, 52), 0, 38, 0)['b'] + TT.put(TT.bean(), 90, -42, 0)['b'], path=[], lawn=[], water=[], glass=TT.put(TT.ribs(78, 52), 0, 38, 0)['glass'], tree=TT.put(TT.ribs(78, 52), 0, 38, 0)['tree']), '#EAF0F0', '', '#C5D3D6', False, False, 'glass'),
     ('Offices', 'Fingers with glass halls, shops under arcades', TT.fingers(), W1, '#4F7F98', '#D9CDB2', False, True, ''), ('University', 'Three wings round a pond', TT.pondhouse(), '#D9A083', '#F3E6C8', '#D9CDB2', False, False, '')]
VW, VH = 3 * CW + 60, 3 * CH + 60; o = ''
for i, (n, t_, t, *a) in enumerate(B):
    x, y = 30 + (i % 3) * CW, 30 + (i // 3) * CH; o += draw(t, x + CW / 2 - 22 * (n == 'Labs'), y + 345, *a) + '<text x="%d" y="%d" font-size="34" font-weight="600">%s</text><text x="%d" y="%d" font-size="18" fill="#6B5A50">%s</text>' % (x + 30, y + 42, n, x + 30, y + 70, t_)
ff = ''.join("@font-face{font-family:P;font-weight:%d;src:url('file://%s/%s')}" % (w, os.environ['FONT_DIR'], f) for w, f in ((400, 'IBMPlexSans-Regular.ttf'), (600, 'IBMPlexSans-SemiBold.ttf')))
open(sys.argv[1], 'w').write('<!doctype html><meta charset="utf-8"><style>%s@page{size:%dpx %dpx;margin:0}*{margin:0}svg{display:block;font-family:P;fill:#29100C}</style><svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d"><rect width="100%%" height="100%%" fill="#fff"/>%s</svg>' % (ff, VW, VH, VW, VH, o))
