"""Exercise 2.2 · the scenarios as 3D plans and 3D sections, second version (owner, 1 Dec 2026: "more detail, look at the examples;
plan it properly from the information; the part you design in 3D must stand out, everything around it shown but faded — do
not cut it away").
The manner of planning offices' drawings (Sasaki and the like: bird's-eye axonometric on pale paper, white context, the proposal
in one strong colour, black tags with icons on straight leaders, named arrows), in the studio colours (red and its shades, grey,
black). The design of each group is derived from what is there:
  fabric   the town's streets that reach Avenida de Poniente (the four crossings of groups.residents) go on across the strip on
           their own heading — as paths, streets or farm tracks; blocks stand on the avenue's line (PGOU: on the alignment);
  metro    the San Cayetano stop of the metro extension (Junta de Andalucía, PK 0+538–0+606) gets the strip's public space;
  heights  Churriana PGOU 2015 MC1 next door (ground + 2), the RD 118/2019 flight ceiling (1 m kept under it), and the view
           along Calle Santa Lucía to the Sierra Nevada (5.3°, kept open);
  data     Catastro buildings (floors x 3 m), OSM streets, parks, pitches and pools, the base fence.
FOCUS (full colour, windows, people) = the strip and its edges; the rest of the frame is drawn faded, not cut.
Programmes, sizes and positions are ours (schematic); no tree is drawn where none is mapped, except the groups' new planting.
Usage: python3 tools/ex22_pages/scen_axon.py <plan|section> <today|farmers|residents|municipality|developer|defence> <out.png>
  env FONT_DIR, TREE_TONE (red | olive | grey), TREE_MODULE (another tree_sprite.py). Not part of the site or of the tests."""
import os, sys, json, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union, substring
from shapely import affinity
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import groups, _ex22
try:                                                                  # owner, 1 Dec: trees drawn like the reference sheet (tree_sprite.py)
    import importlib.util as _ilu
    _tp = os.environ.get('TREE_MODULE') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tree_sprite.py')
    _spec = _ilu.spec_from_file_location('tree_sprite', _tp); tree_sprite = _ilu.module_from_spec(_spec); _spec.loader.exec_module(tree_sprite)
except Exception as _e:
    tree_sprite = None; print('tree_sprite not loaded:', _e)
TREE_H = 3.1                                                          # tree height = 3.1 x crown radius (r 2.4-2.8 m -> 7.5-8.7 m)
TREE_TONE = os.environ.get('TREE_TONE', 'red')                       # red (the owner's rule for these sheets) | olive (palette.js trees) | grey

