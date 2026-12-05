"""Exercise 2.2 · the small drawings inside the round callouts of the triangle programme sheet.
Eight pictograms in the graphic language of the owner's reference (flat pastel fills, white fronts with fine dark-grey lines, green
roof strips, round trees on thin stems, small solid figures in one dark colour, a thin ground line) — the language and the colours
only (triangle_style.REF, measured from the reference); every drawing here is ours.

    picto(name, w=400, h=230, ss=4) -> PIL.Image (RGBA, w×h, transparent)      NAMES · CAPTIONS · RING (a ring colour per callout)
    python3 triangle_pictos.py <outdir>   → pictos_bubbles.png, pictos_blind.png, pictos_big.png (contact sheets)

Everything is drawn in the units of the 400×230 picture (1 unit = 1 px there) on a canvas ss× larger, then reduced with LANCZOS.
One hand: the same line weights (LW, LF), figure colour (FIG), body height (HP), tree, ground line and surface strip in all eight.
Not part of the site or of the tests."""
import math, os, random, sys
from PIL import Image, ImageDraw
from triangle_style import REF, mix

W0, H0 = 400, 230                     # the picture's own units
R = REF
WHITE = (255, 255, 255)
LINE = R['line']                      # fine lines: outlines, floors, window bays, the ground line
FIG = R['water_d']                    # people, bicycles, cars, benches: one dark colour
LW, LF = 1.5, 1.05                    # line weights at final size: outline / fine
HP = 46.0                             # the height of a standing adult
FH, GF, ROOF = 33.0, 56.0, 7.0        # a floor of flats, a shop floor, the green roof strip
SOIL = 5.0                            # the flat strip of surface colour under the ground line
TREE, TREE_B = mix(R['sage'], R['roof'], 0.42), mix(R['sage'], WHITE, 0.30)      # a tree's head: in front / behind
STEM = mix(R['roof_d'], R['line'], 0.40)
GRASS, PAVE, ROAD = R['sage'], R['beige_d'], (206, 207, 204)
RUN, CYCLE = R['terra'], R['water_d']
PANE = mix(R['teal'], WHITE, 0.45)    # window glass
SHOPW = mix(R['beige'], WHITE, 0.45)  # shop windows

NAMES = ['tracks', 'seats', 'shops', 'homes', 'school', 'entrances', 'bridges', 'avenue']
CAPTIONS = {
    'tracks': 'A running track and a cycle track along the whole river',
    'seats': 'Seats and terraces that look onto the river and the fields',
    'shops': 'Shops, cafés and public rooms; flats above',
    'homes': 'Apartment buildings round shared gardens',
    'school': 'A school with its yard and a sport court',
    'entrances': 'Entrances and exits: the streets of Los Llanos continue into the quarter',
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
            k = min(w / W0, h / H0); self.size = (int(w), int(h)); self.s = k * ss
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
                arms=[((.205, .615), (.30, .71)), ((-.065, .655), (-.165, .555))]),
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


def person(pen, x, y, pose='walk', H=HP, d=1, a=0.0, hr=.088, k=1.0, col=FIG):
    """a small solid figure; (x, y) = the point on the ground under the hips (seated: on the seat)"""
    J = POSES[pose] if isinstance(pose, str) else pose; T = _T(x, y, H, d, a)
    b = lambda p, q, r0, r1: pen.bar(T(p), T(q), r0 * H * k, r1 * H * k, col)
    b(J['neck'], J['hip'], .084, .068)
    for kn, an, to in J['legs']: b(J['hip'], kn, .056, .047); b(kn, an, .047, .034); b(an, to, .033, .027)
    for el, ha in J['arms']: b(J['sho'], el, .041, .034); b(el, ha, .034, .030)
    pen.disc(T(J['head']), hr * H, col)
    return T


def child(pen, x, y, pose='play', d=1, H=HP * .74): return person(pen, x, y, pose, H, d, hr=.105, k=1.12)


