"""Unit 03: the programme and skeleton map after the owner's own edit in Illustrator (26 Dec 2026), redrawn clean: straight edges, whole layers, areas written on the map, a key with
the totals. Coordinates of our plan are read from the owner's picture (2,000 x 1,413 px = the A1 sheet at 1:10,000, 1 px = 4.205 m). Built on skeleton_programme.py, same arguments."""
import os
_p = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'skeleton_programme.py')).read()
exec(_p[_p.index('_b = open('):_p.index('# ---- the areas inside')]); exec(_p[_p.index('def arrow('):_p.index('ext = lambda')].join(["one = lambda *s: '<g>%s</g>' % ''.join(s)\n", '']))
PXM = VW / 2000; g_ = lambda p: (VX + p[0] * PXM, VY - p[1] * PXM); PG_ = lambda *p: Polygon([g_(q) for q in p]).buffer(0); LN = lambda *p: LineString([g_(q) for q in p])
HB = [g for g in HG]
if os.environ.get('LOOK'): json.dump(dict(base=[((x - VX) / PXM, (VY - y) / PXM) for x, y in base.exterior.coords], old=[[((x - VX) / PXM, (VY - y) / PXM) for x, y in g.exterior.coords] for h in HB for g in parts(h)], train=[[((x - VX) / PXM, (VY - y) / PXM) for x, y in l.coords] for g in TRAIN for l in getattr(g, 'geoms', [g])], stops=[((x - VX) / PXM, (VY - y) / PXM) for x, y in J['stops']]), open(os.environ['LOOK'], 'w')); sys.exit()

# ---- the areas; the order is the priority, what is left is fields
rdA = lambda x: 490 - .2271 * (x - 1065); rdB = lambda x: 632 - .227 * (x - 1085) if x < 1174 else 611.8 - .258 * (x - 1174); msx_ = lambda y: 1197 - (y - 262) * .0602
wide = lambda w, *p: LN(*p).buffer(w * PXM / 2, cap_style=2, join_style=2)
YEL_ = U([PG_((1250, rdA(1250)), (1345, rdA(1345)), (1345, 570.3), (1296.8, 570.3), (1299, 560), (1229, 545)), PG_((1262, rdB(1262)), (1294, rdB(1294)), (1299, 560), (1345, 570), (1345, 631), (1256.5, 612))])
GR = U([wide(17, (1081.5, 405), (1107.5, 538)), wide(17, (1125.5, 630), (1160, 806)), wide(18, (942, 418), (974, 538), (1098, 639)), PG_((1085, 632), (1174, rdB(1174)), (1172.5, 634.5), (1093, 653)), wide(17, (1138, 705), (930, 737)), wide(16, (1108, 556), (1224, 529.7)),
        PG_((1090, 456), (1187, 434), (1184.5, rdA(1184.5)), (1085, rdA(1085))), PG_((1163.5, rdA(1163.5)), (1184.4, rdA(1184.4)), (1181.5, 514), (1172.5, 516)), PG_((1094.5, 803), (1164, 787), (1164, 812), (1094.5, 840)), PG_((1190, 857), (1220, 857), (1220, 904), (1190, 904)),
        PG_((1203.4, 650.5), (1238.5, 642.5), (1266, 766.5), (1233, 774)), PG_((1219, rdA(1219)), (1345, rdA(1345)), (1345, 632), (1240.5, 657), (1235.8, rdB(1235.8)), (1225.5, rdB(1225.5)), (1221, 530), (1210, 524))]).difference(YEL_)
