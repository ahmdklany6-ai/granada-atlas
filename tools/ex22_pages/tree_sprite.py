"""A planning-diagram tree (owner, 1 Dec 2026: "trees like these" — the diagram trees of planning offices such as Sasaki): seen from
the side; a leafy, irregular crown (many small leaf clusters, a serrated edge), flat colour in two or three tones with darker patches on
the lower right and lighter ones on the upper left, slightly see-through; a dark trunk that forks into a Y whose branches show through
the crown. Each tree a slightly different green, as in the owner's references (tone 'green'); 'red', 'olive' (js/palette.js trees)
and 'grey' keep the studio palette.
make_tree(height_px, seed, tone='green'|'red'|'olive'|'grey', fade=0..1, shape='round'|'broad'|'tall') -> (RGBA, (ax, ay) trunk foot)
Used by scen_axon.py. Not part of the site or of the tests."""
import math, random
from PIL import Image, ImageDraw, ImageChops, ImageFilter

SHAPES = ('round', 'broad', 'tall')
PAPER = (246, 244, 242)
# per tone: a list of (light, base, shade) crown sets (one is picked per tree), and the trunk colour
TONES = {
    'green': ([((178, 196, 116), (152, 174, 98), (124, 146, 84)),      # yellow-green
               ((150, 172, 112), (122, 146, 94), (98, 122, 80)),       # mid green
               ((136, 156, 116), (110, 132, 96), (88, 108, 80)),       # grey-green
               ((138, 164, 150), (112, 140, 128), (90, 116, 106))],    # blue-green
              (66, 80, 70)),
    'red': ([((241, 225, 225), (220, 183, 183), (190, 119, 119)), ((235, 205, 205), (205, 150, 150), (175, 100, 100))], (106, 32, 29)),
    'olive': ([((228, 229, 211), (191, 176, 101), (164, 146, 80)), ((214, 205, 166), (164, 146, 80), (126, 123, 67))], (116, 54, 45)),
    'grey': ([((241, 241, 241), (205, 205, 205), (180, 180, 180))], (95, 95, 95)),
}
WIDTH = {'round': 0.80, 'broad': 0.98, 'tall': 0.58}
K = 4                                                       # internal supersampling


def _blobs(d, rng, cx, cy, rx, ry, n, rmin, rmax, rim=0.0):
    for _ in range(n):
        t = rng.uniform(0, 2 * math.pi); u = math.sqrt(rng.uniform(rim, 1.0))
        r = rng.uniform(rmin, rmax)
        x, y = cx + math.cos(t) * u * (rx - r * 0.6), cy + math.sin(t) * u * (ry - r * 0.6)
        d.ellipse([x - r, y - r, x + r, y + r], fill=255)


