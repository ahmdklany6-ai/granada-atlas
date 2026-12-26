"""Unit 03, programme and skeleton, version 4 (owner, 26 Dec 2026): the university on one side of the main street, the street straight on both sides of its bend, few quiet colours from the mood board,
the red only for the main street, open arrow heads, Granada's metro black, everything new on rails navy, areas only in the key. No food workshops. Same arguments as skeleton_programme_v3.py, whose geometry it uses.
Layers 'Arrows' can be switched off; bare.html is the same map without them, to print a base for drawing by hand."""
import os
_v = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'skeleton_programme_v3.py')).read()
def _r(a, b):
    global _v
    assert _v.count(a) >= 1, a; _v = _v.replace(a, b)
_r("PG_((1094.5, 803), (1164, 787), (1164, 812), (1094.5, 840))", "PG_((1093.8, 829), (1166, 812), (1096, 911), (1093.8, 911))")     # garden between the university and the river
_r("UN = PG_((1093.8, 830), (1170, 800), (1158, 830), (1158, 909), (1060, 909), (1093.8, 875))", "UN = PG_((1093.8, 700), (1160, 690), (1166, 812), (1093.8, 829))")
_r("'University', UNI, UN)", "'University', UNI, max(parts(UN.difference(GR)), key=lambda z: z.area))"); exec(_v[:_v.index('# ---- the skeleton')])
CREAM, FLD, GAR, HOU, WK1, WK2, PUB, STR, DRK, OLV, RVR = '#E5E3DA', '#DDD8AE', '#8E9560', '#DDB8A8', '#7C9AAD', '#A9C0CB', '#E9D3A0', '#992B2A', '#29100C', '#53461C', '#6E9DB5'
for n in ZN:                                                                                                          # crumbs under 1,500 m2 join the neighbour they touch most
    for z in [z for z in parts(ZN[n][1]) if z.area < 1500]:
        m = max((k for k in ZN if k != n), key=lambda k: z.buffer(1).intersection(ZN[k][1]).area); print('crumb', n, round(z.area), '->', m)
        ZN[n] = (ZN[n][0], ZN[n][1].difference(z.buffer(.01))); ZN[m] = (ZN[m][0], ZN[m][1].union(z.buffer(.02)).buffer(0))
KEY = [('Fields', 'Fields', FLD, None), ('Gardens and green walks', 'Gardens and green walks', GAR, None), ('Homes', 'Homes', HOU, None), ('Student homes, cafés below', 'Student homes, cafés below', '#C78E7E', None), ('Offices, shops below', 'Offices, shops below', WK1, None),
       ('Labs', 'Labs', WK2, None), ('Hangars and old base, public', 'Old base, public', PUB, None), ('University', 'University', '#C9A050', None)]
def hatch_(g, c, gap, ang, w):                                                                                        # thin hatching
    x0, y0, x1, y1 = g.bounds; R = math.hypot(x1 - x0, y1 - y0); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; t = -R; ls = []; ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    while t < R:
        q = lambda u, v: (cx + u * ca - v * sa, cy + u * sa + v * ca); z = LineString([q(-R, t), q(R, t)]).intersection(g.buffer(-9))
        ls += [k for k in getattr(z, 'geoms', [z]) if k.geom_type == 'LineString' and k.length > 26]; t += gap
    return L5(ls, c, w)
LAY[:] = [l for l in LAY if l['folder'][0] == '1']
for l in LAY: l['svg'] = l['svg'].replace('#F1EEEB', '#F1EFE9').replace('#EBE8E4', '#ECE9E2').replace('#DCD8D3', '#DAD6CC')
I = '2 Our plan, areas'; add(I, 'River park', F5(RP2, '#AEB284'))
for n, t_, c, h_ in KEY:
    g = ZN[n][1]; add(I, t_, *[F5(z, c, c, 1) for z in parts(g)] + ([hatch_(z, h_, 30, 38, 4) for z in parts(g) if z.area > 3000] if h_ else []))
