"""Exercise 2.2 · the drawing language of the triangle programme sheets (owner, 5 Dec 2026: "draw me a programme from the things I
wrote, then make them 3D in these colours and in this style" — the reference: a diagram of a climate-resilient quarter).
Taken from the reference, for clarity only: its COLOURS (measured from the image: salmon, deep red, terracotta, orange, beige, sage and
roof green, teal) and its GRAPHIC LANGUAGE (a white town of pale volumes, the plan in colour with fine façade lines and green roofs,
small round trees, round white callouts with a small drawing and a caption, soft wide arrows with words along them). The composition
is ours (callouts on leaders round our own scene; no ring).
These colours are the sheet's own, by the owner's wish — the website's colours still come only from js/palette.js.
RAxo extends axo.Axo with the kinds of this language; bubble() and soft_arrow() draw on the finished picture.
Not part of the site or of the tests."""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from shapely.geometry import Polygon, LineString, Point
import axo
from axo import Axo, fnt, mix, polys, lines

WHITE = (255, 255, 255)
REF = dict(                      # measured from the owner's reference image (k-means of its coloured pixels + point samples)
    salmon=(250, 218, 206), salmon_d=(241, 202, 186), red=(173, 85, 83), red_soft=(196, 133, 126),
    terra=(216, 152, 120), terra_d=(200, 120, 88), orange=(232, 168, 72), yellow=(232, 184, 72), khaki=(200, 168, 104),
    beige=(248, 238, 217), beige_d=(231, 217, 181), sage=(200, 201, 173), sage_l=(226, 229, 211), roof=(150, 160, 137), roof_d=(116, 135, 122),
    teal=(191, 219, 221), teal_m=(167, 194, 192), water=(103, 136, 143), water_d=(56, 104, 104), pine=(77, 95, 90),
    line=(58, 62, 61), grey=(107, 107, 107), ctx_l=(246, 246, 245), ctx_d=(229, 229, 227), ctx_edge=(214, 214, 212),
)
R = REF


def hexc(c): return '#%02X%02X%02X' % tuple(c)


