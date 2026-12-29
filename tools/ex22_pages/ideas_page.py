"""A page of ideas: fifteen building principles of alternative 1 (owner, 29 Dec 2026, after a "page of ideas" they sent: the look only, own content).
Each idea is a square of one colour with a cut-and-paste picture on it: pieces of the real plan as a white model, pieces of real aerial photos
(IGN PNOA 2022 beside the base, AMS flight 1956 over the old base), trees grown by cutout_trees.py and dark people. Numbers are measured on the model.
Usage: FONT_DIR=.. ideas_page.py TOWN_JSON GEO_PKL OUT_HTML PHOTO_DIR TREE_DIR      594 x 841 mm, upright.  ONLY=3,7 draws chosen ideas."""
import sys, os, io
here = os.path.dirname(os.path.abspath(__file__)); VIEW = (0, 0, .5, 1, 0, 1)
exec(open(here + '/concept_axon.py').read().split('# ==== the drawing')[0])
from shapely.geometry import MultiPoint, LinearRing
from shapely.prepared import prep
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
W, H = 2970, 4205; st.clear(); o = []; defs = []; PHD, TRD = (sys.argv + [None, None])[4:6]; CX = CY = 0; CROP = None; tsh = []
ff += "@font-face{font-family:Plex;font-weight:400;src:url(data:font/ttf;base64,%s)}" % base64.b64encode(open(os.environ['FONT_DIR'] + '/IBMPlexSans-Regular.ttf', 'rb').read()).decode()
SQC, GREY, LINE, DARK = '#A9C0CB', '#6F625B', '#7A6C63', '#2A1C18'; WH, CUT = ('#FFFFFF', '#E9E2D8'), ('#F6F1EA', '#E9E2D8')
RD1, RD2, YL, BL, TC = ('#F2CFC8', '#DEA59B', '#8E3A33'), ('#C9554A', '#A63A33', '#6E1A1C'), ('#F8E4AC', '#EBC566', '#8A6418'), ('#8FA9B8', '#5F7F92', '#2F4654'), ('#EFC1AF', '#D3907B', '#8E4A38')
COLX, ROW0, PITCH, SQ = (990, 1740, 2490), 480, 735, 400
def cell(n): return COLX[n % 3], ROW0 + (n // 3) * PITCH + 250
def cam(n, x, y, deg=None, scl=1.0, ky=.5, dx=0, dy=0, look=None):
    """idea n: the ground point (x, y) falls on the middle of its square. deg: the ground direction that points up the paper, turned from north; look: the same as a vector"""
    global OX, OY, RX, RY, SCL, KY, CX, CY, CROP
    CROP = None; tsh.clear()
    if look: deg = math.degrees(math.atan2(-look[0], look[1]))
    random.seed(100 + n); RX, RY = math.cos(math.radians(deg)), math.sin(math.radians(deg)); SCL, KY = scl, ky; CX, CY = cell(n); OX = CX + dx - SCL * (RX * x + RY * y); OY = CY + dy + SCL * KY * (-RY * x + RX * y)
pf = lambda q, c, x='': '<path d="M%sZ" fill="%s" %s/>' % ('L'.join('%.1f %.1f' % p for p in q), c, x)
def rect(cx, cy, w, l, ang=0): return affinity.rotate(box(cx - w / 2, cy - l / 2, cx + w / 2, cy + l / 2), ang, origin=(cx, cy))
def up():                                                                   # the shadows of the trees, then everything that stands, far things first
    global o
    if tsh: g = U(tsh); g = g.intersection(CROP) if CROP is not None else g; o.append(F(g, DARK, 'opacity=".2"')); tsh.clear()
    o += [s for _, s in sorted(st, key=lambda t: -t[0])]; st.clear()
def sweep(g, d): return U([Polygon([a, b, (b[0] + d[0], b[1] + d[1]), (a[0] + d[0], a[1] + d[1])]).buffer(.01) for p in polys(g) for a, b in zip(p.exterior.coords, p.exterior.coords[1:])] + [affinity.translate(g, *d), g])
def plate(g, c='#F5EFE5', th=0, side=None, line=None):                       # a piece of ground, with a thin edge towards the eye
    global CROP
    CROP = g; s = ''
    if th: k = th / KY / SCL; s += F(sweep(g, (RY * k, -RX * k)), side or mix(c, .22, DARK))
    return s + F(g, c) + (L(g.boundary, line, 1.2) if line else '')
def shadow(items, crop=None, v=None, op=.2):                                 # flat shadows, to the right and towards the eye unless v says where
    v = v or (RX * .5 + RY * .3, RY * .5 - RX * .3); u = [sweep(g, (v[0] * h, v[1] * h)) for g, h in items if not g.is_empty]
    if not u: return ''
    s = U(u); s = s.intersection(crop) if crop is not None else s; return F(s, DARK, 'opacity="%s"' % op)
def quad(a, b, t0, t1, z0, z1, c, x=''): f = lambda t, z: S(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z); return pf([f(t0, z0), f(t1, z0), f(t1, z1), f(t0, z1)], c, x)
def prism(g, z0, z1, col=WH, floors=(), lw=1.1, deco=None, key=0, cap=None):
    """a block of the model: walls that face the eye, lighter on the left, then the roof"""
    top, side = col[0], col[1]; line = col[2] if len(col) > 2 else LINE
    for p in polys(g):
        e = list(p.exterior.coords); e = e if p.exterior.is_ccw else e[::-1]; ws = list(zip(e, e[1:]))
        for i in p.interiors: q = list(i.coords); q = q[::-1] if LinearRing(q).is_ccw else q; ws += list(zip(q, q[1:]))
        vis = sorted((w for w in ws if (w[1][1] - w[0][1]) * RY + (w[0][0] - w[1][0]) * -RX > 1e-9), key=lambda w: -dep((w[0][0] + w[1][0]) / 2, (w[0][1] + w[1][1]) / 2)); s = ''
        for a, b in vis:
            nx, ny = b[1] - a[1], a[0] - b[0]; k = math.hypot(nx, ny) or 1; lit = (RX * nx + RY * ny) / k; c = mix(mix(side, .45, '#FFFFFF'), (lit + 1) / 2, mix(side, .16, DARK))
            s += '<path d="M%.1f %.1fL%.1f %.1fL%.1f %.1fL%.1f %.1fZ" fill="%s" stroke="%s" stroke-width="%.2f" stroke-linejoin="round"/>' % (*S(*a, z0), *S(*b, z0), *S(*b, z1), *S(*a, z1), c, line, lw * .75)
            s += ''.join('<path d="M%.1f %.1fL%.1f %.1f" stroke="%s" stroke-width="%.2f" opacity=".55"/>' % (*S(*a, z), *S(*b, z), line, lw * .6) for z in floors if z0 < z < z1) + (deco(a, b, lit) if deco else '')
        d = [dep(*a) for a in e]; st.append((min(d) + .35 * (max(d) - min(d)) - z0 / 100 - key, s + '<path d="%s" fill="%s" fill-rule="evenodd" stroke="%s" stroke-width="%.2f" stroke-linejoin="round"/>' % (pth([e, *[i.coords for i in p.interiors]], z1), top, line, lw) + (cap(p, z1) if cap else '')))
def windows(levels, pitch=3.6, ww=1.9, f0=.3, f1=.78, c='#55636B', shop=0, awn=None):
    def deco(a, b, lit):
        L_ = math.hypot(b[0] - a[0], b[1] - a[1]); s = ''
        if L_ < 2: return s
        for i, (za, zb) in enumerate(zip(levels, levels[1:])):
            if shop and i == 0:
                m = max(1, round(L_ / 5.5)); s += ''.join(quad(a, b, (j + .09) / m, (j + .91) / m, za + .3, za + (zb - za) * .70, '#DCEAF0' if lit < 0 else '#BFD2DB') for j in range(m))
                if awn: s += quad(a, b, .01, .99, za + (zb - za) * .72, za + (zb - za) * .90, awn)
                continue
            n = max(1, int(L_ / pitch)); s += ''.join(quad(a, b, (j + .5) / n - ww / 2 / L_, (j + .5) / n + ww / 2 / L_, za + (zb - za) * f0, za + (zb - za) * f1, c, 'opacity=".78"') for j in range(n))
        return s
    return deco
# ---- pieces of aerial photos lying on the ground (x of the left edge, y of the top edge, metres per pixel)
PH = {'vega': (-1000, -300, .25), 'arm': (850, 1300, .25), 'golf': (-2150, -1050, .25), 'base56': (540, 970, .4), 'grove': (-500, -1100, .25), 'chu': (-1250, 1200, .3)}
TEX = {'wheat': ('grove', (-250, -1180, -115, -1108)), 'olive': ('grove', (-325, -1283, -250, -1218)), 'olive2': ('vega', (-400, -805, -310, -730)), 'green': ('grove', (-455, -1490, -405, -1420)), 'stubble': ('grove', (-340, -1385, -262, -1322)),
       'gold': ('vega', (-640, -410, -590, -345)), 'brown': ('vega', (-510, -712, -432, -655)), 'grass': ('golf', (-2090, -1500, -2010, -1410))}
_im, _use, _k = {}, {}, [0]
def photo(n, src, clip, place=None, gray=0, maxpx=1300, x='', z=0, lift=1.0):
    """src: the part of photo n to use (its own metres). clip: where it shows (plan metres). place: None = where the photo really lies, or (sx, sy, tx, ty, ang, k): the photo point (sx, sy) goes to (tx, ty), turned by ang and scaled by k"""
    if clip.is_empty: return ''
    X0, Y1, m = PH[n]; key = (n, src, gray, maxpx, lift)
    if key not in _use:
        if n not in _im: _im[n] = Image.open('%s/%s.jpg' % (PHD, n)).convert('RGB')
        a = (int((src[0] - X0) / m), int((Y1 - src[3]) / m), int((src[2] - X0) / m), int((Y1 - src[1]) / m)); c = _im[n].crop(a); f = min(1, maxpx / max(c.size)); c = c.resize((round(c.width * f), round(c.height * f)), Image.LANCZOS) if f < 1 else c; c = c.convert('L') if gray else c; c = c.point(lambda v: int(255 * (v / 255) ** lift)) if lift != 1 else c
        b = io.BytesIO(); c.save(b, 'JPEG', quality=88); i = len(_use); _use[key] = (i, c.width, c.height, X0 + a[0] * m, Y1 - a[1] * m, m / f); defs.append('<image id="ph%d" width="%d" height="%d" preserveAspectRatio="none" href="data:image/jpeg;base64,%s"/>' % (i, c.width, c.height, base64.b64encode(b.getvalue()).decode()))
    i, w, h, gx, gy, mm = _use[key]
    def at(u, v):
        xs, ys = gx + u * mm, gy - v * mm
        if place: sx, sy, tx, ty, ang, k = place; ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang)); xs, ys = tx + k * (ca * (xs - sx) - sa * (ys - sy)), ty + k * (sa * (xs - sx) + ca * (ys - sy))
        return S(xs, ys, z)
    e, p, q = at(0, 0), at(1, 0), at(0, 1); _k[0] += 1
    return '<clipPath id="k%d"><path d="%s" clip-rule="evenodd"/></clipPath><g clip-path="url(#k%d)" %s><use href="#ph%d" transform="matrix(%.5f %.5f %.5f %.5f %.2f %.2f)"/></g>' % (_k[0], ''.join(pth([p_.exterior.coords, *[i_.coords for i_ in p_.interiors]], z) for p_ in polys(clip)), _k[0], x, i, p[0] - e[0], p[1] - e[1], q[0] - e[0], q[1] - e[1], *e)