FR_ = U([PG_((1149, 380), (1189.6, 380), (1186, 434.8), (1158.6, 441)), PG_((1186.2, 436.5), (1223, 428), (1230.4, rdA(1230.4)), (1219, rdA(1219)), (1210, 526), (1180.5, 533)), PG_((1147.5, 547), (1221, 530), (1225.5, rdB(1225.5)), (1161.5, rdB(1161.5))), PG_((1130, 645), (1172, 634), (1174, rdB(1174)), (1193.7, rdB(1193.7)), (1242.6, 815.5), (1164, 815.5), (1150, 800))])
LB = U([PG_((1093.8, 380), (1190, 380), (1164, 815), (1150, 815), (1093.8, 804)), PG_((1193.7, rdB(1193.7)), (1235.8, rdB(1235.8)), (1238.5, 642.5), (1203.4, 650.5))])
HM = U([PG_((680, 551), (1085, 459.7), (1085, 350), (680, 440)), PG_((1186, 370), (1345, 370), (1345, rdA(1345)), (1180, rdA(1180))), PG_((1230, 659), (1345, 632), (1345, 815.5), (1242.6, 815.5), (1200, 640))])
UN = PG_((1093.8, 830), (1170, 800), (1158, 830), (1158, 909), (1060, 909), (1093.8, 875)); SH = PG_((1252, 815.5), (1345, 815.5), (1345, 1060), (1224, 1060), (1223, 993))
ZN, left = {}, base
for n, c, g in (('Hangars and old base, public', HER, YEL_), ('Gardens and green walks', GRN, GR), ('University', UNI, UN), ('Offices, shops below', OFF, FR_), ('Labs', LABS, LB), ('Homes', HOM, HM), ('Student homes, cafés below', STU, SH), ('Fields', '#B9CB78', base)):
    g = U([z for z in parts(g.intersection(left)) if z.area > 40]); left = left.difference(g); ZN[n] = (c, g)
