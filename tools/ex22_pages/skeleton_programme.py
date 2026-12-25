"""Unit 03: the draft skeleton as a map of areas only, no buildings, zoomed out over the five towns, with the skeleton as bold arrows (owner, 26 Dec 2026).
A1 landscape 1:10,000. Around the base: the towns' plans in force (Diputación de Granada, idegranada.dipgra.es, URBANISMO: ESTRUCTURA_GENERAL 3, CLASIFICACION_DEL_SUELO 5-7,
SUELO_INDUSTRIAL 9, EPSG:25830). Inside: the areas of skeleton_berlin.py, its blocks merged by use.
usage: CEIL=<ceil.npz> DIP=<dir with est ind l5 l6 l7 .geojson> skeleton_programme.py <step6.html> <out dir>; writes skeleton_programme.html (one <g> per layer) and layers.json
then:  skeleton_programme.py --psd <out dir>   puts layers/*.png into a layered PSD with folders and a flat JPG"""
import os, sys
if sys.argv[1] == '--psd':
    import json
    from PIL import Image
    from psd_tools import PSDImage
    from psd_tools.api.layers import PixelLayer, Group
    from psd_tools.constants import Compression
    Image.MAX_IMAGE_PIXELS = None; D = sys.argv[2]; L = json.load(open(D + '/layers.json')); W, H = Image.open('%s/layers/%s.png' % (D, L[0]['id'])).size
    psd = PSDImage.new('RGB', (W, H), color=(255, 255, 255)); flat = Image.new('RGBA', (W, H), (255, 255, 255, 255)); gr = {}
    for l in L:
        im = Image.open('%s/layers/%s.png' % (D, l['id'])).convert('RGBA'); bb = im.getbbox()
        if not bb: print('EMPTY', l['name']); continue
        if l['folder'] not in gr: gr[l['folder']] = psd.create_group(name=l['folder'])
        if l['on']: flat.alpha_composite(im)
        p = PixelLayer.frompil(im.crop(bb), psd, l['name'], bb[1], bb[0], Compression.RLE); p.visible = l['on']; gr[l['folder']].append(p)
    flat = flat.convert('RGB'); flat.save(D + '/programme_skeleton.jpg', quality=92, dpi=(200, 200)); flat.resize((2000, round(2000 * H / W)), Image.LANCZOS).save(D + '/v.jpg', quality=90)
    import struct
    from psd_tools.constants import Resource
    from psd_tools.psd.image_resources import ImageResource
    dpi = int(W / 841 * 25.4 * 65536); psd.image_resources[Resource.RESOLUTION_INFO] = ImageResource(key=Resource.RESOLUTION_INFO.value, data=struct.pack('>IHHIHH', dpi, 1, 2, dpi, 1, 2))
    psd._record.image_data.set_data([c.tobytes() for c in flat.split()], psd._record.header)                             # the flat picture, so previews are not white
    psd.save(D + '/programme_skeleton_layers.psd'); print('psd', W, H, len(L)); sys.exit()
