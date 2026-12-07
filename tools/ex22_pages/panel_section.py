"""Exercise 2.2 · the clear panel and the section IN ONE LASER CUT, with the alternative PRINTED IN RED (owner, 7 Dec 2026: "with the
laser we cut the perspective and on top of it the outer line of the section; the drawing of the alternative we print in 3D in red,
thin lines, one layer; the same for the details on the section, like windows" — with a stencil photo and a sketch of the section's
outline running along the top of the panel: "I want this piece and the section with it cut at once").

One piece of clear sheet, laser cut:
  · the panel as panel_engrave.py made it (same size, same eye point: the perspective of the alternative falls on the model);
  · on its top edge the SECTION along the owner's east-west line (SECT_Y), drawn over the panel's own width (PANEL_X0–PANEL_X1),
    same scale and height exaggeration as the model: the buildings the line cuts and those up to DEPTH m behind it, nearer ones in
    front, and the alternative's trees up to TREE_DEPTH m behind it. The panel's top edge is the ground of the section.
  · the section's windows are NOT cut (owner, 7 Dec 2026: "a stencil we print on the 3D printer; don't cut the windows with the
    laser, print them in red").
Red 3D print, one layer (PRINT_T mm), lying flat: the panel's perspective lines of the alternative (RED_W mm wide) and the section
as a STENCIL — every building seen on the line solid with its windows open (one per floor of 3 m, from the data, and per 4 m bay:
the window grid is SCHEMATIC, no window data exists; only where a whole one fits on what is seen), the trees solid; the
buildings that stand there today only as their outline, RED_W mm wide (owner, 7 Dec 2026: "the ones that were buildings before:
outline only"). The stencil is
also written in two parts (existing / new buildings and trees) in case the existing ones are printed in another colour. It is laid
on the panel by the light engraved guide (group GUIDE; leave it off if not wanted). The print is wider than most beds, so it is also split in two halves.
Usage: python3 tools/ex22_pages/panel_section.py data/ex22/frame_NW.json <panel_<name>.svg> <sol.json> <occluders.json> <out> <name>
  env MODEL · PANEL_X0 441040 · PANEL_X1 442240 · SECT_Y 4110205 · SCALE 2500 · VEXAG 1.5 · DEPTH 60 · TREE_DEPTH 35
      PRINT_T 0.6 · RED_W 0.5 · WIN_W 0.8 · WIN_H 0.9 (mm)
Writes <out>/cut_<name>.svg (red hairline = cut, black = engrave, blue = alignment marks), red_<name>.stl (+ _left/_right halves)
and preview_<name>.png. Not part of the site or of the tests."""
import os, sys, re, json, struct
import numpy as np
import shapely
from shapely.geometry import Polygon, LineString, Point, box, MultiLineString
from shapely.ops import unary_union
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import west_design as wd

FRAME, PSVG, SOL, OCCF, OUTD, NAME = sys.argv[1:7]
E = lambda k, d: float(os.environ.get(k, d))
SCALE, VEX, DEPTH, TDEP = E('SCALE', 2500), E('VEXAG', 1.5), E('DEPTH', 60), E('TREE_DEPTH', 35)
PT, RW, WW, WH = E('PRINT_T', 0.6), E('RED_W', 0.5), E('WIN_W', 0.8), E('WIN_H', 0.9)
X0, Y0, X1, Y1 = map(float, os.environ.get('MODEL', '441015,4109650,442265,4110900').split(','))
PX0, PX1, SY = E('PANEL_X0', 441040), E('PANEL_X1', 442240), E('SECT_Y', 4110205)

