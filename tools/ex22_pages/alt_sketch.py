"""Exercise 2.2 · STREET + BUILDING SKETCH over the programme base of a planning alternative (owner, 6 Dec 2026).

The owner asked, before the masterplans are drawn again: "draw over each programme the roads you want to make and how the
buildings are divided, simply, and write what you will do in each" — after his references of natural, comfortable movement:
curved main streets round the neighbourhoods with nodes at the junctions, car-free paths between the buildings, green fingers
from the open land into the town, buildings of many shapes (not squares). And: "draw the train — not a line where it passes:
draw the track and the railway in the picture".

usage: alt_sketch.py <alternative> <scheme geojson> <A1F.json> <flat 1:2500 jpg> <programme_base.png> <out dir>
       (programme_base.png: alt_landuse.py with DRAWBASE=1)

Everything here is a SKETCH for discussion: street lines, stations and building shapes are proposals, not measured designs.
"""
import os, re, sys, math
import numpy as np
from PIL import Image, ImageDraw
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from shapely import affinity

HERE = os.path.dirname(os.path.abspath(__file__))
ALT, SCHEME, A1F_, FLAT_, BASEPNG, OUTD = sys.argv[1:7]
sys.argv = [sys.argv[0], ALT, SCHEME, A1F_, FLAT_, OUTD]
_src = open(os.path.join(HERE, 'alt_landuse.py')).read()
exec(compile(_src[:re.search(r'\n# -+ sheet', _src).start()], 'alt_landuse.py', 'exec'))   # boundary, zones, train, key

MX = MY = 110; MS = 3290; X0, Y0 = 440980, 4107760; MPP = 3500 / MS; Y1 = Y0 + 3500
def tp(q): return (MX + (q[0] - X0) / MPP, MY + (Y1 - q[1]) / MPP)
def W(pts): return [xy(u, v) for u, v in pts]
def curve(pts, n=4): return LineString(smooth_open(W(pts), n))

# ---------------------------------------------------------------- the sketch of each alternative (local frame u, v in metres)
# main: town streets (curved, through the centres) · sec: neighbourhood streets · green: car-free green paths (river → centre)
# stations: positions on the train (u, v, name) · nodes: junction / centre circles · tracks: farm tracks (farmers)
_br = inside_offset(BND, BUF_W + 10); BUFROAD = [tuple(uv(c)) for c in (_br.coords if _br.geom_type == 'LineString' else max(_br.geoms, key=lambda l: l.length).coords)]   # service street on the buffer's edge
def bufpt(v_):                                                    # the point of the buffer-edge street at depth v
    q = sorted(BUFROAD, key=lambda c: c[1]); i = next(k for k in range(1, len(q)) if q[k][1] >= v_); (u0, v0), (u1, v1) = q[i - 1], q[i]
    return (u0 + (u1 - u0) * (v_ - v0) / ((v1 - v0) or 1), v_)
