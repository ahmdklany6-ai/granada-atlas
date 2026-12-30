"""Exercise 2.2: the layers of a plan read from a Rhino model (model_from_rhino.py), one map each, in the frame and style of one_by_one.py
(owner, 30 Dec 2026: "take this PDF and make the same, adjusted to the new alternative"). One layer in full colour on the pale map of today
with the base boundary; PLAN=1 puts the rest of the plan pale under it and adds a last page, all together. Colours and words of the plan's layers are those of the team's land-use map.
Geometry of the plan: the model. From the map: the three stops of the main street, the use of the old buildings (as in layers_stack_model.py).
From the owner's own train sketch of 23 Dec (train_route.json, the PDF this set follows): the light rail along the two edges and on to Alhendin,
with its stops; its middle line gives way to the main street. Areas: counted with the nearest use, as printed by layers_stack_model.py (AREAS).
usage: CEIL=.. FADE=.2 MODEL=model.json one_by_one_model.py <step6.html> <out dir> <step1.html, FADE=1 PALE=1> <step1.html, pale>; writes M01.html .. and pages.json"""
import os, sys
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'one_by_one.py')).read())
from shapely.affinity import translate; from shapely.ops import substring
U = unary_union; M = json.load(open(os.environ['MODEL'])); rg = lambda f: [(x + 443000, y + 4109700) for x, y in zip(f[::2], f[1::2])]
GR = {k: U([Polygon(rg(q[0]), [rg(z) for z in q[1:]]).buffer(0) for q in v]) for k, v in M['ground'].items()}; base1 = GR['Base']; near_ = base1.buffer(60)
AREAS = json.loads(os.environ['AREAS'])
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'layers_stack_model.py')).read(); i_ = src.index('OLD_USE = {'); exec(src[i_:src.index('ZON = (')])      # the use of each old building, read off the map
HOME, BRICK, BLUEM, ORAM, ORAP, YELS, PARKC, FIELDC, SQC_, CAN = '#F1D3CC', '#B65E58', '#A9C0D8', '#D98C5F', '#E7885B', '#EBC85D', '#B9C07D', '#EDEDD6', '#F6D9C4', '#6FA0C4'
HOMED, SMALL, CROSSC = '#CF8F85', '#B98A84', '#3A3432'; prt = lambda g: [z for z in getattr(g, 'geoms', [g]) if z.geom_type == 'Polygon']
def zebra(g, w=26, gap=60, ang=45):                                                                              # stripes in metres on the ground, all on one grid
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang)); x0, y0, x1, y1 = g.bounds; vs = [-x * s + y * c for x in (x0, x1) for y in (y0, y1)]; us = [x * c + y * s for x in (x0, x1) for y in (y0, y1)]; o = []
    for k in range(int(min(vs) // gap) - 1, int(max(vs) // gap) + 2): o += prt(Polygon([(u * c - v * s, u * s + v * c) for u, v in ((min(us), k * gap), (max(us), k * gap), (max(us), k * gap + w), (min(us), k * gap + w))]).intersection(g))
    return U([z for z in o if z.area > 40])
# ---- the buildings: outlines on the ground, by use
B = {}
for b in M['buildings']:
    k = b['k']; g = Polygon(rg(b['p'])).buffer(0)
    if b['n'].startswith('cafe'): continue
    if k == 'old': c = b['p']; n = len(c) // 2 - 1; mp = (sum(c[0:2 * n:2]) / n, sum(c[1:2 * n:2]) / n); d_, k = min((math.dist(mp, q), u) for u, v in OLD_USE.items() for q in v); assert d_ < 3; B.setdefault('old', []).append(g); k = 'o_' + k
    B.setdefault(k, []).append(g)
nold = len(B['old']); B = {k: U(v) for k, v in B.items()}; print('old buildings', nold, {k: round(v.area) for k, v in B.items()})
fp = lambda k, c, e=INK: poly(B[k], f2, c, e, 1.2) if k in B else ''
ld = lambda k, c, s=None, w=26, gap=60: poly(GR[k], f2, c) + (poly(zebra(GR[k], w, gap), f2, s) if s else ''); km = lambda *k: '%.2f km²' % (sum(AREAS[q] for q in k) / 1e6)
edge = lambda w=5: '<path d="%sZ" fill="none" stroke="%s" stroke-width="%s"/>' % (D_(base1.exterior, f2), INK, w)
# ---- the main street, its middle line and stops
def middle(g):
    x0, y0, x1, y1 = g.bounds; o = []
    for k in range(int((y1 - y0) // 20) + 1):
        y = y1 - 1 - 20 * k; c = g.intersection(LineString([(x0 - 9, y), (x1 + 9, y)])); c = [z for z in getattr(c, 'geoms', [c]) if z.geom_type == 'LineString']
        if c: o.append(max(c, key=lambda z: z.length).centroid.coords[0])
    return LineString(o)
ms = middle(GR['Main street'].buffer(1.5)); JX = Point(J['lines']['south'][0]); main1 = substring(ms, 0, ms.project(JX)); print('main street line %.0f m, end to the junction of the train %.0f m' % (main1.length, Point(main1.coords[-1]).distance(JX)))
STP = [main1.intersection(LineString([(443000, 4109700 + y), (444200, 4109700 + y)])) for y in (774, 81, -612)]; TRo = [LineString(J['lines'][k]) for k in ('west', 'east', 'south')]
OST = [Point(q) for q in J['stops']]; OST = [p for p in OST if min(l.distance(p) for l in TRo) < 12]; print('stops of the sketch on the lines that stay', len(OST), 'of', len(J['stops']))
DTR = 'stroke-dasharray="34 18" style="stroke-linecap:butt"'; stp = lambda ps, c, r=15: ''.join('<circle cx="%.1f" cy="%.1f" r="%d" fill="#fff" stroke="%s" stroke-width="7"/>' % (*f2(p.x, p.y), r, c) for p in ps)
rail_ = P_(TRo, f2, '#fff', 26) + P_(TRo, f2, BLUE, 14, DTR); mrail_ = P_([main1], f2, '#fff', 34) + P_([main1], f2, RED, 24) + P_([main1], f2, '#fff', 8, 'stroke-dasharray="1 19"')
smallw = lambda k, d=2.5: GR[k].buffer(d, join_style=2); small_ = poly(smallw('New streets'), f2, SMALL); oldst_ = poly(smallw('Old base, streets', 1), f2, '#C9C3BB'); cross_ = poly(GR['Cross streets'].buffer(6, join_style=2), f2, CROSSC)
main_ = P_([main1], f2, '#fff', 34) + P_([main1], f2, RED, 24)
# ---- walks: what follows a path of today is there already
usex = U(USE).buffer(16); GW = GR['Green walk']; gnew = U([z for z in prt(GW.difference(usex)) if z.area > 250]); lanes = GR['Lanes for people and bikes']; print('green walk %.0f m2, of it not beside a path of today %.0f' % (GW.area, gnew.area))
LANEC = '#A5C095'; walk_ = P_(USE, f2, '#fff', 14) + P_(USE, f2, '#7D9A62', 6) + poly(lanes.buffer(2), f2, LANEC) + poly(gnew.buffer(5), f2, WALK)
# ---- where the streets of the plan meet a street of today
named = lambda *n: [g for q, g in AL.values() if q.get('nm') in n and q['hw'] not in ('cycleway', 'footway', 'path', 'track')]
def street_(n, pt, r): g = U(named(n)).intersection(Point(pt).buffer(r)); return [z for z in getattr(g, 'geoms', [g]) if z.geom_type == 'LineString']
J_ = [((443588, 4110813), 'Calle Santa Lucía', 700, (30, -40), 'start'), ((441749, 4110415), 'Calle Paseo de la Alameda', 500, (-200, -40), 'end'), ((442031, 4110478), 'Calle Proyecto J', 500, (-190, -85), 'end'), ((442736, 4110636), 'Calle Párroco Miguel Morales', 500, (-190, -135), 'end'),
      ((443230, 4110748), 'Calle Almería', 500, (-110, -215), 'end'), ((444098, 4110007), 'Carretera de Sierra Nevada', 1840, (44, 30), 'start'), ((441655, 4109895), 'Circunvalación Las Gabias - Alhendín', 2200, (-46, 60), 'end'), ((443707.3, 4107989.4), 'Carretera Bailén-Motril', 1100, (44, 30), 'start')]
for p, n, r, *_ in J_: print('join', n, 'gap %.0f m' % U(named(n)).distance(Point(p)), 'shown %.0f m' % sum(z.length for z in street_(n, p, r)), 'nearest', sorted({(round(z.distance(Point(p))), q.get('nm') or '-', q['hw']) for q, z in AL.values() if z.distance(Point(p)) < 45})[:5] if U(named(n)).distance(Point(p)) > 25 else '')
HL = [z for p, n, r, *_ in J_ for z in street_(n, p, r)]; JP = ''.join(ring_(p, f2, 15) for p, *_ in J_); join_ = P_(HL, f2, '#fff', 24) + P_(HL, f2, HOLD, 15)
jn = ''.join('<path d="M%.1f %.1fL%.1f %.1f" stroke="#A85F08" stroke-width="3"/>' % (f2(*p)[0] - 14, f2(*p)[1] - 14, f2(*p)[0] + dx + 8, f2(*p)[1] + dy - 8) for p, n, r, (dx, dy), a in J_ if dx < -100) + ''.join(text(f2(*p)[0] + dx, f2(*p)[1] + dy, n.split(' Las Gabias')[0], 34, '#A85F08', a) for p, n, r, (dx, dy), a in J_)
# ---- the 13 dead ends of today, by their distance to a new street (60 m) or a new walk (70 m) of this plan
STs = U([GR['New streets'], GR['Cross streets'], GR['Main street'].intersection(near_)]); OP, dd = {}, []
for i, p, *_ in ROW:
    a, b = STs.distance(p), gnew.distance(p); OP[i] = 'car' if a < 60 and a <= b + 30 else 'walk' if b < 70 else 'today' if GW.distance(p) < 70 else ''; print('dead end', i, 'street %.0f m, new walk %.0f m' % (a, b), OP[i] or '-')
    (x, y), c = f2(p.x, p.y), {'car': CAR, 'walk': WALK, 'today': '#9DB383', '': '#7D7974'}[OP[i]]; dx, dy = OFF[i]; u, v = (f2(P[6].x, 0)[0] + 150, f2(0, P[5].y)[1] - 70 + (i - 6) * 66) if i in range(6, 12) else (x + dx * 1.15, y + dy * 1.15)
    dd.append('<path d="M%.1f %.1fL%.1f %.1f" stroke="%s" stroke-width="4"/><circle cx="%.1f" cy="%.1f" r="10" fill="#fff" stroke="%s" stroke-width="6"/>' % (x, y, u, v, c, x, y, c) + badge(u, v, i, c, 29))
# ---- the plan's ground
sqs = U([GR['Squares'], GR['Plazas']]); wat = GR['Water channels and pool']; pool = max(prt(wat), key=lambda p: p.area / p.length); canals = wat.difference(pool.buffer(1)); RP1 = GR['River park']; GAR = GR['Gardens and green walks']
homes_ = ld('Homes, land', HOME) + ld('Shops and homes, land', HOME, '#DDA29A') + fp('home', HOMED, '#8E5E55') + fp('shop', BRICK, '#5E2622'); hz = ld('Homes, land', HOME) + ld('Shops and homes, land', BRICK, '#F3D6CF')
off_ = ld('Offices, land', '#F3E3D8') + fp('office', ORAM, '#34495E') + poly(zebra(B['office'], 9, 20), f2, BLUEM); oz = ld('Offices, land', ORAM, BLUEM)
pub_ = ld('Public, land', '#FBE3D5') + ld('Old base, land', '#EDE8E1') + ld('Farming school, land', '#F8EBC4') + fp('public', ORAP, '#6B3A22') + fp('o_public', ORAP, '#6B3A22') + fp('school', YELS, '#7A5A12') + fp('o_school', YELS, '#7A5A12') + fp('o_work', BLUEM, '#34495E')
pz = ld('Public, land', ORAP) + ld('Farming school, land', YELS) + ld('Old base, land', '#EDE8E1') + fp('o_public', ORAP) + fp('o_school', YELS) + fp('o_work', BLUEM)
green_ = ld('Gardens and green walks', PARKC) + poly(sqs, f2, SQC_) + ld('Lawns', '#DDE5BC'); gz = ld('Gardens and green walks', PARKC) + poly(GR['Squares'], f2, SQC_)
fz = ld('Fields', FIELDC) + ld('Field lanes', '#CFC393') + ld('Test fields', '#D3CF7E'); wz = poly(canals.buffer(2), f2, CAN) + poly(pool, f2, '#8DB2D2', '#3F7396', 4)
park_ = poly(RP1, f2, '#B4C274', GREEN, 3) + poly(pk, f2, '#7F9138', GREEN, 3); riv_ = P_(river, f2, '#fff', 24) + P_(river, f2, '#3FA7D0', 14)
sz = lambda a, b: '<g><rect y="-18" width="80" height="36" fill="%s"/>%s<path d="M80 -20h34v40h-34zM-34 -20h34v40h-34z" fill="#FCFCFB"/></g>' % (a, ''.join('<path d="M%d 18L%d -18h14L%d 18z" fill="%s"/>' % (x, x + 36, x + 14, b) for x in (-34, 0, 34)))
RWY = 'Train on the main street'; KM, KC, KS = (ln(RED, 24), 'Main street, 2.7 km'), (ln(CROSSC, 11), 'Cross street'), (ln(SMALL, 7), 'Small street'); MK = LAY[2][2]
KR = (ln(RED, 24) + ln('#fff', 8, 'stroke-dasharray="1 19" stroke-linecap="round"'), RWY); KT = (ln(BLUE, 14, 'stroke-dasharray="34 12"'), 'Light rail along the edges'); RK = (sq('#B4C274'), 'New river park, %.2f km²' % (RP1.area / 1e6)); KJ = LAY[9][2]
w_ = lambda x, y, t, r=0, s=36, c=INK: '<g transform="rotate(%.1f %.1f %.1f)">%s</g>' % (r, *f2(x, y), text(f2(x, y)[0], f2(x, y)[1] + s * .34, t, s, c, 'middle'))
C_GR, C_LR, C_MS = '#1B3557', '#6F7F2A', '#E08A1E'; sn = lambda c=RED: ''.join(text(f2(p.x, p.y)[0] + 30, f2(p.x, p.y)[1] + 11, t, 30, c) for p, t in zip(STP, ('North stop', 'Centre stop', 'River stop')))
LY = {'buildings': LAY[0], 'today': LAY[1], 'metro': LAY[2],
  'base': ('The whole base opens', poly(base1, f2, '#EFCFC8') + ld('Old base, land', '#DAD4C8') + poly(B['old'], f2, '#6F6860') + edge(8) + at(442900, 4109700, '%.2f km²' % (base1.area / 1e6), RED, 56, 'middle'), [(sq('#EFCFC8', 'stroke="%s" stroke-width="5"' % INK), 'Air base that opens, %.2f km²' % (base1.area / 1e6)), (sq('#6F6860'), 'Old buildings that stay, %d' % nold)]),
  'train': ('Metro and new train', LAY[2][1].replace('#4A6B80', C_GR) + P_(TRo, f2, '#fff', 26) + P_(TRo, f2, C_LR, 14, DTR) + P_([main1], f2, '#fff', 34) + P_([main1], f2, C_MS, 24) + P_([main1], f2, '#fff', 8, 'stroke-dasharray="1 19"') + stp(OST, C_LR) + stp(STP, C_MS, 17) + sn('#A85F08') + text(f2(*J['lines']['east'][0])[0] + 34, f2(*J['lines']['east'][0])[1] + 30, 'Armilla', 32, INK),
            [(ln(C_GR, 10), 'Granada line today'), (ln(RED, 10), 'New line to Las Gabias'), (ln(C_LR, 14, 'stroke-dasharray="34 12"'), KT[1]), (ln(C_MS, 24) + ln('#fff', 8, 'stroke-dasharray="1 19" stroke-linecap="round"'), RWY), (dot('#fff', 'stroke="%s" stroke-width="7"' % INK), 'Stop')]),      # every line its own colour (owner, 30 Dec)
  'river': LAY[5], 'park': ('River park', park_ + at(441500, 4109060, 'RIVER PARK', GREEN, 38, 'end') + at(441000, 4110560, 'PARK TODAY', GREEN, 32, 'end'), [(sq('#7F9138'), 'Park today'), RK]),
  'walk': ('Walk and bike', walk_, [(ln('#7D9A62', 6), 'There today'), (ln(WALK, 13), 'New walk and bike, no cars'), (ln(LANEC, 9), 'Lane for people and bikes')]),
  'dead': ('Dead ends', ''.join(dd), [(dot(CAR), 'Opens to a new street'), (dot(WALK), 'Opens to a new walk'), (dot('#9DB383'), 'Beside a walk that is there today'), (dot('#7D7974'), 'Not joined in this plan')]),
  'join': ('Streets we join', join_ + JP + jn, KJ), 'streets': ('New streets', oldst_ + small_ + cross_ + main_ + along(main1, 1500, 'Main street', 58), [KM, KC, KS, (ln('#C9C3BB', 7), 'Street of the old base')]),
  'home': ('Homes and shops', homes_, [(sq(HOMED), 'Homes'), (sq(BRICK), 'Shops below, homes above'), (sq(HOME), 'Ground for homes, ' + km('Homes, land', 'Shops and homes, land'))]),
  'work': ('Offices and public services', off_, [(sz(ORAM, BLUEM), 'Offices and public services'), (sq('#F3E3D8'), 'Ground for offices, ' + km('Offices, land'))]),
  'pub': ('Public buildings and schools', pub_ + at(443560, 4110622, 'Theatre', INK, 30, 'end') + at(443560, 4110292, 'Market', INK, 30, 'end') + at(444240, 4110440, 'Old base', INK, 30) + at(444090, 4109400, 'Farming school', INK, 30), [(sq(ORAP), 'Market, theatre, sport, library'), (sq(YELS), 'Schools'), (sq(BLUEM), 'Offices, workshops')]),
  'green': ('Park, gardens and squares', green_ + at(442830, 4110175, 'Park', GREEN, 36, 'middle'), [(sq(PARKC), 'Park and gardens, ' + km('Gardens and green walks')), (sq('#DDE5BC'), 'Lawns between the buildings'), (sq(SQC_), 'Squares')]),
  'field': ('Fields and water', fz + wz + at(442900, 4109560, 'Fields', '#6B6E22', 44, 'middle') + text(f2(pool.bounds[2], 0)[0] + 120, f2(0, pool.centroid.y)[1] + 60, 'Water pool', 32, '#2280A8'), [(sq(FIELDC, 'stroke="#B9B78A" stroke-width="3"'), 'Fields, ' + km('Fields')), (sq('#D3CF7E'), 'Test fields of the farming school'), (ln(CAN, 8), 'Water canal'), (sq('#8DB2D2', 'stroke="#3F7396" stroke-width="4"'), 'Water pool, {:,.0f} m²'.format(round(pool.area, -2)))])}
raw = {'park': park_, 'field': fz + wz, 'green': gz, 'home': hz, 'work': oz, 'pub': pz, 'river': riv_, 'streets': small_ + cross_, 'walk': poly(gnew.buffer(4), f2, WALK), 'train': rail_ + mrail_, 'metro': bare(LAY[2][1])}
nometro = lambda s: re.sub('<g id="(Metro|Stations)">.*?</g>', '', s, flags=re.S); ground = nometro(clean); assert len(ground) < len(clean); OVER = {'walk': (), 'base': ('field', 'green', 'home', 'work', 'pub'), 'buildings': (), 'today': ()}
PLAN = os.environ.get('PLAN') == '1'                                              # the rest of the plan pale under every layer: off (owner, 30 Dec: only the layers); then the last page, all together, is left out too
under = lambda n: '' if not PLAN else '<g opacity="%s">%s%s</g>' % (FADE, ''.join(v for k, v in raw.items() if k != n and k not in OVER.get(n, ())), edge()); own = ('buildings', 'today')
PP = []
for n in LY: t, s, it = LY[n]; PP.append((t, ground + ('' if n in own else re.sub('<text[^>]*>CHURRIANA DE LA VEGA</text>', '', TOWN) if n == 'join' else TOWN) + under(n) + (edge(4) if n != 'base' and (not PLAN or n not in own + ('metro',)) else '') + '<g>%s</g>' % s + (TOWN2 if n in own else '') + key(t, it)))
if PLAN: al = park_ + fz + wz + gz + hz + oz + pz + P_(river, f2, '#3FA7D0', 9) + edge(4) + '<g opacity=".75">%s</g>' % raw['metro'] + small_ + cross_ + raw['walk'] + rail_ + mrail_ + stp(OST, BLUE, 12) + stp(STP, RED, 14) + w_(442150, 4110290, 'Homes', -3, 34) + w_(442950, 4110290, 'Homes', -3, 34) + at(442560, 4109640, 'Fields', '#6B6E22', 46, 'middle') + at(444250, 4110330, 'Old base', INK, 30) + at(444110, 4109400, 'Farming school', INK, 30) + at(441500, 4109060, 'RIVER PARK', GREEN, 36, 'end')
if PLAN: PP.append(('All together', ground + TOWN + al + key('All together', [(sq(HOME), 'Homes'), (sz(BRICK, '#F3D6CF'), 'Shops below, homes above'), (sz(ORAM, BLUEM), 'Offices and public services'), (sq(ORAP), 'Market, theatre, sport, library'), (sq(YELS), 'Schools'), (sq(PARKC), 'Park and gardens'), (sq(FIELDC, 'stroke="#B9B78A" stroke-width="3"'), 'Fields'), RK, KM, KC, KS, (ln(WALK, 8), 'New walk and bike'), KT] + MK)))
for n, (t, b) in enumerate(PP, 1): open(os.path.join(OUT, 'M%02d.html' % n), 'w').write(page(b))
json.dump([t for t, _ in PP], open(os.path.join(OUT, 'pages.json'), 'w')); print('=== plan pages', len(PP))