def cyclist(pen, x, y, H=HP, d=1, a=0.0, col=FIG):
    """two wheels, a frame, a rider bent over the bars; (x, y) = the ground between the wheels"""
    T = _T(x, y, H, d, a); rw = .205; Rr, Fr = (-.31, rw), (.31, rw)
    BB, S, Ht, Hb = (-.03, .185), (-.135, .53), (.20, .535), (.215, .47)
    for hub in (Rr, Fr): pen.ring(T(hub), rw * H - 0.8, col, 1.6); pen.disc(T(hub), 1.15, col)
    ln = lambda *q, w=1.45: pen.line([T(v) for v in q], col, w)
    ln(Rr, BB, S, Ht); ln(BB, Hb); ln(Rr, S); ln(Ht, Hb, Fr); ln(Ht, (.195, .605), (.25, .615), w=1.6)
    pen.bar(T((-.185, .555)), T((-.085, .555)), .017 * H, .017 * H, col)                       # the saddle
    ln(BB, (-.045, .095)); ln((-.08, .09), (.01, .09), w=1.7)                                   # a crank and a pedal
    J = dict(hip=(-.125, .60), neck=(.06, .79), sho=(.075, .805), head=(.165, .905),
             legs=[((.0, .40), (-.05, .135), (.025, .11)), ((.085, .49), (.04, .285), (.11, .27))], arms=[((.17, .705), (.245, .625))])
    person(pen, x, y, J, H, d, a, col=col)


def car(pen, x, y, L=84.0, d=1, col=FIG):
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
    T = _T(x, y, H, d); t = .016 if light else .024; sh = .262
    pen.bar(T((-.12, sh - t)), T((.15, sh - t)), t * H, t * H, col)
    pen.bar(T((-.125, sh)), T((-.175, .53)), t * H, t * H * .9, col)
    for a, b in (((-.09, sh - t), (-.115, .012)), ((.12, sh - t), (.135, .012))): pen.bar(T(a), T(b), t * H * .8, t * H * .7, col)
    return T((-.02, sh))


def table(pen, x, y, H=HP, col=FIG):
    T = _T(x, y, H); t = .016 * H
    pen.bar(T((-.19, .43)), T((.19, .43)), t, t, col); pen.bar(T((0, .43)), T((0, .02)), t * .9, t * .9, col); pen.bar(T((-.10, .015)), T((.10, .015)), t * .8, t * .8, col)


def parasol(pen, x, y, H=HP, col=None, pole=FIG):
    col = R['red'] if col is None else col; T = _T(x, y, H)
    pen.line([T((0, .43)), T((0, 1.40))], pole, 1.3)
    n = 4; w = .80; y0 = 1.17; pts = [T((0, 1.47))]
    for i in range(n * 8 + 1):
        t = i / (n * 8); pts.append(T((w - 2 * w * t, y0 - .035 * abs(math.sin(math.pi * n * t)))))
    pen.poly(pts, col)


# ------------------------------------------------------------------------------------------------ green, sun, water, ground
def tree(pen, x, y, h=116.0, r=31.0, back=False):
    """a round head on a thin stem; the stem forks inside the head"""
    cy = y - h + r; col = TREE_B if back else TREE; st = mix(STEM, WHITE, 0.35) if back else STEM
    pen.disc((x, cy), r, col)
    pen.line([(x, y), (x, cy - r * .05)], st, 1.6)
    pen.line([(x, cy + r * .50), (x - r * .36, cy + r * .08)], st, 1.25); pen.line([(x, cy + r * .24), (x + r * .32, cy - r * .16)], st, 1.25)


def sun(pen, x, y, r=10.0):
    """a small orange disc with thin dashed rays"""
    for i in range(8):
        a = math.radians(22.5 + i * 45); r0 = r + 4.5; r1 = r * (3.3 if i % 2 == 0 else 2.6)
        pen.dash((x + r0 * math.cos(a), y - r0 * math.sin(a)), (x + r1 * math.cos(a), y - r1 * math.sin(a)), R['orange'], 1.25, 4.6, 2.8)
    pen.disc((x, y), r, R['orange'])


def waves(pen, x0, x1, y, col=None, amp=1.3, wl=15.0, w=1.2):
    col = R['teal'] if col is None else col; n = max(4, int((x1 - x0) / 1.5))
    pen.line([(x0 + (x1 - x0) * i / n, y + amp * math.sin(2 * math.pi * (x1 - x0) * i / n / wl)) for i in range(n + 1)], col, w)