class RAxo(Axo):
    """axo.Axo in the reference's language. Kinds: 'ctx' the town as it is (white tops, pale grey sides, no lines) · 'flat' homes
    (white, a fine grid of floors and bays, a green roof inside a white parapet) · 'mixed' the same above an orange ground floor of
    shop windows · 'plinth' the shops' base, a step wider than the building (its orange rim shows from above) · 'school' (deep red,
    ribbon windows) · 'deck' a seating terrace of boards · 'bridge' a footbridge · 'kiosk' a small park pavilion."""
    def __init__(self, W, H, fit, az, el, box_px, ss=2, zfit=14.0):
        axo.PAPER = WHITE
        super().__init__(W, H, fit, az, el, box_px, ss=ss, zfit=zfit, bg=WHITE)
        self.shadow_col = (96, 100, 98)

    def solid(self, g, z0, z1, kind='ctx', cast=True, **kw):
        for q in polys(g):
            if q.area < 2 or z1 <= z0: continue
            o = dict(g=q.simplify(0.15), z0=z0, z1=z1, kind=kind, fade=0.0, detail=True, shop=False, gable=0.0); o.update(kw)
            self.q.append(('solid', self.depth(q.centroid.x, q.centroid.y, 0), o))
            if cast: self.casters.append((q, z1, 0.55 if kind == 'ctx' else 1.0))

    def tree(self, x, y, r=3.0, tone='park', fade=0.0):
        self.q.append(('tree', self.depth(x, y, 0), (x, y, r, tone, fade)))

    # ---- faces
    def _wall(self, a, b, o, lit):
        d, P = self.d, self.P; z0, z1, kind = o['z0'], o['z1'], o['kind']
        pts = [P(*a, z0), P(*b, z0), P(*b, z1), P(*a, z1)]
        at = lambda t, z: P(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z)
        quad = lambda t0, t1, zb, zt, col, out=None: d.polygon([at(t0, zb), at(t1, zb), at(t1, zt), at(t0, zt)], fill=col, outline=out)
        L_ = math.hypot(b[0] - a[0], b[1] - a[1])
        if kind == 'ctx':
            f = o.get('fade', 0.0)
            d.polygon(pts, fill=mix(mix(R['ctx_d'], R['ctx_l'], lit), WHITE, f)); d.line([pts[3], pts[2]], fill=mix(R['ctx_edge'], WHITE, f), width=self.px(0.5)); return
        if kind == 'plinth':
            d.polygon(pts, fill=mix(mix(R['orange'], R['terra_d'], 0.45), R['orange'], lit), outline=R['line'], width=self.px(0.6))
            n = max(1, int(L_ / 4.5))
            if L_ > 5:
                for i in range(n): quad((i + 0.16) / n, (i + 0.84) / n, z0 + 0.5, z1 - 1.0, mix(R['beige'], WHITE, 0.35 + 0.4 * lit))
            return
        if kind == 'deck':
            d.polygon(pts, fill=mix(R['terra_d'], R['terra'], lit), outline=mix(R['terra_d'], R['line'], 0.4), width=self.px(0.5)); return
        if kind == 'bridge':
            d.polygon(pts, fill=mix((222, 222, 220), WHITE, lit), outline=R['line'], width=self.px(0.6)); return
        if kind == 'kiosk':
            d.polygon(pts, fill=mix(mix(R['orange'], R['terra_d'], 0.45), R['orange'], lit), outline=R['line'], width=self.px(0.6)); return
        if kind == 'school':
            d.polygon(pts, fill=mix(mix(R['red'], R['line'], 0.18), R['red'], lit), outline=R['line'], width=self.px(0.7))
            if L_ > 4:
                for zb in np.arange(z0, z1 - 1.5, 3.8):
                    m0, m1 = 1.0 / L_, 1 - 1.0 / L_
                    if m1 > m0: quad(m0, m1, zb + 1.1, zb + 2.7, mix(WHITE, R['salmon'], 0.25 + 0.3 * (1 - lit)))
            return
        # 'flat' and 'mixed': white, a fine grid of floors and bays
        base = mix((236, 238, 237), WHITE, lit)
        d.polygon(pts, fill=base)
        zs = z0
        if kind == 'mixed' and o.get('shop_floor', True) and z0 < 0.5:                 # the orange ground floor (seen where no plinth is drawn)
            quad(0, 1, z0, z0 + 4.2, mix(mix(R['orange'], R['terra_d'], 0.45), R['orange'], lit)); zs = z0 + 4.2
        grid = mix((150, 157, 155), (196, 201, 199), lit)
        if L_ > 2.5:
            for zf in np.arange(zs + 3.0, z1 - 0.6, 3.0): d.line([at(0, zf), at(1, zf)], fill=grid, width=self.px(0.5))
            n = max(1, int(round(L_ / 3.4)))
            for i in range(1, n): d.line([at(i / n, zs), at(i / n, z1)], fill=mix(grid, base, 0.45), width=self.px(0.4))
            if o.get('accent') and L_ > 9:                                               # a few warm loggias, as accents
                rg = random.Random(int(a[0] * 3 + a[1] * 7) % 9973); nf = int((z1 - zs) / 3.0)
                for _ in range(max(1, n // 5)):
                    i = rg.randrange(n); k = rg.randrange(max(1, nf))
                    quad((i + 0.12) / n, (i + 0.88) / n, zs + k * 3.0 + 0.3, zs + k * 3.0 + 2.7, mix(R[o['accent']], WHITE, 0.15 + 0.25 * lit))
        d.line(pts + [pts[0]], fill=R['line'], width=self.px(0.7))

    def _roof(self, ring, o):
        d, P = self.d, self.P; z1, kind = o['z1'], o['kind']
        pts = [P(x, y, z1) for x, y in ring]; pg = Polygon(ring)
        if kind == 'ctx':
            d.polygon(pts, fill=WHITE, outline=mix(R['ctx_edge'], WHITE, o.get('fade', 0.0)), width=self.px(0.5)); return
        if kind == 'plinth':
            d.polygon(pts, fill=mix(R['orange'], WHITE, 0.22), outline=R['line'], width=self.px(0.6)); return
        if kind == 'kiosk':
            d.polygon(pts, fill=mix(R['orange'], WHITE, 0.3), outline=R['line'], width=self.px(0.6)); return
        if kind == 'deck':
            d.polygon(pts, fill=mix(R['terra'], WHITE, 0.12), outline=mix(R['terra_d'], R['line'], 0.4), width=self.px(0.5))
            r = list(pg.minimum_rotated_rectangle.exterior.coords)
            e = max(((r[i], r[i + 1]) for i in range(4)), key=lambda e: math.dist(e[0], e[1])); sh = min(((r[i], r[i + 1]) for i in range(4)), key=lambda e: math.dist(e[0], e[1]))
            n = max(2, int(math.dist(sh[0], sh[1]) / 1.6)); vx, vy = e[1][0] - e[0][0], e[1][1] - e[0][1]
            for i in range(1, n):
                t = i / n; x, y = sh[0][0] + (sh[1][0] - sh[0][0]) * t, sh[0][1] + (sh[1][1] - sh[0][1]) * t
                s_ = LineString([(x - vx * 2, y - vy * 2), (x + vx * 2, y + vy * 2)]).intersection(pg)
                for l in lines(s_): d.line([P(*l.coords[0], z1), P(*l.coords[-1], z1)], fill=mix(R['terra_d'], WHITE, 0.25), width=self.px(0.4))
            return
        if kind == 'bridge':
            d.polygon(pts, fill=WHITE, outline=R['line'], width=self.px(0.7)); return
        if kind == 'school':
            d.polygon(pts, fill=WHITE, outline=R['line'], width=self.px(0.7))
            for q in polys(pg.buffer(-0.9, join_style=2)): d.polygon([P(x, y, z1) for x, y in q.exterior.coords], fill=mix(R['red_soft'], WHITE, 0.18))
            return
        d.polygon(pts, fill=WHITE, outline=R['line'], width=self.px(0.7))               # the parapet
        for q in polys(pg.buffer(-1.0, join_style=2)):
            d.polygon([P(x, y, z1) for x, y in q.exterior.coords], fill=R['roof'])
            for q2 in polys(q.buffer(-2.4, join_style=2)):                                # a lighter planted middle
                if q2.area > 12: d.polygon([P(x, y, z1) for x, y in q2.exterior.coords], fill=mix(R['roof'], R['sage'], 0.55))
        if o.get('cores', True):                                                         # stair heads: small white boxes along the middle
            r = list(pg.minimum_rotated_rectangle.exterior.coords)
            e = max(((r[i], r[i + 1]) for i in range(4)), key=lambda e: math.dist(e[0], e[1])); Ln = math.dist(e[0], e[1])
            sh = min(((r[i], r[i + 1]) for i in range(4)), key=lambda e: math.dist(e[0], e[1])); Ws = math.dist(sh[0], sh[1])
            if Ln > 16 and Ws > 9:
                c = pg.centroid; ux, uy = (e[1][0] - e[0][0]) / Ln, (e[1][1] - e[0][1]) / Ln; vx, vy = -uy, ux; n = max(1, int(Ln / 26))
                for i in range(n):
                    t = (i + 0.5) / n - 0.5; cx_, cy_ = c.x + ux * t * Ln, c.y + uy * t * Ln
                    bx = Polygon([(cx_ - ux * 2.2 - vx * 1.5, cy_ - uy * 2.2 - vy * 1.5), (cx_ + ux * 2.2 - vx * 1.5, cy_ + uy * 2.2 - vy * 1.5),
                                  (cx_ + ux * 2.2 + vx * 1.5, cy_ + uy * 2.2 + vy * 1.5), (cx_ - ux * 2.2 + vx * 1.5, cy_ - uy * 2.2 + vy * 1.5)])
                    if pg.buffer(-2.0).contains(bx):
                        top = [P(x, y, z1 + 1.6) for x, y in bx.exterior.coords]; bot = [P(x, y, z1) for x, y in bx.exterior.coords]
                        hull = Polygon(top + bot).convex_hull
                        d.polygon(list(hull.exterior.coords), fill=(232, 234, 233)); d.polygon(top, fill=WHITE, outline=R['line'], width=self.px(0.45))

    # ---- trees: a round head on a thin stem, a small shadow on the ground
    TREE = {'park': ((171, 186, 158), (139, 158, 131)), 'street': ((188, 198, 172), (150, 166, 140)), 'olive': ((158, 168, 132), (124, 138, 104)),
            'court': ((182, 196, 166), (146, 164, 136)), 'pale': ((226, 229, 222), (205, 209, 200))}

    def _tree(self, t):
        x, y, r, tone, fade = t; d = self.d
        fill, edge = self.TREE.get(tone, self.TREE['park'])
        k = self.s * self.scale_at(x, y) * self.ss; rx = r * k; ry = rx * 1.12
        bx, by = self.P(x, y, 0); cx, cy = self.P(x, y, 2.15 * r)
        if self.se < 0.999:                                                   # a view from the side: the stem shows
            d.line([(bx, by), (cx, cy + ry * 0.2)], fill=mix(edge, R['line'], 0.35), width=max(1, int(round(rx * 0.11))))
        else: ry = rx
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=fill + (232,), outline=edge + (255,), width=max(1, int(round(rx * 0.07))))
        d.ellipse([cx - rx * 0.62, cy - ry * 0.70, cx + rx * 0.22, cy + ry * 0.12], fill=mix(fill, WHITE, 0.30) + (150,))

    def flush(self, shadow=0.20):
        if self.casters or any(k == 'tree' for k, _, _ in self.q):
            sh = Image.new('L', self.big.size, 0); sd = ImageDraw.Draw(sh)
            for q, h, k in self.casters:
                t = (self.sun[0] * h, self.sun[1] * h); ring = list(q.exterior.coords); a_ = int(255 * k)
                sd.polygon([self.P(x + t[0], y + t[1], 0) for x, y in ring], fill=a_)
                for a, b in zip(ring, ring[1:]): sd.polygon([self.P(*a, 0), self.P(*b, 0), self.P(b[0] + t[0], b[1] + t[1], 0), self.P(a[0] + t[0], a[1] + t[1], 0)], fill=a_)
            sh = sh.filter(ImageFilter.GaussianBlur(2.0 * self.ss))
            ts = Image.new('L', self.big.size, 0); td = ImageDraw.Draw(ts)       # trees: a crisp little oval under each
            for kind, dep, t in self.q:
                if kind == 'tree':
                    x, y, r, tone, fade = t; o = (self.sun[0] * r * 0.9, self.sun[1] * r * 0.9); cx, cy = self.P(x + o[0], y + o[1], 0)
                    k = self.s * self.scale_at(x, y) * self.ss; rx = r * 0.95 * k; ry = rx * self.se
                    td.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=255 if tone != 'pale' else 110)
            ts = ts.filter(ImageFilter.GaussianBlur(0.6 * self.ss))
            self.big.paste(self.shadow_col, (0, 0), sh.point(lambda v: int(v * shadow)))
            self.big.paste((104, 116, 100), (0, 0), ts.point(lambda v: int(v * 0.34))); self.d = ImageDraw.Draw(self.big, 'RGBA')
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
        for dep, typ, o, geo, lit in sorted(faces, key=lambda f: -f[0]):
            if typ == 'wall': self._wall(geo[0], geo[1], o, lit)
            elif typ == 'roof': self._roof(geo, o)
            elif typ == 'tree': self._tree(o)
            elif typ == 'post':
                x, y, h, col, w, knob = o; self.d.line([self.P(x, y, 0), self.P(x, y, h)], fill=tuple(col), width=self.px(w))
        self.q, self.casters = [], []