def tex(n, clip, ang=0, k=None, at=None):                                    # a texture: the middle of crop n on the middle of the clip
    ph, src = TEX[n]; m = at or clip.centroid.coords[0]; need = 2 * max(math.hypot(a[0] - m[0], a[1] - m[1]) for p in polys(clip) for a in p.exterior.coords); k = k or max(1, need / min(src[2] - src[0], src[3] - src[1]) * 1.03)
    return photo(ph, src, clip, ((src[0] + src[2]) / 2, (src[1] + src[3]) / 2, m[0], m[1], ang, k), maxpx=700, lift=.74)
def mosaic(area, ang, w=46, l=62, names=('wheat', 'olive', 'green', 'stubble', 'gold', 'brown', 'olive2'), gap=1.3):
    """a field as small plots, each a piece of a real photo of the fields beside the base"""
    c = area.centroid; a = affinity.rotate(area, -ang, origin=c); x0, y0, x1, y1 = a.bounds; s = ''; last = None
    for i in range(int((x1 - x0) / w) + 1):
        for j in range(int((y1 - y0) / l) + 1):
            for p in polys(affinity.rotate(box(x0 + i * w, y0 + j * l, x0 + (i + 1) * w, y0 + (j + 1) * l), ang, origin=c).intersection(area).buffer(-gap)):
                if p.area < 80: continue
                n = random.choice([k for k in names if k != last]); last = n; s += tex(n, p, ang + random.choice((0, 90, 180, 270)))
    return s
