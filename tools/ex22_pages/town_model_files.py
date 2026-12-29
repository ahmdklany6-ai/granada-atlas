"""Unit 03, alternative 1 as 3D model files with layers: Rhino (.3dm, buildings are closed solids), GLB (Blender, phone), DAE (SketchUp). Metres, Z up. Point 0,0 = 443000, 4109700 in EPSG:25830.
usage: town_model_files.py town.json OUT_DIR NAME    (needs trimesh, rhino3dm, mapbox_earcut, pycollada; geometry from town_3d.py)"""
import json, sys, math, numpy as np, trimesh, rhino3dm as r3, mapbox_earcut as mbe
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
D = json.load(open(sys.argv[1])); OUT, NAME = sys.argv[2:4]; F = 3.3; Z = D['zones']; B = D['ribbons']
ring = lambda a: list(zip(a[::2], a[1::2]))
def pol(p):
    g = Polygon(ring(p[0]), [ring(h) for h in p[1:]]); g = g if g.is_valid else g.buffer(0); g = g.simplify(.02); return [orient(q) for q in getattr(g, 'geoms', [g]) if q.area > .01]
def tri(g):
    R = [np.array(r.coords)[:-1, :2] for r in (g.exterior, *g.interiors)]; v = np.vstack(R); f = mbe.triangulate_float64(v, np.cumsum([len(r) for r in R]).astype(np.uint32)).reshape(-1, 3); a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; s = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]); f = f[np.abs(s) > 1e-9]; s = s[np.abs(s) > 1e-9]; f[s < 0] = f[s < 0][:, ::-1]
    return R, v, f
def flat(ps, z): return trimesh.util.concatenate([trimesh.Trimesh(np.c_[v, np.full(len(v), z)], f, process=False) for p in ps for g in pol(p) for R, v, f in [tri(g)]])
def block(g, a, b):
    R, v, f = tri(g); n = len(v); V = np.r_[np.c_[v, np.full(n, a)], np.c_[v, np.full(n, b)]]; W = []; o = 0
    for r in R:
        for i in range(len(r)): j = (i + 1) % len(r); W += [[o + i, o + j, o + j + n], [o + i, o + j + n, o + i + n]]
        o += len(r)
    return trimesh.Trimesh(V, np.r_[f[:, ::-1], f + n, W], process=False)
def cyl(x, y, r, a, b, n=16): return block(Polygon([(x + r * math.cos(2 * math.pi * k / n), y + r * math.sin(2 * math.pi * k / n)) for k in range(n)]), a, b)
ground = [('Surroundings, ground', D['around'], '#E9E5D8'), ('Surroundings, roads', D['roads'], '#F8F6F0'), ('River park', D['riverpark'], '#A9B27A'), ('Base', D['base'], '#E2DCC0'), ('Gardens and green walks', Z['Gardens and green walks'], '#9DAA68'), ('Homes, land', Z['Homes'] + Z['Homes north'], '#DDB7A9'), ('Student homes, land', Z['Student homes, cafés below'], '#C98C7A'), ('Offices, land', Z['Offices, shops below'], '#EADFC6'), ('Labs, land', Z['Labs'], '#D5DCCB'), ('Old base, land', Z['Hangars and old base, public'], '#EADDB9'), ('University, land', Z['University'], '#E3D8B0'), ('Schools, land', Z['Schools'], '#EACBA8'), ('Fields', D['fields'], '#CFCB8C'),
    ('Greenhouses, land', D['ghground'], '#C9D9D0'), ('Train', B['train'], '#C9C2B6'), ('Lawns', D['lawns'], '#A5B36B'), ('Paths', D['paths'], '#F3E8CE'), ('Field lanes', B['fieldlanes'], '#E6DDBB'), ('Green walk', B['walks'], '#F0DFB9'), ('Brick lanes', B['lanes'], '#C98A6B'), ('Brick ground under the columns', D['brick'], '#CF9678'), ('Pavements', B['streetwalk'] + B['crosswalk'], '#F1E9D8'), ('New streets', B['street'], '#B3AAA2'), ('Cross streets', B['cross'], '#A79C94'), ('Squares', D['squares'], '#D9A58C'), ('River', D['river'], '#6E9DB5'), ('Water channels and pond', B['water'] + D['ponds'], '#6FA6C4'), ('Main street', B['main'], '#F1E7D2'), ('Main street, bikes', B['bikes'], '#992B2A'), ('Main street, cars', B['cars'], '#A79C94'), ('Main street, grass', B['grass'], '#A5B36B'), ('Main street, rails', B['rails'], '#4C4640')]