SK = {
 'municipalities': dict(
    main=[[(60, 0), (190, 170), (330, 420), (560, 560), (850, 630), (1110, 760), (1385, 870)],
          [(1014, 0), (1000, 260), (930, 470), (850, 630)]],
    sec=[[(322, 0), (300, 200), (330, 420)], [(560, 560), (600, 780), (790, 960), (1000, 1050), (1190, 1010), (1330, 1080)],
         [(1276, 0), (1290, 260), (1400, 520)], [(643, 0), (640, 240), (720, 420), (850, 630)], BUFROAD],
    green=[[(420, 760), (500, 640), (560, 560)], [(760, 1140), (840, 930), (850, 630)], [(950, 1470), (1060, 1260), (1190, 1010)]],
    nodes=[(330, 420), (850, 630), (1385, 870), (560, 560)],
    stations=[(90, 'Las Gabias'), (851, 'Churriana'), ('b', 880, 'Civic centre · employment'), ('b', 1480, 'River park south')],
    rows={'housing': ('L', 'court'), 'mixed': ('bar', None), 'civic': ('pavilion', 'pavilion'), 'work': ('hall', 'hall')}),
 'residents': dict(
    main=[[(643, 0), (690, 230), (700, 420)], [(100, 0), (250, 300), (450, 500), (650, 600)], [(1160, 640), (1300, 690), (1395, 720)],
          [(905, 900), (980, 1130), (1120, 1330), (1180, 1480)]],
    ring=((905, 640), 255),
    sec=[[(1014, 0), (1040, 220), (1080, 420)], [(250, 300), (420, 300), (560, 360)], [(1276, 0), (1300, 300), (1160, 640)],
         [(650, 600), (640, 820), (760, 1000), (905, 900)], BUFROAD],
    green=[[(470, 790), (620, 760), (700, 690)], [(790, 1210), (860, 1010), (905, 900)], [(1000, 1560), (1100, 1380), (1120, 1330)], [(851, 0), (851, 385)]],
    nodes=[(700, 420), (650, 600), (1160, 640), (905, 900)],
    stations=[(90, 'Las Gabias'), (851, 'Central park'), ('b', 730, 'Workshops'), ('b', 1480, 'River park south')],
    rows={'housing': ('L', 'court'), 'mixed': ('bar', None), 'civic': ('pavilion', 'pavilion'), 'work': ('hall', 'hall')}),
 'farmers': dict(
    main=[[(100, 0), (290, 190), (520, 300), (800, 330), (1100, 290), (1420, 210), (1560, 180)], [(1014, 0), (990, 180), (800, 330)]],
    sec=[[(322, 0), (330, 160), (290, 190)], [(643, 0), (610, 170), (520, 300)], [(1276, 0), (1250, 160), (1100, 290)],
         [(230, 470), (500, 520), (800, 540), (1100, 520), (1440, 500)]],
    green=[[(851, 0), (851, 520)], [(330, 620), (430, 470), (520, 300)]],
    tracks=[[(500, 520), (560, 700), (640, 860)], [(800, 540), (840, 800), (880, 1060), (900, 1300)], [(1100, 520), (1120, 800), (1110, 1100), (1060, 1450)],
            [(640, 860), (880, 900), (1120, 880), (1360, 900)], [(870, 1200), (1080, 1230), (1290, 1200)]],
    nodes=[(520, 300), (800, 330), (1420, 210)],
    stations=[(90, 'Las Gabias'), ('b', 260, 'Agri-food hub'), ('b', 1480, 'Farmland south')],
    rows={'housing': ('villa', 'villa'), 'mixed': ('bar', None), 'civic': ('pavilion', 'greenhouse'), 'work': ('hall', 'hall')}),
 'investors': dict(
    main=[[(60, 60), (400, 140), (850, 165), (1250, 135), (1560, 90)], [(850, 165), (820, 450), (900, 800), (1050, 1150), (1160, 1460)],
          [(1250, 135), (1300, 500), (1360, 880)]],
    sec=[[(400, 140), (470, 420), (650, 700), (900, 800)], [(600, 560), (720, 1000), (950, 1330)], [(1300, 500), (1100, 560), (900, 520)],
         [(322, 0), (330, 140)], [(643, 0), (650, 150)], BUFROAD],
    green=[[(560, 860), (680, 760), (760, 720)], [(860, 1260), (980, 1120), (1050, 1150)], [(851, 0), (851, 165)]],
    nodes=[(400, 140), (850, 165), (1250, 135), (470, 420), (900, 800)],
    stations=[(90, 'Las Gabias'), (851, 'Shopping street'), ('b', 200, 'Business park'), ('b', 820, 'Business park south'), ('b', 1480, 'South')],
    rows={'housing': ('court', 'court'), 'mixed': ('bar', 'court'), 'civic': ('pavilion', 'pavilion'), 'work': ('office', 'hall')}),
}[ALT]

