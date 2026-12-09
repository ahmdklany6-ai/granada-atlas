"""Exercise 2.2 · the land-use shares of each alternative as SQUARES IN A SQUARE (owner, 9 Dec 2026: "a square that is 100 %, and by
the colours and the shares a square inside a square, so we understand the share of each colour").

The outer square is the whole planning area (1.69 km² = 100 %). Inside it, nested squares sharing the bottom-left corner (the owner's sketch), largest use
outside, smallest in the corner: the band each colour shows has exactly the area of its share (side of the k-th square = √(share of it and
everything inside it)). Figures: the LAND-USE BALANCE printed on each alternative's A1 masterplan sheet (km², the shares follow from
them); colours: the key of the land-use maps (alt_landuse.py KEY). Labels name the use, its share and its area; leaders meet each
band on the square's diagonal.

Usage: python3 tools/ex22_pages/share_squares.py <out dir>   env FONT_DIR · PX (square side in px, default 1400) · SHEETS (folder of the
upscaled programme sheets: the squares are also drawn in the empty corner under each sheet's list, as the owner sketched)
Writes squares_<n>_<alt>.png (one per alternative) and squares_all.png / .pdf (the four side by side). Not part of the site or tests."""
import os, sys, math
from PIL import Image, ImageDraw, ImageFont

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
FD = os.environ.get('FONT_DIR', ''); S = int(os.environ.get('PX', 1400))
def F(sz, w='r'):
    nm = {'r': 'IBMPlexSans-Regular.ttf', 'm': 'IBMPlexSans-Medium.ttf', 'b': 'IBMPlexSans-SemiBold.ttf'}[w]
    p = os.path.join(FD, nm); return ImageFont.truetype(p, int(round(sz))) if os.path.exists(p) else ImageFont.load_default()

COL = {'housing': (169, 192, 203), 'mixed': (153, 43, 42), 'civic': (79, 110, 128), 'square': (90, 29, 34), 'work': (116, 54, 45),
       'park': (164, 146, 80), 'agri': (191, 176, 101), 'river': (83, 70, 28), 'buffer': (238, 232, 212)}
RIV = ('river', 'River park inside the planning area', 0.040); BUF = ('buffer', 'Buffer to the base (with the train line)', 0.246)
ALTS = [
 ('1_municipalities', 'Alternative 1 · Municipalities', [('housing', 'Housing', 0.376), ('mixed', 'Mixed use: shops below, homes above', 0.108),
   ('civic', 'Shared public facilities', 0.414), ('square', 'Civic square', 0.036), ('work', 'Employment + municipal services', 0.344),
   ('park', 'Parks + green link', 0.130), RIV, BUF]),
 ('2_residents', 'Alternative 2 · Residents', [('housing', 'Housing', 0.598), ('mixed', 'Mixed use: shops below, homes above', 0.132),
   ('civic', 'Local public facilities', 0.159), ('square', 'Neighbourhood square', 0.026), ('work', 'Workshops + small business', 0.220),
   ('park', 'Parks + green link', 0.271), RIV, BUF]),
 ('3_farmers', 'Alternative 3 · Farmers', [('mixed', 'Mixed use: shops below, homes above', 0.101), ('civic', 'Farm school + local facilities', 0.426),
   ('square', 'Market square', 0.030), ('work', 'Agri-food hub', 0.041), ('agri', 'Farmland: fields + orchards', 0.610),
   ('park', 'Parks + green link', 0.199), RIV, BUF]),
 ('4_investors', 'Alternative 4 · Investors', [('housing', 'Housing for sale and rent', 0.698), ('mixed', 'Shopping street: shops below, flats above', 0.332),
   ('civic', 'Public reserve (school, health)', 0.100), ('square', 'Central plaza', 0.036), ('work', 'Business park', 0.203),
   ('park', 'Parks', 0.038), RIV, BUF]),
]
INK, INK2, RED = (41, 16, 12), (110, 104, 98), (153, 43, 42)


