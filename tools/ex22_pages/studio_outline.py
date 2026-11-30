"""Presentation · an outline drawn by hand in the Map Studio (the owner's red line round the city, 30 Nov 2026: "I drew you the
limits in red — make them like that, but smooth, nicer and tidier"), turned into a clean ring in EPSG:25830.
The sheet's red line pieces (Map Studio items: line / pen strokes in sheet pixels) are chained in the order they were drawn into
one closed ring, put on the map's frame (the sheet is the 16:9 slide image of that frame), resampled every 10 m and smoothed
along its length with a Gaussian of SIGMA_M metres (default 80; mode wrap, so the ring stays closed): the hand's jitter and
corners go, the shape the owner drew stays (no snapping to roads, nothing added).
Usage: python3 tools/ex22_pages/studio_outline.py <sheet.json from the studio db> <frame.json> <out.json>
  env SHEET_W, SHEET_H (the sheet image's size, default 3840 x 2160), SIGMA_M, COLOUR (only strokes of this colour, default #992B2A).
  Writes {"ring": [[x, y], ...], "epsg": 25830, ...} — read by city_decline_map.py (CITY_POLY=<out.json>).
Not part of the site or of the tests."""
import sys, os, json
import numpy as np
from scipy.ndimage import gaussian_filter1d

SHEET, FRM, OUT = sys.argv[1:4]
X0, Y0, X1, Y1 = json.load(open(FRM))['frame']
SW, SH = int(os.environ.get('SHEET_W', 3840)), int(os.environ.get('SHEET_H', 2160))
SIG = float(os.environ.get('SIGMA_M', 80)); COL = os.environ.get('COLOUR', '#992B2A').lower()
d = json.load(open(SHEET)); d = d.get('data', d)
segs = [it['pts'] for it in d['items'] if it['t'] in ('line', 'pen') and it.get('c', '').lower() == COL]
pts = [list(segs[0][0]), list(segs[0][-1])] if len(segs[0]) == 2 else [list(p) for p in segs[0]]
for s in segs[1:]:                                    # chain in drawing order, each piece the way round that meets the last point
    a, b = s[0], s[-1]
    if np.hypot(b[0] - pts[-1][0], b[1] - pts[-1][1]) < np.hypot(a[0] - pts[-1][0], a[1] - pts[-1][1]): s = s[::-1]
    pts += [list(p) for p in (s[1:] if np.hypot(s[0][0] - pts[-1][0], s[0][1] - pts[-1][1]) < 3 else s)]
P = np.array(pts, float)
xy = np.column_stack([X0 + P[:, 0] * (X1 - X0) / SW, Y1 - P[:, 1] * (Y1 - Y0) / SH])   # sheet px → EPSG:25830
ring = np.vstack([xy, xy[:1]])                         # closed
L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(ring, axis=0).T))])
t = np.arange(0, L[-1], 10.0)                          # every 10 m
rs = np.column_stack([np.interp(t, L, ring[:, 0]), np.interp(t, L, ring[:, 1])])
sm = np.column_stack([gaussian_filter1d(rs[:, i], SIG / 10.0, mode='wrap') for i in (0, 1)])
area = lambda r: 0.5 * abs(np.dot(r[:, 0], np.roll(r[:, 1], 1)) - np.dot(r[:, 1], np.roll(r[:, 0], 1)))
json.dump(dict(ring=[[round(x, 1), round(y, 1)] for x, y in sm], epsg=25830, sigma_m=SIG, pieces=len(segs),
               drawn_km2=round(area(xy) / 1e6, 3), smoothed_km2=round(area(sm) / 1e6, 3)), open(OUT, 'w'))
print('pieces', len(segs), '| perimeter %.1f km' % (L[-1] / 1000), '| area drawn %.2f km², smoothed %.2f km²' % (area(xy) / 1e6, area(sm) / 1e6), '→', OUT)