# OWNERNET=1 (municipalities): the owner's own street markup (6 Dec 2026), redrawn smooth, plus our additions in another colour
OWNERNET = bool(os.environ.get('OWNERNET')) and ALT in ('municipalities', 'residents', 'farmers', 'investors')
if OWNERNET and ALT == 'municipalities':
    H = (396, 224)                                                 # the hub, moved ~30 m toward Las Gabias: the civic square stays pedestrian
    SK = dict(
     main=[[(2, -34), (172, 100), (307, 179), H],                                          # from Las Gabias station
           [H, (470, 150), (495, 98), (503, -2)],                                          # north to the Churriana street
           [(502, 97), (665, 101), (848, 125), (1020, 141), (1194, 151), (1380, 158)],     # quiet north street
           [(1401, -16), (1380, 158), (1332, 326), (1284, 435), (1203, 536), (1090, 677), (1038, 808), (958, 957), (875, 1123)],   # east
           [H, (509, 328), (708, 493), (916, 613), (1089, 682)],                           # diagonal to the east street
           [H, (301, 315), (178, 395), (97, 442)]],                                        # south-west
     sec=[[(1134, -4), (1138, 80), (1140, 148), (1132, 300), (1090, 470), (1000, 600), (916, 613)],   # + u≈1134 → north street → diagonal
          [(1090, 677), (1180, 720), (1290, 780), (1400, 850)],                            # + east street → east station / buffer street
          [(875, 1123), (800, 1075), (735, 1000), (660, 900), (580, 800), (480, 700), (400, 610), (320, 520), (240, 440), (178, 395)],   # + street on the river park's edge (~40 m in): closes the south dead end
          BUFROAD],                                                                         # + service street on the buffer's edge
     green=[[(395, 705), (470, 650), (580, 575), (708, 493)],                              # + car-free paths from the river park
            [(650, 1010), (760, 880), (850, 760), (916, 613)],
            [(900, 1400), (920, 1250), (875, 1123)],
            [(851, 125), (851, 560)]],                                                      # the green link (spine) crossing
     nodes=[H, (1380, 158), (1089, 682)],                                                    # roundabouts: 3-4 streets meet
     junc=[(502, 97), (1140, 148), (916, 613), (178, 395), (1400, 850), (875, 1123)],  # plain junctions (T / +)
     stations=[(90, 'Las Gabias'), (851, 'Churriana'), ('b', 880, 'Civic centre · employment'), ('b', 1480, 'River park south')],
     rows={})
if OWNERNET and ALT == 'farmers':                                  # the owner's markup on Alt 3 (6 Dec 2026)
    SK = dict(
     main=[[(-2, -14), (44, 144), (138, 275), (295, 405), (516, 458), (743, 484), (894, 501), (1056, 470), (1184, 384), (1258, 262), (1318, 168), (1392, 8)],   # Las Gabias → round the farmland's north edge → Churriana street
           [(502, -11), (475, 122), (426, 235), (356, 342), (302, 407)],                 # from the Churriana street, west of the market square
           [(796, 470), (785, 537), (772, 767), (782, 1002), (809, 1225)],               # west of the green link, down to the river
           [(901, 503), (892, 718), (916, 956), (907, 1202)],                            # east of the green link
           [(1526, 241), (1460, 400), (1414, 532), (1300, 970), (1133, 1682)],            # along the buffer, Agri-food hub → Farmland south
           [(1526, 241), (1592, 257)], [(1175, 1460), (1272, 1478)],                      # to the two stations
           [(1526, 241), (1553, 120), (1578, 0)]],                                        # (owner) the buffer street carried on north to the Churriana street
     sec=[[(660, 900), (776, 905), (912, 905), (1040, 905), (1326, 905)],                 # + farm street across the fields
          [(1258, 262), (1390, 248), (1526, 241)]],                                        # + (owner) link from the arc to the Agri-food hub station junction
     green=[[(175, 430), (230, 330), (260, 200)],                                          # + car-free paths: river → park, river → fields
            [(520, 760), (640, 700), (776, 700)]],
     nodes=[],
     junc=[(302, 407), (796, 490), (901, 501), (1526, 241), (1175, 1460), (776, 905), (912, 905), (1326, 905), (1258, 262)],
     stations=[(90, 'Las Gabias'), ('b', 260, 'Agri-food hub'), ('b', 1480, 'Farmland south')],
     rows={})
