"""A small axonometric drawing kit (PIL) for the planning drawings of exercise 2.2 (west_plan.py): a bird's-eye parallel projection,
ground polygons with textures, extruded buildings drawn far to near with soft shadows and façades that differ by USE (homes: a window
grid with balconies; school: ribbon windows; shops: a glazed ground floor; a market roof on posts; added floors: a dashed, striped
volume on an existing building; later phases: a pale dashed volume), trees (tree_sprite.py), small figures, tapered arrows, rings on the
ground, text laid along the ground, and tag boxes on straight leaders.
Colours only from js/palette.js (the studio red and its shades, greys, the muted blue for public buildings, the sand of public places,
the pale olive of parks); the tree greens are tree_sprite.py's. Not part of the site or of the tests."""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from shapely.geometry import Polygon, LineString, Point
import tree_sprite

PAPER = (246, 244, 242)
RED, RDK, ROSE, RTINT, BLUSH = (153, 43, 42), (106, 32, 29), (190, 119, 119), (220, 183, 183), (241, 225, 225)
INK, DARK, WHITE = (26, 26, 26), (41, 16, 12), (255, 255, 255)
G1, G2, G3, G4, G5, G6 = (241, 241, 241), (226, 226, 226), (205, 205, 205), (180, 180, 180), (140, 140, 140), (95, 95, 95)
BLUE_K, BLUE_D, BLUE_M, BLUE_P, WATER = (47, 70, 84), (79, 110, 128), (127, 157, 174), (201, 216, 223), (169, 192, 203)   # blueDark, blueDeep, blueMid, bluePale, lightBlue
SAND, KHAKI, OLIVE_M, LAWN, LAWN_D = (214, 205, 166), (164, 146, 80), (126, 123, 67), (228, 229, 211), (196, 202, 170)     # khakiPale, khaki, oliveMid, olivePale
FD = os.environ.get('FONT_DIR', ''); _fc = {}


def fnt(w, s):
    k = (w, int(s))
    if k not in _fc: _fc[k] = ImageFont.truetype(os.path.join(FD, {'b': 'IBMPlexSans-SemiBold.ttf', 'r': 'IBMPlexSans-Regular.ttf'}[w]) if FD else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', int(s))
    return _fc[k]


def mix(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))
def polys(g): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and not q.is_empty]
def lines(g): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type in ('LineString', 'LinearRing') and not q.is_empty]


# per use: lit wall, shaded wall, roof, line, window
USE = {
    'ex': ((252, 252, 251), (233, 232, 230), WHITE, G4, G4),
    'home': ((226, 172, 170), (198, 130, 128), (240, 210, 208), RED, RDK),
    'school': (BLUE_P, BLUE_M, (224, 233, 237), BLUE_D, BLUE_K),
    'school_hall': (BLUE_P, BLUE_M, (224, 233, 237), BLUE_D, BLUE_K),
    'kiosk': (SAND, KHAKI, (232, 226, 198), OLIVE_M, OLIVE_M),
    'tram': (WHITE, G2, WHITE, G6, BLUE_K),
    'plat': (G2, G3, G1, G5, G5),
    'villa': ((236, 196, 194), (210, 156, 154), (190, 119, 119), RED, RDK),            # a detached house: home colours, a tiled roof
    'farm': ((236, 230, 206), (214, 205, 166), (164, 146, 80), OLIVE_M, OLIVE_M),      # a farm store or packing shed (khaki roof)
    'public': (BLUE_P, BLUE_M, (224, 233, 237), BLUE_D, BLUE_K),                       # a public building (sports hall, health centre)
    'military': ((188, 184, 160), (150, 146, 118), (126, 123, 67), (83, 70, 28), (83, 70, 28)),
}
if os.environ.get('PALETTE') == 'red':        # everything in the studio red and greys: the school in the dark red, public places in blush
    USE['school'] = USE['school_hall'] = ((176, 78, 76), (128, 40, 38), ROSE, RDK, DARK)
    USE['kiosk'] = (BLUSH, RTINT, WHITE, ROSE, ROSE)


