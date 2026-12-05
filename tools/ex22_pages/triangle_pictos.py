"""Exercise 2.2 · the small drawings inside the round callouts of the triangle programme sheet.
Eight pictograms in the graphic language of the owner's reference (flat pastel fills, white fronts with fine dark-grey lines, green
roof strips, round trees on thin stems, small solid figures in one dark colour, a thin ground line) — the language and the colours
only (triangle_style.REF, measured from the reference); every drawing here is ours.

    picto(name, w=400, h=230, ss=4) -> PIL.Image (RGBA, w×h, transparent)      NAMES · CAPTIONS · RING (a ring colour per callout)
    python3 triangle_pictos.py <outdir>   → pictos_bubbles.png, pictos_blind.png, pictos_big.png (contact sheets)

Everything is drawn in units (the 400×230 picture shows the middle 348×200 of them, Z = 1.15 px per unit, so that figures and lines
are as large as the box allows) on a canvas ss× larger, then reduced with LANCZOS.
One hand: the same line weights (LW, LF; nothing under LMIN), figure colour (FIG), body height (HP — a little lower than a door and
than a storey), tree, ground line and surface strip in all eight.
Not part of the site or of the tests."""
import math, os, random, sys
from PIL import Image, ImageDraw
from triangle_style import REF, mix

W0, H0 = 400, 230                     # the picture
Z = 1.15                              # px per drawing unit: a composition may be 337 × 189 units at most
R = REF
WHITE = (255, 255, 255)
LINE = R['line']                      # fine lines: outlines, floors, window bays, the ground line
FIG = R['water_d']                    # people, bicycles, cars, benches: one dark colour
LW, LF, LMIN = 1.7, 1.25, 1.0         # line weights in units: outline / fine / the thinnest allowed (× Z: 1.95 / 1.45 / 1.15 px)
HP = 36.0                             # the height of a standing adult (41 px)
FH, GF, ROOF = 40.0, 54.0, 6.5        # a floor of flats, a shop floor, the green roof strip
SOIL = 6.0                            # the flat strip of surface colour under the ground line
TREE, TREE_B = mix(R['sage'], R['roof'], 0.42), mix(R['sage'], WHITE, 0.30)      # a tree's head: in front / behind
STEM = mix(R['roof_d'], R['line'], 0.40)
GRASS, PAVE, ROAD = R['sage'], R['beige_d'], R['ctx_edge']
RUN, CYCLE = R['terra'], mix(R['teal_m'], R['water'], 0.5)                       # the surfaces are pale; only figures are dark
PANE = mix(R['teal'], WHITE, 0.45)    # window glass
SHOPW = mix(R['beige'], WHITE, 0.45)  # shop windows

NAMES = ['tracks', 'seats', 'shops', 'homes', 'school', 'entrances', 'bridges', 'avenue']
CAPTIONS = {
    'tracks': 'A running track and a cycle track along the whole river',
    'seats': 'Seats and terraces that look onto the river and the fields',
    'shops': 'Shops, cafés and public rooms; flats above',
    'homes': 'Apartment buildings round shared gardens',
    'school': 'A school with its yard and a sport court',
    'entrances': 'Entrances and exits: Los Llanos streets continue into the quarter',   # shortened: the longer wording touched the ring
    'bridges': 'New footbridges to the far bank and the fields',
    'avenue': 'A main avenue with trees; cars on a simple loop',
}
RING = {'tracks': R['terra'], 'seats': R['khaki'], 'shops': R['orange'], 'homes': R['roof'], 'school': R['red_soft'],
        'entrances': R['teal_m'], 'bridges': R['water'], 'avenue': R['terra_d']}


