"""Presentation · the ground model widened for the A1 plan (owner, 29 Nov 2026: "every map on A1, the map over the whole page").
data/terrain/dem_mdt25.bin (IGN MDT25, supplied extract) is 20.0 km wide; A1 landscape at 1:25,000 is 21.025 km. This writes a copy
with extra columns on the west and on the east, on the extract's own grid:
  inside the extract   its values, unchanged;
  outside it           the same model, IGN MDT25, read from the IGN's download service (WCS servicios.idee.es/wcs-inspire/mdt,
                       coverage Elevacion25830_25, 25 m, EPSG:25830; CC BY 4.0, © Instituto Geográfico Nacional), resampled
                       bilinearly onto the extract's grid, and moved by the small difference found on the extract's edge (exactly
                       on the seam, relaxing over about 75 m to the difference smoothed along the edge) so contours run through.
Writes <out>/dem_ext.bin (int16, metres, as the original) and <out>/dem_ext.json (the keys base_plan.py reads; env DEM=<that json>).
Usage: python3 tools/ex22_pages/dem_extend.py <out dir> [extra columns each side, default 28 = 700 m]
Not part of the site or of the tests; the output is derived data and is not committed."""
import os, sys, io, json, urllib.request
import numpy as np
from PIL import Image
from scipy import ndimage

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); NX = int(sys.argv[2]) if len(sys.argv) > 2 else 28
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
man = json.load(open(os.path.join(ROOT, 'data', 'manifest.json')))['terrain']['dem']
dem = np.fromfile(os.path.join(ROOT, 'data', man['file']), '<i2').reshape(man['height'], man['width']).astype(np.float64)
OKR = (dem != man['nodata']).all(1)                                       # rows without no-data cells (the extract's last row is empty)
assert OKR.sum() >= dem.shape[0] - 2 and not (dem[OKR] == man['nodata']).any(), 'no-data cells inside the extract: handle them before widening'
h, w = dem.shape; px, py, ox, oy = man['px'], man['py'], man['ox'], man['oy']
WCS = ('https://servicios.idee.es/wcs-inspire/mdt?SERVICE=WCS&VERSION=2.0.1&REQUEST=GetCoverage&COVERAGEID=Elevacion25830_25'
       '&SUBSET=x(%d,%d)&SUBSET=y(%d,%d)&FORMAT=image/tiff')
KIN = 6                                                                    # columns inside the extract used for the comparison


def strip(name, x0, x1):
    """MDT25 between x0 and x1 (and the extract's full height, with a margin) → a sampler for EPSG:25830 points"""
    fp = os.path.join(OUT, 'wcs_%s.tif' % name)
    if not os.path.exists(fp):
        y0, y1 = int(oy - h * py) - 100, int(oy) + 100
        req = urllib.request.Request(WCS % (x0, x1, y0, y1), headers={'User-Agent': 'study-maps/1.0 (educational)'})
        open(fp, 'wb').write(urllib.request.urlopen(req, timeout=240).read())
    im = Image.open(fp); sx, sy = im.tag_v2[33550][:2]; tie = im.tag_v2[33922]; gx, gy = tie[3] - tie[0] * sx, tie[4] + tie[1] * sy   # top-left corner
    A = np.asarray(im, np.float64)
    assert (A > -500).all(), 'no-data in the downloaded strip'
    return lambda xs, ys: ndimage.map_coordinates(A, [(gy - ys) / sy - 0.5, (xs - gx) / sx - 0.5], order=1, mode='nearest')   # values at cell centres


rows_y = (oy - (np.arange(h) + 0.5) * py)[OKR]                            # cell centres
full = np.full((h, w + 2 * NX), float(man['nodata'])); dem = dem[OKR]
ext = np.zeros((int(OKR.sum()), w + 2 * NX)); ext[:, NX:NX + w] = dem
for side in ('west', 'east'):
    edge = 0 if side == 'west' else w - 1
    inside = np.arange(KIN) if side == 'west' else np.arange(w - KIN, w)
    new = (np.arange(-NX, 0) if side == 'west' else np.arange(w, w + NX))
    xa, xb = ox + (min(new[0], inside[0]) - 4) * px, ox + (max(new[-1], inside[-1]) + 5) * px
    src = strip(side, int(xa // 25 * 25), int(xb // 25 * 25 + 25))
    xi, yi = np.meshgrid(ox + (inside + 0.5) * px, rows_y)
    diff = dem[:, inside] - src(xi, yi)                                    # the extract minus the service, on the extract's own edge
    d_edge = diff[:, 0] if side == 'west' else diff[:, -1]
    d_smooth = ndimage.gaussian_filter1d(diff.mean(1), 6, mode='nearest')  # along the edge, about 150 m
    xn, yn = np.meshgrid(ox + (new + 0.5) * px, rows_y)
    dist = np.abs(new - edge) * px
    ext[:, (new + NX)] = src(xn, yn) + d_smooth[:, None] + (d_edge - d_smooth)[:, None] * np.exp(-dist / 75.0)[None, :]
    print(side, 'extract − IGN service on the edge: mean %.2f m, sd %.2f m, largest %.1f m' % (diff.mean(), diff.std(), np.abs(diff).max()))
full[OKR] = ext
np.round(full).astype('<i2').tofile(os.path.join(OUT, 'dem_ext.bin'))
json.dump(dict(file='dem_ext.bin', width=w + 2 * NX, height=h, ox=ox - NX * px, oy=oy, px=px, py=py, epsg=25830, nodata=man['nodata'],
               source='IGN MDT25 (CC BY 4.0, © Instituto Geográfico Nacional): the atlas extract inside x %.0f–%.0f; outside it the same model '
                      'from the IGN WCS (servicios.idee.es/wcs-inspire/mdt, Elevacion25830_25), matched on the seam' % (ox, ox + w * px)),
          open(os.path.join(OUT, 'dem_ext.json'), 'w'), indent=1)
print('written', os.path.join(OUT, 'dem_ext.json'), 'x %.0f..%.0f' % (ox - NX * px, ox + (w + NX) * px))
