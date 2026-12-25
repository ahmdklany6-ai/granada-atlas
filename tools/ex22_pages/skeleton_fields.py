"""Unit 03, urban skeleton 1:5,000, alternative for the whole base: fields and labs (owner, 25 Dec 2026). The runway is the main street, the labs stand
between it and the owner's train, the hangars are the food hall, the fields lie towards the river. DRAFT.
usage: CEIL=<ceil.npz> skeleton_fields.py <step6.html> <out dir>; writes skeleton_fields.html, A1 landscape, 1 px = 1 m = 0.2 mm"""
import os, random, re
_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'street_layer.py')).read(); exec(_s[:_s.index('# ---- the four joints')])
from shapely.affinity import rotate as rot
from shapely.ops import nearest_points
W5, H5, X5, Y5 = 4205, 2970, 440640, 4110985; q5 = lambda a, b: (a - X5, Y5 - b)
LAB, GLASS, HALL, HOME, OPEN = '#6B5B95', '#8FB7C4', '#C98A1B', '#B98F83', '#FCFCFB'
FT, FF, FR = ('#C9D39A', '#D6DDB0', '#BCC98A', '#DFE3BF'), ('#E3E6CC', '#EAECD9', '#DDE1C2'), ('#E9D9A6', '#DFCB8C')
U = lambda gs: unary_union([g.buffer(0) for g in gs]); parts = lambda g: [z for z in getattr(g, 'geoms', [g]) if z.geom_type == 'Polygon']
# ---- the axes
ra, rb = TR(-3.635537, 37.139086), TR(-3.636024, 37.127378)                              # runway thresholds (RD 118/2019 art. 3)
sx = lambda y: ra[0] + (y - ra[1]) * (ra[0] - rb[0]) / (ra[1] - rb[1]); sp = lambda y: (sx(y), y)
N1, N2, N3 = 4110360, 4109795, 4109035; tx_ = lambda y: 443156 + (4110404 - y) * .003
SPINE = LineString([sp(4110790), sp(4108900)]); SOUTH = LineString([sp(4108900), (sx(4108700), 4108700), (443639, 4108369)])
Y1_ = LineString([(442970, 4110694), (442985, 4110560), (443040, 4110440), (tx_(N1), 4110404), sp(N1), (443755, 4110392)])
Y2_ = LineString([*R2.coords[:-1], (443158, N2), sp(N2)]); Y3_ = LineString([(442963, 4108827), (443020, 4108925), (tx_(N3), 4109020), sp(N3), (444001, 4109035), (444033, 4109017)])
CARX = [Y1_, Y2_, Y3_]
WK = [LineString([(442535, 4110602), (442953, N2 + 25)]), LineString([(443604, 4110810), sp(4110700)]), LineString([sp(4110130), (443760, 4110090), (444010, 4110100), (444060, 4110212), (444125, 4110220), (444187, 4110211)]),
      LineString([(443800, 4108104), (443775, 4108140), (443639, 4108369)]), SOUTH]
RAIL = [TRAIN[1]]; hard = U([g.buffer(20) for g in (SPINE, SOUTH)] + [g.buffer(15) for g in CARX] + [g.buffer(8) for g in WK] + [g.buffer(16) for g in TRAIN]); inb = base.buffer(-14)
HG = [g for g in ({b.wkt: b.buffer(0) for b in AB}).values() if g.centroid.within(base) and g.centroid.x > 443500 and g.centroid.y > 4109800]; HG = sorted(HG, key=lambda g: -g.area); BIG_ = [g for g in HG if g.area > 2500 and g.centroid.x < 443875 and g.centroid.y > 4110200]; OLD = [g for g in HG if g not in BIG_]; camp = U(HG).buffer(45).buffer(-15)
# ---- the built part: labs in three groups beside the train stops, open fields between the groups
labs = []
for yc, lo, hi in ((N1, -170, 250), (N2, -230, 200), (N3, -150, 220)):
    y = yc + lo
    while y + 62 <= yc + hi + 1:
        x0, x1 = tx_(y) + 30, sx(y) - 32; n = 3; w = (x1 - x0 - 16 * (n - 1)) / n
        labs += [box(x0 + i * (w + 16), y, x0 + i * (w + 16) + w, y + 62) for i in range(n)]; y += 77