# ------------------------------------------------------------------------------------------------ the pen
class Pen:
    """draws in picture units on a canvas ss× (and w/400×) larger; flat opaque shapes only"""
    def __init__(self, w, h, ss, like=None):
        if like is not None: self.size, self.s, self.ox, self.oy = like.size, like.s, like.ox, like.oy; big = like.im.size
        else:
            k = min(w / W0, h / H0) * Z; self.size = (int(w), int(h)); self.s = k * ss
            self.ox, self.oy = (w - W0 * k) * ss / 2, (h - H0 * k) * ss / 2; big = (int(w * ss), int(h * ss))
        self.im = Image.new('RGBA', big, (255, 255, 255, 0)); self.d = ImageDraw.Draw(self.im)

    def p(self, q): return (self.ox + q[0] * self.s, self.oy + q[1] * self.s)
    @staticmethod
    def c(col): return tuple(col[:3]) + (255,)

    def poly(self, pts, fill): self.d.polygon([self.p(q) for q in pts], fill=self.c(fill))

    def rect(self, x0, y0, x1, y1, fill=None, line=None, w=LW):
        x0, x1 = min(x0, x1), max(x0, x1); y0, y1 = min(y0, y1), max(y0, y1)
        if fill is not None: self.d.rectangle([self.p((x0, y0)), self.p((x1, y1))], fill=self.c(fill))
        if line is not None: self.line([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], line, w)

    def rrect(self, x0, y0, x1, y1, r, fill):
        self.d.rounded_rectangle([self.p((x0, y0)), self.p((x1, y1))], radius=r * self.s, fill=self.c(fill))

    def disc(self, c, r, fill, ry=None):
        x, y = self.p(c); rx = r * self.s; ry = rx if ry is None else ry * self.s
        self.d.ellipse([x - rx, y - ry, x + rx, y + ry], fill=self.c(fill))

    def ring(self, c, r, col, w=LW):
        x, y = self.p(c); ro = (r + w / 2) * self.s
        self.d.ellipse([x - ro, y - ro, x + ro, y + ro], outline=self.c(col), width=max(1, int(round(w * self.s))))

    def line(self, pts, col, w=LW, cap=True):
        """a polyline with round joints (and round ends)"""
        P = [self.p(q) for q in pts]; hw = w * self.s / 2; c = self.c(col)
        for a, b in zip(P, P[1:]):
            dx, dy = b[0] - a[0], b[1] - a[1]; n = math.hypot(dx, dy)
            if n < 1e-6: continue
            nx, ny = -dy / n * hw, dx / n * hw
            self.d.polygon([(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny)], fill=c)
        for i, q in enumerate(P):
            if cap or 0 < i < len(P) - 1: self.d.ellipse([q[0] - hw, q[1] - hw, q[0] + hw, q[1] + hw], fill=c)

    def dash(self, a, b, col, w=LF, on=4.0, off=3.0, start=0.0):
        L = math.dist(a, b); t = start
        if L < 1e-6: return
        ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        while t < L - 0.5:
            e = min(L, t + on); self.line([(a[0] + ux * t, a[1] + uy * t), (a[0] + ux * e, a[1] + uy * e)], col, w); t += on + off

    def dashes(self, pts, col, w=LF, on=4.0, off=3.0):
        """a dashed line along a curve"""
        acc = 0.0; draw = True; cur = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            L = math.dist(a, b); t = 0.0
            while L - t > 1e-9:
                lim = on if draw else off; step = min(L - t, lim - acc); t += step; acc += step
                q = (a[0] + (b[0] - a[0]) * t / L, a[1] + (b[1] - a[1]) * t / L)
                if draw: cur.append(q)
                if acc >= lim - 1e-9:
                    if draw and len(cur) > 1: self.line(cur, col, w)
                    draw = not draw; acc = 0.0; cur = [q]
        if draw and len(cur) > 1: self.line(cur, col, w)

    def bar(self, a, b, ra, rb, fill):
        """a limb: a round bar from a (radius ra) to b (radius rb)"""
        A, B = self.p(a), self.p(b); ra *= self.s; rb *= self.s; c = self.c(fill)
        dx, dy = B[0] - A[0], B[1] - A[1]; n = math.hypot(dx, dy)
        if n > abs(ra - rb) + 1e-6:
            ux, uy = dx / n, dy / n; sn = (ra - rb) / n; cs = math.sqrt(max(0.0, 1 - sn * sn))
            l = (sn * ux - cs * uy, sn * uy + cs * ux); r_ = (sn * ux + cs * uy, sn * uy - cs * ux)
            self.d.polygon([(A[0] + ra * l[0], A[1] + ra * l[1]), (B[0] + rb * l[0], B[1] + rb * l[1]),
                            (B[0] + rb * r_[0], B[1] + rb * r_[1]), (A[0] + ra * r_[0], A[1] + ra * r_[1])], fill=c)
        self.d.ellipse([A[0] - ra, A[1] - ra, A[0] + ra, A[1] + ra], fill=c); self.d.ellipse([B[0] - rb, B[1] - rb, B[0] + rb, B[1] + rb], fill=c)

    def layer(self): return Pen(0, 0, 0, like=self)

    def paste(self, layer, mask):
        """lay another pen's drawing on this one, only where the mask pen has drawn"""
        self.im.paste(layer.im, (0, 0), Image.composite(layer.im, Image.new('RGBA', self.im.size, (0, 0, 0, 0)), mask.im).split()[3])
        self.d = ImageDraw.Draw(self.im)

    def done(self): return self.im.resize(self.size, Image.LANCZOS)


def _smooth(pts, n=2, closed=True):
    for _ in range(n):
        out = []; m = len(pts)
        for i in range(m if closed else m - 1):
            a, b = pts[i], pts[(i + 1) % m]
            out += [(a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25), (a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75)]
        pts = out if closed else [pts[0]] + out + [pts[-1]]
    return pts


def _T(x, y, H, d=1, a=0.0):
    """body units (forward, up; 1 = H) → the picture; d = +1 looks to the right, a = the slope of the ground under it (radians)"""
    ca, sa = math.cos(a), math.sin(a)
    def T(q):
        lx, ly = d * q[0] * H, -q[1] * H
        return (x + lx * ca + ly * sa, y - lx * sa + ly * ca)
    return T


# ------------------------------------------------------------------------------------------------ people
# joints in body heights: x forward, y up from the sole (seated: from the seat). legs: (knee, ankle, toe) · arms: (elbow, hand)
POSES = {
    'walk': dict(hip=(0, .52), neck=(.02, .74), sho=(.02, .765), head=(.04, .912),
                 legs=[((.105, .29), (.19, .05), (.265, .024)), ((-.07, .29), (-.20, .09), (-.15, .024))],
                 arms=[((.09, .61), (.175, .50)), ((-.06, .605), (-.135, .48))]),
    'stand': dict(hip=(0, .52), neck=(.0, .74), sho=(.0, .765), head=(.01, .912),
                  legs=[((.03, .28), (.035, .045), (.105, .024)), ((-.03, .28), (-.045, .045), (.025, .024))],
                  arms=[((.035, .61), (.065, .47)), ((-.04, .61), (-.035, .46))]),
    'run': dict(hip=(0, .52), neck=(.095, .73), sho=(.10, .75), head=(.17, .885),
                legs=[((.225, .455), (.155, .24), (.225, .20)), ((-.13, .335), (-.275, .125), (-.25, .026))],
                arms=[((.21, .61), (.31, .705)), ((-.03, .625), (-.15, .665))]),
    'sit': dict(hip=(0, .055), neck=(-.03, .27), sho=(-.03, .295), head=(-.015, .46),
                legs=[((.235, .07), (.25, -.20), (.325, -.235)), ((.22, .06), (.285, -.195), (.36, -.235))],
                arms=[((.045, .165), (.165, .125))]),
    'sit_back': dict(hip=(0, .055), neck=(-.075, .26), sho=(-.075, .285), head=(-.085, .45),
                     legs=[((.235, .07), (.27, -.195), (.345, -.235)), ((.22, .06), (.31, -.185), (.385, -.228))],
                     arms=[((-.15, .16), (-.17, .02)), ((.03, .165), (.15, .12))]),
    'sit_point': dict(hip=(0, .055), neck=(-.02, .27), sho=(-.02, .295), head=(.0, .46),
                      legs=[((.235, .07), (.25, -.20), (.325, -.235)), ((.22, .06), (.285, -.195), (.36, -.235))],
                      arms=[((.13, .31), (.275, .375)), ((.04, .165), (.16, .12))]),
    'play': dict(hip=(0, .50), neck=(.04, .715), sho=(.04, .735), head=(.07, .885),
                 legs=[((.17, .365), (.275, .17), (.35, .20)), ((-.06, .27), (-.135, .05), (-.07, .024))],
                 arms=[((.155, .70), (.26, .78)), ((-.085, .66), (-.19, .73))]),
    'shoot': dict(hip=(0, .51), neck=(.015, .725), sho=(.015, .745), head=(-.005, .895),
                  legs=[((.055, .28), (.02, .05), (.09, .024)), ((-.04, .28), (-.085, .05), (-.015, .024))],
                  arms=[((.13, .85), (.17, 1.0)), ((.09, .87), (.115, 1.02))]),
    'cheer': dict(hip=(0, .51), neck=(.0, .725), sho=(.0, .745), head=(.0, .895),
                  legs=[((.06, .27), (.09, .04), (.15, .024)), ((-.05, .27), (-.09, .04), (-.03, .024))],
                  arms=[((.12, .83), (.20, .97)), ((-.12, .83), (-.20, .97))]),
}


