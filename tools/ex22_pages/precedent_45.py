"""Exercise 2.2 · 45 alternatives again (owner, 22 Dec 2026: "too many circles, suns and centres … go to places that had similar
conditions … and open the 13 dead-end streets"). Every alternative now takes ONE structural rule from ONE real place and draws it on
our land; the place is written under the name. The 13 dead ends of the study (base_edge.json, OSM) are opened: in A the three that meet
our half, in B all, in C all join the street round the fence. The other streets that come down to the fence are real too (OSM).
Drawing, colours and present state: skeleton_45.py. The precedents were read in Wikipedia and in search summaries (22 Dec 2026): the
rule is theirs, every dimension here is ours unless named (113 m Eixample block, 70 × 100 m Hammarby block, 400 m Ciudad Lineal).

usage: as skeleton_45.py; writes the same file names. Not part of the site or of the tests."""
import skeleton_45 as K
from skeleton_45 import *
from shapely.geometry import MultiPoint
from shapely.ops import voronoi_diagram

# ---------------------------------------------------------------- real streets at the fence
def fr(o, d, side):
    o, d = np.array(o, float), np.array(d, float); d = (d - o) / np.linalg.norm(d - o); s = np.array([d[1], -d[0]]) * side
    return lambda a, b: tuple(o + d * a + s * b)
N = fr(NW, N0, 1)                                                # along Churriana's edge from the west, into the base
E = fr((444165, 4110480), (443835, 4108300), 1)                  # along the east edge from the north, into the base (minus = outside)
W = fr(_r0 := K._r[0], K._r[1], 1)                               # along the runway from the north, to the west
NG = {'Los Pinos': 188, 'Camino de Churriana': 501, 'Santa Isabel': 733, 'Las Margaritas': 851, 'Paseo de la Ermita': 1135, 'Lepanto': 1364, 'Toril': 1522, 'Almeria': 1793}
EG = {'Toledo': 118, 'Diputacion': 208, 'Uruguay': 1276, 'Nicaragua': 1775}
DE = [tuple(T(*f['geometry']['coordinates'])) for f in json.load(open(os.path.join(VEC, 'base_edge.json')))['features'] if f['properties']['k'] == 'deadend']
assert len(DE) == 13
n = lambda a, b0=0, b1=3200: L(N(a, b0), N(a, b1))
e = lambda a, b0=0, b1=3200: L(E(a, b0), E(a, b1))
ew = lambda b, a0=-300, a1=2700: L(N(a0, b), N(a1, b))           # parallel to Churriana's edge
ns = lambda b, a0=-300, a1=2700: L(E(a0, b), E(a1, b))           # parallel to the east edge
fl = lambda d: translate(scale(FENCE, 1.3, 1.3), -d, 0)          # parallel to the new fence
wl = lambda b, a0=-300, a1=2400: L(W(a0, b), W(a1, b))           # parallel to the runway
def to(l, *t):
    """the street stops where it meets the first of these"""
    h = l.intersection(unary_union(list(t))); 
    if h.is_empty: return l
    s = [l.project(Point(c)) for g in getattr(h, 'geoms', [h]) for c in g.coords]; s = [z for z in s if z > 40]
    return substring(l, 0, min(s)) if s else l
def rect(F, a0, a1, b0, b1, r=0):
    q = Polygon([F(a0, b0), F(a1, b0), F(a1, b1), F(a0, b1)]); return q.buffer(-r).buffer(r) if r else q
def g2(F, sa, sb, a0=0, b0=0, m=30):
    """a street grid laid on one of the edges"""
    return MultiLineString([L(F(a0 + i * sa, -4000), F(a0 + i * sa, 4000)) for i in range(-m, m)] + [L(F(-4000, b0 + i * sb), F(4000, b0 + i * sb)) for i in range(-m, m)])
def zones(*z): return MultiLineString([l for f, g in z for l in lin(f.intersection(g))] + [l for _, g in z for q in polys(g) for l in lin(LineString(q.exterior.coords).intersection(WIN))])
def sqr(c, s): x, y = (c.x, c.y) if hasattr(c, 'x') else c; return box(x - s, y - s, x + s, y + s)
def lanes(F, sa, sb, j=.24, seed=5):
    """a grid with every crossing pushed a little: small lanes that never run straight"""
    q = random.Random(seed); P_ = {(i, k): F((i + q.uniform(-j, j)) * sa, (k + q.uniform(-j, j)) * sb) for i in range(-3, 32) for k in range(-3, 40)}
    return MultiLineString([L(P_[i, k], P_[i + 1, k]) for i, k in P_ if (i + 1, k) in P_] + [L(P_[i, k], P_[i, k + 1]) for i, k in P_ if (i, k + 1) in P_])
def split(g, ways, w=11): return g.difference(U(ways).buffer(w))
def rl(d, s=BASE): return U([q for q in lin(LineString(big(RIV.simplify(60).buffer(d)).exterior.coords).intersection(s)) if q.length > 200])
WAT = '#A9CBD8'
def D_(set_, name, place, rule, **k): set_.append(K.D(name, place=place, rule=rule, **k))
A, B, C = [], [], []