class Axo:
    def __init__(self, W, H, fit, az, el, box_px, ss=2, zfit=14.0, bg=PAPER):
        self.W, self.H, self.ss = W, H, ss
        a, e = math.radians(az), math.radians(el)
        self.ca, self.sa, self.ce, self.se = math.cos(a), math.sin(a), math.cos(e), math.sin(e)
        hull = fit.convex_hull; self.cx, self.cy = hull.centroid.x, hull.centroid.y
        # owner, 4 Dec 2026: the group sheets in PERSPECTIVE — env AXO_PERSP = the eye's distance (metres) from the centre of the fit,
        # along the same view direction (az, el); unset → the parallel (axonometric) projection as before
        self.dist = float(os.environ.get('AXO_PERSP', 0) or 0)
        pts = [self._raw(x, y, z) for x, y in hull.exterior.coords for z in (0.0, zfit)]
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]; x0, y0, x1, y1 = box_px
        self.s = min((x1 - x0) / (max(xs) - min(xs)), (y1 - y0) / (max(ys) - min(ys)))
        self.ox = (x0 + x1) / 2 - (max(xs) + min(xs)) / 2 * self.s; self.oy = (y0 + y1) / 2 - (max(ys) + min(ys)) / 2 * self.s
        self.big = Image.new('RGB', (W * ss, H * ss), bg); self.d = ImageDraw.Draw(self.big, 'RGBA')
        lb = math.radians(az + 225); self.L = (math.sin(lb), math.cos(lb))                 # towards the light: front left
        sb = math.radians(az + 52); self.sun = (math.sin(sb) * 0.62, math.cos(sb) * 0.62)    # shadow offset per metre of height
        self.q, self.casters, self.tags, self._trees = [], [], [], {}
        self.rng = random.Random(7); self.img = None

    # ---- projection
    def rot(self, x, y): return x * self.ca - y * self.sa, x * self.sa + y * self.ca
    def _k(self, yr, z):
        """the perspective factor at a point (1 in the axonometric)"""
        if not self.dist: return 1.0
        return self.dist / max(self.dist * 0.05, yr * self.ce - z * self.se + self.dist)
    def _raw(self, x, y, z):
        xr, yr = self.rot(x - self.cx, y - self.cy); k = self._k(yr, z); return xr * k, -(yr * self.se + z * self.ce) * k
    def scale_at(self, x, y, z=0.0):
        xr, yr = self.rot(x - self.cx, y - self.cy); return self._k(yr, z)
    def faces_away(self, nx, ny, mx, my):
        """a wall with outward normal (nx, ny) at (mx, my) turns its back to the eye"""
        if not self.dist: return self.rot(nx, ny)[1] >= 0
        ex = self.cx + (-self.dist * self.ce) * self.sa; ey = self.cy + (-self.dist * self.ce) * self.ca     # the eye, in plan
        return nx * (ex - mx) + ny * (ey - my) <= 0
    def P(self, x, y, z=0.0):
        a, b = self._raw(x, y, z); return ((a * self.s + self.ox) * self.ss, (b * self.s + self.oy) * self.ss)
    def Pf(self, x, y, z=0.0):
        a, b = self._raw(x, y, z); return (a * self.s + self.ox, b * self.s + self.oy)
    def depth(self, x, y, z=0.0): return self.rot(x - self.cx, y - self.cy)[1] * self.ce - z * self.se
    def px(self, v): return max(1, int(round(v * self.ss)))            # a width given in final pixels
    def ground_at(self, X, Y):
        """the ground point (z = 0) under a final pixel"""
        if self.dist:
            a, b = (X - self.ox) / self.s, (Y - self.oy) / self.s
            den = b * self.ce + self.se * self.dist
            if den < 1e-6: den = 1e-6                                            # above the horizon: as far as it goes
            yr = min(-b * self.dist / den, self.dist * 6); xr = a * (yr * self.ce + self.dist) / self.dist
        else: xr, yr = (X - self.ox) / self.s, -((Y - self.oy) / self.s) / self.se
        return (self.cx + xr * self.ca + yr * self.sa, self.cy - xr * self.sa + yr * self.ca)
    def view(self, pad=40.0):
        """the ground region the picture shows"""
        return Polygon([self.ground_at(0, 0), self.ground_at(self.W, 0), self.ground_at(self.W, self.H), self.ground_at(0, self.H)]).buffer(pad)
    def m(self, v): return v * self.s * self.ss                         # metres -> canvas pixels (on the ground, across)

    # ---- ground (drawn at once)
    def fill(self, g, col, outline=None, w=1.0, z=0.0, alpha=255):
        for q in polys(g):
            self.d.polygon([self.P(x, y, z) for x, y in q.exterior.coords], fill=tuple(col[:3]) + (alpha,), outline=(tuple(outline) + (255,)) if outline else None, width=self.px(w))
    def fill_holes(self, g, col, hole_col, z=0.0):
        for q in polys(g):
            self.d.polygon([self.P(x, y, z) for x, y in q.exterior.coords], fill=col)
            for h in q.interiors: self.d.polygon([self.P(x, y, z) for x, y in h.coords], fill=hole_col)
    def stroke(self, g, col, w=1.0, z=0.0, dash=None, alpha=255):
        for l in lines(g) + [q.exterior for q in polys(g)]:
            if dash:
                on, off = dash; t = 0.0
                while t < l.length:
                    a, b = l.interpolate(t), l.interpolate(min(l.length, t + on))
                    self.d.line([self.P(a.x, a.y, z), self.P(b.x, b.y, z)], fill=tuple(col) + (alpha,), width=self.px(w)); t += on + off
            else: self.d.line([self.P(x, y, z) for x, y in l.coords], fill=tuple(col) + (alpha,), width=self.px(w), joint='curve')
    def hatch(self, g, col, step, w=0.6, ang=0.0, z=0.02, alpha=160):
        dx, dy = math.cos(ang), math.sin(ang)
        for q in polys(g):
            c = q.centroid; R = math.hypot(q.bounds[2] - q.bounds[0], q.bounds[3] - q.bounds[1])
            for t in np.arange(-R, R, step):
                o = (c.x - dy * t, c.y + dx * t); s_ = LineString([(o[0] - dx * R, o[1] - dy * R), (o[0] + dx * R, o[1] + dy * R)]).intersection(q)
                for e in lines(s_):
                    if e.length > 0.8: self.d.line([self.P(*e.coords[0], z), self.P(*e.coords[-1], z)], fill=tuple(col) + (alpha,), width=self.px(w))
    def dots(self, g, col, per100=3.0, r=1.2, seed=1, z=0.02, alpha=170):
        rg = random.Random(seed)
        for q in polys(g):
            x0, y0, x1, y1 = q.bounds
            for _ in range(int(q.area / 100 * per100)):
                x, y = rg.uniform(x0, x1), rg.uniform(y0, y1)
                if q.contains(Point(x, y)):
                    a, b = self.P(x, y, z); rr = r * self.ss; self.d.ellipse([a - rr, b - rr, a + rr, b + rr], fill=tuple(col) + (alpha,))
    def zebra(self, c, ang, n=6, L=7.0, w=0.9, gap=1.1, col=WHITE):
        ux, uy = math.cos(ang), math.sin(ang); vx, vy = -uy, ux
        for k in range(-n // 2, n // 2 + 1):
            o = (c[0] + ux * k * (w + gap), c[1] + uy * k * (w + gap))
            self.d.polygon([self.P(o[0] - ux * w / 2 - vx * L / 2, o[1] - uy * w / 2 - vy * L / 2, 0.03), self.P(o[0] + ux * w / 2 - vx * L / 2, o[1] + uy * w / 2 - vy * L / 2, 0.03),
                            self.P(o[0] + ux * w / 2 + vx * L / 2, o[1] + uy * w / 2 + vy * L / 2, 0.03), self.P(o[0] - ux * w / 2 + vx * L / 2, o[1] - uy * w / 2 + vy * L / 2, 0.03)], fill=col)
    def ring(self, c, r, col, w=2.0, dash=(14, 10), fill_alpha=0, z=0.05):
        pts = [(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 181)]
        if fill_alpha: self.d.polygon([self.P(x, y, z) for x, y in pts], fill=tuple(col) + (fill_alpha,))
        self.stroke(LineString(pts), col, w, z, dash)

    # ---- 3D things (queued, drawn by flush)
    def solid(self, g, z0, z1, kind='ex', fade=0.0, detail=True, shop=False, cast=True, label=None, gable=0.0):
        for q in polys(g):
            if q.area < 2 or z1 <= z0: continue
            if gable: q = q.minimum_rotated_rectangle                          # a pitched roof needs a rectangle
            self.q.append(('solid', self.depth(q.centroid.x, q.centroid.y, 0), dict(g=q.simplify(0.15), z0=z0, z1=z1, kind=kind, fade=fade, detail=detail, shop=shop, gable=gable)))
            if cast and kind not in ('ghost', 'add', 'canopy'): self.casters.append((q, z1, 1.0 - 0.6 * fade))
            elif cast and kind == 'canopy': self.casters.append((q, z1, 0.55))
    def tree(self, x, y, r=2.6, tone='green', fade=0.0):
        self.q.append(('tree', self.depth(x, y, 0), (x, y, r, tone, fade)))
    def person(self, x, y, col=BLUE_K, fade=0.0):
        self.q.append(('person', self.depth(x, y, 0), (x, y, col, fade)))
    def post(self, x, y, h, col=INK, w=1.2, knob=0.0):
        self.q.append(('post', self.depth(x, y, 0), (x, y, h, col, w, knob)))

    def _dash(self, pts, col, w, on=9, off=6):
        on, off = on * self.ss, off * self.ss
        for a, b in zip(pts, pts[1:]):
            L_ = math.hypot(b[0] - a[0], b[1] - a[1]); t = 0.0
            while t < L_:
                t1 = min(L_, t + on); self.d.line([(a[0] + (b[0] - a[0]) * t / L_, a[1] + (b[1] - a[1]) * t / L_), (a[0] + (b[0] - a[0]) * t1 / L_, a[1] + (b[1] - a[1]) * t1 / L_)], fill=col, width=w); t += on + off

    def _wall(self, a, b, o, lit):
        d, P = self.d, self.P; z0, z1, kind, fade = o['z0'], o['z1'], o['kind'], o['fade']
        pts = [P(*a, z0), P(*b, z0), P(*b, z1), P(*a, z1)]
        fa = lambda c: mix(c, PAPER, fade) if fade else tuple(c)
        if kind == 'ghost':
            d.polygon(pts, fill=fa(BLUSH) + (70,)); self._dash(pts + [pts[0]], fa(ROSE) + (230,), self.px(1.2)); return
        if kind == 'add':
            d.polygon(pts, fill=fa(mix(RED, WHITE, 0.38 if lit > 0.5 else 0.2)) + (185,))
            L_ = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, int(L_ / 1.6))
            for i in range(1, n):
                t = i / n; x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; d.line([P(x, y, z0), P(x, y, z1)], fill=WHITE + (120,), width=self.px(0.6))
            self._dash(pts + [pts[0]], fa(RDK) + (255,), self.px(1.1), 6, 4); return
        if kind == 'canopy':
            d.polygon([P(*a, z1 - 0.5), P(*b, z1 - 0.5), P(*b, z1), P(*a, z1)], fill=fa(mix(SAND, WHITE, 0.3 + 0.5 * lit)), outline=fa(OLIVE_M), width=self.px(0.8)); return
        lw, sw, roof, line, win = USE.get(kind, USE['ex'])
        d.polygon(pts, fill=fa(mix(sw, lw, lit)), outline=fa(line), width=self.px(0.8))
        if not o['detail']:
            if kind != 'ex':
                for zf in np.arange(z0 + 3, z1 - 0.2, 3.0): d.line([P(*a, zf), P(*b, zf)], fill=fa(line) + (150,), width=self.px(0.6))
            return
        L_ = math.hypot(b[0] - a[0], b[1] - a[1])
        if L_ < 3.2: return
        at = lambda t, z: P(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z)
        quad = lambda t0, t1, zb, zt, col, out=None: d.polygon([at(t0, zb), at(t1, zb), at(t1, zt), at(t0, zt)], fill=col, outline=out)
        if kind == 'public': kind = 'school'
        if kind in ('school', 'school_hall'):                             # ribbon windows: one long band a floor, fine mullions
            fh = 3.8 if kind == 'school' else z1 - z0
            for zb in np.arange(z0, z1 - 1.5, fh):
                m0, m1 = 1.2 / L_, 1 - 1.2 / L_
                if m1 <= m0: continue
                zlo, zhi = (zb + 1.0, zb + 2.7) if kind == 'school' else (zb + 2.6, zb + fh - 0.9)
                quad(m0, m1, zlo, zhi, fa(mix(WHITE, BLUE_P, 0.25 * (1 - lit))))
                for i in range(1, int(L_ / 2.4)):
                    t = m0 + (m1 - m0) * i / int(L_ / 2.4); d.line([at(t, zlo), at(t, zhi)], fill=fa(line), width=self.px(0.6))
                d.line([at(m0, zlo), at(m1, zlo)], fill=fa(line), width=self.px(0.7)); d.line([at(m0, zhi), at(m1, zhi)], fill=fa(line), width=self.px(0.7))
            return
        if kind == 'tram':
            quad(0.03, 0.97, z0 + 1.3, z0 + 2.5, fa(BLUE_K)); quad(0.0, 1.0, z0 + 0.5, z0 + 0.9, fa(RED)); return
        if kind == 'kiosk':
            quad(0.12, 0.88, z0 + 1.0, z0 + 2.2, fa(WHITE)); return
        if kind == 'plat': return
        if kind == 'farm':                                                   # a shed: a big door and a high window band
            quad(0.35, 0.65, z0, z0 + 3.6, fa(mix(OLIVE_M, WHITE, 0.2))); quad(0.06, 0.94, z1 - 1.2, z1 - 0.5, fa(mix(WHITE, SAND, 0.3))); return
        if kind == 'military':
            quad(0.2, 0.8, z0 + 1.2, z0 + 2.1, fa((83, 70, 28))); return
        if kind == 'villa': kind = 'home'
        bay = 3.3 if kind == 'home' else 3.8; n = max(1, int(L_ / bay)); zs = z0
        if kind == 'home' and o['shop'] and z1 - z0 > 4:                   # shops: a glazed ground floor under a dark band and awnings
            quad(0.0, 1.0, z0, z0 + 3.6, fa(mix(RDK, RED, lit)))
            for i in range(n):
                t0, t1 = (i + 0.12) / n, (i + 0.88) / n; quad(t0, t1, z0 + 0.5, z0 + 2.7, fa(mix(WHITE, BLUSH, 0.3)))
                quad(t0, t1, z0 + 2.7, z0 + 3.1, fa(mix(SAND, WHITE, 0.2)))
            zs = z0 + 3.6
        fl_h = 3.0; k = 0
        for zb in np.arange(zs, z1 - 2.0, fl_h):
            for i in range(n):
                t0, t1 = (i + 0.30) / n, (i + 0.70) / n
                if kind == 'home':
                    quad(t0, t1, zb + 0.95, zb + 2.45, fa(mix(win, WHITE, 0.08)))
                    if (i + k) % 2 == 0:                                   # a balcony under every second window
                        quad((i + 0.16) / n, (i + 0.84) / n, zb + 0.15, zb + 1.0, fa(mix(WHITE, BLUSH, 0.35)), fa(line))
                else: quad(t0, t1, zb + 1.0, zb + 2.3, fa(mix(win, WHITE, 0.25)))
            if kind == 'home': d.line([at(0, zb), at(1, zb)], fill=fa(line) + (120,), width=self.px(0.5))
            k += 1
        if kind == 'home' and not o['shop'] and L_ > 6:                    # doors
            for i in range(0, n, 2): quad((i + 0.42) / n, (i + 0.58) / n, z0, z0 + 2.1, fa(RDK))

    def _roof(self, ring, o):
        d, P = self.d, self.P; z1, kind, fade = o['z1'], o['kind'], o['fade']
        fa = lambda c: mix(c, PAPER, fade) if fade else tuple(c)
        pts = [P(x, y, z1) for x, y in ring]
        if kind == 'ghost': d.polygon(pts, fill=fa(BLUSH) + (90,)); self._dash(pts, fa(ROSE) + (230,), self.px(1.2)); return
        if kind == 'add':
            d.polygon(pts, fill=fa(mix(RED, WHITE, 0.5)) + (200,)); self._dash(pts, fa(RDK) + (255,), self.px(1.1), 6, 4); return
        if kind == 'canopy':
            d.polygon(pts, fill=fa(mix(SAND, WHITE, 0.55)), outline=fa(OLIVE_M), width=self.px(1.0))
            pg = Polygon(ring); c = pg.centroid; r = list(pg.minimum_rotated_rectangle.exterior.coords)
            e = max(((r[i], r[i + 1]) for i in range(4)), key=lambda e: math.dist(e[0], e[1])); n = max(2, int(math.dist(e[0], e[1]) / 4))
            sh = min(((r[i], r[i + 1]) for i in range(4)), key=lambda e: math.dist(e[0], e[1])); vx, vy = sh[1][0] - sh[0][0], sh[1][1] - sh[0][1]
            for i in range(1, n):
                t = i / n; x, y = e[0][0] + (e[1][0] - e[0][0]) * t, e[0][1] + (e[1][1] - e[0][1]) * t
                s_ = LineString([(x - vx * 2, y - vy * 2), (x + vx * 2, y + vy * 2)]).intersection(pg)
                for l in lines(s_): d.line([P(*l.coords[0], z1), P(*l.coords[-1], z1)], fill=fa(OLIVE_M) + (150,), width=self.px(0.6))
            return
        lw, sw, roof, line, win = USE.get(kind, USE['ex'])
        if o.get('gable'):                                                  # a pitched roof: the ridge along the long side
            r = list(Polygon(ring).minimum_rotated_rectangle.exterior.coords)[:4]
            if math.dist(r[0], r[1]) < math.dist(r[1], r[2]): r = r[1:] + r[:1]
            a, b, c, e_ = r; m1 = ((a[0] + e_[0]) / 2, (a[1] + e_[1]) / 2); m2 = ((b[0] + c[0]) / 2, (b[1] + c[1]) / 2); zr = z1 + o['gable']
            planes = [([a, b], [m2, m1]), ([c, e_], [m1, m2])]
            gab = [(a, e_, m1), (b, c, m2)]
            items = [('p', pl) for pl in planes] + [('g', g_) for g_ in gab]
            items.sort(key=lambda it: -self.depth(*np.mean([p for p in (it[1][0] + it[1][1] if it[0] == 'p' else it[1])], axis=0), z1))
            for t, it in items:
                if t == 'p':
                    (p0, p1), (q1, q0) = it; poly = [P(*p0, z1), P(*p1, z1), P(*q1, zr), P(*q0, zr)]
                    nx = (p1[1] - p0[1]); lit_ = 0.55 + 0.45 * max(0, min(1, 0.5 + 0.5 * math.copysign(1, nx)))
                    d.polygon(poly, fill=fa(mix(roof, WHITE, 0.25 * lit_)), outline=fa(line), width=self.px(0.7))
                    if o['detail']:
                        for k in range(1, 6):
                            t_ = k / 6; d.line([P(p0[0] + (q0[0] - p0[0]) * t_, p0[1] + (q0[1] - p0[1]) * t_, z1 + (zr - z1) * t_), P(p1[0] + (q1[0] - p1[0]) * t_, p1[1] + (q1[1] - p1[1]) * t_, z1 + (zr - z1) * t_)], fill=fa(line) + (90,), width=self.px(0.4))
                else:
                    p0, p1, m = it; d.polygon([P(*p0, z1), P(*p1, z1), P(*m, zr)], fill=fa(lw), outline=fa(line), width=self.px(0.7))
            return
        d.polygon(pts, fill=fa(roof), outline=fa(line), width=self.px(0.8))
        if not o['detail']: return
        pg = Polygon(ring)
        if kind in ('home', 'ex', 'school'):                               # a parapet
            inner = pg.buffer(-0.7, join_style=2)
            for q in polys(inner): d.line([P(x, y, z1) for x, y in q.exterior.coords], fill=fa(line) + (130 if kind != 'ex' else 90,), width=self.px(0.5))
        if kind in ('school', 'school_hall'):                              # skylights across the roof
            r = list(pg.minimum_rotated_rectangle.exterior.coords); e = max(((r[i], r[i + 1]) for i in range(4)), key=lambda e: math.dist(e[0], e[1]))
            sh = min(((r[i], r[i + 1]) for i in range(4)), key=lambda e: math.dist(e[0], e[1])); vx, vy = sh[1][0] - sh[0][0], sh[1][1] - sh[0][1]
            n = max(2, int(math.dist(e[0], e[1]) / 5))
            for i in range(1, n):
                t = i / n; x, y = e[0][0] + (e[1][0] - e[0][0]) * t, e[0][1] + (e[1][1] - e[0][1]) * t
                s_ = LineString([(x - vx, y - vy), (x + vx * 2, y + vy * 2)]).intersection(pg.buffer(-1.5))
                for l in lines(s_): d.line([P(*l.coords[0], z1), P(*l.coords[-1], z1)], fill=fa(WHITE), width=self.px(1.6)); d.line([P(*l.coords[0], z1), P(*l.coords[-1], z1)], fill=fa(line) + (120,), width=self.px(0.4))

    def flush(self, shadow=0.26):
        # shadows of everything queued so far, then the things themselves, far to near
        if self.casters:
            sh = Image.new('L', self.big.size, 0); sd = ImageDraw.Draw(sh)
            for q, h, k in self.casters:
                t = (self.sun[0] * h, self.sun[1] * h); ring = list(q.exterior.coords); a_ = int(255 * k)
                sd.polygon([self.P(x + t[0], y + t[1], 0) for x, y in ring], fill=a_)
                for a, b in zip(ring, ring[1:]): sd.polygon([self.P(*a, 0), self.P(*b, 0), self.P(b[0] + t[0], b[1] + t[1], 0), self.P(a[0] + t[0], a[1] + t[1], 0)], fill=a_)
            for kind, dep, t in self.q:
                if kind == 'tree':
                    x, y, r, tone, fade = t; hc = 3.1 * r - r; o = (self.sun[0] * hc, self.sun[1] * hc); a_ = int(170 * (1 - 0.6 * fade))
                    sd.polygon([self.P(x + o[0] + r * 0.95 * math.cos(k_), y + o[1] + r * 0.95 * math.sin(k_), 0) for k_ in np.linspace(0, 2 * math.pi, 22)], fill=a_)
            sh = sh.filter(ImageFilter.GaussianBlur(2.2 * self.ss))
            self.big.paste((84, 78, 74), (0, 0), sh.point(lambda v: int(v * shadow))); self.d = ImageDraw.Draw(self.big, 'RGBA')
        faces = []
        for kind, dep, o in self.q:
            if kind != 'solid': faces.append((dep, kind, o, None, 0)); continue
            ring = list(o['g'].exterior.coords)
            if Polygon(ring).exterior.is_ccw: ring = ring[::-1]
            for a, b in zip(ring, ring[1:]):
                dx, dy = b[0] - a[0], b[1] - a[1]; ln = math.hypot(dx, dy)
                if ln < 0.05: continue
                nx, ny = -dy / ln, dx / ln
                if self.faces_away(nx, ny, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2): continue
                lit = max(0.0, min(1.0, 0.15 + 0.85 * (nx * self.L[0] + ny * self.L[1])))
                faces.append((self.depth((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (o['z0'] + o['z1']) / 2), 'wall', o, (a, b), lit))
            c = Polygon(ring).centroid; faces.append((self.depth(c.x, c.y, o['z1']) - 0.05, 'roof', o, ring, 1))
            if o['kind'] == 'canopy':
                for x, y in list(o['g'].minimum_rotated_rectangle.buffer(-0.8, join_style=2).exterior.coords)[:-1]: faces.append((self.depth(x, y, 0) + 0.2, 'post', (x, y, o['z1'] - 0.5, mix(OLIVE_M, PAPER, o['fade']), 1.3, 0.0), None, 0))
        for dep, typ, o, geo, lit in sorted(faces, key=lambda f: -f[0]):
            if typ == 'wall': self._wall(geo[0], geo[1], o, lit)
            elif typ == 'roof': self._roof(geo, o)
            elif typ == 'tree':
                x, y, r, tone, fade = o; bx, by = self.P(x, y, 0)
                hp = max(8, int(round(3.1 * r * self.ce * self.s * self.scale_at(x, y) * self.ss / 4.0)) * 4)
                seed = int(abs(x * 7.13 + y * 3.71)) % 12; shape = tree_sprite.SHAPES[seed % 3]; key = (seed, shape, hp, round(fade, 2), tone)
                if key not in self._trees: self._trees[key] = tree_sprite.make_tree(hp, seed, tone=tone, fade=fade, shape=shape)
                spr, (ax, ay) = self._trees[key]; self.big.paste(spr, (int(round(bx - ax)), int(round(by - ay))), spr); self.d = ImageDraw.Draw(self.big, 'RGBA')
            elif typ == 'person':
                x, y, col, fade = o; col = mix(col, PAPER, fade); bx, by = self.P(x, y, 0); hx, hy = self.P(x, y, 1.75); hp = by - hy; w_ = max(self.ss * 1.6, hp * 0.26)
                self.d.ellipse([bx - w_ * 0.42, hy, bx + w_ * 0.42, hy + w_ * 0.84], fill=col)
                self.d.polygon([(bx - w_ * 0.5, hy + w_ * 0.95), (bx + w_ * 0.5, hy + w_ * 0.95), (bx + w_ * 0.36, by - hp * 0.42), (bx - w_ * 0.36, by - hp * 0.42)], fill=col)
                self.d.line([(bx - w_ * 0.18, by - hp * 0.42), (bx - w_ * 0.3, by)], fill=col, width=max(1, int(w_ * 0.28))); self.d.line([(bx + w_ * 0.18, by - hp * 0.42), (bx + w_ * 0.3, by)], fill=col, width=max(1, int(w_ * 0.28)))
            elif typ == 'post':
                x, y, h, col, w, knob = o; self.d.line([self.P(x, y, 0), self.P(x, y, h)], fill=tuple(col), width=self.px(w))
                if knob: tx, ty = self.P(x, y, h); r = knob * self.ss; self.d.ellipse([tx - r, ty - r, tx + r, ty + r], fill=tuple(col))
        self.q, self.casters = [], []

    # ---- graphic gestures
    def arrow(self, pts, col=RED, w0=6.0, w1=20.0, z=0.3, a0=70, a1=230, head=1.25, n=70):
        L_ = LineString([self.P(x, y, z) for x, y in pts])
        if L_.length < 20: return None
        sm = [L_.interpolate(t) for t in np.linspace(0, L_.length, n)]; left, right = [], []
        for i, p in enumerate(sm):
            q, o = sm[min(i + 1, n - 1)], sm[max(i - 1, 0)]; tx, ty = q.x - o.x, q.y - o.y; nn = math.hypot(tx, ty) or 1; nx, ny = -ty / nn, tx / nn
            w_ = (w0 + (w1 - w0) * i / (n - 1)) * self.ss; left.append((p.x + nx * w_ / 2, p.y + ny * w_ / 2)); right.append((p.x - nx * w_ / 2, p.y - ny * w_ / 2))
        for i in range(0, n - 6, 2): self.d.polygon([left[i], left[i + 2], right[i + 2], right[i]], fill=tuple(col) + (int(a0 + (a1 - a0) * i / n),))
        e, b4 = sm[-1], sm[-6]; tx, ty = e.x - b4.x, e.y - b4.y; nn = math.hypot(tx, ty) or 1; ux, uy = tx / nn, ty / nn; nx, ny = -uy, ux; wh = w1 * self.ss * head
        self.d.polygon([(e.x + ux * wh * 0.7, e.y + uy * wh * 0.7), (b4.x + nx * wh, b4.y + ny * wh), (b4.x - nx * wh, b4.y - ny * wh)], fill=tuple(col) + (min(255, a1 + 20),))
        return sm

    # ---- final-size layer: text, tags
    def finish(self):
        self.img = self.big.resize((self.W, self.H), Image.LANCZOS); self.df = ImageDraw.Draw(self.img, 'RGBA'); return self.img
    def ground_text(self, text, p0, p1, size, col=G5, halo=PAPER, z=0.0, weight='b', spacing=0.0, dy=0.0):
        a, b = self.Pf(*p0, z), self.Pf(*p1, z); ang = math.degrees(math.atan2(-(b[1] - a[1]), b[0] - a[0]))
        if ang > 90: ang -= 180
        if ang < -90: ang += 180
        f = fnt(weight, size); tw = int(sum(self.df.textlength(ch, font=f) for ch in text) + spacing * size * (len(text) - 1)) + 24
        t = Image.new('RGBA', (tw, int(size * 1.9)), (0, 0, 0, 0)); td = ImageDraw.Draw(t); x = 12
        for ch in text:
            td.text((x, size * 0.95), ch, font=f, fill=tuple(col) + (255,), anchor='lm', stroke_width=max(2, int(size / 7)) if halo else 0, stroke_fill=(tuple(halo) + (255,)) if halo else None); x += td.textlength(ch, font=f) + spacing * size
        t = t.rotate(ang, expand=True, resample=Image.BICUBIC); mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + dy
        self.img.paste(t, (int(mx - t.width / 2), int(my - t.height / 2)), t); self.df = ImageDraw.Draw(self.img, 'RGBA')
    def tag(self, xyz, title, sub=None, icon=None, side='top', dark=False, col=RED):
        self.tags.append((self.Pf(*xyz), title, sub, icon, side, dark, col))
    def vignette(self, margin=46, blur=30):
        """fade the finished picture into the paper at its edges (a diagram floating on the sheet)"""
        m = Image.new('L', self.img.size, 0); ImageDraw.Draw(m).rounded_rectangle([margin, margin, self.W - margin, self.H - margin], radius=margin, fill=255)
        m = m.filter(ImageFilter.GaussianBlur(blur)); self.img = Image.composite(self.img, Image.new('RGB', self.img.size, PAPER), m); self.df = ImageDraw.Draw(self.img, 'RGBA')
    def draw_tags(self, top_y, bottom_y, size=27, xmin=40, xmax=None, row=None, inward=False, plain=False):
        """tag boxes in rows on straight leaders. top rows end at top_y and stack upward, bottom rows start at bottom_y and stack
        downward; inward=True (small panels): top rows start at top_y and stack downward, bottom rows end at bottom_y and stack upward"""
        xmax = xmax or self.W - 40; d = self.df; f, f2 = fnt('b', size), fnt('r', size * 0.8); placed = []
        for side in ('top', 'bottom'):
            for (x, y), title, sub, ic, sd, dark, col in sorted([t for t in self.tags if t[4] == side], key=lambda t: t[0][0]):
                if plain: ic = None                                                 # plain labels: no box, no icon
                tw = max(d.textlength(title, font=f), d.textlength(sub, font=f2) if sub else 0) + 30 + ((size * 1.7) if ic else 0)
                th = size * (1.9 if not sub else 2.95); x0 = min(max(xmin, x - tw / 2), xmax - tw); step = row or (th + 10)
                for k in range(16):
                    if inward: ty = (top_y + k * step) if side == 'top' else (bottom_y - k * step - th)
                    else: ty = (top_y - k * step - th) if side == 'top' else (bottom_y + k * step)
                    r = (x0, ty, x0 + tw, ty + th)
                    if all(r[2] < p[0] - 14 or r[0] > p[2] + 14 or r[3] < p[1] - 8 or r[1] > p[3] + 8 for p in placed): break
                placed.append(r); lx = min(max(x, r[0] + 12), r[2] - 12)
                if plain:
                    d.line([(x, y), (lx, r[3] if side == 'top' else r[1])], fill=G5, width=2); d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=G6)
                    tc = RED if dark else DARK; cx_ = (r[0] + r[2]) / 2
                    d.text((cx_, r[1] + size * 0.95), title, font=f, fill=tc, anchor='mm', stroke_width=5, stroke_fill=WHITE)
                    if sub: d.text((cx_, r[1] + size * 2.05), sub, font=f2, fill=G6, anchor='mm', stroke_width=5, stroke_fill=WHITE)
                    continue
                d.line([(x, y), (lx, r[3] if side == 'top' else r[1])], fill=DARK, width=2); d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=DARK)
                d.rounded_rectangle(r, radius=7, fill=DARK if dark else WHITE, outline=DARK, width=2); tx = r[0] + 15
                if ic: icon(d, r[0] + 10 + size * 0.75, r[1] + th / 2, size * 0.72, ic, col); tx += size * 1.7
                d.text((tx, r[1] + size * 0.95), title, font=f, fill=WHITE if dark else DARK, anchor='lm')
                if sub: d.text((tx, r[1] + size * 2.05), sub, font=f2, fill=(230, 230, 230) if dark else G6, anchor='lm')
        self.tags = []


