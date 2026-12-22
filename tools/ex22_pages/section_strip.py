"""Exercise 2.2 · the owner's section pictures (22 Dec 2026) as ONE continuous section for the principles board.
Cuts the near-white background away (flood fill from the edges, then a 1-px erosion and a soft edge so no white halo is left),
finds the eight pictures, drops each one's own label row, sets them side by side touching on one shared ground line, sharpens
them at 2x for print, and writes <out>.png plus <out>.json (each picture's centre x on the 1600-px board, for the labels).
usage: python3 tools/ex22_pages/section_strip.py <owner's section image> <out prefix>
The picture is the owner's and stays out of the repo. Not part of the site or of the tests."""
import sys, json
from collections import deque
import numpy as np
from PIL import Image, ImageFilter

SRC, OUT = sys.argv[1:3]
im = Image.open(SRC).convert('RGB')
from PIL import ImageDraw
ImageDraw.Draw(im).rectangle((1200, 195, 1385, 292), fill=im.getpixel((2, 2)))   # the noise arrow drawn over the fence: ours replaces it
im = im.crop((0, 200, im.width, 418))                           # pictures only: no title line, no label row
a = np.array(im).astype(int); bg = a[2, 2]
near = np.abs(a - bg).sum(2) < 34
H, W = near.shape; out = np.zeros_like(near)
q = deque([(y, x) for y in range(H) for x in (0, W - 1)] + [(y, x) for x in range(W) for y in (0, H - 1)])
while q:
    y, x = q.popleft()
    if 0 <= y < H and 0 <= x < W and near[y, x] and not out[y, x]:
        out[y, x] = 1; q.extend(((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)))
alpha = Image.fromarray(np.where(out, 0, 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.6))
rgba = im.convert('RGBA'); rgba.putalpha(alpha)
# the eight pictures: runs of columns that hold something
col = np.array(alpha).max(0) > 40
runs, x = [], 0
while x < W:
    if col[x]:
        x0 = x
        while x < W and col[x]: x += 1
        if x - x0 > 40: runs.append((x0, x))
    else: x += 1
tiles = []
for x0, x1 in runs:
    t = rgba.crop((x0, 0, x1, H)); bb = t.getbbox(); tiles.append(t.crop(bb))
print(len(tiles), 'pictures', [t.size for t in tiles])
# side by side, touching (a small overlap), bottoms on one ground line, scaled to fill the board's width
OV = 6; total = sum(t.width for t in tiles) - OV * (len(tiles) - 1)
k = 1560 / total; S2 = 2                                         # board px → ×2 for the 2x render
Hh = int(max(t.height for t in tiles) * k * S2) + 4
strip = Image.new('RGBA', (int(1600 * S2), Hh), (0, 0, 0, 0)); xs = []; x = 20.0
for t in tiles:
    w, h = t.width * k, t.height * k
    tt = t.resize((round(w * S2), round(h * S2)), Image.LANCZOS)
    rgb = tt.convert('RGB').filter(ImageFilter.UnsharpMask(1.6, 70, 2)); rgb.putalpha(tt.getchannel('A'))
    strip.alpha_composite(rgb, (round(x * S2), Hh - rgb.height))
    xs.append(round(x + w / 2, 1)); x += w - OV
strip.save(OUT + '.png', optimize=True)
json.dump({'centres': xs, 'height': Hh / S2}, open(OUT + '.json', 'w'))
print(OUT + '.png', strip.size, xs)
