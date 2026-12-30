"""Unit 03: one long section through the whole base, on the same line for today, alternative 1 (the team's) and alternative 2 (fields and labs), 800 x 450 mm (30 Dec 2026).
The line runs from Churriana (443000-1000, 4109700+1000) to the south-east (443000+1300, 4109700-700); seen from the south-west. Under each cut: the uses along it with
their lengths, and a band of the plan. Ground: MDT25 (25 m cells), the same ground in all three. Footprints, floors: MODEL (their Rhino), TOWN_JSON (alternative 2), OSM (today;
a building without floors in OSM is drawn with 2). Trees, crops and trains are drawn, not measured. Heights are exaggerated, the factor is written on the page.
Usage: FONT_DIR, MODEL, TOWN_JSON, GEO_PKL in the environment; base_section.py <out dir>  -> long_all.html, long_today.html, long_alt1.html, long_alt2.html"""
import json, os, sys, math, glob, pickle, random
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from shapely.geometry import Polygon, LineString, Point, box, shape
from shapely.ops import unary_union as U, transform
from shapely.affinity import affine_transform
from pyproj import Transformer
sys.argv, OUT = [sys.argv[0]], sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
RED, INK, GREY = '#992B2A', '#29100C', '#7A6F68'; WAT, PARKC, FIELDC, HOMEC, SHOPC, OFFC, LABC, SCHC, OLDC, PUBC, STU = '#7FB0D6', '#B7C07A', '#ECECD5', '#F2D0CB', '#C7716B', '#C99A8B', '#A9BFDC', '#C9A050', '#E7CF95', '#D98A5B', '#E9B48F'
A0, A1 = (-1000, 1000), (1300, -700); L0 = math.dist(A0, A1); ux, uy = (A1[0] - A0[0]) / L0, (A1[1] - A0[1]) / L0      # along the line; the far side is up
M = [ux, uy, -uy, ux, -(A0[0] * ux + A0[1] * uy), -(-A0[0] * uy + A0[1] * ux)]; st_ = lambda g: affine_transform(g, M); WAY = LineString([(0, 0), (L0, 0)])
def ring(q):
    f = lambda r: r if isinstance(r[0], (list, tuple)) else [(r[i], r[i + 1]) for i in range(0, len(r), 2)]
    return (Polygon(f(q)) if isinstance(q[0], (int, float)) else Polygon(f(q[0]), [f(r) for r in q[1:]])).buffer(0)
polys = lambda g: [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and p.area > .3]
man = json.load(open(ROOT + '/data/manifest.json'))['terrain']['dem']; Z = gaussian_filter(np.fromfile(ROOT + '/data/' + man['file'], '<i2').reshape(801, 801).astype(float), 1.2)
def h(s, t=0): x, y = 443000 + A0[0] + s * ux - t * uy, 4109700 + A0[1] + s * uy + t * ux; return float(map_coordinates(Z, [[(man['oy'] - y) / man['py'] - .5], [(x - man['ox']) / man['px'] - .5]], order=1)[0])
S0, S1 = 90, 2690; GS = np.arange(S0 - 10, S1 + 11, 10.); GH = gaussian_filter(np.array([h(s) for s in GS]), 2); gr = lambda s: float(np.interp(s, GS, GH)); LOW = GH.min()
near = box(S0 - 5, -130, S1 + 5, 130)
# ---- the three states: ground (colour, polygon) from below, buildings (polygon, [levels]), trees, water, words
m = json.load(open(os.environ['MODEL'])); D = json.load(open(os.environ['TOWN_JSON'])); GEO = pickle.load(open(os.environ['GEO_PKL'], 'rb'))
Gm = {k: st_(U([ring(r) for r in v])).intersection(near) for k, v in m['ground'].items()}; base = st_(U([ring(r) for r in m['ground']['Base']]))
SIDE = 'Homes of today'; clip = lambda gs: st_(U(gs)).intersection(near); Zd = {k: clip([ring(p) for p in v]) for k, v in D['zones'].items()}; Rb = {k: clip([ring(p) for p in v]) for k, v in D['ribbons'].items()}
mvg = lambda g: affine_transform(g, [1, 0, 0, 1, -443000, -4109700]); RAILN = [st_(mvg(l)) for l in GEO['TRAIN']]
T = Transformer.from_crs(4326, 25830, always_xy=True).transform
def osm(kind):
    o = {}
    for fn in glob.glob(ROOT + '/data/vec/%s/*_*.json' % kind):
        try: x, y = (int(v) * 1000 for v in os.path.basename(fn)[:-5].split('_')[:2])
        except ValueError: continue
        if box(x - 443000, y - 4109700, x - 442000, y - 4108700).buffer(200).intersects(LineString([A0, A1])):
            for q in json.load(open(fn)).get('features', []):
                g = st_(mvg(transform(T, shape(q['geometry']))))
                if g.intersects(near): o[json.dumps(q['geometry'])] = (q['properties'], g)
    return list(o.values())
