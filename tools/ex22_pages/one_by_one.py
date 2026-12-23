"""Exercise 2.2: every layer on its own map in full colour, all the others at low opacity, one frame (owner, 23 Dec 2026).
usage: CEIL=<ceil.npz> one_by_one.py <step6.html> <out dir>; writes L01.html .. L13.html (the last one: all together) and all_layers.svg, one group per layer"""
import os, sys
_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'street_layer.py')).read(); _a = 'CX, CY, K2 = 442560, 4109370, .66'; assert _a in _s
exec(_s.replace(_a, 'CX, CY, K2 = 443330, 4109330, .44'))                     # wider frame: the whole new train and the metro
FADE = float(os.environ.get('FADE', .2)); TF = 'transform="translate(%.3f %.3f) scale(%.5f)"' % (W / 2 + (X0 - CX) * K2, H / 2 - (Y1 - CY) * K2, K2 / K)
def old(n): i = h.index('<g id="%s"' % n); return h[h.index('>', i) + 1:h.index('</g>', i)]                     # a group of the base map, moved to this frame
H40 = re.sub('fill="#[0-9A-F]+"', 'fill="#B98A84"', old('Houses_2040')); assert H40.count('Z') > 50; bub = unary_union([b.buffer(0) for b in AB])
pk = [tr(q['geometry']) for fn in glob.glob('data/vec/parks/*_*.json') for q in json.load(open(fn))['features'] if q['properties'].get('id') == 'w607766083'][0]
stops_ = lambda r=15: ''.join('<circle cx="%.1f" cy="%.1f" r="%d" fill="#fff" stroke="%s" stroke-width="7"/>' % (*f2(p.x, p.y), r, BLUE) for p in map(Point, J['stops']))
at = lambda x, y, t, c, s=34, a='start': text(*f2(x, y), t, s, c, a); JN = [(p, t, d_, a) for p, t, d_, a in JOIN]
dead = []
for i, p, *_ in ROW:
    (x, y), c = f2(p.x, p.y), CAR if i in CARS else WALK; dx, dy = OFF[i]
    if i in range(6, 12): u, v = f2(P[6].x, 0)[0] + 150, f2(0, P[5].y)[1] - 70 + (i - 6) * 66
    else: u, v = x + dx * 1.15, y + dy * 1.15
    cc = c if i in NOW + LATER else '#7D7974'; dead.append('<path d="M%.1f %.1fL%.1f %.1f" stroke="%s" stroke-width="4"/>' % (x, y, u, v, cc))
    dead.append('<circle cx="%.1f" cy="%.1f" r="10" fill="#fff" stroke="%s" stroke-width="6"/>' % (x, y, cc) + (badge(u, v, i, cc, 29) if i not in LATER else '<circle cx="%.1f" cy="%.1f" r="27" fill="#fff" stroke="%s" stroke-width="5" stroke-dasharray="9 6"/><text x="%.1f" y="%.1f" font-size="32" fill="%s" text-anchor="middle" font-weight="600">%d</text>' % (u, v, c, u, v + 11, c, i)))