def hatch(D, box_, col, step):
    """Diagonal hatch clipped to the box (drawn on its own tile, then pasted)."""
    x0, y0, x1, y1 = [int(round(v)) for v in box_]; w, h = x1 - x0, y1 - y0
    if w < 2 or h < 2: return
    t = Image.new('RGBA', (w, h), (0, 0, 0, 0)); T = ImageDraw.Draw(t)
    for k in range(-h, w, step): T.line((k, h, k + h, 0), fill=col + (255,), width=max(1, step // 6))
    D._image.paste(t, (x0, y0), t)


SHORT = {'Mixed use: shops below, homes above': 'Mixed use', 'Shopping street: shops below, flats above': 'Shopping street (mixed)',
         'River park inside the planning area': 'River park', 'Buffer to the base (with the train line)': 'Buffer to the base',
         'Employment + municipal services': 'Employment + services', 'Farm school + local facilities': 'Farm school + facilities',
         'Farmland: fields + orchards': 'Farmland', 'Public reserve (school, health)': 'Public reserve', 'Housing for sale and rent': 'Housing'}


def squares(D, rows, tot, x0, yb, S, line_w, pct_font=None):
    """Nested squares sharing the bottom-left corner (x0, yb); returns [(outer side, inner side)] per row (rows sorted, largest first)."""
    cum = 1.0; sides = []
    for c, nm, a in rows:
        s = S * math.sqrt(cum); sides.append(s); cum -= a / tot
    out = []
    for k, (c, nm, a) in enumerate(rows):
        s = sides[k]; bx = (x0, yb - s, x0 + s, yb)
        D.rectangle(bx, fill=COL[c])
        if c == 'buffer': hatch(D, bx, (205, 196, 165), max(5, int(S // 60)))
        D.rectangle(bx, outline='white', width=line_w)
        out.append((s, sides[k + 1] if k + 1 < len(rows) else 0))
    D.rectangle((x0, yb - S, x0 + S, yb), outline=(150, 146, 140), width=line_w)
    if pct_font:                                                    # the share inside the band's corner cell when it fits
        for (c, nm, a), (so, si) in zip(rows, out):
            if so - si < pct_font.size * 1.9: continue
            m = (so + si) / 2; fill = INK if sum(COL[c]) > 420 else 'white'
            D.text((x0 + m, yb - m), '%.0f%%' % (a / tot * 100), font=pct_font, fill=fill, anchor='mm')
    return out


def card(key, title, rows):
    tot = sum(r[2] for r in rows)
    rows = sorted(rows, key=lambda r: -r[2])                         # largest outside, smallest in the corner
    lab_w = int(S * 1.02); pad = int(S * 0.07); top = int(S * 0.16)
    W, H = pad + S + lab_w + pad, top + S + int(S * 0.13)
    im = Image.new('RGB', (W, H), 'white'); D = ImageDraw.Draw(im)
    D.text((pad, int(S * 0.035)), title.upper(), font=F(S * 0.042, 'b'), fill=RED)
    D.text((pad, int(S * 0.095)), 'Land use · the whole square = the planning area, %.2f km² = 100 %%' % tot, font=F(S * 0.026), fill=INK2)
    x0, yb = pad, top + S
    bands = squares(D, rows, tot, x0, yb, S, max(2, S // 400))
    fN, fP = F(S * 0.03, 'm'), F(S * 0.03, 'b')
    n = len(rows); lx = x0 + S + int(S * 0.16)
    ys = [top + S * (k + 0.5) / n for k in range(n)]                  # labels evenly down the side, outer use at the top
    for k, (c, nm, a) in enumerate(rows):
        so, si = bands[k]; m = (so + si) / 2; ax, ay = x0 + m + (so - si) / 4, yb - m - (so - si) / 4
        ly = ys[k]
        D.ellipse((ax - S * 0.006, ay - S * 0.006, ax + S * 0.006, ay + S * 0.006), fill=INK, outline='white')
        D.line((ax, ay, x0 + S + int(S * 0.05), ly, lx - int(S * 0.015), ly), fill=INK, width=max(2, S // 600), joint='curve')
        sw = int(S * 0.032)
        D.rectangle((lx, ly - sw / 2, lx + sw, ly + sw / 2), fill=COL[c], outline=(150, 146, 140) if c == 'buffer' else None)
        D.text((lx + sw + int(S * 0.018), ly), '%.1f %%' % (a / tot * 100), font=fP, fill=INK, anchor='lm')
        D.text((lx + sw + int(S * 0.17), ly), nm, font=fN, fill=INK, anchor='lm')
        D.text((lx + sw + int(S * 0.17), ly + S * 0.035), '%.3f km²' % a, font=F(S * 0.024), fill=INK2, anchor='lm')
    D.text((pad, H - int(S * 0.05)), 'Each colour\'s band has the area of its share. Areas: land-use balance of the A1 masterplan sheet (gross, streets '
           'counted inside each zone). A planning hypothesis, not a design.', font=F(S * 0.02), fill=INK2)
    im.save(os.path.join(OUT, 'squares_%s.png' % key))
    print(key, ' · '.join('%s %.1f%%' % (r[0], r[2] / tot * 100) for r in rows), '· sum %.3f km²' % tot)
    return im


def on_sheet(src, key, rows, dst):
    """The same squares in the empty corner under the list of a programme sheet (2614 x 1848 px, upscaled)."""
    im = Image.open(src).convert('RGB'); D = ImageDraw.Draw(im)
    tot = sum(r[2] for r in rows); rows = sorted(rows, key=lambda r: -r[2])
    X0, Y0, X1, Y1 = 1842, 1428, 2556, 1790; D.rectangle((X0 - 10, Y0 - 8, X1 + 4, Y1), fill='white')
    D.text((X0, Y0), 'LAND USE · SHARES OF THE PLANNING AREA', font=F(19, 'b'), fill=RED)
    D.text((X0, Y0 + 26), 'whole square = %.2f km² = 100 %%; each band = its share' % tot, font=F(15), fill=INK2)
    S2 = Y1 - (Y0 + 58); squares(D, rows, tot, X0, Y1, S2, 2, F(15, 'b'))
    lx = X0 + S2 + 26; rh = S2 / len(rows)
    for k, (c, nm, a) in enumerate(rows):
        ly = Y1 - S2 + rh * (k + 0.5)
        D.rectangle((lx, ly - 10, lx + 20, ly + 10), fill=COL[c], outline=(150, 146, 140) if c == 'buffer' else None)
        if c == 'buffer': hatch(D, (lx, ly - 10, lx + 20, ly + 10), (205, 196, 165), 5)
        D.text((lx + 30, ly), '%.1f %%' % (a / tot * 100), font=F(17, 'b'), fill=INK, anchor='lm')
        D.text((lx + 100, ly - 1), SHORT.get(nm, nm), font=F(16, 'm'), fill=INK, anchor='lm')
        D.text((X1, ly - 1), '%.3f km²' % a, font=F(14), fill=INK2, anchor='rm')
    im.save(dst)


SHEETS = os.environ.get('SHEETS')                                   # folder with programme_alt<n>_<name>.png → adds the squares
if SHEETS:
    for key, title, rows in ALTS:
        n, nm = key.split('_', 1); src = os.path.join(SHEETS, 'programme_alt%s_%s.png' % (n, nm))
        if os.path.exists(src): on_sheet(src, key, rows, os.path.join(OUT, 'programme_alt%s_%s_squares.png' % (n, nm)))


cards = [card(*a) for a in ALTS]
g = int(S * 0.05); W = max(c.width for c in cards) * 2 + g; H = max(c.height for c in cards) * 2 + g
sheet = Image.new('RGB', (W, H), 'white')
for i, c in enumerate(cards): sheet.paste(c, ((i % 2) * (c.width + g), (i // 2) * (c.height + g)))
sheet.thumbnail((7900, 7900)); sheet.save(os.path.join(OUT, 'squares_all.png')); sheet.save(os.path.join(OUT, 'squares_all.pdf'), resolution=200)
print('all', sheet.size)