def make_tree(height_px, seed, tone='green', fade=0.0, shape='round'):
    rng = random.Random(seed * 7919 + {'round': 1, 'broad': 2, 'tall': 3}[shape])
    H = max(12, int(height_px)) * K
    w = H * WIDTH[shape]; W = int(w * 1.4) + 8 * K
    sets, trunk = TONES[tone]
    light, base, shade = sets[seed % len(sets)]
    f = lambda c: tuple(int(c[i] + (PAPER[i] - c[i]) * fade) for i in range(3))
    light, base, shade, trunk = f(light), f(base), f(shade), f(trunk)
    top, bot = H * 0.08, H * rng.uniform(0.72, 0.78)
    cx, cy = W / 2 + rng.uniform(-0.03, 0.03) * w, (top + bot) / 2
    rx, ry = w / 2, (bot - top) / 2
    unit = min(w, bot - top)
    # the crown: a body of leaf clusters, then a serrated rim of small ones
    m = Image.new('L', (W, H), 0); md = ImageDraw.Draw(m)
    md.ellipse([cx - rx * 0.62, cy - ry * 0.62, cx + rx * 0.62, cy + ry * 0.62], fill=255)
    _blobs(md, rng, cx, cy, rx, ry, 34, unit * 0.10, unit * 0.17)
    _blobs(md, rng, cx, cy, rx, ry, 70, unit * 0.035, unit * 0.07, rim=0.75)
    m = m.filter(ImageFilter.GaussianBlur(unit * 0.008)).point(lambda v: 255 if v > 128 else 0)
    # shade patches (lower right) and light patches (upper left), clipped to the crown
    sm = Image.new('L', (W, H), 0); sd = ImageDraw.Draw(sm)
    _blobs(sd, rng, cx + rx * 0.22, cy + ry * 0.28, rx * 0.78, ry * 0.62, 14, unit * 0.06, unit * 0.13)
    sd.ellipse([cx - rx * 1.2, cy + ry * 0.55, cx + rx * 1.2, cy + ry * 1.9], fill=255)   # the underside
    lm = Image.new('L', (W, H), 0); ld = ImageDraw.Draw(lm)
    _blobs(ld, rng, cx - rx * 0.28, cy - ry * 0.32, rx * 0.55, ry * 0.45, 9, unit * 0.05, unit * 0.10)
    sm = ImageChops.multiply(sm, m); lm = ImageChops.multiply(ImageChops.subtract(lm, sm), m)
    # a few darker clusters inside the shade
    dm = Image.new('L', (W, H), 0); dd = ImageDraw.Draw(dm)
    _blobs(dd, rng, cx + rx * 0.35, cy + ry * 0.45, rx * 0.45, ry * 0.3, 5, unit * 0.03, unit * 0.06)
    dm = ImageChops.multiply(dm, sm)
    deep = tuple(max(0, int(c * 0.86)) for c in shade)
    crown = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for col, mask in ((base, m), (shade, sm), (deep, dm), (light, lm)):
        crown.paste(Image.new('RGBA', (W, H), col + (255,)), (0, 0), mask)
    # the trunk below the crown, and a Y of branches seen through the crown
    tree = Image.new('RGBA', (W, H), (0, 0, 0, 0)); td = ImageDraw.Draw(tree)
    tx = cx + rng.uniform(-0.02, 0.02) * w; tw = max(K * 1.2, H * 0.022)
    fork = bot - (bot - top) * rng.uniform(0.18, 0.28)
    td.polygon([(tx - tw, H - 1), (tx + tw, H - 1), (tx + tw * 0.7, fork), (tx - tw * 0.7, fork)], fill=trunk + (255,))
    br = Image.new('RGBA', (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(br)
    for s in (-1, 1):
        ex, ey = tx + s * w * rng.uniform(0.14, 0.24), fork - (bot - top) * rng.uniform(0.28, 0.42)
        bd.line([(tx, fork), (ex, ey)], fill=trunk + (255,), width=int(tw * 1.0))
        bd.line([(ex, ey), (ex + s * w * 0.06, ey - (bot - top) * 0.12)], fill=trunk + (255,), width=int(tw * 0.6))
    if rng.random() < 0.6: bd.line([(tx, fork), (tx + rng.uniform(-0.04, 0.04) * w, fork - (bot - top) * 0.45)], fill=trunk + (255,), width=int(tw * 0.8))
    crown.putalpha(crown.getchannel('A').point(lambda a: int(a * 0.93)))   # slightly see-through
    tree.alpha_composite(crown)
    br.putalpha(br.getchannel('A').point(lambda a: int(a * 0.55)))         # the branches show through the leaves
    tree.alpha_composite(br)
    # down to size, crop, anchor at the trunk foot
    tree = tree.resize((max(1, W // K), max(1, H // K)), Image.LANCZOS)
    bb = tree.getbbox() or (0, 0, tree.width, tree.height)
    tree = tree.crop(bb)
    return tree, (tx / K - bb[0], (H - 1) / K - bb[1])


if __name__ == '__main__':   # a test sheet: python3 tree_sprite.py <out.png>
    import sys
    rows = [('green', 150, 0), ('red', 150, 0), ('green', 70, 0), ('green', 45, 0), ('green', 150, 0.68)]
    sheet = Image.new('RGB', (12 * 140 + 40, sum(h + 30 for _, h, _ in rows) + 20), PAPER); y = 20
    for tone, h, fd in rows:
        x = 20
        for i in range(12):
            t, (ax, ay) = make_tree(h, i, tone, fd, SHAPES[i % 3]); sheet.paste(t, (int(x + 60 - ax), int(y + h - ay)), t); x += 140
        y += h + 30
    sheet.save(sys.argv[1]); print('written', sys.argv[1])