def icon(d, cx, cy, r, kind, col=RED):
    """a pictogram in a disc"""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col, outline=WHITE, width=2); w = WHITE; k = r * 0.55; lw = max(2, int(r / 7))
    if kind == 'home': d.polygon([(cx - k, cy + k * 0.8), (cx - k, cy - k * 0.1), (cx, cy - k * 0.9), (cx + k, cy - k * 0.1), (cx + k, cy + k * 0.8)], outline=w, width=lw)
    elif kind == 'market': d.rectangle([cx - k, cy - k * 0.1, cx + k, cy + k * 0.8], outline=w, width=lw); d.polygon([(cx - k * 1.1, cy - k * 0.1), (cx - k * 0.8, cy - k * 0.8), (cx + k * 0.8, cy - k * 0.8), (cx + k * 1.1, cy - k * 0.1)], outline=w, width=lw)
    elif kind == 'school': d.polygon([(cx - k * 1.1, cy - k * 0.2), (cx, cy - k * 0.85), (cx + k * 1.1, cy - k * 0.2), (cx, cy + k * 0.35)], outline=w, width=lw); d.line([(cx - k * 0.55, cy + k * 0.1), (cx - k * 0.55, cy + k * 0.75), (cx + k * 0.55, cy + k * 0.75), (cx + k * 0.55, cy + k * 0.1)], fill=w, width=lw)
    elif kind == 'tree': d.ellipse([cx - k * 0.7, cy - k, cx + k * 0.7, cy + k * 0.3], outline=w, width=lw); d.line([(cx, cy + k * 0.3), (cx, cy + k)], fill=w, width=lw)
    elif kind == 'walk': d.ellipse([cx - k * 0.22, cy - k, cx + k * 0.22, cy - k * 0.56], fill=w); d.line([(cx, cy - k * 0.5), (cx, cy + k * 0.2), (cx - k * 0.4, cy + k)], fill=w, width=lw); d.line([(cx, cy + k * 0.2), (cx + k * 0.4, cy + k)], fill=w, width=lw); d.line([(cx - k * 0.5, cy - k * 0.1), (cx + k * 0.5, cy - k * 0.25)], fill=w, width=lw)
    elif kind == 'square': d.rectangle([cx - k * 0.8, cy - k * 0.8, cx + k * 0.8, cy + k * 0.8], outline=w, width=lw); d.line([(cx, cy - k * 0.8), (cx, cy + k * 0.8)], fill=w, width=max(1, lw - 1)); d.line([(cx - k * 0.8, cy), (cx + k * 0.8, cy)], fill=w, width=max(1, lw - 1))
    elif kind == 'metro': d.rounded_rectangle([cx - k * 0.7, cy - k, cx + k * 0.7, cy + k * 0.55], radius=k * 0.3, outline=w, width=lw); d.line([(cx - k * 0.7, cy - k * 0.2), (cx + k * 0.7, cy - k * 0.2)], fill=w, width=max(1, lw - 1)); d.line([(cx - k * 0.5, cy + k), (cx - k * 0.25, cy + k * 0.55)], fill=w, width=lw); d.line([(cx + k * 0.5, cy + k), (cx + k * 0.25, cy + k * 0.55)], fill=w, width=lw)
    elif kind == 'bus': d.rounded_rectangle([cx - k * 0.85, cy - k * 0.7, cx + k * 0.85, cy + k * 0.5], radius=k * 0.2, outline=w, width=lw); d.ellipse([cx - k * 0.6, cy + k * 0.4, cx - k * 0.2, cy + k * 0.8], fill=w); d.ellipse([cx + k * 0.2, cy + k * 0.4, cx + k * 0.6, cy + k * 0.8], fill=w)
    elif kind == 'bike': d.ellipse([cx - k, cy - k * 0.1, cx - k * 0.15, cy + k * 0.75], outline=w, width=lw); d.ellipse([cx + k * 0.15, cy - k * 0.1, cx + k, cy + k * 0.75], outline=w, width=lw); d.line([(cx - k * 0.58, cy + k * 0.32), (cx - k * 0.1, cy - k * 0.5), (cx + k * 0.58, cy + k * 0.32)], fill=w, width=lw)
    elif kind == 'plus': d.line([(cx - k * 0.8, cy), (cx + k * 0.8, cy)], fill=w, width=lw + 1); d.line([(cx, cy - k * 0.8), (cx, cy + k * 0.8)], fill=w, width=lw + 1)
    elif kind == 'fence': [d.line([(cx - k + i * k * 0.66, cy - k * 0.7), (cx - k + i * k * 0.66, cy + k * 0.7)], fill=w, width=lw) for i in range(4)]; d.line([(cx - k, cy - k * 0.2), (cx + k, cy - k * 0.2)], fill=w, width=lw)
    elif kind == 'plane': d.line([(cx - k, cy), (cx + k, cy)], fill=w, width=lw); d.line([(cx - k * 0.2, cy - k * 0.8), (cx + k * 0.1, cy), (cx - k * 0.2, cy + k * 0.8)], fill=w, width=lw)
    elif kind == 'water': d.polygon([(cx, cy - k), (cx + k * 0.62, cy + k * 0.25), (cx, cy + k * 0.85), (cx - k * 0.62, cy + k * 0.25)], outline=w, width=lw)
    elif kind == 'up': d.line([(cx, cy + k * 0.8), (cx, cy - k * 0.6)], fill=w, width=lw + 1); d.line([(cx - k * 0.55, cy - k * 0.1), (cx, cy - k * 0.8), (cx + k * 0.55, cy - k * 0.1)], fill=w, width=lw + 1)