# ================================================================ A · half the base
FG = [188, 501, 851, 1135, 1522]
fN, fF = g2(N, 118, 86), rotate(grid((FENCE.coords[0][0], 4110000), 0, 96, 130), math.degrees(math.atan2(FENCE.coords[1][1] - FENCE.coords[0][1], FENCE.coords[1][0] - FENCE.coords[0][0])) + 90, origin=(FENCE.coords[0][0], 4110000))
FY_ = lambda y, d: (FENCE.interpolate(FENCE.project(Point(443400, y))).x - d, y)
cs = lambda y, d0=0, d1=3000: L(FY_(y, d0), FY_(y, d1))           # across, from the fence to the west
ys = (4110420, 4109640, 4108860)
X = [cs(4110130), cs(4109700), cs(4109270)]
han = [Polygon([FY_(y, 135), FY_(y, 285), FY_(y - 150, 285), FY_(y - 150, 135)]) for y in np.arange(4110560, 4109150, -205)]
D_(A, 'The hangar row', 'Innovation Park, Dübendorf', 'Work halls on the apron line, the city behind', works=han, homes=[WEST.difference(strip(0, 400))], civics=[strip(305, 395)], greens=[strip(130, 520).intersection(box(442000, 4108000, 444000, 4109140))], cars=[fl(440), ew(620)] + [n(a) for a in (501, 1135)] + [cs(4109640, 440)], walks=[fl(350), n(851), n(1522), cs(4110100, 350), cs(4109270, 350)], fine=zones((fN, WEST.difference(strip(0, 900))), (fF, strip(0, 900))), stars=[FY_(4109640, 350)])
D_(A, 'Many low ridges', 'Buitenschot park, Schiphol', 'A walkable field of ridges against the noise', homes=[WEST.difference(strip(0, 505))], greens=[strip(d, d + 17) for d in range(135, 480, 34)], cars=[fl(520), ew(520)] + [n(a) for a in (501, 1135)] + [cs(4109500, 520)], walks=[cs(y, 80) for y in (4110250, 4109800, 4109200)] + [n(851), n(188)], fine=zones((fN, WEST.difference(strip(0, 1000))), (fF, strip(0, 1000))), shops=[ew(520).buffer(30, cap_style=2).difference(strip(0, 540))], civics=[rect(N, 1000, 1270, 400, 640)], stars=[N(1135, 520)])
D_(A, 'From fence to town', 'Air base and factories, Getafe', 'Aviation at the fence, then research, then homes', works=[split(strip(130, 330), X)], civics=[split(strip(356, 560), X)], cars=[fl(343), fl(575)] + X + [n(a, 0, 1200) for a in (501, 1135)], walks=[fl(900), ew(430), n(851), n(1522)], shops=[fl(612).buffer(24, cap_style=2)], fine=fF, stars=[FY_(4109640, 575)])
lk = Polygon([FY_(4110330, 850), FY_(4110330, 892), FY_(4109500, 892), FY_(4109500, 850)])
D_(A, 'Avenue and water', 'Glattpark, Zürich', 'Traffic on one long edge, water on the other', cars=[fl(262)] + [to(n(a), fl(262)) for a in (188, 501)] + [cs(4110560, 262)], walks=[cs(y, 262, 2000) for y in (4110330, 4110130, 4109920, 4109710, 4109500)] + [fl(560), fl(832), n(851)], greens=[Polygon([FY_(4110360, 820), FY_(4110360, 1050), FY_(4109430, 1050), FY_(4109430, 820)])], shops=[fl(560).buffer(26, cap_style=2).intersection(box(441000, 4109450, 444000, 4110500))], civics=[Polygon([FY_(4110330, 600), FY_(4110330, 800), FY_(4110150, 800), FY_(4110150, 600)])], fine=fF, extra=[('Water', [('fill', lk, WAT)])], stars=[FY_(4110130, 560)])
CO = WEST.difference(K.FENCE.buffer(122, cap_style=2)); INN = CO.buffer(-150).intersection(CO.difference(RIV.buffer(190)))
D_(A, 'Wall outside, lanes inside', 'Bo01, Malmö', 'A tall outer row shelters small crooked lanes', cars=[LineString(big(INN).exterior.coords)] + [to(n(a), INN.boundary) for a in (188, 501, 851, 1135, 1522)], walks=[S(N(501, 150), N(620, 500), N(1050, 700), FY_(4109640, 300)), S(N(1135, 150), N(1080, 500), N(1050, 700), N(1000, 1150)), S(N(1050, 700), N(1500, 500), N(1700, 180))], shops=[Polygon([N(960, 640), N(1150, 610), N(1190, 760), N(1010, 820)])], civics=[Polygon([N(880, 520), N(1000, 560), N(960, 640), N(860, 640)]), Polygon([N(1190, 690), N(1330, 640), N(1370, 760), N(1200, 800)])], greens=[Polygon([N(620, 520), N(760, 470), N(800, 600), N(660, 650)]), Polygon([N(1480, 820), N(1620, 780), N(1660, 930), N(1500, 960)])], fine=zones((lanes(N, 84, 74), INN), (g2(N, 235, 3000), CO.difference(INN).intersection(NE.buffer(260))), (fF, CO.difference(INN).difference(NE.buffer(260)))), stars=[N(1070, 710)])
bd = [Polygon([FY_(y + 265, 120), FY_(y + 265, w), FY_(y - 265, w), FY_(y - 265, 120)]).buffer(-40).buffer(40) for y, w in ((4110400, 1500), (4109690, 1150), (4109020, 620))]
D_(A, 'Beads on the metro', 'Ørestad, Copenhagen', 'One dense quarter for each station, green between', homes=bd, greens=['REST'], cars=[cs(y, 0, w) for y, w in ((4110400, 1500), (4109690, 1150), (4109020, 620))] + [fl(560)] + [to(n(a), cs(4110400)) for a in (501, 851, 1135)], walks=[fl(330), fl(860), n(188)], shops=[Polygon([FY_(y + 45, 225), FY_(y + 45, 420), FY_(y - 45, 420), FY_(y - 45, 225)]) for y in (4110400, 4109690, 4109020)], civics=[Polygon([FY_(y + 45, 430), FY_(y + 45, 545), FY_(y - 150, 545), FY_(y - 150, 430)]) for y in (4110400, 4109690, 4109020)], fine=fF, stars=[FY_(y, 330) for y in (4110400, 4109690, 4109020)])
ax = S(N(60, 160), N(520, 420), N(1080, 860), N(1560, 1420), N(1800, 1860)); lin4 = ax.buffer(200, cap_style=2)
D_(A, 'The 400 m strip', 'Ciudad Lineal, Madrid', 'One main street, 200 m of city on each side', homes=[lin4], greens=['REST'], cars=[ax] + [to(n(a), ax) for a in (188, 501, 851, 1135, 1522)] + [cs(y, 0, 1500).difference(Polygon(list(ax.coords) + [N(-500, 3000), N(-500, 0)]).buffer(0)) for y in (4110060, 4109560, 4109080)], walks=[ax.parallel_offset(200, 'left'), ax.parallel_offset(200, 'right')], shops=[substring(ax, .3, .62, normalized=True).buffer(34, cap_style=2)], civics=[sqr(ax.interpolate(t, normalized=True), 62) for t in (.2, .72, .92)], fine=MultiLineString([L(ax.parallel_offset(210, 'left').interpolate(t, normalized=True), ax.parallel_offset(210, 'right').interpolate(t, normalized=True)) for t in np.linspace(0, 1, 27)] + [ax.parallel_offset(d, s) for d in (70, 135) for s in ('left', 'right')]), stars=[ax.interpolate(t, normalized=True).coords[0] for t in (.2, .46, .72, .92)], metro=M_USER)
D_(A, 'Tram in the main street', 'Rieselfeld, Freiburg', 'Build the town side, leave the river side to nature', homes=[rect(N, -200, 2300, 0, 930)], greens=['REST'], cars=[ew(400), ew(910, 500, 2300)] + [to(n(a), ew(910)) for a in FG], walks=[ew(650), n(733), n(1364), n(1135, 910)], shops=[rect(N, 560, 1560, 355, 445)], civics=[rect(N, 960, 1300, 455, 640)], fine=fN, stars=[N(1135, 400)], metro=M_USER + [L(N(-150, 400), N(1960, 400))])
D_(A, 'Steps down from the metro', 'Kronsberg, Hannover', 'Dense blocks at the metro, low homes at the open land', cars=[fl(262), fl(780), cs(4110130, 215), cs(4109390, 215)] + [to(n(a), cs(4110130)) for a in (501, 1135)], walks=[cs(4109760, 215), fl(520), fl(1040), n(188)], greens=[Polygon([FY_(4110090, 540), FY_(4110090, 760), FY_(4109960, 760), FY_(4109960, 540)]), Polygon([FY_(4109350, 540), FY_(4109350, 760), FY_(4109220, 760), FY_(4109220, 540)]), PARK0.buffer(75).difference(PARK0)], shops=[fl(262).buffer(34, cap_style=2).intersection(box(441000, 4109300, 444000, 4110200))], civics=[Polygon([FY_(4109940, 540), FY_(4109940, 760), FY_(4109800, 760), FY_(4109800, 540)])], fine=fF)
oc = [N(188 + 133.3 * i, 60 + 133.3 * j) for i in range(-2, 16) for j in range(0, 20)]
D_(A, 'The 113 m block', 'Eixample, Barcelona', 'Main streets aim at the real entrances of the town', fw=10, fine=g2(N, 133.3, 133.3, 188, 60), nodes=U([rotate(box(x - 17, y - 17, x + 17, y + 17), FA + 45, origin=(x, y)) for x, y in oc]), cars=[n(188 + 133.3 * 7), n(188 + 133.3 * 2.0), L(N(120, 60), FY_(4109120, 215)), ew(60 + 133.3 * 4)], walks=[n(188 + 133.3 * 5), n(188 + 133.3 * 10), ew(60 + 133.3 * 7)], shops=[rect(N, 188 + 133.3 * 7 - 60, 188 + 133.3 * 7 + 60, 200, 860)], civics=[rect(N, 188 + 133.3 * i + 10, 188 + 133.3 * (i + 1) - 10, 60 + 133.3 * j + 10, 60 + 133.3 * (j + 1) - 10) for i, j in ((5, 3), (5, 4), (8, 3), (8, 4), (9, 6))], greens=[rect(N, 188 + 133.3 * i + 10, 188 + 133.3 * (i + 1) - 10, 60 + 133.3 * j + 10, 60 + 133.3 * (j + 1) - 10) for i, j in ((3, 2), (11, 4), (10, 9), (2, 1), (7, 8))], stars=[N(188 + 133.3 * 7, 60 + 133.3 * 4)])
sb = lambda i: 101 + 400 * i
D_(A, 'Superblocks', 'Poblenou, Barcelona', 'Cars go round the 400 m block, people go through', cars=[n(sb(i)) for i in range(0, 5)] + [ew(60 + 400 * j) for j in range(1, 6)], walks=[n(sb(i) + 200) for i in range(0, 5)] + [ew(260 + 400 * j) for j in range(0, 5)], fine=g2(N, 133.3, 100, 101, 60), civics=[rect(N, sb(i) + 137, sb(i) + 263, 60 + 400 * j + 105, 60 + 400 * j + 195) for i, j in ((1, 0), (2, 1), (3, 2), (3, 0), (4, 3))], greens=[rect(N, sb(i) + 137, sb(i) + 263, 60 + 400 * j + 205, 60 + 400 * j + 295) for i in range(0, 5) for j in range(0, 5)], shops=[ew(460).buffer(28, cap_style=2).intersection(rect(N, 501, 1701, 0, 900))], stars=[N(1101, 460)])
D_(A, 'Same blocks as the town', 'Hammarby Sjöstad, Stockholm', '70 × 100 m blocks, 18 m streets, Churriana goes on', fw=9, fine=g2(N, 88, 118, 188 - 44, 60), cars=[n(a) for a in (188, 501, 851, 1135, 1522)] + [ew(60 + 118 * 4)], walks=[n(733), n(1364), ew(60 + 118 * 8), ew(60 + 118 * 2)], shops=[ew(60 + 118 * 4).buffer(30, cap_style=2).intersection(rect(N, 420, 1800, 0, 900))], civics=[rect(N, 1144 + 8, 1144 + 254, 60 + 118 * 4 + 40, 60 + 118 * 6 - 9), rect(N, 520, 696, 60 + 118 * 3, 60 + 118 * 4 - 40)], greens=[rect(N, 860, 1125, 60 + 118 * 6, 60 + 118 * 8 - 9), rect(N, 1390, 1510, 60 + 118 * 8 + 9, 60 + 118 * 11)], stars=[N(1135, 532)])
HR = LineString(big(CO.buffer(-105).difference(RIV.buffer(215)).buffer(-90).buffer(90)).exterior.coords); gs = S(N(330, 190), N(720, 420), N(1130, 650), N(1420, 1050), N(1640, 1560))
D_(A, 'Cars outside, bikes inside', 'Houten, Utrecht', 'A ring for cars, a green spine for bikes and feet', cars=[HR] + [to(n(a), HR) for a in FG] + [cs(4109640, 0, 330)], walks=[gs, L(N(1130, 650), N(1135, 40)), L(N(1130, 650), FY_(4109640, 100)), L(N(1130, 650), N(880, 1100)), L(N(720, 420), N(501, 40)), L(N(1420, 1050), N(1180, 1450))], greens=[gs.buffer(48)], shops=[rect(N, 1040, 1230, 480, 590)], civics=[rect(N, 1040, 1230, 712, 860), rect(N, 560, 660, 420, 530)], fine=g2(N, 104, 88), stars=[N(1130, 640)])
D_(A, 'Every street reaches the river', 'Madrid Río', 'The park is measured by its bridges', cars=[n(a, 0, 3000) for a in (188, 501, 1135, 1522)] + [ew(520)], walks=[n(a, 0, 3000) for a in (343, 643, 851, 1010, 1364, 1700)] + [rl(150, WEST)], greens=[RIV.buffer(235)], fine=g2(N, 86, 128, 188), shops=[n(1135).buffer(30, cap_style=2).intersection(rect(N, 900, 1400, 250, 900))], civics=[rect(N, 1185, 1350, 540, 720), rect(N, 860, 1080, 540, 640)], stars=[N(1135, 520)], bridges=[n(a, 0, 3000) for a in (188, 343, 501, 643, 851, 1010, 1135, 1364, 1522, 1700)])
wetl = RIV.buffer(390).intersection(WEST); pond = [ell((442190, 4109820), 150, 52, -38), ell((442640, 4109440), 175, 60, -44), ell((443020, 4109020), 120, 50, -44)]
D_(A, 'Let the low land flood', 'Salburua, Vitoria-Gasteiz', 'Wetland on the river side, one avenue through the town', greens=[wetl], cars=[fl(560), ew(480, 200)] + [n(a, 0, 900) for a in (501, 1135)] + [cs(4109700, 0, 700)], walks=[rl(395, WEST), n(851, 0, 1500), n(1522, 0, 1700), cs(4110130, 215, 2200)], shops=[fl(560).buffer(32, cap_style=2).intersection(box(441000, 4109650, 444000, 4110420))], civics=[Polygon([FY_(4110180, 610), FY_(4110180, 760), FY_(4109960, 760), FY_(4109960, 610)])], fine=fF, extra=[('Ponds', [('fill', U(pond), WAT)])], stars=[FY_(4110130, 560)])

