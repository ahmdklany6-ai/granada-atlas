"""Unit 03: the geometry of alternative 1 (skeleton_town.py) as one JSON for the 3D page town_3d.html. Metres from (443000, 4109700), x east, y north; the ground is flat.
Our buildings: floors x 3.3 m. Town buildings: OSM / Catastro floors where given, else 2 floors; old buildings that stay: 7 m; both estimates. Usage: python3 town_3d.py <step6.html> <outdir>  -> <outdir>/town.json"""
import os, json
_h = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'skeleton_town.py'); exec(open(_h).read())
from shapely.ops import split as _split
OX, OY = 443000, 4109700; rd = lambda c: [round(v, 1) for p in list(c)[:-1] for v in (p[0] - OX, p[1] - OY)]; ln3 = lambda c: [round(v, 1) for p in c for v in (p[0] - OX, p[1] - OY)]
pl = lambda g, e=.15: [[rd(z.exterior.coords)] + [rd(i.coords) for i in z.interiors] for z in parts(g.simplify(e))]; near = base.buffer(620); ribs = lambda ls, w, clip=None: pl(U([l.buffer(w / 2, cap_style=2) for l in ls]).intersection(clip or base.buffer(14)))
D = dict(base=pl(base, .5), around=pl(near, 5), zones={k: pl(v[1], .3) for k, v in ZN.items()}, riverpark=pl(RP2, 1), river=pl(U([g.buffer(8) for g in WT]).intersection(near), .5))
cells_ = [ZN['Fields'][1]]
for l in list(NT['field'].values()) + cr + wk: cells_ = [q for c in cells_ for q in parts(c.difference(l.buffer(2.2)))]
D['fields'] = pl(U(cells_).difference(GH.buffer(1)), .3); D['greenhouses'] = [pl(g)[0] for g in GL]; D['ghground'] = pl(GH)
D['ribbons'] = dict(main=ribs([msl], 40), grass=ribs([msl], 16), cars=ribs([msl.parallel_offset(9.5, s) for s in ('left', 'right')], 3), bikes=ribs([msl.parallel_offset(12.2, s) for s in ('left', 'right')], 2.4), rails=ribs([msl.parallel_offset(o, s) for s in ('left', 'right') for o in (1.4, 2.8)], .35),
    cross=ribs(cr, 9), crosswalk=ribs(cr, 17), street=ribs(NT['car'].values(), 6.4), streetwalk=ribs(NT['car'].values(), 13), lanes=ribs(NT['lane'].values(), 8), fieldlanes=ribs(NT['field'].values(), 4), walks=ribs(wk, 5), water=ribs(NT['water'].values(), 3.2), train=ribs([LineString(T1)], 7, near))
D['ponds'] = pl(U(list(NT['pond'].values()))); D['squares'] = pl(U(NT['squares'])); D['lawns'] = pl(U([g for k, n, q in GR_ for g in q['lawn']])); D['paths'] = pl(U([g for k, n, q in GR_ for g in q['path']])); D['pools'] = [z for k, n, q in GR_ for g in q['water'] for z in pl(g)]
D['b'] = [dict(k=k, t=n, f=f, p=z, g=i) for i, (k, n, q) in enumerate(GR_) for g, f in q['b'] for z in pl(g, .05)] + [dict(k='school', t='school', f=2, p=z) for g, n in PB for z in pl(g, .05)]; D['glass'] = [dict(t=n, p=z) for k, n, q in GR_ for g in q['glass'] for z in pl(g, .05)]
# floors: the owner stacked blocks in Rhino, one block = one floor (town_floors.json, 29 Dec 2026). First floor 5 m, the others by use; a building he did not touch keeps its number of floors
FH = dict(office=4.0, lab=4.2, uni=4.0, home=3.2, student=3.2, school=3.6, columns=4.2); D['colh'] = 5; FL = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'town_floors.json')))
_pg = lambda a: Polygon(list(zip(a[::2], a[1::2]))); lev = lambda k, n, z0=0: [round(z0 + (5 if z0 == 0 else FH[k]) * (i > 0) + FH[k] * max(0, i - 1), 1) for i in range(n + 1)]
_low = [(_pg(o['p']), o) for o in FL if o['first'] == 0]; _new = []
for o in FL:
    g = _pg(o['p']); z0 = 0 if o['first'] == 0 else max(lev(q['k'], q['n'])[-1] for h, q in _low if h.intersects(g))
    if o['k'] == 'columns': D['bridgez'] = [5 + FH['columns'] * i for i in range(o['n'] + 1)]
    else: _new.append(dict(k=o['k'], t='stack', f=o['n'], p=[o['p']], z=lev(o['k'], o['n'], z0)))
