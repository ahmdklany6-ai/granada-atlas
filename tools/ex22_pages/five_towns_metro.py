"""Exercise 2.2 · one metro for the five towns (owner, 2 Dec 2026: "use the new railway, extend it, enlarge it and link the five towns
together, even if we pass a route through the base"). A proposal, ours: a RING round the Armilla air base (the Prolongación Sur as it
is + Las Gabias → Alhendín → Ogíjares → Armilla along existing main roads) and a CROSS LINE through the base (north–south: the line at the
base's north fence → a station in the middle of the base → Alhendín; owner's sketch of 2 Dec). Stations every ≈ 700 m with their 500 m walking circle.
New alignments follow OSM main roads (shortest path on primary/secondary/tertiary/trunk, motorways excluded); inside the base the cross
line is a straight line (no roads there). All alignments and stations are schematic, ours.
Left: the map on the A1 full-page base plan. Right: a section across the station in the middle of the base, and the numbers.
Usage: python3 tools/ex22_pages/five_towns_metro.py <A1F.json> <base_plan_noscale.png> data/ex22/frame_NW.json <out.png>   env FONT_DIR
Not part of the site or of the tests."""
import os, sys, json, math, subprocess
import numpy as np
import networkx as nx
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import Point, Polygon, LineString, box
from shapely.ops import unary_union, substring, linemerge
from pyproj import Transformer
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import west_design as wd
Image.MAX_IMAGE_PIXELS = None
A1F, BASE, FRAME, OUT = sys.argv[1:5]
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
FD = os.environ.get('FONT_DIR', '')
fnt = lambda w, s: ImageFont.truetype(os.path.join(FD, {'b': 'IBMPlexSans-SemiBold.ttf', 'r': 'IBMPlexSans-Regular.ttf'}[w]) if FD else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', int(s))
T = Transformer.from_crs(4326, 25830, always_xy=True)
_P = json.loads(subprocess.check_output(['node', '-e', "const P=require('./js/palette.js');console.log(JSON.stringify({base:P.base,rose:P.rose,blush:P.blush,red:P.red,ink:P.ink,ink2:P.ink2,ink3:P.ink3,grey:P.grey,line2:P.line2,olive:P.olive,blue:P.blue,paper:P.paper}))"], cwd=ROOT))
hx = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
RED, RDK, ROSE, BLUSH = hx(_P['red']), hx(_P['base']['oxblood']), hx(_P['rose']), hx(_P['blush'])
INK, INK2, GREY, WGREY, LINE2, OLIVE, BLUE, PAPER = (hx(_P[k]) for k in ('ink', 'ink2', 'ink3', 'grey', 'line2', 'olive', 'blue', 'paper'))
WHITE = (255, 255, 255)
W, H = 3840, 2160

# ---------------------------------------------------------------- data
D = wd.load(FRAME); chop, gloria = D['chop'], D['gloria']
BE = json.load(open(os.path.join(ROOT, 'data/vec/base_edge.json')))['features']
base = [Polygon([T.transform(*c) for c in f['geometry']['coordinates'][0]]) for f in BE if f['properties'].get('k') == 'base'][0]
towns = {f['properties']['nm']: Point(T.transform(*f['geometry']['coordinates'])) for f in BE if f['properties'].get('k') == 'town'}
SM = json.load(open(os.path.join(ROOT, 'data/vec/south_metro.json')))['features']
metro = [LineString([T.transform(*c) for c in f['geometry']['coordinates']]) for f in SM if f['properties'].get('k') == 'track'][0]
arm_st = [Point(T.transform(*f['geometry']['coordinates'])) for f in SM if f['properties'].get('k') == 'station_now'][0]
term = [Point(T.transform(*f['geometry']['coordinates'])) for f in SM if f['properties'].get('k') == 'terminus'][0]
# metro line 1 in service (Armilla → Granada → Albolote, OSM relation 7183554): drawn up to the centre of Granada
_L1 = json.load(open(os.path.join(ROOT, 'data/ex21/metro_l1.json')))
L1 = unary_union([LineString([T.transform(*c) for c in l]) for l in _L1['lines'] if len(l) > 1])
L1_TOP = 4115600
L1v = L1.intersection(box(430000, 4100000, 460000, L1_TOP))
L1_stops = [(st['name'], Point(T.transform(*st['lonlat']))) for st in _L1['stops']]
L1_stops = [(n, p) for n, p in L1_stops if p.y < L1_TOP - 150]
GRANADA = Point(T.transform(-3.5974, 37.1764))
# the road graph (main roads, no motorways)
ST = json.load(open(os.path.join(ROOT, 'data/vec/streets_major.json')))['features']
AREA = base.buffer(4500)
G = nx.Graph(); key = lambda p: (round(p[0], 1), round(p[1], 1))
for f in ST:
    if f['properties'].get('hw') not in ('primary', 'secondary', 'tertiary', 'trunk', 'primary_link', 'secondary_link', 'tertiary_link'): continue
    cs = [T.transform(*c) for c in f['geometry']['coordinates']]
    if not AREA.intersects(LineString(cs)): continue
    for a, b in zip(cs, cs[1:]):
        if a != b and not base.buffer(-15).intersects(LineString([a, b])): G.add_edge(key(a), key(b), w=math.dist(a, b))
G = G.subgraph(max(nx.connected_components(G), key=len)).copy()
nodes = list(G.nodes); kd = cKDTree(np.array(nodes)); near = lambda p: nodes[kd.query([p.x, p.y])[1]]
def road(a, b):
    pth = nx.shortest_path(G, near(a), near(b), weight='w')
    return LineString([(a.x, a.y)] + pth + [(b.x, b.y)]).simplify(6)
def chaikin(pts, n=3):
    for _ in range(n): pts = [pts[0]] + [q for a_, b_ in zip(pts, pts[1:]) for q in ((0.75 * a_[0] + 0.25 * b_[0], 0.75 * a_[1] + 0.25 * b_[1]), (0.25 * a_[0] + 0.75 * b_[0], 0.25 * a_[1] + 0.75 * b_[1]))] + [pts[-1]]
    return LineString(pts)
# owner, 2 Dec 2026 (sketch over the first version): the west side straight from Las Gabias to Alhendín (west of the base, over the Vega),
# and the cross line north–south: from the line at the base's north fence, through the base centre, to Alhendín
_alh = towns['Alhendín']
_se = road(towns['Alhendín'], towns['Ogíjares'])
# owner, 2 Dec 2026 (second sketch): the west side runs from Las Gabias along the base's south-west fence (just outside it) to the
# base's south tip, then down the Alhendín road
_B = base.buffer(70).exterior.simplify(15)
_tip = min(base.exterior.coords, key=lambda c: c[1])
_t0, _t1 = _B.project(term), _B.project(Point(_tip))
_a1 = substring(_B, min(_t0, _t1), max(_t0, _t1)); _a2 = LineString(list(substring(_B, max(_t0, _t1), _B.length).coords) + list(substring(_B, 0, min(_t0, _t1)).coords))
_arc = min((_a1, _a2), key=lambda q: q.length)
if Point(_arc.coords[0]).distance(Point(_tip)) < Point(_arc.coords[-1]).distance(Point(_tip)): _arc = LineString(_arc.coords[::-1])
_arc = substring(_arc, 0, _arc.length - 150)                                                  # leave the fence just before the tip
_tse = _se.project(Point(_arc.coords[-1])); _tail = LineString(substring(_se, 0, _tse).coords[::-1])   # down the Alhendín road
_west = LineString([(term.x, term.y)] + list(_arc.coords)[1:] + list(_tail.coords)).simplify(8)
ring_new = [('Las Gabias → Alhendín', _west), ('Alhendín → Ogíjares', _se),
            ('Ogíjares → Armilla', LineString(list(road(towns['Ogíjares'], Point(arm_st.x + 250, arm_st.y - 500)).coords) + [(arm_st.x, arm_st.y)]))]   # owner, 2 Dec: no loop north of Armilla
# the cross line: Los Chopos → the base's north-west corner → straight across the base → its east fence → the roads to Ogíjares
mid = Point(442900, 4109500)
north = metro.interpolate(metro.project(Point(443040, 4110720)))
cross = chaikin([(north.x, north.y), (mid.x, mid.y), (_alh.x, _alh.y)], 2)
in_base = cross.intersection(base).length
# stations: every ≈ 700 m on the new lines (ends included)
def stations(l, step=700.0, skip_start=False):
    n = max(1, round(l.length / step)); ts = [l.length * i / n for i in range(0 if not skip_start else 1, n + 1)]
    return [l.interpolate(t) for t in ts]
ST_ring = [p for _, l in ring_new for p in stations(l, skip_start=True)]
ST_cross = stations(cross, skip_start=True)
ST_ring = [p for i, p in enumerate(ST_ring) if all(p.distance(q) > 300 for q in ST_ring[:i]) and all(p.distance(q) > 300 for q in [arm_st, term])]
ST_cross = [p for p in ST_cross if all(p.distance(q) > 300 for q in ST_ring + [chop, term, north])]
ST_mid = min(ST_cross, key=lambda p: p.distance(mid)); ST_cross = [p if p is not ST_mid else Point(mid.x, mid.y) for p in ST_cross]
EXIST = [arm_st, gloria, chop, term]
ring_len = sum(l.length for _, l in ring_new)

# ---------------------------------------------------------------- the map (left)
AX0, AY0, AX1, AY1 = json.load(open(A1F))['frame']
bp = Image.open(BASE).convert('L'); AR = (AX1 - AX0) / bp.width
PX0, PY0, PW, PH = 60, 230, 2520, H - 300
U = unary_union([base, metro, cross] + [l for _, l in ring_new] + list(towns.values()))
ux0, uy0, ux1, uy1 = U.bounds
mpp = max((ux1 - ux0 + 1400) / PW, (uy1 - uy0 + 1400) / PH)
cx, cy = (ux0 + ux1) / 2, (uy0 + uy1) / 2
LX0, LY1 = cx - PW / 2 * mpp, cy + PH / 2 * mpp
VIS = box(LX0 + 40 * mpp, LY1 - (PH - 40) * mpp, LX0 + (PW - 40) * mpp, LY1 - 40 * mpp)      # line 1 only as far as the map reaches
L1v = L1.intersection(VIS); L1_stops = [(n, p) for n, p in L1_stops if VIS.contains(p)]
crop = bp.crop((round((LX0 - AX0) / AR), round((AY1 - LY1) / AR), round((LX0 + PW * mpp - AX0) / AR), round((AY1 - (LY1 - PH * mpp)) / AR))).resize((PW, PH), Image.LANCZOS)
crop = Image.fromarray((255 - (255 - np.asarray(crop, np.float32)) * 0.5).astype(np.uint8)).convert('RGB')
im = Image.new('RGB', (W, H), WHITE); im.paste(crop, (PX0, PY0))
SS = 2; ov = Image.new('RGBA', (PW * SS, PH * SS), (0, 0, 0, 0)); od = ImageDraw.Draw(ov, 'RGBA')
lp = lambda x, y: ((x - LX0) / mpp * SS, (LY1 - y) / mpp * SS)
r500 = 500 / mpp * SS
def poly(g, fill=None, outline=None, w=1):
    for q in (g.geoms if hasattr(g, 'geoms') else [g]):
        if q.geom_type == 'Polygon': od.polygon([lp(*c) for c in q.exterior.coords], fill=fill, outline=outline, width=w)
def line(l, col, w):
    for q in (l.geoms if hasattr(l, 'geoms') else [l]):
        if q.geom_type == 'LineString': od.line([lp(*c) for c in q.coords], fill=col, width=int(w * SS), joint='curve')
def dashed(l, col, w, on, off):
    t = 0.0
    while t < l.length:
        a, b = l.interpolate(t), l.interpolate(min(l.length, t + on)); od.line([lp(a.x, a.y), lp(b.x, b.y)], fill=col, width=int(w * SS)); t += on + off
def dot(p, r, fill, outline):
    x, y = lp(p.x, p.y); r *= SS; od.ellipse([x - r, y - r, x + r, y + r], fill=fill, outline=outline, width=4 * SS)
# 500 m circles round every station (catchment), the base
allst = EXIST + ST_ring + ST_cross
cover = unary_union([p.buffer(500) for p in allst])
poly(cover, fill=BLUSH + (110,))
poly(base, fill=WGREY + (60,), outline=INK + (255,), w=5 * SS // 2)
# lines: existing (oxblood), new ring (red), cross line (red, dashed inside the base: under the ground or on released land)
line(L1v, WHITE + (255,), 15); line(L1v, INK + (255,), 8)
for _, p in L1_stops: dot(p, 9, WHITE, INK)
line(metro, WHITE + (255,), 17); line(metro, RDK + (255,), 10)
for _, l in ring_new: line(l, WHITE + (255,), 17); line(l, RED + (255,), 10)
line(cross, WHITE + (255,), 17); line(cross, RED + (255,), 10)
inb = cross.intersection(base)
for q in (inb.geoms if hasattr(inb, 'geoms') else [inb]):
    if q.geom_type == 'LineString': dashed(q, WHITE + (255,), 4, 60, 40)
# ---- services: how each train runs (owner, 2 Dec 2026: "arrows that show the routes and how each train will run")
def oriented(l, start):
    l = max(l.geoms, key=lambda q: q.length) if hasattr(l, 'geoms') else l
    return l if Point(l.coords[0]).distance(start) <= Point(l.coords[-1]).distance(start) else LineString(l.coords[::-1])
def join(*parts):
    cs = []
    for q in parts: cs += list(q.coords) if not cs else list(q.coords)[1:]
    return LineString(cs)
def cut(l, a, b):
    ta, tb = l.project(a), l.project(b); q = substring(l, min(ta, tb), max(ta, tb)); return q if ta <= tb else LineString(q.coords[::-1])
L1m = linemerge(L1v); L1m = max(L1m.geoms, key=lambda q: q.length) if hasattr(L1m, 'geoms') else L1m
gr_in = LineString(oriented(L1m, Point(LX0 + PW * mpp, LY1)).coords)                 # from the map edge (Granada) …
gr_in = cut(gr_in, Point(gr_in.coords[0]), arm_st)                                     # … to Armilla
ext = cut(metro, arm_st, term)                                                           # Armilla → Las Gabias
west = oriented(ring_new[0][1], term); se = oriented(ring_new[1][1], _alh); east = oriented(ring_new[2][1], towns['Ogíjares'])
xline = oriented(cross, north)
SERV = [
  dict(k='A', col=INK, name='LINE 1 EXTENDED · Granada → Armilla → Los Chopos → Las Gabias → Alhendín', path=join(gr_in, ext, west), off=140, both=True),
  dict(k='X', col=BLUE, name='CROSS · Granada → Armilla → base centre → Alhendín', path=join(gr_in, cut(metro, arm_st, north), xline), off=-60, both=True),
  dict(k='R', col=RED, name='RING · both ways round the base, through all five towns', path=join(east.reverse() if False else LineString(east.coords[::-1]), LineString(se.coords[::-1]) if False else se, west), off=0, both=False)]
# the ring as a closed loop: Armilla → Ogíjares → Alhendín → Las Gabias → Los Chopos → La Gloria → Armilla
ring_loop = join(LineString(east.coords[::-1]), LineString(oriented(ring_new[1][1], towns['Ogíjares']).coords), LineString(west.coords[::-1]), cut(metro, term, arm_st))
SERV[2]['path'] = ring_loop
def chevrons(l, col, step, size, reverse=False, start=0.0):
    t = start
    while t < l.length - 40:
        a, b = l.interpolate(t), l.interpolate(t + 30)
        if reverse: a, b = b, a
        ax_, ay_ = lp(a.x, a.y); bx_, by_ = lp(b.x, b.y); ang = math.atan2(by_ - ay_, bx_ - ax_); r = size * SS
        pts = [(bx_ + r * math.cos(ang), by_ + r * math.sin(ang)), (bx_ + r * math.cos(ang + 2.5), by_ + r * math.sin(ang + 2.5)),
               (bx_ + 0.35 * r * math.cos(ang + math.pi), by_ + 0.35 * r * math.sin(ang + math.pi)), (bx_ + r * math.cos(ang - 2.5), by_ + r * math.sin(ang - 2.5))]
        od.polygon(pts, fill=col + (255,), outline=WHITE + (255,)); t += step
for sv in SERV:
    if sv['k'] == 'R':
        for off, rev in ((-70, False), (70, True)):                                     # two lanes: one each way round
            lane = ring_loop.offset_curve(off, join_style=2).simplify(10); line(lane, WHITE + (255,), 9); line(lane, RED + (255,), 5)
            chevrons(lane, RED, 650, 15, reverse=rev, start=200)
    else:
        lane = sv['path'].offset_curve(sv['off'] * (1 if sv['k'] == 'A' else 1), join_style=2).simplify(10)
        line(lane, WHITE + (255,), 9); line(lane, sv['col'] + (255,), 5)
        chevrons(lane, sv['col'], 900, 15, reverse=False, start=250); chevrons(lane, sv['col'], 900, 15, reverse=True, start=700)
        sv['lane'] = lane
for p in EXIST: dot(p, 14, RDK, WHITE)
for p in ST_ring + ST_cross: dot(p, 14, WHITE, RED)
x, y = lp(mid.x, mid.y); r = 30 * SS; od.ellipse([x - r, y - r, x + r, y + r], fill=RED, outline=WHITE, width=6 * SS)
ov = ov.resize((PW, PH), Image.LANCZOS); im.paste(ov, (PX0, PY0), ov)
d = ImageDraw.Draw(im, 'RGBA')
_rect, _rrect = d.rectangle, d.rounded_rectangle
_nz = lambda b: [min(b[0], b[2]), min(b[1], b[3]), max(b[0], b[2]), max(b[1], b[3])]
d.rectangle = lambda b, **k: _rect(_nz(b), **k); d.rounded_rectangle = lambda b, **k: _rrect(_nz(b), **k)
lpf = lambda x, y: (PX0 + (x - LX0) / mpp, PY0 + (LY1 - y) / mpp)
# names
for nm, p in towns.items():
    x, y = lpf(p.x, p.y); d.text((x, y - 48), nm.upper(), font=fnt('b', 44), fill=INK, anchor='ms', stroke_width=8, stroke_fill=WHITE)
c0 = base.representative_point(); x, y = lpf(base.centroid.x - 250, base.centroid.y + 500)
d.text((x, y), 'ARMILLA AIR BASE', font=fnt('b', 42), fill=INK2, anchor='mm', stroke_width=7, stroke_fill=WHITE)
x, y = lpf(mid.x, mid.y); d.text((x + 46, y + 10), 'BASE CENTRE', font=fnt('b', 38), fill=RED, anchor='lm', stroke_width=7, stroke_fill=WHITE)
d.text((x + 46, y + 52), 'the new heart of the ring', font=fnt('r', 28), fill=RDK, anchor='lm', stroke_width=6, stroke_fill=WHITE)
for p, t, dx, dy in ((arm_st, 'Armilla (now)', 22, 42), (gloria, 'La Gloria', -22, 40), (chop, 'Los Chopos', -22, -22), (term, 'Las Gabias (end today)', -22, 40)):
    x, y = lpf(p.x, p.y); d.text((x + dx, y + dy), t, font=fnt('b', 28), fill=RDK, anchor='ls' if dx > 0 else 'rs', stroke_width=6, stroke_fill=WHITE)
mp = cross.interpolate(cross.project(mid) + 650); x, y = lpf(mp.x, mp.y)
d.text((x + 22, y), 'CROSS LINE', font=fnt('b', 34), fill=RED, anchor='lm', stroke_width=7, stroke_fill=WHITE)
mp = ring_new[0][1].interpolate(0.3, normalized=True); x, y = lpf(mp.x, mp.y); d.text((x - 30, y), 'RING', font=fnt('b', 34), fill=RED, anchor='rm', stroke_width=7, stroke_fill=WHITE)
mp = ring_new[1][1].interpolate(0.5, normalized=True); x, y = lpf(mp.x, mp.y); d.text((x, y + 50), 'RING', font=fnt('b', 34), fill=RED, anchor='mm', stroke_width=7, stroke_fill=WHITE)
_tp = max([c for l in (L1v.geoms if hasattr(L1v, 'geoms') else [L1v]) for c in l.coords], key=lambda c: c[1]); x, y = lpf(*_tp)
d.text((x - 30, y + 18), 'METRO LINE 1 → GRANADA', font=fnt('b', 30), fill=INK, anchor='rs', stroke_width=6, stroke_fill=WHITE)
d.polygon([(x, y - 4), (x - 14, y + 22), (x + 14, y + 22)], fill=INK)
# scale, north, frame
d.rectangle([PX0, PY0, PX0 + PW, PY0 + PH], outline=LINE2, width=2)
sb = 1000 / mpp; sx, sy = PX0 + 60, PY0 + PH - 70
d.rectangle([sx, sy, sx + sb, sy + 14], fill=INK); d.rectangle([sx + sb / 2, sy, sx + sb, sy + 14], fill=WHITE, outline=INK, width=2)
d.text((sx, sy - 12), '0', font=fnt('r', 28), fill=INK, anchor='ms'); d.text((sx + sb, sy - 12), '1 km', font=fnt('r', 28), fill=INK, anchor='ms')
nx_, ny_ = PX0 + 80, PY0 + 110
d.polygon([(nx_, ny_ - 60), (nx_ + 22, ny_ + 10), (nx_, ny_ - 6), (nx_ - 22, ny_ + 10)], fill=INK); d.text((nx_, ny_ - 80), 'N', font=fnt('b', 34), fill=INK, anchor='mm')

# ---------------------------------------------------------------- right: key, numbers, section across the base-centre station
RX = PX0 + PW + 80; RW_ = W - RX - 60
y = PY0 + 10
def key_line(y, col, dash, t):
    d.line([(RX, y - 12), (RX + 80, y - 12)], fill=col, width=10)
    if dash: [d.line([(RX + i, y - 12), (RX + i + 12, y - 12)], fill=WHITE, width=4) for i in range(6, 80, 30)]
    d.text((RX + 100, y), t, font=fnt('r', 30), fill=INK, anchor='ls')
key_line(y + 20, INK, False, 'metro line 1 today (in service, Granada)'); y += 56
key_line(y + 20, RDK, False, 'metro extension today (built, not yet in service)'); y += 56
key_line(y + 20, RED, False, 'new: the ring and the cross line'); y += 56
key_line(y + 20, RED, True, 'cross line inside the base'); y += 56
d.ellipse([RX + 26, y - 6, RX + 54, y + 22], fill=WHITE, outline=RED, width=4); d.text((RX + 100, y + 20), 'new station (about every 700 m)', font=fnt('r', 30), fill=INK, anchor='ls'); y += 56
d.rectangle([RX, y - 4, RX + 80, y + 24], fill=BLUSH); d.text((RX + 100, y + 20), '500 m walk round a station', font=fnt('r', 30), fill=INK, anchor='ls'); y += 90
f_ = lambda v: f"{v / 1000:.1f} km"
rows = [('Extension today (Armilla → Las Gabias)', f_(metro.length)), ('New ring (Las Gabias → Alhendín → Ogíjares → Armilla)', f_(ring_len)),
        ('New cross line (north fence → base centre → Alhendín)', f_(cross.length)), ('   of it inside the base', f_(in_base)),
        ('New stations', '%d' % (len(ST_ring) + len(ST_cross))), ('Towns on the metro', '5 of 5 (today 3)')]
d.text((RX, y), 'HOW THE TRAINS RUN', font=fnt('b', 32), fill=RED, anchor='ls'); y += 52
for sv in SERV:
    d.line([(RX, y - 12), (RX + 80, y - 12)], fill=sv['col'], width=8)
    for i_ in (22, 58): d.polygon([(RX + i_ + 12, y - 12), (RX + i_ - 4, y - 22), (RX + i_, y - 12), (RX + i_ - 4, y - 2)], fill=sv['col'], outline=WHITE)
    L_ = sv['path'].length; d.text((RX + 100, y), sv['name'], font=fnt('b', 27), fill=INK, anchor='ls')
    d.text((RX + 100, y + 34), '%.1f km%s · ≈ %d min at 25 km/h (estimate)' % (L_ / 1000, ' on this map (to its north edge)' if sv['k'] != 'R' else '', round(L_ / 1000 / 25 * 60)), font=fnt('r', 24), fill=GREY, anchor='ls'); y += 82
y += 10
d.text((RX, y), 'NUMBERS (along the drawn lines)', font=fnt('b', 32), fill=RED, anchor='ls'); y += 50
for a, b in rows:
    d.text((RX, y), a, font=fnt('r', 28), fill=INK, anchor='ls'); d.text((RX + RW_, y), b, font=fnt('b', 28), fill=INK, anchor='rs'); y += 44
y += 40
# section
d.text((RX, y), 'SECTION · THE BASE-CENTRE STATION', font=fnt('b', 32), fill=RED, anchor='ls'); y += 20
sx0, sy0, sw, sh = RX, y + 20, RW_, 380
K = min(sw / 120.0, sh / 34.0)                                   # px per metre: the section is 120 m wide
gy = sy0 + sh * 0.62
X = lambda m: sx0 + m * K; Y = lambda m: gy - m * K
d.rectangle([sx0, sy0, sx0 + sw, sy0 + sh], fill=PAPER)
d.rectangle([X(0), gy, X(120), sy0 + sh], fill=(226, 220, 205))                       # ground
# the cut: platforms 6 m below, open to the sky in the middle (a sunken station), a square on both sides
d.polygon([(X(42), gy), (X(78), gy), (X(76), Y(-6.5)), (X(44), Y(-6.5))], fill=(244, 243, 238), outline=INK)
d.rectangle([X(46), Y(-6.5), X(52), Y(-5.4)], fill=WGREY); d.rectangle([X(68), Y(-6.5), X(74), Y(-5.4)], fill=WGREY)   # platforms
for x0_ in (53.5, 60.5):                                                                 # the two trams
    d.rounded_rectangle([X(x0_), Y(-2.6), X(x0_ + 6), Y(-6.4)], radius=8, fill=RED, outline=RDK, width=2)
    for wx in np.arange(x0_ + 0.8, x0_ + 5.4, 1.3): d.rectangle([X(wx), Y(-3.4), X(wx + 0.8), Y(-4.6)], fill=WHITE)
for xs in (44, 76): d.line([(X(xs), gy), (X(xs), Y(-6.5))], fill=INK, width=3)
# roof, stairs, square, trees, people, buildings round it
d.polygon([(X(40), Y(5.2)), (X(80), Y(5.2)), (X(80), Y(4.8)), (X(40), Y(4.8))], fill=(214, 205, 166), outline=OLIVE)
for xm in (42, 60, 78): d.line([(X(xm), gy), (X(xm), Y(4.8))], fill=OLIVE, width=4)
for i in range(6): d.line([(X(36 + i), Y(-i * 1.1)), (X(37 + i), Y(-i * 1.1))], fill=INK, width=3)
d.rectangle([X(4), Y(18), X(26), gy], fill=(226, 172, 170), outline=RED, width=2)                 # homes / mixed use, 6 floors
d.rectangle([X(94), Y(18), X(116), gy], fill=(226, 172, 170), outline=RED, width=2)
for bx in (4, 94):
    for fz in range(6):
        for wx in np.arange(bx + 1.5, bx + 21, 3.2): d.rectangle([X(wx), Y(fz * 3 + 2.3), X(wx + 1.4), Y(fz * 3 + 1.0)], fill=WHITE)
    d.rectangle([X(bx), Y(3.4), X(bx + 22), gy], fill=RDK)
for tx in (30, 34, 86, 90):
    d.line([(X(tx), gy), (X(tx), Y(3))], fill=INK2, width=4); d.ellipse([X(tx - 2.4), Y(7.5), X(tx + 2.4), Y(2.6)][:1] + [Y(7.5), X(tx + 2.4), Y(2.6)], fill=(176, 186, 140))
def person(xm, col=INK):
    x_, h_ = X(xm), 1.75 * K; d.ellipse([x_ - h_ * 0.12, gy - h_, x_ + h_ * 0.12, gy - h_ * 0.76], fill=col); d.rectangle([x_ - h_ * 0.13, gy - h_ * 0.74, x_ + h_ * 0.13, gy], fill=col)
for xm, c_ in ((29, INK), (32.5, RED), (83, INK), (88, BLUE), (41, RED)): person(xm, c_)
d.line([(X(0), gy), (X(120), gy)], fill=INK, width=3)
def dim(xm, z0, z1, t):
    d.line([(X(xm), Y(z0)), (X(xm), Y(z1))], fill=INK, width=2)
    for z in (z0, z1): d.line([(X(xm) - 6, Y(z) - 6), (X(xm) + 6, Y(z) + 6)], fill=INK, width=3)
    d.text((X(xm) + 10, (Y(z0) + Y(z1)) / 2), t, font=fnt('b', 24), fill=INK, anchor='lm')
dim(118.5, 0, 18, '18 m'); dim(81.5, 0, -6.5, '6.5 m'); dim(84.5, 0, 5.2, '5.2 m')
d.text((X(60), Y(9)), 'SUNKEN STATION · OPEN TO THE SKY', font=fnt('b', 24), fill=RDK, anchor='ms')
d.text((X(15), Y(20)), 'HOMES + SHOPS · 6 FLOORS', font=fnt('b', 22), fill=RED, anchor='ms')
d.text((X(105), Y(20)), 'HOMES + SHOPS · 6 FLOORS', font=fnt('b', 22), fill=RED, anchor='ms')
d.text((X(22), gy + 40), 'SQUARE', font=fnt('b', 22), fill=INK2, anchor='ms'); d.text((X(100), gy + 40), 'SQUARE', font=fnt('b', 22), fill=INK2, anchor='ms')
d.text((sx0, sy0 + sh + 40), 'Schematic, ours · 0–120 m across the line', font=fnt('r', 24), fill=GREY, anchor='ls')
y = sy0 + sh + 110
for t in ['Needs: Defence\'s prior agreement for anything near the base (RD 118/2019);',
          'the corner and the base released for building (POTAUG 4.27 plans homes and services there).']:
    d.text((RX, y), t, font=fnt('r', 27), fill=INK, anchor='ls'); y += 40

# ---------------------------------------------------------------- title, footer
d.text((60, 110), 'ONE METRO FOR THE FIVE TOWNS', font=fnt('b', 84), fill=RED, anchor='ls')
d.text((62, 168), 'The new line becomes a ring round the Armilla air base, with a cross line through it · a proposal, ours', font=fnt('r', 32), fill=GREY, anchor='ls')
d.text((W - 60, H - 30), 'Plan: OSM, IGN MDT25 · metro: OSM (line 1, relation 7183554; Prolongación Sur) · east and south-east on OSM main roads; the west side along the base fence and the cross line drawn by the owner · stations and alignments schematic, ours · lengths along the drawn lines',
       font=fnt('r', 23), fill=GREY, anchor='rs')
im.save(OUT, optimize=True)
print('written', OUT, json.dumps(dict(today=round(metro.length), ring=round(ring_len), ring_parts={n: round(l.length) for n, l in ring_new}, cross=round(cross.length),
                                      in_base=round(in_base), stations=len(ST_ring) + len(ST_cross))))