# ---- trees: pictures grown by cutout_trees.py, standing up
TR = {}; TALL_ = {'plane': 14, 'poplar': 22, 'olive': 6, 'cypress': 14, 'fruit': 5}
for f in sorted(os.listdir(TRD)) if TRD else []:                                # layers_stack.py reuses this file without photos and trees
    if f.endswith('.png') and '_top' not in f and f[:-5] in TALL_ and int(f[-5]) < 3:
        im = Image.open(os.path.join(TRD, f)); k = 460 / im.height; im = im.resize((round(im.width * k), 460), Image.LANCZOS); b = io.BytesIO(); im.save(b, 'PNG', optimize=True); TR[f[:-4]] = (im.width, im.height); defs.append('<image id="t_%s" width="%d" height="%d" href="data:image/png;base64,%s"/>' % (f[:-4], im.width, im.height, base64.b64encode(b.getvalue()).decode()))
def tree(x, y, kind='plane', h=None, sh=1):
    n = random.choice([k for k in TR if k.startswith(kind)]); w, hh = TR[n]; h = (h or TALL_[kind]) * random.uniform(.86, 1.12); k = h * SCL / (hh * .987); X, Y = S(x, y); fl = random.random() < .5; rm = h * (.11 if kind in ('poplar', 'cypress') else .3); v = (RX * .5 + RY * .3, RY * .5 - RX * .3)
    if sh: tsh.append(U([Point(x + v[0] * h * .62, y + v[1] * h * .62).buffer(rm, 8), LineString([(x, y), (x + v[0] * h * .5, y + v[1] * h * .5)]).buffer(h * .012)]))
    st.append((dep(x, y), '<use href="#t_%s" transform="translate(%.1f %.1f) scale(%s%.4f %.4f)"/>' % (n, X + (w * k / 2 if fl else -w * k / 2), Y - hh * k * .987, '-' if fl else '', k, k)))