flats = [(n, flat(ps, -.06 * (len(ground) - i)), c) for i, (n, ps, c) in enumerate(ground) if ps]
kinds = {'home': 'Homes, buildings', 'student': 'Student homes, buildings', 'office': 'Offices, buildings', 'lab': 'Labs, buildings', 'uni': 'University, buildings', 'school': 'Schools, buildings'}
solids = {}                                                                                                                         # layer: ([(polygon, bottom, top)], colour)
for b in D['b']: solids.setdefault(kinds[b['k']], ([], '#FFFFFF'))[0].extend((g, z0, z1) for g in pol(b['p']) for z0, z1 in zip(b['z'], b['z'][1:]))                          # one solid per floor
solids['Old base, buildings'] = ([(g, 0, 7) for p in D['old'] for g in pol(p)], '#FFFFFF'); solids['Building on columns'] = ([(g, z0, z1) for g in pol(D['bridge']) for z0, z1 in zip(D['bridgez'], D['bridgez'][1:])], '#FFFFFF'); solids['Columns'] = ([(Polygon([(x + .75 * math.cos(math.pi * k / 8), y + .75 * math.sin(math.pi * k / 8)) for k in range(16)]), 0, D['colh']) for x, y in D['columns']], '#FFFFFF'); solids['Greenhouses'] = ([(g, 0, 9.5) for p in D['greenhouses'] for g in pol(p)], '#BBD9E2')
town = trimesh.util.concatenate([block(g, -1, min(f, 12) * F) for f, p in D['town'] for g in pol(p)])
ico = trimesh.creation.icosahedron(); ico.apply_scale(1 / np.linalg.norm(ico.vertices[0])); cr, tk = [], []
for i, (x, y, k) in enumerate(D['trees']): r = (2.9 if k == 1 else 3.4 if k else 2.4) * (.85 + (i * 37 % 30) / 100); h = 2.2 + r; cr.append(trimesh.Trimesh(ico.vertices * [r, r, r * 1.1] + [x, y, h + r * .45], ico.faces, process=False)); tk.append(cyl(x, y, .3, 0, h, 5))
more = [('Surroundings, buildings', town, '#F4F1EA'), ('Trees, crowns', trimesh.util.concatenate(cr), '#7C8E46'), ('Trees, trunks', trimesh.util.concatenate(tk), '#6B5232')]
rgb = lambda c: [int(c[i:i + 2], 16) for i in (1, 3, 5)] + [255]
GA_, GR_ = 4, 9.5                                                                      # greenhouses: walls 4 m, ridge along the length at 9.5 m (as the owner modelled them)
def gable(g): x0, y0, x1, y1 = g.bounds; ym = (y0 + y1) / 2; return x0, x1, [(y0, 0), (y1, 0), (y1, GA_), (ym, GR_), (y0, GA_)]
_block = block
def block(g, a, b):
    if b != GR_: return _block(g, a, b)
    x0, x1, q = gable(g); return trimesh.convex.convex_hull([(x, y, z) for x in (x0, x1) for y, z in q])
# Rhino
M = r3.File3dm(); M.Settings.ModelUnitSystem = r3.UnitSystem.Meters
def layer(n, c): l = r3.Layer(); l.Name = n; l.Color = tuple(rgb(c)); M.Layers.Add(l); return len(M.Layers) - 1
def attr(i): a = r3.ObjectAttributes(); a.LayerIndex = i; return a
def rmesh(m):
    q = r3.Mesh(); [q.Vertices.Add(*map(float, v)) for v in m.vertices]; [q.Faces.AddFace(*map(int, f)) for f in m.faces]; q.Normals.ComputeNormals(); return q
