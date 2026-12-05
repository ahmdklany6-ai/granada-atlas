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
HP = 40.0                             # the height of a standing adult
FH, GF, ROOF = 33.0, 49.0, 7.0        # a floor of flats, a shop floor, the green roof strip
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
    'walk': dict(hip=(0, .52), neck=(.02, .74), sho=(.02, .76), head=(.04, .915),
                 legs=[((.105, .29), (.19, .045), (.26, .022)), ((-.075, .29), (-.20, .085), (-.155, .022))],
                 arms=[((.085, .615), (.165, .50)), ((-.055, .61), (-.125, .485))]),
    'stand': dict(hip=(0, .52), neck=(.0, .74), sho=(.0, .76), head=(.01, .915),
                  legs=[((.03, .28), (.035, .04), (.10, .022)), ((-.03, .28), (-.045, .04), (.02, .022))],
                  arms=[((.03, .61), (.06, .47)), ((-.035, .61), (-.03, .46))]),
    'run': dict(hip=(0, .50), neck=(.10, .705), sho=(.105, .725), head=(.175, .87),
                legs=[((.215, .41), (.165, .175), (.245, .14)), ((-.125, .31), (-.275, .10), (-.245, .022))],
                arms=[((.205, .61), (.305, .695)), ((-.045, .655), (-.125, .535))]),
    'sit': dict(hip=(0, .055), neck=(-.03, .265), sho=(-.03, .29), head=(-.015, .455),
                legs=[((.235, .07), (.25, -.21), (.325, -.235)), ((.22, .06), (.285, -.20), (.36, -.235))],
                arms=[((.045, .16), (.165, .12))]),
    'sit_back': dict(hip=(0, .055), neck=(-.075, .26), sho=(-.075, .285), head=(-.085, .45),
                     legs=[((.235, .07), (.27, -.20), (.345, -.235)), ((.22, .06), (.31, -.185), (.385, -.225))],
                     arms=[((-.15, .16), (-.17, .02)), ((.03, .165), (.15, .12))]),
    'sit_point': dict(hip=(0, .055), neck=(-.02, .27), sho=(-.02, .295), head=(.0, .46),
                      legs=[((.235, .07), (.25, -.21), (.325, -.235)), ((.22, .06), (.285, -.20), (.36, -.235))],
                      arms=[((.13, .31), (.275, .375)), ((.04, .165), (.16, .12))]),
    'play': dict(hip=(0, .50), neck=(.04, .715), sho=(.04, .735), head=(.07, .885),
                 legs=[((.17, .365), (.275, .17), (.35, .20)), ((-.06, .27), (-.135, .05), (-.07, .022))],
                 arms=[((.155, .70), (.26, .78)), ((-.085, .66), (-.19, .73))]),
    'shoot': dict(hip=(0, .51), neck=(.015, .725), sho=(.015, .745), head=(.0, .895),
                  legs=[((.055, .28), (.02, .05), (.09, .022)), ((-.04, .28), (-.085, .05), (-.015, .022))],
                  arms=[((.10, .87), (.12, 1.02)), ((.06, .88), (.07, 1.03))]),
    'cheer': dict(hip=(0, .51), neck=(.0, .725), sho=(.0, .745), head=(.0, .895),
                  legs=[((.06, .27), (.09, .04), (.15, .022)), ((-.05, .27), (-.09, .04), (-.03, .022))],
                  arms=[((.12, .83), (.20, .97)), ((-.12, .83), (-.20, .97))]),
}


def person(pen, x, y, pose='walk', H=HP, d=1, a=0.0, hr=.085, k=1.0, col=FIG):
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
    T = _T(x, y, H, d, a); rw = .19; Rr, Fr = (-.285, rw), (.285, rw)
    BB, S, Ht, Hb = (-.02, .175), (-.115, .50), (.175, .505), (.19, .445)
    for hub in (Rr, Fr): pen.ring(T(hub), rw * H - 0.8, col, 1.6); pen.disc(T(hub), 1.1, col)
    ln = lambda *q, w=1.45: pen.line([T(v) for v in q], col, w)
    ln(Rr, BB, S, Ht); ln(BB, Hb); ln(Rr, S); ln(Ht, Hb, Fr); ln(Ht, (.17, .565), (.225, .575), w=1.6)
    pen.bar(T((-.165, .525)), T((-.07, .525)), .017 * H, .017 * H, col)                       # the saddle
    ln(BB, (-.035, .085)); ln((-.07, .08), (.0, .08), w=1.7)                                    # a crank and a pedal
    J = dict(hip=(-.105, .565), neck=(.065, .76), sho=(.08, .775), head=(.165, .88),
             legs=[((.015, .375), (-.04, .125), (.03, .10)), ((.09, .455), (.04, .255), (.105, .24))], arms=[((.165, .67), (.22, .585))])
    person(pen, x, y, J, H, d, a, col=col)


