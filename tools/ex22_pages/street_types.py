"""Unit 03: a section for each type of street, three pages of 800 x 450 mm: today, alternative 1, the team's alternative (30 Dec 2026).
Each panel = a view into the street above its cut, the widths, and the same street from above. Look after the sheet the owner sent.
Widths, metres. Team: their Rhino model (27 / 22.4 / 16 / 14 / 6 / 6). Alternative 1: town_layout.py (40, 17, 13, 12, 5, 4; canal 15 m from the middle);
the split of the 17 and the 13 into walk, trees, bikes and cars is a proposal. Today: OSM building faces + read off PNOA aerials, about half a metre either way.
Trees, people, cars, windows and the number of floors are drawn, not measured.
Usage: FONT_DIR=<Plex> python3 street_types.py <out dir>   -> today.html, alt1.html, team.html"""
import os, sys, math, random
RED, INK, GREY, LINE = '#992B2A', '#29100C', '#7A6F68', '#4A3F3A'; TREE, TREED, GRASS, FIELD, WAT = '#B7C07A', '#5F6B33', '#D5DBA8', '#ECECD5', '#7FB0D6'
ZC = {'walk': '#F5F2EC', 'bike': '#E7BFB0', 'trees': '#D5DBA8', 'cars': '#E8E3DA', 'park': '#DAD3C6', 'rail': '#EBCBCB', 'grass': '#C9D39A', 'water': WAT, 'brick': '#E9CDBB', 'edge': '#DDD6C9', 'soil': '#EBDFC4'}
SC = {**ZC, 'trees': '#B7C07A', 'grass': '#B7C07A', 'rail': RED}                                                            # the strip with the widths
PW, PH, GT, VH, SH, PLH = 600, 470, 40, 202, 42, 120                                                                       # panel, gap, view, strip, plan
rnd = random.Random(7); f1 = lambda v: ('%.2f' % v).rstrip('0').rstrip('.')
pth = lambda p, c='none', st='none', w=1, z=True, x='': '<path d="M%s%s" fill="%s" stroke="%s" stroke-width="%.2f" stroke-linejoin="round" stroke-linecap="round" %s/>' % ('L'.join('%.1f %.1f' % q for q in p), 'Z' if z else '', c, st, w, x)
T = lambda x, y, s, z, c=INK, w=400, a='start', x_='': '<text x="%.1f" y="%.1f" font-size="%.1f" fill="%s" font-weight="%d" text-anchor="%s" %s>%s</text>' % (x, y, z, c, w, a, x_, s)
def blob(cx, cy, r, n=11, k=.16, sq=1.):                                                                                     # a leafy outline, bumps all round
    a0 = rnd.random() * 6; p = [(cx + math.cos(a0 + i * 6.2832 / n) * r * (1 - k * rnd.random()), cy + math.sin(a0 + i * 6.2832 / n) * r * sq * (1 - k * rnd.random())) for i in range(n)]
    return 'M%.1f %.1f' % p[0] + ''.join('A%.1f %.1f 0 0 1 %.1f %.1f' % (r * .36, r * .36, *p[(i + 1) % n]) for i in range(n)) + 'Z'
def tree(x, y, k):                                                                                                           # standing, k = px per metre, about 7 m high
    s = ''.join(pth([(x, y - 1.9 * k), (x + d * k, y - 4.2 * k)], 'none', LINE, max(.4, .1 * k * .8), False) for d in (-1.3, -.7, 0, .7, 1.3)) + pth([(x, y), (x, y - 2.2 * k)], 'none', LINE, max(.5, .17 * k), False)
    s += '<path d="%s" fill="%s" stroke="%s" stroke-width="%.2f"/>' % (blob(x, y - 5.1 * k, 2.15 * k, 12, .15, .8), TREE, TREED, max(.35, .05 * k))
    if k > 5: s += ''.join('<path d="M%.1f %.1fq%.1f %.1f %.1f 0" fill="none" stroke="%s" stroke-width=".7"/>' % (x + (rnd.random() * 2.8 - 1.6) * k, y - (4.1 + rnd.random() * 2) * k, .25 * k, -.35 * k, .5 * k, TREED) for _ in range(12))
    return s