def reeds(pen, x, y, n=5, h=22.0, spread=14.0, seed=1, lean=0.0):
    rg = random.Random(seed); col = mix(R['roof_d'], R['pine'], 0.5)
    for i in range(n):
        bx = x + (i / max(1, n - 1) - .5) * spread; hh = h * rg.uniform(.6, 1.0); tip = bx + lean * hh + rg.uniform(-.14, .14) * hh
        pts = [(bx + (tip - bx) * (t / 6) ** 1.6, y - hh * t / 6) for t in range(7)]
        pen.line(pts, col, 1.1)
        if i % 2 == 0: pen.bar(pts[-1], pts[-2], 1.45, 1.45, col); pen.bar(pts[-2], pts[-3], 1.45, 1.45, col)


def ground(pen, x0, x1, y, strips=()):
    """the thin ground line, with flat strips of surface colour under it: strips = [(xa, xb, colour)]"""
    for xa, xb, c in strips: pen.rect(xa, y, xb, y + SOIL, fill=c)
    pen.line([(x0, y), (x1, y)], LINE, LW)


def bank(pen, xt, xw, y, yw, x_end, col=None):
    """a river bank in section: the ground line from x_end to the top of the slope xt, down to the water's edge (xw, yw); a strip of grass under it"""
    col = GRASS if col is None else col; s = 1 if xw > xt else -1
    k = SOIL * math.hypot(xw - xt, yw - y) / abs(xw - xt)                                        # the strip's thickness measured upright on the slope
    pen.poly([(x_end, y), (xt, y), (xw, yw), (xw - s * k * abs(xw - xt) / (yw - y) * 0 - s * 0, yw), (xw - s * (k / (yw - y)) * abs(xw - xt), yw),
              (xt - s * 0, y + min(SOIL, k)), (x_end, y + SOIL)], col)
    pen.line([(x_end, y), (xt, y), (xw, yw)], LINE, LW)


# ------------------------------------------------------------------------------------------------ buildings
def front(pen, x0, x1, y, floors, shop=False, bays=None, balc=(), door=None, roof=True, fh=FH):
    """a white street front with fine lines — outline, floors, window bays — and a flat green roof strip. Returns its top."""
    g = GF if shop else fh; top = y - g - (floors - 1) * fh
    pen.rect(x0, top, x1, y, fill=WHITE)
    n = bays or max(2, int(round((x1 - x0) / 25.0))); bw = (x1 - x0) / n; ww = min(11.5, bw * .46)
    for f in range(floors):
        if f == 0 and shop: continue
        yb = y - (g + (f - 1) * fh if f else 0)
        if f: pen.line([(x0, yb), (x1, yb)], LINE, LF, cap=False)
        for i in range(n):
            cx = x0 + bw * (i + .5)
            if f == 0 and door == i:
                pen.rect(cx - ww * .62, yb - fh * .80, cx + ww * .62, yb, fill=PANE, line=LINE, w=LF); pen.line([(cx, yb - fh * .80), (cx, yb)], LINE, LF, cap=False); continue
            if (f, i) in balc:
                pen.rect(cx - ww / 2, yb - fh * .80, cx + ww / 2, yb - 1.5, fill=PANE, line=LINE, w=LF)
                pen.rect(cx - ww * .82, yb - fh * .30, cx + ww * .82, yb - 1.2, fill=R['terra'])
                pen.line([(cx - ww * .82, yb - fh * .30), (cx + ww * .82, yb - fh * .30)], LINE, LF)
            else:
                pen.rect(cx - ww / 2, yb - fh * .80, cx + ww / 2, yb - fh * .22, fill=PANE, line=LINE, w=LF)
    if shop: pen.rect(x0, y - g, x1, y, fill=R['orange']); pen.line([(x0, y - g), (x1, y - g)], LINE, LF, cap=False)
    pen.rect(x0, top, x1, y, line=LINE, w=LW)
    if roof: pen.rect(x0 + 2.5, top - ROOF, x1 - 2.5, top - LW / 2, fill=R['roof'])
    return top - (ROOF if roof else 0)


