"""Exercise 2.2 · the clear panel of the small model, as a LASER file (owner, 4 Dec 2026: "I want to engrave the drawing on it by laser").
The panel stands upright in front of the south edge of the 3D-printed base (print_base_stl.py, SCALE=2500); seen from the EYE POINT, the
lines engraved on it fall exactly on the model: the new volumes of the plan (west_plan.py, "a little of everything") are projected
from the eye onto the panel's plane (central projection), with their hidden parts removed — hidden by nearer new volumes and by the
existing buildings of the printed base.
Model coordinates (mm): x east from the west edge of the frame, y north from its south edge, z up from the table; the printed slab
is SLAB mm thick, everything stands on it. Panel plane: y = -GAP. Eye: (EX, -GAP - EYE_D, EYE_H).
Writes <out>/panel_<name>.svg (mm; red = cut the panel outline, black = engrave, blue = small alignment marks to engrave) and a
preview PNG with the base's buildings as seen from the eye (grey) and the engraving (red) on top.
Usage: python3 tools/ex22_pages/panel_engrave.py data/ex22/frame_NW.json <solids.json> <out dir> [name]
  env SCALE 2500 · EYE_D 350 (mm in front of the panel) · EYE_H 230 (mm above the table) · EX (mm, default the middle) · GAP 10
Not part of the site or of the tests."""
import os, sys, json, math
import numpy as np
from shapely.geometry import Polygon, LineString, MultiLineString, Point, box
from shapely.ops import unary_union
from shapely.strtree import STRtree
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import west_design as wd

FRAME, SOL, OUTD = sys.argv[1:4]; NAME = sys.argv[4] if len(sys.argv) > 4 else 'mix'
SCALE = float(os.environ.get('SCALE', 2500)); SLAB = float(os.environ.get('SLAB', 3.0)); VEX = float(os.environ.get('VEXAG', 1.0))
D = wd.load(FRAME); X0, Y0, X1, Y1 = D['FR'].bounds
if os.environ.get('MODEL'):                          # the printed model's own frame: MODEL=x0,y0,x1,y1 (metres), as print_model_2500.py SIZE_MM/CX/CY
    X0, Y0, X1, Y1 = map(float, os.environ['MODEL'].split(','))
MODEL_BOX = box(X0, Y0, X1, Y1)
Wmm, Hmm = (X1 - X0) * 1000 / SCALE, (Y1 - Y0) * 1000 / SCALE
GAP = float(os.environ.get('GAP', 10)); EYE_D = float(os.environ.get('EYE_D', 350)); EYE_H = float(os.environ.get('EYE_H', 230))
# the panel can stand inside the model (a slot across the empty land of the base, just in front of the corner): PANEL_Y northing,
# PANEL_X0–PANEL_X1 eastings (metres); by default the south edge of the frame, full width
PY = (float(os.environ['PANEL_Y']) - Y0) * 1000 / SCALE if os.environ.get('PANEL_Y') else -GAP
PX0 = (float(os.environ.get('PANEL_X0', X0)) - X0) * 1000 / SCALE; PX1 = (float(os.environ.get('PANEL_X1', X1)) - X0) * 1000 / SCALE
EX = float(os.environ.get('EX', (PX0 + PX1) / 2)); EYE = np.array([EX, PY - EYE_D, EYE_H])
mm = lambda x, y: ((x - X0) * 1000 / SCALE, (y - Y0) * 1000 / SCALE)
hz = lambda h: SLAB + h * 1000 / SCALE * VEX

def proj(p):
    """a model point (mm) onto the panel plane y = -GAP → (X along the panel from its left end, Z up from the table)"""
    x, y, z = p; t = (PY - EYE[1]) / (y - EYE[1])
    return (EYE[0] + (x - EYE[0]) * t - PX0, EYE[2] + (z - EYE[2]) * t)