ob, os_, lu = osm('buildings'), osm('streets'), osm('landuse'); WD = {'primary': 11, 'secondary': 9, 'tertiary': 8, 'residential': 7, 'unclassified': 7, 'living_street': 6, 'cycleway': 2.5}
roads = U([g.buffer(WD[p['hw']] / 2) for p, g in os_ if p['hw'] in WD]).difference(base.buffer(-3)); tiny = U([g.buffer(1.3) for p, g in os_ if p['hw'] not in WD and p['hw'] != 'proposed']).difference(base.buffer(-3))
lev = lambda n, g=3.3: [0.] + [g + 3.3 * i for i in range(n)]
town = [(st_(ring(b[1])), lev(int(b[0]) or 2)) for b in D['town']]; town = [(g, z) for g, z in town if g.intersects(near) and g.centroid.distance(base) > 2]
def num(v):
    try: return max(1, int(float(v)))
    except (TypeError, ValueError): return 2
inb = [(g, lev(num(p.get('lv')))) for p, g in ob if g.intersects(base) and g.geom_type == 'Polygon']; print('buildings of today inside the base, near the line', len(inb), '| on it', sum(g.intersects(WAY) for g, z in inb))
print('land use on the line today:', sorted({(round(g.intersection(WAY).bounds[0]), round(g.intersection(WAY).bounds[2]), json.dumps(p)[:110]) for p, g in lu if g.intersects(WAY)})[:30])
rwy = st_(LineString([(555.3, 790.8), (503.3, -507.7)]).buffer(15, cap_style=2)).intersection(near)
ground0 = [('#DAD6CF', roads), ('#E4E1DB', tiny)]
STATES = {}
STATES['today'] = dict(title='Today', sub='The air base is closed: open ground, the runway and a fence around it', ground=[('#EEEBDD', base.intersection(near)), ('#8C8680', rwy)] + ground0, b=inb + town, trees=[], water=[], canals=None,
    uses=[('Air base, open ground', '#E3DFC8', base.difference(rwy)), ('Runway', '#8C8680', rwy)], call=[('Runway', rwy, 0)], grass=[base.difference(rwy)])
F, Gg = Gm['Fields'], Gm['Gardens and green walks']
STATES['alt1'] = dict(title='Alternative 1', sub='Homes go on from Churriana, then the park, the fields, the main street and the farming school',
    ground=[('#F4F1EB', base.intersection(near)), (FIELDC, F), (PARKC, Gg), (PARKC, Gm['River park']), (HOMEC, Gm['Homes, land']), (SHOPC, Gm['Shops and homes, land']), (OFFC, Gm['Offices, land']), (SCHC, Gm['Farming school, land']), (OLDC, Gm['Old base, land']), ('#D9DFA9', Gm['Test fields']), ('#D9CFA0', Gm['Field lanes'].intersection(F.buffer(4))), ('#E8E2D9', Gm['Pavements']), ('#D2CBC1', U([Gm['Cross streets'], Gm['New streets']])), ('#EFDCCB', Gm['Lanes for people and bikes']), (WAT, Gm['Water channels and pool']), (RED, Gm['Main street']), ('#3B4F6B', Gm['Train'])] + ground0,
    b=[(st_(ring(b['p'])), b['z']) for b in m['buildings']] + town, trees=[(t[0], t[1]) for t in m['trees']], canals=Gm['Water channels and pool'],
    uses=[('Shops below, homes above', SHOPC, Gm['Shops and homes, land']), ('Homes', HOMEC, Gm['Homes, land']), ('Park', PARKC, Gg), ('Fields', FIELDC, F), ('Main street', RED, Gm['Main street']), ('Offices', OFFC, Gm['Offices, land']), ('Farming school', SCHC, Gm['Farming school, land'])],
    call=[('Light rail', Gm['Train'], 1), ('Cross street', Gm['Cross streets'], 0), ('Main street with rail', Gm['Main street'], 1)], grass=[F])
