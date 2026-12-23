"""Exercise 2.2: the work strip beside the new train, shops on the ground floor, the new street along it (owner, 23 Dec 2026).
usage: CEIL=<ceil.npz> work_strip.py <step6.html> <out dir>. Runs dead_ends.py first and uses its data and drawing helpers."""
import os, sys
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dead_ends.py')).read())
from shapely.affinity import translate
VIO, VIOL, SHOP = '#6B5B95', '#A294C6', '#C8553D'; W_ST, SPX = 24, lambda y: spine.interpolate(spine.project(Point(443156, y))).x
c_ = np.load(os.environ['CEIL']); ceil_ = lambda x, y: float(c_['A'][int(round((y - c_['ys'][0]) / 20)), int(round((x - c_['xs'][0]) / 20))])
# the owner's marks, read from the picture: street 207 m west of the train, strip 443000 to 443121
AX = lambda y: SPX(y) - 205; STOPS = sorted((p for p in map(Point, J['stops']) if spine.distance(p) < 5 and p.y > 4108700), key=lambda p: -p.y)
top = max(y for y in range(4110400, 4110900) if FREE.contains(Point(AX(y), y))); south = [(443128, 4108650), (443150, 4108548)]
rb = min((g for q, g in ST.values() if g.distance(Point(443703, 4108010)) < 25), key=lambda g: g.distance(Point(443571, 4108125))); end = nearest_points(Point(443571, 4108125), rb)[1]
tor = road('Calle Toril'); nroad = Point(min((c for g in getattr(tor, 'geoms', [tor]) for c in g.coords), key=lambda c: c[1]))    # the new street goes on from Calle Toril
circ = road('Circunvalación Las Gabias - Alhendín'); _x = LineString([(AX(4108905), 4108905), (AX(4108905) + 40, 4108500)]).intersection(circ); end = max(getattr(_x, 'geoms', [_x]), key=lambda p: p.y)      # over the river into the road that is there today
AVE = LineString([nroad, (AX(top - 70), top - 70), (AX(4108905), 4108905), end]); OLD_S = [g for q, g in ST.values() if q.get('nm') == 'Circunvalación Las Gabias - Alhendín' and g.intersects(box(end.x - 20, 4107900, 443800, end.y + 30))]
KN = (AX(STOPS[1].y), STOPS[1].y); R3 = LineString([d0, KN]); R2 = LineString([*NEW[2][1].coords, KN]).simplify(6); CROSS = [LineString([(AX(p.y), p.y), p.coords[0]]) for p in STOPS]
gaps = sorted([p.y for p in STOPS]); lo, hi = 4108860, 4110700; cuts = [lo - 9]
for a, b in zip([lo] + gaps, gaps + [hi]):
    n = max(1, round((b - a) / 140)); cuts += [a + (b - a) * j / n for j in range(1, n + 1)]