COAT = ['#29100C', '#992B2A', '#1B3557', '#29100C', '#8FB3D0', '#74362D']
def man(x, y, k, kid=0):
    k *= .62 if kid else 1; c = rnd.choice(COAT); st = rnd.choice((-1, 1)) * .16; leg = rnd.choice(('#29100C', '#3B2B26'))
    return ''.join(pth([(x + a * k, y - .85 * k), (x + b * k, y)], 'none', leg, max(.5, .15 * k), False) for a, b in ((-.05, -st), (.05, st))) + pth([(x - .2 * k, y - 1.42 * k), (x + .2 * k, y - 1.42 * k), (x + .17 * k, y - .78 * k), (x - .17 * k, y - .78 * k)], c, c, .06 * k) + '<circle cx="%.1f" cy="%.1f" r="%.2f" fill="%s"/>' % (x, y - 1.6 * k, .125 * k, '#5A3A2C')
def rider(x, y, k):
    c = rnd.choice(COAT); return pth([(x, y), (x, y - .62 * k)], 'none', INK, max(.6, .07 * k), False) + pth([(x - .28 * k, y - 1.02 * k), (x + .28 * k, y - 1.02 * k)], 'none', INK, max(.5, .06 * k), False) + pth([(x - .17 * k, y - .7 * k), (x - .2 * k, y - 1.42 * k), (x + .2 * k, y - 1.42 * k), (x + .17 * k, y - .7 * k)], c) + '<circle cx="%.1f" cy="%.1f" r="%.2f" fill="#5A3A2C"/>' % (x, y - 1.62 * k, .13 * k)
CARS = ['#FFFFFF', '#B9CBDA', '#992B2A', '#FFFFFF', '#CFCAC2']
def car(x, y, k, c=None):
    c = c or rnd.choice(CARS); q = lambda *p: [(x + a * k, y - b * k) for a, b in p]; w = max(.35, .045 * k)
    return pth(q((-.8, 0), (-.8, .4), (-.55, .4), (-.55, 0)), INK) + pth(q((.55, 0), (.55, .4), (.8, .4), (.8, 0)), INK) + pth(q((-.88, .2), (-.9, .8), (-.72, .95), (-.55, 1.42), (.55, 1.42), (.72, .95), (.9, .8), (.88, .2)), c, INK, w) + pth(q((-.62, .95), (-.48, 1.32), (.48, 1.32), (.62, .95)), '#5D6C78', INK, w * .7) + ''.join('<circle cx="%.1f" cy="%.1f" r="%.2f" fill="#FBF3D8" stroke="%s" stroke-width="%.2f"/>' % (x + a * k, y - .62 * k, .11 * k, INK, w * .6) for a in (-.66, .66))
def tram(x, y, k):
    q = lambda *p: [(x + a * k, y - b * k) for a, b in p]; w = max(.4, .05 * k)
    return pth(q((-1.2, .15), (-1.3, .6), (-1.3, 3), (-1.05, 3.4), (1.05, 3.4), (1.3, 3), (1.3, .6), (1.2, .15)), '#FFFFFF', INK, w) + pth(q((-1.3, .6), (-1.3, 1.35), (1.3, 1.35), (1.3, .6), (1.2, .15), (-1.2, .15)), RED) + pth(q((-1.08, 1.45), (-1.08, 2.85), (1.08, 2.85), (1.08, 1.45)), '#4C5963', INK, w * .7) + pth(q((-.9, 3), (.9, 3), (.9, 3.22), (-.9, 3.22)), RED) + pth(q((0, 3.4), (-.4, 3.9), (.4, 3.9)), 'none', INK, w * .7, False)
def lamp(x, y, k, d): return pth([(x, y), (x, y - 6 * k), (x + d * 1.7 * k, y - 6 * k)], 'none', INK, max(.5, .1 * k), False) + pth([(x + d * 1.1 * k, y - 5.93 * k), (x + d * 1.9 * k, y - 5.93 * k)], 'none', INK, max(.8, .2 * k), False)
def carT(x, y, k, c=None):                                                                                                   # from above
    c = c or rnd.choice(CARS[:4]); return '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" fill="%s" stroke="%s" stroke-width=".9"/>' % (x - .88 * k, y - 2.1 * k, 1.76 * k, 4.2 * k, .5 * k, c, INK) + '<path d="M%.1f %.1fq%.1f %.1f %.1f 0l%.1f %.1fh%.1fZ" fill="#5D6C78"/>' % (x - .7 * k, y - .75 * k, .7 * k, -.5 * k, 1.4 * k, -.14 * k, .7 * k, -1.12 * k) + '<path d="M%.1f %.1fh%.1fl%.1f %.1fh%.1fZ" fill="#5D6C78"/>' % (x - .56 * k, y + 1.2 * k, 1.12 * k, .1 * k, .42 * k, -1.32 * k)
