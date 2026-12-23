"""Exercise 2.2 · Alternative A "The civic corridor" (owner, 22 Dec 2026): the board layout the owner sent, redrawn in the graphic
language of our planning-principles boards (cream ground, IBM Plex capitals, flat people, blue metro with white dots)
and on the real site: base, fence line, river, streets, buildings and L1 come from the present state, the blocks are our proposal.
Street widths are the owner's: A 20 m, B 12 m, C 12 m, metro corridor 24 m. All sections are drawn to scale across the street.

usage: python3 -W ignore tools/ex22_pages/civic_corridor.py <zones_alt1.json> <present_layers out dir> <out dir> <font dir>
       BASE_CUT=<cut-out picture of the air base> optional, not in the repo
render: node tools/ex22_pages/group_icons_render.js <out dir> civic_
Not part of the site or of the tests."""
import os, sys, math, random, base64, io, html
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import skeleton_45 as K
from shapely.geometry import LineString, Point, Polygon, box, MultiLineString
from shapely.ops import unary_union, substring
from shapely.affinity import translate, rotate, scale
from PIL import Image
from flat_people import *
PRES, OUT, FONTS = sys.argv[2:5]
W, H, BAND_Y = 3000, 2120, 1530
polys, lin, U, big = K.polys, K.lin, K.U, K.big
SHOPC, CIVC, OFFC, HOMEC, LAWNC, TREEC, TREEL, MET = '#BC4B40', OXBLOOD, '#86A6B6', '#DFAE92', '#A9B277', '#7E8B4A', '#C3BC83', BLUEDEEP
e = html.escape; GROUND = PAPER                                   # owner, 22 Dec: no pink ground
def T(x, y, s, z=16, fill=INK, anchor='start', w=700, ls=1.5, halo=None):
    return '<text x="%.1f" y="%.1f" font-size="%s" fill="%s" text-anchor="%s" font-weight="%s" letter-spacing="%s"%s>%s</text>' % (x, y, z, fill, anchor, w, ls, ' stroke="%s" stroke-width="%s" stroke-linejoin="round" paint-order="stroke"' % halo if halo else '', e(s))
poly = lambda p, f, ex='': '<path d="M%sZ" fill="%s" %s/>' % ('L'.join('%.1f,%.1f' % tuple(q) for q in p), f, ex)
rect = lambda x, y, w, h, f, ex='': '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" %s/>' % (x, y, w, h, f, ex)
line = lambda p, c, w, dash='', cap='round': '<path d="M%s" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="%s" stroke-linejoin="round"%s/>' % ('L'.join('%.1f,%.1f' % tuple(q) for q in p), c, w, cap, ' stroke-dasharray="%s"' % dash if dash else '')
PID = iter(range(10 ** 6))
def on_line(pts, s, col, z, dy=0, ls=3, off='50%', halo=None):
    i = 'c%d' % next(PID)
    return '<path id="%s" d="M%s" fill="none"/><text font-size="%s" font-weight="700" fill="%s" letter-spacing="%s" dy="%s"%s><textPath href="#%s" startOffset="%s" text-anchor="middle">%s</textPath></text>' % (i, 'L'.join('%.1f,%.1f' % tuple(q) for q in pts), z, col, ls, dy, ' stroke="%s" stroke-width="%s" stroke-linejoin="round" paint-order="stroke"' % halo if halo else '', i, off, e(s))


def vtree(x, y, h, k=0):
    """a tree in the manner of our pictures: brown trunk with branches, a clouded two-tone crown"""
    r = random.Random(k * 7 + 3); w = h * .33; o = []
    tr = '#6A4632'; o.append(line([(x, y), (x, y - h * .5)], tr, round(h * .03, 1)) + line([(x, y - h * .33), (x - w * .5, y - h * .56)], tr, round(h * .016, 1)) + line([(x, y - h * .39), (x + w * .5, y - h * .62)], tr, round(h * .016, 1)))
    c1, c2 = (('#9DA566', '#B9BB80'), ('#8E9A58', '#ABB071'), ('#ADAE74', '#C8C28C'))[k % 3]
    c = [(math.cos(a) * .235, -.69 + math.sin(a) * .185, r.uniform(.085, .115)) for a in np.linspace(0, 2 * math.pi, 12)[:-1] + r.random()]
    g = unary_union([Point(x + a * h, y + b * h).buffer(q * h, 10) for a, b, q in c] + [scale(Point(x, y - .69 * h).buffer(h * .2, 12), 1.2, .95)])
    c = [(.05 + math.cos(a) * .13, -.75 + math.sin(a) * .1, r.uniform(.06, .085)) for a in np.linspace(0, 2 * math.pi, 9)[:-1] + r.random()]
    hi = unary_union([Point(x + a * h, y + b * h).buffer(q * h, 10) for a, b, q in c] + [scale(Point(x + .05 * h, y - .75 * h).buffer(h * .12, 12), 1.2, .9)]).intersection(g)
    d = lambda g: ''.join('M' + 'L'.join('%.1f,%.1f' % c for c in q.exterior.coords) + 'Z' for q in polys(g))
    return ''.join(o) + '<path d="%s" fill="%s"/><path d="%s" fill="%s"/>' % (d(g), c1, d(hi), c2) + line([(x, y - h * .44), (x, y - h * .66)], tr, round(h * .012, 1)) + line([(x, y - h * .55), (x + w * .28, y - h * .7)], tr, round(h * .009, 1)) + line([(x, y - h * .52), (x - w * .28, y - h * .66)], tr, round(h * .009, 1))