def trees(pts, kind='plane', h=None, avoid=None):
    for x, y in pts:
        if avoid is None or not avoid.contains(Point(x, y)): tree(x, y, kind, h)
def along(line, d, off=0, a=0, b=0): l = line.offset_curve(off) if off else line; return [l.interpolate(t).coords[0] for t in range(int(a), int(l.length - b) + 1, d)]
# ---- people: dark shapes, 100 units tall
def _cap(pts, r0, r1=None): r1 = r0 if r1 is None else r1; n = len(pts) - 1; rr = [r0 + (r1 - r0) * i / n for i in range(n + 1)]; return U([U([Point(pts[i]).buffer(rr[i], 10), Point(pts[i + 1]).buffer(rr[i + 1], 10)]).convex_hull for i in range(n)])
_el = lambda x, y, rx, ry: affinity.scale(Point(x, y).buffer(1, 14), rx, ry)
def _walk(k=1.0, hair=0, bag=0):
    g = [_el(3.2, 93, 5.3, 6.5), _cap([(2.4, 87), (1.6, 82)], 2.4), _cap([(1.6, 80), (.6, 66), (0, 52)], 5.9, 5.3), Point(0, 51).buffer(5.5), _cap([(.6, 50), (8.5 * k, 29), (12.5 * k, 6)], 4.7, 2.7), _cap([(12.5 * k, 4.4), (19.5 * k, 3.0)], 2.6, 2.0), _cap([(-.6, 50), (-3.5 * k, 28), (-13 * k, 9.5)], 4.7, 2.7), _cap([(-13 * k, 8), (-8.5 * k, 2.2)], 2.6, 2.0),
         _cap([(.8, 79), (-4.5 * k, 64.5), (-7.5 * k, 52)], 3.0, 2.2), Point(-7.8 * k, 50.3).buffer(2.4), _cap([(2, 79), (6 * k, 65), (11.5 * k, 55)], 3.0, 2.2), Point(12 * k, 53.6).buffer(2.4)]
    if hair == 1: g.append(Point(-2.6, 96.5).buffer(3.0))
    if hair == 2: g.append(Polygon([(-2.2, 97), (-1.5, 84), (-6.5, 80), (-5, 92)]).buffer(1.2))
    if bag: g.append(box(-12.5 * k, 37, -4.5 * k, 48.5).buffer(1))
    return g