BLK = []
for a, b in zip(cuts, cuts[1:]):
    a, b = a + 9, b - 9
    if b - a < 45: continue
    q = Polygon([(AX(a) + 48, a), (AX(a) + 169, a), (AX(b) + 169, b), (AX(b) + 48, b)]).intersection(FREE.buffer(-12)).difference(RP.buffer(8))
    q = max(getattr(q, 'geoms', [q]), key=lambda g: g.area) if not q.is_empty else q
    if q.area < 2500: continue
    yd = q.buffer(-18, join_style=2); ring = q.difference(yd) if yd.area > 900 else q; ch = min(ceil_(*c) for c in [*q.exterior.coords, q.centroid.coords[0]]); fl = min(5, int((ch - 1 - 4.5) // 3.6) + 1); BLK.append((q, ring, ch, fl))
for q, r, ch, fl in BLK: print('block y %.0f' % q.centroid.y, 'plot %.0f m2, built %.0f m2, ceiling %.1f m, floors %d' % (q.area, r.area, ch, fl))
SHA = sum(r.area for q, r, ch, fl in BLK); OFA = sum(r.area * (fl - 1) for q, r, ch, fl in BLK)
print('strip %.2f km2, shops %.0f m2, offices %.0f m2, blocks %d' % (sum(q.area for q, *_ in BLK) / 1e6, SHA, OFA, len(BLK)), 'street %.0f m' % AVE.length, 'road 3 %.0f m' % R3.length)
print('street in buildings %.0f m, road 3 %.0f m, road 2 %.0f m of %.0f' % (AVE.intersection(BU).length, R3.intersection(BU).length, R2.intersection(BU).length, R2.length), 'river crossings', sum(AVE.intersects(z) for z in river), 'in base that stays %.0f' % AVE.intersection(NB).length, 'to the train %.0f to %.0f m' % (AVE.distance(spine), LineString(AVE.coords[1:3]).distance(spine)), 'strip to train %.0f m' % min(q.distance(spine) for q, *_ in BLK))
NOW, LATER, CARS2 = (2, 3, 1, 4, 13), (5, 7), CARS
def poly(q, fn, fill, st='', w=0): return '<path d="%s" fill="%s" fill-rule="evenodd" %s/>' % (''.join('M' + 'L'.join('%.1f %.1f' % fn(*c[:2]) for c in r.coords) + 'Z' for z in getattr(q, 'geoms', [q]) for r in [z.exterior, *z.interiors]), fill, 'stroke="%s" stroke-width="%s" stroke-linejoin="round"' % (st, w) if st else '')
def cased(gs, fn, c, w, halo, x=''): return ''.join(S_(z, fn, '#fff', w + halo) for z in gs) + ''.join(S_(z, fn, c, w, x) for z in gs)
hot = [LineString([(AX(y0) + 47, y0), (AX(y1) + 47, y1)]) for q, *_ in BLK for y0, y1 in [(q.bounds[1] + 3, q.bounds[3] - 3)]]
def common(fn, k=1.0): return cased(USE, fn, WALK, 5 * k, 6 * k) + cased(NEW[1] + NEW[4], fn, WALK, 7 * k, 8 * k, 'stroke-dasharray="4 9"')
g = [common(f)] + [poly(q, f, '#DDE2C4') + poly(r, f, VIO if fl > 2 else '#A294C6') for q, r, ch, fl in BLK] + [cased(CROSS, f, CAR, 6, 6)] + [cased([g_ for g_ in OLD_S], f, '#77736E', 7, 6)] + [cased([AVE, R3, R2], f, CAR, 12, 8)]
h2 = h.replace('>NEW</text>', '></text>').replace('>NEIGHBOURHOOD</text>', '></text>')
m1 = h2[:cut] if h2[:cut] == h[:cut] else h2[:h2.index('<g id="New_train"')]; m1 = m1 + '<g id="Work_strip">' + ''.join(g) + '</g>' + h2[h2.index('<g id="New_train"'):]; k2 = m1.rindex('</svg>'); g = [T_X for T_X in (text(1915, 912, 'NEW', 26, RED, 'middle'), text(1915, 944, 'NEIGHBOURHOOD', 26, RED, 'middle'))]
pos[7] = (pt(P[6])[0] + 105, pt(P[6])[1]); pos[3] = (pt(P[2])[0] + 58, pt(P[2])[1] - 34)
for i, p, *_ in ROW:
    if i not in NOW + LATER: x, y = pt(p); g.append('<path d="M%.1f %.1fl16 16m0 -16l-16 16" stroke="#fff" stroke-width="11"/><path d="M%.1f %.1fl16 16m0 -16l-16 16" stroke="#7D7974" stroke-width="5"/>' % (x - 8, y - 8, x - 8, y - 8))
for i, p, *_ in ROW:
    if i in NOW + LATER:
        x, y = pt(p); u, v = pos[i]; c = CAR if i in CARS else WALK
        g.append('<path d="M%.1f %.1fL%.1f %.1f" stroke="%s" stroke-width="3.5"/><circle cx="%.1f" cy="%.1f" r="9" fill="#fff" stroke="%s" stroke-width="6"/>' % (x, y, u, v, c, x, y, c) + (badge(u, v, i, c) if i in NOW else '<circle cx="%.1f" cy="%.1f" r="25" fill="#fff" stroke="%s" stroke-width="5" stroke-dasharray="9 6"/><text x="%.1f" y="%.1f" font-size="30" fill="%s" text-anchor="middle" font-weight="600">%d</text>' % (u, v, c, u, v + 11, c, i)))
LG = (('<rect y="-17" width="70" height="34" fill="%s"/>' % VIO, 'Offices, shops on the ground floor'), ('<rect y="-17" width="70" height="34" fill="%s"/>' % VIOL, 'Shops and workshops, 1 to 2 floors'), ('<path d="M0 0h70" stroke="%s" stroke-width="12"/>' % CAR, 'New street'), ('<path d="M0 0h70" stroke="#77736E" stroke-width="7"/>', 'Road there today, joined'), ('<path d="M0 0h70" stroke="%s" stroke-width="7" stroke-dasharray="4 9"/>' % WALK, 'New walk and bike path'), ('<path d="M0 0h70" stroke="%s" stroke-width="5"/>' % WALK, 'Bike path there today'), ('<circle cx="35" r="20" fill="#fff" stroke="%s" stroke-width="5" stroke-dasharray="9 6"/>' % INK, 'Opens with the whole base'), ('<path d="M27 -8l16 16m0 -16l-16 16" stroke="#7D7974" stroke-width="5"/>', 'Stays closed'))
g += ['<g transform="translate(100 %d)">%s%s</g>' % (1674 + n * 62, a, text(100, 12, t, 34)) for n, (a, t) in enumerate(LG)]
open(os.path.join(OUT, 'dead_work.html'), 'w').write(m1[:k2] + ''.join(g) + m1[k2:])
# ---- close up at the middle stop, and the section across it
o = []; PW, PH, WM = 1300, 2010, 330; yc = STOPS[1].y + 30; xc = AX(yc) + 118; R = PW / WM; ox, oy = 80, 110; q = lambda a, b: (ox + PW / 2 + (a - xc) * R, oy + PH / 2 - (b - yc) * R); V = box(xc - WM / 2 - 5, yc - PH / R / 2 - 5, xc + WM / 2 + 5, yc + PH / R / 2 + 5)
road_ = AVE.buffer(W_ST / 2, cap_style=2).union(R3.buffer(8, cap_style=2)).union(unary_union(CROSS).buffer(7, cap_style=2)); track = spine.buffer(4.2, cap_style=2)
def tree(x, y, r=3.2): a, b = q(x, y); return '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#A9B277" stroke="%s" stroke-width="2"/>' % (a, b, r * R, GREEN)
s = '<rect x="%d" y="%d" width="%d" height="%d" fill="#F4E4E0"/>' % (ox, oy, PW, PH) + poly(NB.intersection(V), q, '#E6E2DA', INK, 5) if NB.intersects(V) else '<rect x="%d" y="%d" width="%d" height="%d" fill="#F4E4E0"/>' % (ox, oy, PW, PH)
strip = Polygon([(AX(V.bounds[1]) + 12, V.bounds[1]), (AX(V.bounds[3]) + 12, V.bounds[3]), (SPX(V.bounds[3]) + 12, V.bounds[3]), (SPX(V.bounds[1]) + 12, V.bounds[1])]); s += poly(strip, q, '#F7F5F1') + poly(road_.intersection(V), q, '#FFFFFF', '#CFCBC5', 3)
for l_ in (AVE, R3): s += S_(l_, q, '#D9D6D1', 3, 'stroke-dasharray="22 18"')
for b, r, ch, fl in BLK:
    if b.intersects(V):
        yd = b.buffer(-18, join_style=2); s += poly(b.intersection(V), q, '#DDE2C4') + poly(r.intersection(V), q, VIO if fl > 2 else VIOL)
        x0, y0, x1, y1 = b.bounds; w_ = LineString([(AX(y0) + 48, y0), (AX(y1) + 48, y1)]).intersection(V)
        if not w_.is_empty: s += S_(w_, q, SHOP, 13)
        if yd.area > 900: s += ''.join(tree(x, y, 4) for x in np.arange(yd.bounds[0] + 12, yd.bounds[2] - 8, 19) for y in np.arange(yd.bounds[1] + 12, yd.bounds[3] - 8, 19) if V.contains(Point(x, y)))
s += ''.join(tree(AX(y) + d_, y) for y in np.arange(V.bounds[1], V.bounds[3], 11) for d_ in (17, 33) if min(abs(y - p.y) for p in STOPS) > 13)
s += poly(track.intersection(V), q, '#DCE4EA') + ''.join(S_(translate(spine.intersection(V), d_), q, BLUE, 5) for d_ in (-2.6, 2.6)) + poly(box(SPX(STOPS[1].y) - 9.5, STOPS[1].y - 32, SPX(STOPS[1].y) - 5, STOPS[1].y + 32), q, BLUE) + poly(box(SPX(STOPS[1].y) + 5, STOPS[1].y - 32, SPX(STOPS[1].y) + 9.5, STOPS[1].y + 32), q, BLUE)
yy = 4109738; a, b = q(V.bounds[0] + 12, STOPS[1].y + 100), 0
o += ['<clipPath id="pl"><rect x="%d" y="%d" width="%d" height="%d"/></clipPath><g clip-path="url(#pl)">%s</g>' % (ox, oy, PW, PH, s)]
def rt(x, y, t, sz, c, deg=-90): u, v = q(x, y); return '<text transform="translate(%.1f %.1f) rotate(%d)" font-size="%d" fill="%s" text-anchor="middle" font-weight="600" letter-spacing="3" stroke="#fff" stroke-width="7" paint-order="stroke" stroke-linejoin="round">%s</text>' % (u, v, deg, sz, c, t)
yA = STOPS[1].y + 130; o += [rt(AX(yA) + 3, yA + 20, 'NEW STREET', 30, INK), rt(AX(yA) + 27, yA + 20, 'SHOPPING WALK', 30, SHOP), rt(SPX(yA) + 17, yA + 20, 'TRAIN', 30, BLUE)] + [text(q(SPX(STOPS[1].y) + 14, 0)[0], q(0, STOPS[1].y)[1] + 12, 'Stop', 34, BLUE), '<path d="M%.1f %dh%.1f" stroke="%s" stroke-width="6"/>' % (ox + 20, oy + PH + 24, 50 * R, INK), text(ox + 20 + 50 * R + 16, oy + PH + 36, '50 m', 30, halo=0), text(ox, 78, 'PLAN AT THE MIDDLE STOP', 40, halo=0)]
def section(bx, by, y, blk, ttl):
    """west to east across the strip at height y, 1 : 1 in both directions"""
    q_, r_, ch, fl = blk; M = 8.6; X_ = lambda m: bx + (m + 32) * M; G_ = by; s = [text(bx, by - 560, ttl, 40, halo=0)]; Hh = lambda a: G_ - a * M
    s.append('<rect x="%.1f" y="%.1f" width="%.1f" height="14" fill="%s"/>' % (bx, G_, 284 * M, INK))
    def tr_(m, hgt=8): return '<path d="M%.1f %.1fV%.1f" stroke="%s" stroke-width="5"/><circle cx="%.1f" cy="%.1f" r="%.1f" fill="#A9B277" stroke="%s" stroke-width="2.5"/>' % (X_(m), G_, Hh(hgt - 3), GREEN, X_(m), Hh(hgt - 2.2), 2.7 * M, GREEN)
    def man(m): return '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/><path d="M%.1f %.1fV%.1f" stroke="%s" stroke-width="%.1f" stroke-linecap="round"/>' % (X_(m), Hh(1.6), .19 * M + 1, INK, X_(m), Hh(1.2), Hh(.25), INK, .42 * M)
    def bar(m, w, west):
        z = '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (X_(m), Hh(4.5), w * M, 4.5 * M, SHOP)
        for n in range(1, fl): z += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" stroke="#fff" stroke-width="4"/>' % (X_(m), Hh(4.5 + 3.6 * n), w * M, 3.6 * M, VIO if fl > 2 else VIOL)
        return z + '<path d="M%.1f %.1fh%.1f" stroke="#fff" stroke-width="4"/>' % (X_(m), Hh(4.5), w * M)
    s += ['<path d="M%.1f %.1fh%.1f" stroke="#8C8884" stroke-width="16"/>' % (X_(-12), G_ + 7, 24 * M), tr_(17), tr_(33), bar(48, 18, 1), tr_(76), tr_(90), tr_(104), tr_(122), tr_(138), bar(151, 18, 0)]
    for m in (-6, 6): s.append('<path d="M%.1f %.1fh%.1fv-%.1fh-%.1fl-%.1f -%.1fh-%.1fl-%.1f %.1fh-%.1fz" fill="#5A5652"/>' % (X_(m) - .9 * M, Hh(.25), 1.9 * M, .75 * M, .3 * M, .25 * M, .6 * M, .9 * M, .25 * M, .6 * M, .2 * M))
    s += [man(m) for m in (14, 22, 25, 28, 38, 41, 44, 84, 97, 112, 176, 195.5, 214)]
    s += ['<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="10" fill="%s"/><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#DCE4EA"/>' % (X_(d_ - 1.3), Hh(3.6), 2.6 * M, 3.3 * M, BLUE, X_(d_ - .9), Hh(3.1), 1.8 * M, 1.1 * M) for d_ in (202.4, 207.6)] + [tr_(228), tr_(241)]
    ce = [(m, ceil_(AX(y) + m, y)) for m in range(-30, 252, 10)]; ce = [c for c in ce if c[1] < 45]
    if ce: s.append('<path d="M%s" fill="none" stroke="%s" stroke-width="5" stroke-dasharray="20 12"/>' % ('L'.join('%.1f %.1f' % (X_(m), Hh(v)) for m, v in ce), INK) + text(X_(-30), Hh(ce[0][1]) - 18, 'Flight ceiling, %d to %d m' % (round(ce[0][1]), round(ce[-1][1])), 32, INK))
    if fl > 2: s += [text(X_(57), Hh(4.5 + 3.6 * (fl - 1)) - 24, 'OFFICES', 32, VIO, 'middle'), text(X_(160), Hh(4.5 + 3.6 * (fl - 1)) - 24, 'OFFICES', 32, VIO, 'middle')]
    for m0, m1, t, c in ((-12, 12, 'STREET', INK), (12, 48, 'SHOPPING WALK', SHOP), (48, 66, 'SHOPS', SHOP), (66, 151, 'COURTYARD', GREEN), (151, 169, 'SHOPS', SHOP), (195, 215, 'TRAIN', BLUE)):
        s.append('<path d="M%.1f %.1fv22M%.1f %.1fv22M%.1f %.1fH%.1f" stroke="%s" stroke-width="3"/>' % (X_(m0), G_ + 30, X_(m1), G_ + 30, X_(m0), G_ + 41, X_(m1), INK) + text((X_(m0) + X_(m1)) / 2, G_ + 88, t, 26, c, 'middle', 0) + text((X_(m0) + X_(m1)) / 2, G_ + 122, '%d m' % (m1 - m0), 26, INK, 'middle', 0))
    return ''.join(s)
hiB, loB = min((b for b in BLK if b[3] > 2), key=lambda b: abs(b[0].centroid.y - 4110175)), min((b for b in BLK if b[3] == 2), key=lambda b: abs(b[0].centroid.y - 4109213))
o += [section(1480, 860, hiB[0].centroid.y, hiB, 'NORTH PART: SHOPS BELOW, %d FLOORS OF OFFICES ABOVE' % (hiB[3] - 1)), section(1480, 1930, loB[0].centroid.y, loB, 'SOUTH PART: LOW, UNDER THE FLIGHT CEILING')]
open(os.path.join(OUT, 'dead_workzoom.html'), 'w').write('<!doctype html><html><head><meta charset="utf-8"><style>%s*{margin:0}body{width:%dpx;height:%dpx;overflow:hidden}@page{size:%dpx %dpx;margin:0}</style></head><body><svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" style="font-family:Plex,sans-serif;display:block"><rect width="100%%" height="100%%" fill="#fff"/>%s</svg></body></html>' % (font, W, H, W, H, W, H, W, H, ''.join(o)))
hiA = sum(r.area * (fl - 1) for q, r, ch, fl in BLK if fl > 2); print('offices north %.0f m2, upper floors south %.0f m2, shops north %.0f, ground floor south %.0f' % (hiA, OFA - hiA, sum(r.area for q, r, ch, fl in BLK if fl > 2), sum(r.area for q, r, ch, fl in BLK if fl <= 2)))
