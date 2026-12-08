"""Exercise 2.2 · a presentation SECTION DRAWING of an alternative (owner, 8 Dec 2026: "I want to make a section like this for every
alternative" — with a reference board whose long section carries named elements on leader lines; inspiration only).

The geometry is the section already cut and printed for the model (panel_section.py: the east-west line at SECT_Y, looking north,
buildings the line cuts and those up to 60 m behind it, the alternative's trees up to 35 m, heights ×1.5 as on the model): it is
read back from the alternative's folder (laser_panel.dxf = the silhouette, print_section_part1/2.stl = the drawing), so the board
shows exactly what stands on the model. The names come from the data of the 1:2,500 base (frame_NW.json): streets the line
crosses, the Río Dílar, the land use on the existing side and today's base fence.
  · existing buildings (west of the fence): warm grey; the alternative's new buildings: pale studio red with their windows —
    floors 3 m each; the window grid is SCHEMATIC (no window data), the new buildings a design hypothesis (said on the sheet);
  · trees: sage crowns; the ground: the cut band under the line;
  · labels: above, what stands (groups of new buildings with their floors, existing homes, industry, trees); below, the streets, the
    river and the fence where the line crosses them; brackets for the existing side and the planning area.
Usage: python3 tools/ex22_pages/section_drawing.py <alt folder> <out.png> <title>   env FONT_DIR (IBM Plex Sans, .ttf or .woff)
  · SCALE_D 1500 (drawing scale) · DPI 300 · USES "x_mm:label;…" (optional names for new buildings, at section mm from the west end)
Writes <out.png> (sheet 841 mm wide = A1 width) and the same as <out>.pdf. Not part of the site or of the tests."""
import os, sys
import numpy as np
import ezdxf, shapely
from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import west_design as wd

ALT, OUT, TITLE = sys.argv[1:4]
E = lambda k, d: float(os.environ.get(k, d))
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SCALE, VEX, SD, DPI = 2500.0, 1.5, E('SCALE_D', 1500), E('DPI', 300)
PX0, SY = 441040.0, 4110205.0
FLH = 3.0 * 1000 / SCALE * VEX                       # one floor on the section, mm at 1:2500
K = SCALE / SD                                        # section mm → drawing mm
PXM = DPI / 25.4                                      # drawing mm → px
FD = os.environ.get('FONT_DIR', '')
def font(w, mm):
    for ext in ('.ttf', '.woff'):
        p = os.path.join(FD, 'IBMPlexSans-%s%s' % (w, ext))
        if os.path.exists(p): return ImageFont.truetype(p, int(mm * PXM))
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', int(mm * PXM))
INK, GREY_F, GREY_L, NEW_F, WIN, TREE_F, TREE_L, SOIL, RED, BLUE = ((40, 38, 36), (222, 218, 211), (150, 146, 140), (240, 214, 209),
    (92, 108, 122), (169, 184, 154), (104, 122, 90), (214, 205, 190), (153, 43, 42), (88, 128, 168))


def polys(g): return [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and not q.is_empty]


def stl_top(path):
    d = np.frombuffer(open(path, 'rb').read()[84:], dtype=np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]))['v'].reshape(-1, 3, 3)
    t = d[(abs(d[:, :, 2] - d[:, :, 2].max()) < 1e-4).all(1)]
    return unary_union(shapely.polygons(t[:, :, :2].astype(float))).buffer(0.001).buffer(-0.001)


# ---- the section as on the model
panel = Polygon()
for e in ezdxf.readfile(os.path.join(ALT, 'laser_panel.dxf')).modelspace().query('LWPOLYLINE'):
    if e.dxf.layer == 'CUT': panel = panel.symmetric_difference(Polygon([tuple(p[:2]) for p in e.get_points()]).buffer(0))
sect = unary_union([stl_top(os.path.join(ALT, 'print_section_part%d.stl' % i)) for i in (1, 2)])
PH = sect.bounds[1] + 0.5
PW = panel.bounds[2]
SIL = panel.intersection(box(-1, PH, PW + 1, 1e3))
faces = polys(SIL.difference(sect).buffer(0))
D = wd.load(os.path.join(ROOT, 'data/ex22/frame_NW.json'))
L = LineString([(PX0, SY), (PX0 + PW * SCALE / 1000, SY)])
sx = lambda X: (X - PX0) * 1000 / SCALE
fence = [sx(p.x) for p in getattr(D['fence'].intersection(L), 'geoms', [D['fence'].intersection(L)]) if hasattr(p, 'x')]
FX = min(fence) if fence else 0.0