if OWNERNET and ALT == 'investors':                                # the owner's markup on Alt 4 (6 Dec 2026): black = streets for cars, blue = on foot
    SK = dict(
     main=[[(133, 223), (699, 288), (1440, 361)],                                          # across, south of the shopping street
           [(1534, 3), (1445, 361), (1372, 726), (1228, 1373), (1127, 1825)],              # along the business park, by the buffer
           [(133, 223), (332, 482), (576, 839), (841, 1227), (1146, 1680)],                # diagonal along the river park
           [(70, -8), (100, 100), (133, 223), (123, 324), (110, 443)],                    # (owner) from Las Gabias station through the gate to the river
           [(627, 281), (601, 545), (568, 835)],
           [(846, 18), (848, 1230)],                                                       # (owner) straight, from the station, where the green link was
           [(1150, 333), (1080, 1585)]],                                                   # (owner) straight
     sec=[], ped=[[(332, 19), (309, 245)], [(740, 47), (721, 288)], [(1142, 101), (1126, 330)]],   # pedestrian streets through the shopping street
     green=[], nodes=[],
     junc=[(133, 223), (627, 281), (847, 304), (1150, 333), (1445, 361), (568, 835), (848, 1230), (1080, 1585), (1150, 1680)],
     stations=[(90, 'Las Gabias'), (851, 'Shopping street'), ('b', 200, 'Business park'), ('b', 820, 'Business park south'), ('b', 1480, 'South')],
     rows={})
if OWNERNET and ALT == 'residents':                                # the owner's markup on Alt 2 (6 Dec 2026)
    H = (600, 316)                                                 # hub west of the central park: 4 streets meet
    SK = dict(
     main=[[(-23, -11), (198, 174), (478, 291), H],                                       # from Las Gabias station
           [H, (807, 337), (896, 320), (1077, 268), (1248, 188), (1362, 95), (1399, 18)],  # curve north of the square to the NE corner
           [(498, -30), (514, 128), (557, 241), H],                                       # from the Churriana street
           [H, (387, 321), (223, 368), (103, 429)],                                       # to the river (gate to the river)
           [(1399, 18), (1381, 125), (1328, 438), (1291, 720), (1258, 883), (1202, 1007), (1132, 1128), (1063, 1249), (986, 1367), (946, 1400)]],   # east, through the workshops
     sec=[[(705, 950), (776, 1050), (838, 1150), (890, 1250), (920, 1330), (946, 1400)],   # + river-park edge street, south part (owner: not the north-west part)
          [H, (625, 520), (640, 700), (670, 850), (705, 950)],                            # + west edge of the central park
          [(1225, 960), (1134, 962), (1000, 965), (851, 965), (705, 950)],    # + south of the local facilities to the river street
          [(1305, 640), (1400, 680), (1480, 715)],                                        # + east street → Workshops station / buffer street
          [(1225, 960), (1290, 962), bufpt(962)],                                        # + (owner) east street → buffer edge
          [(946, 1400), (1080, 1400), bufpt(1400)],                                      # + (owner) south junction → buffer edge, toward River park south
          [bufpt(v_) for v_ in (695, 962, 1200, 1400)]],                                    # + (owner) street on the buffer's inner edge joining the three links
     green=[[(415, 650), (500, 610), (600, 600), (700, 640)],                             # + car-free paths: river → central park
            [(618, 850), (700, 800), (760, 720)],
            [(851, 965), (851, 1200)]],                                                    # the green link down to the river
     nodes=[H],
     junc=[(1305, 640), (1225, 960), (851, 965), (705, 950), (946, 1400)] + [bufpt(v_) for v_ in (695, 962, 1400)],
     stations=[(90, 'Las Gabias'), (851, 'Central park'), ('b', 730, 'Workshops'), ('b', 1480, 'River park south')],
     rows={})

mains = [curve(c) for c in SK['main']]
if 'ring' in SK:
    (cu, cv), rr = SK['ring']; mains.append(LineString(W([(cu + rr * 1.15 * math.cos(t), cv + rr * 0.9 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 73)])))
secs = [curve(c) for c in SK['sec']]; greens = [curve(c) for c in SK['green']]; tracks = [curve(c) for c in SK.get('tracks', [])]
inside = dev.buffer(-2)
mains = [m.intersection(dev.buffer(30)) for m in mains]; secs = [s.intersection(dev.buffer(30)) for s in secs]