def _stand(wd=10.5, skirt=0, hair=0, hip=0):
    g = [_el(0, 93, 5.2, 6.5), _cap([(0, 87), (0, 83)], 2.5), Polygon([(-wd, 81), (wd, 81), (7.2, 60), (8, 50), (-8, 50), (-7.2, 60)]).buffer(2.2), _cap([(-wd - 1, 80), (-wd - 3, 65), (-wd - 2.5, 52)], 3.0, 2.2), Point(-wd - 2.5, 50.4).buffer(2.4),
         _cap([(-4.3, 50), (-4.7, 27), (-4.5, 4.5)], 4.8, 2.9), _cap([(4.3, 50), (4.9, 27), (5.1, 4.5)], 4.8, 2.9), _cap([(-4.5, 2.4), (-7, 1.8)], 2.4, 2.0), _cap([(5.1, 2.4), (7.6, 1.8)], 2.4, 2.0)]
    g += [_cap([(wd + 1, 80), (wd + 6, 66), (wd - 1.5, 58)], 3.0, 2.2)] if hip else [_cap([(wd + 1, 80), (wd + 3, 65), (wd + 2.5, 52)], 3.0, 2.2), Point(wd + 2.5, 50.4).buffer(2.4)]
    if skirt: g.append(Polygon([(-8.5, 53), (8.5, 53), (11.5, 31), (-11.5, 31)]).buffer(1))
    if hair == 1: g.append(Point(0, 99.6).buffer(3.0))
    if hair == 2: g.append(Polygon([(-5.6, 96), (5.6, 96), (7, 82), (-7, 82)]).buffer(1.2))
    return g