def is_win(q):
    x0, y0, x1, y1 = q.bounds
    return 0.45 < x1 - x0 < 0.75 and 0.55 < y1 - y0 < 0.85 and q.area / ((x1 - x0) * (y1 - y0)) > 0.85 and x0 > FX
def is_crown(q):
    x0, y0, x1, y1 = q.bounds
    return q.area > 0.6 and (x1 - x0) > 0.9 and abs((x1 - x0) - (y1 - y0)) < 1.3 and q.area / ((x1 - x0) * (y1 - y0)) < 0.9 and y0 > PH + 0.3 \
        and x0 > FX and x1 - x0 < 6 and q.area / q.convex_hull.area > 0.86   # the alternative's trees stand in the planning area;
                                                                     # a crown is nearly convex (a wall bitten by a crown is not)
wins = [q for q in faces if is_win(q)]
crowns = [q for q in faces if not is_win(q) and is_crown(q)]
walls = [q for q in faces if not is_win(q) and not is_crown(q) and q.area > 0.02]
W_U = unary_union(wins).buffer(0.35) if wins else Polygon()
crown_near = unary_union([Polygon(q.exterior).buffer(1.2) for q in crowns]) if crowns else Polygon()
# a new building: a face next to windows, or a face in the planning area that is more than the room under and between crowns
def boxy(q):
    x0, y0, x1, y1 = q.bounds
    return q.area / ((x1 - x0) * (y1 - y0)) > 0.8 and x1 - x0 > 3 and y1 > PH + 1.5 * FLH
# the buildings' blocks: the window grids grown into one block each and down to the ground
BZ = unary_union([box(g.bounds[0], PH - 0.1, g.bounds[2], g.bounds[3]) for g in polys(unary_union(wins).buffer(1.2))]) if wins else Polygon()
kind = []
for q in walls:
    if q.centroid.x <= FX: kind.append('old')
    elif boxy(q) or q.intersection(BZ).area > 0.5 * q.area: kind.append('new')
    elif q.intersects(crown_near): kind.append('tree')                    # the room under and between crowns reads as tree
    else: kind.append('new')
new_w = [q for q, k in zip(walls, kind) if k == 'new']
old_w = [q for q, k in zip(walls, kind) if k == 'old']
crowns += [q for q, k in zip(walls, kind) if k == 'tree']
# a tree: its crown (the ring and what it holds) and its trunk — from the drawing: the silhouette pieces that are not buildings
crown_full = unary_union([Polygon(q.exterior).buffer(0.5, join_style=1) for q in crowns]) if crowns else Polygon()

# ---- the sheet
SW = 841.0; M = 20.5; SEC_W = PW * K
TOPZ, GROUND_B, BOTZ, TITZ = 22.0, 7.0, 40.0, 22.0
SEC_H = (SIL.bounds[3] - PH) * K
SH = TITZ + TOPZ + SEC_H + GROUND_B + BOTZ
im = Image.new('RGB', (int(SW * PXM), int(SH * PXM)), (255, 255, 255)); dr = ImageDraw.Draw(im)
GY = TITZ + TOPZ + SEC_H                               # the ground line, sheet mm from the top
X0 = M + (SW - 2 * M - SEC_W) / 2
P = lambda c: ((X0 + c[0] * K) * PXM, (GY - (c[1] - PH) * K) * PXM)
def fill(g, col, out=None, w=1):
    for q in polys(g):
        mk = Image.new('L', im.size, 0); dm = ImageDraw.Draw(mk)
        dm.polygon([P(c) for c in q.exterior.coords], fill=255)
        for r in q.interiors: dm.polygon([P(c) for c in r.coords], fill=0)
        im.paste(col, (0, 0), mk)
        if out:
            for r in [q.exterior] + list(q.interiors): dr.line([P(c) for c in r.coords], fill=out, width=w)
# the whole silhouette in line colour first: what is left between the faces reads as the drawing's lines, made finer below
fill(SIL, INK)
thin = 0.16                                          # faces grown by this (section mm): lines 0.4–0.5 mm become 0.1–0.2 mm
def clip(qs, j):
    """each face grown by `thin`, kept inside the silhouette (one at a time: a union of thousands can trip GEOS)"""
    out = []
    for q in qs:
        try: out.append(q.buffer(thin, join_style=j).intersection(SIL))
        except shapely.errors.GEOSException: out.append(q)
    return shapely.GeometryCollection([g for o in out for g in polys(o)])