# ---------------------------------------------------------------- simple building shapes (metres, x along the street, y away from it)
def R_(x0, y0, x1, y1): return box(x0, y0, x1, y1)
SHAPES = {
    'bar': lambda: R_(-38, 0, 38, 15),
    'L': lambda: unary_union([R_(-30, 0, 30, 14), R_(16, 0, 30, 46)]),
    'court': lambda: R_(-34, 0, 34, 60).difference(R_(-20, 14, 20, 46)).difference(R_(-6, 46, 6, 60)),   # opens to the back garden
    'villa': lambda: unary_union([R_(-31, 4, -19, 16), R_(-6, 2, 6, 14), R_(19, 4, 31, 16)]),
    'pavilion': lambda: unary_union([R_(-28, 0, 10, 24), R_(10, 8, 28, 36)]),
    'greenhouse': lambda: unary_union([R_(-30 + 13 * i, 0, -21 + 13 * i, 40) for i in range(5)]),
    'hall': lambda: R_(-34, 6, 34, 46),
    'office': lambda: unary_union([R_(-30, 0, 30, 14), R_(-30, 0, -16, 40), R_(16, 0, 30, 40)]),
}
STEP = {'bar': 86, 'L': 74, 'court': 82, 'villa': 74, 'pavilion': 70, 'greenhouse': 76, 'hall': 82, 'office': 74}
zone_x = {k: g.buffer(16).intersection(dev) for k, g in zone.items() if not g.is_empty}
road_block = unary_union([m.buffer(14) for m in mains] + [s.buffer(9) for s in secs] + [g.buffer(12) for g in greens] + [t.buffer(6) for t in tracks])
keep_out = unary_union([road_block, spine.intersection(dev), buffer_zone, river_park]).buffer(0)
BUILT = []
def place(ln, off, row):
    for side in ('left', 'right'):
        try: o = ln.parallel_offset(off, side, join_style=2)
        except Exception: continue
        for o_ in getattr(o, 'geoms', [o]):
            if o_.length < 40: continue
            t = 20.0
            while t < o_.length - 20:
                q = o_.interpolate(t); q2 = o_.interpolate(min(t + 5, o_.length))
                use = next((k for k, g in zone_x.items() if g.contains(q)), None)
                shape = SK['rows'].get(use, (None, None))[row] if use else None
                if not shape: t += 40; continue
                a = math.degrees(math.atan2(q2.y - q.y, q2.x - q.x))
                # the shape's back (+y) faces away from the street
                nrm = ln.interpolate(ln.project(q)); away = (q.x - nrm.x, q.y - nrm.y)
                yv = (-math.sin(math.radians(a)), math.cos(math.radians(a)))
                ang = a if yv[0] * away[0] + yv[1] * away[1] >= 0 else a + 180
                g = affinity.rotate(SHAPES[shape](), ang, origin=(0, 0))
                g = affinity.translate(g, q.x, q.y)
                ok = inside.contains(g) and not g.intersects(keep_out) and zone_x[use].buffer(4).contains(g) and not any(g.distance(b) < 9 for b in BUILT)
                if ok: BUILT.append(g); t += STEP[shape]
                else: t += 14
for ln in mains + secs:
    for l in getattr(ln, 'geoms', [ln]):
        if l.length > 60: place(l, 24, 0)
for ln in mains + secs:
    for l in getattr(ln, 'geoms', [ln]):
        if l.length > 60: place(l, 98, 1)
print('sketch buildings', len(BUILT))

# ---------------------------------------------------------------- draw
im = Image.open(BASEPNG).convert('RGB'); dr = ImageDraw.Draw(im, 'RGBA')
def poly(g, fill, out, w=2):
    for p in getattr(g, 'geoms', [g]):
        if p.geom_type == 'Polygon': dr.polygon([tp(c) for c in p.exterior.coords], fill=fill, outline=out, width=w)
def pl(ln, col, w):
    for l in getattr(ln, 'geoms', [ln]):
        if l.geom_type == 'LineString' and l.length > 1: dr.line([tp(c) for c in l.coords], fill=col, width=w, joint='curve')