def prism(ring, z0, z1):
    """visible faces of a prism (top + the sides facing the eye) as projected polygons, and their edges as projected lines"""
    cs = list(ring)
    if cs[0] != cs[-1]: cs.append(cs[0])
    q = Polygon(cs)
    if not q.is_valid or q.area < 1e-3: return None, []
    if not q.exterior.is_ccw: cs = cs[::-1]
    faces, edges, sides = [], [], []
    top = [proj((x, y, z1)) for x, y in cs]; faces.append(Polygon(top)); edges.append(LineString(top))
    for (ax_, ay_), (bx, by) in zip(cs, cs[1:]):
        nx, ny = by - ay_, -(bx - ax_)                                      # outward normal of a ccw ring
        mxp, myp = (ax_ + bx) / 2 - EYE[0], (ay_ + by) / 2 - EYE[1]
        if nx * mxp + ny * myp < 0:                                        # faces the eye
            quad = [proj((ax_, ay_, z0)), proj((bx, by, z0)), proj((bx, by, z1)), proj((ax_, ay_, z1))]
            faces.append(Polygon(quad)); edges += [LineString([quad[0], quad[1]]), LineString([quad[0], quad[3]]), LineString([quad[1], quad[2]])]
            sides.append((math.hypot(mxp, myp), Polygon(quad).buffer(0), edges[-3:]))
    if os.environ.get('CLEAR') and len(sides) > 1:                        # an L, U or courtyard block hides its own far walls
        occ_ = faces[0].buffer(0).buffer(-0.02); edges = [edges[0]]
        for dd, fq, fe in sorted(sides, key=lambda t: t[0]):
            for e in fe:
                v = e.difference(occ_) if not occ_.is_empty else e
                if not v.is_empty: edges.append(v)
            occ_ = unary_union([occ_, fq.buffer(-0.02)])
    sil = unary_union([f.buffer(0) for f in faces if f.is_valid or f.buffer(0).is_valid]).buffer(0)
    return sil, edges

# volumes: the new ones (engraved) and the existing buildings of the printed base (occluders only)
items = []
CLIPM = bool(os.environ.get('CLEAR'))      # CLEAR also cuts the new volumes at the model's edge (owner, 7 Dec 2026)
FLAT = []                                   # ground drawings (fields, squares, tracks, trees, posts): engraved, hidden behind volumes
for s in json.load(open(SOL)):
    if 'r' in s and 'tree' not in s:
        if not MODEL_BOX.contains(Polygon(s['r']).centroid) and not (CLIPM and MODEL_BOX.intersects(Polygon(s['r']))): continue
        if CLIPM:                                                           # cut at the model's edge: nothing drawn beyond the printed base
            _c = Polygon(s['r']).buffer(0).intersection(MODEL_BOX.buffer(-0.5))
            _c = max((q for q in getattr(_c, 'geoms', [_c]) if q.geom_type == 'Polygon'), key=lambda q: q.area, default=None)
            if _c is None or _c.area < 4: continue
            s = dict(s, r=list(_c.exterior.coords))
        r = [mm(x, y) for x, y in s['r']]
        if s.get('flat'): FLAT.append(('ring', r, SLAB))
        else: items.append(dict(r=r, z0=SLAB + s.get('z0', 0) * 1000 / SCALE * VEX, z1=hz(s['z1']), new=True, k=s.get('k')))
    elif 'l' in s:
        _l = LineString(s['l']).intersection(MODEL_BOX.buffer(-2))
        for _q in (getattr(_l, 'geoms', [_l])):
            if _q.geom_type == 'LineString' and _q.length > 3: FLAT.append(('line', [mm(x, y) for x, y in _q.coords], hz(s.get('z', 0))))
    elif 'tree' in s:
        x, y = s['tree']
        if MODEL_BOX.contains(Point(x, y)): FLAT.append(('tree', mm(x, y), s['r'] * 1000 / SCALE, hz(s['h'])))
    elif 'post' in s:
        x, y = s['post']
        if MODEL_BOX.contains(Point(x, y)): FLAT.append(('post', mm(x, y), 0, hz(s['h'])))
OCC = [(g, (b.get('lv') or 1) * 3.0) for g, b in D['blds']]
if os.environ.get('OCCLUDERS'):
    OCC += [(Polygon(o['r']), o['z1']) for o in json.load(open(os.environ['OCCLUDERS']))]
for g, hh in OCC:
    if not MODEL_BOX.intersects(g): continue
    for q in (g.geoms if hasattr(g, 'geoms') else [g]):
        if q.geom_type == 'Polygon' and q.area > 15:
            items.append(dict(r=[mm(x, y) for x, y in q.simplify(0.5).exterior.coords], z0=SLAB, z1=hz(hh), new=False))
items = [it for it in items if min(c[1] for c in it['r']) > PY + 1]          # only what stands behind the panel
for it in items:
    c = np.mean(np.array(it['r']), 0); it['d'] = math.hypot(c[0] - EYE[0], c[1] - EYE[1])
    if os.environ.get('CLEAR'): it['d'] = Polygon(it['r']).buffer(0).distance(Point(EYE[0], EYE[1]))   # nearest point: a long building behind a short one stays behind
items.sort(key=lambda it: it['d'])                                        # near first