def car(pen, x, y, L=80.0, d=1, col=FIG):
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
def tree(pen, x, y, h=112.0, r=27.0, back=False):
    """a round head on a thin stem; the stem forks inside the head"""
    cy = y - h + r; col = TREE_B if back else TREE; st = mix(STEM, WHITE, 0.35) if back else STEM
    pen.disc((x, cy), r, col)
    pen.line([(x, y), (x, cy + r * .02)], st, 1.6)
    pen.line([(x, cy + r * .52), (x - r * .36, cy + r * .10)], st, 1.25); pen.line([(x, cy + r * .30), (x + r * .30, cy - r * .08)], st, 1.25)


def sun(pen, x, y, r=9.5):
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


def band(pen, pts, col, shift=(SOIL, SOIL)):
    """a flat strip of surface colour under a stepped or sloping profile"""
    pen.poly(list(pts) + [(q[0] + shift[0], q[1] + shift[1]) for q in reversed(pts)], col)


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


def shop_window(pen, x0, x1, y, h=34.0, awning=True, door=None):
    """a shop window in an orange ground floor, an awning over it"""
    pen.rect(x0, y - h - 5, x1, y - 5 if door is None else y, fill=SHOPW)
    if door is not None: pen.line([(door, y - h - 5), (door, y)], LINE, LF, cap=False)
    if awning:
        a0, a1, ty, by = x0 - 3, x1 + 3, y - h - 9, y - h + 2; n = max(3, int(round((a1 - a0) / 7.5)))
        pts = [(a0 + 2.5, ty), (a1 - 2.5, ty)]
        for i in range(n * 6 + 1):
            t = i / (n * 6); pts.append((a1 - (a1 - a0) * t, by + 2.6 * abs(math.sin(math.pi * n * t))))
        pen.poly(pts, R['red'])


# ------------------------------------------------------------------------------------------------ the eight pictures
def _tracks(p):
    yg, yw = 180.0, 197.0
    # the river, low, at the left
    p.poly([(12, yw)] + _smooth([(118, yw), (112, 207), (92, 215), (58, 220), (12, 221)], 2, closed=False)[0:] + [(12, 221)], R['water'])
    waves(p, 24, 62, 204); waves(p, 54, 98, 211, wl=17)
    # the bank and the strips of surface: grass · the running track · the row of trees · the cycle track
    band(p, [(119, yw), (140, yg), (144, yg)], GRASS, (2.5, SOIL))
    ground(p, 140, 388, yg, [(140, 146, GRASS), (146, 216, RUN), (216, 272, GRASS), (272, 378, CYCLE), (378, 388, GRASS)])
    p.line([(119, yw), (140, yg), (388, yg)], LINE, LW)
    reeds(p, 111, yw + 1, 5, 25, 15, seed=3, lean=-.12)
    tree(p, 232, yg, 98, 23, back=True); tree(p, 252, yg, 120, 28)
    person(p, 180, yg - .8, 'run', d=1)
    cyclist(p, 326, yg - .8, d=-1)