ZN = Zd; oth = lambda k: next(v for q, v in ZN.items() if q.startswith(k))
STATES['alt2'] = dict(title='Alternative 2', sub='A thin row of homes, the fields, and labs and offices around the main street',
    ground=[('#F4F1EB', base.intersection(near)), (FIELDC, oth('Fields')), (PARKC, oth('Gardens')), (SHOPC, oth('Homes north')), (HOMEC, oth('Homes').difference(oth('Homes north'))), (OFFC, oth('Offices')), (LABC, oth('Labs')), (SCHC, oth('University')), (OLDC, oth('Hangars')), (STU, oth('Student')), (PUBC, oth('Schools')), ('#D9CFA0', Rb['fieldlanes']), ('#E8E2D9', U([Rb['crosswalk'], Rb['streetwalk']])), ('#D2CBC1', U([Rb['cross'], Rb['street']])), ('#EFDCCB', U([Rb['lanes'], Rb['walks']])), (WAT, Rb['water']), (RED, Rb['main']), ('#3B4F6B', Rb['train'].difference(Rb['main']))] + ground0,
    b=[(st_(ring(p)), lev(b['f'], 3.3 if b['k'] in ('home',) else 4.)) for b in D['b'] for p in b['p'][:1]] + [(st_(ring(b)), [0, 7.]) for b in D['old']] + town, trees=[(t[0], t[1]) for t in D['trees']], canals=Rb['water'],
    uses=[('Homes, shops below', SHOPC, oth('Homes north')), ('Homes', HOMEC, oth('Homes').difference(oth('Homes north'))), ('Park', PARKC, oth('Gardens')), ('Fields', FIELDC, oth('Fields')), ('Main street', RED, Rb['main']), ('Offices, shops below', OFFC, oth('Offices').difference(Rb['main'])), ('Labs', LABC, oth('Labs'))],
    call=[('New train', Rb['train'].difference(Rb['main']), 1), ('Main street with train', Rb['main'], 1)], grass=[oth('Fields')])
f = lambda v: '%.1f' % v
TX = lambda x, y, s, z, c=INK, w=400, a='start', x_='': '<text x="%.1f" y="%.1f" font-size="%.1f" fill="%s" font-weight="%d" text-anchor="%s" %s>%s</text>' % (x, y, z, c, w, a, x_, s)
def spans(g, lo, hi):                                                                                                       # where the line runs through g
    i = WAY.intersection(g); return sorted((max(lo, q.bounds[0]), min(hi, q.bounds[2])) for q in getattr(i, 'geoms', [i]) if q.geom_type == 'LineString' and q.length > .4 and q.bounds[2] > lo and q.bounds[0] < hi)