edges_ = U([z.boundary for n in ZN for z in parts(ZN[n][1]) if z.area > 500]).difference(base.boundary.buffer(4)); from shapely.ops import linemerge
el = linemerge([z for z in getattr(edges_, 'geoms', [edges_]) if z.geom_type == 'LineString']); add(I, 'Thin edges', L5([z for z in getattr(el, 'geoms', [el]) if z.length > 25], '#FBFAF6', 6))
add(I, 'River', L5([g.difference(U(river).buffer(60)) for g in WT] + river, RVR, 26)); add(I, 'Base boundary', '<path d="%sZ" fill="none" stroke="%s" stroke-width="7"/>' % (D_(base.exterior, q5), DRK))
# ---- skeleton
K = '3 Lines'; ci = re.findall(r'<circle[^>]*/>', grp('Stations')); pa = re.findall(r'<path[^>]*/>', grp('Metro')); MT, MN = '#161616', '#1B3557'
for n, c, d_ in (('Metro today', '#4A6B80', MT), ('New metro line', '#992B2A', MN)): add(K, n, mv(''.join(one(q.replace(c, '#fff').replace('stroke-width="9"', 'stroke-width="15"'), q.replace(c, d_).replace('stroke-width="9"', 'stroke-width="7"')) for q in pa if c in q) + ''.join(q.replace(c, d_) for q in ci if c in q)))
px_ = lambda q: ((q[0] - VX) / PXM, (VY - q[1]) / PXM); tl = [z for g in TRAIN for z in getattr(g, 'geoms', [g])]; keep = [l for l in tl if not (abs(px_(l.coords[0])[0] - 1093) < 3 and abs(px_(l.coords[0])[1] - 407) < 5)]; mid = [l for l in tl if l not in keep][0]
north = [l for l in keep if abs(px_(l.coords[0])[0] - 551) < 2][0]; east = [l for l in keep if l is not north]; tail = [q for q in mid.coords if px_(q)[1] > 905]
ms = LineString([g_((msx_(258), 258)), g_((1164, 812)), g_((988, 1062))]); br = g_((1096, 909.5))
A = '4 Arrows'
cr = [LN((1042, 384), (1065, 490), (1316, rdA(1316))), LN((770, 456), (770, 498), (905, 612), (1085, 632), (1174, 611.8), (1336, 570)), LN((1164, 815.5), (1308, 815.5))]
wk = [LN((1160, 806), (1081.5, 405)), LineString(list(smooth([g_(q) for q in ((1124, 634), (1092, 634), (974, 538), (945, 430))], 3).coords)), LN((1138, 705), (944, 734.7)), LineString(list(smooth([g_(q) for q in ((1108, 556), (1226, 529.5), (1235, 526), (1242, 493.5), (1262, 491.5), (1290, 496.2), (1313, 493.7), (1329, 478))], 1).coords)), LineString(list(smooth([g_(q) for q in ((1166, 818), (1200, 836), (1207, 880), (1201, 930), (1205, 972))], 3).coords))]
msl = ms
def pen(l, c, w, hd, back=False, x=''):                                                                               # an open, drawn arrow head
    o = L5([l], c, w, 'stroke-linejoin="round" ' + x)
    for d0, d1 in ([(l.length, l.length - hd * .5)] + ([(0, hd * .5)] if back else [])):
        a, b = l.interpolate(d0), l.interpolate(d1); t = math.atan2(b.y - a.y, b.x - a.x); f = lambda k, r: (a.x + r * math.cos(t + k), a.y + r * math.sin(t + k)); o += L5([LineString([f(.56, hd), (a.x, a.y), f(-.56, hd)])], c, w * .95, 'stroke-linejoin="round"')
    return one(o)