def _seats(p):
    yw = 195.0
    # the far bank: fields in stripes of crops, a low sun over them
    x0, x1, yb = 14.0, 116.0, 186.0; n = 48
    hill = [(x0 + (x1 - x0) * i / n, yb - 26 * math.sin(math.pi * i / n) ** .62) for i in range(n + 1)]
    mask = p.layer(); mask.poly(hill, WHITE); lay = p.layer(); vp = (60, 128)
    cols = [R['sage'], R['beige_d'], R['sage_l'], mix(R['khaki'], R['beige'], .45), R['sage'], R['beige_d'], R['sage_l'], R['beige_d'], R['sage']]
    for i, c in enumerate(cols):
        a = x0 - 30 + (x1 - x0 + 60) * i / len(cols); b = x0 - 30 + (x1 - x0 + 60) * (i + 1) / len(cols)
        lay.poly([(a, yb + 3), (b, yb + 3), vp], c)
    p.paste(lay, mask)
    sun(p, 60, 112)
    p.poly([(112, yb), (122, yw), (232, yw)] + _smooth([(232, yw), (226, 204), (204, 215), (166, 221), (136, 214), (122, yw)], 2, closed=False), R['water'])
    p.poly(_smooth([(122, yw), (232, yw), (226, 204), (204, 215), (166, 221), (136, 214)], 2), R['water'])
    p.rect(122, yw, 232, yw + 4, fill=R['water'])
    waves(p, 140, 180, 203); waves(p, 168, 214, 209, wl=17)
    p.line([(12, yb), (112, yb), (122, yw)], LINE, LW)
    reeds(p, 121, yw, 4, 19, 10, seed=5, lean=.1)
    # the timber terrace stepping down to the water
    st = [(204, 189), (238, 189), (238, 178.5), (274, 178.5), (274, 168), (310, 168), (310, 157.5), (390, 157.5)]
    p.line([(209, 189), (209, 206)], LINE, LF); p.line([(231, 189), (231, 203)], LINE, LF)
    band(p, st, RUN); p.line(st, LINE, LW)
    tree(p, 356, 157.5, 112, 27)
    s = bench(p, 338, 156.8, d=-1); person(p, s[0], s[1], 'sit_back', d=-1)
    person(p, 290, 167.2, 'sit_point', d=-1)
    person(p, 253, 177.7, 'sit', d=-1)


def _shops(p):
    yg = 210.0; x0, x1 = 96.0, 296.0
    tree(p, 52, yg, 112, 27)
    front(p, x0, x1, yg, 5, shop=True, bays=8, balc={(1, 1), (2, 1), (3, 1), (4, 1), (1, 6), (2, 6), (3, 6), (4, 6)})
    shop_window(p, 106, 166, yg); shop_window(p, 178, 198, yg, awning=False, door=188); shop_window(p, 210, 286, yg)
    ground(p, 14, 388, yg, [(14, 388, PAVE)])
    person(p, 136, yg - .8, 'walk', d=1)
    cx = 343.0; parasol(p, cx, yg - .8); table(p, cx, yg - .8)
    for d in (1, -1):
        s = bench(p, cx - d * 23, yg - .8, d=d, light=True); person(p, s[0], s[1], 'sit', d=d)


def _homes(p):
    yg = 208.0
    tree(p, 200, yg, 92, 21, back=True)
    for x0, x1, b in ((14, 102, 2), (298, 386, 0)):
        front(p, x0, x1, yg, 4, bays=3, balc={(1, b), (2, b), (3, b)}, door=1)
    ground(p, 10, 390, yg, [(102, 298, GRASS)])
    tree(p, 136, yg, 118, 28); tree(p, 268, yg, 104, 25)
    s = bench(p, 172, yg - .8, d=1); person(p, s[0], s[1], 'sit', d=1)
    child(p, 240, yg - .8, 'play', d=-1); p.disc((218, yg - 4.6), 3.6, R['red'])