# ================================================================ B · all the base
J1 = K.J1; WB = BASE.intersection(rect(E, 640, 2020, 14, 120)); GE = [208, 1276, 1415, 1612, 1775]
Oj = lambda c: S(c, ((c[0] + 443900) / 2, (c[1] + 4108870) / 2), (443935, 4108800), (444600, 4108500), OGI)
def mt(*c, og=1, ga=0):
    """the new metro comes from L1 at the north, follows the main street and leaves at the south"""
    o = [S(J1, *c, (443180, 4107900), ALH)]
    if og: o.append(Oj(c[og]))
    if ga is not None: o.append(S(GAB, (441300, 4110100), ((441300 + c[ga][0]) / 2, (4110050 + c[ga][1]) / 2), c[ga]))
    return o
wk = lambda *w: [split(WB, list(w) + [e(a) for a in (1415, 1612, 1775)], 13)]
gN, gE, gW = g2(N, 118, 88), g2(E, 118, 92), g2(W, 118, 92)
EAST, WST = BASE.intersection(rect(W, -900, 3000, -2000, -62)), BASE.intersection(rect(W, -900, 3000, 62, 3000))
nat = zones((gN, WST), (gE, EAST))
b = big(BASE.intersection(rect(W, -900, 3000, 95, 3000)).difference(RIV.buffer(330)).difference(NE.buffer(260))); lp = big(b.buffer(-140).buffer(140)); LP = LineString(lp.exterior.coords); cc = (442960, 4109930)
lakeP = big(lp.buffer(-190).buffer(-50).buffer(50)); lake = big(lakeP.buffer(-85).buffer(-20).buffer(20))
D_(B, 'One loop, one lake', 'Aspern Seestadt, Vienna', 'A loop street round a shared lake park, metro first', cars=[LP] + [to(n(a), LP) for a in NG.values() if a in (188, 501, 851, 1135, 1364, 1793)] + [to(e(a), LP) for a in EG.values()], greens=[lakeP], walks=[to(L(N(1135, 330), N(1100, 1500)), lakeP.boundary), n(1364, 330, 520), e(1276, 700, 1100), LineString(lakeP.exterior.coords), n(733, 330, 1000)], shops=[LineString(lakeP.exterior.coords).buffer(56).difference(lakeP).intersection(rect(N, 300, 2300, 0, 560))], civics=[LineString(lakeP.exterior.coords).buffer(75).difference(lakeP).intersection(rect(W, 200, 1100, 0, 420).difference(rect(N, 300, 2300, 0, 580)))], works=wk(), fine=nat, extra=[('Lake', [('fill', lake, WAT)])], stars=[N(1200, 500)], metro=mt((443330, 4110300), (443330, 4109300), (443250, 4108650)))
seam = [rect(N, 0, 2100, 62, 150), rect(E, 330, 2120, 0, 88)]
D_(B, 'The old fence turns green', 'Mueller, Austin', 'Parks on the old fence line, shared by both sides', works=[split(BASE.intersection(rect(E, 800, 2000, 105, 215)), [e(a) for a in GE])], greens=seam + [rect(N, 700, 760, 100, 1500), rect(W, 1130, 1190, -500, 1100)], cars=[n(a) for a in (188, 501, 1135, 1793)] + [e(a) for a in (208, 1276, 1775)] + [ew(560)], walks=[ew(106, 0, 2100), ns(44, 330, 2150), n(851), n(1522), e(1612)], shops=[rect(N, 1180, 1480, 480, 640)], civics=[rect(N, 1180, 1480, 655, 790), rect(N, 1020, 1090, 480, 790)], fine=nat, stars=[N(1330, 560)], metro=mt(N(1800, 260), N(1330, 575), (443080, 4109200), (443200, 4108600), og=2, ga=1))
crk = S(N(2030, 40), N(1700, 420), N(1480, 820), N(1420, 1250), N(1260, 1700)); cz = crk.buffer(60)
half_ = Polygon(list(crk.coords) + [N(1200, 4000), N(-900, 4000), N(-900, -300), N(2030, -300)]).buffer(0)
D_(B, 'Two grids and a creek', 'Central Park, Denver', 'Each town grid goes on, a creek is where they meet', works=wk(), greens=[cz], cars=[to(n(a), crk) for a in (188, 501, 851, 1135, 1364)] + [to(e(a), crk) for a in (208, 700, 1276, 1775)] + [ew(480).intersection(half_), ns(420)], walks=[crk, to(n(1522), crk), to(n(733), crk), to(e(1000), crk), to(e(1612), crk)], extra=[('Creek', [('line', crk, WATER, 14)])], fine=zones((gN, BASE.intersection(half_)), (gE, BASE.difference(half_))), shops=[rect(N, 960, 1500, 445, 515)], civics=[rect(N, 1150, 1350, 530, 700), rect(E, 1290, 1450, 440, 560)], stars=[N(1250, 480), E(1276, 420)], metro=mt(N(1880, 330), E(700, 430), E(1276, 430), E(1900, 400), og=2))
bn = lambda a, b: RIV.simplify(60).buffer(b).difference(RIV.simplify(60).buffer(a)).intersection(BASE)
D_(B, 'Three bands', 'Messestadt Riem, Munich', 'Work, homes and park side by side, metro in between', works=[split(BASE.intersection(rect(E, 640, 2020, 14, 230)), [e(a) for a in GE])], greens=[bn(0, 430)], cars=[rl(1010), rl(460)] + [to(n(a), rl(460)) for a in (188, 501, 851, 1135, 1522, 1793)] + [to(e(a), rl(460)) for a in (208, 1276, 1775)], walks=[rl(430), rl(740), to(n(1364), rl(150)), to(e(700), rl(150))], shops=[rl(1010).buffer(32, cap_style=2).intersection(rect(N, 900, 1700, 200, 1200))], civics=[bn(1055, 1190).intersection(rect(N, 1000, 1700, 200, 1100))], fine=nat, extra=[('Lake', [('fill', bn(250, 330).intersection(rect(N, 900, 1500, 0, 3000)), WAT)])], stars=[max(lin(rl(1010)), key=lambda q: q.length).interpolate(.5, normalized=True).coords[0]], metro=mt((443430, 4110420), (443290, 4109900), (443380, 4109300), (443340, 4108600)))
pk = Polygon([N(900, 640), N(1330, 560), N(1560, 800), N(1520, 1180), N(1180, 1250), N(880, 1000)]).buffer(-60).buffer(60); pc = (pk.centroid.x, pk.centroid.y)
arms = [(N(501, 90), 40), (N(1135, 60), 60), (N(1793, 60), 50), (E(700, 10), 50), (E(1612, 10), 60), ((443240, 4108700), 80), (N(560, 1000), 70)]
D_(B, 'Hand with seven fingers', 'Nansen Park, Fornebu', 'One park, seven green arms, 40 to 80 m wide', works=wk(), greens=[pk] + [S(pc, ((pc[0] + q[0]) / 2 + 30, (pc[1] + q[1]) / 2 - 25), q).buffer(w / 2) for q, w in arms], cars=[LineString(pk.buffer(75).exterior.coords)] + [to(n(a), pk.buffer(75).boundary) for a in (188, 733, 851, 1364, 1522)] + [to(e(a), pk.buffer(75).boundary) for a in (208, 1276, 1775)], walks=[S(pc, ((pc[0] + q[0]) / 2 + 30, (pc[1] + q[1]) / 2 - 25), q) for q, w in arms], shops=[pk.buffer(130).difference(pk.buffer(88)).intersection(rect(N, 900, 1700, 300, 640))], civics=[pk.buffer(180).difference(pk.buffer(88)).intersection(rect(N, 1560, 2200, 600, 1300))], fine=nat, stars=[N(1364, 480)], metro=mt(N(1900, 420), N(1690, 900), (443180, 4109050), (443220, 4108600)))
cityW = BASE.intersection(rect(W, -900, 3000, 230, 3000))
D_(B, 'Runway town, station town', 'Kai Tak, Hong Kong', 'The runway keeps its line, inland is an ordinary grid', works=wk(), cars=[wl(215), wl(-150)] + [to(n(a), wl(215)) for a in (188, 501, 851, 1135, 1522)] + [ew(520)] + [e(a, 0, 1100) for a in (208, 1276, 1775)], walks=[wl(0), to(n(1364), wl(215)), ew(850), e(700, 0, 1000)], shops=[rect(W, 250, 1750, 78, 128), rect(N, 960, 1400, 480, 560)], civics=[rect(W, 1770, 2000, 78, 200), rect(N, 1000, 1360, 580, 740)], greens=[rect(N, 1000, 1360, 740, 860)], fine=zones((gN, cityW), (g2(W, 150, 70, 0, 62), BASE.difference(cityW))), stars=[N(1180, 520), W(1200, 100)], metro=mt((443390, 4110500), N(1400, 545), N(1180, 700), (443080, 4109150), og=3, ga=2))
D_(B, 'Half street, half park', 'Xuhui Runway Park, Shanghai', 'The runway is one long section: cars, bikes, walk, park', works=wk(), cars=[wl(92)] + [to(n(a), wl(92)) for a in (188, 501, 851, 1135, 1522)] + [e(a, 0, 1200) for a in GE] + [ew(520)], walks=[wl(-20), wl(30), n(1364), ew(860)], shops=[split(rect(W, 150, 1750, 110, 172), [e(a) for a in GE])], civics=[split(rect(W, 600, 1500, 185, 300), [e(a) for a in GE]), rect(W, 520, 660, -200, -80)], fine=zones((gN, BASE.intersection(rect(W, -900, 3000, 420, 3000))), (gW, BASE.intersection(rect(W, -900, 3000, -2000, 420)))), stars=[W(500, 100), W(1150, 100)], metro=mt(W(150, 92), W(1000, 92), W(1900, 92)))
hub = [W(a, 0) for a in (150, 620, 1090, 1560, 2010)]
D_(B, 'Five quarters on a walking runway', 'Downsview, Toronto', 'A 2 km car-free spine, each quarter has its own square', works=wk(), cars=[wl(430), wl(-330)] + [to(n(a), wl(430)) for a in (188, 501, 851, 1135, 1522)] + [e(a, 0, 900) for a in (208, 700, 1276, 1775)] + [ew(560)], walks=[wl(0)] + [L(W(a, -330), W(a, 900)) for a in (150, 620, 1090, 1560, 2010)], shops=[rect(W, a - 70, a + 70, 78, 170) for a in (150, 620, 1090, 1560)], civics=[rect(W, a - 70, a + 70, 178, 300) for a in (620, 1090, 1560)] + [rect(W, 1020, 1160, -210, -78)], greens=[rect(W, a - 25, a + 25, 170, 900) for a in (385, 855, 1325)], fine=zones((gN, BASE.intersection(rect(W, -900, 3000, 640, 3000))), (gW, BASE.intersection(rect(W, -900, 3000, -2000, 640)))), stars=hub[:4], metro=mt(W(200, 430), W(1090, 430), W(1800, 400)))
PKR = rect(W, 120, 1980, -120, 175, 60)
D_(B, 'The runway inside the park', 'Casa Anfa, Casablanca', 'A big park keeps the runway, all quarters face it', works=wk(), greens=[PKR], cars=[LineString(PKR.buffer(24).exterior.coords)] + [to(n(a), PKR.buffer(24).boundary) for a in (188, 501, 851, 1135, 1522)] + [to(e(a), PKR.buffer(24).boundary) for a in GE] + [ew(560, -300, 1700), to(L(N(2000, 0), N(2000, 900)), PKR.buffer(24).boundary)], walks=[wl(0, 120, 1980), ew(900, -200, 1650), n(1364, 0, 900), L(W(700, -300), W(700, 1100)), L(W(1300, -300), W(1300, 900))], shops=[rect(N, 960, 1500, 525, 595), rect(W, 620, 780, 200, 262)], civics=[rect(W, 800, 1240, 212, 330)], fine=nat, stars=[N(1135, 560), W(700, 230)], metro=mt(W(150, 215), W(1000, 350), W(1800, 230)))
CP = rect(N, 620, 1330, 560, 1180, 50)
D_(B, 'Repair the cut', 'Parque Bicentenario, Santiago', 'First carry the closed streets across, side to side', works=wk(), greens=[CP], cars=[n(a) for a in (188, 501, 1364, 1793)] + [to(n(851), CP.boundary), to(n(1135), CP.boundary)] + [e(a) if a not in (700,) else to(e(a), CP.boundary) for a in (208, 1276, 1775)] + [ew(520)], walks=[e(700), e(1500), n(975), n(1522), e(1000), ew(870, 500, 2400)], shops=[rect(N, 501, 1700, 482, 510)], civics=[rect(N, 1385, 1510, 560, 900)], fine=nat, stars=[N(1364, 520), E(1276, 500)], metro=mt(N(1850, 350), E(700, 640), E(1276, 640), E(1950, 420), og=2))
core_ = big(BASE.difference(RIV.buffer(150)).buffer(-430).buffer(-60).buffer(60))
D_(B, 'Quiet core, built rim', 'Johannisthal, Berlin', 'The airfield stays open, homes stand on its edge', works=wk(), greens=[core_], cars=[LineString(core_.buffer(40).exterior.coords)] + [to(n(a), core_.buffer(40).boundary) for a in (188, 501, 733, 851, 1135, 1364, 1522, 1793)] + [to(e(a), core_.buffer(40).boundary) for a in GE + [700]], walks=[LineString(core_.buffer(-70).exterior.coords), LineString(core_.buffer(200).exterior.coords), n(1135, 400, 2000), e(1276, 400, 1500)], shops=[core_.buffer(112).difference(core_.buffer(54)).intersection(rect(N, 850, 1700, 0, 500))], civics=[core_.buffer(150).difference(core_.buffer(54)).intersection(rect(E, 640, 1500, 0, 700))], fine=nat, stars=[N(1364, 350)], metro=mt(E(330, 330), E(900, 330), E(1700, 300)))
sp = S(N(1135, 0), N(1240, 520), N(1500, 1100), N(1800, 1750), (443660, 4108420))
D_(B, 'One spine, all go to the water', 'Hobsonville Point, Auckland', 'A main road on the high side, side streets fall to the river', works=wk(), cars=[sp] + [to(n(a), rl(170)) for a in (188, 501, 851)] + [to(e(a), sp) for a in (208, 700, 1276, 1775)] + [to(n(1793), sp), to(n(1522), sp)], walks=[rl(150)] + [L(sp.interpolate(t, normalized=True), RIV.interpolate(RIV.project(sp.interpolate(t, normalized=True)))) for t in (.14, .28, .41, .54, .67, .8)], shops=[substring(sp, .3, .58, normalized=True).buffer(38, cap_style=2)], civics=[rect(N, 1330, 1440, 380, 640), rect(N, 1580, 1720, 980, 1180)], greens=[bn(0, 230)], fine=nat, stars=[sp.interpolate(.3, normalized=True).coords[0], sp.interpolate(.58, normalized=True).coords[0]], metro=mt(N(1750, 300), sp.interpolate(.4, normalized=True).coords[0], sp.interpolate(.65, normalized=True).coords[0], og=2))
va = S(N(1560, 0), N(1480, 500), N(1450, 1000), N(1560, 1500), (443400, 4108650)); row = [va.interpolate(t, normalized=True).coords[0] for t in np.linspace(.08, .92, 11)]
bow = [S(N(1480 - 560, 120 + 190 * i), (q[0], q[1]), E(420 + 170 * i, 180)) for i, q in enumerate(row[:10])]
RD = LineString(big(BASE.difference(RIV.buffer(165)).buffer(-95)).exterior.coords)
D_(B, 'Tram spine, quiet side streets', 'Vauban, Freiburg', 'Cars stay on the rim, side streets are for people', works=wk(), cars=[RD] + [to(n(a), RD) for a in NG.values()] + [to(e(a), RD) for a in EG.values()], walks=[va] + bow[::2], greens=[va.buffer(26)] + [q.buffer(17) for q in bow[1::2]], shops=[substring(va, .2, .6, normalized=True).buffer(74).difference(va.buffer(34))], civics=[sqr(row[i], 95) for i in (3, 7)], fine=nat, stars=[row[2], row[5], row[8]], metro=mt(row[1], row[4], row[7], row[10], og=2, ga=1))
sqs = [N(a, b) for a, b in ((501, 330), (851, 420), (1135, 700), (1522, 420), (1364, 1150), (1793, 900), (1000, 1080))] + [E(a, b) for a, b in ((760, 300), (1276, 330), (1612, 330))]
D_(B, 'Small plots, open ground floors', 'French Quarter, Tübingen', 'Plots, not whole blocks; work and shops on every street', works=wk(), cars=[n(a) for a in (188, 501, 851, 1135, 1522, 1793)] + [e(a) for a in GE] + [ew(420), ew(1000)], walks=[n(733), n(1364), ew(700), e(1000)], shops=[ew(420).buffer(25, cap_style=2).intersection(BASE), ew(1000, 700, 2000).buffer(25, cap_style=2)], civics=[box(x - 45, y - 45, x + 45, y + 45) for x, y in sqs[::2]], greens=[box(x - 48, y - 48, x + 48, y + 48) for x, y in sqs[1::2]], fine=zones((g2(N, 59, 72), WST), (g2(E, 59, 72), EAST)), fw=4.5, stars=[N(1135, 420), N(1522, 1000), E(1276, 330)], metro=mt(N(1650, 430), N(1522, 900), (443160, 4109000), (443220, 4108600)))
dg = L(N(70, 80), E(1612, 0))
D_(B, 'One diagonal', 'Franklin, Mannheim', 'A single new line links Las Gabias to Ogíjares', works=wk(), cars=[dg] + [n(a) for a in (188, 501, 851, 1364, 1793)] + [e(a) for a in (208, 1276, 1775)], walks=[n(1135), n(1522), ew(500), e(700)], shops=[substring(dg, .32, .62, normalized=True).buffer(36, cap_style=2)], civics=[Polygon([dg.interpolate(.45, normalized=True).coords[0], N(1364, 500), N(1364, 900)]).buffer(-14), rect(N, 1130, 1340, 480, 620)], greens=[rect(N, 1385, 1510, 520, 700), rect(N, 520, 720, 700, 850)], fine=nat, stars=[dg.interpolate(t, normalized=True).coords[0] for t in (.32, .5, .72)], metro=mt((443400, 4110300), dg.interpolate(.62, normalized=True).coords[0], (443320, 4108800), og=1))