# ---- the panel as engraved before: its size, its lines (now printed red) and its alignment marks
S = open(PSVG).read()
PW, PH = map(float, re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', S).groups())
def grp(gid):
    m = re.search(r'<g id="%s"[^>]*>(.*?)</g>' % gid, S, re.S)
    out = []
    for d in re.findall(r'd="([^"]+)"', m.group(1) if m else ''):
        for sub in re.split(r'(?=M)', d.replace(',', ' ')):
            nums = [float(v) for v in re.findall(r'-?[\d.]+', sub)]
            pts = [(nums[i], PH - nums[i + 1]) for i in range(0, len(nums) - 1, 2)]     # z up from the panel's bottom
            if len(pts) > 1: out.append(LineString(pts))
    return out
PERSP, MARKS = grp('ENGRAVE'), grp('MARKS')

# ---- the section, standing on the panel's top edge
sx = lambda x: (x - PX0) * 1000 / SCALE; hz = lambda h: PH + h * 1000 / SCALE * VEX
FLH = 3.0 * 1000 / SCALE * VEX; BAY = 4.0 * 1000 / SCALE
D = wd.load(FRAME); SOLD = json.load(open(SOL))
old = [(list(q.exterior.coords), 0.0, (b.get('lv') or 1) * 3.0, False) for g, b in D['blds'] for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon']
old += [(o['r'], 0.0, o['z1'], False) for o in json.load(open(OCCF))]
new = [(s['r'], s.get('z0', 0.0), s['z1'], True) for s in SOLD if 'r' in s and 'tree' not in s and not s.get('flat')]
NEWP = unary_union([Polygon(r).buffer(0) for r, *_ in new]) if new else Polygon()
old = [o for o in old if not Polygon(o[0]).buffer(0).intersection(NEWP).area > 0.5 * max(Polygon(o[0]).buffer(0).area, 1)]   # replaced
ZONE = box(PX0, SY - 0.25, PX1, SY + DEPTH)
items = []
for r, z0, z1, isnew in old + new:
    p = Polygon(r).buffer(0)
    if p.is_empty or not p.intersects(ZONE): continue
    for q in getattr(p.intersection(ZONE), 'geoms', [p.intersection(ZONE)]):
        if q.geom_type != 'Polygon' or q.area < 0.1: continue
        b = q.bounds
        if b[2] - b[0] < 1.5: continue
        items.append((max(b[1], SY), box(sx(b[0]), PH - 0.01, sx(b[2]), hz(z1)), isnew))

def tree(x, h, r):
    rc = max(1.1, r * 1000 / SCALE * 1.35); zt = max(hz(h), PH + 2.2 * rc + 1.2); zc = zt - rc * 0.95
    lobes = [(-0.45, 0, 0.62), (0.45, 0, 0.62), (0, 0.38, 0.6), (-0.25, -0.3, 0.5), (0.27, -0.28, 0.5)]
    return unary_union([Point(x + dx * rc, zc + dz * rc).buffer(rr * rc, 16) for dx, dz, rr in lobes]), LineString([(x, PH), (x, zc - rc * 0.3)])
TR = [(t['tree'][1], *tree(sx(t['tree'][0]), t['h'], t['r'])) for t in SOLD
      if 'tree' in t and SY <= t['tree'][1] <= SY + TDEP and PX0 + 5 < t['tree'][0] < PX1 - 5]

body, holes, red_l, cover, ST_OLD, ST_NEW, ST_TREE = [box(0, 0, PW, PH)], [], [], Polygon(), [], [], []
evs = sorted([(it[0], 'b', it) for it in items] + [(y, 't', (c, tr)) for y, c, tr in TR], key=lambda a: a[0])
for y, kind, it in evs:
    if kind == 't':
        c, tr = it; vis = c.union(tr.buffer(RW / 2 + 0.25, cap_style=2)).difference(cover)
        if not vis.is_empty: body.append(vis); ST_TREE.append(vis)
        cover = cover.union(c); continue
    _, rc, isnew = it; x0, _, x1, z1 = rc.bounds; vis = rc.difference(cover)
    if vis.is_empty: continue
    body.append(vis); inner = vis.buffer(-0.45); hb = []
    nb = max(1, round((x1 - x0) / BAY)); step = (x1 - x0) / nb
    z = PH
    while z + FLH <= z1 + 0.01:                                   # one opening per floor and per bay where a whole one fits
        for i in range(nb):
            cx, cz = x0 + (i + 0.5) * step, z + FLH * 0.55
            w = box(cx - WW / 2, cz - WH / 2, cx + WW / 2, cz + WH / 2)
            if step >= WW + 0.7 and w.within(inner): holes.append(w); hb.append(w)
        z += FLH
    if isnew: ST_NEW.append(vis.difference(unary_union(hb)) if hb else vis)
    else: ST_OLD.append(vis); holes[len(holes) - len(hb):] = []    # existing: outline only (owner, 7 Dec)
    if False:
        h = RW / 2; ls = [LineString([(x0 + h, PH), (x0 + h, z1 - h), (x1 - h, z1 - h), (x1 - h, PH)])]
        zz = PH + FLH
        while zz < z1 - 0.3 * FLH: ls.append(LineString([(x0, zz), (x1, zz)])); zz += FLH
        red_l.append(MultiLineString(ls).difference(cover))
    cover = cover.union(rc)
BODY = unary_union(body).buffer(0.05).buffer(-0.05)
BODY = BODY.intersection(box(0, -1, PW, 1e3))
PIECE = BODY                                          # owner, 7 Dec: the windows are not laser cut — the printed stencil has them

def lines_of(g):
    if g.is_empty: return []
    if g.geom_type == 'LineString': return [g]
    if g.geom_type == 'LinearRing': return [LineString(g.coords)]
    return [l for p in getattr(g, 'geoms', []) for l in lines_of(p)]
def polys(g): return [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and q.area > 0.02]
SECT_RED = [l for g in red_l for l in lines_of(g)]
RED = unary_union([l.buffer(RW / 2, cap_style=1, join_style=1, resolution=4) for l in PERSP + SECT_RED]).buffer(0)
RED = unary_union([q for q in polys(RED.intersection(box(0, 0, PW, PH)))])   # the perspective lines, on the panel
# the section as a STENCIL, printed in one layer: every building seen on the line solid, its windows open; the trees solid
SECT = box(-1, PH, PW + 1, 1e3)
STN = unary_union(ST_NEW + ST_TREE).buffer(0).intersection(SECT)
_so = unary_union(ST_OLD).buffer(0.05).buffer(-0.05).intersection(SECT)          # the buildings that stand there today: their outline only
STO = _so.difference(_so.buffer(-RW)).difference(STN.buffer(0.01)).buffer(0)
STENCIL = unary_union([STO, STN]).buffer(0)
RED = unary_union([RED, STENCIL]).buffer(0)

os.makedirs(OUTD, exist_ok=True)
TOP = BODY.bounds[3]; SH = TOP
f = lambda c: (c[0], TOP - c[1])
ring = lambda r: 'M' + 'L'.join('%.3f %.3f' % f(c) for c in r.coords) + 'Z'
pl = lambda L: ''.join('<path d="M%s"/>' % 'L'.join('%.3f %.3f' % f(c) for c in l.coords) for l in L)
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="%.1fmm" height="%.1fmm" viewBox="0 0 %.3f %.3f">' % (PW, SH, PW, SH),
       '<g id="CUT" fill="none" stroke="#FF0000" stroke-width="0.01">' + ''.join('<path d="%s"/>' % ring(r) for q in polys(PIECE) for r in [q.exterior] + list(q.interiors)) + '</g>',
       '<g id="MARKS" fill="none" stroke="#0000FF" stroke-width="0.1">' + pl(MARKS) + '</g>',
       '<g id="GUIDE" fill="none" stroke="#000000" stroke-width="0.1">' + pl([LineString(q.exterior.coords) for q in polys(RED)]) + '</g>',
       '</svg>']
open(os.path.join(OUTD, 'cut_%s.svg' % NAME), 'w').write('\n'.join(svg))

def stl(path, g):
    T = []
    for q in polys(g):
        for t in shapely.constrained_delaunay_triangles(q).geoms:
            a, b, c = [np.array(v) for v in t.exterior.coords[:3]]
            if (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) < 0: b, c = c, b
            T += [((a[0], a[1], PT), (b[0], b[1], PT), (c[0], c[1], PT)), ((a[0], a[1], 0), (c[0], c[1], 0), (b[0], b[1], 0))]
        for i, rr in enumerate([q.exterior] + list(q.interiors)):
            cs = list(rr.coords); ccw = rr.is_ccw if i == 0 else not rr.is_ccw
            for (ax, ay), (bx, by) in zip(cs, cs[1:]):
                if not ccw: (ax, ay), (bx, by) = (bx, by), (ax, ay)
                T += [((ax, ay, 0), (bx, by, 0), (bx, by, PT)), ((ax, ay, 0), (bx, by, PT), (ax, ay, PT))]
    with open(path, 'wb') as fh:
        fh.write(('granada-atlas red lines %s' % NAME).encode().ljust(80, b' ')); fh.write(struct.pack('<I', len(T)))
        for a, b, c in T:
            a, b, c = np.array(a), np.array(b), np.array(c); n = np.cross(b - a, c - a); l = np.linalg.norm(n) or 1
            fh.write(struct.pack('<12fH', *(n / l), *a, *b, *c, 0))
    return len(T)
nT = stl(os.path.join(OUTD, 'red_%s.stl' % NAME), RED)
stl(os.path.join(OUTD, 'red_%s_left.stl' % NAME), RED.intersection(box(-1, -1, PW / 2, 1e3)))
stl(os.path.join(OUTD, 'red_%s_right.stl' % NAME), RED.intersection(box(PW / 2, -1, PW + 1, 1e3)))
for part, g in (('existing', STO), ('new', STN)):                    # the same stencil in two parts, if the existing go in another colour
    for side, bx in (('left', box(-1, -1, PW / 2, 1e3)), ('right', box(PW / 2, -1, PW + 1, 1e3))):
        stl(os.path.join(OUTD, 'stencil_%s_%s_%s.stl' % (part, NAME, side)), g.intersection(bx))

K = float(os.environ.get('PREVIEW_K', 4))
im = Image.new('RGB', (int(PW * K) + 40, int(SH * K) + 40), (250, 250, 248))
P = lambda c: (20 + c[0] * K, 20 + (TOP - c[1]) * K)
def fill(g, col, holecol):
    m = Image.new('L', im.size, 0)
    for q in polys(g):
        m1 = Image.new('L', im.size, 0); d1 = ImageDraw.Draw(m1); d1.polygon([P(c) for c in q.exterior.coords], fill=255)
        for h in q.interiors: d1.polygon([P(c) for c in h.coords], fill=0)
        m.paste(255, (0, 0), m1)
    im.paste(col, (0, 0), m)
fill(PIECE, (222, 232, 236), None)
d = ImageDraw.Draw(im)
for q in polys(PIECE):
    d.line([P(c) for c in q.exterior.coords], fill=(120, 140, 150), width=1)
fill(RED, (153, 43, 42), None)
im.save(os.path.join(OUTD, 'preview_%s.png' % NAME))
print('%s: piece %.0f x %.1f mm (panel %.0f, section up to %.1f mm above it) · %d printed window openings · red: %d pieces, %d triangles'
      % (NAME, PW, TOP, PH, TOP - PH, len(holes), len(polys(RED)), nT))
