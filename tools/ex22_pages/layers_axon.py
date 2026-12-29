"""Alternative 1 taken apart into five layers above the whole plan (owner, 29 Dec 2026, after two layer diagrams they sent: the look only, own drawing).
Same loose line as rules_drawn.py. Shapes, streets, channels and floors come from the model; trees and people are drawing.
Usage: FONT_DIR=.. layers_axon.py TOWN_JSON GEO_PKL OUT_HTML     594 x 841 mm, upright (print with a 594 x 841 page)"""
import sys, os
here = os.path.dirname(os.path.abspath(__file__)); exec(open(here + '/rules_drawn.py').read().split("exec(open(here + '/rules_drawn_cells.py')")[0])
from shapely.ops import nearest_points
W, H, KY, SCL, STEP, TOP = 2970, 4205, .42, .565, 655, 480; RX, RY = math.cos(math.radians(-30)), math.sin(math.radians(-30)); o = ['<rect width="%d" height="%d" fill="#fff"/>' % (W, H)]; random.seed(8)
def level(i): global OX, OY; OX, OY = 1850, TOP + i * STEP
CORN = [(-1520, 520), (608, 1108), (1122, 520), (751, -1538), (-376, -451)]; STP = [tuple(p) for p in D['stops']]
for x, y in CORN + STP: level(0); a = S(x, y); level(5); b = S(x, y); o.append('<path d="M%.1f %.1fV%.1f" stroke="%s" stroke-width="2.4"/>' % (*a, b[1], '#C9705A' if (x, y) in STP else '#B9AFA6'))
def plate(col, side='#D9CFC2'): k = 13 / KY / SCL; o.append(F(affinity.translate(base, RY * k, -RX * k), side)); o.append(F(base, col)); o.append(edge(base.boundary, '#8A7A6A', 2.6))
def head(i, s, c, rows):                                                       # a row starting with a space goes on from the row above
    y = TOP + i * STEP - 205; o.append(T(130, y, s, 88, c, 600, 'start')); y += 66
    for q, t in rows:
        if q: o.append('<rect x="132" y="%.1f" width="28" height="28" fill="%s" stroke="%s" stroke-width="2"/>' % (y - 26, q, mix(q, .4, '#000000')))
        elif t[0] != ' ': o.append('<circle cx="146" cy="%.1f" r="7" fill="%s"/>' % (y - 13, c))
        o.append(T(178, y, t.strip(), 41, '#4A3A33', 400, 'start')); y += 54
def lab(s, p, dx, dy, c=INK, an='middle', z=0): X, Y = S(*p, z); o.append('<text x="%.1f" y="%.1f" font-size="35" font-weight="600" fill="%s" text-anchor="%s" style="paint-order:stroke;stroke:#fff;stroke-width:9px;stroke-linejoin:round">%s</text>' % (X + dx, Y + dy, c, an, s))
STU, WRK, LIV, OLD_ = ('#EDB4AB', '#CF5F55', '#6E1A1C'), ('#E3EBEF', '#A9BFCC', '#40606F'), ('#F8E4AC', '#EBC566', '#7D5A14'), ('#D9B878', '#B98C3E', '#5C3F0E')
use = lambda b: OLD_ if b is None else WRK if b['k'] in ('office', 'lab') else STU if b['k'] in ('uni', 'school') else LIV
wkm = [mv(l) for l in G['wk']]; near_ = base.buffer(150)
# 0 ---- buildings
level(0); plate('#FBF7F0'); town(base, use); up()
head(0, 'Buildings', RED, [('#A9BFCC', 'Offices and labs,'), (None, ' 67% of the new floor area'), ('#EBC566', 'Homes, 24%'), ('#CF5F55', 'University and schools, 9%'), ('#B98C3E', '31 old buildings stay')])
lab('North homes', (-800, 860), -30, -40, '#7D5A14', 'end'); lab('Old base', (1080, 760), 40, -26, '#5C3F0E', 'start'); lab('University', (262, -720), 0, 46, '#A8322D'); lab('Labs', (165, 60), -26, 10, '#40606F', 'end'); lab('Student homes', (905, -1080), 34, -6, '#7D5A14', 'start')
# 1 ---- fields and gardens
level(1); plate('#F7F4E8'); o.append(F(rp, '#C3D590') + edge(rp.boundary, '#5E7F33', 1.8))
for j, f in enumerate([f for f in flds if not f.buffer(-4, join_style=2).is_empty]):
    f = f.buffer(-4, join_style=2); o.append(F(f, ('#E5E6B3', '#EEE6BB', '#DBE0A4')[j % 3])); m = f.centroid; o.append(''.join(ink([S(*e) for e in l.coords], random.choice(('#AEB362', '#C1B96A', '#96A34F')), 1.5, 0, .6) for d in range(-900, 900, 22) for l in lines(affinity.rotate(LineString([(m.x - 900, m.y + d), (m.x + 900, m.y + d)]), 12.5 if j % 2 else 102.5, origin=m).intersection(f)) if l.length > 8)); o.append(edge(f.boundary, '#8E8F3A', 1.4))