def strip(name, x0, yg, lo, hi, W_, ve, PB, hall, cid):
    """yg = the line of the lowest ground; PB = half the plan band in units; returns svg and the y below it"""
    q = STATES[name]; k = W_ / (hi - lo); X = lambda s: x0 + (s - lo) * k; Y = lambda s, z=0: yg - (gr(s) - LOW + z) * k * ve; o = []; a = o.append; rnd = random.Random(3); LOW = min(gr(v) for v in np.arange(lo, hi, 10)); seg = np.arange(lo, hi + .1, 10)
    a('<clipPath id="a%s"><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f"/></clipPath><g clip-path="url(#a%s)">' % (cid, x0, yg - 400, W_, 440, cid))
    B = [(g.bounds, g, z) for g, z in q['b'] if g.bounds[2] > lo and g.bounds[0] < hi]
    far = sorted([(b, g, z) for b, g, z in B if 0 < b[1] < hall], key=lambda t: -t[0][1])
    for b, g, z in far:                                                                                                     # behind the cut
        s = (b[0] + b[2]) / 2; t = b[1] / hall; a('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#FBFAF7" stroke="%s" stroke-width=".7"/>' % (X(b[0]), Y(s, z[-1]), (b[2] - b[0]) * k, (z[-1] - z[0]) * k * ve + 2, '#A79E97' if t < .5 else '#C9C2BA'))
        if (z[-1] - z[0]) * k * ve > 9: a('<path d="%s" stroke="#D8D1C9" stroke-width=".6"/>' % ''.join('M%.1f %.1fh%.1f' % (X(b[0]), Y(s, v), (b[2] - b[0]) * k) for v in z[1:-1]))
    tr = [(s, t) for s, t in ((x * ux + y * uy + M[4], -x * uy + y * ux + M[5]) for x, y in q['trees']) if lo < s < hi and -6 < t < hall * .8]
    for s, t in sorted(tr, key=lambda p: -p[1]):
        hh = 6 + 2.5 * rnd.random(); r = 2.4 * k * (1 + ve) / 2; x, y = X(s), Y(s); a('<path d="M%.1f %.1fV%.1f" stroke="#5F6B33" stroke-width=".8"/><ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s" stroke="#5F6B33" stroke-width=".45"/>' % (x, y, y - hh * .5 * k * ve, x, y - hh * .68 * k * ve, r, hh * .34 * k * ve, '#B7C07A' if t < hall * .4 else '#CDD3A2'))
    for g in q['grass']:
        for u, v in spans(g, lo, hi): a('<path d="%s" stroke="%s" stroke-width=".8" fill="none"/>' % (''.join('M%.1f %.1fv-%.1f' % (X(s), Y(s), (1.1 + .5 * rnd.random()) * k * ve) for s in np.arange(u + 1, v, 3.2 / k)), '#8E9A4C' if name != 'today' else '#B3AE86'))
    earth = 'M%.1f %.1f' % (X(lo), yg + 26) + ''.join('L%.1f %.1f' % (X(s), Y(s)) for s in seg) + 'L%.1f %.1fZ' % (X(hi), yg + 26); a('<path d="%s" fill="#E4DCCF"/>' % earth)
    if q['canals'] is not None:
        for u, v in spans(q['canals'], lo, hi): a('<rect x="%.1f" y="%.1f" width="%.1f" height="5" fill="%s"/>' % (X(u), Y(u) - .5, max(2.6, (v - u) * k), WAT))
    a('<path d="M%s" fill="none" stroke="%s" stroke-width="2.4" stroke-linejoin="round"/>' % ('L'.join('%.1f %.1f' % (X(s), Y(s)) for s in seg), RED))
    n = 0
    for b, g, z in B:                                                                                                       # cut
        if not b[1] < 0 < b[3]: continue
        for u, v in spans(g, lo, hi):
            n += 1; s = (b[0] + b[2]) / 2; y0, y1 = Y(s, z[0]), Y(s, z[-1]); a('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#fff" stroke="%s" stroke-width="1.5"/>' % (X(u), y1, (v - u) * k, y0 - y1, RED) + '<path d="%s" stroke="%s" stroke-width=".8"/>' % (''.join('M%.1f %.1fh%.1f' % (X(u), Y(s, w), (v - u) * k) for w in z[1:-1]), RED))
    for w, g, train in q['call']:
        for u, v in spans(g, lo, hi)[:1]:
            c = (u + v) / 2
            if train:
                cs = [c] if v - u < 16 else [c - 2.2, c + 2.2]
                for z in cs: wd = 2.65 * k * 1.25; a('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="1" fill="#1B3557"/>' % (X(z) - wd / 2, Y(z, 3.7), wd, 3.4 * k * ve))
    a('</g>')
    # ---- names above
    for x, an in ((lo, 'start'), (hi, 'end')): (x in (S0, S1)) and a(TX(X(x) + (8 if an == 'start' else -8), (yg + 19 if an == 'start' else Y(x) + 24), '%.0f m above the sea' % gr(x), 12, GREY, 400, an))
    top = {}
    for w, g, train in q['call']:
        for u, v in spans(g, lo, hi)[:1]: top[w] = (u + v) / 2
    e0, e1 = base.intersection(WAY).bounds[0], base.intersection(WAY).bounds[2]; lab = [(v, w, RED if 'ain' in w or 'rail' in w else INK) for w, v in top.items()]
    lab += [(x, w, GREY) for x, w in ((S0 + 36 / k, 'Churriana'), (e1 + 115, SIDE)) if lo < x < hi]
    mx = lambda c, w=45: max([Y((max(b[0], c - w) + min(b[2], c + w)) / 2, z[-1]) * 0 + (gr(c) - LOW + z[-1]) * k * ve for b, g, z in B if b[2] > c - w and b[0] < c + w and -1 < b[1] < hall or b[1] < 0 < b[3] and b[2] > c - w and b[0] < c + w] + [(gr(c) - LOW + 11) * k * ve])
    for c, w, col in lab:
        y = yg - mx(c) - 16; a(('' if col == GREY else '<path d="M%.1f %.1fV%.1f" stroke="%s" stroke-width="1"/>' % (X(c), y + 5, Y(c, 4), col)) + TX(X(c), y, w, 15, col, 600 if col != GREY else 400, 'middle', 'stroke="#F6F4EF" stroke-width="5" paint-order="stroke" stroke-linejoin="round"'))
    for x in (e0, e1):                                                                                                      # the edge of the base
        if lo < x < hi: a('<path d="M%.1f %.1fV%.1f" stroke="%s" stroke-width="1.3" stroke-dasharray="6 4"/>' % (X(x), Y(x, 16 if ve > 2 else 20), yg + 30 + 34 + 2 * PB + 6, GREY))
    # ---- the uses along the line
    y = yg + 30; a('<rect x="%.1f" y="%.1f" width="%.1f" height="30" fill="#EFEBE4"/>' % (x0, y, W_)); R = []
    for w, c, g in q['uses']:
        for u, v in spans(g, lo, hi): R.append([u, v, w, c])
    R.sort(); J = []
    for r in R:                                                                                                             # over the small streets between two blocks of one use
        if J and J[-1][2] == r[2] and r[0] - J[-1][1] < 32: J[-1][1] = r[1]
        elif J and r[1] - r[0] < 34 and r[2] not in ('Main street', 'Runway'): continue
        else: J.append(r[:])
    for u, v, w, c in J:
        qx = (v - u) * k; a('<rect x="%.1f" y="%.1f" width="%.1f" height="30" fill="%s" stroke="#F6F4EF" stroke-width="1"/>' % (X(u), y, qx, c)); L_ = '%d m' % (round((v - u) / 5) * 5); fc = '#fff' if c in (RED, SHOPC, '#8C8680') else INK
        if w in ('Main street', 'Runway'): continue
        if qx > len(w) * 7 + 8 * len(L_): a(TX(X((u + v) / 2), y + 20, '<tspan font-weight="600">%s</tspan>  %s' % (w, L_), 13, fc, 400, 'middle'))
        elif qx > max(len(p) for p in w.split(', ')) * 6.1: ps = w.split(', '); a(TX(X((u + v) / 2), y + 13, ps[0] + (',' if len(ps) > 1 else ''), 11.5, fc, 600, 'middle') + TX(X((u + v) / 2), y + 25, ps[1] if len(ps) > 1 else L_, 11.5, fc, 600 if len(ps) > 1 else 400, 'middle'))
        elif qx > 30: a(TX(X((u + v) / 2), y + 20, L_, 11, fc, 400, 'middle'))
        else: pass
    # ---- the plan along the line
    y += 34; yc = y + PB; T_ = PB / k; W2 = box(lo, -T_, hi, T_); PT = lambda p: 'M' + 'L'.join('%.1f %.1f' % (X(c[0]), yc - c[1] * k) for c in p) + 'Z'; dr = lambda g: ''.join(PT(p.exterior.coords) + ''.join(PT(i.coords) for i in p.interiors) for p in polys(g))
    a('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#fff"/>' % (x0, y, W_, 2 * PB))
    for c, g in q['ground']:
        d = dr(g.intersection(W2)); d and a('<path d="%s" fill="%s" fill-rule="evenodd"/>' % (d, c))
    ins = [g for g, z in q['b'] if g.intersects(W2) and g.intersects(base)]; ous = [g for g, z in q['b'] if g.intersects(W2) and not g.intersects(base)]
    a('<path d="%s" fill="#CFCAC3"/>' % dr(U([g.intersection(W2) for g in ous])) + '<path d="%s" fill="#fff" stroke="#5A5450" stroke-width=".7"/>' % ''.join(dr(g.intersection(W2)) for g in ins))
    for tx, ty in q['trees']:
        s, t = tx * ux + ty * uy + M[4], -tx * uy + ty * ux + M[5]
        if lo + 3 < s < hi - 3 and abs(t) < T_ - 3: a('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#8E9A4C" fill-opacity=".8"/>' % (X(s), yc - t * k, 2.1 * k))
    a('<path d="M%.1f %.1fH%.1f" stroke="%s" stroke-width="1.6" stroke-dasharray="14 5 3 5"/>' % (x0, yc, x0 + W_, RED)); print(name, 'cut buildings', n, [(r[2], round(r[1] - r[0])) for r in J])
    return ''.join(o), y + 2 * PB