occ_list, ENG, GREY = [], [], []
occ = Polygon()
for i, it in enumerate(items):
    sil, edges = prism(it['r'], it['z0'], it['z1'])
    if sil is None or sil.is_empty: continue
    if it['new']:
        for e in edges:
            v = e.difference(occ) if not occ.is_empty else e
            if not v.is_empty and v.length > 0.05: ENG.append(v)
    else:
        GREY.append(sil.difference(occ) if not occ.is_empty else sil)
    occ_list.append(sil)
    if len(occ_list) % 40 == 0: occ = unary_union([occ] + occ_list[-40:]).buffer(0)
    else: occ = unary_union([occ, sil]).buffer(0) if it['new'] or it['d'] < 400 else occ
occ = unary_union([occ] + occ_list).buffer(0) if occ_list else occ
CLEAR = bool(os.environ.get('CLEAR'))      # owner, 7 Dec 2026: "clearer lines, not running into each other"
if CLEAR:                                   # shared walls engraved once; no specks; ground drawings keep 0.8 mm clear of the buildings
    _bl = unary_union([l for g in ENG for l in (g.geoms if hasattr(g, 'geoms') else [g]) if l.geom_type == 'LineString' and l.length > 0.25])
    ENG = [l for l in (getattr(_bl, 'geoms', [_bl])) if l.length > 0.25]
    BKEEP = unary_union(ENG).buffer(0.8) if ENG else Polygon(); TKEPT = []
    FLAT.sort(key=lambda f: 0 if f[0] == 'tree' else 1)                   # trees first, then the lines go round them
for f in FLAT:
    if f[0] in ('ring', 'line'):
        pts = f[1] + ([f[1][0]] if f[0] == 'ring' else [])
        g = LineString([proj((x, y, f[2])) for x, y in pts])
    elif f[0] == 'tree':
        (x, y), r, h = f[1], f[2], f[3]
        g = unary_union([LineString([proj((x, y, SLAB)), proj((x, y, h - r))]), Point(proj((x, y, h - r * 0.8))).buffer(max(0.4, r * 0.8 * (PY - EYE[1]) / max(1, y - EYE[1])), 8).exterior])
        if CLEAR:                                                           # owner, 7 Dec 2026: a drawn tree — a thin trunk that forks, a loose, open, lobed crown
            k_ = (PY - EYE[1]) / max(1, y - EYE[1]); bx_, bz_ = proj((x, y, SLAB)); tz_ = proj((x, y, h + r * 0.3))[1]
            Hh, Ww = tz_ - bz_, max(1.6, r * 3.0 * k_); sd = (int(x * 7 + y * 13) % 997) / 997.0; fl = -1 if sd > 0.5 else 1
            G = lambda u, v: (bx_ + fl * u * Ww, bz_ + v * Hh)
            parts = [LineString([G(0, 0), G(0, 0.55)]), LineString([G(0, 0.55), G(-0.13, 0.70)]), LineString([G(0, 0.55), G(0.11, 0.72)]),
                     LineString([G(0, 0.62), G(0.03, 0.80)])]
            cu, cv, ru, rv = 0.0, 0.74, 0.46, 0.26; ph = sd * 6.28; pts = []
            for t in np.linspace(-1.2, 4.35, 90):                           # the crown: lobes round the top, open at the bottom where the branches come in
                rr = 1 + 0.16 * math.cos(5 * t + ph) + 0.06 * math.cos(9 * t)
                pts.append(G(cu + ru * rr * math.cos(t), cv + rv * rr * math.sin(t)))
            cut = int(30 + sd * 40)                                         # one more break in the outline: the crown stays airy
            parts += [LineString(pts[:cut]), LineString(pts[cut + 6:])]
            g = unary_union(parts)
    else:
        (x, y), h = f[1], f[3]; g = LineString([proj((x, y, SLAB)), proj((x, y, h))])
    if f[0] != 'ring' and f[1] is not None and (f[0] in ('tree', 'post') and f[1][1] <= PY + 1): continue
    v = g.difference(occ) if not occ.is_empty else g
    if CLEAR and not v.is_empty:
        if f[0] == 'tree':                                                  # a tree that would touch a building or another tree is left out
            if v.intersects(BKEEP) or any(v.distance(t_) < 0.6 for t_ in TKEPT[-60:]): continue
            TKEPT.append(v)
        else:
            v = v.difference(BKEEP)
            if TKEPT: v = v.difference(unary_union(TKEPT[-300:] if len(TKEPT) < 300 else TKEPT).buffer(0.5))
    if not v.is_empty and v.length > (0.4 if CLEAR else 0.05): ENG.append(v)