MODE, GROUP, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
F = json.load(open(os.path.join(ROOT, 'data', 'ex22', 'frame.json'))); gd = groups.ground(F)
FD = os.environ.get('FONT_DIR', ''); _fc = {}
def fnt(w, s):
    k = (w, int(s))
    if k not in _fc: _fc[k] = ImageFont.truetype(os.path.join(FD, {'b': 'IBMPlexSans-SemiBold.ttf', 'r': 'IBMPlexSans-Regular.ttf'}[w]) if FD else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', int(s))
    return _fc[k]
RED, RDK, ROSE, RTINT, BLUSH = (153, 43, 42), (106, 32, 29), (190, 119, 119), (220, 183, 183), (241, 225, 225)
INK, DARK, G1, G2, G3, G4, G5, G6, WHITE = (26, 26, 26), (41, 16, 12), (241, 241, 241), (226, 226, 226), (205, 205, 205), (180, 180, 180), (140, 140, 140), (95, 95, 95), (255, 255, 255)
PAPER = (246, 244, 242)
rng = random.Random(3)
NAME = {'today': 'TODAY', 'farmers': 'FARMERS', 'residents': 'RESIDENTS', 'municipality': 'MUNICIPALITY', 'developer': 'INVESTOR', 'defence': 'MINISTRY OF DEFENCE'}
FADE = 0.68
fadec = lambda c, f=FADE: tuple(int(c[i] + (PAPER[i] - c[i]) * f) for i in range(3))

# ---- frame, strip, the local axes shared with the other scenario sheets
U, N = np.array(gd.U), np.array(gd.N); fl = gd.fence_line
O = fl.interpolate(fl.project(Point(443640, 4110812))); O = np.array([O.x, O.y])
to_w = lambda u, v: tuple(O + U * v - N * u)
to_l = lambda x, y: (float(-np.dot(np.array([x, y]) - O, N)), float(np.dot(np.array([x, y]) - O, U)))
FRAME = box(*F['frame'])
strip = unary_union([p for p in gd.parcels if p.contains(Point(443700, 4110820)) or p.contains(Point(443822, 4110818))])
R = groups.residents(F, gd)
STOP = Point(R.stop)
santa = unary_union([g for g, s in gd.streets if s.get('nm') == 'Calle Santa Lucía'])
avenue = unary_union([g for g, s in gd.streets if s.get('nm') == 'Avenida de Poniente' and s.get('hw') == 'secondary'])
TAN5 = math.tan(math.radians(5.3))

# the fabric: each town street that reaches the avenue goes on across the strip on its own heading
AXES = []
for c in R.crossings:
    cp = Point(c); best = None
    for g, s in gd.streets:
        if s.get('nm') == 'Avenida de Poniente' or s.get('hw') in ('footway', 'cycleway', 'path', 'steps', 'service'): continue
        cs = list(g.coords)
        for a, b in ((cs[-2], cs[-1]), (cs[1], cs[0])):
            if Point(b).distance(cp) < 18 and b[1] > cp.y - 30:
                dv = np.array(b) - np.array(a); n_ = np.linalg.norm(dv)
                if n_ > 1 and dv[1] < 0 and (best is None or Point(b).distance(cp) < best[0]): best = (Point(b).distance(cp), dv / n_)
    dvec = best[1] if best else -N
    ln = LineString([c, (c[0] + dvec[0] * 220, c[1] + dvec[1] * 220)])
    q = ln.intersection(strip.buffer(1.0))
    if not q.is_empty:
        q = q if q.geom_type == 'LineString' else max(q.geoms, key=lambda g: g.length)
        AXES.append(SimpleAx := (q, dvec))

# ---- each group's design (world coordinates)
def design(g):
    D = dict(solids=[], areas=[], lines=[], trees=[], people=[], arrows=[], tags=[], notes=[], limits=[], masts=[])
    def solid(poly, z1, lab=None, kind='new', icon=None, shop=False, z0=0.0):
        for q in (poly.geoms if hasattr(poly, 'geoms') else [poly]):
            if q.geom_type == 'Polygon' and q.area > 8: D['solids'].append(dict(g=q, z0=z0, z1=z1, kind=kind, lab=lab, icon=icon, shop=shop))
    axes_buf = lambda w: unary_union([a.buffer(w / 2, cap_style=2) for a, _ in AXES])
    def along(p, dvec, L, W):                                        # a rectangle L along dvec, W across, centred on p
        r = box(-L / 2, -W / 2, L / 2, W / 2); r = affinity.rotate(r, math.degrees(math.atan2(dvec[1], dvec[0])), origin=(0, 0)); return affinity.translate(r, p[0], p[1])
    adir = np.array(gd.U)                                             # the avenue/fence heading, ESE
    if g == 'today':
        D['areas'].append((strip, 'empty', 'THE EMPTY STRIP · 1.7 HA', 'field'))
        D['notes'] = ['Two empty parcels (16,736 m²) between Avenida de Poniente — the metro extension — and Calle Santa Lucía.',
                      '2,298 homes within 400 m · the flight ceiling over the strip is 13–17 m · the street looks at the Sierra Nevada.']
    if g == 'farmers':
        tracks = axes_buf(5)
        fields = strip.buffer(-3).difference(tracks)
        D['areas'].append((fields, 'fields', 'VEGA FIELDS ON THE STRIP', 'field'))
        D['areas'].append((tracks.intersection(strip), 'track', 'FARM TRACKS ON THE TOWN\'S STREET LINES', None))
        mk = along((STOP.x - N[0] * 18, STOP.y - N[1] * 18), adir, 42, 14).intersection(strip.buffer(-2)).difference(tracks)
        solid(mk, 5.0, 'FARMERS\' MARKET AT THE METRO · 1 FLOOR', icon='market')
        hall = along(to_w(-34, 40), adir, 26, 14).intersection(strip.buffer(-3))
        solid(hall, 6.0, 'FARM HALL AND STORE · 1 FLOOR', icon='hall')
        D['lines'].append((santa.parallel_offset(-7.5, 'left') if santa.geom_type == 'LineString' else santa, 'channel', 'NEW IRRIGATION CHANNEL', 'water'))
        for a, dv in AXES:
            for t in np.arange(6, a.length, 9):
                p = a.interpolate(t); D['trees'].append((p.x + dv[1] * 4, p.y - dv[0] * 4, 2.6))
        D['limits'].append((avenue.intersection(strip.buffer(16)), 'NO BUILDING BEYOND THE AVENUE LINE — FARMLAND'))
        D['arrows'].append((LineString([to_w(-50, 160), to_w(40, 200), to_w(110, 280)]), 'THE VEGA COMES BACK'))
        D['notes'] = ['The strip stays Vega farmland, cut only by farm tracks on the lines of the town\'s streets.',
                      'A farmers\' market at the San Cayetano metro stop, a farm hall, a new irrigation channel along Calle Santa Lucía.']
    if g == 'residents':
        D['areas'] += [(R.park, 'park', 'NEIGHBOURHOOD PARK', 'tree'), (R.allot, 'allot', f'ALLOTMENTS · {R.P["allot_n"]} PLOTS', 'field'),
                       (R.prom, 'path', 'PROMENADE ALONG THE FENCE', 'walk'), (R.play, 'square', 'PLAYGROUND', 'play'), (R.meadow, 'meadow', 'MEADOW', None)]
        D['areas'].append((R.paths.buffer(1.5), 'path', None, None))
        solid(R.hall, 6.0, 'COMMUNITY HALL · 2 FLOORS', icon='hall')
        D['trees'] += [(x, y, 2.8) for x, y in R.trees + R.row]
        D['arrows'].append((LineString([to_w(-30, 10), to_w(-40, 120), to_w(-60, 240)]), 'GREEN LINK CHURRIANA – ARMILLA'))
        D['notes'] = ['The strip becomes the neighbours\' park: allotments, a meadow, an orchard, a playground and a hall.',
                      'Paths continue the town\'s streets to the fence; a promenade with trees along it; the base stays.']
    if g == 'municipality':
        streets_new = axes_buf(10).intersection(strip)
        D['areas'].append((streets_new, 'street', 'THE TOWN\'S STREETS CONTINUED', 'walk'))
        sq = STOP.buffer(24).intersection(strip).difference(streets_new)
        D['areas'].append((sq, 'square', 'CIVIC SQUARE AT THE METRO', 'square'))
        # perimeter blocks on the avenue line (PGOU MC1: on the alignment, ground + 2, top floor 3 m back), between the streets
        front = strip.exterior.intersection(avenue.buffer(32))                       # the strip's line on the avenue side: the alignment
        band = front.buffer(14, cap_style=2, join_style=2).intersection(strip.buffer(-0.5)).difference(axes_buf(12)).difference(STOP.buffer(30))
        for q in (band.geoms if hasattr(band, 'geoms') else [band]):
            if q.area > 250: solid(q.minimum_rotated_rectangle.intersection(strip.buffer(-0.5)) if q.minimum_rotated_rectangle.area < q.area * 1.25 else q, 9.0, 'HOMES · PGOU MC1: GROUND + 2', icon='home')
        sch = along(to_w(-70, 200), adir, 40, 26).intersection(strip.buffer(-6)).difference(axes_buf(12))
        solid(sch, 8.0, 'SCHOOL / HEALTH CENTRE · 2 FLOORS', icon='school')
        D['areas'].append((along(to_w(-50, 200), adir, 40, 14).intersection(strip.buffer(-6)).difference(axes_buf(12)), 'square', 'SCHOOL YARD', None))
        D['areas'].append((santa.buffer(16).intersection(strip).difference(streets_new), 'park', 'VIEW PARK ALONG CALLE SANTA LUCÍA', 'tree'))
        for a, dv in AXES:
            for t in np.arange(8, a.length, 10):
                p = a.interpolate(t); D['trees'].append((p.x + dv[1] * 6, p.y - dv[0] * 6, 2.4)); D['trees'].append((p.x - dv[1] * 6, p.y + dv[0] * 6, 2.4))
        for a, dv in AXES[:3]:
            e = Point(a.coords[-1]); D['arrows'].append((LineString([e.coords[0], (e.x + dv[0] * 55, e.y + dv[1] * 55)]), ''))
        D['arrows'][-1] = (D['arrows'][-1][0], 'STREETS GO ON INTO THE BASE')
        D['notes'] = ['The town\'s streets go on across the strip; homes on the avenue line in the neighbours\' form (ground + 2).',
                      'A civic square at the metro stop, a school or health centre, a park that keeps the view along Calle Santa Lucía open.']
    if g == 'developer':
        Dv = groups.developer(F, gd)
        cut = axes_buf(12)
        for b in Dv.B:
            q = b.g.difference(cut)
            solid(q, b.floors * 3.0, f'HOMES · {b.floors} FLOORS' + (' · SHOPS' if b.shop else ''), icon='home', shop=b.shop)
        for r in Dv.grid2c: solid(r, 15.0, 'PHASE 2 · ONLY IF THE BASE LEAVES', kind='ghost', icon='home')
        D['areas'] += [(Dv.sq, 'square', 'STATION SQUARE', 'square'), (Dv.court, 'park', 'PRIVATE GARDEN COURTS', 'tree'), (cut.intersection(strip), 'street', 'ACCESS STREETS ON THE TOWN\'S LINES', 'walk')]
        D['notes'] = [f'{len(Dv.B)} housing blocks of {Dv.P["fl_min"]}–{Dv.P["fl_max"]} floors, each 1 m under the flight ceiling: ≈ {Dv.P["dw1"]:.0f} homes (estimate, 100 m² each).',
                      'Shops on Avenida de Poniente facing the metro; phase 2 on the base only if the base leaves and the easements are lifted.']
    if g == 'defence':
        M = groups.defence(F, gd)
        D['areas'] += [(strip.buffer(-2), 'meadow', 'OPEN MEADOW — NO BUILDINGS, NO GATHERINGS', 'shield'), (M.clear, 'band', 'CLEAR ZONE · 6 M', None), (M.road, 'road', 'PATROL ROAD', None)]
        D['lines'].append((M.inner_fence, 'fence', 'INNER FENCE', 'shield'))
        D['masts'] += M.masts
        D['limits'].append((gd.fence_line.intersection(FRAME), 'SECURITY BAND — NOTHING WITHIN 11 M OF THE FENCE'))
        D['notes'] = ['The base stays closed and its 2019 easements stay.', 'Outside the fence the strip stays an open meadow; inside, a clear zone, an inner fence, a patrol road and masts.']
    return D


DS = design(GROUP)
FOCUS = unary_union([strip.buffer(26), gd.fence_line.buffer(26).intersection(strip.buffer(70))])
if MODE == 'section':
    VC = 40.0
    lslab = box(-140, VC, 55, 125)
    SLAB = affinity.affine_transform(lslab, [-N[0], U[0], -N[1], U[1], O[0], O[1]])
    FOCUS = SLAB
    FRONT = affinity.affine_transform(box(-2000, VC, 2000, 3000), [-N[0], U[0], -N[1], U[1], O[0], O[1]])   # everything beyond the cut
    DRAW = FRAME.intersection(FRONT)
else:
    DRAW = FRAME

# ---- camera
SS = 2; W, H = 3840, 2160
if MODE == 'plan': PHI, TH = math.radians(18), math.radians(42)
else: PHI, TH = math.radians(107.1 - 10), math.radians(10)
cphi, sphi, cth, sth = math.cos(PHI), math.sin(PHI), math.cos(TH), math.sin(TH)
rot = lambda x, y: (x * cphi - y * sphi, x * sphi + y * cphi)
cx0, cy0 = FOCUS.centroid.x, FOCUS.centroid.y
def raw(x, y, z): xr, yr = rot(x - cx0, y - cy0); return xr, -(yr * sth + z * cth)
fp = [raw(x, y, 0) for x, y in FOCUS.convex_hull.exterior.coords] + [raw(x, y, 18) for x, y in FOCUS.convex_hull.exterior.coords]
TOP, BOT = 560, 170
SC = min(W * (0.86 if MODE == 'plan' else 0.92) / (max(p[0] for p in fp) - min(p[0] for p in fp)), (H - TOP - BOT) * (0.92 if MODE == 'plan' else 0.62) / (max(p[1] for p in fp) - min(p[1] for p in fp)))
OX = W / 2 - (max(p[0] for p in fp) + min(p[0] for p in fp)) / 2 * SC
OY = TOP + (H - TOP - BOT) / 2 - (max(p[1] for p in fp) + min(p[1] for p in fp)) / 2 * SC + (0 if MODE == 'plan' else 140)
def P(x, y, z, k=SS): a, b = raw(x, y, z); return ((a * SC + OX) * k, (b * SC + OY) * k)
depth = lambda x, y, z: rot(x - cx0, y - cy0)[1] * cth - z * sth
VIEW = (0.0, -cth, sth)
infocus = lambda geom: FOCUS.buffer(2).contains(geom.representative_point() if hasattr(geom, 'representative_point') else Point(geom))

big = Image.new('RGB', (W * SS, H * SS), PAPER)
if MODE == 'section':                                                # a pale sky behind the section
    sky = Image.new('L', (1, H * SS)); sky.putdata([int(255 * min(1, y / (H * SS * 0.7))) for y in range(H * SS)])
    big = Image.composite(Image.new('RGB', big.size, PAPER), Image.new('RGB', big.size, (236, 236, 236)), sky.resize(big.size))
d = ImageDraw.Draw(big, 'RGBA')
def gpoly(g, fill, outline=None, w=0, z=0.0, fade=None):
    for q in (g.geoms if hasattr(g, 'geoms') else [g]):
        if q.geom_type != 'Polygon' or q.is_empty or q.area < 0.3: continue
        f_ = fade if fade is not None else (0 if infocus(q) else FADE)
        fl_ = (fadec(fill[:3], f_) + ((fill[3],) if len(fill) == 4 else ())) if f_ else fill
        ol_ = (fadec(outline, f_) if f_ else outline) if outline else None
        d.polygon([P(x, y, z) for x, y in q.exterior.coords], fill=fl_, outline=ol_, width=w)
        for h in q.interiors: d.polygon([P(x, y, z) for x, y in h.coords], fill=fadec(WHITE, f_) if f_ else WHITE)

# ---- ground: the frame, the base, parks, pitches and pools, streets with their markings, the metro
gpoly(DRAW, WHITE)
gpoly(gd.base.intersection(DRAW), G1)
for p in F['parks']: gpoly(_ex22.poly(p['r'][0]).intersection(DRAW), (236, 234, 228), G3, SS)
for pl in F['places']:
    q = _ex22.poly(pl['r'][0]).intersection(DRAW)
    if q.is_empty: continue
    if pl['kind'] == 'pitch': gpoly(q, (228, 226, 220), WHITE, SS * 2)
    elif pl['kind'] == 'swimming_pool': gpoly(q, (214, 220, 224), WHITE, SS * 2)
WID = {'secondary': 13, 'tertiary': 11, 'residential': 8, 'unclassified': 8, 'service': 5, 'living_street': 6, 'pedestrian': 5, 'footway': 2.5, 'cycleway': 2.5, 'path': 2, 'steps': 2}
for g, s in gd.streets:
    q = g.buffer(WID.get(s.get('hw'), 6) / 2, cap_style=2).intersection(DRAW)
    gpoly(q, (250, 250, 249) if s.get('hw') in ('footway', 'cycleway', 'pedestrian') else (238, 238, 238), G3, SS)
for g, s in gd.streets:                                              # centre lines on the main streets
    if s.get('hw') not in ('secondary', 'tertiary'): continue
    q = g.intersection(DRAW)
    for seg in (q.geoms if hasattr(q, 'geoms') else [q]):
        if seg.is_empty or seg.length < 4: continue
        f_ = 0 if infocus(seg) else FADE
        for t in np.arange(0, seg.length - 3, 7):
            a, b = seg.interpolate(t), seg.interpolate(t + 3); d.line([P(a.x, a.y, 0.02), P(b.x, b.y, 0.02)], fill=fadec(WHITE, f_) if f_ else WHITE, width=SS * 2)
for c in R.crossings:                                                # zebra crossings over the avenue
    cp = Point(c); f_ = 0 if infocus(cp) else FADE
    for k in range(-3, 4):
        st = affinity.rotate(box(-0.4, -6, 0.4, 6), math.degrees(math.atan2(U[1], U[0])), origin=(0, 0)); st = affinity.translate(st, c[0] + U[0] * k * 1.2, c[1] + U[1] * k * 1.2)
        gpoly(st.intersection(DRAW), WHITE, None, 0, 0.03, f_)
track = unary_union([LineString(r[0]) for m_ in F['metro_ext'] for r in m_['r']]).intersection(DRAW)
for seg in (track.geoms if hasattr(track, 'geoms') else [track]):
    if seg.is_empty or seg.length < 4: continue
    for off in (-0.72, 0.72):
        try: s2 = seg.parallel_offset(off, 'left')
        except Exception: continue
        for s3 in (s2.geoms if hasattr(s2, 'geoms') else [s2]):
            if not s3.is_empty: d.line([P(x, y, 0.05) for x, y in s3.coords], fill=fadec(G6, 0 if infocus(s3) else FADE), width=SS * 2)
plat = R.platform.buffer(3.2, cap_style=2).difference(R.platform.buffer(1.3, cap_style=2)).intersection(DRAW)
gpoly(plat, G3, G5, SS, 0.35)

# ---- group areas, with their textures
AF = {'fields': (RTINT, 'rows'), 'track': ((236, 230, 224), None), 'park': (BLUSH, 'dots'), 'allot': (RTINT, 'plots'), 'path': ((250, 240, 240), None),
      'square': (ROSE, 'paving'), 'meadow': (G2, 'grass'), 'band': (RTINT, None), 'road': (G4, None), 'empty': (BLUSH, 'hatch'), 'street': ((236, 236, 236), None)}
for g, kind, lab, icon in DS['areas']:
    col, pat = AF[kind]; gg = g.intersection(DRAW)
    gpoly(gg, col + (255,))
    for q in (gg.geoms if hasattr(gg, 'geoms') else [gg]):
        if q.geom_type != 'Polygon' or q.is_empty or not pat: continue
        f_ = 0 if infocus(q) else FADE; mnx, mny, mxx, mxy = q.bounds
        if pat in ('rows', 'hatch', 'grass'):
            dv = AXES[0][1] if AXES else -N; step = {'rows': 2.6, 'hatch': 6.0, 'grass': 4.0}[pat]
            for t in np.arange(-400, 400, step):
                p0 = (q.centroid.x + dv[1] * t - dv[0] * 400, q.centroid.y - dv[0] * t - dv[1] * 400); p1 = (p0[0] + dv[0] * 800, p0[1] + dv[1] * 800)
                s_ = LineString([p0, p1]).intersection(q)
                for e in (s_.geoms if hasattr(s_, 'geoms') else [s_]):
                    if e.is_empty or e.length < 1: continue
                    d.line([P(*e.coords[0], 0.03), P(*e.coords[-1], 0.03)], fill=fadec(ROSE if pat == 'rows' else G4, f_) + (150,), width=SS)
        if pat == 'plots':
            d.polygon([P(x, y, 0.03) for x, y in q.exterior.coords], outline=fadec(RDK, f_), width=SS)
        if pat == 'paving':
            for t in np.arange(mnx, mxx, 3):
                s_ = LineString([(t, mny), (t, mxy)]).intersection(q)
                for e in (s_.geoms if hasattr(s_, 'geoms') else [s_]):
                    if not e.is_empty and e.length > 1: d.line([P(*e.coords[0], 0.03), P(*e.coords[-1], 0.03)], fill=fadec(WHITE, f_) + (120,), width=SS)
        if pat == 'dots':
            for _ in range(int(q.area / 14)):
                x, y = rng.uniform(mnx, mxx), rng.uniform(mny, mxy)
                if q.contains(Point(x, y)): px_, py_ = P(x, y, 0); d.ellipse([px_ - SS * 2, py_ - SS * 2, px_ + SS * 2, py_ + SS * 2], fill=fadec(ROSE, f_) + (130,))

# ---- solids: Catastro buildings and the group's volumes; shadows first
SOL = []
for g, b in gd.blds:
    q = g.intersection(DRAW)
    for qq in (q.geoms if hasattr(q, 'geoms') else [q]):
        if qq.geom_type == 'Polygon' and qq.area > 3: SOL.append(dict(g=qq, z0=0.0, z1=(b.get('lv') or 1) * 3.0, kind='ex', lab=None, icon=None, shop=False))
for s in DS['solids']:
    q = s['g'].intersection(DRAW)
    for qq in (q.geoms if hasattr(q, 'geoms') else [q]):
        if qq.geom_type == 'Polygon' and qq.area > 3: SOL.append(dict(s, g=qq))
for s in SOL: s['focus'] = infocus(s['g'])
SUN = np.array([0.5, -0.42])
sh = Image.new('L', big.size, 0); sd = ImageDraw.Draw(sh)
for s in SOL:
    if s['kind'] == 'ghost': continue
    t = SUN * s['z1']; ring = list(s['g'].exterior.coords); a_ = 255 if s['focus'] else 110
    sd.polygon([P(x + t[0], y + t[1], 0) for x, y in ring], fill=a_)
    for a, b in zip(ring, ring[1:]): sd.polygon([P(*a, 0), P(*b, 0), P(b[0] + t[0], b[1] + t[1], 0), P(a[0] + t[0], a[1] + t[1], 0)], fill=a_)
for x, y, r in DS['trees']:
    if not DRAW.contains(Point(x, y)): continue
    hc = TREE_H * r - r * 0.9; t = SUN * hc; a_ = 170 if infocus(Point(x, y)) else 70
    crown = [(x + t[0] + r * 0.95 * math.cos(k), y + t[1] + r * 0.95 * math.sin(k)) for k in np.linspace(0, 2 * math.pi, 28)]
    sd.polygon([P(px_, py_, 0) for px_, py_ in crown], fill=a_)
    sd.line([P(x, y, 0), P(x + SUN[0] * (hc - r * 0.6), y + SUN[1] * (hc - r * 0.6), 0)], fill=a_, width=int(SS * 0.35 * SC))
sh = sh.filter(ImageFilter.GaussianBlur(5 * SS))
big.paste((80, 74, 70), (0, 0), sh.point(lambda v: int(v * 0.24)))
d = ImageDraw.Draw(big, 'RGBA')

items = []
CUT = None
if MODE == 'section': CUT = affinity.affine_transform(LineString([(-2000, VC), (2000, VC)]), [-N[0], U[0], -N[1], U[1], O[0], O[1]])
for s in SOL:
    ring = list(s['g'].simplify(0.2).exterior.coords)
    if Polygon(ring).exterior.is_ccw: ring = ring[::-1]
    for a, b in zip(ring, ring[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]; ln = math.hypot(dx, dy)
        if ln < 0.05: continue
        nx, ny = -dy / ln, dx / ln
        if rot(nx, ny)[1] * VIEW[1] <= 0: continue
        cut = CUT is not None and CUT.distance(Point(a)) < 0.4 and CUT.distance(Point(b)) < 0.4
        shade = 0.78 + 0.22 * abs(nx)
        items.append((depth((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (s['z0'] + s['z1']) / 2), 'wall', (a, b), s, cut, shade))
    c = Polygon(ring).centroid; items.append((depth(c.x, c.y, s['z1']) - 0.05, 'roof', ring, s, False, 1))
for x, y, r in DS['trees']:
    if DRAW.contains(Point(x, y)): items.append((depth(x, y, 4), 'tree', (x, y, r), None, False, 1))
for x, y in DS['masts']:
    if DRAW.contains(Point(x, y)): items.append((depth(x, y, 5), 'mast', (x, y), None, False, 1))
# people: on Calle Santa Lucía, at the stop, in the group's public spaces (for scale)
spots = [Point(santa.interpolate(t, normalized=True).x + N[0] * 4, santa.interpolate(t, normalized=True).y + N[1] * 4) for t in np.linspace(0.1, 0.9, 7)] if santa.geom_type == 'LineString' else []
spots += [Point(STOP.x - N[0] * 5 + U[0] * k, STOP.y - N[1] * 5 + U[1] * k) for k in (-12, -4, 6)]
for g, kind, lab, icon in DS['areas']:
    if kind in ('park', 'square', 'path', 'fields', 'allot', 'street', 'meadow') and not g.is_empty:
        for _ in range(4 if kind != 'fields' else 3):
            mnx, mny, mxx, mxy = g.bounds
            for _t in range(30):
                p = Point(rng.uniform(mnx, mxx), rng.uniform(mny, mxy))
                if g.contains(p): spots.append(p); break
for p in spots:
    if DRAW.contains(p) and not any(s['g'].contains(p) for s in SOL): items.append((depth(p.x, p.y, 1), 'person', (p.x, p.y, rng.randint(0, 3)), None, False, 1))

def window_row(a, b, z0, z1, col, f_):
    ln = math.hypot(b[0] - a[0], b[1] - a[1])
    if ln < 4: return
    n = int(ln // 3.4)
    for fl_ in range(int((z1 - z0 + 0.2) // 3)):
        zb = z0 + fl_ * 3 + 0.9
        for i in range(n):
            t0, t1 = (i + 0.3) / n, (i + 0.7) / n
            p0 = (a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0); p1 = (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)
            d.polygon([P(*p0, zb), P(*p1, zb), P(*p1, zb + 1.4), P(*p0, zb + 1.4)], fill=fadec(col, f_))

cut_labels = []
_TREES = {}
for dep, typ, geo, s, cut, shade in sorted(items, key=lambda t: -t[0]):
    if typ == 'wall':
        a, b = geo; z0, z1 = s['z0'], s['z1']; f_ = 0 if s['focus'] else FADE
        pts = [P(*a, z0), P(*b, z0), P(*b, z1), P(*a, z1)]
        if s['kind'] == 'ex': fill, out = (DARK if cut else tuple(int(c * shade) for c in G2)), G4
        elif s['kind'] == 'ghost': fill, out = BLUSH, ROSE
        else: fill, out = (RDK if cut else tuple(int(c * shade) for c in RED)), RDK
        if s['kind'] == 'ghost': d.polygon(pts, fill=fadec(fill, f_) + (90,), outline=fadec(out, f_) + (200,), width=SS)
        else: d.polygon(pts, fill=fadec(fill, f_), outline=fadec(out, f_), width=SS)
        if cut:
            for zf in np.arange(z0 + 3, z1 - 0.1, 3): d.line([P(*a, zf), P(*b, zf)], fill=WHITE + (210,), width=SS * 2)
            if s['kind'] == 'new' and s['lab']: cut_labels.append((a, b, z0, z1, s['lab']))
        elif s['focus'] and s['kind'] != 'ghost' and z1 - z0 >= 3:
            window_row(a, b, z0 + (3.0 if s['shop'] else 0), z1, (95, 95, 95) if s['kind'] == 'ex' else RDK, 0)
            if s['shop']:                                              # a shop front: glass and an awning
                d.polygon([P(*a, 0.3), P(*b, 0.3), P(*b, 2.6), P(*a, 2.6)], fill=(255, 255, 255, 170))
                d.line([P(*a, 3.0), P(*b, 3.0)], fill=DARK, width=SS * 3)
    elif typ == 'roof':
        ring = geo; f_ = 0 if s['focus'] else FADE
        fill = WHITE if s['kind'] == 'ex' else (BLUSH if s['kind'] == 'ghost' else ROSE)
        if s['kind'] == 'ghost': d.polygon([P(x, y, s['z1']) for x, y in ring], fill=fadec(fill, f_) + (90,), outline=fadec(ROSE, f_), width=SS)
        else:
            d.polygon([P(x, y, s['z1']) for x, y in ring], fill=fadec(fill, f_), outline=fadec(G4 if s['kind'] == 'ex' else RDK, f_), width=SS)
            if s['focus'] and s['kind'] == 'new':                     # a parapet line
                inner = Polygon(ring).buffer(-0.6)
                if not inner.is_empty and inner.geom_type == 'Polygon': d.line([P(x, y, s['z1']) for x, y in inner.exterior.coords], fill=RDK + (140,), width=SS)
    elif typ == 'tree' and tree_sprite is not None:
        x, y, r = geo; f_ = 0 if infocus(Point(x, y)) else FADE; bx, by = P(x, y, 0)
        hp = int(round(TREE_H * r * cth * SC * SS / 4.0)) * 4                # its height on the canvas, in steps of 4 px (cache)
        seed = int(abs(x * 7.13 + y * 3.71)) % 12; shape = tree_sprite.SHAPES[seed % len(tree_sprite.SHAPES)]
        key = (seed, shape, hp, round(f_, 2))
        if key not in _TREES: _TREES[key] = tree_sprite.make_tree(hp, seed, tone=TREE_TONE, fade=f_, shape=shape)
        spr, (ax, ay) = _TREES[key]
        big.paste(spr, (int(round(bx - ax)), int(round(by - ay))), spr)
    elif typ == 'tree':
        x, y, r = geo; f_ = 0 if infocus(Point(x, y)) else FADE; bx, by = P(x, y, 0); tx, ty = P(x, y, 4.8); rr = r * SC * SS
        d.line([(bx, by), (tx, ty)], fill=fadec(G6, f_), width=SS * 2)
        d.ellipse([tx - rr, ty - rr * 1.05, tx + rr, ty + rr * 0.95], fill=fadec(RTINT, f_) + (240,), outline=fadec(ROSE, f_), width=SS)
        d.ellipse([tx - rr * 0.6, ty - rr * 0.8, tx + rr * 0.05, ty - rr * 0.15], fill=fadec(BLUSH, f_) + (220,))
    elif typ == 'mast':
        x, y = geo; bx, by = P(x, y, 0); tx, ty = P(x, y, 9)
        d.line([(bx, by), (tx, ty)], fill=INK, width=SS * 3); d.ellipse([tx - SS * 7, ty - SS * 7, tx + SS * 7, ty + SS * 7], fill=INK)
    elif typ == 'person':
        x, y, k = geo; f_ = 0 if infocus(Point(x, y)) else FADE; col = fadec((70, 66, 64) if k % 2 else RDK, f_)
        bx, by = P(x, y, 0); hx, hy = P(x, y, 1.75); hp = by - hy; w_ = max(SS * 2, hp * 0.24)
        d.ellipse([bx - w_ * 0.42, hy, bx + w_ * 0.42, hy + w_ * 0.84], fill=col)
        d.polygon([(bx - w_ * 0.5, hy + w_ * 0.95), (bx + w_ * 0.5, hy + w_ * 0.95), (bx + w_ * 0.36, by - hp * 0.42), (bx - w_ * 0.36, by - hp * 0.42)], fill=col)
        d.line([(bx - w_ * 0.18, by - hp * 0.42), (bx - w_ * 0.28 - (k % 2) * w_ * 0.2, by)], fill=col, width=max(SS, int(w_ * 0.28)))
        d.line([(bx + w_ * 0.18, by - hp * 0.42), (bx + w_ * 0.3, by)], fill=col, width=max(SS, int(w_ * 0.28)))

# the tram at San Cayetano (planned extension, not yet in service) and the fence
tram = R.platform.buffer(1.3, cap_style=2).intersection(DRAW)
if not tram.is_empty:
    f_ = 0 if infocus(tram) else FADE
    for z_ in (0.4,): pass
    ring = list(tram.exterior.coords)
    d.polygon([P(x, y, 3.4) for x, y in ring], fill=fadec(G2, f_), outline=fadec(G6, f_), width=SS)
    for a, b in zip(ring, ring[1:]):
        nr = rot(-(b[1] - a[1]), b[0] - a[0])
        if nr[1] * VIEW[1] < 0: d.polygon([P(*a, 0.4), P(*b, 0.4), P(*b, 3.4), P(*a, 3.4)], fill=fadec(G3, f_), outline=fadec(G6, f_), width=SS)
fen = gd.fence_line.intersection(DRAW)
for seg in (fen.geoms if hasattr(fen, 'geoms') else [fen]):
    if seg.length < 2: continue
    pts_ = [seg.interpolate(t) for t in np.arange(0, seg.length, 2.5)]
    for i in range(len(pts_) - 1):
        f_ = 0 if infocus(pts_[i]) else FADE
        d.line([P(pts_[i].x, pts_[i].y, 2.5), P(pts_[i + 1].x, pts_[i + 1].y, 2.5)], fill=fadec(INK, f_), width=SS * 2)
        if i % 2 == 0: d.line([P(pts_[i].x, pts_[i].y, 0), P(pts_[i].x, pts_[i].y, 2.5)], fill=fadec(INK, f_), width=SS)
for g, kind, lab, icon in DS['lines']:
    gg = g.intersection(DRAW)
    for seg in (gg.geoms if hasattr(gg, 'geoms') else [gg]):
        if seg.is_empty or seg.length < 2: continue
        d.line([P(x, y, 0.1 if kind == 'channel' else 2.2) for x, y in seg.coords], fill=G6 if kind == 'channel' else RDK, width=SS * (7 if kind == 'channel' else 3))

# ---- the rules: the view corridor along Calle Santa Lucía, the limits
eye_v = VC if MODE == 'section' else -10
VF = 430 if MODE == 'plan' else 230
cor = Polygon([to_w(-7.5, eye_v), to_w(-7.5 - VF * math.tan(math.radians(8)), VF), to_w(-7.5 + VF * math.tan(math.radians(8)), VF)]).intersection(DRAW)
zv = lambda x, y: 1.6 + max(0, to_l(x, y)[1] - eye_v) * TAN5
for q in (cor.geoms if hasattr(cor, 'geoms') else [cor]):
    if q.geom_type == 'Polygon' and not q.is_empty: d.polygon([P(x, y, zv(x, y)) for x, y in q.exterior.coords], fill=ROSE + (50,), outline=ROSE + (210,), width=SS * 2)
ex_, ey_ = P(*to_w(-7.5, eye_v), 1.6); d.ellipse([ex_ - SS * 9, ey_ - SS * 9, ex_ + SS * 9, ey_ + SS * 9], fill=RDK, outline=WHITE, width=SS * 2)
for g, lab in DS['limits']:
    gg = g.intersection(DRAW)
    for seg in (gg.geoms if hasattr(gg, 'geoms') else [gg]):
        if seg.is_empty or seg.length < 2: continue
        cs = list(seg.coords); d.line([P(x, y, 0.1) for x, y in cs], fill=INK, width=SS * 6)
        for (ax_, ay_), (bx_, by_) in zip(cs, cs[1:]): d.polygon([P(ax_, ay_, 0), P(bx_, by_, 0), P(bx_, by_, 5), P(ax_, ay_, 5)], fill=INK + (26,))
        d.line([P(x, y, 5) for x, y in cs], fill=INK + (150,), width=SS * 2)
if MODE == 'section':                                                 # the ceiling as a sheet, the ground cut band
    us_, vs_ = np.arange(-140, 55.1, 5.0), np.arange(VC, 125.1, 8.5)
    Z = np.array([[_ex22.allowed_at(F, *to_w(u, v)) for u in us_] for v in vs_])
    for j in range(len(vs_) - 1):
        for i in range(len(us_) - 1):
            q = [Z[j, i], Z[j, i + 1], Z[j + 1, i + 1], Z[j + 1, i]]
            if all(np.isfinite(q)) and max(q) < 40: d.polygon([P(*to_w(us_[i], vs_[j]), q[0]), P(*to_w(us_[i + 1], vs_[j]), q[1]), P(*to_w(us_[i + 1], vs_[j + 1]), q[2]), P(*to_w(us_[i], vs_[j + 1]), q[3])], fill=G5 + (14,))
    for j in (0, len(vs_) - 1):
        cp = [P(*to_w(u, vs_[j]), z) for u, z in zip(us_, Z[j]) if np.isfinite(z) and z < 40]
        for i in range(0, len(cp) - 1, 2): d.line([cp[i], cp[i + 1]], fill=INK + (255 if j == 0 else 110,), width=SS * (2 if j == 0 else 1))
    a_, b_ = P(*to_w(-140, VC), 0), P(*to_w(55, VC), 0)
    d.polygon([a_, b_, (b_[0], b_[1] + 34 * SS), (a_[0], a_[1] + 34 * SS)], fill=DARK)
    for _ in range(140):
        t = rng.uniform(0, 1); x = a_[0] + (b_[0] - a_[0]) * t; y = a_[1] + (b_[1] - a_[1]) * t + rng.uniform(8, 30) * SS
        d.ellipse([x - SS * 2, y - SS * 2, x + SS * 2, y + SS * 2], fill=G5)

# arrows (plan only): thick, red, with a pale tail and their name
def arrow(line, label):
    pts_ = LineString([P(x, y, 0.3) for x, y in line.coords])
    if pts_.length < 40: return
    sm = [pts_.interpolate(t) for t in np.linspace(0, pts_.length, 70)]; wpx = 30 * SS; left, right = [], []
    for i, p in enumerate(sm):
        q, o = sm[min(i + 1, 69)], sm[max(i - 1, 0)]; tx, ty = q.x - o.x, q.y - o.y; nn = math.hypot(tx, ty) or 1; nx, ny = -ty / nn, tx / nn
        w_ = wpx * (0.3 + 0.7 * i / 69); left.append((p.x + nx * w_ / 2, p.y + ny * w_ / 2)); right.append((p.x - nx * w_ / 2, p.y - ny * w_ / 2))
    for i in range(0, 64, 2):
        a = int(60 + 160 * i / 64); d.polygon([left[i], left[i + 2], right[i + 2], right[i]], fill=RED + (a,))
    e, b4 = sm[-1], sm[-6]; tx, ty = e.x - b4.x, e.y - b4.y; nn = math.hypot(tx, ty) or 1; ux, uy = tx / nn, ty / nn; nx, ny = -uy, ux
    d.polygon([(e.x + ux * 24 * SS, e.y + uy * 24 * SS), (b4.x + nx * wpx * 1.15, b4.y + ny * wpx * 1.15), (b4.x - nx * wpx * 1.15, b4.y - ny * wpx * 1.15)], fill=RED + (235,))
    if not label: return
    m, m2 = sm[35], sm[38]; ang = math.degrees(math.atan2(-(m2.y - m.y), m2.x - m.x)); ang = ang - 180 if ang > 90 else ang + 180 if ang < -90 else ang
    f = fnt('b', 36 * SS); tw = int(d.textlength(label, font=f)) + 30
    timg = Image.new('RGBA', (tw, 70 * SS), (0, 0, 0, 0)); ImageDraw.Draw(timg).text((15, 35 * SS), label, font=f, fill=RDK, anchor='lm', stroke_width=6 * SS, stroke_fill=WHITE)
    timg = timg.rotate(ang, expand=True, resample=Image.BICUBIC); big.paste(timg, (int(m.x - timg.width / 2), int(m.y - timg.height / 2 - 40 * SS)), timg)
for g, lab in (DS['arrows'] if MODE == 'plan' else []): arrow(g, lab)

img = big.resize((W, H), Image.LANCZOS); d = ImageDraw.Draw(img, 'RGBA')
Pf = lambda x, y, z: P(x, y, z, 1)

# ---- icons and tags (black boxes, white capitals, a red icon disc, straight leaders, in rows above the drawing)
def icon(cx, cy, r, kind):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline=WHITE, width=3); w = WHITE; k = r * 0.55
    if kind == 'home': d.polygon([(cx - k, cy + k * 0.8), (cx - k, cy - k * 0.1), (cx, cy - k * 0.9), (cx + k, cy - k * 0.1), (cx + k, cy + k * 0.8)], outline=w, width=3)
    elif kind == 'market': d.rectangle([cx - k, cy - k * 0.1, cx + k, cy + k * 0.8], outline=w, width=3); d.polygon([(cx - k * 1.1, cy - k * 0.1), (cx - k * 0.8, cy - k * 0.8), (cx + k * 0.8, cy - k * 0.8), (cx + k * 1.1, cy - k * 0.1)], outline=w, width=3)
    elif kind == 'school': d.polygon([(cx - k, cy - k * 0.2), (cx, cy - k * 0.8), (cx + k, cy - k * 0.2), (cx, cy + k * 0.3)], outline=w, width=3); d.line([(cx - k * 0.5, cy + k * 0.05), (cx - k * 0.5, cy + k * 0.7), (cx + k * 0.5, cy + k * 0.7), (cx + k * 0.5, cy + k * 0.05)], fill=w, width=3)
    elif kind == 'tree': d.ellipse([cx - k * 0.7, cy - k, cx + k * 0.7, cy + k * 0.3], outline=w, width=3); d.line([(cx, cy + k * 0.3), (cx, cy + k)], fill=w, width=3)
    elif kind == 'field': [d.line([(cx - k + i * k * 0.5, cy + k * 0.8), (cx - k * 0.6 + i * k * 0.5, cy - k * 0.8)], fill=w, width=3) for i in range(4)]
    elif kind == 'water': d.polygon([(cx, cy - k), (cx + k * 0.6, cy + k * 0.2), (cx, cy + k * 0.8), (cx - k * 0.6, cy + k * 0.2)], outline=w, width=3)
    elif kind == 'hall': d.rectangle([cx - k, cy - k * 0.5, cx + k, cy + k * 0.8], outline=w, width=3); d.line([(cx - k * 1.1, cy - k * 0.5), (cx, cy - k), (cx + k * 1.1, cy - k * 0.5)], fill=w, width=3)
    elif kind == 'shield': d.polygon([(cx - k * 0.8, cy - k * 0.7), (cx + k * 0.8, cy - k * 0.7), (cx + k * 0.7, cy + k * 0.2), (cx, cy + k), (cx - k * 0.7, cy + k * 0.2)], outline=w, width=3)
    elif kind == 'walk': d.ellipse([cx - k * 0.2, cy - k, cx + k * 0.2, cy - k * 0.6], fill=w); d.line([(cx, cy - k * 0.5), (cx, cy + k * 0.2), (cx - k * 0.4, cy + k)], fill=w, width=3); d.line([(cx, cy + k * 0.2), (cx + k * 0.4, cy + k)], fill=w, width=3)
    elif kind == 'square': d.rectangle([cx - k * 0.8, cy - k * 0.8, cx + k * 0.8, cy + k * 0.8], outline=w, width=3); d.line([(cx, cy - k * 0.8), (cx, cy + k * 0.8)], fill=w, width=2); d.line([(cx - k * 0.8, cy), (cx + k * 0.8, cy)], fill=w, width=2)
    elif kind == 'play': d.ellipse([cx - k * 0.8, cy - k * 0.8, cx + k * 0.8, cy + k * 0.8], outline=w, width=3)
    elif kind == 'eye': d.ellipse([cx - k, cy - k * 0.5, cx + k, cy + k * 0.5], outline=w, width=3); d.ellipse([cx - k * 0.3, cy - k * 0.3, cx + k * 0.3, cy + k * 0.3], fill=w)
    elif kind == 'plane': d.line([(cx - k, cy), (cx + k, cy)], fill=w, width=3); d.line([(cx - k * 0.2, cy - k * 0.8), (cx + k * 0.1, cy), (cx - k * 0.2, cy + k * 0.8)], fill=w, width=3)
    elif kind == 'metro': d.rounded_rectangle([cx - k * 0.7, cy - k, cx + k * 0.7, cy + k * 0.6], radius=k * 0.3, outline=w, width=3); d.line([(cx - k * 0.5, cy + k), (cx + k * 0.5, cy + k)], fill=w, width=3)
TAGS, placed = [], []
SCENE_TOP = None
def tag(p, text, ic=None, dark=True): TAGS.append((p, text, ic, dark))
def draw_tags():
    f = fnt('b', 29)
    top_lim = TOP - 20
    for (x, y), text, ic, dark in sorted(TAGS, key=lambda t: t[0][0]):
        tw = d.textlength(text, font=f) + 30 + (46 if ic else 0); th = 52
        x0 = min(max(40, x - tw / 2), W - 40 - tw)
        for row in range(14):
            ty = min(y - 70, SCENE_TOP) - 40 - row * 64
            r = (x0, ty - th, x0 + tw, ty)
            if all(r[2] < p_[0] - 12 or r[0] > p_[2] + 12 or r[3] < p_[1] - 8 or r[1] > p_[3] + 8 for p_ in placed): break
        placed.append(r); lx = min(max(x, r[0] + 10), r[2] - 10)
        d.line([(x, y), (lx, r[3])], fill=INK, width=2); d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=INK)
        d.rectangle(r, fill=DARK if dark else WHITE, outline=DARK, width=2)
        if ic: icon(r[0] + 26, (r[1] + r[3]) / 2, 20, ic)
        d.text((r[0] + (46 if ic else 0) + (tw - (46 if ic else 0)) / 2, (r[1] + r[3]) / 2 + 1), text, font=f, fill=WHITE if dark else DARK, anchor='mm')
done = set()
for s in DS['solids']:
    if not s['lab'] or s['lab'] in done or not DRAW.intersects(s['g']): continue
    q = s['g'].intersection(DRAW)
    if q.is_empty: continue
    done.add(s['lab']); c = q.representative_point(); tag(Pf(c.x, c.y, s['z1']), s['lab'], s['icon'])
for g, kind, lab, ic in DS['areas']:
    if not lab or lab in done: continue
    q = g.intersection(DRAW)
    if q.is_empty or q.area < 30: continue
    done.add(lab); c = q.representative_point(); tag(Pf(c.x, c.y, 0), lab, ic, dark=False)
for g, kind, lab, ic in DS['lines']:
    q = g.intersection(DRAW)
    if q.is_empty: continue
    p = q.interpolate(0.55, normalized=True); tag(Pf(p.x, p.y, 0), lab, ic, dark=False)
for g, lab in DS['limits']:
    q = g.intersection(DRAW)
    if q.is_empty: continue
    p = q.interpolate(0.4, normalized=True); tag(Pf(p.x, p.y, 5), lab, 'shield')
vp = Point(to_w(-7.5, 170))
if DRAW.contains(vp): tag(Pf(vp.x, vp.y, zv(vp.x, vp.y)), 'VIEW TO THE SIERRA NEVADA KEPT OPEN (5.3°)', 'eye', dark=False)
cpt = Point(to_w(-45, 110))
if DRAW.contains(cpt) and np.isfinite(_ex22.allowed_at(F, cpt.x, cpt.y)):
    cz = _ex22.allowed_at(F, cpt.x, cpt.y); x, y = Pf(cpt.x, cpt.y, cz); d.line([Pf(cpt.x, cpt.y, 0), (x, y)], fill=G5, width=2)
    for k in range(8): d.line([(x - 70 + k * 20, y), (x - 60 + k * 20, y)], fill=INK, width=3)
    tag((x, y), f'FLIGHT CEILING {cz:.0f} M (RD 118/2019)', 'plane', dark=False)
if STOP.within(DRAW): tag(Pf(STOP.x, STOP.y, 3.4), 'METRO · SAN CAYETANO STOP (PLANNED)', 'metro', dark=False)
SCENE_TOP = min(t[0][1] for t in TAGS) if TAGS else TOP
SCENE_TOP = max(SCENE_TOP, TOP + 120)
draw_tags()
if MODE == 'section':
    for a, b, z0, z1, lab in cut_labels:
        xa, ya = Pf(*a, (z0 + z1) / 2); xb, yb = Pf(*b, (z0 + z1) / 2); t = lab.split(' · ')[0]; f = fnt('b', 24)
        if abs(xb - xa) > d.textlength(t, font=f) + 10: d.text(((xa + xb) / 2, (ya + yb) / 2), t, font=f, fill=WHITE, anchor='mm')
    s0, s1 = Pf(*to_w(-7.5, 150), 0.5), Pf(*to_w(-7.5, 228), 0.5)
    d.line([s0, s1], fill=RDK, width=6); ang = math.atan2(s1[1] - s0[1], s1[0] - s0[0])
    d.polygon([s1, (s1[0] - 26 * math.cos(ang - 0.45), s1[1] - 26 * math.sin(ang - 0.45)), (s1[0] - 26 * math.cos(ang + 0.45), s1[1] - 26 * math.sin(ang + 0.45))], fill=RDK)
    d.text((s1[0] + 18, s1[1] + 6), 'TO THE SIERRA NEVADA · VELETA 25 KM · MULHACÉN 30 KM', font=fnt('b', 28), fill=RDK, anchor='lm', stroke_width=6, stroke_fill=PAPER)

# ---- page furniture
d.rectangle([0, 0, W, 300], fill=PAPER + (225,))
d.text((70, 120), NAME[GROUP], font=fnt('b', 100), fill=RED if GROUP != 'today' else INK, anchor='ls')
d.text((74, 180), ('3D PLAN' if MODE == 'plan' else '3D SECTION A–A') + ' · NORTH EDGE OF THE ARMILLA AIR BASE · CHURRIANA DE LA VEGA | ARMILLA', font=fnt('b', 30), fill=G5, anchor='ls')
y = 232
for t in DS['notes']: d.text((74, y), t, font=fnt('r', 30), fill=INK, anchor='ls'); y += 44
kx, ky = 70, H - 64
items_k = [('box', WHITE, 'existing (Catastro, floors × 3 m)'), ('box', RED, 'new (ours, schematic)'), ('box', ROSE, 'view to the Sierra Nevada kept open'),
           ('line', INK, 'limit — nothing beyond'), ('box', G1, 'air base'), ('box', (230, 229, 227), 'surroundings, faded')]
if MODE == 'section': items_k.insert(1, ('box', DARK, 'cut at A–A'))
for kind, col, t in items_k:
    if kind == 'box': d.rectangle([kx, ky - 26, kx + 40, ky + 4], fill=col, outline=G4)
    else: d.line([(kx, ky - 11), (kx + 40, ky - 11)], fill=col, width=7)
    d.text((kx + 54, ky), t, font=fnt('r', 25), fill=INK, anchor='ls'); kx += 54 + d.textlength(t, font=fnt('r', 25)) + 44
d.text((W - 70, H - 64), 'Catastro · OSM · RD 118/2019 · PGOU Churriana 2015 · Junta de Andalucía (metro) · proposals schematic, ours', font=fnt('r', 23), fill=G5, anchor='rs')
img.save(OUT, optimize=True); print('written', OUT)
