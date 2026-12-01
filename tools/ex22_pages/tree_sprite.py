"""A planning-diagram tree (owner, 1 Dec 2026: "trees like these" — the soft lobed trees of planning offices' diagrams): seen from the
side, a rounded crown made of a few overlapping lobes in flat tones (base, shade on the lower right of each lobe, highlight on the
upper left), no outline, a thin trunk that forks into the crown. Colours only from the studio palette (js/palette.js).
make_tree(height_px, seed, tone='red'|'olive'|'grey', fade=0..1, shape='round'|'broad'|'tall') -> (RGBA image, (ax, ay) trunk foot)
Used by scen_axon.py. Not part of the site or of the tests."""
import math, random
from PIL import Image, ImageDraw, ImageChops

SHAPES = ('round', 'broad', 'tall')
PAPER = (246, 244, 242)
TONES = {   # highlight, base, shade, accent, trunk
    'red': ((241, 225, 225), (220, 183, 183), (190, 119, 119), (153, 43, 42), (106, 32, 29)),
    'olive': ((228, 229, 211), (191, 176, 101), (164, 146, 80), (126, 123, 67), (116, 54, 45)),   # olivePale, chartreuse, khaki, oliveMid, burgundy
    'grey': ((241, 241, 241), (205, 205, 205), (180, 180, 180), (140, 140, 140), (95, 95, 95)),
}
WIDTH = {'round': 0.74, 'broad': 0.92, 'tall': 0.54}
K = 4                                                     # internal supersampling


def _lobes(rng, w, top, bot, shape, cx0):
    """lobes (cx, cy, r) filling an ellipse-ish crown between top and bot, width w (internal px), centred on cx0"""
    ch = bot - top; L = []
    L.append((cx0 + rng.uniform(-0.04, 0.04) * w, top + ch * 0.58, min(w, ch) * 0.36))           # the body
    n = rng.randint(4, 6) if shape != 'tall' else rng.randint(3, 5)
    for i in range(n):
        a = math.pi * (0.05 + 0.9 * (i + rng.uniform(-0.25, 0.25)) / max(1, n - 1))             # around the top half
        rx, ry = w * 0.30, ch * 0.32
        r = min(w, ch) * rng.uniform(0.19, 0.27)
        L.append((cx0 - math.cos(a) * rx, top + ch * 0.5 - math.sin(a) * ry, r))
    for s in (-1, 1):                                                                             # the lower shoulders
        if rng.random() < 0.85: L.append((cx0 + s * w * rng.uniform(0.24, 0.30), top + ch * rng.uniform(0.66, 0.74), min(w, ch) * rng.uniform(0.18, 0.23)))
    return L


