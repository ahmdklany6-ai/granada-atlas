"""Draws section_continue.py's section_data.json: section_all.html (whole line, five states, 1:4,000) and section_base.html (the base, today and our plan, 1:2,000).
Style after section L1: solid earth, houses joined to the ground, landmarks in outline, names in a band above. Red = our plan. 1 unit = 1 mm.
Old states: land use read by eye from the IGN 1:50,000 map of 1931 (airfield 2,373-3,274 m, tree crops from 5,080 m) and the 1956-57 flight (the whole base is open ground);
in 1970 and 1990 every unbuilt stretch outside the base is taken as fields. Crops and field trees are signs, not surveyed plants.
usage: VEX=2 (heights times 2, written on the sheet; default true scale) FONT_DIR=... section_continue_draw.py <out dir>"""
import os, sys, json, math, random
from shapely.geometry import box, Polygon, LineString
from shapely.ops import unary_union as U
VEX = float(os.environ.get('VEX', 1)); O = sys.argv[1]; D = json.load(open(O + '/section_data.json')); FD = os.environ['FONT_DIR']
EARTH, BACK, RED, RED2, INK, GRN, BLUE, MID = '#776E63', '#B9B1A6', '#992B2A', '#D9A79F', '#2A2623', '#66813F', '#3F8FB5', '#8F877C'
import bisect
def gd(s): s = min(max(s, 0), D['sm'][-1]); i = min(int(s // 5), len(D['gz']) - 2); f = s / 5 - i; return D['gz'][i] * (1 - f) + D['gz'][i + 1] * f
CAT = 2670                                                       # the Cathedral to the start of the line, m
RIV = next(a for a, n, w in D['WAT'] if n == 'Río Dílar'); DIT = [a for a, n, w in D['WAT'] if n != 'Río Dílar']; S0, S1 = D['S0'], D['S1']; AIR = (2373, 3274)
HX = ', heights ×%g' % VEX if VEX != 1 else ''
STATES = [('1940', '1931'), ('1970', '1970'), ('1990', '1990'), ('today', 'today'), ('plan', 'our plan')]
class Sec:
    def __init__(z, a, b, k, x0): z.a, z.b, z.k, z.x0, z.v = a, b, k, x0, k * VEX
    def X(z, s): return z.x0 + (s - z.a) * z.k
    def poly(z, pts, y0, **kw): return '<path d="M%sZ" %s/>' % ('L'.join('%.2f,%.2f' % (z.X(s), y0 - (h - 660) * z.v) for s, h in pts), ' '.join('%s="%s"' % (k.replace('_', '-'), v) for k, v in kw.items()))
    def geo(z, g, y0, **kw):
        d = ''.join('M%sZ' % 'L'.join('%.2f,%.2f' % (z.X(s), y0 - (h - 660) * z.v) for s, h in r.coords) for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' for r in (q.exterior, *q.interiors))
        return '<path d="%s" fill-rule="evenodd" %s/>' % (d, ' '.join('%s="%s"' % (k.replace('_', '-'), v) for k, v in kw.items()))
    def tree(z, s, y0, h, c, w, rnd, fill='none'):
        k, x, y = z.k, z.X(s), y0 - (gd(s) - 660) * z.v; r = h * .36; cy = y - (h - r) * z.v; p = []
        for i in range(9): a = 2 * math.pi * i / 9; q = r * k * rnd.uniform(.84, 1.12); p.append((x + q * math.cos(a), cy + q * VEX * 1.08 * math.sin(a)))
        m = [((p[i][0] + p[(i + 1) % 9][0]) / 2, (p[i][1] + p[(i + 1) % 9][1]) / 2) for i in range(9)]
        return '<path d="M%.2f,%.2fV%.2f" stroke="%s" stroke-width="%s"/><path d="M%.2f,%.2f%sZ" fill="%s" stroke="%s" stroke-width="%s"/>' % (x, y, cy + r * z.v, c, w, *m[-1], ''.join('Q%.2f,%.2f %.2f,%.2f' % (*p[i], *m[i]) for i in range(9)), fill, c, w)
    def ground(z, st):
        ss = [z.a + i * 5 for i in range(int((z.b - z.a) / 5))] + [z.b]; p = []
        for s in ss:
            if abs(s - RIV) < 14: continue
            p.append((s, gd(s)))
        g = gd(RIV); p += [(RIV - 13, gd(RIV - 13)), (RIV - 8, g - 2.2), (RIV + 8, g - 2.2), (RIV + 13, gd(RIV + 13))]; return sorted(p)
    def draw(z, st, y0, bottom, lw=.18, big=False):
        rnd = random.Random(5); o = ''; plan = st == 'plan'; Y = {'1940': 1940, '1970': 1970, '1990': 1990}.get(st, 99999); gl = z.ground(st)
        hs = [b for b in D['BLD'] if (b['y'] is not None and b['y'] <= Y or Y > 9999) and b['s1'] > z.a and b['s0'] < z.b]
        bx = lambda b, dz=0: box(max(b['s0'], z.a), min(gd(b['s0']), gd(b['s1'])) - 3, min(b['s1'], z.b), max(gd(b['s0']), gd(b['s1'])) * .5 + min(gd(b['s0']), gd(b['s1'])) * .5 + b['h'])
        mark = lambda b: b['inb'] and b['a'] > 1400 or b['nm'] == 'Nevada Shopping'
        o += z.geo(U([bx(b) for b in hs if not b['cut'] and not mark(b)]), y0, fill=BACK)
        for b in sorted([b for b in hs if mark(b)], key=lambda b: -b['d']): o += z.geo(bx(b), y0, fill='#fff', stroke=INK, stroke_width=lw * 1.3)
        if plan:
            for b in sorted(D['NEW'], key=lambda b: -b['d']):
                if b['s1'] < z.a or b['s0'] > z.b: continue
                g = bx(b); o += z.geo(g, y0, fill=RED if b['cut'] else RED2, stroke='#fff', stroke_width=lw)
                if big:
                    n = round(b['h'] / b['fh']); y = g.bounds[1] + 3
                    for i in range(1, n): yy = y0 - (y + i * b['fh'] - 660) * z.v; o += '<path d="M%.2f,%.2fH%.2f" stroke="#fff" stroke-width=".22"/>' % (z.X(g.bounds[0]), yy, z.X(g.bounds[2]))
        o += z.geo(U([bx(b) for b in hs if b['cut'] and not mark(b)]), y0, fill=EARTH)
        # crops: farmland outside today; the plan's fields; before the walls the land west of the camp
        cr = [(a, b) for a, b in D['farm']] + (D['FLD'] if plan else []) + []
        if Y < 9999:
            occ = sorted([(b['s0'] - 12, b['s1'] + 12) for b in hs] + [(RIV - 18, RIV + 18), AIR if st == '1940' else (S0, S1)]); cr, e = [], 0
            for a, b in occ + [(D['LEN'], D['LEN'])]:
                if a - e > 60: cr.append((e, a))
                e = max(e, b)
            if st == '1940': cr = [(a, min(b, 5080)) for a, b in cr if a < 5080]; o += ''.join(z.tree(s_, y0, rnd.uniform(5, 6.5), GRN, lw, rnd, '#fff') for s_ in range(5095, 6440, 16) if z.a < s_ < z.b)
        for a, b in cr:
            s = max(a, z.a) + 2; stp = 4 if big else 8
            while s < min(b, z.b) - 1: x, y = z.X(s), y0 - (gd(s) - 660) * z.v; h = 1.5 * z.v if big else 1.0; o += '<path d="M%.2f,%.2fv-%.2fM%.2f,%.2fl-%.2f,-%.2fM%.2f,%.2fl%.2f,-%.2f" stroke="%s" stroke-width="%s"/>' % (x, y, h, x, y, h * .5, h * .8, x, y, h * .5, h * .8, GRN, lw); s += stp
        if plan:
            last = -99
            for s in sorted(D['TNEW']):
                if z.a < s < z.b and s - last > 5: o += z.tree(s, y0, rnd.uniform(7, 9.5), GRN, lw, rnd, '#fff'); last = s
            for s in D['TRN']:
                x, y = z.X(s), y0 - (gd(s) - 660) * z.v; k = z.k; o += '<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" rx="%.2f" fill="#1E4E79"/>' % (x - 1.6 * k, y - 4 * z.v, 3.2 * k, 3.7 * z.v, .6 * k)
        if st == 'today':
            for s in (S0, S1): o += '<path d="M%.2f,%.2fv-%.2f" stroke="%s" stroke-width="%s"/>' % (z.X(s), y0 - (gd(s) - 660) * z.v, 6 * z.v, RED, lw * 3)
        o += z.poly([(z.a, 660 - (bottom - y0) / z.v)] + gl + [(z.b, 660 - (bottom - y0) / z.v)], y0, fill=EARTH)
        o += z.poly([(RIV - 9.5, gd(RIV) - 1.4), (RIV + 9.5, gd(RIV) - 1.4), (RIV + 8, gd(RIV) - 2.3), (RIV - 8, gd(RIV) - 2.3)], y0, fill=BLUE)
        return o
t = lambda x, y, s, sz, c=INK, a='middle', w=400, sp=0, r=0: '<text x="%.2f" y="%.2f" font-size="%s" fill="%s" text-anchor="%s" font-weight="%d" letter-spacing="%s"%s>%s</text>' % (x, y, sz, c, a, w, sp, ' transform="rotate(%d %.2f %.2f)"' % (r, x, y) if r else '', s)
def band(z, y, towns, spots, sz):
    """double line cut by distance marks, as in L1: metres from the Cathedral"""
    o, m = '', [q for q in range(3000, 9500, 500) if z.a + 40 < q - CAT < z.b - 40]; e = [z.X(z.a)] + [z.X(q - CAT) for q in m] + [z.X(z.b)]; h = sz * .55; g = sz * 2
    for i, (a, b) in enumerate(zip(e, e[1:])):
        a, b = a + (g if i else 0), b - (g if i < len(m) else 0); l = 'L%.2f,%.2f' % (a - h, y); o += '<path d="M%.2f,%.2fL%.2f,%.2f%sL%.2f,%.2fL%.2f,%.2f%s" fill="none" stroke="%s" stroke-width=".25"/>' % (b, y - h, a, y - h, l if i else 'M%.2f,%.2f' % (a, y + h), a, y + h, b, y + h, 'M%.2f,%.2fL%.2f,%.2fL%.2f,%.2f' % (b, y - h, b - h, y, b, y + h) if i < len(m) else '', INK)
    for q in m: o += t(z.X(q - CAT), y + sz * .22, '%d m' % q, sz * .62, INK)
    for s, n in towns: o += t(z.X(s), y - sz * 1.5, n, sz * 1.15, INK, sp=sz * .22, w=600)
    for s, n in spots:
        w = len(n) * sz * .36 + 2; o += '<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="#fff"/>' % (z.X(s) - w / 2, y + h - .6, w, 1.2) + t(z.X(s), y + h + sz * .22, n, sz * .62)
    return o
ff = ''.join("@font-face{font-family:P;font-weight:%d;src:url('file://%s/%s')}" % (w, FD, f) for w, f in ((400, 'IBMPlexSans-Regular.ttf'), (600, 'IBMPlexSans-SemiBold.ttf')))
def page(name, W, H, body): open(O + '/' + name + '.html', 'w').write('<!doctype html><meta charset="utf-8"><style>%s@page{size:%dmm %dmm;margin:0}*{margin:0}svg{display:block;width:%dmm;height:%dmm;font-family:P}</style><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d"><rect width="%d" height="%d" fill="#fff"/>%s</svg>' % (ff, W, H, W, H, W, H, W, H, body))
def scalebar(x, y, k, m, sz): return '<path d="M%.2f,%.2fv-2v2h%.2fv-2" fill="none" stroke="%s" stroke-width=".4"/>' % (x, y, m * k, INK) + t(x + m * k / 2, y + sz * 1.1, '%d m' % m, sz)
lab = lambda Z, y0, L, sz, a, c: ''.join('<path d="M%.2f,%.2fV%.2f" stroke="#fff" stroke-width=".3"/>' % (Z.X(s), y0 - (gd(s) - 660) * Z.v + 1.5, y0 + a) + t(Z.X(s), y0 + c, n, sz, '#fff', 'middle', 600) for s, n in L)
NAMES = {'1940': [(1000, 'Fields'), (2820, 'Airfield'), (3850, 'Fields'), (5750, 'Tree crops')], '1970': [(1000, 'Fields'), (2700, 'Hangars'), (3560, 'Open ground'), (5200, 'Fields')], '1990': [(1300, 'Fields'), (2700, 'Hangars'), (3560, 'Open ground'), (5200, 'Fields')],
         'today': [(702, 'Shopping centre'), (S0, 'Fence'), (2700, 'Hangars'), (3560, 'Open ground'), (S1, 'Fence'), (5000, 'Fields')], 'plan': [(2398, 'Train'), (2700, 'Hangars'), (3107, 'Offices'), (3250, 'Main street'), (3643, 'Labs'), (3760, 'Train'), (4100, 'Fields'), (RIV, 'River'), (5000, 'Fields')]}
# ---- the whole line
A, B_ = 0, 6520; Z = Sec(A, B_, .25, 40); W, H = 1800, 610; b = ''
b += t(40, 34, 'From Armilla to Alhendín', 15, INK, 'start', 600)
b += band(Z, 78, [(1500, 'ARMILLA'), ((S0 + S1) / 2, 'AIR BASE'), (6300, 'ALHENDÍN')], [(445, 'Ring road'), (2155, 'Calle Granada'), (2700, 'Hangars'), (RIV, 'Río Dílar'), (6190, 'Calle Real')], 6)
for i, (st, n) in enumerate(STATES):
    y0 = 134 + i * 88; b += '<g id="%s">%s</g>' % (st, Z.draw(st, y0, y0 + 26)) + lab(Z, y0, NAMES[st], 5.6, 5, 12); b += t(Z.X(B_) + 12, y0 - 14 * VEX, n, 9, RED if st == 'plan' else INK, 'start', 600)
b += scalebar(40, 570, .25, 500, 6); b += t(180, 576.5, '1:4,000' + HX, 6, INK, 'start')
page('section_all', W, H, b)
# ---- the base, close
A, B_, K = 2200, 4720, .8; Z = Sec(A, B_, K, 40); W, H = 2096, 610; b = t(40, 42, 'The base in the section', 19, INK, 'start', 600)
b += band(Z, 104, [(2310, 'ARMILLA'), ((S0 + S1) / 2, 'AIR BASE'), (4640, 'VEGA')], [(RIV, 'Río Dílar')], 8)
for i, (st, n, L) in enumerate((('today', 'Today', [(S0, 'Fence'), (2700, 'Hangars'), (3560, 'Open ground'), (S1, 'Fence'), (4650, 'Fields')]), ('plan', 'Our plan', [(2398, 'Train'), (2700, 'Hangars, public'), (2905, 'Food workshops'), (3107, 'Offices, shops below'), (D['MS'][0], 'Main street'), (3643, 'Labs'), (D['TRN'][1], 'Train'), (4100, 'Fields'), (RIV, 'River'), (4650, 'Fields')]))):
    y0 = 245 + i * 215; b += '<g id="%s">%s</g>' % (st, Z.draw(st, y0, y0 + 60, .25, True)) + lab(Z, y0, L, 9, 14, 25) + t(40, y0 - 40 - 22 * VEX, n, 14, RED if st == 'plan' else INK, 'start', 600)
# where the line runs
xs_, ys_ = zip(*D['line']); k = .0125; px, py = W - 90, 12; q = lambda c: '%.2f,%.2f' % (px + (c[0] - 446050) * k, py + (4112000 - c[1]) * k)
b += '<g id="plan_small"><path d="M%sZ" fill="%s"/><path d="M%s" fill="none" stroke="%s" stroke-width=".9"/></g>' % ('L'.join(map(q, D['base'])), BACK, 'L'.join(map(q, D['line'])), RED)
b += t(px + 3, py + 4, 'Armilla', 6, INK, 'start') + t(px + (442880 - 446050) * k - 3, py + 5100 * k, 'Alhendín', 6, INK, 'end') + '<path d="M%.2f,%.2fl2.4,7l-2.4,-1.6l-2.4,1.6z" fill="%s"/>' % (px + 40, py + 14, INK) + t(px + 40, py + 27, 'N', 5)
b += scalebar(40, 572, K, 200, 7) + t(210, 579.7, '1:1,250' + HX, 7, INK, 'start')
page('section_base', W, H, b)