def person(pen, x, y, pose='walk', H=HP, d=1, a=0.0, hr=.088, k=1.0, col=FIG, pack=False):
    """a small solid figure; (x, y) = the point on the ground under the hips (seated: on the seat)"""
    J = POSES[pose] if isinstance(pose, str) else pose; T = _T(x, y, H, d, a)
    b = lambda p, q, r0, r1: pen.bar(T(p), T(q), r0 * H * k, r1 * H * k, col)
    if pack: pen.bar(T((-.105, .715)), T((-.115, .575)), .072 * H, .066 * H, R['orange'])      # a school bag on the back
    b(J['neck'], J['hip'], .084, .068)
    for kn, an, to in J['legs']: b(J['hip'], kn, .056, .047); b(kn, an, .047, .034); b(an, to, .033, .027)
    for el, ha in J['arms']: b(J['sho'], el, .041, .034); b(el, ha, .034, .030)
    pen.disc(T(J['head']), hr * H, col)
    return T


def child(pen, x, y, pose='play', d=1, H=HP * .75, pack=False): return person(pen, x, y, pose, H, d, hr=.105, k=1.12, pack=pack)


def cyclist(pen, x, y, H=HP, d=1, a=0.0, col=FIG):
    """two wheels, a frame, a rider bent over the bars; (x, y) = the ground between the wheels"""
    T = _T(x, y, H, d, a); rw = .205; Rr, Fr = (-.31, rw), (.31, rw)
    BB, S, Ht, Hb = (-.03, .185), (-.135, .53), (.20, .535), (.215, .47)
    for hub in (Rr, Fr): pen.ring(T(hub), rw * H - 0.8, col, 1.6); pen.disc(T(hub), 1.15, col)
    ln = lambda *q, w=1.4: pen.line([T(v) for v in q], col, w)
    ln(Rr, BB, S, Ht); ln(BB, Hb); ln(Rr, S); ln(Ht, Hb, Fr); ln(Ht, (.195, .605), (.25, .615), w=1.6)
    pen.bar(T((-.185, .555)), T((-.085, .555)), .017 * H, .017 * H, col)                       # the saddle
    ln(BB, (-.045, .095)); ln((-.08, .09), (.01, .09), w=1.7)                                   # a crank and a pedal
    J = dict(hip=(-.125, .60), neck=(.06, .79), sho=(.075, .805), head=(.165, .905),
             legs=[((.0, .40), (-.05, .135), (.025, .11)), ((.085, .49), (.04, .285), (.11, .27))], arms=[((.17, .705), (.245, .625))])
    person(pen, x, y, J, H, d, a, col=col)


def car(pen, x, y, L=66.0, d=1, col=FIG):
    """a small car from the side; (x, y) = the ground under its middle"""
    T = lambda q: (x + d * (q[0] - .5) * L, y - q[1] * L)
    body = [(.02, .085), (.0, .14), (.0, .235), (.03, .285), (.075, .30), (.15, .405), (.215, .425), (.50, .425), (.565, .41), (.70, .295),
            (.90, .265), (.975, .235), (1.0, .17), (.995, .105), (.975, .085)]
    pen.poly([T(q) for q in _smooth(body, 2)], col)
    pen.poly([T(q) for q in _smooth([(.175, .385), (.335, .39), (.335, .30), (.115, .30)], 1)], WHITE)
    pen.poly([T(q) for q in _smooth([(.365, .39), (.50, .39), (.55, .38), (.65, .30), (.365, .30)], 1)], WHITE)
    for wx in (.20, .79):
        pen.disc(T((wx, .083)), .107 * L, WHITE); pen.disc(T((wx, .083)), .083 * L, col); pen.disc(T((wx, .083)), .03 * L, WHITE)


def bench(pen, x, y, H=HP, d=1, col=FIG, light=False):
    """a bench (or, light, a café chair) from the side; d = the way its sitter looks. Returns the seat's point for person(…, 'sit')"""
    T = _T(x, y, H, d); t = .019 if light else .026; sh = .262
    pen.bar(T((-.12, sh - t)), T((.15, sh - t)), t * H, t * H, col)
    pen.bar(T((-.125, sh)), T((-.175, .53)), t * H, t * H * .9, col)
    for a, b in (((-.09, sh - t), (-.115, .012)), ((.12, sh - t), (.135, .012))): pen.bar(T(a), T(b), t * H * .8, t * H * .7, col)
    return T((-.02, sh))