def treeT(x, y, r): return '<path d="%s" fill="%s" fill-opacity=".93" stroke="%s" stroke-width=".9"/>' % (blob(x, y, r, 14, .13), TREE, TREED) + ''.join(pth([(x, y), (x + math.cos(a) * r * .72, y + math.sin(a) * r * .72)], 'none', TREED, .8, False) for a in [i * .698 + rnd.random() * .3 for i in range(9)]) + '<circle cx="%.1f" cy="%.1f" r="1.8" fill="%s"/>' % (x, y, INK)
def manT(x, y, k): c = rnd.choice(COAT); a = rnd.random() * 180; return '<g transform="translate(%.1f %.1f) rotate(%.0f)"><ellipse rx="%.1f" ry="%.1f" fill="%s"/><path d="M%.1f %.1fv%.1f" stroke="%s" stroke-width="1.4"/><circle r="%.1f" fill="#8A6248"/></g>' % (x, y, a, .3 * k, .16 * k, c, -.1 * k, 0, .42 * k, INK, .13 * k)
def tableT(x, y, k): return '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#fff" stroke="%s" stroke-width=".8"/>' % (x, y, .42 * k, INK) + ''.join('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (x, y + d * .78 * k, .22 * k, rnd.choice(COAT)) for d in (-1, 1))
def panel(x0, y0, n, name, sub, col, zones, L, R, o={}):
    """zones: (kind, label, width); L, R: (word, 'b' a building / 'g' open ground, dict)"""
    w = sum(z[2] for z in zones); open_ = L[1] == R[1] == 'g'; k = min(18 if not open_ or 'canal' in L[2] or 'canal' in R[2] else 30, 470 / w); cx = x0 + PW / 2; a0 = cx - w * k / 2; gy = y0 + 92 + VH; vy = gy - (78 if not open_ else 92); D = max(13., .62 * w + 5)
    s = lambda z: D / (D + z); P3 = lambda m, h, z: (cx + ((m - w / 2) * k) * s(z), vy + (gy - h * k - vy) * s(z)); FZ = 24 * D; out = []; a = out.append; cl = 'c%d' % n
    a('<rect x="%d" y="%d" width="%d" height="7" fill="%s"/>' % (x0, y0, PW, col) + T(x0, y0 + 40, name, 27, INK, 600) + T(x0, y0 + 66, sub, 19, GREY))
    a('<clipPath id="%sv"><rect x="%d" y="%.1f" width="%d" height="%.1f"/></clipPath><clipPath id="%sp"><rect x="%d" y="%.1f" width="%d" height="%d"/></clipPath><g clip-path="url(#%sv)">' % (cl, x0, gy - VH, PW, VH, cl, x0, gy + SH, PW, PLH, cl))
    # ---- open ground up to the horizon, then the street, then the walls
    for side, (word, kind, q) in ((0, L), (1, R)):
        if kind == 'g':
            e = x0 if side == 0 else x0 + PW; m = 0 if side == 0 else w; far = P3(m, 0, FZ); C = q.get('c', FIELD); a(pth([(e, gy), P3(m, 0, 0), far, (e, vy + 2)], C)); a(pth([(e, vy + 2), far], 'none', '#A9AE86', 1, False)); d = -1 if side == 0 else 1
            for i in range(q.get('rows', 0)): a(pth([P3(m + d * (i * 1.6 + 1.4), 0, 0), P3(m + d * (i * 1.6 + 1.4), 0, FZ)], 'none', '#BDBF8E', 1.1, False))
            if 'canal' in q: c = q['canal']; a(pth([P3(m + d * (c - .8), 0, 0), P3(m + d * (c + .8), 0, 0), P3(m + d * (c + .8), 0, FZ), P3(m + d * (c - .8), 0, FZ)], WAT, '#4F7FA6', .8))
    m = 0; X = []
    for t, lb, ww in zones: X.append((t, m, m + ww)); a(pth([P3(m, 0, 0), P3(m + ww, 0, 0), P3(m + ww, 0, FZ), P3(m, 0, FZ)], ZC[t], '#B7AEA4', .5)); m += ww
    items = []; put = lambda z, f: items.append((z, f))
    for t, p, q in X:
        c = (p + q) / 2
        if t == 'trees' and o.get('runnel'): a(pth([P3(c - .3, 0, 0), P3(c + .3, 0, 0), P3(c + .3, 0, FZ), P3(c - .3, 0, FZ)], WAT))
        if t in ('rail', 'grass'):
            for u in (c - 1.65, c + 1.65):
                for v in (-.72, .72): a(pth([P3(u + v, 0, 0), P3(u + v, 0, FZ)], 'none', LINE, 1, False))
            put(9 if n % 2 else 12, lambda S_, u=c + 1.65: tram(*P3(u, 0, S_), k * s(S_))); put(75, lambda S_, u=c - 1.65: tram(*P3(u, 0, S_), k * s(S_)))
        if t in ('walk', 'brick', 'soil'):
            N = o.get('people', 1) * (13 if q - p > 2.4 else 6 if q - p > 1.5 else 3)
            for i in range(int(N)): put(1.5 + 70 * rnd.random() ** 1.7, lambda S_, u=p + .4 + (q - p - .8) * rnd.random(), kd=rnd.random() < .13: man(*P3(u, 0, S_), k * s(S_), kd))
        if t == 'bike':
            for i in range(4): put(4 + i * 13 + rnd.random() * 5, lambda S_, u=c: rider(*P3(u, 0, S_), k * s(S_)))
        if t == 'park':
            for i in range(9): put(5 + i * 7, lambda S_, u=c: car(*P3(u, 0, S_), k * s(S_)))
        if t == 'trees' or t in o.get('treesin', ()):
            u0 = c
            for i in range(9): put(7 + i * 9, lambda S_, u=u0: tree(*P3(u, 0, S_), k * s(S_) * (1.0 if w > 11 else .85)))
    cars_ = [x for x in X if x[0] == 'cars']
    for i, (t, p, q) in enumerate(cars_):
        for j in range(3): put(8 + i * 7 + j * 26, lambda S_, u=(p + q) / 2, cc=RED if (i + j) % 3 == 0 else None: car(*P3(u, 0, S_), k * s(S_), cc))
    if len(cars_) == 2 and abs(cars_[0][2] - cars_[1][1]) < .01 and not o.get('oneway'): a(pth([P3(cars_[0][2], 0, 0), P3(cars_[0][2], 0, FZ)], 'none', '#8D847B', 1.6, False, 'stroke-dasharray="11 8"'))
    if 'lamp' in o:
        for u, d in o['lamp']:
            for z in (5, 32, 60): put(z, lambda S_, u=u, d=d: lamp(*P3(u, 0, S_), k * s(S_), d))
    for side, (word, kind, q) in ((0, L), (1, R)):
        m, d = (0, -1) if side == 0 else (w, 1)
        if kind == 'g':
            for i in range(q.get('trees', 0)): put(6 + i * 9, lambda S_, u=m + d * q.get('at', 2.6): tree(*P3(u, 0, S_), k * s(S_) * .8 * (.75 if k > 22 else 1)))
            continue
        g, fl = q.get('g', 3.3), q.get('f', 3); Hh = lambda i: 0 if i == 0 else g + (i - 1) * 3.3; H = Hh(fl); a(pth([P3(m, 0, 0), P3(m, H, 0), P3(m, H, FZ), P3(m, 0, FZ)], '#FFFFFF', LINE, 1))
        for i in range(1, fl): a(pth([P3(m, Hh(i), 0), P3(m, Hh(i), FZ)], 'none', '#A79E97', .8, False))
        z = .8
        while z < 90:
            for i in range(fl):
                b = Hh(i); y1, y2 = (b + .1, b + 2.5) if i == 0 else (b + .8, b + 2.6); z2 = z + (3 if i == 0 and q.get('shop') else 1.3)
                a(pth([P3(m, y1, z), P3(m, y2, z), P3(m, y2, z2), P3(m, y1, z2)], '#E9EDEF' if i or q.get('shop') else '#EFEAE3', '#8D847B', .7))
            if q.get('shop') and z < 60: put(z + 1.5, lambda S_, z=z, m=m, d=d: pth([P3(m, 3.1, z), P3(m, 3.1, z + 3), P3(m - d * 1.5, 2.6, z + 3), P3(m - d * 1.5, 2.6, z)], '#FBF8F2' if int(z) % 3 else '#DDB2AC', LINE, .7))
            z += 3.8 if q.get('shop') else 3.1
        for z in (18, 41, 66): a(pth([P3(m, 0, z), P3(m, H, z)], 'none', LINE, .8, False))
    for z, f in sorted(items, key=lambda t: -t[0]): a(f(z))
    for side, (word, kind, q) in ((0, L), (1, R)):
        if kind == 'g': continue
        g, fl = q.get('g', 3.3), q.get('f', 3); e0, e1 = (x0, a0) if side == 0 else (a0 + w * k, x0 + PW); H = g + (fl - 1) * 3.3; a('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#fff"/>' % (e0, gy - H * k, e1 - e0, H * k))
        for i in range(1, fl + 1): y = gy - (g + (i - 1) * 3.3) * k; a(pth([(e0, y), (e1, y)], 'none', RED, 3.2, False))
        xx = a0 if side == 0 else a0 + w * k; a(pth([(xx, gy), (xx, gy - (H + .5) * k)], 'none', RED, 3.6, False))
    a('</g>' + pth([(x0, gy), (x0 + PW, gy)], 'none', RED, 3.2, False))
    # ---- the widths
    y = gy + 1.6; a('<rect x="%d" y="%.1f" width="%d" height="%d" fill="#EFEBE4"/>' % (x0, y, PW, SH - 2))
    for (word, kind, q), xm in ((L, (x0 + a0) / 2), (R, (a0 + w * k + x0 + PW) / 2)): a(T(xm, y + 25, word, min(13.5, (a0 - x0 - 6) / max(1, len(word)) / .56), INK, 600, 'middle'))
    xx = a0
    for t, lb, ww in zones:
        q = ww * k; c = '#fff' if t == 'rail' else INK; a('<rect x="%.1f" y="%.1f" width="%.1f" height="%d" fill="%s" stroke="#fff" stroke-width="1"/>' % (xx, y, q, SH - 2, SC[t])); ls = lb.split('|') if q < len(lb.replace('|', ' ')) * 7.2 else [lb.replace('|', ' ')]
        z = min(13, (q - 3) / max(1, *(len(v) for v in ls)) / .575); z = max(z, 8.2)
        if len(ls) == 1: a(T(xx + q / 2, y + 17, ls[0], z, c, 600, 'middle') + T(xx + q / 2, y + 33, f1(ww) + (' m' if q > 32 else ''), 12, c, 400, 'middle'))
        else: a(T(xx + q / 2, y + 12, ls[0], min(z, 11), c, 600, 'middle') + T(xx + q / 2, y + 23, ls[1], min(z, 11), c, 600, 'middle') + T(xx + q / 2, y + 36, f1(ww) + (' m' if q > 32 else ''), 11.5, c, 400, 'middle'))
        xx += q
    # ---- the same street from above
    y1 = gy + SH; y2 = y1 + PLH; a('<g clip-path="url(#%sp)"><rect x="%d" y="%.1f" width="%d" height="%d" fill="#fff"/>' % (cl, x0, y1, PW, PLH)); top = []; my = (y1 + y2) / 2
    for side, (word, kind, q) in ((0, L), (1, R)):
        e0, e1 = (x0, a0) if side == 0 else (a0 + w * k, x0 + PW); edge, d = (a0, -1) if side == 0 else (a0 + w * k, 1)
        if kind == 'g':
            a('<rect x="%.1f" y="%.1f" width="%.1f" height="%d" fill="%s"/>' % (e0, y1, e1 - e0, PLH, q.get('c', FIELD)))
            for i in range(q.get('rows', 0)): u = edge + d * (i * 1.6 + 1.4) * k; (x0 < u < x0 + PW) and a(pth([(u, y1), (u, y2)], 'none', '#BDBF8E', 1.1, False))
            if 'canal' in q: a('<rect x="%.1f" y="%.1f" width="%.1f" height="%d" fill="%s" stroke="#4F7FA6" stroke-width=".8"/>' % (edge + d * q['canal'] * k - .8 * k, y1, 1.6 * k, PLH, WAT))
            if q.get('trees'): top += [treeT(edge + d * q.get('at', 2.6) * k, y1 + 24 + i * 88, 1.75 * k * (.75 if k > 22 else 1)) for i in range(2)]
    for t, p, q in X:
        u, v, c = a0 + p * k, a0 + q * k, a0 + (p + q) / 2 * k; a('<rect x="%.1f" y="%.1f" width="%.1f" height="%d" fill="%s" stroke="#B7AEA4" stroke-width=".6"/>' % (u, y1, v - u, PLH, ZC[t]))
        if t in ('walk', 'brick'):
            j = 0; yy = y1 + 9
            while yy < y2:
                a(pth([(u, yy), (v, yy)], 'none', '#DCD5CB' if t == 'walk' else '#D3A88F', .7, False)); xx = u + (j % 2) * 9 + 9
                while xx < v: a(pth([(xx, yy), (xx, yy + 13)], 'none', '#DCD5CB' if t == 'walk' else '#D3A88F', .7, False)); xx += 22
                yy += 13; j += 1
            tb = o.get('shops') and q - p > 3.4 and (p == 0 or q > w - .1)
            if tb: xs = u + .95 * k if p == 0 else v - .95 * k; top += [tableT(xs, y1 + 18 + i * 32, k) for i in range(4)]; u, v = (u + 2 * k, v) if p == 0 else (u, v - 2 * k)
            for i in range(int(o.get('people', 1) * max(3, min(15, (v - u) / k * 3)))): top.append(manT(u + .35 * k + (v - u - .7 * k) * rnd.random(), y1 + 8 + (PLH - 16) * rnd.random(), k))
        if t == 'soil': top += [manT(u + (v - u) * (.3 + .4 * rnd.random()), y1 + 12 + i * 26, k) for i in range(5)]
        if t == 'bike': a(pth([(c, y1), (c, y2)], 'none', '#fff', 1.4, False, 'stroke-dasharray="9 7"')); top += ['<path d="M%.1f %.1fv%.1f" stroke="%s" stroke-width="2"/>' % (c, yy - .85 * k, 1.7 * k, INK) + manT(c, yy, k) for yy in (y1 + 34, y1 + 101)]
        if t in ('rail', 'grass'):
            for z in (c - 1.65 * k, c + 1.65 * k):
                a(''.join(pth([(z - 1.15 * k, yy), (z + 1.15 * k, yy)], 'none', '#A89C93', 1.6, False) for yy in range(int(y1) + 4, int(y2), 9)) + ''.join(pth([(z + e * k, y1), (z + e * k, y2)], 'none', LINE, 1.3, False) for e in (-.72, .72)))
            top.append('<rect x="%.1f" y="%.1f" width="%.1f" height="90" rx="6" fill="#fff" stroke="%s" stroke-width="1"/><rect x="%.1f" y="%.1f" width="%.1f" height="16" fill="#4C5963"/><rect x="%.1f" y="%.1f" width="%.1f" height="7" fill="%s"/>' % (c - 2.95 * k, y1 - 40, 2.6 * k, INK, c - 2.75 * k, y1 + 24, 2.2 * k, c - 2.75 * k, y1 + 9, 2.2 * k, RED))
        if t == 'trees':
            if o.get('runnel'): a('<path d="M%.1f %.1f%s" fill="none" stroke="%s" stroke-width="%.1f"/>' % (c, y1 - 4, ''.join('q%.1f 12 0 24' % (4 * (-1) ** i) for i in range(7)), WAT, .5 * k))
            top += [treeT(c, y1 + 24 + i * 78, max(1.45 * k, 15)) for i in range(2)]
        if t == 'park':
            top += [carT(c, y1 + 14 + i * 5.6 * k, k) for i in range(1 + int(PLH / 5.6 / k))]
            a(''.join(pth([(u, yy), (v, yy)], 'none', '#fff', 1.4, False) for yy in [y1 + 14 + (i + .5) * 5.6 * k for i in range(6)] if yy < y2))
    if cars_ and not o.get('nozebra'):
        p, q = cars_[0][1], cars_[-1][2]; p, q = (min([p] + [x[1] for x in X if x[0] == 'park']), max([q] + [x[2] for x in X if x[0] == 'park'])) if 0 else (p, q); u = a0 + p * k + 3
        while u < a0 + q * k - 6: a('<rect x="%.1f" y="%.1f" width="6.5" height="38" fill="#fff" stroke="#C9C0B5" stroke-width=".5"/>' % (u, my - 12)); u += 13.5
    if len(cars_) == 2 and abs(cars_[0][2] - cars_[1][1]) < .01 and not o.get('oneway'): z = a0 + cars_[0][2] * k; a(pth([(z, y1), (z, y2)], 'none', '#8D847B', 1.5, False, 'stroke-dasharray="11 8"'))
    for i, (t, p, q) in enumerate(cars_[:2]): top.append(carT(a0 + (p + q) / 2 * k, y1 + 14 if i == 0 else y2 - 14, k, RED if i == 0 else '#B9CBDA'))
    out += top; a('</g>')
    for e in ([a0] if L[1] == 'b' else []) + ([a0 + w * k] if R[1] == 'b' else []): a(pth([(e, y1), (e, y2)], 'none', RED, 3.4, False))
    y = y2 + 15; a(pth([(a0, y), (a0 + w * k, y)], 'none', INK, 1.2, False) + ''.join(pth([(e, y - 6), (e, y + 6)], 'none', INK, 1.2, False) for e in (a0, a0 + w * k))); lb = f1(w) + ' m'; big = w * k > 90
    a(('<rect x="%.1f" y="%.1f" width="58" height="16" fill="#F6F4EF"/>' % (cx - 29, y - 8) if big else '') + T(cx if big else a0 + w * k + 12, y + 5, lb, 15, INK, 600, 'middle' if big else 'start'))
    return ''.join(out)
SHOP = lambda f=4: ('Shops', 'b', dict(f=f, g=4, shop=True)); HOME = lambda f=3: ('Homes', 'b', dict(f=f)); BLD = ('Buildings', 'b', dict(f=3)); OPEN = lambda t, **q: (t, 'g', q); C6 = [RED, '#1E1512', '#8E7566', '#5C93B5', '#E0B23C', '#6F7F2A']; WB = 'Walk and|bikes'
ALT1 = ('Alternative 1: a section for each type of street', [
    ('Main street with train', '40 m wide, 2.7 km', [('walk', 'Walk', 6.5), ('bike', 'Bikes', 2.5), ('cars', 'Cars', 3), ('grass', 'Train on grass', 16), ('cars', 'Cars', 3), ('bike', 'Bikes', 2.5), ('walk', 'Walk', 6.5)], SHOP(), SHOP(), dict(shops=1, treesin=('walk',), lamp=[(9, 1), (31, -1)])),
    ('Cross street', '17 m wide, 4.4 km', [('walk', 'Walk', 2.5), ('trees', 'Trees', 1.5), ('bike', 'Bikes', 1.5), ('cars', 'Cars', 3), ('cars', 'Cars', 3), ('bike', 'Bikes', 1.5), ('trees', 'Trees', 1.5), ('walk', 'Walk', 2.5)], ('Offices, labs', 'b', dict(f=3, g=4)), ('Offices, labs', 'b', dict(f=3, g=4)), {}),
    ('Street by the homes', '13 m wide, all new streets 6.4 km', [('walk', 'Walk', 2), ('trees', 'Trees', 1.3), ('cars', 'Cars', 3.2), ('cars', 'Cars', 3.2), ('trees', 'Trees', 1.3), ('walk', 'Walk', 2)], HOME(), OPEN('Canal and fields', canal=8.5, c=FIELD), {}),
    ('Brick lane, no cars', '12 m wide, 3.8 km', [('brick', 'Walk and bikes', 5.6), ('water', '', .8), ('brick', 'Walk and bikes', 5.6)], ('Labs', 'b', dict(f=3, g=4)), ('Offices, shops', 'b', dict(f=3, g=4, shop=True)), dict(people=1.2)),
    ('Green walk', '5 m wide, 5.5 km', [('walk', 'Walk and bikes', 5)], OPEN('Park', c=GRASS, trees=8, at=3.2), OPEN('Park and canal', c=GRASS, trees=8, at=3.2, canal=11.6), dict(people=1.4)),
    ('Field lane', '4 m wide, 6.7 km', [('soil', 'Tractors and walk', 4)], OPEN('Fields', rows=9), OPEN('Fields', rows=9), dict(people=.4))])
TEAM = ('Our alternative: a section for each type of street', [
    ('Main street with rail', '27 m wide, 3.5 km', [('walk', WB, 5), ('trees', 'Trees', 1.8), ('cars', 'Cars', 3.2), ('rail', 'Light rail', 7), ('cars', 'Cars', 3.2), ('trees', 'Trees', 1.8), ('walk', WB, 5)], SHOP(3), SHOP(3), dict(shops=1, runnel=1, lamp=[(6.6, 1), (20.4, -1)])),
    ('Cross street', '22.4 m wide, 3.3 km', [('walk', WB, 4), ('trees', 'Trees', 1.8), ('park', 'Parking', 2.2), ('cars', 'Cars', 3.2), ('cars', 'Cars', 3.2), ('park', 'Parking', 2.2), ('trees', 'Trees', 1.8), ('walk', WB, 4)], SHOP(3), SHOP(3), dict(shops=1, runnel=1)),
    ('Link', '16 m wide, 0.7 km', [('walk', WB, 3.5), ('trees', 'Trees', 1.5), ('cars', 'Cars', 3), ('cars', 'Cars', 3), ('trees', 'Trees', 1.5), ('walk', WB, 3.5)], HOME(), HOME(), dict(runnel=1)),
    ('Around blocks', '14 m wide, 8.2 km', [('walk', WB, 3), ('trees', 'Trees', 1.25), ('cars', 'Cars', 2.75), ('cars', 'Cars', 2.75), ('trees', 'Trees', 1.25), ('walk', WB, 3)], HOME(), HOME(), dict(runnel=1)),
    ('Lane', '6 m wide, 17.1 km', [('walk', 'Walk and bikes', 6)], HOME(), HOME(), dict(people=1.7)),
    ('Walk and bike', '6 m wide, 6.7 km', [('walk', 'Walk and bikes', 6)], OPEN('Park or fields', c=GRASS, trees=8, at=3), OPEN('Park or fields', c=GRASS, trees=8, at=3), dict(people=1.7))])
NOW = ('Today: a section for each type of street', [
    ('Street with the metro', 'Calle Real de Armilla, 12.2 m wide', [('walk', 'Walk', 5.2), ('rail', 'Metro', 6), ('walk', 'Walk', 1)], BLD, BLD, {}),
    ('Main street of the town', 'Calle Real de Motril, Armilla, 17.9 m wide', [('walk', 'Walk', 2.8), ('park', 'Parking', 2.2), ('cars', 'Cars', 3.5), ('cars', 'Cars', 3.5), ('park', 'Parking', 2.2), ('walk', 'Walk', 3.7)], BLD, BLD, {'oneway': 1}),
    ('Road along the base', 'Carretera de Gabia, Churriana, 21.3 m wide', [('bike', 'Bikes', 2.3), ('trees', 'Trees', 3.2), ('walk', 'Walk', 1.8), ('cars', 'Cars', 4), ('cars', 'Cars', 4.1), ('park', 'Parking lane', 4.9), ('walk', 'Walk', 1)], OPEN('The base'), HOME(2), dict(people=.6)),
    ('Street between homes', 'Calle Toril, Churriana, 8 m wide', [('walk', 'Walk', 1.6), ('cars', 'Cars', 3.4), ('park', 'Parking', 2), ('walk', 'Walk', 1)], HOME(2), HOME(2), dict(people=.6)),
    ('Road between the fields', 'Las Gabias to Alhendín, 8.6 m wide', [('edge', '', .8), ('cars', 'Cars', 3.5), ('cars', 'Cars', 3.5), ('edge', '', .8)], OPEN('Fields', c='#E6DDBD'), OPEN('Fields', rows=8), dict(nozebra=1)),
    ('Walk and bike path', 'Along the Río Dílar, 2.5 m wide', [('soil', WB, 2.5)], OPEN('River bank', c=GRASS, trees=6, at=4.5), OPEN('Fields', rows=9), dict(people=.8))])
ff = ''.join("@font-face{font-family:P;font-weight:%d;src:url('file://%s/%s')}" % (w, os.environ['FONT_DIR'], f) for w, f in ((400, 'IBMPlexSans-Regular.ttf'), (600, 'IBMPlexSans-SemiBold.ttf')))
if __name__ == '__main__':
    for fn, (title, P) in (('today', NOW), ('alt1', ALT1), ('team', TEAM)):
        rnd.seed(7); b = T(60, 72, title, 40, INK, 600)
        for i, p in enumerate(P):
            name, sub, zz, L, R, o = p; assert abs(sum(z[2] for z in zz) - float(sub.split(' m wide')[0].split()[-1])) < .01, name
            b += panel(60 + (i % 3) * (PW + GT), 98 + (i // 3) * (PH + 34), i, name, sub, C6[i], zz, L, R, o)
        open(os.path.join(sys.argv[1], fn + '.html'), 'w').write('<!doctype html><meta charset="utf-8"><style>%s@page{size:800mm 450mm;margin:0}*{margin:0}svg{display:block;font-family:P;width:800mm;height:450mm}</style><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2000 1125"><rect width="2000" height="1125" fill="#F6F4EF"/>%s</svg>' % (ff, b))