def shrub(x, y, w, k=0):
    c = ('#8E9A58', '#A9B277', '#8D3B36')[k % 3]; return ''.join('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (x + a * w, y - b * w, q * w, c) for a, b, q in ((-.3, .1, .2), (0, .2, .27), (.3, .1, .2))) + rect(x - w * .48, y - w * .13, w * .96, w * .13, c)


# ================================================================ the plan
P = K.PA; WEST = K.WEST; st = K.strip; FA = K.FA
off = lambda d: K.S(*[tuple(np.add(P(u, 1), np.array([.62, .78]) * d)) for u in np.linspace(-.02, 1, 7)])
hill = st(0, 72); core = WEST.difference(K.FENCE.buffer(126, cap_style=2))
park = big(K.PARK0.union(WEST.intersection(K.RIV.buffer(135)).buffer(1)).difference(K.NB8).buffer(-9).buffer(9))
dl = lambda d: LineString([c for c in K.FENCE.buffer(d, cap_style=2).exterior.coords if c[0] < K.FENCE.centroid.x - d * .6][:2])      # a line d metres west of the fence
ystat = (4110330, 4109560, 4108830); LINKY = (4110330, 4109960, 4109560)
east_x = lambda y, d: K.FENCE.interpolate(K.FENCE.project(Point(443440, y))).x - d
MAIN = off(335); MAIN = MAIN.intersection(core).difference(K.strip(-20, 268)); MAIN = max(lin(MAIN), key=lambda q: q.length)
PRIM = [K.NE.parallel_offset(9, 'right').intersection(core), dl(267).intersection(core).difference(park.buffer(6)).difference(K.NE.buffer(16, cap_style=2))]
FSTR = K.NE.parallel_offset(112, 'right').intersection(core).difference(K.strip(-20, 268))
rows = [off(218).intersection(core)]
par = off(218); cross = []
for t in np.arange(60, par.length, 128):
    a, b = np.array(par.interpolate(t).coords[0]), np.array(par.interpolate(t + 5).coords[0]); u = (b - a) / 5; n = np.array([-u[1], u[0]])
    cross.append(LineString([a - n * 140, a + n * 112]))
low = big(Polygon(list(off(-900).coords) + list(off(335).coords)[::-1]).buffer(0))
c0 = P(.45, .3)
gr = lin(K.rotate(MultiLineString([LineString([(c0[0] + i * 178, c0[1] - 3000), (c0[0] + i * 178, c0[1] + 3000)]) for i in range(-9, 9)] + [LineString([(c0[0] - 3000, c0[1] + 22 + i * 148), (c0[0] + 3000, c0[1] + 22 + i * 148)]) for i in range(-12, 9)]), FA, origin=c0))
LOCAL_N = [g.intersection(core).difference(low).difference(st(-10, 440)) for g in gr]
front = core.intersection(K.NE.buffer(100, cap_style=2)).difference(K.NE.buffer(18, cap_style=2)).difference(st(-5, 120))
fcut = unary_union([rotate(LineString([(c0[0] + i * 178, c0[1] - 3000), (c0[0] + i * 178, c0[1] + 3000)]), FA, origin=c0) for i in range(-9, 9)]).buffer(8)
front = front.difference(fcut).difference(MAIN.buffer(11)).difference(dl(267).buffer(10))
inner = core.difference(K.NE.buffer(122, cap_style=2)).difference(park.buffer(8))
links = unary_union([LineString([(east_x(y, 118), y), (east_x(y, 480), y)]).buffer(17 if y != LINKY[1] else 9, cap_style=2) for y in LINKY])
offp = inner.intersection(st(134, 256)).difference(links.buffer(7)).difference(unary_union([LineString([(443000, y), (443500, y)]).buffer(8) for y in (4109300, 4109060, 4108830)]))
civ = inner.intersection(st(279, 432)).difference(low.buffer(12)).difference(links.buffer(7))
green_l = inner.intersection(st(441, 486)).difference(low.buffer(10)).union(links.intersection(inner))
resid = inner.difference(st(-10, 495)).union(inner.intersection(low).difference(st(-10, 278)))
ways = unary_union([MAIN.buffer(10), unary_union(rows).buffer(6), U([c.intersection(low) for c in cross]).buffer(6), U(LOCAL_N).buffer(7)])
cells = [q for q in polys(resid.difference(ways).difference(low.exterior.buffer(4)).difference(green_l.buffer(8)).buffer(-5).buffer(5)) if q.area > 2600]
sq_ = sorted([q for q in cells if not low.contains(q.centroid)], key=lambda q: min(q.centroid.distance(Point(P(.50, .42))), q.centroid.distance(Point(P(.27, .30)))))[:2]
homes = [q for q in cells if q not in sq_]
def ring_block(q, d=14):
    i = q.buffer(-d, join_style=2); return (q.difference(i), i) if i.area > 700 else (q, Polygon())
rb = [ring_block(q.buffer(-5, join_style=2)) for q in homes]
HB, HC = U([a for a, _ in rb]), U([b.buffer(-2) for _, b in rb if not b.is_empty])
civb = []
for i, q in enumerate(sorted(polys(civ), key=lambda q: -q.centroid.y)):
    b = q.buffer(-10, join_style=2)
    if b.area < 3000: continue
    x0, y0, x1, y1 = b.bounds; h = y1 - y0; w = x1 - x0
    cuts = [box(x0 - 5, y0 + h * .36, x0 + w * .46, y0 + h * .64), box(x0 + w * .36, y0 + h * .58, x1 + 5, y0 + h * .70)][i % 2:] if i < 3 else [box(x0 + w * .3, y0 + h * .3, x0 + w * .7, y0 + h * .7)]
    civb.append(b.difference(unary_union(cuts)))
civb = U(civb)
offb = []
for q in polys(offp):
    b = q.buffer(-8, join_style=2)
    if b.area < 600: continue
    x0, y0, x1, y1 = b.bounds; n = max(1, round((y1 - y0) / 88))
    offb += [b.intersection(box(x0 - 9, y0 + (y1 - y0) / n * i + 7, x1 + 9, y0 + (y1 - y0) / n * (i + 1) - 7)) for i in range(n)]
offb = U([z.difference(scale(z, .42, .5)) if z.area > 4500 else z for z in offb])
FRONT_NEW = K.S(K.GAB, (441180, 4110330), (441520, 4110385), tuple(np.add(K.N0, (-250, -28))), (443450, 4110815))
FENCE_M = K.S(K.J1, (443430, 4110760), (443372, 4110560), (443358, 4109600), (443345, 4108720), (443250, 4108150), (443040, 4107400))
EAST = K.S(K.ARM, (444300, 4110450), (444140, 4109400), (443960, 4108500), (443830, 4108010), (443350, 4107430))
NEWM = [FRONT_NEW, FENCE_M, EAST]

# ---------------------------------------------------------------- the map
MX0, MY1, MW = 440480, 4112290, 1400; k = MW / 4060.
pen = K.Pen(MX0, MY1, k); pt = pen.p
def raster():
    Image.MAX_IMAGE_PIXELS = None; ims = []; z = 2
    for n, col in ((0, '#DDD8D0'), (4, '#DAD5CD'), (5, '#C6BFB6')):
        im = Image.open(os.path.join(PRES, 'layer_%02d.png' % n)).convert('RGBA'); f = im.width / K.FW
        y0 = MY1 - BAND_Y / k; a = im.crop((int((MX0 - K.FX) * f), int((K.FY + K.FH - MY1) * f), int((MX0 + MW / k - K.FX) * f), int((K.FY + K.FH - y0) * f))).resize((MW * z, BAND_Y * z), Image.LANCZOS)
        al = a.split()[3].point(lambda v: min(255, int(v * (1 if n != 4 else 1.5)))); c = Image.new('RGBA', a.size, col); c.putalpha(al); ims.append(c)
    q = Image.new('RGBA', ims[0].size, GROUND)
    for c in ims: q.alpha_composite(c)
    from PIL import ImageDraw; dr = ImageDraw.Draw(q)
    for g in K.BAU:
        for p in polys(g): dr.polygon([((a - MX0) * k * z, (MY1 - b) * k * z) for a, b in p.exterior.coords], fill='#DDD8D0')
    b = io.BytesIO(); q.convert('RGB').save(b, 'JPEG', quality=92); return base64.b64encode(b.getvalue()).decode()
F = pen.fill
def shadow(g, d=7): return F(translate(g, d, -d), INK, .16)
def rail(ln, col=MET, new=False):
    p = [pt(c) for c in ln.coords]
    return line(p, GROUND, 15) + (line(p, col, 9) + line(p, PAPER, 3.4, '1 11') if not new else line(p, col, 9, '19 10', 'butt'))
def stop(c, r=11): x, y = pt(c); return '<circle cx="%.1f" cy="%.1f" r="%s" fill="%s" stroke="%s" stroke-width="6"/>' % (x, y, r, PAPER, MET)
def plan_trees(g, step, seed):
    rnd = random.Random(seed); x0, y0, x1, y1 = g.bounds; o = []; g = g.buffer(-8); from shapely.prepared import prep; pg = prep(g); y = y0
    while y < y1:
        x = x0 + rnd.random() * step
        while x < x1:
            q = (x + rnd.uniform(-.3, .3) * step, y + rnd.uniform(-.3, .3) * step)
            if pg.contains(Point(q)):
                a, b = pt(q); r = rnd.uniform(3.6, 5.8); o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/><path d="M%.1f,%.1f a%.1f,%.1f 0 0 1 %.1f,%.1f L%.1f,%.1f Z" fill="%s"/>' % (a, b, r, TREEC, a, b - r, r, r, r, r, a, b, '#97A15A'))
            x += step
        y += step
    return ''.join(o)
s = [rect(0, 0, W, H, GROUND), '<image href="data:image/jpeg;base64,%s" x="0" y="0" width="%d" height="%d"/>' % (raster(), MW, BAND_Y)]
s.append('<defs><linearGradient id="gt" x1="0" y1="0" x2="0" y2="1"><stop offset=".62" stop-color="%s"/><stop offset="1" stop-color="%s" stop-opacity="0"/></linearGradient><linearGradient id="gr" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="%s" stop-opacity="0"/><stop offset="1" stop-color="%s"/></linearGradient></defs>' % ((GROUND,) * 4))
s.append(pen.line(K.DIL, GROUND, 40) + pen.line(K.DIL, LIGHTBLUE, 24))
s.append(rect(0, 0, MW, 330, 'url(#gt)') + rect(MW - 130, 0, 132, BAND_Y, 'url(#gr)'))
s.append(F(K.KEEP, '#ECE8E0') + F(K.RWY.buffer(22, cap_style=2) if K.RWY.geom_type != 'Polygon' else K.RWY, '#D2CCC3') + F(K.BLD.intersection(K.KEEP), '#C4BCB2'))
s.append(F(WEST, '#FFFFFF') + F(park, LAWNC) + plan_trees(park.difference(K.RIV.buffer(20)), 38, 4))
s.append(pen.line(K.RIV, PAPER, 40) + pen.line(K.RIV, LIGHTBLUE, 27))
s.append(F(hill, '#97A15A') + plan_trees(hill, 34, 9) + F(green_l, LAWNC) + F(U(sq_).buffer(-5), LAWNC) + plan_trees(unary_union([green_l, U(sq_)]), 28, 5))
s.append(F(U(homes), '#F5E4D8') + F(HC, '#C5CA98') + shadow(HB) + F(HB, HOMEC))
s.append(F(civ, '#E3C6BE') + shadow(civb, 9) + F(civb, CIVC) + F(offp, '#DCE5E9') + shadow(offb, 9) + F(offb, OFFC) + shadow(front, 7) + F(front, SHOPC))
s.append(''.join(line([pt(c) for c in g.coords], '#E3A58E', w) for q, w in ((MAIN, 5.5), (PRIM[1], 5.5), (FSTR, 4)) for g in lin(q)))
for c in cross[2::4]:                                                         # foot bridges over the river
    a, b = np.array(c.coords[0]), np.array(c.coords[1]); u = (a - b) / np.linalg.norm(a - b); q = K.RIV.intersection(LineString([b, a + u * 260]))
    if not q.is_empty: q = np.array(q.centroid.coords[0]); s.append(line([pt(q - u * 95), pt(q + u * 95)], PAPER, 6))
fp = [pt(c) for c in K.FENCE.intersection(K.BASE).coords]; s.append(line(fp, INK, 2.4) + line(fp, INK, 7, '0.1 17'))
s.append(line([pt(c) for c in lin(LineString(K.KEEP.exterior.coords).difference(K.FENCE.buffer(8)))[0].coords], INK3, 2, '9 7', 'butt'))
s += [rail(K.L1)] + [rail(m, new=True) for m in NEWM]
yy = lambda y: min(FENCE_M.coords, key=lambda c: abs(c[1] - y))
s += [stop((q.x, q.y)) for q in K.STOPS] + [stop(K.ARM)] + [stop(yy(y), 13) for y in ystat] + [stop(FRONT_NEW.interpolate(f, normalized=True).coords[0]) for f in (.36, .66)] + [stop(EAST.interpolate(f, normalized=True).coords[0]) for f in (.27, .55)]
for u in (.25, .5, .75):                                                       # Churriana's streets carry on
    a, b = pt(np.add(P(u, 0), (-22, 330))), pt(np.add(P(u, 0), (-4, 62))); s.append(line([a, b], RED, 7, '20 11', 'butt') + poly([(b[0] - 14, b[1] - 6), (b[0] + 15, b[1] - 8), (b[0] + 3, b[1] + 18)], RED))
pk = [pt(c) for c in K.S(*[off(-160).interpolate(t, normalized=True).coords[0] for t in (.2, .4, .6, .8)]).coords]; s.append(on_line(pk, 'RIVER PARK', OLIVE, 21, 26, 5, '46%', (GROUND, 6)))
ff = [pt(np.add(K.NW, (300, 160))), pt(np.add(K.N0, (-500, 160)))]
b_ = pt((443770, 4109350)); s.append('<g transform="translate(%.1f %.1f) rotate(-90)">%s</g>' % (b_[0] + 4, b_[1], T(0, 0, 'AIR BASE STAYS', 19, OXBLOOD, 'middle', 700, 4)))
for n, c in (('CHURRIANA', (442500, 4111560)), ('ARMILLA', (444180, 4111330)), ('LAS GABIAS', (440890, 4109990))): s.append(T(*pt(c), n, 19, OXBLOOD, 'middle', 700, 3, (GROUND, 7)))
s.append(T(60, 84, 'ALTERNATIVE A', 27, OXBLOOD, 'start', 700, 6) + T(56, 176, 'THE CIVIC CORRIDOR', 92, OXBLOOD, 'start', 700, -1.5))
sb = lambda m: 60 + m * k; y = 1462; s.append(''.join(rect(sb(a), y, (b - a) * k, 9, c, 'stroke="%s" stroke-width="1.6"' % INK) for a, b, c in ((0, 250, INK), (250, 500, PAPER), (500, 1000, INK))) + ''.join(T(sb(m), y - 12, t, 18, INK, 'middle', 600, 0) for m, t in ((0, '0'), (250, '250'), (500, '500'), (1000, '1,000 m'))))
s.append('<g transform="translate(%.0f %d)"><circle r="21" fill="none" stroke="%s" stroke-width="2.4"/><path d="M0,-32 L8,6 L0,1 L-8,6 Z" fill="%s"/></g>' % (sb(1000) + 90, y - 4, INK, INK) + T(sb(1000) + 90, y - 42, 'N', 17, INK, 'middle', 700, 0))

# ---------------------------------------------------------------- the layers
LX = 1418; s.append(T(LX, 84, 'LAYERS', 27, OXBLOOD, 'start', 700, 6))
class Obl:                                                                   # the same plan, lying down
    def __init__(o, x, y): o.x, o.y, o.k = x, y, .166
    def p(o, c): u, v = c[0] - 441480, 4110830 - c[1]; return o.x + u * .150 + (2200 - v) * .034, o.y + v * .083 + u * .010
    d, fill, line = K.Pen.d, K.Pen.fill, K.Pen.line
prim_g, sec_g, loc_g = U([PRIM[0], PRIM[1]]), U([MAIN, FSTR]), U([g for g in LOCAL_N + rows + [c.intersection(low).intersection(inner) for c in cross] if not g.is_empty])
LAY = [('GREEN', 'river park, hill, squares', LAWNC, lambda o: o.fill(unary_union([park.intersection(WEST.buffer(130)), hill, green_l, U(sq_), HC]), '#8D9A55')), ('HOMES', 'quiet side, courtyards', HOMEC, lambda o: o.fill(HB, '#D9A285')),
       ('SHOPPING FRONT', 'ground floor', SHOPC, lambda o: o.fill(front, SHOPC)), ('OFFICES', 'by the metro', OFFC, lambda o: o.fill(offb, '#6C90A3')), ('PUBLIC', 'city hall, culture, school', CIVC, lambda o: o.fill(civb, CIVC)),
       ('STREETS AND METRO', '', None, lambda o: o.line(loc_g, KHAKI, 9) + o.line(sec_g, '#D27F63', 20) + o.line(prim_g, RED, 30) + o.line(U([m.intersection(WEST.buffer(90)) for m in NEWM[:2]]), MET, 26, '70 34'))]
for i, (n, sub, c, f) in enumerate(LAY):
    y = 118 + i * 218; o = Obl(LX - 6, y)
    s.append(o.fill(translate(WEST, 16, -40), INK, .13) + o.fill(WEST, '#FFFFFF') + f(o) + o.fill(WEST, 'none', 1, OXBLOOD, 9))
    if i: s.append(line([(LX + 380, y - 18), (LX + 640, y - 18)], '#CFC8BE', 1.6, '2 7'))
    x = LX + 392
    if c: s.append(rect(x, y + 52, 30, 30, c) + T(x + 44, y + 75, n, 20, INK, 'start', 700, 1.4) + T(x + 44, y + 100, sub, 17, INK3, 'start', 500, 0))
    else:
        s.append(T(x, y + 30, 'STREETS', 20, INK, 'start', 700, 1.4))
        for j, (t, cc, w, dash) in enumerate((('Main street', RED, 7, ''), ('Second street', '#D27F63', 5, ''), ('Local street', KHAKI, 3, ''), ('Metro today', MET, 9, 'dots'), ('New metro', MET, 8, '15 8'))):
            yy_ = y + 60 + j * 31; s.append(line([(x, yy_), (x + 50, yy_)], cc, w, dash if dash != 'dots' else '', 'butt') + (line([(x + 3, yy_), (x + 50, yy_)], PAPER, 3, '1 10') if dash == 'dots' else '') + T(x + 66, yy_ + 6, t, 17, INK, 'start', 500, 0))
        yy_ = y + 60 + 5 * 31; s.append('<circle cx="%d" cy="%d" r="9" fill="%s" stroke="%s" stroke-width="5"/>' % (x + 25, yy_, PAPER, MET) + T(x + 66, yy_ + 6, 'Station', 17, INK, 'start', 500, 0))

# ---------------------------------------------------------------- the cream side: street view and sections
RX = 2130; s.append(rect(RX - 40, 0, W - RX + 40, H, PAPER) + rect(0, BAND_Y, W, H - BAND_Y, PAPER))
s.append(T(RX, 84, 'THE SHOPPING STREET', 27, OXBLOOD, 'start', 700, 6))
kk = 9.8; ox, oy = 2130 + 30 * .866 * kk + 16, 242
I = lambda x, y, z=0: (ox + (x - y) * .866 * kk, oy + (x + y) * .5 * kk - z * kk)
q4 = lambda a, b, c, d, f, ex='': poly([I(*a), I(*b), I(*c), I(*d)], f, ex)
LEN = 62; o = []
flat = lambda y0, y1, f, x0=0, x1=LEN, z=0: q4((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), f)
o.append(q4((0, 30, 0), (LEN, 30, 0), (LEN, 30, -1.6), (0, 30, -1.6), '#C9AFA5') + q4((LEN, 0, 0), (LEN, 30, 0), (LEN, 30, -1.6), (LEN, 0, -1.6), '#B2958A'))
o.append(flat(0, 30, '#EFD9CF') + flat(14, 16.5, '#C9CC9E') + flat(23.5, 26, '#C9CC9E') + flat(16.5, 23.5, '#A79C97') + ''.join(flat(19.93, 20.07, PAPER, a, a + 2.2) for a in np.arange(1, LEN, 4.4)))
for a, b in ((8, 12), (30, 34), (52, 56)): o.append(flat(14, 16.5, '#EFD9CF', a, b) + flat(23.5, 26, '#EFD9CF', a, b))
o.append(''.join(flat(16.5 + i * 1.02, 17.1 + i * 1.02, PAPER, 52.3, 55.7) for i in range(7)) + flat(27, 28.8, '#B4524A') + ''.join(flat(27.85, 27.95, PAPER, a, a + 1.5) for a in np.arange(1, LEN, 4)))
bs = [(0, 13, 13), (13, 25, 10), (25, 38, 16), (38, 49, 13), (49, 62, 10)]
for x0, x1, h in bs:
    wall, side = PAPER, '#DDD3CC'
    o.append(q4((x0, 0, h), (x1, 0, h), (x1, 10, h), (x0, 10, h), '#FBFAF7', 'stroke="%s" stroke-width="2.4" stroke-linejoin="round"' % RED))
    o.append(q4((x1, 0, 0), (x1, 10, 0), (x1, 10, h), (x1, 0, h), side) + q4((x0, 10, 0), (x1, 10, 0), (x1, 10, h), (x0, 10, h), '#F1EAE4'))
    o.append(q4((x0, 10, h - .7), (x1, 10, h - .7), (x1, 10, h), (x0, 10, h), RED) + q4((x1, 0, h - .7), (x1, 10, h - .7), (x1, 10, h), (x1, 0, h), '#7E2322'))
    o.append(q4((x0 + .5, 10, .2), (x1 - .5, 10, .2), (x1 - .5, 10, 3), (x0 + .5, 10, 3), '#7D949F') + ''.join(q4((a, 10, .2), (a + .25, 10, .2), (a + .25, 10, 3), (a, 10, 3), INK3) for a in np.arange(x0 + 2.5, x1 - 1, 2.6)))
    n = int((x1 - x0) / 2.9); m = (x1 - x0) / n
    for z in np.arange(4.4, h - 1.8, 3):
        for i in range(n):
            a = x0 + m * i + m * .28; o.append(q4((a, 10, z), (a + m * .44, 10, z), (a + m * .44, 10, z + 1.75), (a, 10, z + 1.75), '#8FA3AC'))
            if (i + int(z)) % 3 == 0: o.append(q4((a - .3, 10.7, z - .2), (a + m * .44 + .3, 10.7, z - .2), (a + m * .44 + .3, 10.7, z + .7), (a - .3, 10.7, z + .7), 'none', 'stroke="%s" stroke-width="1.3"' % INK3))
        for b in (2, 5.4): o.append(q4((x1, b, z), (x1, b + 1.7, z), (x1, b + 1.7, z + 1.75), (x1, b, z + 1.75), '#8395A0'))
    na = int((x1 - x0 - .6) / 1.0)
    for i in range(na):
        a = x0 + .3 + i * (x1 - x0 - .6) / na; b = a + (x1 - x0 - .6) / na; o.append(q4((a, 10, 3.6), (b, 10, 3.6), (b, 12.2, 2.7), (a, 12.2, 2.7), RED if i % 2 == 0 else PAPER) + q4((a, 12.2, 2.7), (b, 12.2, 2.7), (b, 12.2, 2.35), (a, 12.2, 2.35), '#7E2322' if i % 2 == 0 else '#E5DDD5'))
def ibox(x0, x1, y0, y1, z0, z1, top, fr, sd): return q4((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), top) + q4((x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1), fr) + q4((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1), sd)
def bus(x, y): return ibox(x, x + 11.5, y, y + 2.5, .4, 3.1, '#FFFFFF', '#F6F5F0', '#E2DAD3') + ibox(x, x + 11.5, y, y + 2.5, .4, 1, '#0000', RED, '#7E2322').replace('fill="#0000"', 'fill="none"') + q4((x + .5, y + 2.5, 1.5), (x + 11, y + 2.5, 1.5), (x + 11, y + 2.5, 2.7), (x + .5, y + 2.5, 2.7), '#5D7482') + q4((x + 11.5, y + .25, 1.3), (x + 11.5, y + 2.25, 1.3), (x + 11.5, y + 2.25, 2.8), (x + 11.5, y + .25, 2.8), '#4A5F6B') + ''.join('<circle cx="%.1f" cy="%.1f" r="4.4" fill="%s"/>' % (*I(x + a, y + 2.5, .45), INK) for a in (2, 9.3))
def car(x, y, c, d): return ibox(x, x + 4.2, y, y + 1.8, .35, .95, c, c, d) + ibox(x + .9, x + 3.3, y + .15, y + 1.65, .95, 1.5, c, '#5D7482', '#4A5F6B') + ''.join('<circle cx="%.1f" cy="%.1f" r="3.2" fill="%s"/>' % (*I(x + a, y + 1.8, .35), INK) for a in (.9, 3.3))
ps = kk * 1.95 / 100; items = []; add = lambda x, y, sv: items.append((x + y, sv)); tops = [RED, BLUEDEEP, CHART, PAPER, OXBLOOD, KHAKI]
at = lambda fn, x, y, sc=ps, **kw: fn(*I(x, y), sc, **kw)
for i, x in enumerate((4, 16, 25, 39, 47.5, 59)): add(x, 15.2, vtree(*I(x, 15.2), 7.6 * kk, i)); add(x + 1.7, 15.2, shrub(*I(x + 2.4, 15.3), 17, i))
for i, x in enumerate((5, 20, 27, 41, 48)): add(x, 24.8, vtree(*I(x, 24.8), 7 * kk, i + 1)); add(x + 2, 24.8, shrub(*I(x + 2.4, 24.9), 17, i + 2))
for i, x in enumerate((3, 9.5, 17.5, 23, 31, 36, 44, 51, 57)): add(x, 12.9, at(person, x, 12.9, top=tops[i % 6], skin=i, hair=i, hs=('long', 'short', 'bun')[i % 3], flip=i % 2 == 1))
for i, x in enumerate((13.5, 28, 45.5)):
    a, b = I(x, 13.2); add(x, 13.3, line([(a, b), (a, b - 21)], INK3, 1.6) + poly([(a - 14, b - 19), (a, b - 28), (a + 14, b - 19)], (RED, PAPER, RED)[i]) + line([(a - 6, b - 7), (a + 6, b - 7)], BURG, 2.4) + at(person, x - .8, 13.2 - .4, ps * .95, pose='sit', top=tops[i + 1], skin=i + 2) + at(person, x + 1, 13.6, ps * .95, pose='sit', top=tops[i + 3], skin=i, flip=True))
for i, x in enumerate((9.5, 23.5, 36, 58)): add(x, 26.6, at(person, x, 26.7, top=tops[(i + 2) % 6], skin=i + 1, hair=i + 2, hs=('short', 'long')[i % 2]))
add(32, 28.2, at(cyclist, 32, 28.2, ps * .95)); add(14, 28.2, at(cyclist, 14, 28.2, ps * .95, top=RED, frame=INK)); add(53.6, 18.4, at(person, 53.8, 18.6, top=RED, hs='long', dress=True))
add(14, 18, bus(13, 17)); add(37, 17.4, car(37, 17.3, '#D9D3CC', '#BDB5AD')); add(27, 21.6, car(26, 21, RED, '#7E2322')); add(44, 21.6, car(43, 21, '#A9C0CB', '#86A0AD'))
s += o + [v for _, v in sorted(items, key=lambda q: q[0])]


# sections, all at one scale
def bus_f(x, y, m): w, h = 2.5 * m, 3.1 * m; return rect(x - w / 2, y - h, w, h - .3 * m, '#FFFFFF', 'rx="%.1f" stroke="%s" stroke-width="1.6"' % (m * .25, INK3)) + rect(x - w * .42, y - h * .84, w * .84, h * .4, '#4A5F6B', 'rx="4"') + rect(x - w / 2, y - h * .33, w, h * .13, RED) + rect(x - w * .3, y - h * .95, w * .6, h * .07, INK) + ''.join(rect(x + a * w - m * .14, y - .42 * m, m * .28, m * .42, INK, 'rx="2"') for a in (-.36, .36)) + ''.join('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (x + a * w, y - h * .16, m * .1, CHART) for a in (-.36, .36))
def car_f(x, y, m, c=RED):
    w = 1.8 * m; return ''.join(rect(x + a * w - m * .12, y - .5 * m, m * .24, m * .5, INK, 'rx="2"') for a in (-.38, .38)) + poly([(x - w * .36, y - .85 * m), (x - w * .28, y - 1.45 * m), (x + w * .28, y - 1.45 * m), (x + w * .36, y - .85 * m)], c) + poly([(x - w * .3, y - .88 * m), (x - w * .23, y - 1.36 * m), (x + w * .23, y - 1.36 * m), (x + w * .3, y - .88 * m)], '#4A5F6B') + rect(x - w / 2, y - .92 * m, w, .62 * m, c, 'rx="%.1f"' % (m * .14)) + ''.join('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (x + a * w, y - .65 * m, m * .1, PAPER) for a in (-.36, .36))
def house(x, y, w, fl, roof, n, z_, seed=0, face='#EFE3DC', shops=False):
    """a building seen from the street, n px a metre, people of size z_ in some of the windows"""
    h_ = (fl * 3 + .9) * n; o = [rect(x, y - h_, w * n, h_, face), rect(x - 4, y - h_ - 3, w * n + 8, 8, roof)]
    for f_ in range(fl):
        y0 = y - (f_ * 3 + .3) * n; o.append(rect(x, y0 - 2.95 * n, w * n, 3.2, OXBLOOD) if f_ < fl - 1 else '')
        if shops and f_ == 0:
            o.append(rect(x + .5 * n, y0 - 2.3 * n, (w - 1) * n, 2.3 * n, '#7D949F') + ''.join(rect(x + (.2 + i * .9) * n, y0 - 2.75 * n, .9 * n, .62 * n, RED if i % 2 == 0 else PAPER) for i in range(int((w - .4) / .9)))); continue
        c_ = max(3, round(w / 4)); 
        for j in range(c_):
            wx = x + (1.3 + j * (w - 4) / (c_ - 1)) * n; o.append(rect(wx, y0 - 2.35 * n, 1.4 * n, 1.6 * n, LIGHTBLUE) if (j + f_ + seed) % 4 else person(wx + .7 * n, y0, z_, j % 2 == 0, 'stand', top=(RED, BLUEDEEP, CHART)[(j + f_) % 3], skin=(j + 2 * f_ + seed) % 5, hs=('long', 'short', 'bun')[(j + f_) % 3]))
    return ''.join(o)
def tram_g(x, y, m, RED=RED):
    """the metro seen from the front, rails at y"""
    w, h = 2.5 * m, 3.3 * m; return line([(x, y - h), (x - .5 * m, y - h - .6 * m), (x, y - h - 1.1 * m), (x + .5 * m, y - h - .6 * m), (x, y - h)], INK3, 2) + rect(x - w / 2, y - h, w, h - .2 * m, PAPER, 'rx="%.1f" stroke="%s" stroke-width="1.6"' % (m * .45, INK3)) + rect(x - w / 2, y - h, w, .55 * m, RED, 'rx="%.1f"' % (m * .25)) + rect(x - w * .4, y - h + .75 * m, w * .8, 1.15 * m, BLUEDEEP, 'rx="3"') + rect(x - w / 2, y - 1.15 * m, w, .5 * m, RED) + rect(x - w * .4, y - .2 * m, w * .8, .2 * m, INK)
def lamp(x, y, m, d=1): return line([(x, y), (x, y - 4.6 * m), (x + d * 1.1 * m, y - 4.6 * m)], RED, 4) + rect(min(x + d * .45 * m, x + d * 1.15 * m), y - 4.6 * m, .7 * m, 5, INK)
def cut(x, y, w, h, m, right=False, floors=True):
    """a building cut by the section: shop below, homes above, an awning over the pavement"""
    o = [rect(x, y - h, w, h, '#EFE3DC'), rect(x, y - h, w, 7, RED)]; f = x if right else x + w; d = -1 if right else 1
    o += [rect(x, y - z * m - 3, w, 6, OXBLOOD) for z in (3.4, 6.4) if z * m < h - 8] + [rect(f - (0 if right else 7), y - h, 7, h, OXBLOOD), rect(f - (0 if right else 7), y - 2.7 * m, 7, 2.5 * m, LIGHTBLUE)]
    o += [rect(f - (0 if right else 7), y - z * m, 7, 1.5 * m, LIGHTBLUE) for z in (5.7, 8.7) if (z + .3) * m < h]
    if floors: o.append(poly([(f, y - 3.3 * m), (f + d * 1.5 * m, y - 2.65 * m), (f + d * 1.5 * m, y - 2.4 * m), (f, y - 3.0 * m)], RED))
    return ''.join(o)
SWC = {'walk': '#EBC8BB', 'green': '#CDD2A2', 'road': '#D8D2CC', 'bike': '#D59A8E', 'rail': '#C9D8DF'}
def strip_(x, y, m, parts, z, lab=False):
    o = []; tot = sum(p[0] for p in parts); a = x
    for w, kind, *t in parts:
        o.append(rect(a, y, w * m, 34 if not lab else 74, SWC[kind], 'stroke="%s" stroke-width="2"' % PAPER) + T(a + w * m / 2, y + 24 if not lab else y + 30, '%.1f' % w, z, INK, 'middle', 700, 0) + (T(a + w * m / 2, y + 57, t[0], 18, INK, 'middle', 500, 0) if lab else '')); a += w * m
    return ''.join(o)
def dim(x0, x1, y, t, z=18): return line([(x0, y), (x1, y)], RED, 2) + ''.join(line([(a, y - 7), (a, y + 7)], RED, 2) for a in (x0, x1)) + rect((x0 + x1) / 2 - 42, y - 12, 84, 24, PAPER) + T((x0 + x1) / 2, y + 6, t, z, RED, 'middle', 700, 0)
M = 26; pp = M * 1.72 / 100; GA = 1052; s.append(T(RX, 762, 'STREET SECTIONS', 27, OXBLOOD, 'start', 700, 6))
bw = (830 - 20 * M) / 2; xa = RX + bw
s.append(cut(RX, GA, bw, 9.6 * M, M) + cut(xa + 20 * M, GA, bw, 9.6 * M, M, True))
g = lambda m: xa + m * M
s.append(vtree(g(5.2), GA, 7.4 * M, 0) + vtree(g(14.8), GA, 7.4 * M, 1) + shrub(g(4.7), GA, 26, 0) + shrub(g(15.3), GA, 26, 1) + lamp(g(6.3), GA, M) + lamp(g(13.7), GA, M, -1))
s.append(bus_f(g(8.25), GA, M) + car_f(g(11.75), GA, M) + person(g(.9), GA, pp, top=RED, hs='long', dress=True) + person(g(1.9), GA, pp, top=BLUEDEEP, bag=RED, skin=2, flip=True) + person(g(3.1), GA, pp, top=CHART, skin=1, hair=1) + person(g(17.2), GA, pp, top=KHAKI, bottom=BURG, skin=4, hs='bun') + stroller(g(18.3), GA, pp, True, top=RED, skin=3))
s.append(line([(RX, GA), (RX + 830, GA)], INK, 3, cap='butt') + strip_(xa, GA + 6, M, [(4, 'walk'), (2.5, 'green'), (3.5, 'road'), (3.5, 'road'), (2.5, 'green'), (4, 'walk')], 19) + dim(xa, xa + 20 * M, GA + 62, '20.0 m'))
s.append(T(RX + 415, GA + 102, 'A  MAIN STREET, SHOPS', 20, INK, 'middle', 700, 1.6))
GB = 1400; bw = (398 - 12 * M) / 2
for j, (nm, x) in enumerate((('B  HOMES STREET', RX), ('C  WALKING STREET', RX + 432))):
    xa = x + bw; g = lambda m: xa + m * M
    s.append(cut(x, GB, bw, 8 * M, M, False, j == 1) + cut(xa + 12 * M, GB, bw, 8 * M, M, True, j == 1))
    if j == 0: s.append(vtree(g(2.1), GB, 6 * M, 2) + vtree(g(9.9), GB, 6 * M, 0) + car_f(g(4.5), GB, M, BLUEDEEP) + car_f(g(7.5), GB, M, CHART) + person(g(.8), GB, pp, top=BLUEDEEP, skin=1) + person(g(11.2), GB, pp, top=RED, hs='long', skin=3, flip=True) + dog(g(10.5), GB, pp * 1.1, True))
    else: s.append(vtree(g(2.7), GB, 6 * M, 1) + vtree(g(9.3), GB, 6 * M, 2) + cyclist(g(5.1), GB, pp) + child(g(7.2), GB, pp, top=RED, skin=2) + person(g(7.9), GB, pp, top=CHART, hs='long', dress=True, skin=2) + person(g(.9), GB, pp, top=OXBLOOD, cup=True) + person(g(11), GB, pp, top=BLUEDEEP, skin=4, flip=True))
    s.append(line([(x, GB), (x + 398, GB)], INK, 3, cap='butt') + strip_(xa, GB + 6, M, [(3, 'walk'), (3, 'road'), (3, 'road'), (3, 'walk')] if j == 0 else [(3, 'walk'), (6, 'green'), (3, 'walk')], 19) + dim(xa, xa + 12 * M, GB + 62, '12.0 m') + T(x + 199, GB + 102, nm, 20, INK, 'middle', 700, 1.6))

# ---------------------------------------------------------------- the metro corridor
G, m = 1972, 50; pp = m * 1.72 / 100; s.append(line([(60, BAND_Y + 8), (RX - 70, BAND_Y + 8)], RED, 3) + T(60, BAND_Y + 62, 'THE METRO CORRIDOR', 27, OXBLOOD, 'start', 700, 6) + T(520, BAND_Y + 62, 'between the offices and the hill', 22, INK3, 'start', 500, .2))
xa = 760; g = lambda a: xa + a * m
def office(x0, x1, y, h):
    o = [rect(x0, y - h, x1 - x0, h, '#DCE5E9'), rect(x0, y - h, x1 - x0, 11, BLUEDEEP)]
    for z in range(2):
        yb = y - 16 - z * h / 2 * .95; o += [rect(a, yb - h / 2 * .72, 58, h / 2 * .72, '#8FACBA' if (i + z) % 3 else '#B7CBD5') + rect(a + 27, yb - h / 2 * .72, 4, h / 2 * .72, PAPER) for i, a in enumerate(np.arange(x0 + 22, x1 - 60, 78))]
    return ''.join(o)
s.append(office(60, 560, G, 6.7 * m) + vtree(640, G, 6.4 * m, 1) + shrub(700, G, 60, 0) + shrub(590, G, 54, 2))
hp = [(1990, G), (2060, G - 60), (2150, G - 165), (2260, G - 215), (2370, G - 180), (2470, G - 70), (2540, G)]
hc = K.S(*hp); s.append(poly(list(hc.coords), '#A4A765') + poly([(2230, G), (2300, G - 70), (2400, G - 95), (2480, G - 50), (2530, G)], '#8E9650') + ''.join(vtree(x, y_, h, i) for i, (x, y_, h) in enumerate(((2140, G - 145, 150), (2225, G - 200, 190), (2320, G - 196, 160), (2405, G - 138, 130)))))
for i in range(5): x = 2560 + i * 30; s.append(line([(x, G), (x, G - 118), (x - 14, G - 134)], RED, 4))
s.append(rect(2560, G - 112, 120, 106, 'none') + ''.join(line([(2560 + a, G - 110), (2560 + min(a + 106, 120), G - 110 + min(106, 120 - a))], '#B8ACA5', 1.1) + line([(2560 + a, G - 4), (2560 + min(a + 106, 120), G - 4 - min(106, 120 - a))], '#B8ACA5', 1.1) for a in range(0, 120, 10)))
if os.environ.get('BASE_CUT'):
    im = Image.open(os.environ['BASE_CUT']); b = io.BytesIO(); im.save(b, 'PNG'); w = 268; h = w * im.height / im.width; s.append('<image href="data:image/png;base64,%s" x="%d" y="%.1f" width="%d" height="%.1f"/>' % (base64.b64encode(b.getvalue()).decode(), 2700, G - h + 2, w, h))
s.append(vtree(g(1.5), G, 6.2 * m, 0) + vtree(g(4.35) + 58, G, 6.8 * m, 2) + vtree(g(19.1) - 34, G, 6.8 * m, 1) + vtree(g(22.7), G, 6.2 * m, 2) + shrub(g(5.9), G, 50, 0) + shrub(g(18.1), G, 50, 1))
for d, x0 in ((1, 6.35), (-1, 17.65)):                                          # platforms and shelters on the 3 m beside the track
    X = lambda a: g(x0) + d * a * m
    s.append(rect(min(X(0), X(2.1)), G - .3 * m, 2.1 * m, .3 * m, '#D9C4BA') + rect(min(X(2.0), X(2.1)), G - .3 * m, .1 * m, .3 * m, RED) + rect(min(X(.25), X(.36)), G - 3.1 * m, .11 * m, 2.8 * m, RED) + rect(min(X(.36), X(1.1)), G - 2.5 * m, .74 * m, 1.9 * m, '#DCE5E9', 'opacity=".8"') + poly([(X(-.15), G - 3.15 * m), (X(2.0), G - 3.6 * m), (X(2.0), G - 3.42 * m), (X(-.15), G - 2.95 * m)], RED))
    s.append(person(X(1.35), G - .3 * m, pp * .97, d < 0, 'stand', top=(RED, BLUEDEEP)[d < 0], hs=('long', 'short')[d < 0], dress=d > 0, skin=1 + (d < 0) * 3) + person(X(.75), G - .3 * m, pp * .97, d < 0, 'stand', top=CHART, skin=2, phone=True))
def tram_f(x):
    w, h = 2.4 * m, 3.4 * m; y = G - .15 * m
    return ('<path d="M%.1f,%.1f V%.1f Q%.1f,%.1f %.1f,%.1f H%.1f Q%.1f,%.1f %.1f,%.1f V%.1f Z" fill="#FFFFFF" stroke="%s" stroke-width="2"/>' % (x - w / 2, y - 6, y - h * .72, x - w / 2, y - h, x - w * .3, y - h, x + w * .3, x + w / 2, y - h, x + w / 2, y - h * .72, y - 6, INK3) +
            '<path d="M%.1f,%.1f Q%.1f,%.1f %.1f,%.1f H%.1f Q%.1f,%.1f %.1f,%.1f Z" fill="%s"/>' % (x - w / 2, y - h * .76, x - w / 2 + 2, y - h, x - w * .3, y - h, x + w * .3, x + w / 2 - 2, y - h, x + w / 2, y - h * .76, RED) + rect(x - w * .41, y - h * .79, w * .82, h * .43, '#3E4B53', 'rx="12"') + poly([(x - w * .2, y - h * .77), (x - w * .02, y - h * .77), (x - w * .22, y - h * .4), (x - w * .38, y - h * .4)], '#6D7F89', 'opacity=".6"') + rect(x - w / 2, y - h * .25, w, h * .13, RED) +
            ''.join('<circle cx="%.1f" cy="%.1f" r="6" fill="%s"/>' % (x + a * w, y - h * .185, PAPER) for a in (-.36, .36)) + rect(x - w * .42, y - 9, w * .84, 9, INK) + line([(x - 26, y - h - 38), (x + 26, y - h - 38)], INK, 4) + line([(x - 18, y - h), (x - 24, y - h - 20), (x, y - h - 38), (x + 24, y - h - 20), (x + 18, y - h)], INK3, 3))
s.append(tram_f(g(10.35)) + tram_f(g(13.65)) + line([(g(8.55), G - 4.55 * m), (g(15.45), G - 4.55 * m)], INK3, 1.6))
s.append(''.join(rect(g(a) - 5, G - 8, 10, 8, INK) for a in (9.6, 11.1, 12.9, 14.4)))
s.append(person(g(.7), G, pp, top=RED, hs='long', skin=0) + person(g(2.3), G, pp, top=BLUEDEEP, bag=RED, skin=2, hair=1) + cyclist(g(4.2), G, pp, backpack=BLUEDEEP) + cyclist(g(19.8), G, pp, True, frame=INK, top=RED, skin=3) + person(g(21.9), G, pp, True, top=CHART, skin=4, hs='bun') + stroller(g(23.95), G, pp, True, top=OXBLOOD, skin=1))
s.append(line([(60, G), (W - 40, G)], INK, 3.4, cap='butt') + strip_(xa, G + 6, m, [(3, 'walk', 'Walking'), (2.5, 'bike', 'Bikes'), (3, 'green', 'Platform, green'), (7, 'rail', 'Metro, two tracks'), (3, 'green', 'Platform, green'), (2.5, 'bike', 'Bikes'), (3, 'walk', 'Walking')], 25, True) + dim(xa, xa + 24 * m, G + 104, '24.0 m', 20))
for x, t, c in ((310, 'OFFICES', BLUEDEEP), (2265, 'GREEN HILL', OLIVE), (2620, 'FENCE', INK), (2834, 'AIR BASE', RED)): s.append(rect(x - 20, G + 18, 40, 5, c) + T(x, G + 54, t, 21, INK, 'middle', 700, 2))

CSS = ''.join("@font-face{font-family:Plex;src:url('file://%s') format('truetype');font-weight:%d}" % (os.path.abspath(os.path.join(FONTS, f)), w) for f, w in (('IBMPlexSans-Regular.ttf', 400), ('IBMPlexSans-Medium.ttf', 500), ('IBMPlexSans-SemiBold.ttf', 600), ('IBMPlexSans-SemiBold.ttf', 700)))
SVG = ''.join(s); open(os.path.join(OUT, 'civic_corridor.svg'), 'w').write('<svg width="%d" height="%d" viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" style="font-family:\'IBM Plex Sans\',sans-serif">%s</svg>' % (W, H, W, H, SVG.replace('<image href', '<image xlink:href').replace('<textPath href', '<textPath xlink:href')))
open(os.path.join(OUT, 'civic_board.html'), 'w').write('<!doctype html><html><head><meta charset="utf-8"><style>%s*{margin:0;padding:0}body{width:%dpx;height:%dpx;overflow:hidden}@page{size:%dpx %dpx;margin:0}</style></head><body><svg width="%d" height="%d" viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg" style="font-family:Plex,sans-serif;display:block">%s</svg></body></html>' % (CSS, W, H, W, H, W, H, W, H, ''.join(s)))
print('civic_board.html', len(homes), 'home blocks')
