"""Unit 03, the programme map as a bubble diagram (owner, 26 Dec 2026): same colours, background, streets, trains and key as skeleton_programme_v4.py, whose code it runs;
only the areas are drawn as round bubbles with marker strokes. The areas in the key are those of the plan, not of the bubbles. Same arguments as v4."""
import os
_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'skeleton_programme_v4.py')).read()
def _q(a, b):
    global _s
    assert _s.count(a) == 1, (_s.count(a), a); _s = _s.replace(a, b)
_q("I = '2 Our plan, areas'; add(I, 'River park', F5(RP2, '#AEB284'))", '''I = '2 Our plan, areas'
import random
from shapely import maximum_inscribed_circle
rn = random.Random(11)
def mix(c, t, k): f = lambda h: [int(h[i:i + 2], 16) for i in (1, 3, 5)]; return '#%02X%02X%02X' % tuple(round(a + (b - a) * k) for a, b in zip(f(c), f(t)))
def blob(z, gap=7, cap=120, arm=13):                                                                                  # round it as far as its width lets, keep its narrow arms, then let the edge breathe a little -> one or more bubbles
    res = []
    for z in parts(z.buffer(-gap)):
        if z.area < 1500: continue
        z = Polygon(z.exterior); R = min(cap, maximum_inscribed_circle(z).length * .62); op = lambda r: z.buffer(-r).buffer(r); g = op(R); a = min(R, arm); g = U([g] + [q.buffer(1) for q in parts(op(a).difference(g.buffer(1))) if q.area > 2600 and maximum_inscribed_circle(q).length > a * .8]).buffer(20).buffer(-20)
        for g in parts(g):
            if g.area < 1500: continue
            l = g.exterior; n = max(40, int(l.length / 12)); w = maximum_inscribed_circle(g).length; m = max(2, round(l.length / 330)); p1, p2 = rn.uniform(0, 6.28), rn.uniform(0, 6.28); am = min(6, w * .07); pts = []
            for k in range(n): d = l.length * k / n; a_, b = l.interpolate(d), l.interpolate((d + 3) % l.length); h = math.dist((a_.x, a_.y), (b.x, b.y)) or 1; o = am * (math.sin(6.283 * m * k / n + p1) + .6 * math.sin(6.283 * (2 * m + 1) * k / n + p2)); pts.append((a_.x - (b.y - a_.y) / h * o, a_.y + (b.x - a_.x) / h * o))
            e = min(5, w * .3); res += parts(Polygon(pts).buffer(e).buffer(-2 * e).buffer(e))
    return res
def BUB(z, c, **k): return ''.join(BU1(g, c) for g in blob(z, **k))
def BU1(g, c):
    s = F5(g, c); an = rn.uniform(8, 52); x0, y0, x1, y1 = g.bounds; L_ = math.hypot(x1 - x0, y1 - y0); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; t = -L_ / 2; ca, sa = math.cos(math.radians(an)), math.sin(math.radians(an)); inn = g.buffer(-3)
    while t < L_ / 2:                                                                                                # broad marker strokes, a shade lighter or darker
        w = rn.uniform(16, 34); u0, u1 = -L_ / 2 + rn.uniform(0, L_ * .25), L_ / 2 - rn.uniform(0, L_ * .25); f = lambda u, v: (cx + u * ca - v * sa, cy + u * sa + v * ca); mid = [(u0 + (u1 - u0) * i / 8, t + rn.uniform(-3, 3)) for i in range(9)]
        q = LineString([f(*e) for e in mid]).buffer(w / 2).intersection(inn); s += ''.join(F5(e, mix(c, *rn.choice((('#FFFFFF', .07), ('#FFFFFF', .13), ('#29100C', .03))))) for e in parts(q) if e.geom_type == 'Polygon' and e.area > 400); t += w * rn.uniform(1.1, 2.1)
    return one(s + F5(g.buffer(1.5).difference(g.buffer(-4.5)), mix(c, '#29100C', .16)))                               # the darker rim a marker leaves
add(I, 'River park', BUB(RP2, '#AEB284', gap=1, arm=6))''')
_q("*[F5(z, c, c, 1) for z in parts(g)]", "*[BUB(z, c, **({\"arm\": 99} if n == \"Labs\" else {\"arm\": 55, \"cap\": 150} if n == \"Fields\" else {})) for z in parts(g)]")
_q('''return '<rect x="%.0f" y="%.0f" width="96" height="50" fill="%s"/>%s' % (kx, y - 41, c, ls)''', '''return '<path d="M%sZ" fill="%s"/>' % ('L'.join('%.1f %.1f' % (kx + 48 + (48 + 2 * math.sin(3 * a + y)) * math.cos(a), y - 16 + 27 * math.sin(a)) for a in [i * 6.2832 / 40 for i in range(40)]), c)''')
exec(_s)