def table(pen, x, y, H=HP, col=FIG):
    T = _T(x, y, H); t = .019 * H
    pen.bar(T((-.19, .43)), T((.19, .43)), t, t, col); pen.bar(T((0, .43)), T((0, .02)), t * .9, t * .9, col); pen.bar(T((-.10, .015)), T((.10, .015)), t * .8, t * .8, col)


def parasol(pen, x, y, H=HP, col=None, pole=FIG):
    col = R['red'] if col is None else col; T = _T(x, y, H)
    pen.line([T((0, .43)), T((0, 1.40))], pole, 1.4)
    n = 4; w = .80; y0 = 1.17; pts = [T((0, 1.47))]
    for i in range(n * 8 + 1):
        t = i / (n * 8); pts.append(T((w - 2 * w * t, y0 - .035 * abs(math.sin(math.pi * n * t)))))
    pen.poly(pts, col)


# ------------------------------------------------------------------------------------------------ green, fields, water, ground
def tree(pen, x, y, r=28.0, trunk=46.0, back=False):
    """a round head on a thin stem (a clear trunk taller than a person); the stem forks inside the head"""
    cy = y - trunk - r; col = TREE_B if back else TREE; st = mix(STEM, WHITE, 0.35) if back else STEM
    pen.disc((x, cy), r, col)
    pen.line([(x, y), (x, cy - r * .05)], st, 1.8)
    pen.line([(x, cy + r * .50), (x - r * .36, cy + r * .08)], st, 1.4); pen.line([(x, cy + r * .24), (x + r * .32, cy - r * .16)], st, 1.4)


def fields(pen, x0, x1, y, h=34.0, sun=True):
    """the fields of the far bank: flat stripes of crops that run away from the bank to the horizon; our own sun — a plain half
    disc that sets behind them, no rays"""
    w = x1 - x0; ins = w * .13; top = y - h; xm = (x0 + x1) / 2; vp = (xm, y - h * (w / 2) / ins)
    if sun: pen.disc((xm + w * .10, top), 11.0, R['orange'])
    mask = pen.layer(); mask.poly([(x0, y), (x1, y), (x1 - ins, top), (x0 + ins, top)], WHITE); lay = pen.layer()
    sg = mix(R['sage'], R['roof'], .30); wheat = mix(R['khaki'], R['beige'], .30)
    cols = [sg, R['beige_d'], wheat, R['sage'], R['beige_d'], sg, wheat]
    for i, c in enumerate(cols): lay.poly([(x0 + w * i / len(cols), y + 2), (x0 + w * (i + 1) / len(cols), y + 2), vp], c)
    pen.paste(lay, mask)


def waves(pen, x0, x1, y, col=None, amp=1.3, wl=15.0, w=1.4):
    col = R['teal'] if col is None else col; n = max(4, int((x1 - x0) / 1.5))
    pen.line([(x0 + (x1 - x0) * i / n, y + amp * math.sin(2 * math.pi * (x1 - x0) * i / n / wl)) for i in range(n + 1)], col, w)


def reeds(pen, x, y, n=5, h=22.0, spread=14.0, seed=1, lean=0.0):
    rg = random.Random(seed); col = mix(R['roof_d'], R['pine'], 0.5)
    for i in range(n):
        bx = x + (i / max(1, n - 1) - .5) * spread; hh = h * rg.uniform(.6, 1.0); tip = bx + lean * hh + rg.uniform(-.14, .14) * hh
        pts = [(bx + (tip - bx) * (t / 6) ** 1.6, y - hh * t / 6) for t in range(7)]
        pen.line(pts, col, 1.25)
        if i % 2 == 0: pen.bar(pts[-1], pts[-2], 1.6, 1.6, col); pen.bar(pts[-2], pts[-3], 1.6, 1.6, col)


def ground(pen, x0, x1, y, strips=()):
    """the thin ground line, with flat strips of surface colour under it: strips = [(xa, xb, colour)]"""
    for xa, xb, c in strips: pen.rect(xa, y, xb, y + SOIL, fill=c)
    pen.line([(x0, y), (x1, y)], LINE, LW)


def bank(pen, xt, xw, y, yw, col=GRASS):
    """a river bank in section: the ground line runs on from the top of the slope (xt, y) down to the water's edge (xw, yw), a strip
    of grass under it, cut level at the water"""
    dx, dy = xw - xt, yw - y; L = math.hypot(dx, dy); s = 1 if dx < 0 else -1; nx, ny = s * dy / L * SOIL, abs(dx) / L * SOIL
    if col is not None:
        tc = (dy - ny) / dy; tj = (SOIL - ny) / dy
        pen.poly([(xt, y), (xw, yw), (xt + tc * dx + nx, yw), (xt + tj * dx + nx, y + SOIL), (xt, y + SOIL)], col)
    pen.line([(xt, y), (xw, yw)], LINE, LW)


# ------------------------------------------------------------------------------------------------ buildings
def front(pen, x0, x1, y, floors, shop=False, bays=None, balc=(), door=None, roof=True, fh=FH):
    """a white street front with fine lines — outline, floors, window bays — and a flat green roof strip. Returns its top."""
    g = GF if shop else fh; top = y - g - (floors - 1) * fh
    pen.rect(x0, top, x1, y, fill=WHITE)
    n = bays or max(2, int(round((x1 - x0) / 28.0))); bw = (x1 - x0) / n; ww = min(12.5, bw * .46)
    for f in range(floors):
        if f == 0 and shop: continue
        yb = y - (g + (f - 1) * fh if f else 0)
        if f: pen.line([(x0, yb), (x1, yb)], LINE, LF, cap=False)
        for i in range(n):
            cx = x0 + bw * (i + .5)
            if f == 0 and door == i:                                                             # a door a little taller than a person
                pen.rect(cx - ww * .62, yb - fh * .95, cx + ww * .62, yb, fill=PANE, line=LINE, w=LF); pen.line([(cx, yb - fh * .95), (cx, yb)], LINE, LF, cap=False); continue
            if (f, i) in balc:
                pen.rect(cx - ww / 2, yb - fh * .80, cx + ww / 2, yb - 1.5, fill=PANE, line=LINE, w=LF)
                pen.rect(cx - ww * .86, yb - fh * .32, cx + ww * .86, yb - 1.2, fill=R['terra'])
                pen.line([(cx - ww * .86, yb - fh * .32), (cx + ww * .86, yb - fh * .32)], LINE, LF)
            else:
                pen.rect(cx - ww / 2, yb - fh * .80, cx + ww / 2, yb - fh * .22, fill=PANE, line=LINE, w=LF)
    if shop: pen.rect(x0, y - g, x1, y, fill=R['orange']); pen.line([(x0, y - g), (x1, y - g)], LINE, LF, cap=False)
    pen.rect(x0, top, x1, y, line=LINE, w=LW)
    if roof: pen.rect(x0 + 2.5, top - ROOF, x1 - 2.5, top - LW / 2, fill=R['roof'])
    return top - (ROOF if roof else 0)