_b = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'skeleton_berlin.py')).read(); exec(_b[_b.index('import os'):_b.index('# ---- drawing')])
F5 = lambda g, c, st='', w=0: poly(g, q5, c, st, w); L5 = lambda gs, c, w, x='': P_(gs, q5, c, w, x); o = []
exec(_take('grp = lambda', 'o += [F5(base, OPEN)'))
from shapely.geometry import shape as _sh, MultiPolygon
VX, VY, VW, VH = 438560, 4112450, 8410, 5940; VB = box(VX, VY - VH, VX + VW, VY); vx, vy = VX - X5, Y5 - VY
LAY, DIP = [], os.environ['DIP']
def add(folder, name, *s, on=True): LAY.append(dict(folder=folder, name=name, on=on, id='l%02d' % len(LAY), svg=''.join(s)))
def gj(n): return [(_sh(f['geometry']).buffer(0), f['properties']) for f in json.load(open('%s/%s.geojson' % (DIP, n)))['features'] if f.get('geometry')]
clip = lambda gs: U([g.intersection(VB) for g in gs if g.intersects(VB)]).difference(base)
# ---- around the base: the towns' plans, the same colour code as the areas inside, paler
HOM, STU, OFF, LABS, FOO, HER, UNI, GRN = '#D9705A', '#EE9F86', '#5B4A8C', '#9A86C4', '#E0932F', '#F0C667', '#4F7FBF', '#6FA84F'
EST = gj('est'); SEC = gj('l6') + gj('l7'); SG = gj('l5'); un = lambda p: 'SIN DESARROLLAR' in str(p.get('SIT_PLAN', '')).upper()
A = '0 Town plans in force (off)'
for k, n, c in (('2', 'Rural land', '#EDF1E1'), ('1', 'Urban land', '#F3DDD5'), ('3', 'Land the plans open for building', '#F6E9BE')): add(A, n, F5(clip([g for g, p in EST if str(p.get('ELEM_IDENT')) == k] + [g for g, p in SG if k == '1' and p.get('codigo_ine') == '18014' and str(p.get('UGL_SG')) in '123']), c), on=False)      # Alhendín's town is only in the general systems layer
hat = lambda c, i: '<defs><pattern id="h%s" width="34" height="34" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="34" height="34" fill="%s" opacity=".35"/><rect width="11" height="34" fill="%s"/></pattern></defs>' % (i, c, c)
for u, n, c in (('2', 'Homes', '#EDB1A2'), ('1', 'Industry', '#CFC1E2'), ('3', 'Shops and services', '#EFC48D')):
    done = [g for g, p in SEC if str(p.get('UGL_SG')) == u and not un(p)] + ([g for g, p in gj('ind')] if u == '1' else [])
    add(A, n + ', in the plan', F5(clip(done), c, '#fff', 5), on=False); add(A, n + ', not built yet', hat(c, u), F5(clip([g for g, p in SEC if str(p.get('UGL_SG')) == u and un(p)]), 'url(#h%s)' % u, '#fff', 5), on=False)
add(A, 'Parks', F5(clip([g for g, p in SG if str(p.get('UGL_SG')) == '4']), '#A9CB92'), on=False); add(A, 'Public buildings', F5(clip([g for g, p in SG if str(p.get('UGL_SG')) == '5']), '#A5BFE0'), on=False)
ST = {}
for fn in glob.glob('data/vec/streets/4*_*.json'):
    x, y = (int(v) * 1000 for v in os.path.basename(fn)[:-5].split('_')[:2])
    if box(x, y, x + 1000, y + 1000).intersects(VB): ST.update({json.dumps(q['geometry']): (q['properties'], tr(q['geometry'])) for q in json.load(open(fn))['features'] if q['properties'].get('hw') in MAIN + LOC})
sg = lambda ks: [g.difference(base) for p, g in ST.values() if p['hw'] in ks and g.intersects(VB)]
A = '1 The towns, grey'; BT = {}
for fn in glob.glob('data/vec/buildings/4*_*.json'):
    x, y = (int(v) * 1000 for v in os.path.basename(fn)[:-5].split('_')[:2])
    if box(x, y, x + 1000, y + 1000).intersects(VB): BT.update({json.dumps(q['geometry']): tr(q['geometry']).buffer(0) for q in json.load(open(fn))['features']})
bt = [g for g in BT.values() if g.intersects(VB) and not g.centroid.within(base)]; print('town buildings', len(bt))
add(A, 'Buildings', F5(MultiPolygon([z for g in bt for z in parts(g.simplify(.6))]), '#E9E6E2')); add(A, 'Houses 2040', re.sub('fill="#[0-9A-Fa-f]{6}"', 'fill="#E9E6E2"', mv(grp('Houses_2040'))))
add(A, 'Small streets', L5(sg(LOC), '#DFDBD6', 8)); add(A, 'Main roads', L5(sg(MAIN), '#C9C4BE', 18))
WT = [tr(q['geometry']) for q in json.load(open('data/vec/water.json'))['features'] if 'Dílar' in str(q['properties'].get('nm'))]; WT = [g for g in WT if g.geom_type.endswith('LineString')]; print('river pieces', len(WT))
# ---- the areas inside, blocks of one use merged into one area, the main streets stay as gaps
I = '2 Our plan, areas'; cut = U([MS.buffer(24)] + [g.buffer(13) for g in CARX] + [g.buffer(15) for g in TRAIN])
mg = lambda gs, d=13: U(gs).buffer(d, join_style=2).buffer(-d, join_style=2).intersection(base).difference(cut); us = lambda *u: [b for b, w, *_ in B_ if w in u]
Z = {'Offices, shops below': (OFF, mg(us('front'))), 'Labs': (LABS, mg(us('work'))), 'Food workshops': (FOO, mg(us('food'))), 'Homes': (HOM, mg(us('home'))), 'Student homes, cafés below': (STU, mg(us('stud'))),
     'University': (UNI, mg(us('coll') + [s for s in SQ_ if s.centroid.y < 4108960 and s.centroid.x < 443430])), 'Hangars and old base, public': (HER, camp.intersection(base).difference(cut).difference(mg(us('food'))).buffer(-14).buffer(12))}