def dots(ln, col, r, step):
    for l in getattr(ln, 'geoms', [ln]):
        if l.geom_type != 'LineString': continue
        for t in np.arange(0, l.length, step):
            x, y = tp(l.interpolate(float(t)).coords[0]); dr.ellipse((x - r, y - r, x + r, y + r), fill=col)
RAILONLY = bool(os.environ.get('RAILONLY'))                     # programme + railway only: no streets, no buildings
if RAILONLY: BUILT, tracks, secs, mains, greens, SK['nodes'] = [], [], [], [], [], []
COMMON = bool(os.environ.get('COMMON'))                            # the common base: only the stations every alternative has
if COMMON: SK['stations'] = [(90, 'Las Gabias'), ('b', 1480, 'South')]
if OWNERNET: BUILT = []
ADD = (153, 43, 42)                                                # our additions (studio red) next to the owner's streets
for g in BUILT: poly(g, (255, 255, 255, 255), INK + (255,), 3)
for t in tracks: dots(t, (116, 54, 45, 255), 4, 12); pl(t.parallel_offset(7, 'left'), (79, 110, 128, 255), 3)   # farm track + acequia
ORANGE = INK                                                       # streets in the studio's dark brown
for s in secs: pl(s, (255, 255, 255, 255), 24 if OWNERNET else 17); pl(s, (ADD if OWNERNET else ORANGE) + (255,), 15 if OWNERNET else 9)
for m in mains: pl(m, (255, 255, 255, 255), 30); pl(m, ORANGE + (255,), 20)
for g in greens: dots(g, (255, 255, 255, 255), 10, 26); dots(g, PATH + (255,), 7, 26)
PED = (79, 110, 128)                                               # pedestrian streets (owner's blue lines)
for p_ in SK.get('ped', []): c_ = curve(p_); pl(c_, (255, 255, 255, 255), 24); pl(c_, PED + (255,), 14); dots(c_, (255, 255, 255, 255), 3, 14)
OLIVE = (83, 70, 28)
def roundabout(x, y, r):                                           # ring road round a planted island
    dr.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 255), outline=ORANGE + (255,), width=10)
    ri = r * 0.5; dr.ellipse((x - ri, y - ri, x + ri, y + ri), fill=OLIVE + (255,))
def junction(x, y, r):                                             # plain junction: a solid square on the crossing
    dr.rectangle((x - r - 5, y - r - 5, x + r + 5, y + r + 5), fill=(255, 255, 255, 255)); dr.rectangle((x - r, y - r, x + r, y + r), fill=ORANGE + (255,))
for (u, v) in SK['nodes']:
    x, y = tp(xy(u, v))
    if OWNERNET: roundabout(x, y, 50 if (u, v) == SK['nodes'][0] else 38)
    else: r = 34; dr.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 255), outline=ORANGE + (255,), width=9)
for (u, v) in SK.get('junc', []):
    x, y = tp(xy(u, v)); junction(x, y, 15)
# the railway: a track with sleepers, on its bed (not a dotted line)
def railway(ln):
    for l in getattr(ln, 'geoms', [ln]):
        if l.geom_type != 'LineString' or l.length < 5: continue
        pl(l, (41, 16, 12, 255), 40); pl(l, (255, 255, 255, 255), 34)              # ballast bed (drawn wider than real, to read)
        for t in np.arange(2, l.length, 9.0):                                          # sleepers (symbol)
            a = l.interpolate(float(t)); b = l.interpolate(min(float(t) + 1, l.length))
            dx, dy = b.x - a.x, b.y - a.y; n = math.hypot(dx, dy) or 1; nx, ny = -dy / n * 12, dx / n * 12
            dr.line([tp((a.x + nx, a.y + ny)), tp((a.x - nx, a.y - ny))], fill=(164, 146, 80, 255), width=5)
        for s in (-5.5, 5.5):                                                          # two rails (drawn wider than the gauge)
            try: pl(l.parallel_offset(abs(s), 'left' if s > 0 else 'right'), (41, 16, 12, 255), 5)
            except Exception: pass