fill(clip(old_w, 2), GREY_F)
fill(clip(new_w, 2), NEW_F)
fill(unary_union(wins), WIN)
fill(clip(crowns, 1), TREE_F)
# ground: the cut band under the line, the ground line on top
gb = box(-0.2, PH - GROUND_B / K, PW + 0.2, PH)
fill(gb, SOIL)
for i in range(int(SEC_W / 1.6)):                    # a light soil hatch
    x = X0 + i * 1.6
    dr.line([(x * PXM, (GY + GROUND_B) * PXM), ((x + GROUND_B * 0.6) * PXM, GY * PXM)], fill=(196, 186, 168), width=1)
dr.line([(X0 * PXM, GY * PXM), ((X0 + SEC_W) * PXM, GY * PXM)], fill=INK, width=int(0.5 * PXM))
dr.rectangle([X0 * PXM, GY * PXM, (X0 + SEC_W) * PXM, (GY + GROUND_B) * PXM], outline=INK, width=2)

# ---- what the line crosses (data of the base) and what stands (the drawing)
FL, FS, FB, FT = font('Regular', 2.3), font('Light', 2.0), font('SemiBold', 2.6), font('Medium', 5.2)
def crossings():
    out = []
    for g, s in D['streets']:
        if s.get('hw') in ('footway', 'path', 'service', 'track', 'steps', 'cycleway') or not s.get('nm'): continue
        i = g.intersection(L)
        for p in getattr(i, 'geoms', [i]):
            if hasattr(p, 'x'): out.append((sx(p.x), s['nm']))
    out.sort(); res = []
    for x, nm in out:                                # one label per street name here
        if any(nm == n and abs(x - x2) < 30 for x2, n in res): continue
        res.append((x, nm))
    r = D['river'].intersection(L)
    for p in getattr(r, 'geoms', [r]):
        if hasattr(p, 'x'): res.append((sx(p.x), 'Río Dílar'))
    for x in fence: res.append((x, "today's base fence"))
    return sorted(res)
below = crossings()
lu = []
for g, k in D['landuse']:
    i = g.intersection(L)
    if i.length > 20 and k in ('residential', 'industrial'):
        a, b = sx(i.bounds[0]), sx(i.bounds[2]); lu.append(((a + b) / 2, 'existing homes' if k == 'residential' else 'industrial estate (existing)'))
# groups of new buildings: their floors on the section (3 m each)
NEW = unary_union([q.buffer(0.3) for q in new_w] + [q.buffer(0.3) for q in wins]).buffer(-0.3)
groups = []
for q in sorted(polys(NEW.buffer(2.0)), key=lambda q: q.bounds[0]):
    part = NEW.intersection(q)
    if part.area < 2: continue
    x0, _, x1, _ = part.bounds; fl = []
    for x in np.arange(x0 + 0.3, x1 - 0.3, 0.5):
        col = part.intersection(box(x - 0.05, PH - 1, x + 0.05, 1e3))
        if not col.is_empty: fl.append(int(round((col.bounds[3] - PH) / FLH)))
    fl = sorted(f for f in set(fl) if f >= 1 and fl.count(f) >= 3)    # a height seen over at least 1.5 mm, not an edge
    if not fl: continue
    txt = 'new buildings · %s floor%s' % (('%d' % fl[0]) if len(fl) == 1 else '%d–%d' % (fl[0], fl[-1]), '' if fl == [1] else 's')
    groups.append(((x0 + x1) / 2, part.bounds[3], txt))
uses = {}
for it in filter(None, os.environ.get('USES', '').split(';')):
    x, t = it.split(':', 1); uses[float(x)] = t
above = [(x, top, t) for x, top, t in groups] + [(x, PH + 1.5, t) for x, t in lu]
tr = [q for q in crowns if not q.intersects(NEW.buffer(0.5))]
if tr:                                                               # one free-standing tree, in the widest gap between buildings
    q = max(tr, key=lambda q: q.distance(NEW)); above.append((q.centroid.x, q.bounds[3] + 0.5, "the alternative's trees (schematic)"))
for x, t in uses.items():
    col = SIL.intersection(box(x - 0.05, PH - 1, x + 0.05, 1e3)); above.append((x, col.bounds[3] if not col.is_empty else PH, t))