sq = [s for s in SQ_ if not (s.centroid.y < 4108960 and s.centroid.x < 443430)]
cl = lambda g: U([z for z in parts(g.buffer(12, join_style=2).buffer(-12, join_style=2).intersection(base.buffer(-14)).difference(cut)) if z.area > 1500])
cutf = U([MS.buffer(24)] + [g.buffer(15) for g in TRAIN]); fl = lambda g, c: U([z for z in parts(g.buffer(30, join_style=2).buffer(-30, join_style=2).intersection(base.buffer(-14)).difference(c)) if z.area > 1500])
F_ = {'Fields': ('#B9CB78', U([fl(west, cutf), fl(south, cutf)])), 'Squares and gardens': (GRN, mg(sq + REST + [FING.buffer(28, cap_style=2)], 6)), 'Sports field': ('#4E9A57', PITCH)}      # all fields one area, one colour (owner, 26 Dec)
add(I, 'Base ground', F5(base, '#FFFFFF')); add(I, 'River park', F5(RP, '#7FAE4E'))
used = U([])
for d_, ns in ((Z, list(Z)), (F_, ['Squares and gardens', 'Sports field', 'Fields'])):
    for n in ns: c, g = d_[n]; g = g.difference(used).buffer(-1).buffer(1); used = used.union(g); d_[n] = (c, g)
# whole layers (owner, 26 Dec: "complete layers, not that I erase a line and there is nothing under it"): the areas grow until they meet, under the streets, the train and the squares
NET = {n: g for d_ in (Z, F_) for n, (c, g) in d_.items()}; one = lambda *s: '<g>%s</g>' % ''.join(s)
full = {n: g for n, g in NET.items() if n not in ('Squares and gardens', 'Sports field')}; room = base.difference(RP)
for _ in range(40):
    done = U(list(full.values())); gap = room.difference(done)
    if gap.area < 50: break
    for n in full: add_ = full[n].buffer(6, join_style=2).intersection(gap); full[n] = U([full[n], add_]).buffer(.05); gap = gap.difference(add_.buffer(.05))
