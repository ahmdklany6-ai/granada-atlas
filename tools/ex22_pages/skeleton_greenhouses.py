"""Unit 03, the programme map of alternative 1 with the greenhouses (owner, 28 Dec 2026): the same 26 greenhouses, in the same place, as on building_principles.py. Same arguments and language as skeleton_mixed.py; nothing else on the map changes.
They stand inside the fields, so the areas of the key stay as they were and the greenhouses get a row of their own under the river park."""
import os
_g = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'skeleton_mixed.py')).read(); assert _g.rstrip().endswith('exec(_m)')
_g = _g.rstrip()[:-len('exec(_m)')] + r'''
_q("add(I, 'River', L5(", """_N = max(base.exterior.coords, key=lambda p: p[1]); _an = math.degrees(math.atan2(_N[1] - 4110220, _N[0] - 441750)); _c = (442530, 4110022); _tn = lambda *b: affinity.rotate(box(_c[0] + b[0], _c[1] + b[1], _c[0] + b[2], _c[1] + b[3]), _an, origin=_c)
GH = _tn(-139, -131, 139, 131).intersection(ZN['Fields'][1]).difference(LN((770, 498), (905, 612), (1085, 632)).buffer(9)); GH = max(parts(GH), key=lambda z: z.area); GL = [q for i in range(3) for j in range(9) for q in [_tn(-119 + i * 90, -118.5 + j * 28, -61 + i * 90, -105.5 + j * 28)] if GH.contains(q)]
print('greenhouses', len(GL), 'area km2 %.3f' % (GH.area / 1e6), 'glass m2 %.0f' % sum(q.area for q in GL))
add(I, 'Greenhouses', F5(GH, GHB), *[F5(q, '#FFFFFF', RVR, 6) for q in GL]); add(I, 'River', L5(""")
_q("CREAM, FLD,", "GHB = '#C9D9D8'; CREAM, FLD,")
_q("hx = kx + 1500;", """s += '<rect x="%.0f" y="%.0f" width="96" height="50" fill="%s"/>' % (kx, y + 176 - 41, GHB) + ''.join('<rect x="%.0f" y="%.0f" width="34" height="11" fill="#fff" stroke="%s" stroke-width="4"/>' % (kx + a, y + 176 - 41 + b, RVR) for a in (9, 53) for b in (9, 30)) + T(kx + 128, y + 176, 'Greenhouses, inside the fields') + T(kx + 1120, y + 176, km(GH.area), a='end'); hx = kx + 1500;""")
exec(_m)
'''
exec(_g)