# ================================================================ C · rings around the base
OE = lambda a, b: E(a, -b)                                       # outside the east edge
MR, out, R, RA, offs, TP = K.MR, K.out, K.R, K.RA, K.offs, K.TP
sb_ = lambda *d: [BASE.buffer(q, 32) for q in d]
ES = RA(0, 1, 48)             # the street round the fence: the 13 dead ends join it
M5 = out('GAB', 'CHU', 'ARM', 'OGI', 'ALH')
gO = g2(OE, 118, 92); near3 = lambda g: [g[0], g[1], g[2]]
STR = {k: L(R(t, 48), p) for (k, t), p in zip({'GAB': .02, 'CHU': .27, 'ARM': .47, 'OGI': .84, 'ALH': .985}.items(), (TP['GAB'], TP['CHU'], TP['ARM'], TP['OGI'], TP['ALH']))}
rad = lambda *t, d=1100: [S(R(q, 48), R(q, d / 2), R(q, d)) for q in t]
FA5 = list(STR.values())
def Cx(name, place, rule, **k): k.setdefault('metro', M5); k['cars'] = [ES] + k.get('cars', []); D_(C, name, place, rule, **k)
q1 = lambda b: rect(OE, 700, 2100, -20, b, 60)
Cx('One loop, one corner', 'Dübendorf air base, Zurich', 'A path round the whole fence, building in one place', rings=[q1(330), q1(640), q1(960)], cars=[S(OE(1276, 48), OE(1276, 960)), S(OE(1775, 48), OE(1775, 960)), FA5[3]], walks=[S(OE(1000, 48), OE(1000, 960)), S(OE(1520, 48), OE(1520, 960)), S(OE(700, 480), OE(2100, 480))], fine=gO, shops=[rect(OE, 1290, 1500, 230, 300)], civics=[rect(OE, 1290, 1500, 310, 420)], stars=[OE(1276, 260)])
axs = L(tuple(np.array(W(-2400, 0))), W(4400, 0)); cor = axs.buffer(230)
Cx('Keep the runway line open', 'NAS Oceana, Virginia Beach', 'Nothing new in line with the runway, grow on its sides', rings=[g.difference(cor) for g in offs(380, 720, 1080)], cars=FA5[2:4] + rad(.62, .74), walks=rad(.68, .8, .56) + [RA(.3, .9, 550)], fine=gO, shops=[rect(OE, 640, 900, 60, 120)], civics=[rect(OE, 640, 900, 130, 230)], stars=[OE(770, 90)], extra=[('Runway line', [('line', cor.intersection(WIN).boundary, INK, 5, '20 26', .45)])])
rr = [RL.buffer(q, 32) for q in (900, 1180, 1480)]
Cx('A lid that rises', 'Songshan airport, Taipei', 'Distance from the runway sets the height, not the fence', rings=rr, cars=FA5[1:4] + rad(.6, .72), walks=[LineString(q.exterior.coords).difference(RIV.buffer(200)).intersection(K.side0) for q in rr[:2]], fine=g2(W, 118, 92), shops=[rect(OE, 1050, 1250, 60, 125), rect(N, 1150, 1500, -130, -70)], civics=[rect(OE, 860, 1040, 60, 170)], stars=[OE(1150, 90), N(1320, -100)])
nod = [(OE, 160, 300), (OE, 1000, 420), (OE, 1700, 520)]; nn = lambda s: [rect(F, a - s, a + s, b - s, b + s, 40) for F, a, b in nod] + [rect(N, 1250 - s, 1250 + s, -300 - s, -300 + s, 40)]
Cx('Height only at named points', 'Royal Docks, London', 'Low everywhere, high only at marked stations', rings=[offs(620)[0].difference(U(nn(260))), U(nn(260)).difference(U(nn(150))), U(nn(150))], raw=1, cars=FA5[1:4] + [S(OE(1000, 48), OE(1000, 800)), S(OE(1700, 48), OE(1700, 900))], walks=[RA(.05, .95, 330)], fine=gO, shops=[rect(F, a - 60, a + 60, b - 35, b + 35) for F, a, b in nod], civics=[rect(F, a - 60, a + 60, b + 45, b + 120) for F, a, b in nod], stars=[F(a, b) for F, a, b in nod] + [N(1250, -300)])
eq = lambda d: [rect(N, 120, 900, 30, -d, 50), rect(N, 1150, 1980, 30, -d, 50), rect(OE, 250, 1050, -30, d, 50), rect(OE, 1230, 2080, -30, d, 50)]
Cx('Four quarters outside the line', 'Tempelhofer Feld plan, Berlin', 'Berlin voted against building inside, so build outside', rings=[U(eq(d)) for d in (260, 500, 740)], cars=FA5[1:4] + [S(OE(a, 48), OE(a, 740)) for a in (650, 1655)] + [n(a, -740, -48) for a in (510, 1565)], walks=[RA(.03, .97, 380)], fine=zones((g2(N, 118, 92), U(eq(760)[:2])), (gO, U(eq(760)[2:]))), shops=[rect(OE, 600, 700, 120, 330), rect(OE, 1600, 1710, 120, 330)], civics=[rect(OE, 1720, 1860, 120, 260), rect(OE, 710, 830, 120, 260)], stars=[OE(650, 330), OE(1655, 330)])
wall = Polygon(list(RA(.03, .97, 285).coords) + list(RA(.03, .97, 232).coords)[::-1]).buffer(0)
Cx('One street, one long front', 'Central Park edge, New York', 'A single street and a single wall of buildings', cars=[RA(.0, 1, 310)] + FA5[2:4] + rad(.55, .64, .73), walks=rad(.5, .6, .68, .78, .9, .15, .36, d=800), civics=[split(wall, rad(*np.linspace(.08, .93, 16)), 16).intersection(K.side0)], shops=[wall.intersection(rect(OE, 900, 1300, 0, 700))], fine=gO, stars=[OE(1100, 300)])
bw = Polygon(list(RA(.03, .97, 400).coords) + list(RA(.03, .97, 130).coords)[::-1]).buffer(0); cut = rad(*np.linspace(.05, .95, 13), d=900)
pcs = polys(split(bw, cut, 34))
Cx('Double ring', 'Ringstrasse, Vienna', 'A slow civic ring, a fast outer ring, public buildings between', cars=[RA(0, 1, 118), RA(0, 1, 425)] + FA5[2:4], walks=cut[1::2], civics=[q.buffer(-22) for q in pcs[::2]], greens=[q.buffer(-8) for q in pcs[1::2]], fine=gO, stars=[])
rm = Polygon(list(RA(.0, 1, 215).coords) + list(RA(.0, 1, 105).coords)[::-1]).buffer(0); rms = polys(split(rm, rad(*np.linspace(.04, .96, 25), d=700), 9))
Cx('A chain of gardens', 'Planty, Kraków', 'A thin belt is enough: 110 m, many small gardens', rings=offs(300, 520, 760), greens=rms, cars=FA5[2:4] + rad(.55, .65, .75, d=760), walks=[RA(0, 1, 160)] + rad(.12, .2, .35, .42, .6, .7, .8, .9, d=560), fine=gO, extra=[('Gardens', [('fill', q.buffer(-10), ('#B9D79A', '#DCEBC4', '#A5C986')[i % 3]) for i, q in enumerate(rms)])], civics=[rect(OE, 1000, 1140, 235, 330)], shops=[rect(OE, 1150, 1330, 235, 290)], stars=[OE(1145, 260)])
crs = [.10, .20, .30, .40, .50, .62, .74, .86, .95]
bg = Polygon(list(RA(.0, 1, 330).coords) + list(RA(.0, 1, 105).coords)[::-1]).buffer(0)
Cx('A gate at every crossing', 'Grüngürtel, Cologne', 'Green belt, one public building where each road cuts it', cars=rad(*crs, d=1080) + [RA(0, 1, 345)], greens=[bg], walks=[RA(0, 1, 270)], civics=[rotate(box(x - 62, y - 42, x + 62, y + 42), math.degrees(math.atan2(R(t, 400)[1] - y, R(t, 400)[0] - x)), origin=(x, y)) for t in crs for x, y in (R(t, 395),)], fine=gO, stars=[])
nt = lambda b: rect(OE, 380, 2180, 330, b)
Cx('Fix the belt, then build', 'Adelaide Park Lands', 'A wide belt drawn first, a square grid town behind it', free=1, rings=[nt(620), nt(900), nt(1180)], greens=[rect(OE, 150, 2330, 60, 312), rect(OE, 1200, 1330, 312, 1180)], cars=[S(OE(a, 48), OE(a, 1180)) for a in (560, 1000, 1500, 1950)] + [S(OE(380, 330), OE(2180, 330)), S(OE(380, 760), OE(2180, 760)), FA5[3]], walks=[S(OE(a, 48), OE(a, 1180)) for a in (780, 1265, 1720)] + [S(OE(150, 180), OE(2330, 180))], fine=gO, civics=[rect(OE, 1340, 1490, 690, 830), rect(OE, 1040, 1190, 690, 830)], shops=[rect(OE, 1510, 1700, 730, 790), rect(OE, 800, 990, 730, 790)], stars=[OE(1000, 760), OE(1500, 760)])
bl = [(.06, 260, 120), (.16, 210, 80), (.33, 200, 70), (.55, 330, 180), (.66, 280, 130), (.78, 360, 190), (.9, 300, 150)]
def blob(t, d, s, k): x, y = R(t, d); q = random.Random(k); return Polygon([at((x, y), s * q.uniform(.75, 1.35), a) for a in range(0, 360, 40)]).buffer(25).buffer(-10)
Cx('String of repaired places', 'Anillo Verde, Vitoria-Gasteiz', 'Join the river, farms and gaps that already exist', greens=[blob(*q, i) for i, q in enumerate(bl)] + [RA(0, 1, 230).buffer(22)], walks=[RA(0, 1, 230), RIV.parallel_offset(60, 'left')], cars=FA5[2:4] + rad(.6, .72), fine=gO, civics=[rect(OE, 820, 960, 330, 430)], shops=[rect(OE, 970, 1130, 330, 390)], stars=[OE(965, 360)])
far = lambda x, y: [rotate(box(q[0] - x, q[1] - y, q[0] + x, q[1] + y), g, origin=q) for q, g in (((444820, 4109300), 82), ((444930, 4108560), 82), ((443340, 4107370), 48), ((441500, 4109400), -38))]
Cx('Towns past the belt', 'Greenbelt, Ottawa', 'If the belt is wide the city jumps, so plan the jump', free=1, wide=1, rings=[U(far(330, 260)).difference(U(far(220, 170))), U(far(220, 170)).difference(U(far(120, 90))), U(far(120, 90))], greens=[RA(0, 1, 200).buffer(120)], cars=FA5[2:] + [S((444820, 4109300), (444930, 4108560), (444400, 4107900), (443340, 4107370))], walks=[S(OE(1000, 48), (444820, 4109300)), S(OE(1700, 48), (444930, 4108560)), S((441640, 4109960), (441500, 4109400))], fine=grid((444820, 4109300), 0, 112, 92), shops=[sqr(q, 42) for q in ((444820, 4109300), (444930, 4108560), (443340, 4107370), (441500, 4109400))], civics=[sqr(q, 85) for q in ((444820, 4109300), (444930, 4108560), (443340, 4107370), (441500, 4109400))], stars=[(444820, 4109300), (444930, 4108560), (443340, 4107370)], metro=MR + [S(R(.62, 95), (444820, 4109300), (444930, 4108560), OGI), S(R(1, 95), (443340, 4107370), ALH), S(R(0, 95), (441150, 4110420), GAB)])
fg = [S(OE(300, 95), (444700, 4110300), (445250, 4110150)), S(OE(1000, 95), (444600, 4109350), (445300, 4109150)), S(OE(1750, 95), (444500, 4108500), OGI), S(R(1, 95), (443500, 4107600), ALH)]
fb = lambda w: U([q.buffer(w, cap_style=2) for q in fg])
Cx('Growth follows the rail', 'Finger Plan, Copenhagen', 'Build along the metro lines, keep the land between open', free=1, wide=1, rings=[fb(270).difference(fb(165)), fb(165).difference(fb(85)), fb(85)], greens=[], cars=[q.parallel_offset(125, 'left') for q in fg], walks=[RA(.4, 1, 420), RA(.5, 1, 800)], fine=MultiLineString([L(q.interpolate(t, normalized=True), tuple(np.add(q.interpolate(t, normalized=True).coords[0], (0, 0.1)))) for q in fg for t in (.5,)] + lin(gO)), shops=[sqr(q.interpolate(t, normalized=True), 40) for q in fg for t in (.3, .68)], civics=[sqr(q.interpolate(t, normalized=True), 82) for q in fg for t in (.3, .68)], stars=[q.interpolate(t, normalized=True).coords[0] for q in fg for t in (.3, .68)], metro=MR + fg + [out('GAB')[-1], out('CHU')[-1]])
wd = [Polygon([R(t - .008, 60), R(t + .008, 60), R(t + .034, 1150), R(t - .034, 1150)]) for t in (.555, .665, .775, .90)]
Cx('Green wedges', 'General Extension Plan, Amsterdam', 'Farmland comes in between the quarters, down to the fence', rings=[g.difference(U(wd)) for g in offs(380, 720, 1080)], greens=wd, cars=rad(.5, .61, .72, .84, d=1080) + [FA5[3]], walks=rad(.555, .665, .775, .9, d=1080) + [RA(.4, .97, 560)], fine=gO, shops=[rotate(box(x - 70, y - 30, x + 70, y + 30), 0) for x, y in (R(.61, 330), R(.72, 330), R(.84, 330))], civics=[rotate(box(x - 70, y + 38, x + 70, y + 120), 0) for x, y in (R(.61, 330), R(.72, 330), R(.84, 330))], stars=[R(.61, 330), R(.72, 330), R(.84, 330)])
tn = lambda d: [rect(N, -430, 60, -40 - d, 60, 60), rect(N, 950, 1950, -40 - d, 20, 60), rect(OE, 120, 640, -20, 160 + d, 60), rect(OE, 1420, 2060, 120, 280 + d, 60), Polygon([(442700, 4106880 + 40), (443250, 4106880), (443350 + d * .1, 4107200 + d * .6), (442750, 4107150 + d * .6)]).buffer(-40).buffer(40)]
Cx('Towns stay separate', 'Green Heart, Randstad', 'Each town grows by itself, the middle stays empty', free=1, wide=1, rings=[U(tn(d)) for d in (140, 330, 540)], cars=FA5, walks=[RA(0, 1, 300)], fine=gO, civics=[rect(OE, 1640, 1780, 330, 450), rect(OE, 300, 420, 250, 340)], shops=[rect(OE, 1790, 1930, 330, 390), rect(OE, 430, 560, 250, 300)], stars=[OE(1785, 360), OE(425, 275)])