ln = lambda c, w, x='': '<path d="M0 0h80" stroke="%s" stroke-width="%s" %s/>' % (c, w, x); sq = lambda c, x='': '<rect y="-18" width="80" height="36" fill="%s" %s/>' % (c, x); dot = lambda c, x='': '<circle cx="40" r="19" fill="%s" %s/>' % (c, x)
DS = 'stroke-dasharray="1 15" stroke-linecap="round"'; DB = 'stroke-dasharray="26 13"'
LAY = [('Buildings', poly(bub, f2, '#8F8A84') + '<g %s>%s</g>' % (TF, H40), [(sq('#8F8A84'), 'Buildings today'), (sq('#B98A84'), 'Houses of the 2040 projection')]),
    ('Streets today', P_(by('service', 'track'), f2, '#B9B5AF', 2) + P_(by(*LOC), f2, '#7F7B76', 4) + P_(by(*MAIN), f2, '#3F3C39', 9), [(ln('#3F3C39', 9), 'Main road'), (ln('#7F7B76', 4), 'Street'), (ln('#B9B5AF', 2), 'Service road')]),
    ('Metro', '<g %s>%s%s</g>' % (TF, old('Metro'), old('Stations')), [(ln('#4A6B80', 10), 'Granada line'), (ln(RED, 10), 'New line to Las Gabias')]),
    ('Base divided', poly(FREE, f2, '#EFCFC8', RED, 5) + poly(NB, f2, '#DAD4C8') + '<path d="%sZ" fill="none" stroke="%s" stroke-width="8" %s/>' % (D_(NB.exterior, f2), INK, DB) + at(443790, 4109640, 'AIR BASE', INK, 38, 'middle') + at(442230, 4109930, 'OPENED PART', RED, 38, 'middle'), [(sq('#DAD4C8', 'stroke="%s" stroke-width="5" stroke-dasharray="16 8"' % INK), 'Air base that stays, %.2f km²' % (NB.area / 1e6)), (sq('#EFCFC8', 'stroke="%s" stroke-width="5"' % RED), 'Opened part, %.2f km²' % (FREE.area / 1e6))]),
    ('New train', P_(TRAIN, f2, '#fff', 26) + P_(TRAIN, f2, BLUE, 14, 'stroke-dasharray="34 18" style="stroke-linecap:butt"') + stops_(), [(ln(BLUE, 14, 'stroke-dasharray="34 12"'), 'New train'), (dot('#fff', 'stroke="%s" stroke-width="7"' % BLUE), 'Stop')]),
    ('River', P_(river, f2, '#fff', 26) + P_(river, f2, '#3FA7D0', 16) + at(441500, 4109060, 'RÍO DÍLAR', '#2280A8', 38, 'end'), [(ln('#3FA7D0', 16), 'Río Dílar')]),
    ('River park', poly(RP, f2, '#B4C274', GREEN, 4) + poly(pk, f2, '#7F9138', GREEN, 4) + at(441500, 4109060, 'RIVER PARK', GREEN, 38, 'end') + at(441000, 4110560, 'PARK TODAY', GREEN, 32, 'end'), [(sq('#7F9138'), 'Park today'), (sq('#B4C274'), 'New river park, %.2f km²' % (RP.area / 1e6))]),
    ('Walk and bike', P_(USE, f2, '#fff', 16) + P_(USE, f2, WALK, 9) + P_(NEW[1] + NEW[4], f2, '#fff', 20) + P_(NEW[1] + NEW[4], f2, WALK, 11, DS.split(' stroke-linecap')[0]), [(ln(WALK, 9), 'There today'), (ln(WALK, 11, DS), 'New walk and bike')]),
    ('Dead ends', ''.join(dead), [(dot(CAR), 'Opens now, cars'), (dot(WALK), 'Opens now, walk and bike'), (dot('#fff', 'stroke="%s" stroke-width="5" stroke-dasharray="9 6"' % INK), 'Opens with the whole base'), (dot('#7D7974'), 'Stays closed')]),
    ('Streets we join', P_(hold, f2, '#fff', 24) + P_(hold, f2, HOLD, 15) + ''.join(ring_(p, f2) for p, *_ in JN) + ''.join(text(f2(*p)[0] + dx, f2(*p)[1] + dy, t, 34, '#A85F08', a) for p, t, (dx, dy), a in JN), [(ln(HOLD, 15), 'Street today that we join'), (dot('#fff', 'stroke="%s" stroke-width="7"' % INK), 'Where old and new join')]),
    ('New streets', P_(CROSS, f2, '#fff', 16) + P_(CROSS, f2, RED, 8) + P_(new_, f2, '#fff', 26) + P_(new_, f2, RED, 16) + along(R2, 480, 'Street 2') + along(R3, 430, 'Street 3') + along(AVE, 1450, 'New street', 52), [(ln(RED, 16), 'New street'), (ln(RED, 8), 'Link to a train stop')]),
    ('Offices and shops', ''.join(poly(q, f2, '#DDE2C4') + poly(r, f2, VIO if fl > 2 else VIOL) for q, r, ch, fl in BLK), [(sq(VIO), 'Offices, shops on the ground floor'), (sq(VIOL), 'Shops and workshops, 1 to 2 floors')])]
TOWN = ''.join(text(*f2(x, y), t, 36, '#A19E9A', 'middle') for x, y, t in ((442190, 4110960, 'CHURRIANA DE LA VEGA'), (444560, 4110560, 'ARMILLA'), (439740, 4109700, 'LAS GABIAS'), (442330, 4106990, 'ALHENDÍN'), (445900, 4108324, 'OGÍJARES')))
def key(t, it): n = len(it); y0 = H - 90 - 66 * (n - 1); return '<rect x="50" y="%d" width="800" height="%d" fill="#FCFCFB"/>' % (y0 - 190, 66 * n + 230) + text(100, y0 - 85, t, 74, INK, halo=0) + ''.join('<g transform="translate(100 %d)">%s%s</g>' % (y0 + 66 * j, a, text(110, 12, b, 36, halo=0)) for j, (a, b) in enumerate(it))
OR = [3, 0, 1, 6, 5, 2, 7, 11, 9, 10, 4, 8]; bare = lambda s: re.sub('<text.*?</text>', '', s, flags=re.S); TOWN2 = TOWN.replace('#A19E9A', INK); ord_ = lambda on: [i for i in OR if i != on]                          # bottom to top
for n, (t, s, it) in enumerate(LAY): open(os.path.join(OUT, 'L%02d.html' % (n + 1)), 'w').write(page('<g opacity="%s">%s</g>%s<g>%s</g>%s' % (FADE, ''.join(bare(LAY[i][1]) for i in ord_(n) if i != 8), '' if n < 2 else TOWN, s + (TOWN2 if n < 2 else ''), key(t, it))))
soft = {0: .35, 1: .4, 2: .55, 3: .6}; al = ''.join('<g opacity="%s">%s</g>' % (soft.get(i, 1), LAY[i][1] if i in (2, 9, 10) else bare(LAY[i][1])) for i in OR if i != 8) + at(443790, 4109640, 'AIR BASE', INK, 36, 'middle') + at(441500, 4109060, 'RIVER PARK', GREEN, 36, 'end')
pick = [LAY[10][2][0], LAY[9][2][0], LAY[7][2][1], LAY[4][2][0], LAY[2][2][0], LAY[2][2][1], LAY[11][2][0], LAY[11][2][1], LAY[6][2][1]]
open(os.path.join(OUT, 'L13.html'), 'w').write(page(al + TOWN + key('All together', pick)))
open(os.path.join(OUT, 'all_layers.svg'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>' + SV % (W, H, W, H, '<style>%s</style>' % font, W, H, ''.join('<g id="%s">%s</g>' % (LAY[i][0].replace(' ', '_'), LAY[i][1]) for i in OR) + '<g id="Town_names">%s</g>' % TOWN))
print('=== layers', len(LAY))