clipF = box(X0, Y0, X0 + 3500, Y1)
rb = rail_branch.difference(rail_north.buffer(8))
railway(rail_north.intersection(clipF)); railway(rb.intersection(clipF))
def station(pt, ln, name):
    s_ = ln.project(Point(pt)); a = ln.interpolate(max(0, s_ - 45)); b = ln.interpolate(min(ln.length, s_ + 45))
    seg = LineString([a, b])
    off = seg.parallel_offset(11, 'left'); plat = off.buffer(4.5, cap_style=2)
    poly(plat, RED + (255,), (255, 255, 255, 255), 3)
    x, y = tp(ln.interpolate(s_).coords[0]); r = 26
    dr.ellipse((x - r, y - r, x + r, y + r), fill=RED + (255,), outline=(255, 255, 255, 255), width=6)
    dr.text((x, y), 'S', font=F(30, 'B'), fill=(255, 255, 255), anchor='mm')
    dr.text((x + 38, y - 36), name, font=F(30, 'b'), fill=RED, stroke_width=5, stroke_fill=(255, 255, 255))
for st in SK['stations']:
    if st[0] == 'b': ln = rail_branch; v_ = st[1]; pt = ln.interpolate(ln.project(Point(xy(1700 - v_ * 0.27, v_))))   # on the branch at depth v
    else: ln = rail_north; pt = ln.interpolate(ln.project(Point(xy(st[0], -8))))
    station(pt.coords[0], ln, st[-1])

# ---- legend in the empty south-west corner of the map
lx, ly, lw = MX + 40, MY + 2290, 1040
def item(draw_sym, txt):
    global y
    draw_sym(lx + 30, y + 20); dr.text((lx + 150, y), txt, font=F(29), fill=INK); y += 60
def _rail(x, y_):
    dr.line((x, y_, x + 90, y_), fill=INK, width=22); dr.line((x, y_, x + 90, y_), fill=(255, 255, 255), width=16)
    for i in range(0, 90, 7): dr.line((x + i, y_ - 9, x + i, y_ + 9), fill=(164, 146, 80), width=3)
    dr.line((x, y_ - 3, x + 90, y_ - 3), fill=INK, width=3); dr.line((x, y_ + 3, x + 90, y_ + 3), fill=INK, width=3)
if RAILONLY:
    ly = MY + 2860; dr.rectangle((lx, ly, lx + lw, ly + 160), fill=(255, 255, 255, 236), outline=(120, 120, 120, 255), width=3); y = ly + 30
    item(_rail, 'Railway: the track (ballast, sleepers, rails)')
    item(lambda x, y_: (dr.ellipse((x + 25, y_ - 24, x + 73, y_ + 24), fill=RED), dr.text((x + 49, y_), 'S', font=F(28, 'B'), fill=(255, 255, 255), anchor='mm')), 'Station with platform (position proposed)')
elif OWNERNET:
    ly = MY + 2340; dr.rectangle((lx, ly, lx + lw, ly + 640), fill=(255, 255, 255, 236), outline=(120, 120, 120, 255), width=3)
    dr.text((lx + 30, ly + 22), 'STREET NETWORK (your sketch)' if SK.get('ped') else 'STREET NETWORK (your sketch + additions)', font=F(32, 'B'), fill=RED); y = ly + 82
    if SK.get('ped'):
        item(lambda x, y_: (dr.line((x, y_, x + 90, y_), fill=(255, 255, 255), width=30), dr.line((x, y_, x + 90, y_), fill=ORANGE, width=20)), 'Streets for cars (your black lines)')
        item(lambda x, y_: (dr.line((x, y_, x + 90, y_), fill=(255, 255, 255), width=24), dr.line((x, y_, x + 90, y_), fill=(79, 110, 128), width=14)), 'Pedestrian streets (your blue lines)')
    else:
        item(lambda x, y_: (dr.line((x, y_, x + 90, y_), fill=(255, 255, 255), width=30), dr.line((x, y_, x + 90, y_), fill=ORANGE, width=20)), 'Your streets (redrawn smooth)')
        item(lambda x, y_: (dr.line((x, y_, x + 90, y_), fill=(255, 255, 255), width=24), dr.line((x, y_, x + 90, y_), fill=ADD, width=15)), 'Added streets (links, river-park edge, buffer)')
        item(lambda x, y_: [dr.ellipse((x + i * 26 - 7, y_ - 7, x + i * 26 + 7, y_ + 7), fill=PATH) for i in range(4)], 'Added car-free green paths')
    if SK['nodes']: item(lambda x, y_: roundabout(x + 49, y_, 28), 'Roundabout (large: the hub)')
    item(lambda x, y_: junction(x + 49, y_, 13), 'Junction (T / crossing)')
    item(_rail, 'Railway: the track (ballast, sleepers, rails)')
    item(lambda x, y_: (dr.ellipse((x + 25, y_ - 24, x + 73, y_ + 24), fill=RED), dr.text((x + 49, y_), 'S', font=F(28, 'B'), fill=(255, 255, 255), anchor='mm')), 'Station with platform (position proposed)')
    dr.text((lx + 30, y + 6), 'A sketch for discussion, not a measured design.', font=F(26), fill=INK2)