# ================================================================ the opened dead ends
mid = lambda *i: tuple(np.mean([DE[j - 1] for j in i], axis=0))
VIS = {'A': WEST.difference(K.FENCE.buffer(122, cap_style=2)).difference(PARK0.union(RIV.buffer(150)).buffer(6)), 'B': BASE.difference(PARK0.union(RIV.buffer(150)).buffer(6))}
def seen_net(kind, a): return U([x.intersection(VIS[kind]) for x in a.cars]) if kind in VIS else U(a.cars)      # only what is drawn above the park
def opened(kind, a):
    """from the real end of the street, straight over the fence line, to the first street inside"""
    net = seen_net(kind, a); o = []
    if kind == 'C':
        o = [L(q, ES.interpolate(ES.project(Point(q)))) for q in DE]
    else:
        for i, q in enumerate(DE, 1):
            north, east = i <= 4, i in (5, 6, 8, 10, 11, 12, 13)
            if kind == 'A' and i not in (1, 2, 3): continue
            d = np.subtract(N(0, 1), N(0, 0)) if north else np.subtract(E(0, 1), E(0, 0)) if east else np.array((-.09, .996))
            if i == 1: d = np.array((.80, -.60))
            if i == 8: o.append(L(q, DE[5])); continue
            if east:
                a_ = float(np.dot(np.subtract(q, E(0, 0)), np.subtract(E(1, 0), E(0, 0)))); j = [v for v in (208, 1276, 1415, 1612, 1775) if abs(v - a_) <= 75 and net.distance(Point(E(v, 60))) < 3]
                if j: o.append(L(q, E(a_, 0), E(j[0], 75))); continue
            l = L(q, tuple(np.add(q, d * 2600))); l = max(lin(l.difference(PARK0.union(RIV.buffer(150))) if i not in (1, 7, 9) else l), key=lambda z: -z.distance(Point(q)))
            h = l.intersection(net); s = [l.project(Point(c)) for g in getattr(h, 'geoms', [h]) for c in g.coords if not g.is_empty]
            s = [z for z in s if z > (95 if north or east else 150)]; o.append(substring(l, 0, min(s) if s else min(l.length, 700 if i in (1, 7, 9) else 1e9)))
    if kind != 'C':                                               # none stops at the park: it turns along it to the next street
        from shapely.ops import nearest_points
        for j, l in enumerate(o):
            z = Point(l.coords[-1]); g = unary_union([net] + [x for i_, x in enumerate(o) if i_ != j])
            if z.distance(g) > 2: o[j] = LineString(list(l.coords) + [nearest_points(z, g)[1].coords[0]])
    return o
