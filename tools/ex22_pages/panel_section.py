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
Writes one folder <out>/<name>/: laser_panel.dxf and .svg (CUT red, MARKS blue, GUIDE black), print_section_part1/2.stl (each half fits a 256 mm bed — BED — cut where the least material crosses), print_perspective.stl
(one print; turned on the bed when it would not fit straight), preview.png. Not part of the site or of the tests."""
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

def lines_of(g):
    if g.is_empty: return []
    if g.geom_type == 'LineString': return [g]
    if g.geom_type == 'LinearRing': return [LineString(g.coords)]
    return [l for p in getattr(g, 'geoms', []) for l in lines_of(p)]
def polys(g): return [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and q.area > 0.02]
DW = E('DETAIL_W', 0.4); WOW, WOH = E('WIN_OUT_W', 1.0), E('WIN_OUT_H', 1.1)      # detail lines and a window's outer size, mm
body, sect_l, cover, cover_b, cover_t, NWIN = [box(0, 0, PW, PH)], [], Polygon(), Polygon(), Polygon(), 0
def ring_lines(g, inset):
    g = g.buffer(-inset, join_style=2)
    return [LineString(r.coords) for q in polys(g) for r in [q.exterior] + list(q.interiors)]
evs = sorted([(it[0], 'b', it) for it in items] + [(y, 't', (c, tr)) for y, c, tr in TR], key=lambda a: a[0])
for y, kind, it in evs:
    if kind == 't':                                               # a tree: the outline of its crown and its trunk, down to the ground line
        c, tr = it; vc = c.difference(cover)
        if not vc.is_empty:
            body.append(vc.union(tr.buffer(RW / 2 + 0.05, cap_style=2).difference(cover)))
            sect_l += [(l, RW) for l in ring_lines(vc, RW / 2)] + [(l, RW) for l in lines_of(tr.difference(cover.union(c.buffer(-RW))))]
        cover = cover.union(c); cover_t = cover_t.union(c); continue
    _, rc, isnew = it; x0, _, x1, z1 = rc.bounds; vis = rc.difference(cover)
    if vis.is_empty: cover = cover.union(rc); cover_b = cover_b.union(rc); continue
    body.append(vis); sect_l += [(l, RW) for l in ring_lines(vis, RW / 2)]
    if isnew:                                                     # windows: a sill line per floor carrying one window per 4 m bay
        # a tree in front no longer takes whole windows away: they are tested against the buildings in front only and then
        # trimmed where a crown passes (the crown's outline holds the cut ends) — owner, 7 Dec: "why are the windows chopped?"
        vb = rc.difference(cover_b); inner, fit = vb.buffer(-RW / 2), vb.buffer(-RW * 0.9); trim = cover_t.buffer(RW * 0.2)
        nb = max(1, round((x1 - x0) / BAY)); step = (x1 - x0) / nb; z = PH
        while z + FLH <= z1 + 0.01:
            zs = z + FLH * 0.18
            sill = LineString([(x0, zs), (x1, zs)]).intersection(inner)
            for l in lines_of(sill.difference(trim)): sect_l.append((l, DW))
            for i in range(nb):
                cx = x0 + (i + 0.5) * step
                w = box(cx - WOW / 2, zs, cx + WOW / 2, zs + WOH)
                if step >= WOW + 0.4 and w.within(fit.buffer(0.01)):
                    for l in lines_of(LineString(w.exterior.coords).difference(trim)): sect_l.append((l, DW))
                    NWIN += 1
            z += FLH
    cover = cover.union(rc); cover_b = cover_b.union(rc)
sect_l.append((LineString([(0, PH - RW / 2), (PW, PH - RW / 2)]), RW))     # the ground line, just on the panel: it holds the section together
BODY = unary_union(body).buffer(0.05).buffer(-0.05)
BODY = BODY.intersection(box(0, -1, PW, 1e3))
PIECE = unary_union([Polygon(q.exterior, [h for h in q.interiors if Polygon(h).area > 20]) for q in getattr(BODY, 'geoms', [BODY])
                     if q.geom_type == 'Polygon'])        # owner, 7 Dec: nothing but the outline is cut — small gaps closed in between trees and buildings are filled

PERS_R = unary_union([l.buffer(RW / 2, cap_style=1, join_style=1, resolution=4) for l in PERSP]).buffer(0)
PERS_R = unary_union([q for q in polys(PERS_R.intersection(box(0, 0, PW, PH - RW - 0.3)))])   # the perspective lines, on the panel
# the section, all in outline (owner, 7 Dec 2026: "everything outline only, with details, windows, joined so that no window falls
# off: I want to lift it and glue it as one piece") — every line touches the next, the ground line carries them all
SECT_R = unary_union([l.buffer(w / 2 + 0.01, cap_style=2, join_style=2) for l, w in sect_l]).buffer(0)
SECT_R = SECT_R.intersection(BODY).intersection(box(-1, PH - RW, PW + 1, 1e3)).buffer(0)
_parts = sorted(polys(SECT_R), key=lambda q: -q.area)
LOOSE = len(_parts) - 1
SECT_R = _parts[0] if _parts else Polygon()                       # one piece: anything not joined to it is left out (counted)
RED = unary_union([PERS_R, SECT_R]).buffer(0)
OUTD = os.path.join(OUTD, NAME); os.makedirs(OUTD, exist_ok=True)     # one tidy folder per alternative
TOP = BODY.bounds[3]; SH = TOP
f = lambda c: (c[0], TOP - c[1])
ring = lambda r: 'M' + 'L'.join('%.3f %.3f' % f(c) for c in r.coords) + 'Z'
pl = lambda L: ''.join('<path d="M%s"/>' % 'L'.join('%.3f %.3f' % f(c) for c in l.coords) for l in L)
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="%.1fmm" height="%.1fmm" viewBox="0 0 %.3f %.3f">' % (PW, SH, PW, SH),
       '<g id="CUT" fill="none" stroke="#FF0000" stroke-width="0.01">' + ''.join('<path d="%s"/>' % ring(r) for q in polys(PIECE) for r in [q.exterior] + list(q.interiors)) + '</g>',
       '<g id="MARKS" fill="none" stroke="#0000FF" stroke-width="0.1">' + pl(MARKS) + '</g>',
       '<g id="GUIDE" fill="none" stroke="#000000" stroke-width="0.1">' + pl([LineString(q.exterior.coords) for q in polys(RED)]) + '</g>',
       '</svg>']
open(os.path.join(OUTD, 'laser_panel.svg'), 'w').write('\n'.join(svg))
try:                                                                  # the same laser file as DXF (mm, y up): layers CUT, MARKS, GUIDE
    import ezdxf
    doc = ezdxf.new('R2010', units=4); msp = doc.modelspace()
    for nm, col in (('CUT', 1), ('MARKS', 5), ('GUIDE', 7)): doc.layers.add(nm, color=col)
    for q in polys(PIECE):
        for r in [q.exterior] + list(q.interiors): msp.add_lwpolyline(list(r.coords)[:-1], close=True, dxfattribs={'layer': 'CUT'})
    for l in MARKS: msp.add_lwpolyline(list(l.coords), dxfattribs={'layer': 'MARKS'})
    for q in polys(RED): msp.add_lwpolyline(list(q.exterior.coords)[:-1], close=True, dxfattribs={'layer': 'GUIDE'})
    doc.saveas(os.path.join(OUTD, 'laser_panel.dxf'))
except ImportError:
    print('ezdxf not installed: no DXF written')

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
BED = E('BED', 256)                                                 # Bambu Lab A1: 256 x 256 mm
def split_x(g):
    """where to cut a 480 mm print in two so both halves fit the bed: the place in the middle band crossing the least material"""
    lo, hi = PW - BED + 4, BED - 4
    xs = np.arange(lo, hi, 0.25)
    return min(xs, key=lambda x: (round(g.intersection(box(x - 0.3, -1, x + 0.3, 1e3)).area, 2), abs(x - PW / 2)))
XS = split_x(SECT_R)
nT = stl(os.path.join(OUTD, 'print_section_part1.stl'), SECT_R.intersection(box(-1, -1, XS, 1e3)))
nT += stl(os.path.join(OUTD, 'print_section_part2.stl'), SECT_R.intersection(box(XS, -1, PW + 1, 1e3)))
# the perspective in ONE print (owner, 7 Dec 2026): it fits the bed as it is, or turned until it does
from shapely import affinity
PR, ROT = PERS_R, 0.0
if max(PR.bounds[2] - PR.bounds[0], PR.bounds[3] - PR.bounds[1]) > BED - 2:
    def _ext(a): b_ = affinity.rotate(PERS_R, a, origin='centroid').bounds; return max(b_[2] - b_[0], b_[3] - b_[1])
    _ok = [a for a in np.arange(0.5, 90, 0.5) if _ext(a) <= BED - 4]          # the smallest turn that fits
    ROT = float(_ok[0] if _ok else min(np.arange(0, 90, 0.5), key=_ext)); PR = affinity.rotate(PERS_R, ROT, origin='centroid')
PR = affinity.translate(PR, -PR.bounds[0], -PR.bounds[1])
nT += stl(os.path.join(OUTD, 'print_perspective.stl'), PR)
for f_ in os.listdir(OUTD):                                         # each half must fit the bed
    if f_.endswith('.stl'):
        d_ = np.frombuffer(open(os.path.join(OUTD, f_), 'rb').read()[84:], dtype=np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]))['v'].reshape(-1, 3)
        ext = d_.max(0) - d_.min(0); assert ext[0] <= BED and ext[1] <= BED, (f_, ext)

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
im.save(os.path.join(OUTD, 'preview.png'))
print('%s: section split at %.1f mm, perspective one print turned %.1f° · piece %.0f x %.1f mm (panel %.0f, section up to %.1f mm above it) · section: one piece, %d windows, %d loose bits left out · perspective: %d pieces · %d triangles'
      % (NAME, XS, ROT, PW, TOP, PH, TOP - PH, NWIN, LOOSE, len(polys(PERS_R)), nT))