small = [z for z in parts(ZN['Fields'][1]) if z.area < 4000]; ZN['Fields'] = (ZN['Fields'][0], ZN['Fields'][1].difference(U(small).buffer(.01)) if small else ZN['Fields'][1])                    # slivers go to the neighbour with the longest shared edge
for z in small: n = max((k for k in ZN), key=lambda k: ZN[k][1].buffer(1).intersection(z.boundary).length); ZN[n] = (ZN[n][0], U([ZN[n][1], z.buffer(.02)]).intersection(base))
n = 'Labs'; ZN[n] = (LABS, ZN[n][1].difference(LN((1092, 559.5), (1109, 555.7)).buffer(.05)))
n = 'Offices, shops below'; ZN[n] = (OFF, ZN[n][1].difference(LN((1150, rdB(1150)), (1174, 611.8), (1240, rdB(1240))).buffer(.05)))
hb = U(HB); print('slivers', [(round(z.area), round((z.centroid.x - VX) / PXM), round((VY - z.centroid.y) / PXM)) for z in small]); print('old buildings outside the yellow area: %.0f of %.0f m2' % (hb.difference(ZN['Hangars and old base, public'][1]).area, hb.area))
I = '2 Our plan, areas'; LAY[:] = [l for l in LAY if not l['folder'].startswith('0')]
for i, l in enumerate(LAY): l['id'] = 'l%02d' % i                                                                 # ids stay unique after the town plans are gone
for l in LAY: l['svg'] = l['svg'].replace('#E9E6E2', '#F1EEEB').replace('#DFDBD6', '#EBE8E4').replace('#C9C4BE', '#DCD8D3')
RP2 = U([RP, U([RP, base]).buffer(45).buffer(-45).difference(base).intersection(RP.buffer(70)).intersection(box(VX, VY - 900 * PXM, VX + 1100 * PXM, VY))]).difference(base); 
add(I, 'River park', F5(RP2, '#7FAE4E')); ORD = ('Fields', 'Homes', 'Student homes, cafés below', 'Labs', 'Offices, shops below', 'University', 'Gardens and green walks', 'Hangars and old base, public')
for n in ORD: add(I, n, *[F5(z, ZN[n][0], '#fff', 9) for z in parts(ZN[n][1])])
WT_ = [g.difference(U(river).buffer(60)) for g in WT] + river; add(I, 'River', L5(WT_, '#3FA7D0', 26)); add(I, 'Base boundary', '<path d="%sZ" fill="none" stroke="%s" stroke-width="10"/>' % (D_(base.exterior, q5), INK))
# ---- the skeleton
K = '3 Skeleton'; T3 = '#1E4E79'; MAIN_ = '#7E1F1E'; ORA = '#E08A1E'; WG = '#2F7D3A'
ci = re.findall(r'<circle[^>]*/>', grp('Stations')); pa = re.findall(r'<path[^>]*/>', grp('Metro'))
for n, c in (('Metro today', '#4A6B80'), ('New metro line', '#992B2A')): add(K, n, mv(''.join(one(q.replace(c, '#fff').replace('stroke-width="9"', 'stroke-width="17"'), q) for q in pa if c in q) + ''.join(q for q in ci if c in q)))
cr = [LN((1042, 384), (1065, 490), (1316, rdA(1316))), LN((770, 456), (770, 498), (905, 612), (1085, 632), (1174, 611.8), (1336, 570)), LN((1164, 815.5), (1308, 815.5))]
for l in cr: print('street over old buildings %.0f m2' % l.buffer(9).intersection(hb).area)
add(K, 'Cross streets', *[arrow(l, ORA, 30, i < 2, True, 'stroke-linejoin="round"') for i, l in enumerate(cr)])
wk = [LN((1160, 806), (1081.5, 405)), LineString(list(smooth([g_(q) for q in ((1124, 634), (1092, 634), (974, 538), (945, 430))], 3).coords)), LN((1138, 705), (944, 734.7)), LineString(list(smooth([g_(q) for q in ((1108, 556), (1226, 529.5), (1235, 526), (1242, 493.5), (1262, 491.5), (1290, 496.2), (1313, 493.7), (1329, 478))], 1).coords)), LineString(list(smooth([g_(q) for q in ((1166, 818), (1200, 836), (1207, 880), (1201, 930), (1205, 972))], 3).coords))]
print('walks over old buildings m', [round(l.intersection(hb).length) for l in wk]); add(K, 'Green walks', *[arrow(l, WG, 13, False, True, 'stroke-dasharray="52 34"', 5.4, 4.6) for l in wk])
ms = LN((msx_(258), 258), (1164, 812), (988, 1064)); add(K, 'Main street', arrow(ms, MAIN_, 76, case=0, hw=2.5, hl=2.2))
tl = [z for g in TRAIN for z in getattr(g, 'geoms', [g])]; px_ = lambda q: ((q[0] - VX) / PXM, (VY - q[1]) / PXM); keep = [l for l in tl if not (abs(px_(l.coords[0])[0] - 1093) < 3 and abs(px_(l.coords[0])[1] - 407) < 5)]; mid = [l for l in tl if l not in keep][0]
north = [l for l in keep if abs(px_(l.coords[0])[0] - 551) < 2][0]; east = [l for l in keep if l is not north]
tail = [q for q in mid.coords if px_(q)[1] > 905]; T_ = [LineString([q for q in north.coords if px_(q)[0] < 1180] + [g_((msx_(388), 388)), g_((1164, 812)), g_((1096, 909.5))] + tail)] + east
ln_ = lambda gs: [z for g in gs for z in getattr(g, 'geoms', [g]) if z.geom_type == 'LineString' and z.length > 1]
add(K, 'New train', L5(ln_([l.difference(ms.buffer(38)) for l in T_]), T3, 22, 'stroke-dasharray="1 42"'), L5(ln_([l.intersection(ms.buffer(38)) for l in T_]), '#fff', 18, 'stroke-dasharray="1 42"'))
ST_ = [q for q in J['stops'] if not (1088 < px_(q)[0] < 1098 and 480 < px_(q)[1] < 820)] + [g_((msx_(490), 490)), g_((msx_(634), 634)), g_((1164, 800))]
add(K, 'Train stops', *['<circle cx="%.1f" cy="%.1f" r="30" fill="#fff" stroke="%s" stroke-width="15"/>' % (*q5(*p), T3) for p in ST_])
# ---- words: name and area of every part
km = lambda a: '%.2f km²' % (a / 1e6); used_ = []
def lab(n, name, x, y, sz=40, r=0, c='#fff', tot=False, dy=0):
    z = ZN[n][1] if tot else min(parts(ZN[n][1]), key=lambda z: z.distance(Point(*g_((x, y))))); used_.append((n, x, y, round(z.distance(Point(*g_((x, y))))))); X, Y = q5(*g_((x, y))); t_ = lambda s, y, w, f: '<text x="%.0f" y="%.0f" font-size="%d" font-weight="%d" fill="%s" text-anchor="middle">%s</text>' % (X, y, f, w, c, s); rows = name.split('|') if name else []
    return '<g transform="rotate(%.1f %.0f %.0f)">%s%s</g>' % (r, X, Y, ''.join(t_(s, Y + (i - len(rows) / 2 + .32) * sz * 1.12, 600, sz) for i, s in enumerate(rows)), t_(km(z.area), Y + (len(rows) / 2 + .32) * sz * 1.12, 400, sz))
