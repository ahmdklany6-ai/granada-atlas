"""Unit 03: the layers of alternative 1 one by one, in the frame and style of one_by_one.py (owner, 28 Dec 2026): each map has one layer in full colour, the other layers of the plan pale under it.
usage: CEIL=<ceil.npz> FADE=.2 one_by_one_programme.py <step6.html> <out dir> <step1.html, FADE=1 PALE=1> <step1.html, pale> <geo.json>; writes P01.html .. and pages.json with the titles"""
import os, sys
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'one_by_one.py')).read())
from shapely.geometry import shape; from shapely import affinity; from shapely.ops import substring, nearest_points
G = json.load(open(sys.argv[5])); A = {k: shape(v).buffer(0) for k, v in G['areas'].items()}; base1 = shape(G['base']); RP2 = shape(G['river_park']); U = unary_union
FLD, GAR, HOU, STU, WK1, WK2, PUB, UNI, STR, DRK, OLV, RVR, MT, MN = '#DDD8AE', '#8E9560', '#DDB8A8', '#C78E7E', '#7C9AAD', '#A9C0CB', '#E9D3A0', '#C9A050', '#992B2A', '#74362D', '#53461C', '#6E9DB5', '#161616', '#1B3557'
STRIPE = '#7A4650'; prt = lambda g: [z for z in getattr(g, 'geoms', [g]) if z.geom_type == 'Polygon']
HM = prt(A['Homes']); HN = U([z for z in HM if z.centroid.x < 443400]); HE_ = U([z for z in HM if z.centroid.x >= 443400])
Zn = {'f': (A['Fields'], FLD, 0), 'g': (A['Gardens and green walks'], GAR, 0), 'he': (HE_, HOU, 0), 'hn': (HN, HOU, 1), 's': (A['Student homes, cafés below'], STU, 1), 'o': (A['Offices, shops below'], WK1, 1), 'l': (A['Labs'], WK2, 0), 'b': (A['Hangars and old base, public'], PUB, 0), 'u': (A['University'], UNI, 0)}
km = lambda *k: (lambda a: '%.2f km², %.0f%%' % (a / 1e6, 100 * a / base1.area))(sum(Zn[q][0].area for q in k))
def zebra(g, w=26, gap=60, ang=45):                                                                              # stripes in metres on the ground, all on one grid
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang)); x0, y0, x1, y1 = g.bounds; vs = [-x * s + y * c for x in (x0, x1) for y in (y0, y1)]; us = [x * c + y * s for x in (x0, x1) for y in (y0, y1)]; o = []
    for k in range(int(min(vs) // gap) - 1, int(max(vs) // gap) + 2): o += prt(Polygon([(u * c - v * s, u * s + v * c) for u, v in ((min(us), k * gap), (max(us), k * gap), (max(us), k * gap + w), (min(us), k * gap + w))]).intersection(g))
    return U([z for z in o if z.area > 40])
area = lambda *k: ''.join(poly(Zn[q][0], f2, Zn[q][1]) + (poly(zebra(Zn[q][0]), f2, STRIPE) if Zn[q][2] else '') for q in k)
edge = lambda w=6: '<path d="%sZ" fill="none" stroke="%s" stroke-width="%s"/>' % (D_(base1.exterior, f2), '#29100C', w)
# ---- streets: ours run up to the real street they meet; the real ones go on from there
named = lambda *n: [g for q, g in AL.values() if q.get('nm') in n and q['hw'] not in ('cycleway', 'footway', 'path', 'track')]
cirv = U(named('Circunvalación Las Gabias - Alhendín')); m0 = shape(G['main']); hit = m0.intersection(cirv.buffer(3)); d1 = m0.project(hit.centroid); d0 = m0.project(m0.intersection(base1.exterior).geoms[0] if m0.intersection(base1.exterior).geom_type != 'Point' else m0.intersection(base1.exterior))
d0 = min(m0.project(p) for p in getattr(m0.intersection(base1.exterior), 'geoms', [m0.intersection(base1.exterior)])); C0 = [shape(z) for z in G['cross']]
def trim(l, near):                                                                                              # from where the line meets the first real street to where it meets the last one
    e = [l.project(nearest_points(l, U(named(n)).intersection(l.buffer(90)))[0]) for n in near]; return substring(l, *(e if len(e) == 2 else [0, e[0]]))
main1 = substring(m0, d0, d1); CR = [trim(C0[0], ('Calle Toril', 'Calle Vigo')), trim(C0[1], ('Camino Chirivi', 'Carretera de Sierra Nevada')), trim(C0[2], ('Carretera de Sierra Nevada',))]
WKS = [shape(z) for z in G['walks']]; print('main %.0f m, inside %.0f' % (main1.length, main1.intersection(base1).length), 'cross', [round(l.length) for l in CR], 'walks', [round(l.length) for l in WKS], 'walks sum %.0f' % sum(l.length for l in WKS))
def street_(names, pt, r):                                                                                     # the named street near a joint, up to r metres from it
    g = U([z for z in named(*names)]).intersection(Point(pt).buffer(r)); return [z for z in getattr(g, 'geoms', [g]) if z.geom_type == 'LineString']
J_ = [(main1.coords[0], ('Calle Santa Lucía',), 900, 'Calle Santa Lucía', (34, -46), 'start'), (main1.coords[-1], ('Circunvalación Las Gabias - Alhendín',), 2200, 'Circunvalación', (-46, 60), 'end'), (CR[0].coords[0], ('Calle Toril',), 900, 'Calle Toril', (-34, -58), 'end'), (CR[0].coords[-1], ('Calle Vigo',), 700, 'Calle Vigo', (10, -40), 'start'),
      (CR[1].coords[0], ('Camino Chirivi',), 900, 'Camino Chirivi', (-34, -46), 'end'), (CR[1].coords[-1], ('Carretera de Sierra Nevada',), 1700, 'Carretera de Sierra Nevada', (44, 14), 'start'), (CR[2].coords[-1], ('Carretera de Sierra Nevada',), 100, '', (0, 0), 'start')]
HL = [z for p, n, r, *_ in J_ for z in street_(n, p, r)]
for p, n, r, t, *_ in J_: print('join', t or n[0], 'gap to the street %.0f m' % U(named(*n)).distance(Point(p)), 'length shown %.0f' % sum(z.length for z in street_(n, p, r)))
JP = ''.join(ring_(p[:2], f2, 15) for p, *_ in J_); join_ = P_(HL, f2, '#fff', 24) + P_(HL, f2, HOLD, 15)
jn = ''.join(text(f2(*p[:2])[0] + dx, f2(*p[:2])[1] + dy, t, 34, '#A85F08', a) for p, n, r, t, (dx, dy), a in J_ if t)
main_ = P_([main1], f2, '#fff', 34) + P_([main1], f2, STR, 24); cross_ = P_(CR, f2, '#fff', 20) + P_(CR, f2, DRK, 11); DW = 'stroke-dasharray="24 15" style="stroke-linecap:butt"'; walk_ = P_(WKS, f2, OLV, 9, DW)
TR = [shape(z) for z in G['train']]; on1 = TR[-1]; DT = 'stroke-dasharray="1 19"'; TRo = TR[:-1]
train_ = P_(TRo, f2, '#fff', 22) + P_(TRo, f2, MN, 11, DT) + P_([on1], f2, STR, 24) + P_([on1], f2, '#fff', 9, DT); stp = lambda r=15: ''.join('<circle cx="%.1f" cy="%.1f" r="%d" fill="#fff" stroke="%s" stroke-width="7"/>' % (*f2(*p), r, MN) for p in G['stops'])
metro_ = ('<g %s>%s%s</g>' % (TF, old('Metro'), old('Stations'))).replace('#4A6B80', MT).replace(RED, MN)
riv_ = P_(river, f2, '#fff', 24) + P_(river, f2, RVR, 15); park_ = poly(RP2, f2, '#AEB284') + poly(pk, f2, '#7F9138', GREEN, 3); hg = [shape(z) for z in G['hangars']]; hang_ = poly(U(hg), f2, '#7A5A1E')
w_ = lambda x, y, t, r=0, s=36: '<g transform="rotate(%.1f %.1f %.1f)">%s</g>' % (r, *f2(x, y), text(f2(x, y)[0], f2(x, y)[1] + s * .34, t, s, INK, 'middle'))
sz = lambda c: '<g><rect y="-18" width="80" height="36" fill="%s"/>%s</g>' % (c, ''.join('<path d="M%d 18L%d -18h14L%d 18z" fill="%s"/>' % (x, x + 36, x + 14, STRIPE) for x in (-4, 30))) + '<path d="M80 -20h14v40h-14zM-14 -20h14v40h-14z" fill="#FCFCFB"/>'
KM, KC, KW, KT, KS = (ln(STR, 24), 'Main street'), (ln(DRK, 11), 'Cross street'), (ln(OLV, 9, 'stroke-dasharray="24 12"'), 'Green walk'), (ln(MN, 11, 'stroke-dasharray="1 19" stroke-linecap="round"'), 'New train'), (dot('#fff', 'stroke="%s" stroke-width="7"' % MN), 'Stop')
KJ, KR = (ln(HOLD, 15), 'Street today that we join'), (dot('#fff', 'stroke="%s" stroke-width="7"' % INK), 'Where old and new join'); MK = [(ln(MT, 10), 'Granada line today'), (ln(MN, 10), 'New line to Las Gabias')]
RK = (sq('#AEB284'), 'New river park, %.2f km²' % (RP2.area / 1e6))
KA = lambda: [(sq(FLD), 'Fields'), (sq(GAR), 'Gardens and green walks'), (sq(HOU), 'Homes'), (sz(HOU), 'Homes, shops below'), (sz(STU), 'Student homes, cafés below'), (sz(WK1), 'Offices, shops below'), (sq(WK2), 'Labs'), (sq(PUB), 'Old base, public'), (sq(UNI), 'University')]
LY = {'buildings': ('Buildings', LAY[0][1], LAY[0][2]), 'today': LAY[1], 'metro': ('Metro', metro_, MK), 'base': ('The whole base opens', poly(base1, f2, '#EFCFC8') + edge(9) + at(443000, 4109700, '3.71 km²', RED, 56, 'middle'), [(sq('#EFCFC8', 'stroke="#29100C" stroke-width="5"'), 'Air base, %.2f km²' % (base1.area / 1e6))]),
  'river': ('River', riv_ + at(441500, 4109060, 'RÍO DÍLAR', '#3F7088', 38, 'end'), [(ln(RVR, 15), 'Río Dílar')]), 'park': ('River park', park_ + riv_ + at(441500, 4109060, 'RIVER PARK', GREEN, 38, 'end') + at(441000, 4110560, 'PARK TODAY', GREEN, 32, 'end'), [(sq('#7F9138'), 'Park today'), RK]),
  'f': ('Fields', area('f'), [(sq(FLD), 'Fields, ' + km('f'))]), 'g': ('Gardens and green walks', area('g') + walk_, [(sq(GAR), 'Gardens, ' + km('g')), KW]),
  'join': ('Streets we join', join_ + JP + jn, [KJ, KR]), 'main': ('Main street', main_ + ''.join(ring_(p, f2, 15) for p in (main1.coords[0], main1.coords[-1])) + along(main1, 1150, 'Main street', 58), [KM, KR]),
  'cross': ('Cross streets', cross_ + ''.join(ring_(p[:2], f2, 13) for l in CR for p in ((l.coords[0], l.coords[-1]) if l is not CR[2] else (l.coords[-1],))), [KC, KR]), 'train': ('New train', train_ + stp(), [KT, (ln(STR, 24) + ln('#fff', 9, 'stroke-dasharray="1 19" stroke-linecap="round"'), 'New train on the main street'), KS]),
  'work': ('Offices and labs', area('o', 'l'), [(sz(WK1), 'Offices, shops below, ' + km('o')), (sq(WK2), 'Labs, ' + km('l'))]), 'home': ('Homes', area('hn', 'he'), [(sz(HOU), 'Homes, shops below, ' + km('hn')), (sq(HOU), 'Homes, ' + km('he'))]),
  'uni': ('University and student homes', area('u', 's'), [(sq(UNI), 'University, ' + km('u')), (sz(STU), 'Student homes, cafés below, ' + km('s'))]), 'old': ('Old base', area('b') + hang_, [(sq(PUB), 'Old base, public, ' + km('b')), (sq('#7A5A1E'), 'Old buildings that stay')])}
# ---- the 13 dead ends of today: what this plan does with each (a street of ours, a green walk, or nothing, by the distance to the end)
near = lambda p, ls: min(l.distance(p) for l in ls); OP = {}
for i, p, *_ in ROW: a, b = near(p, [main1] + CR), near(p, WKS); OP[i] = 'car' if a < 60 and a <= b + 30 else 'walk' if b < 70 else ''; print('dead end', i, round(p.x), round(p.y), 'to our streets %.0f m, to our walks %.0f m' % (a, b), OP[i] or 'closed')
dd = []
for i, p, *_ in ROW:
    (x, y), c = f2(p.x, p.y), {'car': CAR, 'walk': WALK, '': '#7D7974'}[OP[i]]; dx, dy = OFF[i]; u, v = (f2(P[6].x, 0)[0] + 150, f2(0, P[5].y)[1] - 70 + (i - 6) * 66) if i in range(6, 12) else (x + dx * 1.15, y + dy * 1.15)
    dd.append('<path d="M%.1f %.1fL%.1f %.1f" stroke="%s" stroke-width="4"/><circle cx="%.1f" cy="%.1f" r="10" fill="#fff" stroke="%s" stroke-width="6"/>' % (x, y, u, v, c, x, y, c) + badge(u, v, i, c, 29))
LY['dead'] = ('Dead ends', ''.join(dd), [(dot(CAR), 'Opens to a street of ours'), (dot(WALK), 'Opens to a green walk'), (dot('#7D7974'), 'Not joined in this plan')])
PALE_ = ['park', 'f', 'g', 'work', 'home', 'uni', 'old', 'river', 'cross', 'main', 'train', 'metro']; raw = {n: bare(LY[n][1]) for n in PALE_}; raw['main'] = main_; raw['cross'] = cross_; raw['g'] = area('g'); raw['base'] = edge()
nometro = lambda s: re.sub('<g id="(Metro|Stations)">.*?</g>', '', s, flags=re.S); ground = nometro(clean); assert len(ground) < len(clean)                    # the present state, pale; the metro comes back in its new colours
def under(n): return '<g opacity="%s">%s</g>' % (FADE, ''.join(raw[k] for k in PALE_ if k != n) + raw['base'])
NAMES = at(442560, 4109560, 'Fields', INK, 48, 'middle') + w_(442185, 4110415, 'Homes', -12.8, 34) + w_(443921, 4109480, 'Homes', -81, 28) + w_(443825, 4108650, 'Student homes', -81, 24) + w_(443640, 4109318, 'Offices', 78, 30) + w_(443333, 4110314, 'Labs', -12.8, 30) + w_(443934, 4110243, 'Old base', 0, 30) + w_(443274, 4109208, 'University', 77, 26)
SEQ_ = ['buildings', 'today', 'metro', 'base', 'train', 'river', 'park', 'f', 'g', 'dead', 'join', 'main', 'cross', 'work', 'home', 'uni', 'old']; PP = []
for n in SEQ_:
    t, s, it = LY[n]; PP.append((t, ground + ('' if n in ('today', 'buildings') else TOWN) + under(n) + (edge(5) if n not in ('today', 'buildings', 'metro', 'base') else '') + '<g>%s</g>' % s + (TOWN2 if n in ('today', 'buildings') else '') + key(t, it)))
everything = park_ + area('f', 'g', 'l', 'o', 'u', 'he', 'hn', 's', 'b') + riv_ + edge(5) + metro_ + cross_ + walk_ + main_ + train_ + stp() + NAMES
PP.append(('All together', ground + TOWN + everything + key('All together', KA() + [RK, KM, KC, KW, KT] + MK)))
for n, (t, b) in enumerate(PP, 1): open(os.path.join(OUT, 'P%02d.html' % n), 'w').write(page(b))
json.dump([t for t, _ in PP], open(os.path.join(OUT, 'pages.json'), 'w')); print('=== programme pages', len(PP), W, H)
