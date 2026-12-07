"""Exercise 2.2 · a LAYERED section piece for the small 1:2500 model (owner, 7 Dec 2026, after the single section plates: "like
this" — a photo of laser-cut layered city silhouettes standing in a slotted base; used for the idea of depth layers only).

Along the same east-west line as section_plate.py, looking north, the city is cut into depth bands. Each band becomes one thin
plate: the ground strip plus the silhouettes of the buildings (and trees) standing in that band, with engraved detail — every
building's outline and its floor lines (3 m per floor, from the data); the alternative's NEW buildings also carry a SCHEMATIC
window pattern so they read apart from the existing city (no window data exists — the pattern is a graphic, not a survey).
The plates stand one behind the other in a base with slots; the spacing between plates is compressed (it is not to scale), the
heights are (with the model's vertical exaggeration).

Usage: python3 tools/ex22_pages/layered_section.py data/ex22/frame_NW.json <sol.json> <occluders.json> <out dir> <name> [label]
  env MODEL · SECT_Y 4110205 · SCALE 2500 · VEXAG 1.5 · GROUND 4 (mm strip) · THICK 3 (material, mm) · GAP 7 (mm between plates)
      BANDS "0,40,100,200" (m behind the line: plate 1 = the cut itself, then one plate per band)
Writes <out>/layers_<name>.svg (laser: red hairline = cut, black = engrave; plates + base laid out flat, mm units),
       <out>/layers_<name>.stl (the assembled piece, engraving as 0.4 mm grooves for 3D printing) and a preview PNG.
Not part of the site or of the tests."""
import os, sys, json, struct
import numpy as np
import shapely
from shapely.geometry import Polygon, LineString, Point, box, MultiLineString
from shapely.ops import unary_union
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import west_design as wd

FRAME, SOL, OCCF, OUTD, NAME = sys.argv[1:6]; LABEL = sys.argv[6] if len(sys.argv) > 6 else NAME.upper()
E = lambda k, d: float(os.environ.get(k, d))
SCALE, VEX, GROUND, THICK, GAP = E('SCALE', 2500), E('VEXAG', 1.5), E('GROUND', 4), E('THICK', 3), E('GAP', 7)
X0, Y0, X1, Y1 = map(float, os.environ.get('MODEL', '441015,4109650,442265,4110900').split(','))
SY = E('SECT_Y', 4110205); BANDS = [float(b) for b in os.environ.get('BANDS', '0,40,100,200').split(',')]
mmx = lambda x: (x - X0) * 1000 / SCALE; hz = lambda h: GROUND + h * 1000 / SCALE * VEX; W = mmx(X1)
FLH = 3.0 * 1000 / SCALE * VEX                                       # one floor (3 m) in mm
TAB = THICK                                                         # tabs go through the base (same material)