def shop_window(pen, x0, x1, y, h=39.0, awning=True, door=None):
    """a shop window in an orange ground floor, an awning over it"""
    pen.rect(x0, y - h - 6, x1, y - 6 if door is None else y, fill=SHOPW)
    if door is not None: pen.line([(door, y - h - 6), (door, y)], LINE, LF, cap=False)
    if awning:
        a0, a1, ty, by = x0 - 3, x1 + 3, y - h - 10, y - h + 2; n = max(3, int(round((a1 - a0) / 7.5)))
        pts = [(a0 + 2.5, ty), (a1 - 2.5, ty)]
        for i in range(n * 6 + 1):
            t = i / (n * 6); pts.append((a1 - (a1 - a0) * t, by + 2.6 * abs(math.sin(math.pi * n * t))))
        pen.poly(pts, R['red'])


# ------------------------------------------------------------------------------------------------ the eight pictures
def _tracks(p):
    yg, yw = 167.0, 186.0
    # the river, low, at the left
    p.poly([(12, yw)] + _smooth([(114, yw), (104, 195), (86, 205), (56, 211), (12, 213)], 2, closed=False) + [(12, 213)], R['water'])
    waves(p, 22, 60, 194); waves(p, 48, 92, 201, wl=17)
    # the bank and the strips of surface: grass · the running track · the row of trees · the cycle track
    ground(p, 136, 390, yg, [(136, 142, GRASS), (142, 214, RUN), (214, 272, GRASS), (272, 382, CYCLE), (382, 390, GRASS)])
    bank(p, 136, 114, yg, yw, 390)
    reeds(p, 106, yw + 1, 5, 26, 15, seed=3, lean=-.12)
    tree(p, 221, yg, 106, 27, back=True); tree(p, 248, yg, 132, 34)
    person(p, 176, yg - .8, 'run', d=1)
    cyclist(p, 328, yg - .8, d=-1)


def _seats(p):
    yw, yb = 192.0, 184.0
    # the far bank: fields in stripes of crops, a low sun over them
    x0, x1 = 14.0, 116.0; n = 48
    hill = [(x0 + (x1 - x0) * i / n, yb - 21 * math.sin(math.pi * i / n) ** .5) for i in range(n + 1)]
    mask = p.layer(); mask.poly(hill, WHITE); lay = p.layer(); vp = (78, 70)
    cols = [R['sage'], R['beige_d'], R['sage_l'], mix(R['khaki'], R['beige'], .45), R['sage'], R['beige_d'], R['sage_l'], R['beige_d'], R['sage']]
    for i, c in enumerate(cols):
        a = x0 - 22 + (x1 - x0 + 40) * i / len(cols); b = x0 - 22 + (x1 - x0 + 40) * (i + 1) / len(cols)
        lay.poly([(a, yb + 3), (b, yb + 3), vp], c)
    p.paste(lay, mask)
    sun(p, 58, 100)
    p.poly([(124, yw)] + _smooth([(226, yw), (222, 201), (200, 212), (166, 217), (138, 211), (124, yw)], 2, closed=False), R['water'])
    waves(p, 140, 180, 200); waves(p, 166, 212, 206, wl=17)
    bank(p, 114, 124, yb, yw, 12, col=WHITE)
    reeds(p, 123, yw, 4, 20, 10, seed=5, lean=.1)
    # the timber terrace stepping down to the water
    st = [(198, 186), (232, 186), (232, 174), (272, 174), (272, 162), (312, 162), (312, 150), (390, 150)]
    p.line([(204, 186), (204, 203)], LINE, LF); p.line([(226, 186), (226, 200)], LINE, LF)
    p.poly(st + [(q[0] + SOIL, q[1] + SOIL) for q in reversed(st)], RUN); p.line(st, LINE, LW)
    tree(p, 356, 150, 114, 31)
    s = bench(p, 334, 149.2, d=-1); person(p, s[0], s[1], 'sit_back', d=-1)
    person(p, 292, 161.2, 'sit_point', d=-1)
    person(p, 252, 173.2, 'sit', d=-1)