else:
    dr.rectangle((lx, ly, lx + lw, ly + (640 if not tracks else 700)), fill=(255, 255, 255, 236), outline=(120, 120, 120, 255), width=3)
    dr.text((lx + 30, ly + 22), 'STREET + BUILDING SKETCH (proposal, to discuss)', font=F(32, 'B'), fill=RED)
    y = ly + 82
    def item(draw_sym, txt):
        global y
        draw_sym(lx + 30, y + 20); dr.text((lx + 150, y), txt, font=F(29), fill=INK); y += 60
    item(lambda x, y_: (dr.line((x, y_, x + 90, y_), fill=(255, 255, 255), width=30), dr.line((x, y_, x + 90, y_), fill=ORANGE, width=20)), 'Main town street (curved, through the centres)')
    item(lambda x, y_: dr.line((x, y_, x + 90, y_), fill=ORANGE, width=9), 'Neighbourhood street')
    item(lambda x, y_: [dr.ellipse((x + i * 26 - 7, y_ - 7, x + i * 26 + 7, y_ + 7), fill=PATH) for i in range(4)], 'Car-free green path (river → centre)')
    item(lambda x, y_: dr.ellipse((x + 25, y_ - 24, x + 73, y_ + 24), fill=(255, 255, 255), outline=ORANGE, width=8), 'Centre / junction')
    def _rail(x, y_):
        dr.line((x, y_, x + 90, y_), fill=INK, width=22); dr.line((x, y_, x + 90, y_), fill=(255, 255, 255), width=16)
        for i in range(0, 90, 7): dr.line((x + i, y_ - 9, x + i, y_ + 9), fill=(164, 146, 80), width=3)
        dr.line((x, y_ - 3, x + 90, y_ - 3), fill=INK, width=3); dr.line((x, y_ + 3, x + 90, y_ + 3), fill=INK, width=3)
    item(_rail, 'Railway: the track (ballast, sleepers, rails)')
    item(lambda x, y_: (dr.ellipse((x + 25, y_ - 24, x + 73, y_ + 24), fill=RED), dr.text((x + 49, y_), 'S', font=F(28, 'B'), fill=(255, 255, 255), anchor='mm')), 'Station with platform (position proposed)')
    item(lambda x, y_: dr.rectangle((x + 10, y_ - 18, x + 80, y_ + 18), fill=(255, 255, 255), outline=INK, width=3), 'Buildings: simple shapes along the streets')
    if tracks:
        item(lambda x, y_: ([dr.ellipse((x + i * 18 - 4, y_ - 4, x + i * 18 + 4, y_ + 4), fill=(116, 54, 45)) for i in range(6)], dr.line((x, y_ + 12, x + 90, y_ + 12), fill=(79, 110, 128), width=3)), 'Farm track + irrigation ditch')
    dr.text((lx + 30, y + 6), 'Street lines, stations and shapes are a sketch, not a design.', font=F(26), fill=INK2)
os.makedirs(OUTD, exist_ok=True); out = os.path.join(OUTD, 'common_base.png') if COMMON else os.path.join(OUTD, f'alt{A["n"]}_{ALT}_' + ('programme_rail' if RAILONLY else 'owner_streets' if OWNERNET else 'sketch') + '.png'); im.save(out, dpi=(300, 300)); print('wrote', out)