_was = len(D['b']); D['b'] = [b for b in D['b'] if not any(h.intersection(Polygon(list(zip(b['p'][0][::2], b['p'][0][1::2])))).area > .5 * Polygon(list(zip(b['p'][0][::2], b['p'][0][1::2]))).area for h, q in _low if q['k'] != 'columns')]
print('stacks', len(_new), 'take the place of', _was - len(D['b'])); D['b'] = [{**b, 'z': lev(b['k'], b['f'])} for b in D['b']] + _new
D['old'] = [z for g in HG for z in pl(g, .3)]; D['bridge'] = pl(BRG)[0]; D['brick'] = pl(BRP); D['columns'] = [[round(p.x - OX, 1), round(p.y - OY, 1)] for p in BRC]
D['panels'] = []                                                                                                      # rows of solar panels on the flat roofs of every second big building, schematic
for i, (k, n, q) in enumerate(GR_):
    if n in (*TL.TT.BIG, 'drawn') and i % 2 == 0:
        for g, f in q['b']:
            m = g.minimum_rotated_rectangle.exterior.coords; e = max(zip(m, m[1:]), key=lambda t: math.dist(*t)); an = math.degrees(math.atan2(e[1][1] - e[0][1], e[1][0] - e[0][0])); c = g.centroid; r = 75; ins = g.buffer(-4)
            D['panels'] += [[f, z] for j in range(-10, 11) for z in pl(affinity.rotate(box(c.x - r, c.y + j * 7 - 1.7, c.x + r, c.y + j * 7 + 1.7), an, origin=c).intersection(ins)) if len(z[0]) > 5]
_bb = U([b[0] for b in NB] + [g for g, _ in PB] + HG).buffer(5); D['trees'] = [[round(p.x - OX, 1), round(p.y - OY, 1), 1] for p in TR if not _bb.intersects(p)] + [[round(x - OX, 1), round(y - OY, 1), 0] for k, n, q in GR_ for x, y in q['tree']]
import random; _r = random.Random(3); _no3 = U([_bb, msl.buffer(24)] + [l.buffer(9) for l in cr + wk + list(NT['car'].values()) + list(NT['lane'].values()) + list(NT['water'].values())] + list(NT['pond'].values()))
for g, st in ((ZN['Gardens and green walks'][1].difference(_no3), 21), (RP2.difference(U([g.buffer(12) for g in WT])).difference(msl.buffer(24)), 24)):                                              # garden and park trees, schematic
    x0, y0, x1, y1 = g.bounds
    for x in np.arange(x0, x1, st):
        for y in np.arange(y0, y1, st):
            p = Point(x + _r.uniform(-7, 7), y + _r.uniform(-7, 7))
            if g.contains(p): D['trees'].append([round(p.x - OX, 1), round(p.y - OY, 1), 2])
from pyproj import Transformer; from shapely.geometry import shape; import shapely; _tf = Transformer.from_crs(4326, 25830, always_xy=True); tr_ = lambda q: shapely.transform(shape(q), lambda a: np.c_[_tf.transform(a[:, 0], a[:, 1])])
town = []
for fn in glob.glob('data/vec/buildings/44*_4*.json'):
    for q in json.load(open(fn))['features']:
        g = tr_(q['geometry']).buffer(0)
        if g.within(near) and not g.centroid.within(base) and g.area > 25: v = str(q['properties'].get('lv', '')); town += [(z, float(v) if v.replace('.', '').isdigit() else 2) for z in parts(g)]
_h4 = next(l['svg'] for l in LAY if l['name'] == 'Houses 2040'); _t = [float(v) for v in re.search(r'translate\(([-\d.]+)[ ,]+([-\d.]+)\) scale\(([\d.]+)\)', _h4).groups()]
h40 = [Polygon([(_t[0] + _t[2] * float(a), _t[1] + _t[2] * float(b)) for a, b in q]) for d in re.findall(r' d="([^"]+)"', _h4) for s_ in d.split('Z') for q in [re.findall(r'(-?[\d.]+)[ ,](-?[\d.]+)', s_)] if len(q) > 2]
q0 = q5(OX, OY); h40 = [affinity.affine_transform(p, [1, 0, 0, -1, OX - q0[0], OY + q0[1]]).buffer(0) for p in h40]; n40 = [z for p in h40 for z in parts(p) if z.within(near) and not z.centroid.within(base)]; print('town', len(town), 'houses 2040', len(h40), 'near', len(n40))
D['town'] = [[f, pl(z, .8)[0]] for z, f in town if z.simplify(.8).area > 25 and not z.intersects(msl.buffer(20))] + [[2, pl(z, .5)[0]] for z in n40]
D['roads'] = pl(U([g.buffer(4) for g in sg(LOC) + sg(MAIN) if g.intersects(near)]).intersection(near).difference(base), 1)
D['stops'] = [[round(p.x - OX, 1), round(p.y - OY, 1)] for p in snap]; D['main'] = ln3(msl.coords)
json.dump(D, open(sys.argv[2] + '/town.json', 'w'), separators=(',', ':')); print('json KB', os.path.getsize(sys.argv[2] + '/town.json') // 1024, 'b', len(D['b']), 'trees', len(D['trees']), 'town', len(D['town']))