full = {n: U([z for z in parts(g.buffer(-.05).simplify(1.5).intersection(base)) if z.area > 300]) for n, g in full.items()}; print('left without an area: %.0f m2' % room.difference(U(list(full.values())).buffer(.3)).area)
for n in ['Fields'] + list(Z): add(I, n, *[F5(z, F_[n][0] if n in F_ else Z[n][0], '#fff', 12) for z in parts(full[n])])
for n in ('Squares and gardens', 'Sports field'): add(I, n, *[F5(z, F_[n][0], '#fff', 12) for z in parts(F_[n][1])])
add(I, 'Glasshouse', F5(Point(RING_C).buffer(72), '#3E9BB0', '#fff', 8))
add(I, 'River', L5([g.difference(U(river).buffer(60)) for g in WT] + river, '#3FA7D0', 26))
add(I, 'Base boundary', '<path d="%sZ" fill="none" stroke="%s" stroke-width="9"/>' % (D_(base.exterior, q5), INK))
# ---- the skeleton: bold arrows, dotted lines, signs
K = '3 Skeleton'; T3 = '#1E4E79'; YEL, TRI = '#FFD43B', '#E7DF1E'
def arrow(l, c, w, a=True, b=True, x='', hw=2.6, hl=2.4, case=0):
    p = list(l.coords); L = l.length; h = w * hl; s, e = (h * .85 if a else 0), (L - h * .85 if b else L); from_ = [l.interpolate(s)] + [Point(q) for q in p if s < l.project(Point(q)) < e] + [l.interpolate(e)]; o = ''
    hs = [(l.interpolate(0), l.interpolate(h))] * a + [(l.interpolate(L), l.interpolate(L - h))] * b; tri = []
    for t, r in hs: dx, dy = t.x - r.x, t.y - r.y; m = math.hypot(dx, dy); nx, ny = -dy / m * w * hw / 2, dx / m * w * hw / 2; tri.append(Polygon([(t.x, t.y), (r.x + nx, r.y + ny), (r.x - nx, r.y - ny)]))
    body = LineString([(q.x, q.y) for q in from_])
    if case: o += L5([body], '#fff', w + case, 'style="stroke-linecap:butt"') + ''.join(F5(t.buffer(case / 2, join_style=2), '#fff') for t in tri)
    return one(o, L5([body], c, w, x or 'style="stroke-linecap:butt"'), *[F5(t, c) for t in tri])
ext = lambda l, a, b: LineString([a] * bool(a) + list(l.coords) + [b] * bool(b))
# the streets of today that go on from ours: the way along real streets from each joint to the next town or main road
import networkx as nx
NG = nx.Graph()
for p, g in ST.values():
    if p['hw'] in ('motorway', 'motorway_link', 'trunk', 'trunk_link'): continue
    for l in getattr(g, 'geoms', [g]):
        for a, b in zip(l.coords, l.coords[1:]): NG.add_edge(tuple(round(v) for v in a[:2]), tuple(round(v) for v in b[:2]), w=math.dist(a, b) * (1 if p['hw'] in MAIN else 1.12 if p['hw'].startswith('tertiary') else 1.35))