def shop_window(pen, x0, x1, y, h=39.0):
    """a shop window in an orange ground floor, an awning over it"""
    pen.rect(x0, y - h - 6, x1, y - 6, fill=SHOPW)
    n = max(2, int(round((x1 - x0) / 24.0)))
    for i in range(1, n): xx = x0 + (x1 - x0) * i / n; pen.line([(xx, y - h + 2), (xx, y - 6)], mix(R['khaki'], SHOPW, .45), LF, cap=False)
    a0, a1, ty, by = x0 - 3, x1 + 3, y - h - 10, y - h + 2; n = max(3, int(round((a1 - a0) / 7.5)))
    pts = [(a0 + 2.5, ty), (a1 - 2.5, ty)]
    for i in range(n * 6 + 1):
        t = i / (n * 6); pts.append((a1 - (a1 - a0) * t, by + 2.6 * abs(math.sin(math.pi * n * t))))
    pen.poly(pts, R['red'])


def public_room(pen, x0, x1, y, h=47.0):
    """a public room on the ground floor: no awning — one wide glazed front, its double door standing open, people inside"""
    xm = (x0 + x1) / 2; dw = 11.0
    pen.rect(x0, y - h, x1, y, fill=WHITE)
    person(pen, x0 + (xm - dw - x0) * .50, y - 1.2, 'stand', d=1); person(pen, x1 - (x1 - xm - dw) * .56, y - 1.2, 'stand', d=-1)
    person(pen, x1 - (x1 - xm - dw) * .22, y - 1.2, 'stand', d=-1, H=HP * .93)
    pen.rect(x0, y - h, x1, y, line=LINE, w=LF)
    for xx in (xm - dw, xm + dw): pen.line([(xx, y - h), (xx, y)], LINE, LF, cap=False)
    pen.line([(x0, y - h + 8), (xm - dw, y - h + 8)], LINE, LF, cap=False); pen.line([(xm + dw, y - h + 8), (x1, y - h + 8)], LINE, LF, cap=False)
    for s in (-1, 1):                                                                            # the two leaves, open
        pen.poly([(xm + s * dw, y - h + 1), (xm + s * (dw + 5.5), y - h + 5), (xm + s * (dw + 5.5), y + 2.5), (xm + s * dw, y)], PANE)
        pen.line([(xm + s * dw, y - h + 1), (xm + s * (dw + 5.5), y - h + 5), (xm + s * (dw + 5.5), y + 2.5), (xm + s * dw, y)], LINE, LF)


# ------------------------------------------------------------------------------------------------ the eight pictures
def _tracks(p):
    yg, yw = 150.0, 172.0
    # the river, low, at the left
    p.poly([(40, yw)] + _smooth([(118, yw), (109, 182), (94, 192), (70, 199), (40, 201)], 2, closed=False) + [(40, 201)], R['water'])
    waves(p, 48, 80, 181); waves(p, 62, 96, 189, wl=17)
    # the bank and the strips of surface: grass with the row of trees · the running track · a kerb of grass · the cycle track
    bank(p, 138, 118, yg, yw)
    tree(p, 290, yg, 21, 46, back=True)
    ground(p, 138, 374, yg, [(138, 206, GRASS), (206, 280, RUN), (280, 298, GRASS), (298, 368, CYCLE), (368, 374, GRASS)])
    reeds(p, 110, yw + 1, 5, 27, 15, seed=3, lean=-.12)
    tree(p, 160, yg, 22, 46, back=True); tree(p, 188, yg, 29, 50)
    person(p, 244, yg - 1.1, 'run', d=1)
    cyclist(p, 334, yg - 1.5, d=-1)


def _seats(p):
    yw, yb = 186.0, 176.0
    fields(p, 40, 112, yb, 30)                                                                   # the far bank: the fields
    p.poly([(122, yw)] + _smooth([(222, yw), (218, 196), (198, 207), (166, 212), (138, 206), (122, yw)], 2, closed=False), R['water'])
    waves(p, 140, 178, 195); waves(p, 164, 208, 201, wl=17)
    bank(p, 112, 122, yb, yw, col=None); ground(p, 39, 112, yb)
    reeds(p, 121, yw, 4, 20, 10, seed=5, lean=.1)
    # the timber terrace stepping down to the water
    st = [(194, 178), (232, 178), (232, 164), (274, 164), (274, 150), (316, 150), (316, 136), (368, 136)]
    p.line([(201, 178), (201, 199)], LINE, LF); p.line([(225, 178), (225, 195)], LINE, LF)
    p.poly(st + [(368, 136 + SOIL)] + [(q[0] + SOIL, q[1] + SOIL) for q in reversed(st[:-1])], RUN); p.line(st, LINE, LW)
    tree(p, 350, 136, 22, 46)
    s = bench(p, 332, 134.9, d=-1); person(p, s[0], s[1], 'sit_back', d=-1)
    person(p, 282, 148.9, 'sit_point', d=-1)
    person(p, 240, 162.9, 'sit', d=-1)


