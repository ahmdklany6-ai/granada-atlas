"""Folded sheet: walking from Churriana to Alhendín round the base (owner, 26 Dec 2026), in the style of the other maps of the sheet.
usage: sheet_maps.py's arguments; writes walk.svg. The way and its lengths come from data/vec/base_edge.json (OSM walking network)."""
import os
_w = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sheet_maps.py')).read(); exec(_w[:_w.index('rd = lambda n')].replace('import os, sys, cv2', 'import os, sys, cv2'))
_r = next(f for f in json.load(open('data/vec/base_edge.json'))['features'] if f['properties'].get('r') == 'churriana_alhendin'); way = tr(_r['geometry']); a, b = way.coords[0], way.coords[-1]; p = _r['properties']; print(p, round(way.length))
m = Map('walk', 442750, 4109480, 5000, 1600, 1600); m.ground(1.5); m.base('#F1DEDC', 7, RED)
st = LineString([a, b]); m.lines([st], '#fff', 16); m.lines([st], INK, 7, 'stroke-dasharray="22 14" style="stroke-linecap:butt"'); m.lines([way], '#fff', 26); m.lines([way], WALK, 16)
for q in (a, b): x, y = m.f(*q); m.add('<circle cx="%.1f" cy="%.1f" r="17" fill="#fff" stroke="%s" stroke-width="10"/>' % (x, y, INK))
m.t(a[0], a[1] + 230, 'CHURRIANA DE LA VEGA', 44); m.t(b[0] + 170, b[1] - 60, 'ALHENDÍN', 44, a='start'); m.t(443330, 4110150, 'AIR BASE', 44, RED); m.t(441050, 4109720, 'LAS GABIAS', 36, '#8A8784'); m.t(444650, 4110560, 'ARMILLA', 36, '#8A8784')
m.t(441120, 4108700, '%.1f km on foot' % (p['walk_m'] / 1000), 50, WALK); m.t(442740, 4109300, '%.1f km straight' % (p['straight_m'] / 1000), 42, a='start'); m.save()
