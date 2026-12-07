"""Exercise 2.2 · the section as PERSPEX + RED PRINTED LINES (owner, 7 Dec 2026: "with the laser we cut the perspex and on it the
section's outer line; the drawing that is the alternative we print in 3D in red, thin lines, one layer — and the same for the
details on the section, like windows").

Same line and band as section_plate.py (east-west at SECT_Y, looking north, buildings up to DEPTH m behind the line, trees up to
TREE_DEPTH m), same scale and vertical exaggeration as the small model.
  · perspex (laser SVG): CUT (red hairline) = the outer line of the whole section — ground strip, existing buildings, the
    alternative's buildings and trees; ENGRAVE (black) = the existing buildings' outlines and floor lines (3 m per floor, from the
    data), nearer ones hiding farther ones, plus a fine guide line where each red piece goes.
  · red print (STL, lying flat, one layer PRINT_T mm thick): the alternative only — each new building's outline, its floor lines
    and a SCHEMATIC window grid (one bay per 4 m: there is no window data), and the alternative's trees as outlines. Lines are
    OUT_W mm (outlines) and IN_W mm (floors / windows) wide so a 0.4 mm nozzle can print them. Each building is one connected
    piece; trees are separate small pieces.
Usage: python3 tools/ex22_pages/section_perspex.py data/ex22/frame_NW.json <sol.json> <occluders.json> <out dir> <name> [label]
  env MODEL · SECT_Y 4110205 · SCALE 2500 · SLAB 6 · VEXAG 1.5 · DEPTH 60 · TREE_DEPTH 35 · PRINT_T 0.8 · OUT_W 0.6 · IN_W 0.4
Writes <out>/perspex_<name>.svg, <out>/red_<name>.stl, <out>/red_<name>.svg (the same red lines, for checking) and a preview PNG.
Not part of the site or of the tests."""
import os, sys, json, struct
import numpy as np
import shapely
from shapely.geometry import Polygon, LineString, Point, box, MultiLineString
from shapely.ops import unary_union
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import west_design as wd

FRAME, SOL, OCCF, OUTD, NAME = sys.argv[1:6]; LABEL = sys.argv[6] if len(sys.argv) > 6 else NAME.upper()
E = lambda k, d: float(os.environ.get(k, d))
SCALE, SLAB, VEX, DEPTH, TDEP = E('SCALE', 2500), E('SLAB', 6), E('VEXAG', 1.5), E('DEPTH', 60), E('TREE_DEPTH', 35)
PT, OW, IW = E('PRINT_T', 0.8), E('OUT_W', 0.6), E('IN_W', 0.4)
X0, Y0, X1, Y1 = map(float, os.environ.get('MODEL', '441015,4109650,442265,4110900').split(','))
SY = E('SECT_Y', 4110205)
mmx = lambda x: (x - X0) * 1000 / SCALE; hz = lambda h: SLAB + h * 1000 / SCALE * VEX; W = mmx(X1)
FLH = 3.0 * 1000 / SCALE * VEX; BAY = 4.0 * 1000 / SCALE