def _shops(p):
    yg = 208.0; x0, x1 = 104.0, 274.0
    tree(p, 66, yg, 27)
    front(p, x0, x1, yg, 4, shop=True, bays=6, balc={(1, 1), (2, 1), (3, 1), (1, 4), (2, 4), (3, 4)})
    shop_window(p, 113, 173, yg); public_room(p, 187, 265, yg)
    ground(p, 36, 362, yg, [(36, 362, PAVE)])
    cx = 322.0; parasol(p, cx, yg - 1.1); table(p, cx, yg - 1.1)
    for d in (1, -1):
        s = bench(p, cx - d * .60 * HP, yg - 1.1, d=d, light=True); person(p, s[0], s[1], 'sit', d=d)


def _homes(p):
    yg = 204.0; xa, xb = 110.0, 290.0
    # a lower wing behind closes the garden: pale, as a building further back
    p.rect(xa, yg - 2 * FH, xb, yg, fill=R['ctx_l'], line=R['ctx_edge'], w=LF); p.line([(xa, yg - FH), (xb, yg - FH)], R['ctx_edge'], LF, cap=False)
    for f in range(2):
        for i in range(6): cx = xa + (xb - xa) * (i + .5) / 6; p.rect(cx - 6, yg - f * FH - 32, cx + 6, yg - f * FH - 9, fill=R['ctx_d'])
    p.rect(xa + 2.5, yg - 2 * FH - ROOF * .8, xb - 2.5, yg - 2 * FH - LF / 2, fill=R['sage_l'])
    tree(p, 202, yg, 21, 46, back=True)
    for x0, x1, b in ((34, xa, 2), (xb, 366, 0)):
        front(p, x0, x1, yg, 4, bays=3, balc={(1, b), (2, b), (3, b)}, door=1)
    for x in (119, 130, 271, 281): p.disc((x, yg - 1.5), 6.5, TREE)                              # a planting bed
    ground(p, 34, 366, yg, [(xa, xb, GRASS)])
    tree(p, 156, yg, 27); tree(p, 250, yg, 25)
    s = bench(p, 188, yg - 1.1, d=1); person(p, s[0], s[1], 'sit', d=1)
    child(p, 238, yg - 1.1, 'play', d=-1); p.disc((217, yg - 6.0), 4.8, R['red'])


def _school(p):
    yb = 150.0
    quad = lambda q: (lambda u, v: ((1 - u) * (1 - v) * q[0][0] + u * (1 - v) * q[1][0] + u * v * q[2][0] + (1 - u) * v * q[3][0],
                                    (1 - u) * (1 - v) * q[0][1] + u * (1 - v) * q[1][1] + u * v * q[2][1] + (1 - u) * v * q[3][1]))
    # the yard (pale, fenced) and the sport court (its few lines): two flat grounds seen a little from above
    yard = [(46, 158), (180, 158), (174, 212), (32, 212)]; court = [(204, 158), (346, 158), (368, 212), (194, 212)]
    p.poly(yard, mix(R['beige_d'], WHITE, .30)); p.poly(court, mix(R['terra'], WHITE, .40)); M = quad(court)
    cl = lambda pts: p.line([M(u, v) for u, v in pts], R['terra_d'], LMIN + .2)
    cl([(.04, .13), (.96, .13), (.96, .87), (.04, .87), (.04, .13)])
    cl([(.96, .30), (.76, .30), (.76, .70), (.96, .70)])
    cl([(.76 - .075 * math.sin(math.radians(t)), .5 - .20 * math.cos(math.radians(t))) for t in range(0, 181, 10)])
    # the school: deep red, two floors, ribbon windows, a clock over the door, a small flag
    x0, x1, fh = 42.0, 174.0, 34.0; top = yb - 2 * fh; glass = mix(WHITE, R['salmon'], .35); xm = (x0 + x1) / 2
    p.rect(xm - 15, top - 19, xm + 15, top, fill=R['red'])
    p.rect(x0, top, x1, yb, fill=R['red'])
    for f in range(2):
        y1 = yb - f * fh - 9; p.rect(x0 + 8, y1 - 16, x1 - 8, y1, fill=glass)
        for i in range(1, 8): xx = x0 + 8 + (x1 - x0 - 16) * i / 8; p.line([(xx, y1 - 16), (xx, y1)], R['red'], LF, cap=False)
    p.rect(xm - 13, yb - 31, xm + 13, yb, fill=R['red']); p.rect(xm - 9.5, yb - 27, xm + 9.5, yb, fill=glass); p.line([(xm, yb - 27), (xm, yb)], R['red'], LF, cap=False)
    p.line([(xm - 18, yb - 31), (xm + 18, yb - 31)], LINE, LW)                                 # a canopy over the door
    p.disc((xm, top - 7), 9.0, WHITE); p.line([(xm, top - 12.5), (xm, top - 7), (xm + 4.2, top - 4.6)], LINE, 1.4)       # the clock
    p.line([(x0 + 16, top), (x0 + 16, top - 34)], LINE, LF); p.poly([(x0 + 17, top - 34), (x0 + 37, top - 28.5), (x0 + 17, top - 23)], R['orange'])
    ground(p, 34, 186, yb)
    tree(p, 156, 198, 23, 46)
    for i in range(13): xx = 34 + 138 * i / 12; p.line([(xx, 212), (xx, 202)], LINE, LMIN, cap=False)     # the yard's fence
    p.line([(34, 202), (172, 202)], LINE, LF)
    child(p, 70, 193, 'walk', d=1, pack=True); child(p, 104, 197, 'walk', d=1, pack=True)
    # the hoop, two players, the ball on its way
    hx, hy = 350.0, 190.0
    p.line([(hx, hy), (hx, hy - 64), (hx - 8, hy - 72)], FIG, LW); p.line([(hx - 9, hy - 62), (hx - 9, hy - 86)], FIG, 2.4)
    p.line([(hx - 10, hy - 68), (hx - 25, hy - 68)], R['orange'], LW)
    for t in (0, .5, 1): p.line([(hx - 11.5 - 12 * t, hy - 68), (hx - 14 - 7 * t, hy - 57)], LINE, LMIN)
    T = person(p, 284, 203, 'shoot', H=HP * .86, d=1, hr=.098, k=1.08)
    bx, by = T((.20, 1.14)); ex, ey = hx - 17.5, hy - 71
    arc = [(bx + (ex - bx) * t, by + (ey - by) * t - 40 * 4 * t * (1 - t) * .5) for t in [i / 30 for i in range(31)]]
    p.dashes(arc[2:-1], R['orange'], 1.2, 3.8, 3.2); p.disc(arc[14], 5.0, R['orange'])
    person(p, 234, 199, 'play', H=HP * .86, d=1, hr=.098, k=1.08)