big_ = max(nx.connected_components(NG), key=len); nn = lambda c: min(big_, key=lambda q: math.dist(q, c)); R2a = R2.coords[0]
OUT_ = {'Main street, north': (MS.coords[0], (443606, 4111651)), 'Main street, south to Alhendín': (MS.coords[-1], (442765, 4106815)), 'Main street, south to Las Gabias': (MS.coords[-1], (441000, 4109650)), 'Calle Toril': ((442970, 4110694), (442925, 4111159)), 'Camino Chirivi': (R2a, (442150, 4111500)), 'Ogíjares': ((444033, 4109017), (445480, 4108640)), 'Las Gabias': (R2a, (440400, 4109900)), 'Armilla': (MS.coords[0], (445250, 4110550))}
way = {}
for n, (a, b) in OUT_.items(): q = nx.shortest_path(NG, nn(a), nn(b), weight='w'); way[n] = LineString(([a] if math.dist(a, q[0]) > 3 else []) + q); print('way', n, '%.0f m, joint gap %.0f m, inside base %.0f m' % (way[n].length, math.dist(a, q[0]), way[n].intersection(base.buffer(-5)).length))
msx = LineString([(443640, 4111230)] + list(MS.coords) + [(442560, 4108560), (442260, 4108250)])                 # the arrows run on past the base (owner, 26 Dec)
add(K, 'Centres, 400 m around', *['<circle cx="%.1f" cy="%.1f" r="400" fill="none" stroke="%s" stroke-width="10" stroke-dasharray="6 30" stroke-linecap="round"/>' % (*q5(*c), RED) for c in [(C1.x, C1.y), (C2.x, C2.y), (C3.x, C3.y)]])
gl = [LineString([(443156, 4109800 + 0), (442660, 4110200), (442535, 4110602), (442440, 4110900)]), LineString([g2(0, vF), g2(500, vF), (443700, 4110100), (443800, 4110085), (444010, 4110100), (444060, 4110212), (444187, 4110211), (444420, 4110250)]), LineString([(443545, 4109033), (443545, 4108780), (443565, 4108600), (443639, 4108369)])]
wl = [LineString([c for c in l.simplify(5).coords if l.project(Point(c)) < l.length - 110] + [l.coords[-1]]) for l in way.values()]; add(K, 'Roads outside that we join', ''.join(arrow(l, HOLD, 24, False, True, 'stroke-linejoin="round"', 3.0, 3.0) for l in wl))
add(K, 'Walk and bike', *[arrow(l, '#2F7D3A', 20, i == 1 and False, True, 'stroke-dasharray="1 38"', 3.4, 3.6) for i, l in enumerate(gl)])
ci = re.findall(r'<circle[^>]*/>', grp('Stations')); pa = re.findall(r'<path[^>]*/>', grp('Metro'))
for n, c in (('Metro today', '#4A6B80'), ('New metro line', '#992B2A')): add(K, n, mv(''.join(one(q.replace(c, '#fff').replace('stroke-width="9"', 'stroke-width="17"'), q) for q in pa if c in q) + ''.join(q for q in ci if c in q)))
print('metro', len(pa), 'stations', len(ci), [sum(c in q for q in ci) for c in ('#4A6B80', '#992B2A')])
add(K, 'New train', one(L5([z for g in TRAIN for z in getattr(g.intersection(base.buffer(-20)), 'geoms', [g.intersection(base.buffer(-20))]) if z.geom_type == 'LineString' and not z.is_empty], '#fff', 34), L5(TRAIN, T3, 24, 'stroke-dasharray="1 44"'))); add(K, 'Train stops', *['<circle cx="%.1f" cy="%.1f" r="30" fill="#fff" stroke="%s" stroke-width="15"/>' % (*q5(*p), T3) for p in J['stops']])
cr = [LineString([(442970, 4110694), (442985, 4110580), (443050, 4110460), G0, (C1.x, C1.y), g2(560, 0)]), LineString([*R2.coords[:-1], (443158, 4109795), (C2.x, C2.y), g2(570, -5 * PV)]), LineString([(C3.x, C3.y), (443640, 4109030), (444001, 4109035), (444290, 4108960)])]
cr[0] = LineString([(442930, 4111010)] + list(cr[0].coords)); 
add(K, 'Cross streets', *[arrow(l, '#C4503F', 30, i < 2, i == 2, case=14) for i, l in enumerate(cr)]); add(K, 'Main street', arrow(msx, '#A92E2C', 62, case=22, hw=2.7))
CC = [(C1.x, C1.y), (C2.x, C2.y), (C3.x, C3.y)]; sqr = lambda x, y, r, c: '<rect x="%.1f" y="%.1f" width="%d" height="%d" fill="%s" stroke="#fff" stroke-width="14"/>' % (q5(x, y)[0] - r, q5(x, y)[1] - r, 2 * r, 2 * r, c)
add(K, 'Centres', *[sqr(*c, 62, '#7E1F1E') for c in CC])
bg = U(BIG_).centroid; add(K, 'Culture', *['<circle cx="%.1f" cy="%.1f" r="%d" fill="%s" stroke="#fff" stroke-width="12"/>' % (*q5(*p), r_, YEL) for p, r_ in (((bg.x + 40, bg.y), 62), (RING_C, 40))])
un_ = Z['University'][1].centroid; add(K, 'Higher education', F5(Polygon([(un_.x - 90, un_.y - 60), (un_.x + 90, un_.y - 60), (un_.x, un_.y + 95)]), YEL, '#fff', 14))
def chev(x, y, tx, ty, s=130):                                                                                         # an open arrow head with a tail, from a town to the plan
    a = math.atan2(ty - y, tx - x); R = lambda u, v: (x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)); ls = [LineString([R(-s * 1.25, 0), R(s * .75, 0)]), LineString([R(0, s * .85), R(s * .85, 0), R(0, -s * .85)])]
    return one(L5(ls, '#fff', 66, 'style="stroke-linecap:butt;stroke-linejoin:miter"'), L5(ls, '#5B2E63', 44, 'style="stroke-linecap:butt;stroke-linejoin:miter"'))
