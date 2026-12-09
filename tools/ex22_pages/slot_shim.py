"""Exercise 2.2 · a SHIM for the small model's panel channel (owner, 9 Dec 2026: "the channel you cut came out too wide, the material
is 0.2 [cm] — make a small long piece I put in the channel so the clear piece stands straight and right").

print_model_2500.py cut the channel PANEL_T + 0.4 = 3.4 mm wide (for a 3 mm panel), SLOT_D 3 mm deep, panel width + 4 mm long.
The clear sheet is 2 mm, so 1.4 mm is loose. One strip slides in beside the panel and takes up the play:
  thickness  T = SLOT_W − SHEET − CLEAR        (3.4 − 2.0 − 0.2 = 1.2 mm)
  height     SLOT_D − 0.1 (flush with the land), the top edge on the panel's side chamfered 0.4 mm so the panel slides in
  length     LEN (the panel width + 4 = 484 mm), printed in pieces no longer than BED − 10 mm, laid end to end in the channel.
Printed parts come out a little off their size, so a set of short TEST strips is written too, 1.0…1.4 mm thick: their length tells
them apart (1.0 → 30 mm, 1.1 → 35 mm, 1.2 → 40 mm, 1.3 → 45 mm, 1.4 → 50 mm). Try them in the channel with the sheet first; print the
long strip at the thickness that holds the sheet upright without forcing it (env T).
Usage: python3 tools/ex22_pages/slot_shim.py <out dir>   env SLOT_W 3.4 · SHEET 2.0 · CLEAR 0.2 · SLOT_D 3.0 · LEN 484 · BED 256 · T
Writes shim_T<t>_part<n>.stl (lying flat on its broad face, so it prints straight), shim_tests.stl (the five
test strips on one plate) and shim_preview.png. Not part of the site or of the tests."""
import os, sys, struct
import numpy as np
from PIL import Image, ImageDraw

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
E = lambda k, d: float(os.environ.get(k, d))
SLOT_W, SHEET, CLEAR, SLOT_D, LEN, BED = E('SLOT_W', 3.4), E('SHEET', 2.0), E('CLEAR', 0.2), E('SLOT_D', 3.0), E('LEN', 484), E('BED', 256)
T = round(E('T', SLOT_W - SHEET - CLEAR), 2)
H = SLOT_D - 0.1; CH = 0.4


def section(t):
    """the strip's cross-section, as it lies on the bed: x across the height (0…H), y across the thickness (0…t); the chamfer takes
    the corner at the top of the strip on the panel's side (x = H, y = t)"""
    c = min(CH, t * 0.4)
    return [(0, 0), (H, 0), (H, t - c), (H - c, t), (0, t)]


def prism(sec, L, x0=0.0, y0=0.0):
    """triangles of the section extruded along z (0…L) — then turned so the strip lies along x on the bed"""
    n = len(sec); tris = []
    # the strip runs along X; its height lies across Y and its thickness is Z: it prints flat on its broad face
    P0 = [(x0, y0 + p[0], p[1]) for p in sec]; P1 = [(x0 + L, y0 + p[0], p[1]) for p in sec]
    for i in range(1, n - 1):                                                  # end caps (convex section: a fan)
        tris.append((P0[0], P0[i + 1], P0[i])); tris.append((P1[0], P1[i], P1[i + 1]))
    for i in range(n):
        j = (i + 1) % n
        tris.append((P0[i], P0[j], P1[j])); tris.append((P0[i], P1[j], P1[i]))
    return tris


def write_stl(path, tris):
    with open(path, 'wb') as f:
        f.write(b'slot shim'.ljust(80, b' ')); f.write(struct.pack('<I', len(tris)))
        for t in tris:
            a, b, c = (np.array(v, float) for v in t); nrm = np.cross(b - a, c - a); l = np.linalg.norm(nrm)
            f.write(struct.pack('<12fH', *(nrm / l if l else nrm), *a, *b, *c, 0))


def check_closed(tris):
    """every edge used exactly twice, in opposite directions → a closed, consistently wound mesh"""
    from collections import Counter
    e = Counter()
    for t in tris:
        for i in range(3):
            e[(tuple(np.round(t[i], 6)), tuple(np.round(t[(i + 1) % 3], 6)))] += 1
    return all(e[(b, a)] == n for (a, b), n in e.items())


# the long strip, in pieces that fit the bed
npieces = int(np.ceil(LEN / (BED - 10))); PL = LEN / npieces
files = []
for i in range(npieces):
    tr = prism(section(T), PL); assert check_closed(tr)
    p = os.path.join(OUT, 'shim_T%.2f_part%d.stl' % (T, i + 1)); write_stl(p, tr); files.append(p)
# the test strips on one plate
TESTS = [(1.0, 30), (1.1, 35), (1.2, 40), (1.3, 45), (1.4, 50)]
tr = []
for k, (t, L) in enumerate(TESTS):
    part = prism(section(t), L, 0, k * (H + 4)); assert check_closed(part); tr += part
write_stl(os.path.join(OUT, 'shim_tests.stl'), tr)

# preview: the channel's cross-section with the sheet and the strip, true proportions × 40
S = 40; W, Hh = 560, 300; im = Image.new('RGB', (W, Hh), 'white'); d = ImageDraw.Draw(im)
ox, oy = 120, 230
d.rectangle([ox - 3 * S, oy - SLOT_D * S - 40, ox, oy], fill=(200, 200, 200))                                     # land left
d.rectangle([ox + SLOT_W * S, oy - SLOT_D * S - 40, ox + SLOT_W * S + 3 * S, oy], fill=(200, 200, 200))           # land right
d.rectangle([ox - 3 * S, oy, ox + SLOT_W * S + 3 * S, oy + 30], fill=(200, 200, 200))                             # channel floor
d.rectangle([ox, oy - 6 * S, ox + SHEET * S, oy], fill=(190, 225, 240), outline=(60, 110, 140))                   # the sheet
sx = ox + (SLOT_W - T) * S; c = min(CH, T * 0.4)
d.polygon([(sx, oy), (sx + T * S, oy), (sx + T * S, oy - H * S), (sx + c * S, oy - H * S), (sx, oy - (H - c) * S)],
          fill=(153, 43, 42))                                                                                   # the strip
d.text((ox - 3 * S + 4, oy + 8), 'channel %.1f mm wide, %.1f mm deep' % (SLOT_W, SLOT_D), fill='black')
d.text((ox + 4, oy - 6 * S - 14), 'clear sheet %.1f mm' % SHEET, fill=(60, 110, 140))
d.text((sx + T * S + 8, oy - H * S / 2), 'strip %.2f mm\n(%.2f mm play)' % (T, SLOT_W - SHEET - T), fill=(153, 43, 42))
im.save(os.path.join(OUT, 'shim_preview.png'))
print('strip %.2f x %.1f mm, %d piece(s) of %.1f mm; tests 1.0-1.4 mm → %s' % (T, H, npieces, PL, OUT))