DK = '#3D4A17'; R_ = -12.8
LBL = [('Fields', 'FIELDS', 985, 672, 66, 0, DK), ('Fields', 'FIELDS', 1042, 555, 44, 0, DK), ('Fields', 'FIELDS', 1040, 785, 44, 0, DK), ('Fields', 'FIELDS', 1176, 922, 30, 0, DK), ('Homes', 'HOMES', 860, 480, 44, R_), ('Homes', 'HOMES', 1010, 447, 44, R_), ('Homes', 'HOMES', 1250, 424, 38, 0), ('Homes', 'HOMES', 1274, 700, 38, -82),
       ('Student homes, cafés below', 'STUDENT HOMES', 1252, 905, 34, -81), ('Labs', 'LABS', 1125, 428, 36, R_), ('Labs', 'LABS', 1137, 505, 38, R_), ('Labs', 'LABS', 1138.5, 588, 28, R_), ('Labs', 'LABS', 1110, 676, 26, 0), ('Labs', 'LABS', 1118, 765, 36, 0), ('Labs', 'LABS', 1217, 626, 26, R_),
       ('Offices, shops below', 'OFFICES', 1168, 418, 26, -83), ('Offices, shops below', 'OFFICES', 1201, 500, 28, -83), ('Offices, shops below', 'OFFICES', 1204, 570, 32, R_), ('Offices, shops below', 'OFFICES|SHOPS BELOW', 1202, 768, 27, 0), ('University', 'UNI', 1142, 886, 27, 0), ('Hangars and old base, public', 'OLD BASE|PUBLIC', 1277, 524, 40, 0, '#4A3205'), ('Gardens and green walks', 'GARDENS', 1234, 706, 38, 77, '#fff', True)]
