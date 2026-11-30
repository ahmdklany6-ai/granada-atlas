"""Presentation · writes an information block (a red heading and plain lines, right-aligned, white halo, no box) into the top-right
corner of a finished 16:9 slide (3840 x 2160) — e.g. the figures behind a map (owner, 30 Nov 2026: "…and information").
Usage: python3 tools/ex22_pages/info_block.py <in.png> <lines.json> <out.png>
  lines.json = [["h", "HEADING"], ["t", "a line"], ["t", ""], …]   env FONT_DIR, X (right edge, px; default 3770), Y (default 80).
Not part of the site or of the tests."""
import os, sys, json
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _bw
IN, LINES, OUT = sys.argv[1:4]; FD = os.environ.get('FONT_DIR', '')
f = lambda w, p: ImageFont.truetype(os.path.join(FD, {'b': 'IBMPlexSans-SemiBold.ttf', 'r': 'IBMPlexSans-Regular.ttf'}[w]) if FD else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', p)
RED = tuple(int(_bw._P['red'][i:i + 2], 16) for i in (1, 3, 5)); INK = (26, 26, 26); WHITE = (255, 255, 255)
im = Image.open(IN).convert('RGB'); d = ImageDraw.Draw(im); k = im.width / 3840
x, y = float(os.environ.get('X', 3770)) * k, float(os.environ.get('Y', 80)) * k
for kind, t in json.load(open(LINES)):
    if kind == 'h': d.text((x, y), t, font=f('b', int(34 * k)), fill=RED, anchor='rm', stroke_width=int(8 * k), stroke_fill=WHITE); y += 64 * k
    else: d.text((x, y), t, font=f('b' if kind == 'b' else 'r', int(31 * k)), fill=INK, anchor='rm', stroke_width=int(8 * k), stroke_fill=WHITE); y += (48 if t else 24) * k
im.save(OUT, optimize=True); print('written', OUT)