curve = lambda r, z: r3.Polyline([r3.Point3d(x, y, z) for x, y, *_ in r.coords]).ToNurbsCurve(); bad = 0
for n, (L, c) in solids.items():
    i = layer(n, c)
    for g, a, b in L:
        if n == 'Greenhouses':
            x0, x1, q = gable(g); c5 = r3.Polyline([r3.Point3d(x0, y, z) for y, z in q + q[:1]]).ToNurbsCurve()
            for h in (x1 - x0, x0 - x1):
                e = r3.Extrusion.Create(c5, h, True); z = e.GetBoundingBox(True)
                if abs(z.Min.X - x0) < .01 and abs(z.Max.X - x1) < .01: break
            else: bad += 1
            bad += not e.IsSolid; M.Objects.AddExtrusion(e, attr(i)); continue
        e = r3.Extrusion.Create(curve(g.exterior, a), b - a, True); [e.AddInnerProfile(curve(h, a)) for h in g.interiors]; z = e.GetBoundingBox(True); up = abs(z.Min.Z - a) < .01 and abs(z.Max.Z - b) < .01
        if not up: e = r3.Extrusion.Create(curve(g.exterior, a), a - b, True); [e.AddInnerProfile(curve(h, a)) for h in g.interiors]; z = e.GetBoundingBox(True); up = abs(z.Min.Z - a) < .01 and abs(z.Max.Z - b) < .01
        bad += not (up and e.IsSolid); M.Objects.AddExtrusion(e, attr(i))
for n, m, c in flats + more: M.Objects.AddMesh(rmesh(m), attr(layer(n, c)))
M.Write(f'{OUT}/{NAME}.3dm', 7)
# GLB (Y up inside, as the format asks) and DAE
mat = lambda n, c, a=255: trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(name=n, baseColorFactor=[LIN(v) for v in rgb(c)[:3]] + [a], metallicFactor=0, roughnessFactor=1, alphaMode='BLEND' if a < 255 else 'OPAQUE'))
LIN = lambda v: round(255 * (v / 255 / 12.92 if v <= 10 else ((v / 255 + .055) / 1.055) ** 2.4))                                 # GLB keeps colours linear, DAE does not
def scene(split):
    S = trimesh.Scene()
    for n, m, c in flats + more: m = m.copy(); m.visual = mat(n, c); S.add_geometry(m, node_name=n, geom_name=n)
    for n, (L, c) in solids.items():
        ms = [block(*q) for q in L]; ms = ms if split else [trimesh.util.concatenate(ms)]
        for k, m in enumerate(ms): m.unmerge_vertices(); m.visual = mat(n, c, 190 if n == 'Greenhouses' else 255); t = f'{n} {k + 1}' if split else n; S.add_geometry(m, node_name=t, geom_name=t)
    return S
S = scene(True); T = trimesh.transformations.rotation_matrix(-math.pi / 2, [1, 0, 0]); G = scene(True); G.apply_transform(T); G.export(f'{OUT}/{NAME}.glb'); LIN = lambda v: v; S = scene(False); d = trimesh.exchange.dae.export_collada(list(S.geometry.values())); d = d.replace(b'<up_axis>Y_UP</up_axis>', b'<up_axis>Z_UP</up_axis>').replace(b'<up_axis>', b'<unit name="meter" meter="1"/><up_axis>', 1)
import re; names = iter([n.replace('&', 'and') for n in S.geometry]); d = re.sub(rb'(<geometry id="geometry\d+" name=")[^"]*', lambda m: m[1] + next(names).encode(), d); names = list(S.geometry); d = re.sub(rb'<node id="node(\d+)" name="node\d+"', lambda m: b'<node id="node%s" name="%s"' % (m[1], names[int(m[1])].encode()), d)
open(f'{OUT}/{NAME}.dae', 'wb').write(d)
print('solids', {n: len(L) for n, (L, c) in solids.items()}, 'not closed in Rhino', bad, 'open blocks', sum(not trimesh.Trimesh(m.vertices, m.faces).is_watertight for L, c in solids.values() for q in L for m in [block(*q)]), 'triangles', sum(len(m.faces) for _, m, _ in flats + more), 'dae axis', b'Z_UP' in d)