W_ = '4 Words'; add(W_, 'Names and areas', *[lab(*l) for l in LBL])
print('labels outside their area:', [u for u in used_ if u[3]])
for n in ORD: print(n, km(ZN[n][1].area), [(round(z.area), round((z.representative_point().x - VX) / PXM), round((VY - z.representative_point().y) / PXM)) for z in sorted(parts(ZN[n][1]), key=lambda z: -z.area)][:9])
tot = sum(g.area for c, g in ZN.values()); print('sum %.4f base %.4f km2; river park outside %.3f' % (tot / 1e6, base.area / 1e6, RP2.area / 1e6))
# ---- key
kx, ky = vx + 130, vy + VH - 1720; T = lambda x, y, s, f=46, w=400, a='start', c=INK: '<text x="%.0f" y="%.0f" font-size="%d" font-weight="%d" text-anchor="%s" fill="%s">%s</text>' % (x, y, f, w, a, c, s)
s = '<filter id="bl" x="-30%%" y="-30%%" width="160%%" height="160%%"><feGaussianBlur stdDeviation="50"/></filter><rect x="%.0f" y="%.0f" width="2560" height="2100" fill="#fff" filter="url(#bl)"/>' % (kx - 330, ky - 190) + T(kx, ky, 'Programme', 62, 600, c=RED) + T(kx + 1180, ky, 'Area', 46, 600, 'end') + T(kx + 1380, ky, 'Share', 46, 600, 'end')
vals = [(n, ZN[n][0], ZN[n][1].area) for n in sorted(ORD, key=lambda n: -ZN[n][1].area)]
for i, (n, c, a) in enumerate(vals): y = ky + 100 + i * 88; s += '<rect x="%.0f" y="%.0f" width="96" height="50" fill="%s"/>' % (kx, y - 41, c) + T(kx + 128, y, n) + T(kx + 1180, y, km(a), a='end') + T(kx + 1380, y, '%.1f%%' % (100 * a / tot), a='end')
y = ky + 100 + len(vals) * 88; s += '<path d="M%.0f,%.0fH%.0f" stroke="%s" stroke-width="5"/>' % (kx, y - 58, kx + 1380, INK) + T(kx + 128, y + 6, 'Whole base', 46, 600) + T(kx + 1180, y + 6, km(tot), 46, 600, 'end') + T(kx + 1380, y + 6, '100%', 46, 600, 'end')
s += '<rect x="%.0f" y="%.0f" width="96" height="50" fill="#7FAE4E"/>' % (kx, y + 65) + T(kx + 128, y + 106, 'River park, outside the base') + T(kx + 1180, y + 106, km(RP2.area), a='end')
hx = kx + 1560; s += T(hx, ky, 'Skeleton', 62, 600, c=RED); ln = lambda c, w, x='': '<path d="M0,-15H100" stroke="%s" stroke-width="%s" %s/>' % (c, w, x); ah = lambda c, w, h, x='': '<path d="M0,-15H72" stroke="%s" stroke-width="%d" %s/><path d="M104,-15L66,%dV%dZ" fill="%s"/>' % (c, w, x, -15 - h, -15 + h, c)
for i, (g, n) in enumerate(((ah(MAIN_, 26, 32), 'Main street, train on it'), (ah(ORA, 14, 22), 'Cross street'), (ah(WG, 9, 20, 'stroke-dasharray="22 12"'), 'Green walk'), (ln(T3, 17, 'stroke-dasharray="1 24" stroke-linecap="round"'), 'New train'), ('<circle cx="50" cy="-15" r="22" fill="#fff" stroke="%s" stroke-width="11"/>' % T3, 'Train stop'), (ln('#4A6B80', 18), 'Metro today'), (ln('#992B2A', 18), 'New metro line'), (ln('#3FA7D0', 20), 'Río Dílar'), (ln(INK, 9), 'Base boundary'))): s += '<g transform="translate(%.0f,%.0f)">%s</g>' % (hx, ky + 100 + i * 88, g) + T(hx + 132, ky + 100 + i * 88, n)
add(W_, 'Key', s); rx, ry = vx + VW - 1330, vy + VH - 170
add(W_, 'Scale and north', '<path d="M%.0f,%.0fh1000M%.0f,%.0fv-44M%.0f,%.0fv-44" stroke="%s" stroke-width="12" fill="none"/>' % (rx, ry, rx, ry + 6, rx + 1000, ry + 6, INK) + T(rx + 500, ry - 30, '1 km', 58, 600, 'middle') + T(rx + 500, ry + 70, '1:10,000', 52, 600, 'middle') + '<path d="M%.0f,%.0fl48,120l-48,-28l-48,28z" fill="%s"/>' % (rx + 1170, ry - 90, INK) + T(rx + 1170, ry + 90, 'N', 58, 600, 'middle'))
ff = ''.join("@font-face{font-family:P;font-weight:%d;src:url('file://%s/%s')}" % (w, os.environ['FONT_DIR'], f) for w, f in ((400, 'IBMPlexSans-Regular.ttf'), (600, 'IBMPlexSans-SemiBold.ttf')))
O = sys.argv[2]; os.makedirs(O + '/layers', exist_ok=True)
open(O + '/skeleton_programme.html', 'w').write('<!doctype html><meta charset="utf-8"><style>%s@page{size:841mm 594mm;margin:0}*{margin:0}body{font-family:P}svg{display:block;width:841mm;height:594mm;font-family:P}.off{display:none}</style><svg xmlns="http://www.w3.org/2000/svg" viewBox="%.0f %.0f %d %d">%s</svg>' % (ff, vx, vy, VW, VH, ''.join('<g id="%s">%s</g>' % (l['id'], l['svg']) for l in LAY)))
json.dump([{k: v for k, v in l.items() if k != 'svg'} for l in LAY], open(O + '/layers.json', 'w'))