# ------------------------------------------------------------------------------------------------ the final-size layer
def chaikin(pts, n=3):
    for _ in range(n):
        out = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            out += [(a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25), (a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75)]
        out.append(pts[-1]); pts = out
    return pts


def _resample(pts, step):
    L = LineString(pts); n = max(2, int(L.length / step)); return [(p.x, p.y) for p in (L.interpolate(i * L.length / n) for i in range(n + 1))]


def text_on_path(img, pts, text, size, col, weight='b', spacing=0.08, offset=0.5, flip_ok=True, alpha=255, halo=None):
    """letters set one by one along a path given in pixels (offset: 0…1, where the middle of the text sits along the path)"""
    L = LineString(pts)
    if flip_ok and pts[-1][0] < pts[0][0]: L = LineString(pts[::-1]); offset = 1 - offset
    f = fnt(weight, size); dm = ImageDraw.Draw(img)
    ws = [dm.textlength(ch, font=f) + spacing * size for ch in text]; tot = sum(ws)
    t = L.length * offset - tot / 2
    if tot > L.length * 0.98: return False
    for ch, w in zip(text, ws):
        p, q = L.interpolate(max(0, t)), L.interpolate(min(L.length, t + w)); m = L.interpolate(min(L.length, max(0, t + w / 2)))
        ang = math.degrees(math.atan2(-(q.y - p.y), q.x - p.x))
        if ch.strip():
            g = Image.new('RGBA', (int(size * 2.2), int(size * 2.2)), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
            gd.text((g.width / 2, g.height / 2), ch, font=f, fill=tuple(col) + (alpha,), anchor='mm', stroke_width=(max(2, int(size / 7)) if halo else 0), stroke_fill=(tuple(halo) + (255,)) if halo else None)
            g = g.rotate(ang, resample=Image.BICUBIC); img.alpha_composite(g, (int(m.x - g.width / 2), int(m.y - g.height / 2))) if img.mode == 'RGBA' else img.paste(g, (int(m.x - g.width / 2), int(m.y - g.height / 2)), g)
        t += w
    return True


def soft_arrow(img, pts, width, col, alpha=150, text=None, text_col=None, size=None, head=1.9, taper=0.0, smooth=3, text_offset=0.5):
    """a wide translucent arrow along a path in pixels (the picture must be RGBA), with words along it"""
    pts = chaikin(list(pts), smooth) if smooth else list(pts); pts = _resample(pts, max(6.0, width / 3))
    n = len(pts); hl = width * head * 0.95; L = LineString(pts)
    if L.length < hl * 1.6: return None
    body = [(p.x, p.y) for p in (L.interpolate(t) for t in np.linspace(0, L.length - hl, max(8, int(n * 0.9))))]
    left, right = [], []
    for i, p in enumerate(body):
        q, o = body[min(i + 1, len(body) - 1)], body[max(i - 1, 0)]; tx, ty = q[0] - o[0], q[1] - o[1]; nn = math.hypot(tx, ty) or 1; nx, ny = -ty / nn, tx / nn
        w_ = width * (1 - taper * (1 - i / (len(body) - 1))); left.append((p[0] + nx * w_ / 2, p[1] + ny * w_ / 2)); right.append((p[0] - nx * w_ / 2, p[1] - ny * w_ / 2))
    e = pts[-1]; b4 = body[-1]; tx, ty = e[0] - b4[0], e[1] - b4[1]; nn = math.hypot(tx, ty) or 1; ux, uy = tx / nn, ty / nn; nx, ny = -uy, ux
    shape = left + [(b4[0] + nx * width * head / 2, b4[1] + ny * width * head / 2), (e[0], e[1]), (b4[0] - nx * width * head / 2, b4[1] - ny * width * head / 2)] + right[::-1]
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).polygon(shape, fill=tuple(col) + (alpha,))
    img.alpha_composite(lay)
    if text:
        text_on_path(img, body, text, size or width * 0.56, text_col or mix(col, R['water_d'], 0.75), 'b', 0.10, text_offset)
    return body