def _farmer(): return [_cap([(2, 48), (8, 27), (9, 5)], 4.6, 2.8), _cap([(-1, 48), (-6, 27), (-9, 5)], 4.6, 2.8), _cap([(9, 3), (15, 2.2)], 2.5, 2), _cap([(-9, 3), (-3, 2.2)], 2.5, 2), Point(0, 49).buffer(5.6), _cap([(0, 50), (11, 62), (22, 72)], 5.4, 5.8), _el(29.5, 76.5, 5.2, 6.2), _el(30, 81.5, 10, 2.1), _el(30, 83.5, 4.6, 3.4),
                   _cap([(21, 71), (27, 58), (34, 48)], 2.9, 2.2), LineString([(15, 68), (47, 20)]).buffer(.9), Polygon([(47, 20), (54, 22), (55, 17), (48, 15)])]
def _bike():
    w = lambda x: Point(x, 17.5).buffer(18.2, 20).difference(Point(x, 17.5).buffer(16.6, 20)); ln = lambda *p: LineString(p).buffer(.9)
    return [w(-25), w(25), ln((-3, 17.5), (-8, 50)), ln((-7, 47), (17, 50)), ln((-3, 17.5), (18.5, 45)), ln((-3, 17.5), (-25, 17.5)), ln((-7, 46), (-25, 17.5)), ln((19, 44), (25, 17.5)), ln((16.5, 53), (19, 44)), ln((16.5, 53), (22, 56)), box(-12, 50, -4, 52.2).buffer(.6), Point(-25, 17.5).buffer(1.6), Point(25, 17.5).buffer(1.6),
            Point(-8, 56).buffer(5.5), _cap([(-8, 56), (1, 68), (9, 79)], 5.4, 5.8), _el(14.5, 88.5, 5.2, 6.4), _cap([(8.5, 78), (15, 67), (20.5, 57.5)], 2.9, 2.2), _cap([(-7, 54), (1.5, 38), (-2, 21)], 4.7, 2.8), _cap([(-2, 19.6), (3.6, 18.6)], 2.4, 2), _cap([(-7, 54), (7, 46), (5, 30)], 4.7, 2.8), _cap([(5, 28.6), (10.4, 28)], 2.4, 2)]
POSE = {'walk': lambda: _walk(1.0), 'walk2': lambda: _walk(.62, 1), 'walk3': lambda: _walk(.9, 2, 1), 'stand': lambda: _stand(), 'stand2': lambda: _stand(9.2, 1, 2), 'stand3': lambda: _stand(10, 0, 1, 1), 'child': lambda: [affinity.scale(U(_walk(.9)), .6, .6, origin=(0, 0)), _el(2.2, 57.5, 4.6, 5.4)], 'farmer': _farmer, 'bike': _bike}
_fig = {}
def fig(p):
    if p not in _fig:
        g = U(POSE[p]()).buffer(.5).buffer(-.5).simplify(.12); _fig[p] = ''.join('M' + 'L'.join('%.1f %.1f' % (a[0], -a[1]) for a in r_.coords) + 'Z' for q in polys(g) for r_ in (q.exterior, *q.interiors)); defs.append('<path id="f_%s" d="%s" fill-rule="evenodd"/>' % (p, _fig[p]))
    return p
def man(x, y, pose=None, flip=None, h=1.75, c='#33231F', z=0, op=.92):
    p = fig(pose or random.choice(('walk', 'walk', 'walk2', 'walk3', 'stand', 'stand2', 'stand3'))); X, Y = S(x, y, z); k = h * SCL / 100; fl = random.random() < .5 if flip is None else flip
    st.append((dep(x, y) - .02, '<use href="#f_%s" transform="translate(%.1f %.1f) scale(%s%.4f %.4f)" fill="%s" opacity="%s"/>' % (p, X, Y, '-' if fl else '', k, k, c, op)))
def folk(g, n, poses=None, d=2.2, **kw):
    if g.is_empty: return
    a = g.bounds; G_ = prep(g); hit = []; i = 0
    while n and i < 4000:
        i += 1; p = Point(random.uniform(a[0], a[2]), random.uniform(a[1], a[3]))
        if G_.contains(p) and all(p.distance(q) > d for q in hit):
            hit.append(p); n -= 1; man(p.x, p.y, random.choice(poses) if poses else None, **kw)
            if random.random() < .3: man(p.x + .7, p.y + .25, random.choice(('walk2', 'stand2', 'child')), **kw)