def north(x, y, r=17): vx, vy = uy, -ux; n_ = (x + vx * r, y + vy * r); b_ = (x - vx * r, y - vy * r); return '<path d="M%.1f %.1fL%.1f %.1f" stroke="%s" stroke-width="2"/><path d="M%.1f %.1fL%.1f %.1fL%.1f %.1f" fill="none" stroke="%s" stroke-width="2"/>' % (*b_, *n_, INK, n_[0] - vx * 8 - vy * 6, n_[1] - vy * 8 + vx * 6, *n_, n_[0] - vx * 8 + vy * 6, n_[1] - vy * 8 - vx * 6, INK) + TX(n_[0] + vx * 11, n_[1] + vy * 11 + 5, 'N', 15, INK, 600, 'middle')
def bar(x1, y, k, ve, metres): return '<path d="M%.1f %.1fv-8M%.1f %.1fv-8M%.1f %.1fH%.1f" stroke="%s" stroke-width="1.6"/>' % (x1, y, x1 - metres * k, y, x1 - metres * k, y, x1, INK) + TX(x1 - metres * k / 2, y - 9, '%d m' % metres, 14, INK, 600, 'middle')
ff = ''.join("@font-face{font-family:P;font-weight:%d;src:url('file://%s/%s')}" % (w, os.environ['FONT_DIR'], g) for w, g in ((400, 'IBMPlexSans-Regular.ttf'), (600, 'IBMPlexSans-SemiBold.ttf')))
def page(fn, b): open(os.path.join(OUT, fn), 'w').write('<!doctype html><meta charset="utf-8"><style>%s@page{size:800mm 450mm;margin:0}*{margin:0}svg{display:block;font-family:P;width:800mm;height:450mm}</style><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2000 1125"><rect width="2000" height="1125" fill="#F6F4EF"/>%s</svg>' % (ff, b))
print('ground from %.0f to %.0f m, at the ends of the line %.0f and %.0f' % (LOW, GH.max(), gr(S0), gr(S1)))
W_ = 1880; k = W_ / (S1 - S0); b = TX(60, 62, 'One section through the whole base', 36, INK, 600)
for i, n in enumerate(('today', 'alt1', 'alt2')):
    y = 96 + i * 342; q = STATES[n]; b += TX(60, y + 14, q['title'], 24, INK, 600) + TX(60 + (24 * .53) * len(q['title']) + 16, y + 14, q['sub'], 16, GREY); s, e = strip(n, 60, y + 184, S0, S1, W_, 3, 34, 90, 'x%d' % i); b += s
b += north(1720, 48) + bar(1940, 60, k, 3, 200) + TX(1690, 60, 'Heights drawn 3 times larger', 14, GREY, 400, 'end'); page('long_all.html', b)
SM = (S0 + S1) / 2
for n in ('today', 'alt1', 'alt2'):
    q = STATES[n]; k = W_ / (SM - S0); b = TX(60, 62, q['title'] + ': a section through the whole base', 36, INK, 600) + TX(60, 90, q['sub'], 18, GREY)
    for j, (lo, hi) in enumerate(((S0, SM), (SM, S1))): s, e = strip(n, 60, 340 + j * 490, lo, hi, W_, 2, 92, 90, '%s%d' % (n, j)); b += s
    b += TX(1940, 340 - 120, 'goes on below', 14, GREY, 400, 'end') + north(1720, 48) + bar(1940, 60, k, 2, 100) + TX(1690, 60, 'Heights drawn 2 times larger', 14, GREY, 400, 'end'); page('long_%s.html' % n, b)
