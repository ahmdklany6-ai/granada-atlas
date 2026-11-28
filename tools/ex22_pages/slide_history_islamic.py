"""Presentation · history slide 1: Islamic Granada and the Albaicín (owner, 28 Nov 2026: "make the first slide and put a historical
map in it, mark where the Albaicín is").
Map: the Plataforma de Ambrosio de Vico (drawn c. 1590s, engraved c. 1613), the oldest plan of Granada, from the owner's archive
(not committed). The Albaicín is outlined by hand on the plate, approximately (its walls and the Darro), in the studio red.
Photos: the owner's archive (not committed). Facts: only well-established dates; see the notes in HANDOFF §42.
Usage: python3 tools/ex22_pages/slide_history_islamic.py <vico.jpg> <photo_alhambra.jpg> <photo_darro.jpg> <out.png>
  env FONT_DIR (IBM Plex Sans), SCALE (default 2 → 3840 x 2160). Also writes <out>.pdf.
Not part of the site or of the tests."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _bw

VICO, PH1, PH2, OUT = sys.argv[1:5]
FD = os.environ.get('FONT_DIR', '')
K = float(os.environ.get('SCALE', 2))
W, H = int(1920 * K), int(1080 * K)
RED = tuple(int(_bw._P['red'][i:i + 2], 16) for i in (1, 3, 5)); INK = (20, 20, 20); GREY = (95, 95, 95)
fnt = lambda w, sz: ImageFont.truetype(os.path.join(FD, {'b': 'IBMPlexSans-SemiBold.ttf', 'r': 'IBMPlexSans-Regular.ttf'}[w]) if FD else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', int(sz * K))
u = lambda v: int(round(v * K))

page = Image.new('RGB', (W, H), (255, 255, 255)); d = ImageDraw.Draw(page)


def spaced(x, y, s, f, fill, sp=0.14, anchor='l'):
    w = sum(d.textlength(c, font=f) for c in s) + f.size * sp * (len(s) - 1)
    cx = x if anchor == 'l' else x - w / 2
    for c in s: d.text((cx, y), c, font=f, fill=fill, anchor='ls'); cx += d.textlength(c, font=f) + f.size * sp
    return w


def wrap(x, y, s, f, fill, width, lh):
    words, line = s.split(), ''
    for wd in words:
        t = (line + ' ' + wd).strip()
        if d.textlength(t, font=f) > width and line: d.text((x, y), line, font=f, fill=fill, anchor='ls'); y += lh; line = wd
        else: line = t
    if line: d.text((x, y), line, font=f, fill=fill, anchor='ls'); y += lh
    return y


# ---- the map: rotate so the cartouche reads upright, trim the plate's margin
vico = Image.open(VICO).convert('RGB').rotate(90, expand=True)           # 2000 x 1414
CROP = (30, 38, 1965, 1292)   # above the archive's '1613' tag
ALB = [(598, 552), (592, 330), (610, 170), (700, 95), (800, 66), (950, 56), (1080, 72), (1170, 125), (1235, 215), (1272, 255),
       (1250, 400), (1190, 560), (1120, 640), (1000, 690), (880, 692), (760, 680), (690, 640), (610, 590)]   # plate px, approximate
if os.environ.get('MAP_ONLY') == '1':   # owner (28 Nov): the plan alone, as it is, the Albaicín as a red line only, no name
    m = vico.crop(CROP); m = m.resize((m.width * 2, m.height * 2), Image.LANCZOS); md = ImageDraw.Draw(m)
    q = [((x - CROP[0]) * 2, (y - CROP[1]) * 2) for x, y in ALB]
    md.line(q + [q[0], q[1]], fill=RED, width=9, joint='curve')
    m.save(OUT, optimize=True); m.save(os.path.splitext(OUT)[0] + '.pdf', resolution=200); print('written', OUT, m.size); sys.exit()
mp = vico.crop(CROP); mx, my, mw = 40, 150, 1250
s = u(mw) / mp.width; mh = int(mp.height * s)
mp = mp.resize((u(mw), mh), Image.LANCZOS)
mp = Image.blend(mp, ImageOps.grayscale(mp).convert('RGB'), 0.35)       # quieter sepia so the red reads
lay = Image.new('RGBA', mp.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
pts = [((x - CROP[0]) * s, (y - CROP[1]) * s) for x, y in ALB]
ld.polygon(pts, fill=RED + (70,))
ld.line(pts + [pts[0]], fill=RED + (255,), width=u(4), joint='curve')
mp = Image.alpha_composite(mp.convert('RGBA'), lay).convert('RGB')
page.paste(mp, (u(mx), u(my))); d = ImageDraw.Draw(page)
d.rectangle([u(mx), u(my), u(mx) + mp.width, u(my) + mp.height], outline=INK, width=u(1.5))
# label on the map, white halo
lx = u(mx) + sum(p[0] for p in pts) / len(pts) - u(20); ly = u(my) + sum(p[1] for p in pts) / len(pts) + u(10)
f = fnt('b', 34)
tw = sum(d.textlength(c, font=f) for c in 'ALBAICÍN') + f.size * 0.16 * 7
d.rectangle([lx - tw / 2 - u(12), ly - u(38), lx + tw / 2 + u(12), ly + u(12)], fill=(255, 255, 255))
spaced(lx, ly, 'ALBAICÍN', f, RED, 0.16, 'm')
cy = u(my) + mp.height + u(32)
d.text((u(mx), cy), 'Plataforma de Ambrosio de Vico — drawn in the 1590s, engraved c. 1613: the oldest plan of Granada.', font=fnt('r', 17), fill=GREY, anchor='ls')
d.text((u(mx), cy + u(24)), 'The Albaicín outlined approximately (its walls and the Darro). East at the top.', font=fnt('r', 17), fill=GREY, anchor='ls')

# ---- title
spaced(u(40), u(86), 'ISLAMIC GRANADA', fnt('b', 46), RED, 0.12)
d.text((u(42), u(124)), '1013 – 1492 · the city begins on the Albaicín hill', font=fnt('r', 24), fill=INK, anchor='ls')

# ---- right column: two photos, then the dates
cx, cw = 1330, 550
def photo(path, box_, y, h, cap):
    im = Image.open(path).convert('RGB').crop(box_)
    im = ImageOps.fit(im, (u(cw), u(h)), Image.LANCZOS)
    page.paste(im, (u(cx), u(y)))
    d.text((u(cx), u(y + h + 22)), cap, font=fnt('r', 15), fill=GREY, anchor='ls')
    return y + h + 40
p1 = Image.open(PH1); p2 = Image.open(PH2)
y = 150
y = photo(PH1, (0, 0, p1.width, int(p1.height * 0.31)), y, 250, 'The Alhambra on the Sabika hill, across the Darro from the Albaicín')
y = photo(PH2, (0, 0, p2.width, int(p2.height * 0.49)), y, 250, 'The Darro below the Albaicín (Carrera del Darro)')
y += 14
rows = [('1013', 'The Zirids make Granada the capital of a kingdom; the town grows on the Albaicín hill.'),
        ('1238', 'Muhammad I founds the Nasrid kingdom; Granada is its capital for 254 years.'),
        ('Built', 'El Bañuelo baths (11th c.) · Alhambra palaces (13th–14th c.) · Madrasa (1349) · Corral del Carbón'),
        ('1492', 'Granada surrenders to the Catholic Monarchs, 2 January.'),
        ('1994', 'The Albaicín joins the Alhambra on the UNESCO World Heritage List.')]
for k_, t in rows:
    d.text((u(cx), u(y + 22)), k_, font=fnt('b', 21), fill=RED, anchor='ls')
    y = wrap(u(cx + 82), u(y + 22), t, fnt('r', 17), INK, u(cw - 82), u(23)) / K - 22 + 10
page.save(OUT, optimize=True); page.save(os.path.splitext(OUT)[0] + '.pdf', resolution=96 * K)
print('written', OUT, page.size, '| text ends at y =', int(y))