def _shops(p):
    yg = 212.0; x0, x1 = 92.0, 292.0
    tree(p, 50, yg, 114, 31)
    front(p, x0, x1, yg, 5, shop=True, bays=8, balc={(1, 1), (2, 1), (3, 1), (4, 1), (1, 6), (2, 6), (3, 6), (4, 6)})
    shop_window(p, 102, 164, yg); shop_window(p, 176, 198, yg, awning=False, door=187); shop_window(p, 210, 282, yg)
    ground(p, 12, 390, yg, [(12, 390, PAVE)])
    person(p, 133, yg - .8, 'walk', d=1)
    cx = 342.0; parasol(p, cx, yg - .8); table(p, cx, yg - .8)
    for d in (1, -1):
        s = bench(p, cx - d * .58 * HP, yg - .8, d=d, light=True); person(p, s[0], s[1], 'sit', d=d)


def _homes(p):
    yg = 208.0
    tree(p, 200, yg, 98, 25, back=True)
    for x0, x1, b in ((12, 98, 2), (302, 388, 0)):
        front(p, x0, x1, yg, 4, bays=3, balc={(1, b), (2, b), (3, b)}, door=1)
    ground(p, 8, 392, yg, [(98, 302, GRASS)])
    tree(p, 140, yg, 124, 33); tree(p, 264, yg, 112, 30)
    s = bench(p, 178, yg - .8, d=1); person(p, s[0], s[1], 'sit', d=1)
    child(p, 246, yg - .8, 'play', d=-1); p.disc((222, yg - 4.8), 3.8, R['red'])


def _school(p):
    yb = 152.0
    # the court: a flat ground seen from above, its lines in white
    q = [(112, 168), (364, 168), (390, 221), (84, 221)]
    M = lambda u, v: ((1 - u) * (1 - v) * q[0][0] + u * (1 - v) * q[1][0] + u * v * q[2][0] + (1 - u) * v * q[3][0],
                      (1 - u) * (1 - v) * q[0][1] + u * (1 - v) * q[1][1] + u * v * q[2][1] + (1 - u) * v * q[3][1])
    p.poly(q, RUN)
    wl = lambda pts: p.line([M(u, v) for u, v in pts], WHITE, 1.3)
    wl([(.04, .12), (.96, .12), (.96, .88), (.04, .88), (.04, .12)])
    wl([(.96, .30), (.74, .30), (.74, .70), (.96, .70)])
    wl([(.74 - .075 * math.sin(math.radians(t)), .5 - .20 * math.cos(math.radians(t))) for t in range(0, 181, 10)])
    wl([(.96 - .46 * math.sin(math.radians(t)), .5 - .38 * math.cos(math.radians(t))) for t in range(0, 181, 6)])
    # the school: deep red, two floors, ribbon windows, a small flag
    x0, x1, fh = 22.0, 226.0, 40.0; top = yb - 2 * fh; glass = mix(WHITE, R['salmon'], .35)
    p.rect(x0, top, x1, yb, fill=R['red'])
    for f in range(2):
        y1 = yb - f * fh - 10; p.rect(x0 + 9, y1 - 18, x1 - 9, y1, fill=glass)
        for i in range(1, 12): xx = x0 + 9 + (x1 - x0 - 18) * i / 12; p.line([(xx, y1 - 18), (xx, y1)], R['red'], LF, cap=False)
    xm = (x0 + x1) / 2
    p.rect(xm - 13, yb - 31, xm + 13, yb, fill=R['red']); p.rect(xm - 10, yb - 28, xm + 10, yb, fill=glass); p.line([(xm, yb - 28), (xm, yb)], R['red'], LF, cap=False)
    p.rect(x0, top, x1, yb, line=LINE, w=LW)
    p.line([(50, top), (50, top - 42)], LINE, 1.3); p.poly([(51, top - 42), (72, top - 36), (51, top - 30)], R['orange'])
    ground(p, 12, 336, yb)
    tree(p, 290, yb, 112, 31)
    # the hoop
    hx, hy = 368.0, 197.0
    p.line([(hx, hy), (hx, hy - 68), (hx - 8, hy - 77)], FIG, 2.1); p.line([(hx - 9, hy - 66), (hx - 9, hy - 90)], FIG, 2.8)
    p.line([(hx - 10, hy - 72), (hx - 23, hy - 72)], R['orange'], 1.7)
    for t in (0, .5, 1): p.line([(hx - 11 - 11 * t, hy - 72), (hx - 13.5 - 6.5 * t, hy - 62)], FIG, 0.85)
    # children in the yard
    T = child(p, 284, 205, 'shoot', d=1)
    bx, by = T((.19, 1.12)); ex, ey = hx - 16.5, hy - 74
    arc = [(bx + (ex - bx) * t, by + (ey - by) * t - 46 * 4 * t * (1 - t) * .5) for t in [i / 30 for i in range(31)]]
    p.dashes(arc[2:-1], R['orange'], 1.1, 3.6, 3.0); p.disc(arc[13], 4.3, R['orange'])
    child(p, 212, 212, 'play', d=1); child(p, 150, 203, 'cheer', d=1)