# ---- marks: paper labels, measures, a stop sign, a tram
def label(s, x, y, to=None, c=INK, an='middle', size=30, bg='#FFFFFF'):       # a slip of white paper with a word, and a thin line to what it names
    X, Y = CX + x, CY + y; w = len(s) * size * .57 + 24; x0 = X - w / 2 if an == 'middle' else X - 12 if an == 'start' else X - w + 12; y0, y1 = Y - size, Y + size * .42; t = ''
    if to: p = S(*to); e = (min(max(p[0], x0 + 6), x0 + w - 6), min(max(p[1], y0), y1)); t = '<path d="M%.1f %.1fL%.1f %.1f" stroke="%s" stroke-width="1.6"/><circle cx="%.1f" cy="%.1f" r="4.2" fill="%s"/>' % (*e, *p, c, *p, c)
    return t + '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (x0, y0, w, y1 - y0, bg) + T(x0 + w / 2, Y, s, size, c, 600)
def lab_at(s, pt, dx=0, dy=0, **kw): X, Y = S(*pt); return label(s, X - CX + dx, Y - CY + dy, **kw)
def measure(p, q, c=RED, tick=7, w=2.2):                                     # a line between two points of the model, with end marks
    a, b = S(*p), S(*q); k = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; n = (-(b[1] - a[1]) / k * tick, (b[0] - a[0]) / k * tick)
    return '<path d="M%.1f %.1fL%.1f %.1f" stroke="%s" stroke-width="%s"/>' % (*a, *b, c, w) + ''.join('<path d="M%.1f %.1fL%.1f %.1f" stroke="%s" stroke-width="%s"/>' % (e[0] - n[0], e[1] - n[1], e[0] + n[0], e[1] + n[1], c, w) for e in (a, b))
def sign(x, y, z=15, c=RED, k='train', r=24): X, Y = S(x, y); st.append((dep(x, y) - .5, '<path d="M%.1f %.1fV%.1f" stroke="%s" stroke-width="3"/><g transform="translate(%.1f %.1f)"><circle r="%d" fill="#fff" stroke="%s" stroke-width="3.5"/><g transform="scale(%.2f)">%s</g></g>' % (X, Y, Y - z * SCL, c, X, Y - z * SCL - r, r, c, r / 19, IC[k].replace('%s', c))))
def tram(line, t, n=5, L_=6.2, w=2.65, col=RED, hi=3.45, roof=('#FFFFFF', '#EFEAE3', LINE)):
    for i in range(n):
        g = LineString([line.interpolate(t + i * (L_ + .35)), line.interpolate(t + i * (L_ + .35) + L_)]).buffer(w / 2, cap_style=2)
        prism(g, .35, 1.25, (col, col, mix(col, .3, '#000000')), lw=.6); prism(g, 1.25, 2.5, ('#3E4A52', '#46535B', '#2A3238'), lw=.5); prism(g, 2.5, hi, roof, lw=.8)
rb_ = {k: A(v) for k, v in rb.items()}; trees_ = [(t[0], t[1]) for t in D['trees']]; bp = [(P(b['p']), b) for b in D['b']]; oldp = [P(q) for q in D['old']]; sqs = A(D['squares']); solidp = prep(solid.buffer(2)); ONLY = [int(v) for v in os.environ.get('ONLY', '').split(',') if v]
exec(open(here + '/ideas_page_cells.py').read())
open(sys.argv[3], 'w').write('<!doctype html><meta charset="utf-8"><style>%s@page{size:594mm 841mm;margin:0}body{margin:0}svg{display:block;width:594mm;height:841mm;font-family:Plex}</style><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d"><defs>%s</defs>%s</svg>' % (ff, W, H, ''.join(defs), ''.join(o)))