add(A, 'Cross streets', *[pen(l, '#74362D', 15, 78, i < 2) for i, l in enumerate(cr)]); add(A, 'Green walks', *[pen(l, OLV, 10, 60, False, 'stroke-dasharray="40 34"') for l in wk])
add(A, 'Main street', pen(msl, STR, 58, 170, True))
T1 = [q for q in north.coords if px_(q)[0] < 1180] + [g_((msx_(388), 388))]; ln_ = lambda gs: [z for g in gs for z in getattr(g, 'geoms', [g]) if z.geom_type == 'LineString' and z.length > 1]; DT = 'stroke-dasharray="1 40"'
from shapely.ops import substring; on = substring(msl, msl.project(Point(*g_((msx_(388), 388)))), msl.project(Point(*br))); T_ = [LineString([on.coords[-1]] + tail)] + east
add(K, 'New train, north edge', L5([LineString(T1)], MN, 15, DT)); add(K, 'New train', L5(T_, MN, 15, DT)); add(A, 'Train on the main street', L5([on], '#fff', 13, DT))
ST_ = [q for q in J['stops'] if not (1088 < px_(q)[0] < 1098 and 480 < px_(q)[1] < 820)]; snap = [msl.interpolate(msl.project(Point(*g_(q)))) for q in ((1183, 490), (1175, 634), (1164, 800))]
add(A, 'Train stops', *['<circle cx="%.1f" cy="%.1f" r="26" fill="#fff" stroke="%s" stroke-width="12"/>' % (*q5(*p), MN) for p in ST_ + [(p.x, p.y) for p in snap]])
# ---- words: only the big parts
W_ = '5 Words'; TX = lambda s, x, y, f, r=0, c=INK, w=600: '<g transform="rotate(%.1f %.0f %.0f)"><text x="%.0f" y="%.0f" font-size="%d" font-weight="%d" fill="%s" text-anchor="middle">%s</text></g>' % (r, *q5(*g_((x, y))), q5(*g_((x, y)))[0], q5(*g_((x, y)))[1] + f * .34, f, w, c, s)
add(W_, 'Names', *[TX(*a) for a in (('Fields', 900, 652, 84), ('Homes', 862, 484, 54, -12.8), ('Homes', 1275, 700, 48, -81), ('Student homes', 1252, 905, 44, -81), ('Offices', 1208, 745, 50, 78), ('Labs', 1135, 508, 48, -12.8), ('Old base', 1278, 525, 50), ('University', 1121, 771, 44, 77))],
    *[TX(s, x, y, f, 0, '#9A958A', 400) for s, x, y, f in (('Churriana', 905, 340, 80), ('Armilla', 1475, 400, 80), ('Las Gabias', 385, 664, 80), ('Alhendín', 905, 1190, 80), ('Ogíjares', 1710, 970, 80), ('Granada', 1868, 58, 80))])
tot = sum(g.area for c, g in ZN.values()); kx, ky = vx + 130, vy + VH - 1560; T = lambda x, y, s, f=46, w=400, a='start', c=INK: '<text x="%.0f" y="%.0f" font-size="%d" font-weight="%d" text-anchor="%s" fill="%s">%s</text>' % (x, y, f, w, a, c, s); km = lambda a: '%.2f km²' % (a / 1e6)
s = '<filter id="bl" x="-30%%" y="-30%%" width="160%%" height="160%%"><feGaussianBlur stdDeviation="50"/></filter><rect x="%.0f" y="%.0f" width="2560" height="2100" fill="#fff" filter="url(#bl)"/>' % (kx - 330, ky - 190)
def sw(y, c, h_):
    q = box(0, 0, 96, 50); ls = ''.join('<path d="M%.0f,%.0fL%.0f,%.0f" stroke="%s" stroke-width="4"/>' % (kx + a, y + 7, kx + a + 30, y - 38, h_) for a in (4, 24, 45, 62)) if h_ else ''
    return '<rect x="%.0f" y="%.0f" width="96" height="50" fill="%s"/>%s' % (kx, y - 41, c, ls)
