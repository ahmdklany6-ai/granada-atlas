"""Exercise 2.2 · the SECTION as a LASER piece: outline cut, inner details engraved (owner, 8 Dec 2026: "make me the sections,
I want to cut them with the laser and do the inner details as engraving, not cutting" — in place of the red 3D-printed section).

Reads one alternative's folder as panel_section.py wrote it — laser_panel.dxf (CUT = the panel with the section on its top edge) and
print_section_part1/2.stl (the section's red drawing) — so the piece is exactly the section already cut on the panel:
  · CUT (red hairline): the section's silhouette — buildings and trees — standing on a ground band GROUND mm high under the panel's
    ground edge (a 0.5 mm line alone would break). Its top is the panel's top edge, point for point: glued on the panel, the two
    silhouettes lie on each other.
  · ENGRAVE (black fill, raster): the inner details of the same drawing — windows, sill lines, the edges between buildings, tree
    crowns standing in front of a building. Nothing is engraved within EDGE mm of the cut edge: the outline is the cut itself,
    free-standing trees stay plain silhouettes. Windows are schematic (no window data), as on the print.
Usage: python3 tools/ex22_pages/section_laser.py <alt folder>…   env GROUND 5 · EDGE 0.5 (mm)
Writes in each folder: laser_section.dxf (layers CUT, ENGRAVE: closed outlines — set ENGRAVE to fill), laser_section.svg and
laser_section.pdf (CUT red 0.01 mm stroke, ENGRAVE black fill) and laser_section_preview.png. Not part of the site or of the tests."""
import os, sys
import numpy as np
import ezdxf, shapely
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from PIL import Image, ImageDraw

E = lambda k, d: float(os.environ.get(k, d))
GROUND, EDGE, RW = E('GROUND', 5), E('EDGE', 0.5), 0.5


def polys(g): return [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and not q.is_empty]


def stl_top(path):
    """the printed drawing, as polygons: the union of the STL's top faces"""
    d = np.frombuffer(open(path, 'rb').read()[84:], dtype=np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]))['v'].reshape(-1, 3, 3)
    t = d[(abs(d[:, :, 2] - d[:, :, 2].max()) < 1e-4).all(1)]
    return unary_union(shapely.polygons(t[:, :, :2].astype(float))).buffer(0.001).buffer(-0.001)


def rings(g): return [r for q in polys(g) for r in [q.exterior] + list(q.interiors)]


