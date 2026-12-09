"""Exercise 2.2 · the small model's clear panel with its drawing ENGRAVED by the laser (owner, 9 Dec 2026: "make me the small model,
do engraving on the clear sheet") — in place of the red 3D prints laid on it (panel_section.py).

Reads one alternative's folder as panel_section.py wrote it and changes nothing in the geometry:
  · CUT (red hairline): the panel's outline as in laser_panel.dxf, the section along its top edge included — same piece, same size;
  · ENGRAVE (black fill, raster): what the red prints carried —
      – the perspective of the alternative (print_perspective.stl, put back on the panel: when it was turned to fit the bed it is
        turned back and set on its GUIDE outlines, the fit refined on a 0.1 mm grid), lines RED_W wide as printed;
      – the section's inner drawing (print_section_part1/2.stl): buildings solid with their windows left clear, trees, the outlines
        of the existing buildings — minus a band EDGE mm along the cut edge (the edge is the cut itself; a crown standing free
        stays a plain silhouette). Windows are schematic (no window data), as on the print.
  The alignment marks and print guides are left out (nothing is laid on the panel any more).
Usage: python3 tools/ex22_pages/panel_laser_engrave.py <alt folder>…   env EDGE 0.5 (mm), SECTION 1
SECTION=0 (owner, 9 Dec 2026: "without the sections on top"): the panel is cut straight along the section's ground line, the
section is left off entirely, only the perspective is engraved; files are written as laser_panel_engrave_plain.*
SECTION=cut: the section's silhouette is still cut along the top edge but nothing is engraved in it (laser_panel_engrave_outline.*).
Writes in each folder: laser_panel_engrave.dxf (layers CUT, ENGRAVE: closed outlines — set ENGRAVE to fill), .svg and .pdf
(CUT red 0.01 mm stroke, ENGRAVE black even-odd fill, true size) and laser_panel_engrave_preview.png. Not part of the site or of the tests."""
import os, sys
import numpy as np
import ezdxf, shapely
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from shapely import affinity
from PIL import Image, ImageDraw

EDGE = float(os.environ.get('EDGE', 0.5))
SECTION = os.environ.get('SECTION', '1')                   # '1' section cut + engraved · 'cut' cut only · '0' left off


def polys(g): return [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and not q.is_empty]
def rings(g): return [r for q in polys(g) for r in [q.exterior] + list(q.interiors)]


def stl_top(path):
    d = np.frombuffer(open(path, 'rb').read()[84:], dtype=np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]))['v'].reshape(-1, 3, 3)
    t = d[(abs(d[:, :, 2] - d[:, :, 2].max()) < 1e-4).all(1)]
    return unary_union(shapely.polygons(t[:, :, :2].astype(float))).buffer(0.001).buffer(-0.001)


def raster(g, b, k=10):
    im = Image.new('1', (int((b[2] - b[0]) * k) + 1, int((b[3] - b[1]) * k) + 1), 0); d = ImageDraw.Draw(im)
    for q in polys(g): d.polygon([((x - b[0]) * k, (b[3] - y) * k) for x, y in q.exterior.coords], fill=1)
    return np.asarray(im)


