"""Unit 03: the data of the 3D page with both alternatives (30 Dec 2026). The page is viewer3d.html; the data files stay outside the repo (the team's model is private).
Alternative 1 = the team's Rhino model, alternative 2 = the fields-and-labs plan (town.json, the same data its Rhino file was made from). Metres, x east, y north, 0,0 = 443000, 4109700 in EPSG:25830; flat ground.
usage: python3 -I viewer3d_data.py TEAM.3dm TEAM.json TOWN.json OUT_DIR      (TEAM.json from model_from_rhino.py; needs rhino3dm, shapely)
Writes towns.json         {ground: [[name, [polygon ...]] ...], houses: [[floors, polygon] ...]}
       alternative1.json, alternative2.json
                          {ground: [[layer, [polygon ...]] ...] from below to above, blocks: [[use, [levels], polygon] ...], roofs: [triangles x, y, z ...], play: like blocks,
                           glass: [[x0, y0, x1, y1] ...], columns: [[x, y] ...], colh, trees: [[x, y, radius, height of the middle] ...], trams: [[x, y, angle] ...]}
A polygon = [outline, hole ...], each a flat list x, y, x, y ..."""
import json, sys, math, collections, rhino3dm as r3
from shapely.geometry import Polygon, Point, box
from shapely.prepared import prep
from shapely.ops import unary_union as U
TEAM, TJ, TOWN, OUT = sys.argv[1:5]; m = json.load(open(TJ)); D = json.load(open(TOWN)); R = r3.File3dm.Read(TEAM); LAY = {l.Index: l.FullPath for l in R.Layers}
rnd = lambda a, n=1: [round(v, n) for v in a]
shp = lambda p: Polygon(*(lambda q: (q[0], q[1:]))([list(zip(r[::2], r[1::2])) for r in p]))
flat = lambda g: [[[c for t in r.coords for c in t[:2]] for r in (q.exterior, *q.interiors)] for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and q.area > .05]
def pr(ps, name=''):                                                             # outlines to 10 cm (the narrow rails to 1 cm); one that crosses itself is cleaned
    return [[rnd(r, 2 if 'rails' in name else 1) for r in q] for p in ps for q in (flat(shp(p).buffer(0)) if name.endswith('land') and not shp(p).is_valid else [p])]
WATER = ('River', 'Water channels and pool'); OVER = ('Pavements', 'New streets', 'Cross streets', 'Main street')
def ways(ground):                                                                # streets go over the water: the water is painted just before the pavements, then today's bridges
    g = dict(ground); o = [k for k, _ in ground if k not in WATER]; i = o.index('Pavements'); o[i:i] = [WATER[0], 'Surroundings, bridges', WATER[1]]; g['Surroundings, bridges'] = flat(U([shp(p).buffer(0) for p in D['roads']]).intersection(U([shp(p).buffer(0) for p in g['River']]))); return [(k, g[k]) for k in o]
def clear(trees, ground, blocks):                                                # no trunk in open water, on a carriageway or in a house
    g = {k: U([shp(p).buffer(0) for p in v]) for k, v in ground}; j = lambda ks: U([g[k] for k in ks if k in g]); no = prep(U([j(WATER).difference(j(OVER)), j(('New streets', 'Cross streets', 'Main street, cars', 'Main street, rails')), *(shp(p).buffer(0) for p in blocks)])); keep = [t for t in trees if not no.contains(Point(t[:2]))]
    print(len(trees) - len(keep), 'trees left out:', [tuple(round(v) for v in t[:2]) for t in trees if t not in keep]); return keep
