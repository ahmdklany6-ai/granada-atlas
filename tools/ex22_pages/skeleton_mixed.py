"""Unit 03, the programme map with its mixed areas in zebra stripes (owner, 27 Dec 2026): two colours where two uses share a building, the second one (shops, cafés) being the ground floor;
shops also below the homes on the north side, west of the main street only (the corner next to Armilla is homes only). Same arguments as skeleton_programme_v4.py, whose streets, areas and colours it keeps. The stripes are whole shapes on layers of their own."""
import os
_m = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'skeleton_programme_v4.py')).read()
def _q(a, b):
    global _m
    assert _m.count(a) == 1, (_m.count(a), a); _m = _m.replace(a, b)
GROUND_ = os.environ.get('GROUND', '#F3E6C8')
_q("KEY = [", """_n = [z for z in parts(ZN['Homes'][1]) if (VY - z.centroid.y) / PXM < 560 and (z.centroid.x - VX) / PXM < 1190]; ZN['Homes north'] = (ZN['Homes'][0], U(_n)); ZN['Homes'] = (ZN['Homes'][0], U([z for z in parts(ZN['Homes'][1]) if z not in _n]))
KEY = [""")
_q("('Homes', 'Homes', HOU, None), ('Student homes, cafés below', 'Student homes, cafés below', '#C78E7E', None), ('Offices, shops below', 'Offices, shops below', WK1, None)",
   "('Homes', 'Homes', HOU, None), ('Homes north', 'Homes, shops below', HOU, GROUND_), ('Student homes, cafés below', 'Student homes, cafés below', '#C78E7E', GROUND_), ('Offices, shops below', 'Offices, shops below', WK1, GROUND_)")
_q("*[F5(z, c, c, 1) for z in parts(g)] + ([hatch_(z, h_, 30, 38, 4) for z in parts(g) if z.area > 3000] if h_ else []))", "*[F5(z, c, c, 1) for z in parts(g)])")
_q("edges_ = U(", """def zebra(g, w=26, gap=60, ang=45):                                                                              # stripes in metres on the ground, all on one grid
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang)); x0, y0, x1, y1 = g.bounds; vs = [-x * s + y * c for x in (x0, x1) for y in (y0, y1)]; us = [x * c + y * s for x in (x0, x1) for y in (y0, y1)]; o = []
    for k in range(int(min(vs) // gap) - 1, int(max(vs) // gap) + 2): o += parts(Polygon([(u * c - v * s, u * s + v * c) for u, v in ((min(us), k * gap), (max(us), k * gap), (max(us), k * gap + w), (min(us), k * gap + w))]).intersection(g))
    return [z for z in o if z.area > 40]
def plate(x, y, w, h, r): q = g_((x, y)); return affinity.rotate(box(q[0] - w / 2, q[1] - h / 2, q[0] + w / 2, q[1] + h / 2), -r, origin=q)                       # plain ground under a word
from shapely import affinity
PL = U([plate(862, 484, 215, 78, -12.8), plate(1252, 905, 395, 64, -81), plate(1208, 745, 225, 74, 78)])
for n, t_, c, h_ in KEY:
    if h_: add(I, t_.split(', ')[1].capitalize() + ' ' + t_.split(',')[0].lower(), *[F5(z, h_) for z in zebra(ZN[n][1].difference(PL))])
edges_ = U(""")
_q("""    q = box(0, 0, 96, 50); ls = ''.join('<path d="M%.0f,%.0fL%.0f,%.0f" stroke="%s" stroke-width="4"/>' % (kx + a, y + 7, kx + a + 30, y - 38, h_) for a in (4, 24, 45, 62)) if h_ else ''""",
   """    ls = '' if not h_ else ''.join('<path d="M%.1f,%.1fL%.1f,%.1fL%.1f,%.1fL%.1f,%.1fZ" fill="%s"/>' % (kx + a, y + 9, kx + a + 14, y + 9, kx + a + 50, y - 41, kx + a + 36, y - 41, h_) for a in (0, 32)) + '<path d="M%.1f,%.1fL%.1f,%.1fL%.1f,%.1fZ" fill="%s"/><path d="M%.1f,%.1fL%.1f,%.1fL%.1f,%.1fL%.1f,%.1fZ" fill="%s"/>' % (kx, y - 23, kx + 18, y - 41, kx, y - 41, h_, kx + 64, y + 9, kx + 78, y + 9, kx + 96, y - 16, kx + 96, y - 35.4, h_)""")
exec(_m)
