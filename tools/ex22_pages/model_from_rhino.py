"""Reads a Rhino model of a plan for the base and writes what the drawing scripts need as JSON (30 Dec 2026, for the model of the team's
alternative; the model itself is the owner's file and stays outside the repo).
The model is laid out like the files of town_model_files.py: metres, Z up, 0,0 = 443000, 4109700 in EPSG:25830; one flat mesh for each kind
of ground, one extrusion for each floor of each building (named building-F1, -F2 ... or "office 01, floor 1"), tree crowns as one mesh of
small bodies with 12 corners each.
Writes  ground:    {layer: [polygon, ...]}, a polygon = [outline, hole, ...], each a flat list x, y, x, y ...
        buildings: [{k: use, n: name, p: outline, z: [levels of its floors, bottom to top]}], floors of one use with the same outline joined
        trees:     [[x, y, radius], ...]
Nothing is changed or added: areas, outlines and heights are those of the model.
usage: model_from_rhino.py MODEL.3dm OUT.json      (needs rhino3dm and shapely)"""
import sys, json, collections, re, rhino3dm as r3
from shapely.geometry import Polygon
from shapely.ops import unary_union as U
m = r3.File3dm.Read(sys.argv[1]); LAY = {l.Index: l.FullPath for l in m.Layers}
USE = {'Homes, buildings': 'home', 'Shops, buildings': 'shop', 'Offices, buildings': 'office', 'Public, buildings': 'public', 'Farming school, buildings': 'school', 'Old base, buildings': 'old', 'Park, small house': 'public'}
SKIP = ('Surroundings, buildings', 'Surroundings, ground', 'Surroundings, roads', 'Roofs', 'Trees, trunks', 'Trees around the offices, trunks', 'Park, sport lines')
flat = lambda ring: [round(v, 2) for p in ring for v in p[:2]]
def pieces(g): return [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and p.area > .2]
ground, floors, trees, n = {}, collections.defaultdict(list), [], 0
for o in m.Objects:
    g = o.Geometry; lay = LAY[o.Attributes.LayerIndex]; top = lay.split('::')[0]
    if isinstance(g, r3.Mesh) and top.startswith('Trees') and top.endswith('crowns'):
        v = g.Vertices; xs = [(v[i].X, v[i].Y) for i in range(len(v))]
        for i in range(0, len(xs) - 11, 12): q = xs[i:i + 12]; trees.append([round(sum(a for a, b in q) / 12, 1), round(sum(b for a, b in q) / 12, 1), round((max(a for a, b in q) - min(a for a, b in q)) / 2, 2)])
    elif isinstance(g, r3.Mesh) and top not in SKIP:
        v = g.Vertices; f = g.Faces; tri = []
        for i in range(f.Count):
            q = list(dict.fromkeys(f[i])); p = Polygon([(v[k].X, v[k].Y) for k in q]) if len(q) > 2 else None
            if p is not None and p.area > 1e-6: tri.append(p if p.is_valid else p.buffer(0))
        u = U(tri).buffer(.03, join_style=2).buffer(-.03, join_style=2).simplify(.03); ground.setdefault(top, []).extend([[flat(p.exterior.coords)] + [flat(i.coords) for i in p.interiors] for p in pieces(u)])
    elif isinstance(g, r3.Extrusion) and top in USE:
        c = g.Profile3d(0, 0.0).ToNurbsCurve(); pts = [(c.Points[i].X, c.Points[i].Y) for i in range(len(c.Points))]            # outlines are polylines: the control points are the corners
        z0, z1 = sorted((g.PathStart.Z, g.PathEnd.Z)); n += 1; name = re.split(r'-F\d+$|, floor \d+$', o.Attributes.Name)[0] if o.Attributes.Name else 'old %d' % n
        floors[name].append((round(z0, 2), round(z1, 2), USE[top], Polygon(pts).buffer(0)))
buildings = []
for name, fl in floors.items():                                               # floors of one use, one outline and one above the other become one block
    run = None
    for z0, z1, k, p in sorted(fl, key=lambda t: t[0]):
        if run and run['k'] == k and abs(run['z'][-1] - z0) < .01 and run['g'].symmetric_difference(p).area < .5: run['z'].append(z1)
        else:
            run = {'k': k, 'n': name, 'g': p, 'z': [z0, z1]}; buildings.append(run)
for b in buildings: g = b.pop('g'); b['p'] = flat(max(pieces(g), key=lambda q: q.area).exterior.coords) if pieces(g) else []
buildings = [b for b in buildings if b['p']]
json.dump({'ground': ground, 'buildings': buildings, 'trees': trees}, open(sys.argv[2], 'w'))
print('floors read %d, blocks %d' % (n, len(buildings)), dict(collections.Counter(b['k'] for b in buildings)), 'trees', len(trees))
for k, v in ground.items(): print('%-30s %4d pieces  %9.0f m2' % (k, len(v), sum(Polygon(list(zip(q[0][::2], q[0][1::2])), [list(zip(h[::2], h[1::2])) for h in q[1:]]).area for q in v)))