def save(fn, d):                                                                 # one record in a line, so that the files can be read and changed by hand
    o = []
    for k, v in d.items(): o.append(json.dumps(k) + ': ' + ('[\n' + ',\n'.join(json.dumps(q, separators=(',', ':')) for q in v) + '\n]' if isinstance(v, list) else json.dumps(v)))
    s = '{\n' + ',\n'.join(o) + '\n}\n'; json.loads(s); open(f'{OUT}/{fn}', 'w').write(s); print(fn, len(s) // 1000, 'KB', {k: len(v) if isinstance(v, list) else v for k, v in d.items()})
save('towns.json', dict(ground=[['Surroundings, ground', pr(D['around'])], ['Surroundings, roads', pr(D['roads'])]], houses=[[min(f, 12), [rnd(r) for r in p]] for f, p in D['town']]))
# ---- alternative 1: what model_from_rhino.py left out is read here from the model
z, roofs, play, crowns, lines = {}, [], [], [], []
for o in R.Objects:
    g = o.Geometry; n = LAY[o.Attributes.LayerIndex]; top = n.split('::')[0]
    if isinstance(g, r3.Mesh) and top.endswith('crowns'):
        v = g.Vertices; q = [(v[i].X, v[i].Y, v[i].Z) for i in range(len(v))]
        for i in range(0, len(q) - 11, 12):
            c = list(zip(*q[i:i + 12])); crowns.append([round(sum(c[0]) / 12, 1), round(sum(c[1]) / 12, 1), round((max(c[0]) - min(c[0])) / 2, 1), round(sum(c[2]) / 12, 1)])
    elif isinstance(g, r3.Mesh) and top == 'Roofs':
        v = g.Vertices
        for i in range(g.Faces.Count):
            f = list(dict.fromkeys(g.Faces[i]))
            for a, b, c in [f[:3]] + ([[f[0], f[2], f[3]]] if len(f) > 3 else []): roofs.append([round(t, 2) for k in (a, b, c) for t in (v[k].X, v[k].Y, v[k].Z)])
    elif isinstance(g, r3.Mesh):
        z[top] = max(z.get(top, -9), round(g.GetBoundingBox(True).Max.Z, 3))
        if top == 'Park, sport lines':
            v = g.Vertices; t = [Polygon([(v[k].X, v[k].Y) for k in dict.fromkeys(g.Faces[i])]) for i in range(g.Faces.Count) if len(set(g.Faces[i])) > 2]; u = U([p.buffer(0) for p in t if p.area > 1e-6]); lines = [[[c for p in r.coords for c in p[:2]] for r in (q.exterior, *q.interiors)] for q in getattr(u, 'geoms', [u])]
    elif top == 'Park, play things': c = g.Profile3d(0, 0.).ToNurbsCurve(); play.append(['play', [round(v, 2) for v in sorted((g.PathStart.Z, g.PathEnd.Z))], [[round(v, 2) for i in range(len(c.Points)) for v in (c.Points[i].X, c.Points[i].Y)]]])
G = dict(m['ground'], **{'Park, sport lines': lines})
for k in ('Main street', 'Main street, cars', 'Main street, grass', 'Main street, rails'):   # the model has a slit of 3 m where the main street begins to bend (515, -613): closed here
    ends = [sorted((q for p in G[k] for q in getattr(shp(p).buffer(0).intersection(w), 'geoms', [shp(p).buffer(0).intersection(w)]) if q.area > .02), key=lambda q: q.centroid.x) for w in (box(490, -613, 545, -610), box(490, -617, 545, -613))]; assert len(ends[0]) == len(ends[1]) in (1, 4), (k, len(ends[0]), len(ends[1])); G[k] = G[k] + [q for a, b in zip(*ends) for q in flat(U([a, b]).convex_hull)]
miss = [k for k in z if k not in G and not k.startswith(('Surroundings', 'Trees'))]; assert not miss, miss
def trams(axis, tracks, at):                                                     # axis = its two ends, tracks = distance of each track from it; at = [(share of the length, track)]
    (x0, y0), (x1, y1) = axis; L = math.dist(*axis); ux, uy = (x1 - x0) / L, (y1 - y0) / L; return [[round(x0 + ux * L * t - uy * tracks[k], 1), round(y0 + uy * L * t + ux * tracks[k], 1), round(math.degrees(math.atan2(uy, ux)), 2)] for t, k in at]
S_ = max((Polygon(list(zip(p[0][::2], p[0][1::2]))) for p in m['ground']['Main street'] if len(p[0]) == 10), key=lambda q: q.area); c = list(S_.exterior.coords)[:-1]; e = sorted(range(4), key=lambda i: math.dist(c[i], c[(i + 1) % 4]))[:2]; ax = sorted([((c[i][0] + c[(i + 1) % 4][0]) / 2, (c[i][1] + c[(i + 1) % 4][1]) / 2) for i in e], key=lambda p: p[1])
L = math.dist(*ax); u = ((ax[1][0] - ax[0][0]) / L, (ax[1][1] - ax[0][1]) / L); off = []
for p in m['ground']['Main street, rails']:
    q = Polygon(list(zip(p[0][::2], p[0][1::2]))).intersection(S_)
    if q.area > 100: off.append(-(q.centroid.x - ax[0][0]) * u[1] + (q.centroid.y - ax[0][1]) * u[0])
off.sort(); tr = [(off[i] + off[i + 1]) / 2 for i in range(0, len(off) - 1, 2)]; print('main street of alternative 1: %.0f m straight, rails at' % L, [round(v, 2) for v in off], 'tracks', [round(v, 2) for v in tr])
G1 = ways([(k, G[k]) for k in sorted((k for k in G if k in z), key=lambda k: z[k])])
save('alternative1.json', dict(ground=[[k, pr(v, k)] for k, v in G1], blocks=[[b['k'], [round(v, 2) for v in b['z']], [rnd(b['p'])]] for b in m['buildings']], roofs=roofs, play=play, glass=[], columns=[], colh=0, trees=clear(crowns, G1, [[b['p']] for b in m['buildings'] if b['z'][0] < 2.5] + [p for f, p in D['town']]), trams=trams(ax, tr, [(.2, 0), (.44, 1), (.66, 0), (.9, 1)])))
# ---- alternative 2
Z, B = D['zones'], D['ribbons']; tree = lambda i, x, y, k: (lambda r: [x, y, round(r, 1), round(2.2 + r + r * .45, 1)])((2.9 if k == 1 else 3.4 if k else 2.4) * (.85 + (i * 37 % 30) / 100))
ground = [('River park', D['riverpark']), ('Base', D['base']), ('Gardens and green walks', Z['Gardens and green walks']), ('Homes, land', Z['Homes']), ('Shops and homes, land', Z['Homes north']), ('Student homes, land', Z['Student homes, cafés below']), ('Offices, land', Z['Offices, shops below']), ('Labs, land', Z['Labs']), ('Old base, land', Z['Hangars and old base, public']), ('University, land', Z['University']), ('Schools, land', Z['Schools']), ('Fields', D['fields']), ('Greenhouses, land', D['ghground']), ('Train', B['train']), ('Lawns', D['lawns']), ('Paths', D['paths']), ('Field lanes', B['fieldlanes']), ('Green walk', B['walks']), ('Brick lanes', B['lanes']), ('Brick ground under the columns', D['brick']), ('Pavements', B['streetwalk'] + B['crosswalk']), ('New streets', B['street']), ('Cross streets', B['cross']), ('Squares', D['squares']), ('River', D['river']), ('Water channels and pool', B['water'] + D['ponds']), ('Main street', B['main']), ('Main street, bikes', B['bikes']), ('Main street, cars', B['cars']), ('Main street, grass', B['grass']), ('Main street, rails', B['rails'])]
ground = ways([(k, v) for k, v in ground if v])
P = D['main'][0] if isinstance(D['main'][0], list) else D['main']; gb = lambda r: [round(v, 1) for v in (min(r[::2]), min(r[1::2]), max(r[::2]), max(r[1::2]))]
save('alternative2.json', dict(ground=[[k, pr(v, k)] for k, v in ground if v], blocks=[[b['k'], [round(v, 2) for v in b['z']], [rnd(r) for r in b['p']]] for b in D['b']] + [['old', [0, 7], [rnd(r) for r in p]] for p in D['old']] + [['bridge', D['bridgez'], [rnd(r) for r in D['bridge']]]], roofs=[], play=[], glass=[gb(p[0]) for p in D['greenhouses']], columns=[rnd(p) for p in D['columns']], colh=D['colh'], trees=clear([tree(i, *t) for i, t in enumerate(D['trees'])], ground, [b['p'] for b in D['b']] + D['old'] + [p for f, p in D['town']]), trams=trams(((P[0], P[1]), (P[2], P[3])), (2.1, -2.1), [(.38, 0), (.56, 1), (.76, 0), (.93, 1)])))