def _entrances(p):
    grey = mix(LINE, WHITE, .42); land = R['sage_l']
    ys0, ys1 = 88.0, 142.0; xr0, xr1 = 174.0, 226.0; flip = lambda y: 230 - y
    p.rect(12, ys0, 388, ys1, fill=R['beige'])
    p.rect(xr0, 8, xr1, 222, fill=ROAD)
    for a, b in ((13, ys0 - 7), (ys1 + 7, 217)): p.dash(((xr0 + xr1) / 2, a), ((xr0 + xr1) / 2, b), WHITE, 1.6, 8, 6)
    for i in range(5): xx = xr0 + 4.7 + i * 9.4; p.rect(xx, ys0 + 4, xx + 5, ys1 - 4, fill=WHITE)
    # the low white houses of Los Llanos, on their plots
    hs = [(30, 50, 60, 74), (68, 54, 94, 74), (102, 48, 132, 74), (138, 56, 158, 74), (36, 26, 64, 43), (74, 28, 106, 46), (114, 26, 146, 41)]
    for f in (lambda y: y, flip):
        p.rect(22, f(20), 164, f(80), fill=land)
        for x0, ya, x1, yb_ in hs:
            y0, y1 = sorted((f(ya), f(yb_))); p.rect(x0, y0, x1, y1, fill=WHITE, line=grey, w=LF); k = min(x1 - x0, y1 - y0) / 2
            if x1 - x0 >= y1 - y0: rg = [(x0 + k, (y0 + y1) / 2), (x1 - k, (y0 + y1) / 2)]
            else: rg = [((x0 + x1) / 2, y0 + k), ((x0 + x1) / 2, y1 - k)]
            p.line(rg, grey, LF * .9)
            for cx_, cy_ in ((x0, y0), (x0, y1)): p.line([(cx_, cy_), rg[0]], grey, LF * .9)
            for cx_, cy_ in ((x1, y0), (x1, y1)): p.line([(cx_, cy_), rg[1]], grey, LF * .9)
    # the new blocks: green roofs, shared gardens between them
    for f in (lambda y: y, flip):
        p.rect(236, f(20), 378, f(80), fill=land)
        for tx in (268, 307, 346): p.disc((tx, f(49)), 6.5, TREE)
        for x0, ya, x1, yb_ in ((248, 24, 366, 40), (242, 58, 372, 76)):
            y0, y1 = sorted((f(ya), f(yb_))); p.rect(x0, y0, x1, y1, fill=WHITE); p.rect(x0 + 3, y0 + 3, x1 - 3, y1 - 3, fill=R['roof']); p.rect(x0, y0, x1, y1, line=LINE, w=LF)
    # soft arrows in and out along the street
    ar = mix(R['teal'], R['water'], .22)
    def arrow(xa, xb, y, w=9.0, hl=14.0, hw=9.5):
        s = 1 if xb > xa else -1
        p.poly([(xa, y - w / 2), (xb - s * hl, y - w / 2), (xb - s * hl, y - hw), (xb, y), (xb - s * hl, y + hw), (xb - s * hl, y + w / 2), (xa, y + w / 2)], ar)
    arrow(22, 166, 104); arrow(234, 380, 104); arrow(380, 234, 127); arrow(166, 22, 127)
    person(p, 96, 138, 'walk', d=1); cyclist(p, 306, 138, d=-1)


