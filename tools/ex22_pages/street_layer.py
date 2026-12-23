"""Exercise 2.2: the street layer: the streets of today, the ones that go on into the opened part, and the new ones (owner, 23 Dec 2026).
usage: CEIL=<ceil.npz> street_layer.py <step6.html> <out dir>; writes street_layer.html (+ .svg, one group per layer) and street_ends.html"""
import os, sys
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'work_strip.py')).read())
CX, CY, K2 = 442560, 4109370, .66; HOLD = '#E08A1E'; fr = box(CX - W / 2 / K2, CY - H / 2 / K2, CX + W / 2 / K2, CY + H / 2 / K2); f2 = lambda a, b: (W / 2 + (a - CX) * K2, H / 2 - (b - CY) * K2)
AL, AB = {}, []
for kind in ('streets', 'buildings'):
    for fn in glob.glob('data/vec/%s/*_*.json' % kind):
        x, y = (int(v) * 1000 for v in os.path.basename(fn)[:-5].split('_')[:2])
        if box(x, y, x + 1000, y + 1000).intersects(fr):
            for q in json.load(open(fn))['features']:
                gm = tr(q['geometry'])
                if gm.intersects(fr): AL.update({json.dumps(q['geometry']): (q['properties'], gm)}) if kind == 'streets' else AB.append(gm)
MAIN = ('motorway', 'trunk', 'primary', 'secondary', 'motorway_link', 'primary_link', 'secondary_link', 'trunk_link'); LOC = ('tertiary', 'residential', 'unclassified', 'living_street', 'tertiary_link')
hold = [gm for q, gm in AL.values() if q.get('nm') in ('Camino Chirivi', 'Calle Dalias', 'Calle Toril', 'Circunvalación Las Gabias - Alhendín') and gm.length > 5]
Mx = lambda gs, fn: ''.join(D_(z, fn) for gm in gs for z in getattr(gm, 'geoms', [gm]) if z.geom_type == 'LineString')
P_ = lambda gs, fn, c, w, x='': '<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linejoin="round" stroke-linecap="round" %s/>' % (Mx(gs, fn), c, w, x)
Gp = lambda n, *q: '<g id="%s">%s</g>' % (n, ''.join(q)); by = lambda *k: [gm for q, gm in AL.values() if q['hw'] in k]
ring_ = lambda p, fn, r=17: '<circle cx="%.1f" cy="%.1f" r="%s" fill="#fff" stroke="%s" stroke-width="7"/>' % (*fn(*p), r, INK)
JOIN = [((c0[0], c0[1]), 'Camino Chirivi', (-30, -46), 'end'), ((d0[0], d0[1]), 'Calle Dalias', (-30, -46), 'end'), (nroad.coords[0], 'Calle Toril', (-34, -58), 'end'), (end.coords[0], 'Circunvalación', (-40, 62), 'end')]
new_ = [AVE, R3, R2]; x13, x1, x4 = P[12], P[0], P[3]
lay = [Gp('Buildings_today', poly(unary_union([b.buffer(0) for b in AB]), f2, '#EDEBE7')), Gp('Opened_part', poly(FREE, f2, '#F4E4E0')), Gp('Base_that_stays', poly(NB, f2, '#ECE8E0')),
       Gp('River', P_(river, f2, '#3FA7D0', 11)), Gp('Streets_today_small', P_(by('service', 'track'), f2, '#D2CFCA', 2)), Gp('Streets_today_local', P_(by(*LOC), f2, '#A9A5A0', 5)), Gp('Streets_today_main', P_(by(*MAIN), f2, '#77736E', 11)),
       Gp('Base_boundary_today', '<path d="%sZ" fill="none" stroke="%s" stroke-width="4"/>' % (D_(base.exterior, f2), INK)), Gp('New_train', P_(TRAIN, f2, BLUE, 6, 'stroke-dasharray="1 15"'), *['<circle cx="%.1f" cy="%.1f" r="11" fill="#fff" stroke="%s" stroke-width="6"/>' % (*f2(p.x, p.y), BLUE) for p in map(Point, J['stops'])]),
       Gp('Walk_and_bike_today', P_(USE, f2, '#fff', 10), P_(USE, f2, WALK, 5)), Gp('Walk_and_bike_new', P_(NEW[1] + NEW[4], f2, '#fff', 15), P_(NEW[1] + NEW[4], f2, WALK, 8, 'stroke-dasharray="1 15"')),
       Gp('Streets_that_go_on', P_(hold, f2, '#fff', 22), P_(hold, f2, HOLD, 14)), Gp('New_streets', P_(CROSS, f2, '#fff', 15), P_(CROSS, f2, RED, 8), P_(new_, f2, '#fff', 25), P_(new_, f2, RED, 16)), Gp('Where_they_join', *[ring_(p, f2) for p, *_ in JOIN])]