o.append(F(park, '#A9C46C') + edge(park.boundary, '#5E7F33', 1.8)); o.append(''.join(L(l.intersection(base), '#F6E7B4', 5) for l in wkm)); [house(P(q), 0, 6, 1, ('#DDEFF5', '#A9CFDE', '#4C86A1'), 0, 0) for q in D['greenhouses']]
woods(U([park, rp]), prep(U([rb_['main'], rb_['cross'], riv] + [l.buffer(9) for l in wkm])), 27, 8); up()
head(1, 'Fields and gardens', '#4F7A3A', [('#DBE0A4', 'Fields, 1.5 km²'), ('#A9C46C', 'Gardens and walks, 0.6 km²'), ('#C3D590', 'River park, 0.3 km²'), ('#A9CFDE', '12 greenhouses')])
lab('Fields', (-620, 260), 0, 10, '#6B6E22'); lab('River park', (-560, -330), 0, 66, '#4B6A2A'); lab('East park', (930, 60), 60, -40, '#4B6A2A', 'start')
# 2 ---- water
BLU = '#2F7FA8'; wa = rb_['water']; pond = A(D['ponds']).buffer(8); level(2); plate('#E9F2F6', '#C3D3DB'); rv_ = riv.intersection(near_); o.append(F(rv_.buffer(3), '#8DC1DB') + edge(rv_.boundary, BLU, 1.6)); o.append(F(wa.buffer(9), '#4E9CC2')); o.append(F(pond, '#4E9CC2') + edge(pond.boundary, BLU, 2.4))
def flow(p, to, k=44):                                                         # an arrow head lying on the channel, pointing down the slope
    q = nearest_points(wa, Point(p))[0]; m = wa.intersection(q.buffer(50)); e = list(m.minimum_rotated_rectangle.exterior.coords); a, b = max(zip(e, e[1:]), key=lambda s: math.dist(*s)); d = math.dist(a, b); ux, uy = (b[0] - a[0]) / d, (b[1] - a[1]) / d; s = 1 if ux * to[0] + uy * to[1] > 0 else -1; ux, uy = ux * s, uy * s; c = m.centroid
    o.append(F(Polygon([(c.x + ux * k, c.y + uy * k), (c.x - ux * k * .7 - uy * k * .75, c.y - uy * k * .7 + ux * k * .75), (c.x - ux * k * .7 + uy * k * .75, c.y - uy * k * .7 - ux * k * .75)]), '#1F5F82'))