def wrap(d, text, font, maxw):
    out = []
    for para in text.split('\n'):
        cur = ''
        for w in para.split():
            t = (cur + ' ' + w).strip()
            if d.textlength(t, font=font) <= maxw or not cur: cur = t
            else: out.append(cur); cur = w
        out.append(cur)
    return out


def bubble(img, c, r, picture, caption, col, anchor=None, size=30, title=None, pic_h=0.40, lead_w=4):
    """a round white callout: a thin coloured line, a small drawing (an RGBA picture), a short centred caption; a leader to the
    point it speaks about. The picture must be RGBA. Returns the disc as (cx, cy, r)."""
    cx, cy = c; d = ImageDraw.Draw(img, 'RGBA')
    if anchor:
        ax_, ay_ = anchor; dx, dy = ax_ - cx, ay_ - cy; n = math.hypot(dx, dy) or 1
        if n > r:
            d.line([(cx + dx / n * r, cy + dy / n * r), (ax_, ay_)], fill=tuple(col) + (255,), width=lead_w)
            d.ellipse([ax_ - 11, ay_ - 11, ax_ + 11, ay_ + 11], fill=WHITE + (255,), outline=tuple(col) + (255,), width=lead_w)
            d.ellipse([ax_ - 4, ay_ - 4, ax_ + 4, ay_ + 4], fill=tuple(col) + (255,))
    sh = Image.new('L', img.size, 0); ImageDraw.Draw(sh).ellipse([cx - r, cy - r + 8, cx + r, cy + r + 8], fill=70)
    sh = sh.filter(ImageFilter.GaussianBlur(14)); img.paste((120, 120, 118), (0, 0), sh); d = ImageDraw.Draw(img, 'RGBA')
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=WHITE + (255,), outline=tuple(col) + (255,), width=5)
    f = fnt('r', size); fb = fnt('b', size)
    rows = ([(title, fb)] if title else []) + [(l, f) for l in wrap(d, caption, f, r * 1.50)]
    th = len(rows) * size * 1.22; ph = r * 2 * pic_h; gap = size * 0.5; top = cy - (ph + gap + th) / 2 + r * 0.02
    if picture is not None:
        k = min(r * 1.56 / picture.width, ph / picture.height); pw, phh = int(picture.width * k), int(picture.height * k)
        p = picture.resize((pw, phh), Image.LANCZOS); img.alpha_composite(p, (int(cx - pw / 2), int(top + (ph - phh) / 2)))
    y = top + ph + gap + size * 0.6; d = ImageDraw.Draw(img, 'RGBA')
    for t, ff in rows:
        d.text((cx, y), t, font=ff, fill=(62, 62, 62, 255), anchor='mm'); y += size * 1.22
    return (cx, cy, r)