def make_tree(height_px, seed, tone='red', fade=0.0, shape='round'):
    rng = random.Random(seed * 7919 + {'round': 1, 'broad': 2, 'tall': 3}[shape])
    H = max(12, int(height_px)) * K
    w = H * WIDTH[shape]; W = int(w * 1.5) + 8 * K                   # room around the crown (cropped at the end)
    hi, base, shade, acc, trunk = TONES[tone]
    f = lambda c: tuple(int(c[i] + (PAPER[i] - c[i]) * fade) for i in range(3))
    hi, base, shade, acc, trunk = map(f, (hi, base, shade, acc, trunk))
    top, bot = 1 * K, H * rng.uniform(0.66, 0.72)                        # the crown's extent; the trunk shows below
    top = top + 0.04 * H; bot = H * 0.76
    lob = _lobes(rng, w, top, bot, shape, W / 2)
    # crown mask
    m = Image.new('L', (W, H), 0); md = ImageDraw.Draw(m)
    for cx, cy, r in lob: md.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    # shade: each lobe minus itself shifted towards the light (upper left); plus the underside of the crown
    R0 = max(r for _, _, r in lob)
    lit = Image.new('L', (W, H), 0); ld = ImageDraw.Draw(lit)                # the crown shifted towards the light
    for cx, cy, r in lob: ld.ellipse([cx - r - R0 * 0.30, cy - r - R0 * 0.34, cx + r - R0 * 0.30, cy + r - R0 * 0.34], fill=255)
    sm = ImageChops.subtract(m, lit)
    for cx, cy, r in sorted(lob[1:], key=lambda l: -l[0])[:2]:              # two lobes on the right get their own crescent
        lm = Image.new('L', (W, H), 0); ImageDraw.Draw(lm).ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
        l2 = Image.new('L', (W, H), 0); ImageDraw.Draw(l2).ellipse([cx - r * 1.28, cy - r * 1.36, cx + r * 0.72, cy + r * 0.64], fill=255)
        sm = ImageChops.lighter(sm, ImageChops.subtract(lm, l2))
    under = Image.new('L', (W, H), 0); ImageDraw.Draw(under).rectangle([0, top + (bot - top) * 0.86, W, H], fill=255)
    sm = ImageChops.multiply(ImageChops.lighter(sm, under), m)
    # highlight: small discs near the upper left of the top lobes
    hm = Image.new('L', (W, H), 0); hd = ImageDraw.Draw(hm)
    for cx, cy, r in sorted(lob, key=lambda l: l[0] + l[1])[:2]:
        rr = r * 0.5; hx, hy = cx - r * 0.38, cy - r * 0.40
        hd.ellipse([hx - rr, hy - rr * 0.85, hx + rr, hy + rr * 0.85], fill=255)
    hm = ImageChops.multiply(hm, ImageChops.subtract(m, sm))
    # accents: a few small darker leaf clusters on the shaded side
    am = Image.new('L', (W, H), 0); ad = ImageDraw.Draw(am)
    for cx, cy, r in lob[1:]:
        if rng.random() < 0.3:
            ax_, ay_, rr = cx + r * 0.35, cy + r * 0.55, r * 0.34
            ad.chord([ax_ - rr, ay_ - rr * 0.6, ax_ + rr, ay_ + rr * 0.6], 0, 180, fill=255)
    am = ImageChops.multiply(am, sm)
    # compose
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(im)
    tx = W / 2 + rng.uniform(-0.02, 0.02) * w; tw = max(K * 1.1, H * 0.022)
    td.polygon([(tx - tw, H - 1), (tx + tw, H - 1), (tx + tw * 0.55, bot - (bot - top) * 0.25), (tx - tw * 0.55, bot - (bot - top) * 0.25)], fill=trunk + (255,))
    for s in (-1, 1):                                                     # the fork into the crown
        if rng.random() < 0.8:
            td.line([(tx, bot - (bot - top) * 0.05), (tx + s * w * rng.uniform(0.12, 0.2), bot - (bot - top) * rng.uniform(0.30, 0.42))], fill=trunk + (255,), width=int(tw * 0.9))
    acc = tuple((a + b) // 2 for a, b in zip(acc, shade))                   # the accent half-way to the shade: quiet
    for col, mask in ((base, m), (shade, sm), (acc, am), (hi, hm)):
        im.paste(Image.new('RGBA', (W, H), col + (255,)), (0, 0), mask)
    # down to size, crop, anchor at the trunk foot
    im = im.resize((max(1, W // K), max(1, H // K)), Image.LANCZOS)
    bb = im.getbbox() or (0, 0, im.width, im.height)
    im = im.crop(bb)
    return im, (tx / K - bb[0], (H - 1) / K - bb[1])


if __name__ == '__main__':   # a test sheet: python3 tree_sprite.py <out.png>
    import sys
    rows = [('red', 150, 0), ('olive', 150, 0), ('red', 70, 0), ('red', 45, 0), ('red', 150, 0.68)]
    sheet = Image.new('RGB', (12 * 140 + 40, sum(h + 30 for _, h, _ in rows) + 20), PAPER); y = 20
    for tone, h, fd in rows:
        x = 20
        for i in range(12):
            t, (ax, ay) = make_tree(h, i, tone, fd, SHAPES[i % 3]); sheet.paste(t, (int(x + 60 - ax), int(y + h - ay)), t); x += 140
        y += h + 30
    sheet.save(sys.argv[1]); print('written', sys.argv[1])