D = wd.load(FRAME); SOLD = json.load(open(SOL))
old = [(list(q.exterior.coords), 0.0, (b.get('lv') or 1) * 3.0, False) for g, b in D['blds'] for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon']
old += [(o['r'], 0.0, o['z1'], False) for o in json.load(open(OCCF))]
new = [(s['r'], s.get('z0', 0.0), s['z1'], True) for s in SOLD if 'r' in s and 'tree' not in s and not s.get('flat')]
NEWP = unary_union([Polygon(r).buffer(0) for r, *_ in new]) if new else Polygon()
old = [o for o in old if not Polygon(o[0]).buffer(0).intersection(NEWP).area > 0.5 * max(Polygon(o[0]).buffer(0).area, 1)]   # replaced
TREES = [t for t in SOLD if 'tree' in t and X0 + 5 < t['tree'][0] < X1 - 5]

def tree(x, h, r):
    rc = max(1.0, r * 1000 / SCALE * 1.35); zt = max(hz(h), GROUND + 2.2 * rc + 1.2); zc = zt - rc * 0.95
    lobes = [(-0.45, 0, 0.62), (0.45, 0, 0.62), (0, 0.38, 0.6), (-0.25, -0.3, 0.5), (0.27, -0.28, 0.5)]
    crown = unary_union([Point(x + dx * rc, zc + dz * rc).buffer(rr * rc, 14) for dx, dz, rr in lobes])
    return unary_union([crown, box(x - 0.4, GROUND - 0.01, x + 0.4, zc)])

def layer(lo, hi, cut):
    """one plate: (silhouette polygon, engrave lines) for what stands between lo and hi m behind the line (cut: on the line)"""
    if cut: zone = LineString([(X0, SY), (X1, SY)]).buffer(0.25)
    else: zone = box(X0, SY + lo, X1, SY + hi)
    items = []                                                      # (nearest y, rect, z0, new?)
    for r, z0, z1, isnew in old + new:
        p = Polygon(r).buffer(0)
        if p.is_empty or not p.intersects(zone): continue
        for q in getattr(p.intersection(zone), 'geoms', [p.intersection(zone)]):
            if q.geom_type != 'Polygon' or q.area < (0.1 if cut else 4): continue
            b = q.bounds
            if b[2] - b[0] < 1.5: continue
            items.append((b[1], box(mmx(b[0]), GROUND, mmx(b[2]), hz(z1)), hz(z0) if z0 > 0.1 else GROUND, isnew))
    a, b = (-6, 6) if cut else (max(lo, 6), hi)                     # trees within 6 m of the line stand on the cut plate
    trs = [t for t in TREES if SY + a <= t['tree'][1] < SY + b]
    TP = [(t['tree'][1], tree(mmx(t['tree'][0]), t['h'], t['r'])) for t in trs]
    ground = box(0, 0, W, GROUND)
    sil = unary_union([ground] + [it[1] for it in items] + [p for _, p in TP]).buffer(0)
    # engraving, nearest first: each building's outline, floors, passage, windows (new only), clipped by what stands in front
    lines, cover = [], Polygon()
    for y, t in sorted(TP, key=lambda a: a[0]):
        lines.append(t.boundary.difference(cover)); cover = cover.union(t)
    for y, rc, zb, isnew in sorted(items, key=lambda a: a[0]):
        x0, _, x1, z1 = rc.bounds; ls = [LineString([(x0, GROUND), (x0, z1), (x1, z1), (x1, GROUND)])]
        z = GROUND + FLH
        while z < z1 - 0.3 * FLH: ls.append(LineString([(x0, z), (x1, z)])); z += FLH
        if zb > GROUND + 0.1: ls.append(LineString([(x0 + 0.3, zb), (x1 - 0.3, zb)]))
        if isnew:                                                   # schematic windows: one per 4 m, one per floor
            step = 4.0 * 1000 / SCALE; n = max(1, int((x1 - x0 - 0.4) / step)); off = (x1 - x0 - n * step) / 2
            z = max(GROUND, zb)
            while z + FLH <= z1 + 0.01:
                for i in range(n):
                    wx = x0 + off + i * step + step * 0.3
                    ls.append(box(wx, z + FLH * 0.3, wx + step * 0.4, z + FLH * 0.75).exterior)
                z += FLH
        lines.append(MultiLineString(ls).difference(cover)); cover = cover.union(rc)
    eng = unary_union([l for l in lines if not l.is_empty])
    return sil, eng, len(items), len(TP)

LAY = [layer(0, 0, True)] + [layer(BANDS[i], BANDS[i + 1], False) for i in range(len(BANDS) - 1)]
# tabs under every plate (through the base), and the base with matching slots
TABX = [W * 0.12, W * 0.5, W * 0.88]; TW = 30
tabs = unary_union([box(x - TW / 2, -TAB, x + TW / 2, 0.01) for x in TABX])
LAY = [(unary_union([s, tabs]).buffer(0), e, ni, nt) for s, e, ni, nt in LAY]
BD = 8 + len(LAY) * (THICK + GAP) + 6                                # base depth (y), mm
slots = [box(x - TW / 2 - 0.1, 8 + i * (THICK + GAP) - 0.1, x + TW / 2 + 0.1, 8 + i * (THICK + GAP) + THICK + 0.1)
         for i in range(len(LAY)) for x in TABX]
BASE = box(-6, 0, W + 6, BD).difference(unary_union(slots))

def polys(g): return [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and q.area > 0.01]
def lines_of(g):
    if g.is_empty: return []
    if g.geom_type == 'LineString': return [g]
    if g.geom_type == 'LinearRing': return [LineString(g.coords)]
    return [l for p in getattr(g, 'geoms', []) for l in lines_of(p)]

os.makedirs(OUTD, exist_ok=True)
# ---- SVG for the laser: plates stacked on the sheet, then the base
sheet, yoff = [], 4.0
for i, (s, e, ni, nt) in enumerate(LAY):
    h = s.bounds[3] + TAB; sheet.append((s, e, yoff + s.bounds[3], 'plate %d' % (i + 1))); yoff += h + 4
SH = yoff + BD + 4; SW = W + 20
out = ['<svg xmlns="http://www.w3.org/2000/svg" width="%.1fmm" height="%.1fmm" viewBox="0 0 %.2f %.2f">' % (SW, SH, SW, SH)]
def path(ring, f): return 'M' + 'L'.join('%.3f,%.3f' % f(c) for c in ring.coords) + 'Z'
for s, e, top, lab in sheet:
    f = lambda c, top=top: (10 + c[0], top - c[1])
    out.append('<g id="%s"><path d="%s" fill="none" stroke="#000" stroke-width="0.1"/>' % (lab.replace(' ', '_') + '_engrave',
               ' '.join('M' + 'L'.join('%.3f,%.3f' % f(c) for c in l.coords) for l in lines_of(e))))
    out.append('<path d="%s" fill="none" stroke="#f00" stroke-width="0.01"/></g>' % ' '.join(path(r, f) for q in polys(s) for r in [q.exterior] + list(q.interiors)))
fb = lambda c: (10 + c[0], yoff + c[1])
out.append('<g id="base"><path d="%s" fill="none" stroke="#f00" stroke-width="0.01"/>' % ' '.join(path(r, fb) for q in polys(BASE) for r in [q.exterior] + list(q.interiors)))
out.append('<text x="%.1f" y="%.1f" font-family="IBM Plex Sans, Arial" font-size="3.2" fill="#000">%s · SECTION LAYERS · 1:%d · heights ×%.1f · windows schematic</text></g>'
           % (16, yoff + BD - 2.2, LABEL, SCALE, VEX))
out.append('</svg>'); open(os.path.join(OUTD, 'layers_%s.svg' % NAME), 'w').write('\n'.join(out))

# ---- STL: plates standing in the base, engraving as 0.4 mm grooves on the south face
def tri(q):
    for t in shapely.constrained_delaunay_triangles(q).geoms:
        a, b, c = [np.array(v) for v in t.exterior.coords[:3]]
        if (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) < 0: b, c = c, b
        yield a, b, c
def extrude(q, d0, d1, M):
    """q in a 2D (u, v) plane, extruded along w from d0 to d1; M(u, v, w) → (x, y, z). Outward normals for a right-handed M."""
    out = []
    for a, b, c in tri(q): out += [(M(*a, d0), M(*c, d0), M(*b, d0)), (M(*a, d1), M(*b, d1), M(*c, d1))]
    for i, ring in enumerate([q.exterior] + list(q.interiors)):
        cs = list(ring.coords); ccw = ring.is_ccw if i == 0 else not ring.is_ccw
        for (au, av), (bu, bv) in zip(cs, cs[1:]):
            if not ccw: (au, av), (bu, bv) = (bu, bv), (au, av)
            out += [(M(au, av, d0), M(bu, bv, d0), M(bu, bv, d1)), (M(au, av, d0), M(bu, bv, d1), M(au, av, d1))]
    return out
T = []
Mb = lambda u, v, w: (u, v, w - THICK)                               # base: (x, y) plane, z from -THICK to 0
for q in polys(BASE): T += extrude(q, 0, THICK, Mb)
for i, (s, e, ni, nt) in enumerate(LAY):
    y0 = 8 + i * (THICK + GAP); Mp = lambda u, v, w, y0=y0: (u, y0 + w, v)   # plate: (x, z) plane, y = depth (left-handed → flip)
    front = s.difference(unary_union([l.buffer(0.15, cap_style=2) for l in lines_of(e)]) if not e.is_empty else Polygon()).buffer(0)
    for q in polys(s): T += [(a, c, b) for a, b, c in extrude(q, 0.4, THICK, Mp)]
    for q in polys(front): T += [(a, c, b) for a, b, c in extrude(q, 0.0, 0.41, Mp)]
with open(os.path.join(OUTD, 'layers_%s.stl' % NAME), 'wb') as f:
    f.write(('granada-atlas layered section %s' % NAME).encode().ljust(80, b' ')); f.write(struct.pack('<I', len(T)))
    for a, b, c in T:
        a, b, c = np.array(a), np.array(b), np.array(c); n = np.cross(b - a, c - a); l = np.linalg.norm(n) or 1
        f.write(struct.pack('<12fH', *(n / l), *a, *b, *c, 0))

# ---- preview: the assembled piece seen from the front and a little above, back plates drawn first
K = float(os.environ.get("PREVIEW_K", 5)); DX, DZ = 0.0, 1.0                                             # each step back moves the drawing up DZ*GAP (oblique)
zmax = max(s.bounds[3] for s, *_ in LAY) + len(LAY) * (THICK + GAP) * DZ * 0.35
im = Image.new('RGB', (int((W + 20) * K), int((zmax + 16) * K)), (250, 250, 248)); d = ImageDraw.Draw(im)
FILL = [(236, 228, 212), (226, 216, 196), (214, 202, 180), (200, 188, 166), (188, 176, 154)]
for i in reversed(range(len(LAY))):
    s, e, *_ = LAY[i]; lift = i * (THICK + GAP) * 0.35
    P = lambda c, lift=lift: (10 * K + c[0] * K, (zmax + 8 - c[1] - lift) * K)
    for q in polys(s.difference(tabs)):
        d.polygon([P(c) for c in q.exterior.coords], fill=FILL[i % 5], outline=(120, 100, 80))
    for l in lines_of(e): d.line([P(c) for c in l.coords], fill=(120, 80, 60) if i else (90, 50, 40), width=1)
im.save(os.path.join(OUTD, 'layers_%s.png' % NAME))
print('layers %s: %d plates (%s m), %.0f mm wide, tallest %.1f mm, base %.0f x %.0f mm, %d triangles; plates: %s'
      % (NAME, len(LAY), ','.join('%g' % b for b in BANDS), W, max(s.bounds[3] for s, *_ in LAY), W + 12, BD, len(T),
         ' · '.join('%d bld %d trees' % (ni, nt) for _, _, ni, nt in LAY)))