for i, (n, t_, c, h_) in enumerate(KEY): y = ky + i * 84; s += sw(y, c, h_) + T(kx + 128, y, t_) + T(kx + 1120, y, km(ZN[n][1].area), a='end') + T(kx + 1290, y, '%.0f%%' % (100 * ZN[n][1].area / tot), a='end')
y = ky + len(KEY) * 84 + 14; s += T(kx + 128, y, 'The base', 46, 600) + T(kx + 1120, y, km(tot), 46, 600, 'end'); s += sw(y + 92, '#AEB284', None) + T(kx + 128, y + 92, 'River park, outside the base') + T(kx + 1120, y + 92, km(RP2.area), a='end'); hx = kx + 1500; ln = lambda c, w, x='': '<path d="M0,-15H100" stroke="%s" stroke-width="%s" %s/>' % (c, w, x); ah = lambda c, w, x='': '<path d="M0,-15H98" stroke="%s" stroke-width="%d" %s/><path d="M70,-36L100,-15L70,6" fill="none" stroke="%s" stroke-width="%d"/>' % (c, w, x, c, w)
for i, (g, n) in enumerate(((ah(STR, 18), 'Main street'), (ah('#74362D', 8), 'Cross street'), (ah(OLV, 6, 'stroke-dasharray="20 14"'), 'Green walk'), (ln(MN, 13, 'stroke-dasharray="1 24" stroke-linecap="round"'), 'New train'), (ln(MT, 15), 'Metro today'), (ln(MN, 15), 'New metro line'), (ln(RVR, 20), 'Río Dílar'), (ln(DRK, 7), 'Base boundary'))): s += '<g transform="translate(%.0f,%.0f)">%s</g>' % (hx, ky + i * 84, g) + T(hx + 132, ky + i * 84, n)
add(W_, 'Key', s); rx, ry = vx + VW - 1330, vy + VH - 170
add(W_, 'Scale and north', '<path d="M%.0f,%.0fh1000" stroke="%s" stroke-width="7" fill="none"/>' % (rx, ry, INK) + T(rx + 500, ry - 28, '1 km', 50, 400, 'middle') + T(rx + 500, ry + 64, '1:10,000', 46, 400, 'middle') + '<path d="M%.0f,%.0fV%.0fM%.0f,%.0fl30,-44l30,44" stroke="%s" stroke-width="7" fill="none"/>' % (rx + 1170, ry + 20, ry - 110, rx + 1140, ry - 66, INK) + T(rx + 1170, ry + 74, 'N', 48, 400, 'middle'))
for i, l in enumerate(LAY): l['id'] = 'l%02d' % i
for n, t_, *_x in KEY: print(t_, round(ZN[n][1].area), [(round(z.area), round((z.representative_point().x - VX) / PXM), round((VY - z.representative_point().y) / PXM)) for z in sorted(parts(ZN[n][1]), key=lambda z: -z.area)][:6])
hb = U(HB); print('sum %.4f base %.4f' % (tot / 1e6, base.area / 1e6), 'uni parts', len(parts(ZN['University'][1])), 'uni under the street m2 %.0f' % ZN['University'][1].intersection(msl.buffer(29)).area, 'streets, walks over old buildings', [round(l.buffer(8).intersection(hb).area) for l in cr + wk], 'main street over town buildings m2 %.0f' % msl.buffer(10).intersection(U(bt)).area)
ff = ''.join("@font-face{font-family:P;font-weight:%d;src:url('file://%s/%s')}" % (w, os.environ['FONT_DIR'], f) for w, f in ((400, 'IBMPlexSans-Regular.ttf'), (600, 'IBMPlexSans-SemiBold.ttf')))
O = sys.argv[2]; os.makedirs(O + '/layers', exist_ok=True)
def out(name, bare): open(O + '/' + name + '.html', 'w').write('<!doctype html><meta charset="utf-8"><style>%s@page{size:841mm 594mm;margin:0}*{margin:0}body{font-family:P}svg{display:block;width:841mm;height:594mm;font-family:P}</style><svg xmlns="http://www.w3.org/2000/svg" viewBox="%.0f %.0f %d %d">%s</svg>' % (ff, vx, vy, VW, VH, ''.join('<g id="%s">%s</g>' % (l['id'], l['svg']) for l in LAY if not (bare and l['folder'][0] == '4'))))
out('skeleton_programme', False); out('bare', True); json.dump([{k: v for k, v in l.items() if k != 'svg'} for l in LAY], open(O + '/layers.json', 'w'))