inv = lambda X, Y: (lambda u, v: (RX * u - RY * v, RY * u + RX * v))((X * 1.831 - 1960) / .655, (1785 - Y * 1.831) / .655 / .37)       # from the first proof (pixels) to metres
for a, b in (((1500, 1052), (1450, 1010)), ((1392, 1014), (1330, 1021)), ((1225, 982), (1180, 962)), ((1355, 945), (1300, 920)), ((1200, 921), (1150, 940)), ((985, 947), (930, 940)), ((690, 968), (600, 1000))): p, q = inv(*a), inv(*b); flow(p, (q[0] - p[0], q[1] - p[1]))
o += [arrow(LineString(l), 20, '#1F5F82', 3.2, False) for l in (((1010, -1800), (900, -1710), (800, -1600)), ((-1500, 470), (-1590, 440), (-1690, 400)))]
lab('Water in', (1010, -1800), 14, 48, BLU, 'end'); lab('Water out', (-1640, 420), -10, 66, BLU); lab('Pond', (-377, 674), 0, -28, BLU)
head(2, 'Water', BLU, [(None, '5.7 km of open channels'), (None, 'Falls about 49 m from the'), (None, ' south tip to the river'), (None, 'Runs by itself, no pumps'), (None, 'Waters fields and gardens')])
# 3 ---- on foot and by bike
level(3); plate('#F6F3EC'); o.append(F(U([rb_['lanes'], rb_['fieldlanes'], rb_['streetwalk']]).intersection(base), '#E3DBCF')); bl = [msl.offset_curve(f).intersection(base) for f in (-21, 21)]; o += [L(l, '#C9705A', 6) for l in bl]
o += [arrow(l, 20, GRD, 3.3, i < 2) for i, l in enumerate(wkm)]; o += [F(p.buffer(14), '#F0C64F') + edge(p.buffer(14).boundary, '#8A6418', 2.4) for p in polys(sqs)]; folk(U([l.buffer(16) for l in wkm]).intersection(base), 40, 27); [cycl(*max(lines(b_), key=lambda g: g.length).interpolate(t).coords[0], 30) for b_, k in zip(bl, (250, 460)) for t in range(k, 2600, 640)]; up()
head(3, 'On foot and by bike', '#4F7A3A', [(GRD, '6 green walks, 5.5 km in all'), ('#C9705A', 'Bike lanes on both sides'), (None, ' of the main street'), ('#F0C64F', 'A square at every stop')])
lab('To the north homes', (-466, 942), -26, -22, GRD, 'end'); lab('Through the old base', (1148, 740), 34, -16, GRD, 'start'); lab('To the river', (-470, -339), -16, 62, GRD)
# 4 ---- streets and train
level(4); plate('#F6F1EA'); o.append(F(U([rb_['lanes'], rb_['fieldlanes'], rb_['street']]).intersection(base).buffer(3), '#D3C6B8')); q_ = max(polys(rb_['train']), key=lambda p: p.area); cut = lambda x: q_.intersection(LineString([(x, 300), (x, 1400)])); cl = LineString([(x, cut(x).centroid.y) for x in range(-2100, 560, 60) if not cut(x).is_empty]).intersection(base.buffer(110)); o.append(L(cl, '#5B4A42', 9) + L(cl, '#fff', 4, 'stroke-dasharray="9 11"'))
o += [arrow(l, 26, TER, 2.8, i < 2) for i, l in enumerate(cr)]; o.append(arrow(msl, 50, RED, 2.7)); o.append(L(substring(msl, 200, msl.length - 200), '#FFFFFF', 6, 'stroke-dasharray="1 17" stroke-linecap="round"'))
o += [ic('train', x, y, 66) for x, y in STP]; lab('Railway', (-760, 868), -26, -26, '#5B4A42', 'end'); lab('Main street', (786, -1540), 40, 14, RED, 'start'); lab('Cross street', (-560, 40), 0, 56, '#A84E3A')
head(4, 'Streets and train', RED, [(RED, 'Main street, 40 m wide,'), (None, ' with the train in the middle'), ('#C9705A', '3 cross streets'), (None, '3 train stops'), ('#5B4A42', 'Today’s railway stays')])
# 5 ---- the whole plan on the town around it (today's buildings and the 2040 houses of Churriana, both from the model)
level(5); far = base.buffer(590); fd_ = lambda g: min(1, max(0, (base.distance(g) - 130) / 470)); rr_ = [base.buffer(b) for b in (120, 240, 360, 480, 590)]
for i, b in enumerate(rr_): o.append(F(rd.intersection(b.difference(rr_[i - 1] if i else base)), mix('#E6DBCD', i / 5.6, '#FFFFFF')))
for g, f in tw:
    if far.intersects(g) and not base.buffer(-5).intersects(g) and g.area > 25: o.append(F(g, mix('#DCCDBB', fd_(g) * .9, '#FFFFFF')) + (edge(g.boundary, '#BBA997', .9, .3) if fd_(g) < .12 else ''))
o.append(F(rp, '#C3D590') + F(riv.intersection(base.buffer(300)), '#8DBBD6')); ground(base, 0); h = town(base, use); woods(U([base, rp]), h, 27, 8); o.append(edge(base.boundary, '#6E1A1C', 3)); up()
head(5, 'The whole plan', INK, [(None, 'Air base, 3.71 km²'), (None, 'About 200 new buildings'), (None, 'Up to 16 floors'), ('#DCCDBB', 'The town around it')])
nx, ny, k_ = 2700, 4085, 330; n_ = (nx + SCL * RY * k_, ny - SCL * KY * RX * k_); d_ = math.dist((nx, ny), n_); ux, uy = (n_[0] - nx) / d_, (n_[1] - ny) / d_        # north, lying on the ground
o.append(ink([(nx, ny), n_], INK, 4) + pf([n_, (n_[0] - ux * 34 - uy * 13, n_[1] - uy * 34 + ux * 13), (n_[0] - ux * 34 + uy * 13, n_[1] - uy * 34 - ux * 13)], INK) + T(n_[0] - 26, n_[1] - 10, 'N', 40, INK, 600))
open(sys.argv[3], 'w').write('<!doctype html><meta charset="utf-8"><style>%s@page{size:594mm 841mm;margin:0}body{margin:0}svg{display:block;width:594mm;height:841mm;font-family:Plex}</style><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d">%s</svg>' % (ff, W, H, ''.join(o)))