above.sort()

def place(items, fnt, rows, row_h, y_first, down):
    """labels on staggered rows with leader lines; first row that is free"""
    taken = [[] for _ in range(rows)]
    for x, ytip, t in items:
        tw = dr.textlength(t, font=fnt) / PXM; xs = X0 + x * K
        a, b = xs - 0.8, xs + tw + 0.8
        for r in range(rows):
            if all(b < c or a > d for c, d in taken[r]): break
        else: r = rows - 1
        taken[r].append((a, b))
        yl = y_first + (r * row_h if down else -r * row_h)
        yt = GY - (ytip - PH) * K if ytip is not None else GY
        dr.line([(xs * PXM, (yt - 0.6 if not down else yt + 0.6) * PXM), (xs * PXM, yl * PXM)], fill=(110, 108, 104), width=2)
        dr.ellipse([(xs - 0.45) * PXM, (yt - 0.45) * PXM, (xs + 0.45) * PXM, (yt + 0.45) * PXM], fill=INK)
        ty = (yl - 3.1) if not down else (yl + 0.4)
        dr.text(((xs + 0.6) * PXM, ty * PXM), t, font=fnt, fill=INK)
place([(x, y, t) for x, y, t in above], FL, 4, 4.6, GY - SEC_H - 3.0, False)
place([(x, None, t) for x, t in below], FS, 4, 4.4, GY + GROUND_B + 3.0, True)
for x, t in below:
    if t == 'Río Dílar':
        xs = X0 + x * K
        for k in range(3): dr.arc([(xs - 2.2 + k * 1.4) * PXM, (GY + 1.4) * PXM, (xs - 0.8 + k * 1.4) * PXM, (GY + 2.8) * PXM], 200, 340, fill=BLUE, width=3)
# brackets: the existing side, the planning area
yb = GY + GROUND_B + 22.0
for a, b, t, col in ((0, FX, 'EXISTING', INK), (FX, PW, 'PLANNING AREA · west part of the base · ' + TITLE.split('·')[-1].strip().upper(), RED)):
    xa, xb = X0 + a * K + 0.5, X0 + b * K - 0.5
    dr.line([(xa * PXM, yb * PXM), (xb * PXM, yb * PXM)], fill=col, width=4)
    for xx in (xa, xb): dr.line([(xx * PXM, (yb - 1.5) * PXM), (xx * PXM, yb * PXM)], fill=col, width=4)
    dr.text((xa * PXM, (yb + 1.0) * PXM), t, font=FB, fill=col)
# title, ends, scale bar, notes
dr.text((M * PXM, 7 * PXM), TITLE, font=FT, fill=INK)
dr.text((X0 * PXM, (GY - 4) * PXM), 'W', font=FB, fill=INK, anchor='rs')
dr.text(((X0 + SEC_W + 1.5) * PXM, (GY - 4) * PXM), 'E', font=FB, fill=INK, anchor='ls')
sb = 100.0 * 1000 / SD                                # 100 m
xs0 = SW - M - sb - 2; ys = 9.5
for i in range(4):
    dr.rectangle([(xs0 + i * sb / 4) * PXM, ys * PXM, (xs0 + (i + 1) * sb / 4) * PXM, (ys + 1.2) * PXM], fill=INK if i % 2 == 0 else (255, 255, 255), outline=INK, width=2)
for v, xx in ((0, xs0), (50, xs0 + sb / 2), (100, xs0 + sb)): dr.text((xx * PXM, (ys - 0.6) * PXM), '%d' % v, font=FS, fill=INK, anchor='ms')
dr.text(((xs0 + sb + 1.5) * PXM, (ys + 1.2) * PXM), 'm', font=FS, fill=INK, anchor='ls')
note = ('1:%d on an 841 mm sheet · looking north along an east-west line · heights ×1.5, as on the model · buildings up to 60 m behind the line in elevation, '
        'trees up to 35 m · new buildings, their floors (3 m) and windows are SCHEMATIC: a design hypothesis' % SD)
dr.text((M * PXM, 15.5 * PXM), note, font=FS, fill=(90, 88, 84))
im.save(OUT)
im.save(os.path.splitext(OUT)[0] + '.pdf', resolution=DPI)
print('%s: %d new-building groups, %d windows, %d crowns, %d street/river/fence labels · sheet %.0f x %.0f mm' % (TITLE, len(groups), len(wins), len(crowns), len(below), SW, SH))