def _bridges(p):
    yg, yw = 166.0, 186.0
    tree(p, 74, yg, 100, 25, back=True); tree(p, 326, yg, 104, 26, back=True)
    p.poly(_smooth([(104, yw), (296, yw), (289, 198), (252, 211), (200, 215), (148, 211), (111, 198)], 2), R['water']); p.rect(108, yw, 292, yw + 5, fill=R['water'])
    waves(p, 132, 184, 196); waves(p, 194, 262, 203, wl=17)
    bank(p, 84, 104, yg, yw, 12); bank(p, 316, 296, yg, yw, 388)
    reeds(p, 109, yw + 1, 4, 21, 11, seed=7, lean=.1); reeds(p, 290, yw + 1, 5, 24, 13, seed=11, lean=-.12)
    # the footbridge: a light deck arching from bank to bank, a thin railing
    xa, xb, rise = 58.0, 342.0, 31.0; xm, hf = (xa + xb) / 2, (xb - xa) / 2
    yd = lambda x: yg - .8 - rise * (1 - ((x - xm) / hf) ** 2)
    sl = lambda x: -math.atan(2 * rise * (x - xm) / hf ** 2)
    xs = [xa + (xb - xa) * i / 72 for i in range(73)]
    p.poly([(x, yd(x)) for x in xs] + [(x, yd(x) + 4.6) for x in reversed(xs)], WHITE)
    p.line([(x, yd(x)) for x in xs], LINE, LW); p.line([(x, yd(x) + 4.6) for x in xs], LINE, LF)
    person(p, 158, yd(158) - .8, 'walk', d=1)
    cyclist(p, 246, yd(246) - .8, d=1, a=sl(246))
    p.line([(x, yd(x) - 14) for x in xs], LINE, LF)
    for i in range(0, 73, 4): p.line([(xs[i], yd(xs[i]) - 14), (xs[i], yd(xs[i]))], LINE, 0.8, cap=False)
    tree(p, 42, yg, 126, 32); tree(p, 358, yg, 120, 31)


def _avenue(p):
    yg = 206.0
    tree(p, 104, yg, 118, 31); tree(p, 306, yg, 118, 31)
    front(p, 12, 58, yg, 4, shop=True, bays=2, balc={(2, 1)})
    shop_window(p, 19, 51, yg)
    front(p, 342, 388, yg, 4, bays=2, balc={(1, 0), (3, 0)}, door=1)
    ground(p, 8, 392, yg, [(58, 126, PAVE), (126, 184, CYCLE), (184, 292, ROAD), (292, 342, PAVE)])
    person(p, 78, yg - .8, 'walk', d=1)
    cyclist(p, 155, yg - .8, d=1)
    car(p, 238, yg - .8, d=-1)
    person(p, 324, yg - .8, 'walk', d=-1)


_DRAW = {'tracks': _tracks, 'seats': _seats, 'shops': _shops, 'homes': _homes, 'school': _school, 'entrances': _entrances,
         'bridges': _bridges, 'avenue': _avenue}


def picto(name, w=400, h=230, ss=4):
    """one pictogram: RGBA, exactly w×h, transparent background (drawn for 400×230; other sizes are the same drawing, scaled)"""
    p = Pen(w, h, ss); _DRAW[name](p); return p.done()


# ------------------------------------------------------------------------------------------------ contact sheets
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
    for n in NAMES:                                                    # nothing may touch the picture's edge: 6 px clear all round
        b = pics[n].split()[3].point(lambda v: 255 if v > 8 else 0).getbbox()
        ok = b and b[0] >= 6 and b[1] >= 6 and b[2] <= W0 - 6 and b[3] <= H0 - 6
        print('%-10s drawn %s  %s' % (n, b, 'ok' if ok else 'TOO CLOSE TO THE EDGE'))


if __name__ == '__main__':
    _sheets(sys.argv[1] if len(sys.argv) > 1 else '.')