def _entrances(p):
    """a plan: the grey blocks of Los Llanos (left), the boundary road (a thin pale band), the new blocks round their green courts
    (right); two streets run on unbroken from one side into the other — an arrow in along one, an arrow out along the other"""
    X0, X1, Y0, Y1 = 34.0, 366.0, 34.0, 196.0; xr0, xr1 = 194.0, 206.0
    rows = [(Y0, 70.0), (96.0, 134.0), (160.0, Y1)]; ys = [83.0, 147.0]                           # the block rows · the two streets
    old = mix(R['ctx_edge'], R['grey'], .12); new = mix(R['terra'], WHITE, .12)
    lay = p.layer(); mask = p.layer(); mask.rrect(X0, Y0, X1, Y1, 56, WHITE)
    for a, b in rows: lay.rect(xr0, a, xr1, b, fill=ROAD)                                         # the road stops at each street
    cuts_old = [[(X0, 84), (90, 138), (144, 188)], [(X0, 102), (108, 150), (156, 188)], [(X0, 78), (84, 132), (138, 188)]]
    for (ya, yb), cuts in zip(rows, cuts_old):
        for xa, xb in cuts: lay.rect(xa, ya, xb, yb, fill=old)
    for ya, yb in rows:
        for xa, xb in ((212, 286), (292, X1)):
            lay.rect(xa, ya, xb, yb, fill=new); lay.rect(xa + 10, ya + 10, xb - 10, yb - 10, fill=R['sage_l'])
            for tx in (xa + 24, xb - 24): lay.disc((tx, (ya + yb) / 2), 7.0, TREE)
    p.paste(lay, mask)
    def arrow(xa, xb, y, w=5.0, hl=15.0, hw=9.5):
        s = 1 if xb > xa else -1
        p.poly([(xa, y - w / 2), (xb - s * hl, y - w / 2), (xb - s * hl, y - hw), (xb, y), (xb - s * hl, y + hw), (xb - s * hl, y + w / 2), (xa, y + w / 2)], FIG)
        p.disc((xa, y), w / 2, FIG)
    arrow(104, 318, ys[0]); arrow(296, 82, ys[1])
    person(p, 72, ys[0] + 12, 'walk', H=30, d=1); cyclist(p, 330, ys[1] + 12, H=30, d=-1)


def _bridges(p):
    yg, yw = 160.0, 180.0
    # this bank: the edge of the quarter · the far bank: the fields
    front(p, 34, 76, yg, 3, bays=2, balc={(2, 1)}, door=0)
    fields(p, 298, 366, yg, 34)
    tree(p, 100, yg, 21, 46, back=True)
    p.poly(_smooth([(120, yw), (266, yw), (260, 191), (232, 203), (193, 207), (154, 203), (126, 191)], 2), R['water']); p.rect(124, yw, 262, yw + 5, fill=R['water'])
    # a second footbridge, further along the river
    xs2 = [150 + 86 * i / 40 for i in range(41)]; far = mix(R['terra'], WHITE, .45); y2 = lambda x: yw - 3 - 10 * (1 - ((x - 193) / 43) ** 2)
    p.line([(x, y2(x)) for x in xs2], far, 2.4)
    for x in (172, 193, 214): p.line([(x, y2(x)), (x, yw)], far, 1.5, cap=False)
    waves(p, 138, 180, 189); waves(p, 186, 240, 196, wl=17)
    bank(p, 104, 120, yg, yw); bank(p, 282, 266, yg, yw); ground(p, 34, 104, yg, [(34, 104, PAVE)]); ground(p, 282, 367, yg, [(282, 367, GRASS)])
    reeds(p, 125, yw + 1, 4, 21, 11, seed=7, lean=.1); reeds(p, 260, yw + 1, 5, 24, 13, seed=11, lean=-.12)
    # the new footbridge: a light deck in the accent colour arching from bank to bank, a thin railing behind the people
    xa, xb, rise, th = 80.0, 306.0, 30.0, 5.0; xm, hf = (xa + xb) / 2, (xb - xa) / 2
    yd = lambda x: yg - .85 - th - rise * (1 - ((x - xm) / hf) ** 2)
    sl = lambda x: -math.atan(2 * rise * (x - xm) / hf ** 2)
    xs = [xa + (xb - xa) * i / 72 for i in range(73)]
    p.line([(x, yd(x) - 14) for x in xs], LINE, LF)
    for i in range(0, 73, 6): p.line([(xs[i], yd(xs[i]) - 14), (xs[i], yd(xs[i]))], LINE, LMIN, cap=False)
    p.poly([(x, yd(x)) for x in xs] + [(x, yd(x) + th) for x in reversed(xs)], R['terra_d'])
    person(p, 164, yd(164) - .3, 'walk', d=1)
    cyclist(p, 228, yd(228) - .6, d=1, a=sl(228))