add(K, 'Ties to the towns', chev(441730, 4110905, 441900, 4110300), chev(440960, 4109400, 441800, 4109480), chev(444620, 4109890, 443900, 4109750), chev(444560, 4108480, 443900, 4108600), chev(442960, 4107900, 443120, 4108400))
# ---- words
X_ = '4 Words'; bx = lambda x, y, s, sz, c=INK, sp=0, w=600, h=16: '<text x="%.0f" y="%.0f" font-size="%d" fill="%s" stroke="#fff" stroke-width="%d" paint-order="stroke" stroke-linejoin="round" text-anchor="middle" font-weight="%d" letter-spacing="%s">%s</text>' % (*q5(x, y), sz, c, h, w, sp, s)
add(X_, 'Town names', *[bx(x, y, s, 112, '#8A8784', 4, h=26) for x, y, s in ((442330, 4111590, 'CHURRIANA DE LA VEGA'), (444870, 4110720, 'ARMILLA'), (440180, 4109620, 'LAS GABIAS'), (445750, 4108330, 'OGÍJARES'), (442900, 4107420, 'ALHENDÍN'), (446420, 4112170, 'GRANADA'))])
add(X_, 'Area names', *[bx(x, y, s, z, c, 1, h=12) for x, y, s, z, c in ((442500, 4109740, 'FIELDS', 110, '#4C5A1C'), (441690, 4110275, 'HOMES', 58, '#8E3323'), (443880, 4110525, 'HANGARS', 54, '#7A5307'), (443780, 4109330, 'LABS', 62, '#4B3A7C'), (443285, 4108540, 'UNIVERSITY', 52, '#27518C'), (443990, 4108390, 'STUDENT HOMES', 46, '#A2442C'), (443620, 4108700, 'FIELDS', 46, '#4C5A1C'))])
nm = []; pl = []
for g, p in sorted(SEC, key=lambda z: -z[0].area):
    n = str(p.get('NOMBRE') or '').strip(); g = g.intersection(VB)
    if n in ('', 'None') or g.area < 9000: continue
    c = g.representative_point()
    if all(abs(c.x - a) > 190 or abs(c.y - b) > 60 for a, b in pl): pl.append((c.x, c.y)); nm.append(bx(c.x, c.y, n.replace('&', '&amp;'), 40, h=9))
add(X_, 'Plan sector codes', *nm, on=False)
# key
kx, ky0 = vx + 130, vy + VH - 1830; sw = lambda c: '<rect y="-32" width="96" height="42" fill="%s"/>' % c; ln = lambda c, w, x='': '<path d="M0,-11H96" stroke="%s" stroke-width="%s" %s/>' % (c, w, x)
hs_ = '<path d="M0,-11H70" stroke="%s" stroke-width="%d"/><path d="M96,-11L60,%dV%dZ" fill="%s"/>'; k1 = [(sw(c), n) for d_ in (Z, F_) for n, (c, g) in d_.items()] + [(sw('#3E9BB0'), 'Glasshouse'), (sw('#7FAE4E'), 'River park')]
k2 = [(hs_ % ('#A92E2C', 24, 20, -42, '#A92E2C'), 'Main street'), (hs_ % ('#C4503F', 13, 9, -31, '#C4503F'), 'Cross street'), (hs_ % (HOLD, 11, 7, -29, HOLD), 'Road outside that we join'), (ln('#2F7D3A', 14, 'stroke-dasharray="1 23" stroke-linecap="round"'), 'Walk and bike'), (ln(T3, 15, 'stroke-dasharray="1 24" stroke-linecap="round"'), 'New train'), (ln('#4A6B80', 20), 'Metro today'), (ln(RED, 20), 'New metro line'),
      ('<rect x="27" y="-32" width="42" height="42" fill="#7E1F1E"/>', 'Centre, 400 m around it'), ('<circle cx="48" cy="-11" r="23" fill="%s"/>' % YEL, 'Culture'), ('<path d="M22,10L48,-36L74,10Z" fill="%s" stroke="#C9A60F" stroke-width="2"/>' % YEL, 'Higher education'), ('<path d="M8,-11H78M52,-37L80,-11L52,15" fill="none" stroke="#5B2E63" stroke-width="13"/>', 'Tie to a town')]