def post(z, G):
    k, i = z; a = SETS[k][1][i - 1]; pen = Rec(); op = opened(k, a); G = [g for g in G if g[0] != 'Churriana streets carry on']
    if k != 'C':
        st = {'A': [(N, v) for v in NG.values() if v < 1900], 'B': [(N, v) for v in NG.values()] + [(E, v) for v in EG.values()]}[k]
        cars = U(a.cars).union(U(a.walks))
        op += [L(F(v, -34), F(v, 10)) for F, v in st if cars.distance(Point(F(v, 5))) < 14]                 # the real street meets ours
    j = [x[0] for x in G].index('Car streets') + 1; w = 19
    G.insert(j, ('Opened streets', [q for y in [pen.line(x, '#FFFFFF', w + 9) for x in op] + [pen.line(x, CAR, w) for x in op] for q in y]))
    if getattr(a, 'bridges', None) if 'bridges' in a.__dict__ else None:
        G.append(('Bridges', [q for x in a.bridges for q in pen.line(x.intersection(RIV.buffer(34)), '#FFFFFF', 17)]))
    if a.main: G.insert([x[0] for x in G].index('Opened streets') + 1, ('Main street', [q for x in a.main for q in pen.line(x, '#FFFFFF', 45) + pen.line(x, CAR, 34)]))
    ends = DE if k != 'A' else DE[:3]
    G.append(('Opened dead ends', [q for c in ends for q in pen.dot(c, 30, INK, '#FFFFFF', 10)])); return G
MAIN = {'A': dict(zip(range(1, 16), (0, 0, 1, 0, 0, 3, 0, 0, 0, 2, 5, 5, 0, 2, 0))), 'B': dict(zip(range(1, 16), (0, 7, 9, 0, 0, 0, 0, 0, 0, 9, 0, 0, 0, 11, 0)))}
for k, z in (('A', A), ('B', B), ('C', C)):
    for i, a in enumerate(z, 1):
        x = a.cars[MAIN[k][i]] if k != 'C' else ES
        if k != 'C': x = x.intersection(WEST.difference(K.FENCE.buffer(122, cap_style=2)) if k == 'A' else BASE)
        a.main = [q for q in lin(x) if q.length > 60]
SETS = {'A': ('The base stays, we take half', A), 'B': ('All the base', B), 'C': ('The base stays, rings around it', C)}
K.SETS, K.POST = SETS, post
for k in 'AB': K.LEG[k].insert(1, ('Opened dead end', INK, 'd'))
K.LEG['C'].insert(1, ('Opened dead end', INK, 'd'))
if __name__ == '__main__': K.main('Each one from a real place')
