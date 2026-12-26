"""Unit 03, the programme map as a bubble diagram (owner, 26 Dec 2026): same colours, background, streets, trains and key as skeleton_programme_v4.py, whose code it runs;
only the areas are drawn as round bubbles in flat colour, straight sides and round corners. The areas in the key are those of the plan, not of the bubbles. Same arguments as v4."""
import os
_s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'skeleton_programme_v4.py')).read()
def _q(a, b):
    global _s
    assert _s.count(a) == 1, (_s.count(a), a); _s = _s.replace(a, b)
_q("I = '2 Our plan, areas'; add(I, 'River park', F5(RP2, '#AEB284'))", '''I = '2 Our plan, areas'
from shapely import maximum_inscribed_circle
def blob(z, gap=7, cap=120, arm=13, tidy=9):                                                                                  # round it as far as its width lets, keep its narrow arms -> one or more bubbles
    res = []
    for z in parts(z.buffer(-gap)):
        if z.area < 1500: continue
        z = max(parts(Polygon(z.exterior).simplify(tidy).buffer(0)), key=lambda q: q.area); R = min(cap, maximum_inscribed_circle(z).length * .62); op = lambda r: z.buffer(-r).buffer(r); g = op(R); a = min(R, arm); g = U([g] + [q.buffer(1) for q in parts(op(a).difference(g.buffer(1))) if q.area > 2600 and maximum_inscribed_circle(q).length > a * .8]).buffer(24).buffer(-34).buffer(10)
        for g in parts(g):
            if g.area < 1500: continue
            res.append(Polygon(g.exterior).simplify(.3))
    return res
def BUB(z, c, **k): return ''.join(one(F5(g, c)) for g in blob(z, **k))
add(I, 'River park', BUB(RP2, '#AEB284', gap=1, arm=6, tidy=2))''')
_q("*[F5(z, c, c, 1) for z in parts(g)]", "*[BUB(z, c, **({\"arm\": 99} if n == \"Labs\" else {\"arm\": 55, \"cap\": 150} if n == \"Fields\" else {\"arm\": 18, \"tidy\": 14} if n[:3] in (\"Han\", \"Gar\") else {})) for z in parts(g.difference(PG_((1268, 433), (1331, 496), (1360, 496), (1360, 400), (1268, 400))) if n[:3] == \"Han\" else g)]")
_q('''return '<rect x="%.0f" y="%.0f" width="96" height="50" fill="%s"/>%s' % (kx, y - 41, c, ls)''', '''return '<path d="M%sZ" fill="%s"/>' % ('L'.join('%.1f %.1f' % (kx + 48 + 48 * math.cos(a), y - 16 + 27 * math.sin(a)) for a in [i * 6.2832 / 40 for i in range(40)]), c)''')
exec(_s)