# the panel: as wide as the model, as high as the drawing needs (+ 15 mm), two tabs into the slot strip
lines_all = [l for g in ENG for l in (g.geoms if hasattr(g, 'geoms') else [g]) if l.geom_type == 'LineString']
zmax = max(max(c[1] for c in l.coords) for l in lines_all)
PW, PHT = PX1 - PX0, math.ceil((zmax + 15) / 10) * 10
# the panel's bottom edge stands in the printed groove (print_base_stl.py SLOT=…, groove floor at BOTTOM mm above the table);
# inside the model there are no tabs; at the south edge (no PANEL_Y) two tabs go into a strip
BOTTOM = float(os.environ.get('BOTTOM', 1.0 if os.environ.get('PANEL_Y') else 0.0)); TAB_H = 0.0
outline = [(0, BOTTOM), (PW, BOTTOM), (PW, PHT), (0, PHT), (0, BOTTOM)]
# alignment marks: the four corners of the base's fence corner and the frame's back corners, seen from the eye
marks = []
_qc = list(wd.design(D)['quarter'].exterior.coords)[:4]
for X, Y in [(441481, 4110337), (X0, Y1), (X1, Y1)] + _qc:
    marks.append(proj((*mm(X, Y), SLAB)))
os.makedirs(OUTD, exist_ok=True)
# ---- SVG (mm, panel bottom at y = PHT in SVG coordinates)
SX = lambda p: (p[0], PHT - p[1])          # SVG: panel top at 0, panel bottom edge at PHT - BOTTOM
def path(l): return 'M ' + ' L '.join('%.3f %.3f' % SX(c) for c in l.coords)
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="%.1fmm" height="%.1fmm" viewBox="0 0 %.3f %.3f">' % (PW, PHT - BOTTOM, PW, PHT - BOTTOM)]
svg.append('<g id="CUT" fill="none" stroke="#FF0000" stroke-width="0.01"><path d="%s"/></g>' % path(LineString(outline)))
svg.append('<g id="ENGRAVE" fill="none" stroke="#000000" stroke-width="0.1">' + ''.join('<path d="%s"/>' % path(l) for l in lines_all if l.length > 0.05) + '</g>')
svg.append('<g id="MARKS" fill="none" stroke="#0000FF" stroke-width="0.1">' + ''.join('<path d="M %.2f %.2f L %.2f %.2f M %.2f %.2f L %.2f %.2f"/>' % (x - 2, PHT - z, x + 2, PHT - z, x, PHT - z - 2, x, PHT - z + 2) for x, z in marks if 0 < x < PW and 0 < z < PHT) + '</g>')
svg.append('</svg>')
open(os.path.join(OUTD, 'panel_%s.svg' % NAME), 'w').write('\n'.join(svg))
# ---- preview: what the eye sees (grey: the printed base's buildings; red: the engraving)
K = float(os.environ.get('PREVIEW_K', 6)); im = Image.new('RGB', (int(PW * K), int((PHT + TAB_H) * K)), (250, 250, 248)); d = ImageDraw.Draw(im)
P = lambda c: (c[0] * K, (PHT - c[1]) * K)
d.polygon([P(proj((x, y, SLAB))) for x, y in [(0, PY + 1), (Wmm, PY + 1), (Wmm, Hmm), (0, Hmm)]], fill=(238, 236, 230))
_bi = D['base'].intersection(D['FR'])
for _q in (_bi.geoms if hasattr(_bi, 'geoms') else [_bi]):
    _q = _q.intersection(box(X0, Y0 + (PY + 1) * SCALE / 1000, X1, Y1))
    for _r in (_q.geoms if hasattr(_q, 'geoms') else [_q]):
        if _r.geom_type == 'Polygon': d.polygon([P(proj((*mm(*c), SLAB))) for c in _r.exterior.coords], fill=(226, 224, 218))
for g in GREY[::-1]:
    for q in (g.geoms if hasattr(g, 'geoms') else [g]):
        if q.geom_type == 'Polygon' and not q.is_empty and len(q.exterior.coords) > 2: d.polygon([P(c) for c in q.exterior.coords], fill=(205, 205, 200), outline=(160, 160, 155))
for l in lines_all: d.line([P(c) for c in l.coords], fill=(153, 43, 42), width=3 if CLEAR else 2)
d.line([P(c) for c in outline], fill=(255, 0, 0), width=2)
for x, z in marks: d.line([P((x - 2, z)), P((x + 2, z))], fill=(0, 0, 255), width=2); d.line([P((x, z - 2)), P((x, z + 2))], fill=(0, 0, 255), width=2)
im.save(os.path.join(OUTD, 'panel_%s_preview.png' % NAME))
print('panel %.0f x %.0f mm%.0s at %.0f mm from the model south edge, from x %.0f to %.0f mm · eye %.0f mm in front, %.0f mm above the table, x %.0f mm · %d engraved lines'
      % (PW, PHT - BOTTOM, '', PY, PX0, PX1, EYE_D, EYE_H, EX, len(lines_all)))