k3 = [(sw('#F3DDD5'), 'Urban land'), (sw('#EDB1A2'), 'Homes in the plans'), (sw('#CFC1E2'), 'Industry'), (sw('#EFC48D'), 'Shops and services'), (sw('url(#h2)'), 'Striped: not built yet'), (sw('#F6E9BE'), 'Land the plans open'), (sw('#A9CB92'), 'Park'), (sw('#A5BFE0'), 'Public building'), (sw('#EDF1E1'), 'Rural land')]
s = '<filter id="bl" x="-30%%" y="-30%%" width="160%%" height="160%%"><feGaussianBlur stdDeviation="60"/></filter><rect x="%.0f" y="%.0f" width="2050" height="2300" fill="#fff" filter="url(#bl)"/><text x="%.0f" y="%.0f" font-size="120" font-weight="600" fill="%s">A town around the fields</text><text x="%.0f" y="%.0f" font-size="56" font-weight="600" fill="#6B6762">Programme and urban skeleton</text>' % (kx - 330, ky0, kx, ky0 + 140, INK, kx, ky0 + 222)
for cx, t, k in ((0, 'Programme', k1), (880, 'Skeleton', k2)):
    s += '<text x="%.0f" y="%.0f" font-size="50" font-weight="600" fill="%s">%s</text>' % (kx + cx, ky0 + 350, RED, t) + ''.join('<g transform="translate(%.0f,%.0f)">%s<text x="128" y="4" font-size="46" fill="%s">%s</text></g>' % (kx + cx, ky0 + 435 + i * 82, g, INK, n) for i, (g, n) in enumerate(k))
add(X_, 'Key', s)
rx, ry = vx + VW - 1330, vy + VH - 170
add(X_, 'Scale and north', '<path d="M%.0f,%.0fh1000M%.0f,%.0fv-44M%.0f,%.0fv-44" stroke="%s" stroke-width="12" fill="none"/><text x="%.0f" y="%.0f" font-size="58" font-weight="600" text-anchor="middle" fill="%s">1 km</text><text x="%.0f" y="%.0f" font-size="52" font-weight="600" text-anchor="middle" fill="%s">1:10,000</text><path d="M%.0f,%.0fl48,120l-48,-28l-48,28z" fill="%s"/><text x="%.0f" y="%.0f" font-size="58" font-weight="600" text-anchor="middle" fill="%s">N</text>' % (rx, ry, rx, ry + 22, rx + 1000, ry + 22, INK, rx + 500, ry - 34, INK, rx + 500, ry + 74, INK, rx + 1160, ry - 130, INK, rx + 1160, ry + 60, INK))
ff = ''.join("@font-face{font-family:P;font-weight:%d;src:url('file://%s/%s')}" % (w, os.environ['FONT_DIR'], f) for w, f in ((400, 'IBMPlexSans-Regular.ttf'), (600, 'IBMPlexSans-SemiBold.ttf')))
O = sys.argv[2]; os.makedirs(O + '/layers', exist_ok=True)
open(O + '/skeleton_programme.html', 'w').write('<!doctype html><meta charset="utf-8"><style>%s@page{size:841mm 594mm;margin:0}*{margin:0}body{font-family:P}svg{display:block;width:841mm;height:594mm;font-family:P}.off{display:none}</style><svg xmlns="http://www.w3.org/2000/svg" viewBox="%.0f %.0f %d %d">%s</svg>' % (ff, vx, vy, VW, VH, ''.join('<g id="%s"%s>%s</g>' % (l['id'], '' if l['on'] else ' class="off"', l['svg']) for l in LAY)))
json.dump([{k: v for k, v in l.items() if k != 'svg'} for l in LAY], open(O + '/layers.json', 'w'))
ar = {n: g.area / 1e6 for d_ in (Z, F_) for n, (c, g) in d_.items()}; print('areas km2:', {n: round(v, 3) for n, v in ar.items()}, 'sum %.2f of base %.2f' % (sum(ar.values()), base.area / 1e6)); print('overlap m2 %.0f; outside base %.0f' % (sum(ar.values()) * 1e6 - U([g for d_ in (Z, F_) for c, g in d_.values()]).area, U([g for d_ in (Z, F_) for c, g in d_.values()]).difference(base).area)); print(len(LAY), 'layers')