def _avenue(p):
    yg = 204.0
    tree(p, 136, yg, 27); tree(p, 214, yg, 27); tree(p, 292, yg, 27)                            # an even row: the avenue
    front(p, 34, 84, yg, 4, bays=2, balc={(1, 1), (3, 0)}, door=0)
    ground(p, 34, 368, yg, [(84, 150, PAVE), (150, 200, CYCLE), (200, 228, GRASS), (228, 368, ROAD)])
    person(p, 106, yg - 1.1, 'walk', d=1)
    cyclist(p, 175, yg - 1.5, d=1)
    car(p, 266, yg - 1.1, d=1)
    # the cars' loop: one closed round with its two directions
    cx, cy, a, b = 340.0, yg - 32.0, 28.0, 15.5
    arc = lambda x, s: [(x + s * b * math.sin(math.radians(t)), cy - b * math.cos(math.radians(t))) for t in range(0, 181, 12)]
    pts = [(cx - a + b, cy - b)] + arc(cx + a - b, 1) + list(reversed(arc(cx - a + b, -1)))
    p.line(pts, FIG, 2.0)
    for s, yy in ((1, cy - b), (-1, cy + b)): p.poly([(cx + s * 7, yy), (cx - s * 4, yy - 6), (cx - s * 4, yy + 6)], FIG)


_DRAW = {'tracks': _tracks, 'seats': _seats, 'shops': _shops, 'homes': _homes, 'school': _school, 'entrances': _entrances,
         'bridges': _bridges, 'avenue': _avenue}


def picto(name, w=400, h=230, ss=4):
    """one pictogram: RGBA, exactly w×h, transparent background (drawn for 400×230; other sizes are the same drawing, scaled).
    The drawing is centred in its box."""
    p = Pen(w, h, ss); _DRAW[name](p)
    b = p.im.getchannel('A').getbbox()
    if b:
        dx, dy = (p.im.width - b[0] - b[2]) // 2, (p.im.height - b[1] - b[3]) // 2
        if dx or dy: im = Image.new('RGBA', p.im.size, (255, 255, 255, 0)); im.paste(p.im, (dx, dy)); p.im = im
    return p.done()


# ------------------------------------------------------------------------------------------------ contact sheets
def caption_clearance(caption, r=260, size=30, pic_h=0.40):
    """the smallest distance (px) from a caption's lines to the bubble's ring, with the geometry of triangle_style.bubble()"""
    from triangle_style import wrap
    from axo import fnt
    f = fnt('r', size); d = ImageDraw.Draw(Image.new('RGBA', (8, 8))); rows = wrap(d, caption, f, r * 1.50)
    th = len(rows) * size * 1.22; ph = r * 2 * pic_h; gap = size * 0.5; y = -(ph + gap + th) / 2 + r * 0.02 + ph + gap + size * 0.6
    worst = 1e9
    for t in rows:
        hw = d.textlength(t, font=f) / 2                                                         # the line's width, at the top and the foot of its small letters
        for yy in (y - size * .27, y + size * .27): worst = min(worst, r - math.hypot(hw, yy))
        y += size * 1.22
    return worst, len(rows)


def _sheets(out):
    from triangle_style import bubble
    from axo import fnt
    os.makedirs(out, exist_ok=True); pitch, rr, per = 600, 260, 4; rows = (len(NAMES) + per - 1) // per
    pics = {n: picto(n) for n in NAMES}
    for fn, blind in (('pictos_bubbles.png', False), ('pictos_blind.png', True)):
        img = Image.new('RGBA', (pitch * per, pitch * rows + (70 if blind else 0)), WHITE + (255,))
        for i, n in enumerate(NAMES):
            cx, cy = pitch * (i % per) + pitch // 2, pitch * (i // per) + pitch // 2 + (0 if not blind else 35 * (i // per))
            bubble(img, (cx, cy), rr, pics[n], '' if blind else CAPTIONS[n], RING[n], size=30)
            if blind: ImageDraw.Draw(img).text((cx, cy + rr + 30), str(i + 1), font=fnt('b', 30), fill=(62, 62, 62, 255), anchor='mm')
        img.convert('RGB').save(os.path.join(out, fn))
    k = 3; gap = 40; bw, bh = W0 * k, H0 * k
    big = Image.new('RGBA', (per * bw + (per + 1) * gap, rows * bh + (rows + 1) * gap), WHITE + (255,))
    for i, n in enumerate(NAMES):
        x, y = gap + (i % per) * (bw + gap), gap + (i // per) * (bh + gap)
        big.alpha_composite(picto(n, bw, bh, 2), (x, y))
        ImageDraw.Draw(big).rectangle([x - 1, y - 1, x + bw, y + bh], outline=(228, 228, 226, 255))
    big.convert('RGB').save(os.path.join(out, 'pictos_big.png'))
    bad = []
    for n in NAMES:                                 # nothing may touch the picture's edge (6 px clear) · captions 26 px clear of the ring
        a = pics[n].split()[3]; b = a.point(lambda v: 255 if v > 8 else 0).getbbox()
        ok = b and b[0] >= 6 and b[1] >= 6 and b[2] <= W0 - 6 and b[3] <= H0 - 6
        cov = 100.0 * sum(a.point(lambda v: 1 if v > 128 else 0).histogram()[1:2]) / (W0 * H0)
        col = a.point(lambda v: 255 if v > 128 else 0).resize((W0, 1), Image.BOX).tobytes(); gx = sum(i * v for i, v in enumerate(col)) / max(1, sum(col))
        cl, nl = caption_clearance(CAPTIONS[n], rr, 30)
        print('%-10s drawn %-20s %-4s ink %4.1f %%  centre x %5.1f  caption %d lines, %5.1f px clear %s'
              % (n, b, 'ok' if ok else 'EDGE', cov, gx, nl, cl, 'ok' if cl >= 26 else 'TOO CLOSE'))
        if not ok: bad.append('%s: the drawing is closer than 6 px to the edge of its box' % n)
        if cl < 26: bad.append('%s: the caption comes within %.0f px of the ring (26 needed)' % (n, cl))
    if bad: raise SystemExit('FAILED\n  ' + '\n  '.join(bad))


if __name__ == '__main__':
    _sheets(sys.argv[1] if len(sys.argv) > 1 else '.')