for D in sys.argv[1:]:
    name = os.path.basename(D.rstrip('/'))
    ents = list(ezdxf.readfile(os.path.join(D, 'laser_panel.dxf')).modelspace().query('LWPOLYLINE'))
    panel = Polygon()
    for e in ents:
        if e.dxf.layer == 'CUT': panel = panel.symmetric_difference(Polygon([tuple(p[:2]) for p in e.get_points()]).buffer(0))
    sect = unary_union([stl_top(os.path.join(D, 'print_section_part%d.stl' % i)) for i in (1, 2)])
    PH = sect.bounds[1] + 0.5                                         # the section's ground = the panel's top edge
    # ---- the perspective, put back on the panel
    G = unary_union([Polygon([tuple(p[:2]) for p in e.get_points()]).buffer(0) for e in ents if e.dxf.layer == 'GUIDE'])
    G = G.intersection(box(-1, -1, 1e4, PH - 0.6))
    P = stl_top(os.path.join(D, 'print_perspective.stl'))
    PF = unary_union([Polygon(q.exterior) for q in polys(P)])
    best = None
    for a in np.arange(-90, 90.01, 0.5):                              # the turn on the bed (a multiple of 0.5°)
        R = affinity.rotate(PF, a, origin=PF.centroid)
        b_, g_ = R.bounds, G.bounds
        if abs((b_[2] - b_[0]) - (g_[2] - g_[0])) > 2 or abs((b_[3] - b_[1]) - (g_[3] - g_[1])) > 2: continue
        R = affinity.translate(R, G.centroid.x - R.centroid.x, G.centroid.y - R.centroid.y)
        sc = R.symmetric_difference(G).area
        if best is None or sc < best[0]: best = (sc, a)
    a = best[1]
    c0 = PF.centroid
    R = affinity.rotate(PF, a, origin=c0); off = (G.centroid.x - R.centroid.x, G.centroid.y - R.centroid.y)
    R = affinity.translate(R, *off)
    bb = G.buffer(3).bounds; gm = raster(G, bb); rm = raster(R, bb); fit = None
    for dx in range(-6, 7):                                           # refine on a 0.1 mm grid
        for dy in range(-6, 7):
            sc = (np.roll(np.roll(rm, -dy, 0), dx, 1) ^ gm).sum()
            if fit is None or sc < fit[0]: fit = (sc, dx / 10, dy / 10)
    persp = affinity.translate(affinity.rotate(P, a, origin=c0), off[0] + fit[1], off[1] + fit[2])
    if SECTION == '0': panel = panel.intersection(box(-1, -1, 1e4, PH))   # straight top edge, no section
    persp = persp.intersection(panel)
    # ---- the section's inner drawing, minus the band along the cut edge
    sec = sect.intersection(box(-1, PH, 1e4, 1e4))
    for r in [panel.exterior] + list(panel.interiors): sec = sec.difference(r.buffer(EDGE + 0.02, join_style=2))
    sec = sec.buffer(-0.04, join_style=2).buffer(0.04, join_style=2)
    sec = unary_union([q for q in polys(sec.intersection(panel)) if not (q.area < 0.15 and not q.interiors)])
    if SECTION != '1': sec = Polygon()
    eng = shapely.set_precision(unary_union([persp, sec]), 0.001)
    x0, y0, x1, y1 = panel.bounds; W, H = x1 - x0, y1 - y0
    out = os.path.join(D, 'laser_panel_engrave' + {'1': '', '0': '_plain', 'cut': '_outline'}[SECTION])
    # DXF
    doc = ezdxf.new('R2010', units=4); m = doc.modelspace()
    doc.layers.add('CUT', color=1); doc.layers.add('ENGRAVE', color=7)
    for r in rings(panel): m.add_lwpolyline([(c[0] - x0, c[1] - y0) for c in r.coords][:-1], close=True, dxfattribs={'layer': 'CUT'})
    for r in rings(eng): m.add_lwpolyline([(c[0] - x0, c[1] - y0) for c in r.coords][:-1], close=True, dxfattribs={'layer': 'ENGRAVE'})
    doc.saveas(out + '.dxf')
    # SVG
    f = lambda c: '%.3f %.3f' % (c[0] - x0, y1 - c[1])
    path = lambda g: ''.join('M%sZ' % 'L'.join(f(c) for c in r.coords) for r in rings(g))
    open(out + '.svg', 'w').write(
        '<svg xmlns="http://www.w3.org/2000/svg" width="%.2fmm" height="%.2fmm" viewBox="0 0 %.3f %.3f">\n' % (W, H, W, H)
        + '<g id="ENGRAVE"><path fill="#000000" fill-rule="evenodd" stroke="none" d="%s"/></g>\n' % path(eng)
        + '<g id="CUT"><path fill="none" stroke="#FF0000" stroke-width="0.01" d="%s"/></g>\n</svg>\n' % path(panel))
    # PDF
    from reportlab.pdfgen import canvas
    from reportlab.lib.units import mm
    pc = canvas.Canvas(out + '.pdf', pagesize=(W * mm, H * mm))
    def pdfpath(g):
        p = pc.beginPath()
        for r in rings(g):
            cs = list(r.coords); p.moveTo((cs[0][0] - x0) * mm, (cs[0][1] - y0) * mm)
            for c in cs[1:]: p.lineTo((c[0] - x0) * mm, (c[1] - y0) * mm)
            p.close()
        return p
    pc.setFillColorRGB(0, 0, 0); pc.drawPath(pdfpath(eng), stroke=0, fill=1, fillMode=0)
    pc.setStrokeColorRGB(1, 0, 0); pc.setLineWidth(0.01 * mm); pc.drawPath(pdfpath(panel), stroke=1, fill=0)
    pc.showPage(); pc.save()
    # preview: the clear sheet pale blue, the engraving frosted white-grey on a dark backdrop, the cut red
    K = 4; im = Image.new('RGB', (int(W * K) + 40, int(H * K) + 40), (60, 62, 66))
    T = lambda c: (20 + (c[0] - x0) * K, 20 + (y1 - c[1]) * K)
    for g, col in ((panel, (96, 110, 122)), (eng, (236, 238, 240))):
        mk = Image.new('L', im.size, 0); dm = ImageDraw.Draw(mk)
        for q in polys(g):
            dm.polygon([T(c) for c in q.exterior.coords], fill=255)
            for r in q.interiors: dm.polygon([T(c) for c in r.coords], fill=0)
        im.paste(col, (0, 0), mk)
    dr = ImageDraw.Draw(im)
    for r in rings(panel): dr.line([T(c) for c in r.coords], fill=(255, 60, 50), width=1)
    im.save(out + '_preview.png')
    thin = eng.difference(eng.buffer(-0.1, join_style=2).buffer(0.1, join_style=2)).area
    print('%s: panel %.1f x %.1f mm · perspective put back (turned %.1f°, fit %+.1f/%+.1f mm) · engraving %.0f mm² in %d shapes '
          '(perspective %.0f, section %.0f) · parts under 0.2 mm wide %.1f mm²' % (name, W, H, -a if a else 0, fit[1], fit[2],
          eng.area, len(polys(eng)), persp.area, sec.area, thin))
