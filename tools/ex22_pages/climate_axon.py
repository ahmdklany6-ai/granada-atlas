"""Alternative 1 with the sun, the wind and the compass (owner, 29 Dec 2026, after a climate diagram they sent: the look only, own drawing).
Sun: computed here for the base (37.135 N, 3.635 W). Wind: data/climate/era5_wind_2015_2024.json (ERA5, one cell of about 25 km, not a station).
Usage: FONT_DIR=.. climate_axon.py TOWN_JSON GEO_PKL OUT_HTML     same frame as concept_axon.py"""
import sys, os, json, math, datetime as dt, collections
here = os.path.dirname(os.path.abspath(__file__)); WEST, SOUTH = '#E08A45', '#F6DE94'
def WALL(a, b, p):
    dx, dy = b[0] - a[0], b[1] - a[1]                      # outline runs anticlockwise: outward normal (dy, -dx) -> compass bearing
    z = math.degrees(math.atan2(dy, -dx)) % 360; return WEST if 225 < z < 315 else SOUTH if 135 <= z <= 225 else None
exec(open(here + '/concept_axon.py').read().split('# ==== the drawing')[0])
def sun(day, h, lat=37.135, lon=-3.635):
    g = 2 * math.pi / 365 * (day - 1 + (h - 12) / 24); eq = 229.18 * (.000075 + .001868 * math.cos(g) - .032077 * math.sin(g) - .014615 * math.cos(2 * g) - .040849 * math.sin(2 * g)); d = .006918 - .399912 * math.cos(g) + .070257 * math.sin(g) - .006758 * math.cos(2 * g) + .000907 * math.sin(2 * g) - .002697 * math.cos(3 * g) + .00148 * math.sin(3 * g)
    ha, la = math.radians((h * 60 + eq + 4 * lon) / 4 - 180), math.radians(lat); return math.degrees(math.asin(math.sin(la) * math.sin(d) + math.cos(la) * math.cos(d) * math.cos(ha))), (math.degrees(math.atan2(math.sin(ha), math.cos(ha) * math.sin(la) - math.tan(d) * math.cos(la))) + 180) % 360
