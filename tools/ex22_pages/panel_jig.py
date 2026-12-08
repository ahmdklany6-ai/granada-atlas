"""Exercise 2.2 · a REVERSE STENCIL (placing jig) for gluing the red 3D prints on the laser-cut clear panel (owner, 7 Dec 2026:
"a reverse stencil file to cut with the laser, so I know where to put the prints on it").

Reads one alternative's folder as panel_section.py wrote it: laser_panel.dxf (CUT = the panel with the section on its top edge,
GUIDE = the outer outline of every red piece in panel position, MARKS = the alignment crosses) and the red prints themselves
(print_section_part1/2.stl, print_perspective.stl — the perspective lies turned on the bed: it is turned back onto the panel by
matching its extent to the GUIDE outlines). It writes laser files for sheets of card / MDF that lie ON the panel:
  · bottom edge flush with the panel's bottom edge; MARGIN mm past the panel's sides and above the section, so the section print
    sits in a closed pocket; a narrow window (3 × 30 mm) over each side edge and a hole over each alignment cross to line it up;
  · JIG 1: one pocket per printed piece, its OUTER outline + CLEAR mm — the piece drops into it in its place. Pockets closer than
    WALL mm are merged (a thinner wall breaks on the laser).
  · Some pieces lie INSIDE another piece (a tree inside a street's loop): jig 1 cannot hold them (that part of the sheet would fall
    out). They get JIG 2, used after jig 1's pieces are glued: it clears the glued pieces (their real lines + CLEAR) and has the
    pockets of the inner pieces. Its loose parts — the card inside a glued loop — are kept: each drops into its loop, which holds it
    in place. Jig 2 is written only when such pieces exist.
Use: lay the jig flush on the panel, drop the red pieces in their pockets, glue, lift the jig (then jig 2 the same way).
Usage: python3 tools/ex22_pages/panel_jig.py <alt folder>…   env CLEAR 0.15 · WALL 0.6 · MARGIN 12 · MIN_AREA 0.3 (mm, mm²)
Writes in each folder: placing_jig_1.dxf/.svg [placing_jig_2.dxf/.svg] (layer CUT, red; mm, origin bottom-left of the sheet)
and placing_jig_preview.png. Not part of the site or of the tests."""
import os, sys
import numpy as np
import ezdxf, shapely
from shapely import affinity
from shapely.geometry import Polygon, Point, box
from shapely.ops import unary_union
from PIL import Image, ImageDraw

E = lambda k, d: float(os.environ.get(k, d))
CLEAR, WALL, MARGIN, MIN_AREA = E('CLEAR', 0.15), E('WALL', 0.6), E('MARGIN', 12), E('MIN_AREA', 0.3)

def polys(g): return [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and not q.is_empty]
def hull(q): return Polygon(q.exterior)
def close(g): return g.buffer(WALL / 2, join_style=2).buffer(-WALL / 2, join_style=2)

def stl_top(path):
    """the printed shape, as polygons: the union of the STL's top faces"""
    d = np.frombuffer(open(path, 'rb').read()[84:], dtype=np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]))['v'].reshape(-1, 3, 3)
    t = d[(abs(d[:, :, 2] - d[:, :, 2].max()) < 1e-4).all(1)]
    return unary_union(shapely.polygons(t[:, :, :2].astype(float))).buffer(0.001).buffer(-0.001).simplify(0.01)