def _school(p):
    yb = 170.0
    # the court: a flat ground seen from above, its lines in white
    q = [(126, 181), (372, 181), (390, 221), (106, 221)]
    M = lambda u, v: ((1 - u) * (1 - v) * q[0][0] + u * (1 - v) * q[1][0] + u * v * q[2][0] + (1 - u) * v * q[3][0],
                      (1 - u) * (1 - v) * q[0][1] + u * (1 - v) * q[1][1] + u * v * q[2][1] + (1 - u) * v * q[3][1])
    p.poly(q, RUN)
    wl = lambda pts: p.line([M(u, v) for u, v in pts], WHITE, 1.3)
    wl([(.04, .12), (.96, .12), (.96, .88), (.04, .88), (.04, .12)])
    wl([(.96, .30), (.74, .30), (.74, .70), (.96, .70)])
    wl([(.74 - .075 * math.sin(math.radians(t)), .5 - .20 * math.cos(math.radians(t))) for t in range(0, 181, 10)])
    wl([(.96 - .46 * math.sin(math.radians(t)), .5 - .38 * math.cos(math.radians(t))) for t in range(0, 181, 6)])
    # the school: deep red, two floors, ribbon windows, a small flag
    x0, x1, top = 24.0, 236.0, yb - 2 * 37
    p.rect(x0, top, x1, yb, fill=R['red'])
    for f in range(2):
        y1 = yb - f * 37 - 9; p.rect(x0 + 9, y1 - 17, x1 - 9, y1, fill=mix(WHITE, R['salmon'], .35))
        for i in range(1, 12): xx = x0 + 9 + (x1 - x0 - 18) * i / 12; p.line([(xx, y1 - 17), (xx, y1)], R['red'], LF, cap=False)
    p.rect(118, yb - 28, 142, yb, fill=R['red']); p.rect(121, yb - 25, 139, yb, fill=mix(WHITE, R['salmon'], .35)); p.line([(130, yb - 25), (130, yb)], R['red'], LF, cap=False)
    p.rect(x0, top, x1, yb, line=LINE, w=LW)
    p.line([(54, top), (54, top - 38)], LINE, 1.3); p.poly([(55, top - 38), (74, top - 32.5), (55, top - 27)], R['orange'])
    ground(p, 12, 330, yb)
    tree(p, 286, yb, 108, 26)
    # the hoop
    hx, hy = 362.0, 199.0
    p.line([(hx, hy), (hx, hy - 62), (hx - 7, hy - 70)], FIG, 2.0); p.line([(hx - 8, hy - 60), (hx - 8, hy - 82)], FIG, 2.6)
    p.line([(hx - 9, hy - 66), (hx - 21, hy - 66)], R['orange'], 1.6)
    for t in (0, .5, 1): p.line([(hx - 10 - 10 * t, hy - 66), (hx - 12 - 6 * t, hy - 57)], FIG, 0.8)
    # children in the yard
    child(p, 262, 204, 'shoot', d=1); p.disc((300, 122), 4.2, R['orange'])
    arc = [(271 + (341 - 271) * t, 173 - 62 * t + 0 - 150 * t * (1 - t) * .9 + 14 * t) for t in [i / 20 for i in range(21)]]
    for a, b in zip(arc[1:-1:2], arc[2::2]): pass
    child(p, 196, 210, 'play', d=1); child(p, 150, 201, 'cheer', d=1)


def _entrances(p):
    grey = mix(LINE, WHITE, .45)
    ys0, ys1 = 96.0, 138.0; xr0, xr1 = 176.0, 228.0
    p.rect(12, ys0, 388, ys1, fill=R['beige'])
    p.rect(xr0, 8, xr1, 222, fill=ROAD)
    for a, b in ((12, ys0 - 6), (ys1 + 6, 218)): p.dash(((xr0 + xr1) / 2, a), ((xr0 + xr1) / 2, b), WHITE, 1.6, 8, 6)
    for i in range(5): xx = xr0 + 4.7 + i * 9.4; p.rect(xx, ys0 + 3, xx + 5, ys1 - 3, fill=WHITE)
    # the low white houses of Los Llanos
    hs = [(30, 58, 62, 88), (68, 62, 96, 88), (102, 56, 134, 88), (140, 64, 166, 88), (44, 26, 72, 50), (80, 30, 112, 54), (120, 28, 150, 50)]
    for x0, y0, x1, y1 in hs + [(a, 234 - d, c, 234 - b) for a, b, c, d in hs]:
        p.rect(x0, y0, x1, y1, fill=WHITE, line=grey, w=LF)
        if x1 - x0 > y1 - y0: p.line([(x0 + 5, (y0 + y1) / 2), (x1 - 5, (y0 + y1) / 2)], grey, LF);
        else: p.line([((x0 + x1) / 2, y0 + 5), ((x0 + x1) / 2, y1 - 5)], grey, LF)
    # the new blocks: green roofs, shared gardens between them
    for m in (0, 1):
        f = (lambda y: y) if m == 0 else (lambda y: 234 - y)
        p.rect(248, f(44), 360, f(66), fill=R['sage_l'])
        for tx in (270, 304, 338): p.disc((tx, f(55)), 6.5, TREE)
        for x0, y0, x1, y1 in ((246, 26, 362, 44), (240, 66, 372, 88)):
            ya, yb_ = sorted((f(y0), f(y1))); p.rect(x0, ya, x1, yb_, fill=WHITE); p.rect(x0 + 3, ya + 3, x1 - 3, yb_ - 3, fill=R['roof']); p.rect(x0, ya, x1, yb_, line=LINE, w=LF)
    # soft arrows in and out along the street
    ar = mix(R['teal'], R['water'], .22)
    def arrow(xa, xb, y, w=8.0, hl=13.0, hw=8.5):
        s = 1 if xb > xa else -1
        p.poly([(xa, y - w / 2), (xb - s * hl, y - w / 2), (xb - s * hl, y - hw), (xb, y), (xb - s * hl, y + hw), (xb - s * hl, y + w / 2), (xa, y + w / 2)], ar)
    arrow(20, 168, 108); arrow(236, 382, 108); arrow(382, 236, 127); arrow(168, 20, 127)
    person(p, 92, 135, 'walk', d=1); cyclist(p, 306, 135, d=-1)