w = json.load(open(here + '/../../data/climate/era5_wind_2015_2024.json')); t0 = dt.datetime(2015, 1, 1); day, night = collections.Counter(), collections.Counter()
for i, (v, a) in enumerate(zip(w['s'], w['d'])):
    t = t0 + dt.timedelta(hours=i)
    if v is None or a is None or t.month not in (6, 7, 8): continue
    if 10 <= t.hour < 18: day[int((a + 22.5) // 45) % 8] += 1                   # 12:00 to 20:00 by the clock
    if t.hour >= 22 or t.hour < 6: night[int((a + 22.5) // 45) % 8] += 1        # 0:00 to 8:00
WD, WN = round(100 * (day[6] + day[7]) / sum(day.values())), round(100 * (night[3] + night[4]) / sum(night.values())); print('summer day W+NW %', WD, 'summer night SE+S %', WN)
C, R = (-250, -230), 1850; at = lambda az, el=0, k=1.0: S(C[0] + R * k * math.cos(math.radians(el)) * math.sin(math.radians(az)), C[1] + R * k * math.cos(math.radians(el)) * math.cos(math.radians(az)), R * k * math.sin(math.radians(el))); SUN = '#E9962B'
line = lambda ps, c, w, x='': '<path d="M%s" fill="none" stroke="%s" stroke-width="%s" %s/>' % ('L'.join('%.1f %.1f' % p for p in ps), c, w, x); halo = 'style="paint-order:stroke;stroke:%s;stroke-width:10px;stroke-linejoin:round"' % BG
HT = lambda x, y, s, z, c=INK, w=600, an='middle': T(x, y, s, z, c, w, an).replace('<text', '<text ' + halo)
# ---- compass on the ground
o.append(line([at(a) for a in range(0, 361, 2)], INK, 4)); o.append(line([at(a, 0, 1.03) for a in range(0, 361, 2)], '#D9A35C', 7)); o.append(line([at(0), at(180)], INK, 2.5, 'opacity=".55"')); o.append(line([at(90), at(270)], INK, 2.5, 'opacity=".55"'))
for a in range(0, 360, 30):
    o.append(line([at(a, 0, .98), at(a, 0, 1.05)], INK, 4)); X, Y = at(a, 0, 1.115 if a % 90 else 1.10); o.append('' if a in (60, 120, 240, 300) else HT(X, Y + 12, '%d°' % a, 40, '#6F625B') if a % 90 else HT(X, Y + 30, 'NESW'[a // 90], 100, INK))
# ---- the sun on the longest and the shortest day
LATE = []
for n, d, tz in (('June 21', 172, 2), ('Dec 21', 355, 1)):
    q = [(m, *sun(d, m / 60)) for m in range(180, 1320, 2)]; q = [p for p in q if p[1] > -.5]; top = max(q, key=lambda p: p[1]); o.append(line([at(p[2], max(0, p[1])) for p in q], BG, 13, 'opacity=".7"') + line([at(p[2], max(0, p[1])) for p in q], SUN, 7.5, 'stroke-dasharray="26 18"'))
    up = [p for p in [(m, *sun(d, m / 60)) for m in range(180, 1320)] if p[1] > -.833]; clock = lambda m: '%d:%02d' % divmod(m + tz * 60, 60)
    for (m, e, a), k, an, dx in ((up[0], 'sunrise', 'start', 34), (up[-1], 'sunset', 'end', -34)): X, Y = at(a); o.append('<circle cx="%.1f" cy="%.1f" r="19" fill="%s"/>' % (X, Y, SUN) + HT(X + dx, Y - 6, n + ',', 42, INK, 600, an) + HT(X + dx, Y + 40, '%s %s' % (k, clock(m)), 42, INK, 600, an))
    X, Y = at(top[2], top[1]); rr = 46; LATE.append(''.join(line([(X + math.cos(i * math.pi / 6) * rr * 1.3, Y + math.sin(i * math.pi / 6) * rr * 1.3), (X + math.cos(i * math.pi / 6) * rr * 1.75, Y + math.sin(i * math.pi / 6) * rr * 1.75)], SUN, 9, 'stroke-linecap="round"') for i in range(12)) + '<circle cx="%.1f" cy="%.1f" r="%d" fill="%s"/>' % (X, Y, rr, SUN) + ('<rect x="%.1f" y="%.1f" width="312" height="112" rx="10" fill="%s" opacity=".93"/>' % (X - 418, Y - 62 - (60 if d < 200 else 0), BG)) + ''.join(T(X - 262, Y + v - (60 if d < 200 else 0), t_, 43, INK, 600) for v, t_ in ((-14, n + ', %s' % clock(top[0])), (36, '%d° high' % round(top[1]))))); print(n, clock(up[0][0]), clock(up[-1][0]), clock(top[0]), round(top[1], 1))
# ---- wind: flat arrows that blow into the site
def wind(az, off, k0, k1, w_, c):
    f = math.radians(az); ux, uy = math.sin(f), math.cos(f); p = lambda k: (C[0] + R * k * ux + off * -uy, C[1] + R * k * uy + off * ux); l = LineString([p(k0), p(k1)]); return arrow(l, w_, c, 2.3, False, 'opacity=".88"')
AIR, AIR2 = '#2F8F8B', '#8A93B8'
o += [wind(290, y, 1.0, b, 78, AIR) for y, b in ((310, .62), (590, .50))] + [wind(157, y, 1.0, b, 50, AIR2) for y, b in ((-330, .70), (-650, .74))]
o += [HT(680, 2345, 'Summer afternoon wind', 54, AIR, 600, 'start'), HT(680, 2404, '%d%% from west and north-west' % WD, 43, AIR, 600, 'start'), HT(2580, 2690, 'Summer night wind', 50, '#5E6896', 600, 'end'), HT(2580, 2746, '%d%% from south-east and south' % WN, 41, '#5E6896', 600, 'end')]
# ---- stops, names
o += [ic('train', *p) for p in D['stops']] + [ic('drop', -375, 675, 100), GT(452, -1035, -69, 'Main street', 62, RED, 700)] + LATE
o = ['<rect width="%d" height="%d" fill="%s"/><g transform="translate(352 150) scale(.835)">' % (W, H, BG)] + o[1:] + ['</g>']
# ---- four round pictures
M1, M2, PALE = '#992B2A', '#D98C84', '#F7E0DA'
def ring(cx, cy, r_, s, body, id_): return '<clipPath id="k%s"><circle cx="%d" cy="%d" r="%d"/></clipPath><circle cx="%d" cy="%d" r="%d" fill="%s"/><g clip-path="url(#k%s)">%s</g><circle cx="%d" cy="%d" r="%d" fill="none" stroke="%s" stroke-width="9"/><path id="t%s" d="M%d %da%d %d 0 0 1 %d 0" fill="none"/><text font-size="47" font-weight="600" fill="%s" text-anchor="middle" %s><textPath href="#t%s" startOffset="50%%">%s</textPath></text>' % (id_, cx, cy, r_, cx, cy, r_, PALE, id_, body, cx, cy, r_, M1, id_, cx - r_ - 22, cy, r_ + 22, r_ + 22, 2 * r_ + 44, M1, halo, id_, s)
gnd = lambda cx, cy, r_, h, c=M2: '<rect x="%d" y="%d" width="%d" height="%d" fill="%s"/>' % (cx - r_, cy + h, 2 * r_, r_, c)
two = lambda s, c=M1: dark(s, c); r0 = 235
cx, cy = 310, 400; o.append(ring(cx, cy, r0, 'Train and bikes', gnd(cx, cy, r0, 118) + two(FP.tram(cx - 215, cy + 60, 1.45, length=250), M2) + ''.join('<rect x="%d" y="%d" width="%d" height="31" rx="4" fill="%s"/>' % (cx - 197 + i * 66, cy - 30, 50, PALE) for i in range(5)) + two(FP.cyclist(cx - 40, cy + 150, 1.9)) + two(FP.person(cx + 95, cy + 148, 1.75, True, 'walk')), 'a'))
cx, cy = 3895, 400; sh = ''.join('<path d="M%d %dh58l-6 34h-58z" fill="%s"/>' % (cx - 235 + i * 58, cy - 62, M1 if i % 2 == 0 else '#fff') for i in range(9)); o.append(ring(cx, cy, r0, 'Shops in the shade', '<rect x="%d" y="%d" width="480" height="380" fill="#EFC9C1"/>' % (cx - 240, cy - 230) + ''.join('<rect x="%d" y="%d" width="46" height="62" fill="%s"/>' % (cx - 195 + i * 86, cy - 165, PALE) for i in range(5)) + ''.join('<rect x="%d" y="%d" width="118" height="150" fill="%s"/>' % (cx - 215 + i * 150, cy - 26, PALE) for i in range(3)) + sh + gnd(cx, cy, r0, 124) + two(FP.person(cx - 120, cy + 150, 1.75, pose='walk', bag=INK)) + two(FP.person(cx - 5, cy + 150, 1.75, pose='stand', dress=True, hs='bun')) + two(FP.person(cx + 65, cy + 150, 1.75, True, 'stand', cup=True)) + two(FP.tree(cx + 165, cy + 150, 2.6)), 'b'))
cx, cy = 310, 2650; o.append(ring(cx, cy, r0, 'Water for the fields', gnd(cx, cy, r0, 60, '#E9B9AE') + '<path d="M%d %dL%d %dL%d %dL%d %dZ" fill="#fff"/>' % (cx + 10, cy + 60, cx + 40, cy + 60, cx + 190, cy + 240, cx + 20, cy + 240) + ''.join(plant(cx + x, cy + y, k, M1) for x, y, k in ((-190, 92, .6), (-130, 92, .6), (-70, 92, .6), (-170, 150, .9), (-80, 150, .9), (130, 100, .6), (190, 100, .6), (-120, 215, 1.1), (185, 170, .9))) + two(FP.tree(cx + 120, cy + 62, 1.9), M2) + two(FP.tree(cx + 185, cy + 62, 1.6), M2) + bend(cx - 55, cy + 160, 1.7, False, M1), 'c'))
cx, cy = 3895, 2650; o.append(ring(cx, cy, r0, 'Green close to work', gnd(cx, cy, r0, 110) + ''.join(two(FP.tree(cx + x, cy + 118, k, kd), M2) for x, k, kd in ((-180, 2.7, 'round'), (-95, 2.4, 'tall'), (60, 3.0, 'round'), (170, 2.6, 'tall'))) + two(FP.bench(cx - 40, cy + 150, 1.75)) + two(FP.person(cx - 62, cy + 150, 1.75, True, 'sit')) + two(FP.person(cx - 8, cy + 150, 1.75, False, 'sit', hs='bun')) + two(FP.person(cx + 130, cy + 155, 1.75, True, 'run')), 'd'))
# ---- key
x, y = 1210, 2895
for c, t_, n in ((WEST, 'West walls: afternoon sun, need shade', 0), (SOUTH, 'South walls: winter sun', 960)): o.append('<rect x="%d" y="%d" width="46" height="34" fill="%s" stroke="#A88E7E" stroke-width="2"/>' % (x + n, y - 28, c) + T(x + n + 62, y, t_, 42, INK, 600, 'start'))
open(sys.argv[3], 'w').write('<!doctype html><meta charset="utf-8"><style>%s@page{size:841mm 594mm;margin:0}body{margin:0}svg{display:block;width:841mm;height:594mm;font-family:Plex}</style><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d">%s</svg>' % (ff, W, H, ''.join(o)))