def write(path, g, x0, H):
    doc = ezdxf.new('R2010', units=4); m = doc.modelspace(); doc.layers.add('CUT', color=1)
    rings = [r for q in polys(g) for r in [q.exterior] + list(q.interiors)]
    for r in rings: m.add_lwpolyline([(c[0] - x0, c[1]) for c in r.coords][:-1], close=True, dxfattribs={'layer': 'CUT'})
    doc.saveas(path + '.dxf')
    W = g.bounds[2] - x0
    f = lambda c: '%.3f %.3f' % (c[0] - x0, H - c[1])
    open(path + '.svg', 'w').write('<svg xmlns="http://www.w3.org/2000/svg" width="%.1fmm" height="%.1fmm" viewBox="0 0 %.3f %.3f">' % (W, H, W, H)
        + '<g id="CUT" fill="none" stroke="#FF0000" stroke-width="0.01">'
        + ''.join('<path d="M%sZ"/>' % 'L'.join(f(c) for c in r.coords) for r in rings) + '</g></svg>')

for d in sys.argv[1:]:
    msp = ezdxf.readfile(os.path.join(d, 'laser_panel.dxf')).modelspace()
    L = {}
    for e in msp.query('LWPOLYLINE'): L.setdefault(e.dxf.layer, []).append([tuple(p[:2]) for p in e.get_points()])
    panel = unary_union([Polygon(p).buffer(0) for p in L['CUT']])
    x0, y0, x1, y1 = panel.bounds
    guide = [Polygon(p).buffer(0) for p in L['GUIDE'] if len(p) > 2]
    # the real printed shapes, back in panel position
    sect = unary_union([stl_top(os.path.join(d, 'print_section_part%d.stl' % i)) for i in (1, 2)]).buffer(0.01).buffer(-0.01)
    pers = stl_top(os.path.join(d, 'print_perspective.stl'))
    gp = unary_union([g for g in guide if not g.intersects(sect.buffer(0.05))])                   # the perspective's outlines on the panel
    want = (gp.bounds[2] - gp.bounds[0], gp.bounds[3] - gp.bounds[1])
    def misfit(a):
        b = affinity.rotate(gp, a, origin=(0, 0)).bounds; return abs(b[2] - b[0] - (pers.bounds[2] - pers.bounds[0])) + abs(b[3] - b[1] - (pers.bounds[3] - pers.bounds[1]))
    ang = min(np.arange(0, 90.01, 0.5), key=misfit)                                              # the turn the print was given on the bed
    pers = affinity.rotate(pers, -ang, origin=(0, 0))
    # centre on centre: a print cleaned for a fine nozzle (print_clean.py pulls every edge in by 0.05 mm) keeps its centre
    pers = affinity.translate(pers, (gp.bounds[0] + gp.bounds[2] - pers.bounds[0] - pers.bounds[2]) / 2,
                              (gp.bounds[1] + gp.bounds[3] - pers.bounds[1] - pers.bounds[3]) / 2)
    fit = pers.symmetric_difference(unary_union([hull(q) for q in polys(pers)])).area                # holes only, if it sits right
    sit = unary_union([hull(q) for q in polys(pers)]).symmetric_difference(gp).area
    pieces = [q for q in polys(sect) + polys(pers) if q.area >= MIN_AREA]
    specks = len(polys(sect)) + len(polys(pers)) - len(pieces)
    # inner pieces: inside a hole of another piece
    # a piece is INNER when it lies in a hole of jig 1's pockets (a loop of one piece, or of pieces merged by the WALL rule):
    # that part of jig 1 would fall out, so the piece goes to jig 2 — repeated until nothing changes
    pad = [q.buffer(CLEAR, join_style=2, mitre_limit=2) for q in pieces]
    isin = [False] * len(pieces)
    for _ in range(6):
        U = close(unary_union([b for b, i in zip(pad, isin) if not i]))
        holes = unary_union([Polygon(h) for q in polys(U) for h in q.interiors]); shapely.prepare(holes)
        new = [i or holes.contains(q.representative_point()) for q, i in zip(pieces, isin)]
        if new == isin: break
        isin = new
    inner = [q for q, i in zip(pieces, isin) if i]; outer = [q for q, i in zip(pieces, isin) if not i]
    sheet = box(x0 - MARGIN, y0, x1 + MARGIN, y1 + MARGIN)
    ym = (y0 + panel.intersection(box(x0, y0, x0 + 1, y1)).bounds[3]) / 2
    sights = [box(x - 1.5, ym - 15, x + 1.5, ym + 15) for x in (x0, x1)]
    for a, b in zip(L.get('MARKS', [])[::2], L.get('MARKS', [])[1::2]):                           # each cross comes as two strokes
        sights.append(Point((a[0][0] + a[-1][0]) / 2, (a[0][1] + a[-1][1]) / 2).buffer(3.0, 16))
    sights = unary_union(sights)
    # jig 1
    p1 = unary_union([hull(q) for q in polys(U)])
    j1 = sheet.difference(unary_union([p1, sights])).buffer(0)
    j1parts = sorted(polys(j1), key=lambda q: -q.area); jig1 = j1parts[0]
    write(os.path.join(d, 'placing_jig_1'), jig1, x0 - MARGIN, y1 + MARGIN)
    out = '%s: jig 1 %.0f x %.1f mm, %d pockets for %d pieces' % (os.path.basename(d.rstrip('/')), x1 - x0 + 2 * MARGIN, y1 + MARGIN - y0, len(jig1.interiors), len(outer))
    jig2 = None
    if inner:
        glued = unary_union([q.buffer(CLEAR, join_style=2, mitre_limit=2) for q in outer])
        p2 = unary_union([hull(q) for q in polys(close(unary_union([q.buffer(CLEAR, join_style=2, mitre_limit=2) for q in inner])))])
        j2 = sheet.difference(unary_union([glued, p2, sights])).buffer(0)
        keep = sorted(polys(j2), key=lambda q: -q.area)
        main, isl = keep[0], keep[1:]
        isl = [q for q in isl if q.buffer(0.5).intersects(p2) and q.area > 2]                       # only the loose bits that carry a pocket
        jig2 = unary_union([main] + isl)
        write(os.path.join(d, 'placing_jig_2'), jig2, x0 - MARGIN, y1 + MARGIN)
        out += ' · jig 2: %d inner pieces, %d loose parts that drop into their glued loops' % (len(inner), len(isl))
    else:
        for ext in ('.dxf', '.svg'):
            if os.path.exists(os.path.join(d, 'placing_jig_2' + ext)): os.remove(os.path.join(d, 'placing_jig_2' + ext))
    # preview: jig 1 on top, jig 2 below
    K = 4; X0 = x0 - MARGIN; H = y1 + MARGIN; Wp = int((x1 + MARGIN - X0) * K); Hp = int(H * K)
    n = 2 if jig2 is not None else 1
    im = Image.new('RGB', (Wp + 40, n * (Hp + 30) + 10), (250, 250, 248))
    for k, (jg, red) in enumerate([(jig1, outer)] + ([(jig2, inner)] if jig2 is not None else [])):
        oy = 20 + k * (Hp + 30)
        P = lambda c: (20 + (c[0] - X0) * K, oy + (H - c[1]) * K)
        def fill(g, col):
            mk = Image.new('L', im.size, 0); dm = ImageDraw.Draw(mk)
            for q in polys(g):
                dm.polygon([P(c) for c in q.exterior.coords], fill=255)
                for r in q.interiors: dm.polygon([P(c) for c in r.coords], fill=0)
            im.paste(col, (0, 0), mk)
        fill(panel, (222, 232, 236))
        if k == 1: fill(unary_union(outer), (190, 120, 118))                                          # already glued (jig 1)
        fill(jg, (196, 170, 130))
        fill(unary_union(red), (153, 43, 42))
        ImageDraw.Draw(im).text((24, oy - 16), 'JIG %d' % (k + 1), fill=(40, 40, 40))
    im.save(os.path.join(d, 'placing_jig_preview.png'))
    print(out + ' · perspective turned back %.1f°, sits off %.1f mm² · %d specks < %.1f mm² left out' % (ang, sit, specks, MIN_AREA))