SQ = [Point(sp(y)).buffer(1) for y in (N1, N2, N3)]; plaza = [box(sx(y) - 95, y - 48, sx(y) + 60, y + 48) for y in (N1, N2, N3)]
labs = [z for b in labs for z in parts(b.difference(hard).difference(U(plaza)).intersection(inb).buffer(-3).buffer(3, join_style=2)) if z.area > 1100]
glass = [z for y0, y1 in ((N2 - 190, N2 + 170), (N3 - 60, N3 + 190)) for k in range(int((y1 - y0) // 60)) for z in parts(box(tx_(y0) - 190, y0 + k * 60, tx_(y0) - 32, y0 + k * 60 + 44).difference(hard).intersection(inb)) if z.area > 2500]
def strip(line, d0, d1, step, gap, side):                                                                      # homes along a town edge
    out = []; d = 0
    while d + step < line.length:
        a, b = line.interpolate(d), line.interpolate(d + step - gap); vx, vy = b.x - a.x, b.y - a.y; L = math.hypot(vx, vy); nx, ny = -vy / L * side, vx / L * side
        out.append(Polygon([(a.x + nx * d0, a.y + ny * d0), (b.x + nx * d0, b.y + ny * d0), (b.x + nx * d1, b.y + ny * d1), (a.x + nx * d1, a.y + ny * d1)])); d += step
    return out
north = LineString([(441640, 4110381), (442930, 4110671)]); east = LineString([(444033, 4109640), (443985, 4109290)]); east2 = LineString([(443930, 4108900), (443862, 4108450)])
homes = [z for b in strip(north, 34, 92, 78, 14, -1) + strip(east, 26, 84, 74, 14, -1) + strip(east2, 26, 84, 74, 14, -1) for z in parts(b.difference(hard).intersection(inb)) if z.area > 2200]
built = U(labs + glass + homes)
# ---- the fields: plots laid along the Churriana edge
free = inb.difference(U([hard, built.buffer(9), camp, RP.buffer(6), U(plaza)] + [r.buffer(14) for r in river] + [g.buffer(9) for g in NEW[1]])).buffer(-4).buffer(4)
west = free.intersection(box(441000, 4108000, tx_(N2) - 5, 4111000)); mid = free.intersection(box(tx_(N2), 4108000, sx(N2), 4111000)); eastf = free.difference(west).difference(mid)
def plots(area, w, h_, gap, ang, seed, least):
    R_ = random.Random(seed); c = (442800, 4109500); out = []
    for i in range(-26, 27):
        for j in range(-40, 41):
            b = rot(box(c[0] + i * w + gap / 2, c[1] + j * h_ + gap / 2, c[0] + (i + 1) * w - gap / 2, c[1] + (j + 1) * h_ - gap / 2), ang, origin=c)
            if b.intersects(area): out += [(z, R_.random()) for z in parts(b.intersection(area)) if z.area > least]
    return out
near = rot(box(442800 - 384, 4107000, 444800, 4112000), 12.65, origin=(442800, 4109500)); towns_ = U([base.exterior.buffer(230).intersection(box(443560, 4108300, 444300, 4109720))]); gard, orch = eastf.intersection(towns_), eastf.difference(towns_)
pt_ = plots(west.intersection(near), 128, 84, 8, 12.65, 3, 900) + plots(mid, 128, 84, 8, 0, 5, 700); pf = plots(west.difference(near), 192, 126, 8, 12.65, 4, 1500); pr = plots(gard, 62, 42, 6, -8, 6, 420); po = plots(orch, 170, 112, 9, 0, 7, 700)
def trees(area, st):
    x0, y0, x1, y1 = area.bounds; a = area.buffer(-6); return [(x, y) for i in range(int((x1 - x0) / st) + 1) for j in range(int((y1 - y0) / st) + 1) for x, y in [(x0 + 8 + i * st, y0 + 8 + j * st)] if a.contains(Point(x, y))]
A_ = lambda ps: sum(p[0].area for p in ps) / 1e6
# ---- drawing
F5 = lambda g, c, st='', w=0: poly(g, q5, c, st, w); L5 = lambda gs, c, w, x='': P_(gs, q5, c, w, x); o = []
grp = lambda i: h[h.index('<g id="%s"' % i):h.index('</g>', h.index('<g id="%s"' % i)) + 4]; sc = 1 / K; mv = lambda s: '<g transform="translate(%.2f %.2f) scale(%.5f)">%s</g>' % (*q5(X0, Y1), sc, s)
fr5 = box(X5, Y5 - H5, X5 + W5, Y5); vis = [b for b in AB if b.intersects(fr5) and not b.centroid.within(base)]
o += [F5(U(vis), '#E4E1DC'), re.sub('fill="#[0-9A-Fa-f]{6}"', 'fill="#E4E1DC"', mv(grp('Houses_2040'))), L5(by('service', 'track'), '#ECE9E5', 3), L5(by(*LOC), '#DAD6D1', 6), L5(by(*MAIN), '#C3BEB8', 13)]
o += [F5(base, OPEN), F5(RP, '#A9BF62'), L5(river, '#3FA7D0', 16)]
for p, r in pf: o.append(F5(p, FF[int(r * 3)]))
for p, r in pt_:
    o.append(F5(p, FT[int(r * 4)]))
    m = p.minimum_rotated_rectangle.exterior.coords; e = sorted(zip(m, m[1:]), key=lambda s: -math.dist(*s))[:2]; (a, b), (c, d) = e[0], e[1][::-1]      # trial rows
    o.append(L5([z for k in range(1, 7) for z in [LineString([(a[0] + (c[0] - a[0]) * k / 7, a[1] + (c[1] - a[1]) * k / 7), (b[0] + (d[0] - b[0]) * k / 7, b[1] + (d[1] - b[1]) * k / 7)]).intersection(p.buffer(-5))] if z.length > 12], '#8E9E4A', 2.2))
for p, r in pr: o.append(F5(p, FR[int(r * 2)]))
for p, r in po: o.append(F5(p, ('#EEF0E0', '#E6EAD3')[int(r * 2)]) + '<g fill="#8FA866">' + ''.join('<circle cx="%.0f" cy="%.0f" r="4.6"/>' % q5(*c) for c in trees(p, 17)) + '</g>')
for y in (N1, N2, N3): x_, y_ = q5(*sp(y)); o.append('<circle cx="%.1f" cy="%.1f" r="400" fill="%s" fill-opacity=".05" stroke="%s" stroke-width="5" stroke-dasharray="4 20" stroke-linecap="round"/>' % (x_, y_, RED, RED))
o += [F5(b, HOME) for b in homes] + [F5(b, GLASS) for b in glass] + [F5(b, LAB) for b in labs] + [F5(U(OLD), '#E2B866')] + [F5(b, HALL) for b in BIG_]
o += [L5(USE + NEW[1] + WK, '#fff', 17), '<path d="%sZ" fill="none" stroke="%s" stroke-width="4"/>' % (D_(base.exterior, q5), INK), L5(USE + NEW[1] + WK, WALK, 8, 'stroke-dasharray="1 17"')]
o.append('<g opacity=".42">' + mv(grp('Metro') + re.sub('<text.*?</text>', '', grp('Stations'), flags=re.S)) + '</g>')
o += [L5(TRAIN, '#fff', 24), L5(TRAIN, BLUE, 12, 'stroke-dasharray="34 20" style="stroke-linecap:butt"')]
o += [L5(hold, '#fff', 20), L5(hold, HOLD, 11), L5(CARX, '#fff', 30), L5(CARX, RED, 16), L5([SPINE], '#fff', 58), L5([SPINE], RED, 42), L5([SPINE], '#fff', 3, 'stroke-dasharray="46 30" style="stroke-linecap:butt"')]
o += ['<circle cx="%.1f" cy="%.1f" r="17" fill="#fff" stroke="%s" stroke-width="9"/>' % (*q5(*p), BLUE) for p in J['stops']]
o += ['<circle cx="%.1f" cy="%.1f" r="44" fill="#fff" stroke="%s" stroke-width="16"/>' % (*q5(*sp(y)), RED) for y in (N1, N2, N3)]
opened = {1: WALK, 2: RED, 4: WALK, 5: WALK, 7: RED, 13: WALK}; o += ['<circle cx="%.1f" cy="%.1f" r="13" fill="%s" stroke="#fff" stroke-width="5"/>' % (*q5(p.x, p.y), opened.get(i, '#8A8682')) for i, p, *_ in ROW]
def tag(x, y, t, c=INK, s=50, a='middle'): u, v = q5(x, y); return text(u, v, t, s, c, a, halo=14)
o += [tag(442300, 4110870, 'CHURRIANA DE LA VEGA', '#8A8784', 54), tag(444500, 4110420, 'ARMILLA', '#8A8784', 54), tag(441130, 4109900, 'LAS GABIAS', '#8A8784', 54), tag(444440, 4108700, 'OGÍJARES', '#8A8784', 54), tag(443330, 4108060, 'ALHENDÍN', '#8A8784', 54),
      tag(443870, 4110595, '1  FOOD HALL', RED, 52), tag(443600, N2 + 14, '2  LABS', RED, 52, 'start'), tag(443570, N3 + 45, '3  FARM SCHOOL', RED, 52, 'start'),
      tag(442080, 4110130, 'FARM FIELDS', '#5B6B22'), tag(442800, 4109560, 'TEST FIELDS', '#5B6B22'), tag(443800, 4109990, 'ORCHARDS', '#5B6B22'), tag(442060, 4109480, 'RIVER PARK', '#4F6A1C')]
x_, y_ = q5(sx(4109440) + 0, 4109440); o.append('<text transform="translate(%.1f %.1f) rotate(90)" x="0" y="-38" font-size="46" fill="%s" text-anchor="middle" font-weight="600" stroke="#fff" stroke-width="13" paint-order="stroke">MAIN STREET</text>' % (x_, y_, RED))
ln = lambda c, w, x='': '<path d="M0 0h86" stroke="%s" stroke-width="%s" %s/>' % (c, w, x); sw = lambda c: '<rect y="-19" width="86" height="38" fill="%s"/>' % c
key = [(ln(RED, 34), 'Main street'), (ln(RED, 14), 'Cross street, cars'), (ln(HOLD, 11), 'Street today that we join'), (ln(WALK, 9, 'stroke-dasharray="1 17" stroke-linecap="round"'), 'Walk and bike'), (ln(BLUE, 12, 'stroke-dasharray="26 14"'), 'New train'), ('<g opacity=".42">%s</g>' % ln(RED, 26), 'New metro line'), ('<circle cx="43" r="13" fill="#8A8682"/>', 'Dead end that stays closed'),
       ('<circle cx="43" r="24" fill="%s" fill-opacity=".08" stroke="%s" stroke-width="5" stroke-dasharray="3 11" stroke-linecap="round"/>' % (RED, RED), 'Centre, 400 m around it'), (sw(LAB), 'Labs and offices'), (sw(GLASS), 'Greenhouses'), (sw(HALL), 'Hangars that stay'), (sw('#E2B866'), 'Old base buildings'), (sw(HOME), 'Homes'), (sw(FT[0]), 'Test fields'), (sw(FF[2]), 'Farm fields'), (sw('#E6EAD3') + ''.join('<circle cx="%d" cy="%d" r="4.6" fill="#8FA866"/>' % (12 + a * 15.5, b) for a in range(5) for b in (-9, 9)), 'Orchards'), (sw(FR[0]), 'Plots for residents')]
ky = H5 - 70 - 62 * len(key); o.append('<filter id="bl" x="-30%%" y="-30%%" width="160%%" height="160%%"><feGaussianBlur stdDeviation="45"/></filter><rect x="-300" y="%d" width="1330" height="%d" fill="#FCFCFB" filter="url(#bl)"/>' % (ky - 270, H5 - ky + 600) + text(90, ky - 150, 'Fields and labs', 104, INK, halo=0) + text(90, ky - 74, 'Urban skeleton, the whole base', 50, '#6F6A66', halo=0))
o += ['<g transform="translate(90 %d)">%s%s</g>' % (ky + i * 62, a, text(116, 16, t, 46, INK, halo=0)) for i, (a, t) in enumerate(key)]
o.append('<g transform="translate(3520 2850)"><path d="M0 0h500M0 -14v28M500 -14v28" stroke="%s" stroke-width="7" fill="none"/>%s%s<g transform="translate(570 -30)"><path d="M0 -62L26 22L0 6L-26 22Z" fill="%s"/>%s</g></g>' % (INK, text(250, -28, '500 m', 44, INK, 'middle'), text(250, 56, '1:5,000', 44, INK, 'middle'), INK, text(0, 68, 'N', 40, INK, 'middle')))
pg = '<!doctype html><html><head><meta charset="utf-8"><style>%s*{margin:0}@page{size:841mm 594mm;margin:0}svg{display:block;width:841mm;height:594mm}</style></head><body>%s</body></html>' % (font, SV % (W5, H5, W5, H5, '', W5, H5, ''.join(o)))
open(os.path.join(OUT, 'skeleton_fields.html'), 'w').write(pg)
allb = U(HG); print('hangars', [round(g.area) for g in BIG_], end=' '); print('=== main street %.0f m, cross %s m; labs %.3f km2 in %d, glass %.3f, homes %.3f in %d, hangars and base buildings %.3f km2 (%d)' % (SPINE.length, [round(g.length) for g in CARX], U(labs).area / 1e6, len(labs), U(glass).area / 1e6, U(homes).area / 1e6, len(homes), allb.area / 1e6, len(HG)))
print('fields: test %.2f, farm %.2f, residents %.2f, orchards %.2f km2, river park %.2f, base %.2f' % (A_(pt_), A_(pf), A_(pr), A_(po), RP.area / 1e6, base.area / 1e6)); print('new streets or walks through base buildings %.0f m, town buildings %.0f m' % (sum(g.intersection(allb).length for g in CARX + WK + [SPINE]), sum(g.intersection(U(vis)).length for g in CARX + WK)))