def along(line, d, t, dy=-24):
    a, b = line.interpolate(d - 40), line.interpolate(d + 40); (x0, y0), (x1, y1) = f2(a.x, a.y), f2(b.x, b.y); an = math.degrees(math.atan2(y1 - y0, x1 - x0)); m = line.interpolate(d); x, y = f2(m.x, m.y)
    return '<text transform="translate(%.1f %.1f) rotate(%.1f)" y="%d" font-size="34" fill="%s" text-anchor="middle" font-weight="600" stroke="#fff" stroke-width="8" paint-order="stroke" stroke-linejoin="round">%s</text>' % (x, y, an, dy, RED, t)
nm_ = [text(f2(*p)[0] + dx, f2(*p)[1] + dy, t, 34, '#A85F08', an) for p, t, (dx, dy), an in JOIN] + [along(R2, 480, 'Street 2'), along(R3, 430, 'Street 3'), along(LineString(AVE.coords), 1450, 'New street', 48), text(*f2(441560, 4109350), 'Río Dílar', 32, '#2280A8', 'middle') if 0 else '']
nm_ += [text(*f2(442190, 4110990), 'CHURRIANA DE LA VEGA', 40, '#8A8784', 'middle'), text(*f2(441080, 4109960), 'LAS GABIAS', 40, '#8A8784', 'middle'), text(*f2(444330, 4110420), 'ARMILLA', 40, '#8A8784', 'middle'), text(*f2(443420, 4109560), 'AIR BASE', 34, INK, 'middle'), text(*f2(443215, 4109040), 'Train', 30, BLUE)]
lay.append(Gp('Names', *nm_)); LG = ((('#77736E', 11, ''), 'Main road today'), (('#A9A5A0', 5, ''), 'Street today'), ((HOLD, 14, ''), 'Street today that we join'), ((RED, 16, ''), 'New street'), ((WALK, 5, ''), 'Walk and bike today'), ((WALK, 8, 'stroke-dasharray="1 15" stroke-linecap="round"'), 'New walk and bike'), ((BLUE, 6, 'stroke-dasharray="1 15" stroke-linecap="round"'), 'New train'), ((INK, 4, ''), 'Base boundary today'))
lay.append(Gp('Key', '<rect x="60" y="%d" width="600" height="%d" fill="#fff"/>' % (H - 70 - 64 * 9, 64 * 9 + 10), *['<g transform="translate(100 %d)"><path d="M0 0h80" stroke="%s" stroke-width="%s" %s/>%s</g>' % (H - 60 - 64 * 9 + 50 + n * 64, *a, text(110, 12, t, 34, halo=0)) for n, (a, t) in enumerate(LG)], '<g transform="translate(100 %d)">%s%s</g>' % (H - 60 - 64 + 50, '<circle cx="40" r="17" fill="#fff" stroke="%s" stroke-width="7"/>' % INK, text(110, 12, 'Where old and new join', 34, halo=0))))
SV = '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" style="font-family:Plex,\'IBM Plex Sans\',sans-serif;display:block">%s<rect id="Paper" width="%d" height="%d" fill="#FCFCFB"/>%s</svg>'
page = lambda b: '<!doctype html><html><head><meta charset="utf-8"><style>%s*{margin:0}body{width:%dpx;height:%dpx;overflow:hidden}@page{size:%dpx %dpx;margin:0}</style></head><body>%s</body></html>' % (font, W, H, W, H, SV % (W, H, W, H, '', W, H, b))
open(os.path.join(OUT, 'street_layer.html'), 'w').write(page(''.join(lay))); open(os.path.join(OUT, 'street_layer.svg'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>' + SV % (W, H, W, H, '<style>%s</style>' % font, W, H, ''.join(lay)))
# ---- the four joints close up
o = []; CL = [((c0[0] + 25, c0[1] - 5), 'STREET 2', 'Camino Chirivi crosses the road and goes on', JOIN[0]), ((d0[0] + 25, d0[1] - 5), 'STREET 3', 'Calle Dalias crosses the road and goes on', JOIN[1]), ((nroad.x - 5, nroad.y - 5), 'NEW STREET, NORTH', 'Calle Toril crosses the road and goes on', JOIN[2]), ((end.x + 5, end.y + 45), 'NEW STREET, SOUTH', 'A bridge over the Dílar, into the road by the river', JOIN[3])]
WD = {'motorway': 18, 'primary': 12, 'secondary': 10, 'tertiary': 8, 'residential': 7, 'unclassified': 7, 'living_street': 6, 'service': 4, 'primary_link': 7, 'secondary_link': 7}; wm, pw, ph = 280, 1880, 900; R = pw / wm
for n, ((cx, cy), t1, t2, (jp, jn, *_)) in enumerate(CL):
    ox, oy = 80 + (n % 2) * 1960, 130 + (n // 2) * 1080; q = lambda a, b: (ox + pw / 2 + (a - cx) * R, oy + ph / 2 - (b - cy) * R); V = box(cx - wm / 2 - 10, cy - ph / R / 2 - 10, cx + wm / 2 + 10, cy + ph / R / 2 + 10); near = [(a, z) for a, z in AL.values() if z.intersects(V)]
    s = '<rect x="%d" y="%d" width="%d" height="%d" fill="#FCFCFB"/>' % (ox, oy, pw, ph) + poly(FREE, q, '#F4E4E0') + poly(RP, q, '#D3DBA8') + ''.join(poly(b.buffer(0), q, '#CFCBC5') for b in AB if b.intersects(V))
    for w_, c in ((2, '#CFCBC5'), (0, '#FFFFFF')): s += ''.join(P_([z], q, c if w_ or a['hw'] not in MAIN else '#E4E1DC', (WD.get(a['hw'], 2.2) + w_ * .8) * R) for a, z in sorted(near, key=lambda v: WD.get(v[0]['hw'], 2)))
    s += P_([z for z in hold if z.intersects(V)], q, HOLD, 7.5 * R) + P_([base.exterior], q, INK, 5) + P_([z for z in river if z.intersects(V)], q, '#3FA7D0', 5 * R) + P_(NEW[1], q, WALK, 9, 'stroke-dasharray="1 22"') + P_(USE, q, WALK, 9) + P_(TRAIN, q, BLUE, 9, 'stroke-dasharray="1 24"')
    s += ''.join(P_([z], q, '#fff', w_ + 14) + P_([z], q, RED, w_) for z, w_ in ((R2, 7.5 * R), (R3, 7.5 * R), (AVE, 9 * R)) if z.intersects(V)) + ring_(jp, q, 24)
    o.append('<clipPath id="j%d"><rect x="%d" y="%d" width="%d" height="%d"/></clipPath><g clip-path="url(#j%d)">%s</g>' % (n, ox, oy, pw, ph, n, s) + text(ox, oy - 28, t1, 40, RED, halo=0) + text(ox + 480, oy - 28, t2, 34, INK, halo=0) + text(q(*jp)[0] + 46, q(*jp)[1] - 44, jn, 34, '#A85F08') + '<path d="M%.1f %dh%.1f" stroke="%s" stroke-width="6"/>' % (ox + pw - 50 * R - 24, oy + ph - 26, 50 * R, INK) + text(ox + pw - 25 * R - 24, oy + ph - 42, '50 m', 28, INK, 'middle'))
open(os.path.join(OUT, 'street_ends.html'), 'w').write(page(''.join(o)))
print('=== streets: 2 %.0f m, 3 %.0f m, new %.0f m, to the stops %.0f m' % (R2.length, R3.length, AVE.length, sum(c.length for c in CROSS)), 'in buildings %.0f m' % sum(z.intersection(unary_union([b.buffer(0) for b in AB])).length for z in new_), 'Toril %.0f, Dalias %.0f, Chirivi %.0f m' % tuple(sum(g.length for q, g in AL.values() if q.get('nm') == n) for n in ('Calle Toril', 'Calle Dalias', 'Camino Chirivi')))