def _bridges(p):
    yg, yw = 172.0, 191.0
    tree(p, 70, yg, 96, 22, back=True); tree(p, 330, yg, 100, 23, back=True)
    p.poly(_smooth([(106, yw), (294, yw), (286, 203), (250, 216), (200, 220), (150, 216), (114, 203)], 2), R['water'])
    p.rect(110, yw, 290, yw + 5, fill=R['water'])
    waves(p, 134, 186, 201); waves(p, 196, 262, 208, wl=17)
    for s, xs in ((1, (12, 92, 112)), (-1, (388, 308, 288))):
        band(p, [(xs[0], yg), (xs[1], yg), (xs[2], yw)], GRASS, (0, SOIL)); p.line([(xs[0], yg), (xs[1], yg), (xs[2], yw)], LINE, LW)
    reeds(p, 114, yw + 1, 4, 20, 11, seed=7, lean=.1); reeds(p, 287, yw + 1, 5, 23, 13, seed=11, lean=-.12)
    # the footbridge: a light deck arching from bank to bank, a thin railing
    xa, xb, rise = 78.0, 322.0, 25.0
    yd = lambda x: yg - 1 - rise * (1 - ((x - (xa + xb) / 2) / ((xb - xa) / 2)) ** 2)
    sl = lambda x: math.atan(rise * 2 * (x - (xa + xb) / 2) / ((xb - xa) / 2) ** 2 * -1) * -1
    xs = [xa + (xb - xa) * i / 60 for i in range(61)]
    p.poly([(x, yd(x)) for x in xs] + [(x, yd(x) + 4.6) for x in reversed(xs)], WHITE)
    p.line([(x, yd(x)) for x in xs], LINE, LW); p.line([(x, yd(x) + 4.6) for x in xs], LINE, LF)
    person(p, 158, yd(158) - .8, 'walk', d=1)
    cyclist(p, 238, yd(238) - .8, d=1, a=-math.atan(2 * rise * (238 - (xa + xb) / 2) / ((xb - xa) / 2) ** 2))
    p.line([(x, yd(x) - 12.5) for x in xs], LINE, LF)
    for i in range(0, 61, 4): p.line([(xs[i], yd(xs[i]) - 12.5), (xs[i], yd(xs[i]))], LINE, 0.8, cap=False)
    tree(p, 40, yg, 114, 27); tree(p, 358, yg, 112, 26)


def _avenue(p):
    yg = 208.0
    tree(p, 104, yg, 112, 26); tree(p, 300, yg, 112, 26)
    front(p, 12, 60, yg, 4, shop=True, bays=2, balc={(2, 1)})
    shop_window(p, 19, 53, yg)
    front(p, 340, 388, yg, 4, bays=2, balc={(1, 0), (3, 0)}, door=1)
    ground(p, 8, 392, yg, [(60, 124, PAVE), (124, 174, CYCLE), (174, 280, ROAD), (280, 340, PAVE)])
    person(p, 80, yg - .8, 'walk', d=1)
    cyclist(p, 149, yg - .8, d=1)
    car(p, 228, yg - .8, d=-1)
    person(p, 322, yg - .8, 'walk', d=-1)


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