D = wd.load(FRAME); SOLD = json.load(open(SOL))
old = [(list(q.exterior.coords), 0.0, (b.get('lv') or 1) * 3.0, False) for g, b in D['blds'] for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon']
old += [(o['r'], 0.0, o['z1'], False) for o in json.load(open(OCCF))]
new = [(s['r'], s.get('z0', 0.0), s['z1'], True) for s in SOLD if 'r' in s and 'tree' not in s and not s.get('flat')]
NEWP = unary_union([Polygon(r).buffer(0) for r, *_ in new]) if new else Polygon()
old = [o for o in old if not Polygon(o[0]).buffer(0).intersection(NEWP).area > 0.5 * max(Polygon(o[0]).buffer(0).area, 1)]
ZONE = box(X0, SY - 0.25, X1, SY + DEPTH)

items = []                                                          # (nearest northing, rect in mm, passage bottom, new?)
for r, z0, z1, isnew in old + new:
    p = Polygon(r).buffer(0)
    if p.is_empty or not p.intersects(ZONE): continue
    for q in getattr(p.intersection(ZONE), 'geoms', [p.intersection(ZONE)]):
        if q.geom_type != 'Polygon' or q.area < 0.1: continue
        b = q.bounds
        if b[2] - b[0] < 1.5: continue
        items.append((max(b[1], SY), box(mmx(b[0]), SLAB, mmx(b[2]), hz(z1)), hz(z0) if z0 > 0.1 else SLAB, isnew))
items.sort(key=lambda a: (a[0], -a[1].bounds[3]))

def tree(x, h, r):
    rc = max(1.1, r * 1000 / SCALE * 1.35); zt = max(hz(h), SLAB + 2.2 * rc + 1.2); zc = zt - rc * 0.95
    lobes = [(-0.45, 0, 0.62), (0.45, 0, 0.62), (0, 0.38, 0.6), (-0.25, -0.3, 0.5), (0.27, -0.28, 0.5)]
    crown = unary_union([Point(x + dx * rc, zc + dz * rc).buffer(rr * rc, 16) for dx, dz, rr in lobes])
    return crown, LineString([(x, SLAB), (x, zc - rc * 0.3)])
TREES = sorted([t for t in SOLD if 'tree' in t and SY <= t['tree'][1] <= SY + TDEP and X0 + 5 < t['tree'][0] < X1 - 5], key=lambda t: t['tree'][1])
TR = [(t['tree'][1], *tree(mmx(t['tree'][0]), t['h'], t['r'])) for t in TREES]

# ---- the perspex outline: everything that stands, plus the ground strip
SIL = unary_union([box(0, 0, W, SLAB)] + [it[1] for it in items]).buffer(0)      # trees are added below, only where seen

# ---- drawing, nearest first, each thing hides what stands behind it
eng, guide, red_out, red_in, cover, TVIS = [], [], [], [], Polygon(), []
evs = [(it[0], 'b', it) for it in items] + [(y, 't', (c, tr)) for y, c, tr in TR]
for y, kind, it in sorted(evs, key=lambda a: a[0]):
    if kind == 't':
        c, tr = it; red_out.append(c.exterior.difference(cover)); red_in.append(tr.difference(cover.union(c)))
        TVIS.append(c.union(tr.buffer(IW / 2 + 0.2, cap_style=2)).difference(cover)); cover = cover.union(c); continue
    _, rc, zb, isnew = it; x0, _, x1, z1 = rc.bounds
    outline = LineString([(x0, SLAB), (x0, z1), (x1, z1), (x1, SLAB)])
    floors, z = [], SLAB + FLH
    while z < z1 - 0.3 * FLH: floors.append(LineString([(x0, z), (x1, z)])); z += FLH
    if zb > SLAB + 0.1: floors.append(LineString([(x0, zb), (x1, zb)]))
    if isnew:
        n = max(1, round((x1 - x0) / BAY)); step = (x1 - x0) / n
        bays = [LineString([(x0 + i * step, max(zb, SLAB)), (x0 + i * step, z1)]) for i in range(1, n)] if step > 1.0 else []
        red_out.append(outline.union(LineString([(x0, SLAB), (x1, SLAB)])).difference(cover))
        red_in.append(MultiLineString(floors + bays).difference(cover))
        guide.append(outline.difference(cover))
    else:
        eng.append(MultiLineString([outline] + floors).difference(cover))
    cover = cover.union(rc)
SIL = unary_union([SIL] + TVIS).buffer(0.05).buffer(-0.05)
U = lambda L: unary_union([l for l in L if not l.is_empty]) if any(not l.is_empty for l in L) else LineString()
ENG, GUIDE, ROUT, RIN = U(eng), U(guide), U(red_out), U(red_in)
RED = unary_union([ROUT.buffer(OW / 2, cap_style=2, join_style=2), RIN.buffer(IW / 2, cap_style=2, join_style=2)]).buffer(0)
RED = RED.intersection(SIL.buffer(OW / 2)).buffer(0)

def polys(g): return [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and q.area > 0.02]
def lines_of(g):
    if g.is_empty: return []
    if g.geom_type == 'LineString': return [g]
    if g.geom_type == 'LinearRing': return [LineString(g.coords)]
    return [l for p in getattr(g, 'geoms', []) for l in lines_of(p)]

os.makedirs(OUTD, exist_ok=True)
zmax = SIL.bounds[3]; SW, SH = W + 20, zmax + 22
f = lambda c: (10 + c[0], 6 + zmax - c[1])
ring = lambda r: 'M' + 'L'.join('%.3f,%.3f' % f(c) for c in r.coords) + 'Z'
pl = lambda L: ' '.join('M' + 'L'.join('%.3f,%.3f' % f(c) for c in l.coords) for l in lines_of(L))
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="%.1fmm" height="%.1fmm" viewBox="0 0 %.2f %.2f">' % (SW, SH, SW, SH),
       '<g id="engrave_existing"><path d="%s" fill="none" stroke="#000" stroke-width="0.1"/></g>' % pl(ENG),
       '<g id="engrave_guide_red_pieces"><path d="%s" fill="none" stroke="#000" stroke-width="0.1"/></g>' % pl(GUIDE),
       '<g id="engrave_label"><text x="12" y="%.1f" font-family="IBM Plex Sans, Arial" font-size="3" fill="#000">%s · SECTION · 1:%d · heights x%.1f</text></g>' % (6 + zmax - 1.6, LABEL, SCALE, VEX),
       '<g id="cut"><path d="%s" fill="none" stroke="#f00" stroke-width="0.01"/></g>' % ' '.join(ring(r) for q in polys(SIL) for r in [q.exterior] + list(q.interiors)),
       '</svg>']