for d in sys.argv[1:]:
    name = os.path.basename(d.rstrip('/'))
    cut = [[tuple(p[:2]) for p in e.get_points()] for e in ezdxf.readfile(os.path.join(d, 'laser_panel.dxf')).modelspace().query('LWPOLYLINE')
           if e.dxf.layer == 'CUT']
    panel = Polygon()
    for r in cut: panel = panel.symmetric_difference(Polygon(r).buffer(0))          # even-odd: holes stay holes
    sect = unary_union([stl_top(os.path.join(d, 'print_section_part%d.stl' % i)) for i in (1, 2)])
    PH = sect.bounds[1] + RW                                                        # the ground line lies just under the panel's ground edge
    x0, _, x1, top = panel.bounds
    piece = panel.intersection(box(x0 - 1, PH - GROUND, x1 + 1, top + 1))
    piece = max(polys(piece), key=lambda q: q.area)                                 # one piece
    # the inner details: the drawing above the ground, minus a band along the cut edge (the outline itself is the cut)
    eng = sect.intersection(box(x0 - 1, PH, x1 + 1, top + 1)).difference(piece.exterior.buffer(EDGE + 0.02, join_style=2))
    for h in piece.interiors: eng = eng.difference(h.buffer(EDGE + 0.02, join_style=2))
    eng = eng.buffer(-0.04, join_style=2).buffer(0.04, join_style=2)               # no sliver under 0.08 mm left by the band
    eng = polys(eng.intersection(piece))
    specks = [q for q in eng if q.area < 0.15 and not q.interiors]                  # the top of a trunk left inside a free-standing crown
    eng = unary_union([q for q in eng if not (q.area < 0.15 and not q.interiors)])
    eng = shapely.set_precision(eng, 0.001)
    W, H = x1 - x0, top - (PH - GROUND)
    oy = PH - GROUND                                                                # file origin: bottom-left of the piece
    # DXF (mm, y up)
    doc = ezdxf.new('R2010', units=4); m = doc.modelspace()
    doc.layers.add('CUT', color=1); doc.layers.add('ENGRAVE', color=7)
    for r in rings(piece): m.add_lwpolyline([(c[0] - x0, c[1] - oy) for c in r.coords][:-1], close=True, dxfattribs={'layer': 'CUT'})
    for r in rings(eng): m.add_lwpolyline([(c[0] - x0, c[1] - oy) for c in r.coords][:-1], close=True, dxfattribs={'layer': 'ENGRAVE'})
    doc.saveas(os.path.join(d, 'laser_section.dxf'))
    # SVG (mm, y down)
    f = lambda c: '%.3f %.3f' % (c[0] - x0, top - c[1])
    path = lambda g: ''.join('M%sZ' % 'L'.join(f(c) for c in r.coords) for r in rings(g))
    open(os.path.join(d, 'laser_section.svg'), 'w').write(
        '<svg xmlns="http://www.w3.org/2000/svg" width="%.2fmm" height="%.2fmm" viewBox="0 0 %.3f %.3f">\n' % (W, H, W, H)
        + '<g id="ENGRAVE"><path fill="#000000" fill-rule="evenodd" stroke="none" d="%s"/></g>\n' % path(eng)
        + '<g id="CUT"><path fill="none" stroke="#FF0000" stroke-width="0.01" d="%s"/></g>\n</svg>\n' % path(piece))
    # PDF, same content, true size
    from reportlab.pdfgen import canvas
    from reportlab.lib.units import mm
    pc = canvas.Canvas(os.path.join(d, 'laser_section.pdf'), pagesize=(W * mm, H * mm))
    def pdfpath(g):
        p = pc.beginPath()
        for r in rings(g):
            cs = list(r.coords); p.moveTo((cs[0][0] - x0) * mm, (cs[0][1] - oy) * mm)
            for c in cs[1:]: p.lineTo((c[0] - x0) * mm, (c[1] - oy) * mm)
            p.close()
        return p
    pc.setFillColorRGB(0, 0, 0); pc.drawPath(pdfpath(eng), stroke=0, fill=1, fillMode=0)   # fillMode 0 = even-odd
    pc.setStrokeColorRGB(1, 0, 0); pc.setLineWidth(0.01 * mm); pc.drawPath(pdfpath(piece), stroke=1, fill=0)
    pc.showPage(); pc.save()
    # preview: two rows (left half, right half), piece pale, engraving dark, cut red
    K = 8; half = W / 2; Wp = int(half * K) + 40; Hp = int(H * K) + 30
    im = Image.new('RGB', (Wp, 2 * Hp + 10), (250, 250, 248)); dr = ImageDraw.Draw(im)
    for k in range(2):
        clipb = box(x0 + k * half - 0.5, oy - 1, x0 + (k + 1) * half + 0.5, top + 1)
        P = lambda c, k=k: (20 + (c[0] - x0 - k * half) * K, 15 + k * Hp + (top - c[1]) * K)
        for g, col in ((piece.intersection(clipb), (226, 214, 196)), (eng.intersection(clipb), (60, 45, 40))):
            mk = Image.new('L', im.size, 0); dm = ImageDraw.Draw(mk)
            for q in polys(g):
                dm.polygon([P(c) for c in q.exterior.coords], fill=255)
                for r in q.interiors: dm.polygon([P(c) for c in r.coords], fill=0)
            im.paste(col, (0, 0), mk)
        for r in rings(piece.intersection(clipb)): dr.line([P(c) for c in r.coords], fill=(220, 0, 0), width=1)
    im.save(os.path.join(d, 'laser_section_preview.png'))
    thin = eng.difference(eng.buffer(-0.05, join_style=2).buffer(0.05, join_style=2)).area
    print('%s: section piece %.1f x %.1f mm (ground band %.0f mm), cut %d outlines · engraving %.0f mm2 in %d shapes, %d window openings, '
          'parts under 0.1 mm wide %.2f mm2 · %d specks left out (%s)' % (name, W, H, GROUND, len(rings(piece)), eng.area, len(polys(eng)),
          sum(1 for q in polys(eng) for h in q.interiors if Polygon(h).area < 0.6), thin, len(specks),
          ' '.join('%.0f/%.1f' % (q.centroid.x, q.centroid.y - PH) for q in specks)))