open(os.path.join(OUTD, 'perspex_%s.svg' % NAME), 'w').write('\n'.join(svg))
open(os.path.join(OUTD, 'red_%s.svg' % NAME), 'w').write('\n'.join([svg[0], '<path d="%s" fill="#992B2A"/>' % ' '.join(ring(r) for q in polys(RED) for r in [q.exterior] + list(q.interiors)), '</svg>']))

# ---- the red print: lying flat (x along the section, y = height in the section, z = 0..PRINT_T)
T = []
for q in polys(RED):
    for t in shapely.constrained_delaunay_triangles(q).geoms:
        a, b, c = [np.array(v) for v in t.exterior.coords[:3]]
        if (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) < 0: b, c = c, b
        T += [((a[0], a[1], PT), (b[0], b[1], PT), (c[0], c[1], PT)), ((a[0], a[1], 0), (c[0], c[1], 0), (b[0], b[1], 0))]
    for i, rr in enumerate([q.exterior] + list(q.interiors)):
        cs = list(rr.coords); ccw = rr.is_ccw if i == 0 else not rr.is_ccw
        for (ax, ay), (bx, by) in zip(cs, cs[1:]):
            if not ccw: (ax, ay), (bx, by) = (bx, by), (ax, ay)
            T += [((ax, ay, 0), (bx, by, 0), (bx, by, PT)), ((ax, ay, 0), (bx, by, PT), (ax, ay, PT))]
with open(os.path.join(OUTD, 'red_%s.stl' % NAME), 'wb') as fh:
    fh.write(('granada-atlas red section lines %s' % NAME).encode().ljust(80, b' ')); fh.write(struct.pack('<I', len(T)))
    for a, b, c in T:
        a, b, c = np.array(a), np.array(b), np.array(c); n = np.cross(b - a, c - a); l = np.linalg.norm(n) or 1
        fh.write(struct.pack('<12fH', *(n / l), *a, *b, *c, 0))

# ---- preview: clear perspex, engraved lines, red print on top
K = float(os.environ.get('PREVIEW_K', 6))
im = Image.new('RGB', (int(SW * K), int(SH * K)), (250, 250, 248)); d = ImageDraw.Draw(im)
P = lambda c: (f(c)[0] * K, f(c)[1] * K)
for q in polys(SIL):
    d.polygon([P(c) for c in q.exterior.coords], fill=(226, 234, 236), outline=(150, 165, 170))
    for h in q.interiors: d.polygon([P(c) for c in h.coords], fill=(250, 250, 248), outline=(150, 165, 170))
for l in lines_of(ENG): d.line([P(c) for c in l.coords], fill=(120, 130, 134), width=1)
mask = Image.new('L', im.size, 0); md = ImageDraw.Draw(mask)
for q in polys(RED):                                                 # each piece on its own, so holes never paint over a neighbour
    m1 = Image.new('L', im.size, 0); d1 = ImageDraw.Draw(m1); d1.polygon([P(c) for c in q.exterior.coords], fill=255)
    for h in q.interiors: d1.polygon([P(c) for c in h.coords], fill=0)
    mask.paste(255, (0, 0), m1)
im.paste((153, 43, 42), (0, 0), mask)
im.save(os.path.join(OUTD, 'perspex_%s.png' % NAME))
print('perspex %s: %.0f x %.1f mm · existing %d · new %d · trees %d · red pieces %d · thinnest gap check: %d triangles'
      % (NAME, W, zmax, sum(1 for i in items if not i[3]), sum(1 for i in items if i[3]), len(TR), len(polys(RED)), len(T)))
