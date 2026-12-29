"""Trees for collages, grown by the script (no photo behind them): the same tree seen from the side and from above, with a transparent background.
Usage: cutout_trees.py OUT_DIR       writes <kind><n>.png (side, trunk at the bottom centre) and <kind><n>_top.png"""
import sys, os, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
out = sys.argv[1]; os.makedirs(out, exist_ok=True); LX = np.array([-.52, .62, .58]); LX /= np.linalg.norm(LX)                 # light from the upper left
#        height of crown start, crown half width, puffs, leaves, leaf size, dark, mid, light, trunk width
KIND = {'plane': (.20, .43, 74, 46000, 8.6, (38, 58, 28), (92, 122, 52), (176, 190, 98), .030), 'poplar': (.07, .125, 60, 40000, 6.6, (40, 62, 34), (96, 128, 62), (178, 194, 112), .020),
        'olive': (.20, .56, 60, 38000, 8.4, (58, 70, 54), (122, 134, 100), (196, 202, 168), .050), 'cypress': (.04, .085, 60, 34000, 5.4, (22, 38, 26), (50, 76, 44), (104, 128, 74), .018), 'fruit': (.24, .47, 52, 34000, 9.0, (52, 76, 30), (120, 148, 58), (202, 208, 108), .032)}
def grow(kind, seed, H=1500):
    g = np.random.default_rng(seed); c0, wd, np_, nl, ls, dk, md, lt, tw = KIND[kind]; tall = kind in ('poplar', 'cypress'); pts = []; br = []
    puffs = []
    for i in range(np_):                                                       # puffs of leaves on branches round the trunk
        if tall: t = (i + g.random()) / np_; z = c0 + (1 - c0) * t * .97; pr = math.sin(math.pi * min(1, (t * .80 + .14))) ** .55; r = wd * pr * g.uniform(0, .34); s = wd * g.uniform(.62, .86) * (.42 + .62 * pr)
        else: t = (i + g.random()) / np_; z = c0 + (1 - c0) * (.10 + .80 * t); r = wd * math.sqrt(max(.02, 1 - ((t - .36) / .70) ** 2)) * g.uniform(.30, .84); s = wd * g.uniform(.20, .36) * (1 - .25 * t)
        a = g.random() * 2 * math.pi; puffs.append((r * math.cos(a), r * math.sin(a), min(z, 1 - s * .75), s))
        br.append(((0, 0, max(c0 * .75, z - r * g.uniform(.7, 1.3) - .05)), puffs[-1][:3]))
    per = nl // np_
    for x, y, z, s in puffs:
        v = g.normal(size=(per, 3)); v /= np.linalg.norm(v, axis=1)[:, None]; rad = s * (g.random(per) ** .36) * (1 + .07 * g.normal(size=per)); p = v * rad[:, None] * [1, 1, .82 if not tall else 1.25] + [x, y, z]; pts.append(np.c_[p, v])
    P = np.concatenate(pts); P = P[P[:, 2] > c0 * .8]; P[:, 2] = c0 + (P[:, 2] - P[:, 2].min()) * (1.0 - c0) / (P[:, 2].max() - P[:, 2].min()) if not tall else P[:, 2] / P[:, 2].max(); ctr = np.array([0, 0, (1 + c0) / 2]); q = P[:, :3] - ctr; q[:, 2] *= (wd * 2) / (1 - c0) if not tall else .25; n = q / (np.linalg.norm(q, axis=1)[:, None] + 1e-6); depth = np.clip(np.linalg.norm(q, axis=1) / wd, 0, 1.25)
    lum = .78 * (P[:, 3:] @ LX) + .52 * (n @ LX) + .42 * (depth - .72) + .16 * g.normal(size=len(P)); return P, br, lum, (c0, wd, tw, ls, dk, md, lt), g
def mixc(lum, dk, md, lt, g):
    t = np.clip(lum * .62 + .42, 0, 1); a = np.where(t[:, None] < .5, np.array(dk) + (np.array(md) - dk) * (t[:, None] * 2), np.array(md) + (np.array(lt) - md) * (t[:, None] * 2 - 1)); a += g.normal(size=(len(t), 1)) * 7 + g.normal(size=(len(t), 3)) * 4; return np.clip(a, 0, 255).astype(int)
def leaves(d, X, Y, sz, C, g):
    an = g.random(len(X)) * math.pi; ls = sz * g.uniform(.55, 1.35, len(X)); ca, sa = np.cos(an) * ls, np.sin(an) * ls; w = .52
    for x, y, a, b, c in zip(X, Y, ca, sa, C): d.polygon([(x + a, y + b), (x - b * w, y + a * w), (x - a, y - b), (x + b * w, y - a * w)], fill=(c[0], c[1], c[2], 255))
def side(kind, seed, H=1500):
    P, br, lum, (c0, wd, tw, ls, dk, md, lt), g = grow(kind, seed, H); W = int(H * (wd * 2.7 + .06)); W += W % 2; im = Image.new('RGBA', (W, H + 20), (md[0], md[1], md[2], 0)); d = ImageDraw.Draw(im); sx = lambda x: W / 2 + x * H; sy = lambda z: H + 8 - z * H * .985; tc = (96, 80, 64) if kind != 'olive' else (112, 102, 88)
    def limb(a, b, w0, w1, c):
        n = 14; px = [a[0] + (b[0] - a[0]) * i / n for i in range(n + 1)]; pz = [a[2] + (b[2] - a[2]) * (i / n) ** .8 for i in range(n + 1)]
        for i in range(n): w = (w0 + (w1 - w0) * i / n) * H; d.line([(sx(px[i]), sy(pz[i])), (sx(px[i + 1]), sy(pz[i + 1]))], fill=c, width=max(2, int(w)))
    back = P[:, 1] > 0; o = np.argsort(-P[:, 1]); P, lum = P[o], lum[o]; C = mixc(lum - .25 * (P[:, 1] > 0), dk, md, lt, g); nb = int((P[:, 1] > .05 * wd).sum()); leaves(d, sx(P[:nb, 0]), sy(P[:nb, 2]), ls, C[:nb], g)
    lean = g.uniform(-.012, .012); limb((lean, 0, 0), (0, 0, c0 + .10), tw * 1.25, tw * .8, tc + (255,)); limb((0, 0, c0 + .08), (g.uniform(-.02, .02), 0, .84), tw * .8, tw * .18, tc + (255,)); limb((lean - tw * .32, 0, 0), (-tw * .2, 0, c0 + .1), tw * .35, tw * .2, tuple(min(255, v + 34) for v in tc) + (255,))
    for a, b in br: limb(a, b, tw * .38, tw * .10, tuple(int(v * g.uniform(.8, 1.05)) for v in tc) + (255,))
    leaves(d, sx(P[nb:, 0]), sy(P[nb:, 2]), ls, C[nb:], g); return im
def top(kind, seed, D=900):
    P, br, lum, (c0, wd, tw, ls, dk, md, lt), g = grow(kind, seed); k = D / 2 / (wd * 1.32); im = Image.new('RGBA', (D, D), (md[0], md[1], md[2], 0)); d = ImageDraw.Draw(im); o = np.argsort(P[:, 2]); P = P[o]; r = np.hypot(P[:, 0], P[:, 1]) / wd; l = .55 * (-P[:, 0] / wd * .62 + P[:, 1] / wd * .62) + .55 * (P[:, 2] - .62) + .30 * (P[:, 3:] @ np.array([-.55, .55, .6])) + .16 * g.normal(size=len(P)) + .06
    leaves(d, D / 2 + P[:, 0] * k, D / 2 - P[:, 1] * k, ls * .95, mixc(l, dk, md, lt, g), g); return im
for kind, n in (('plane', 4), ('poplar', 3), ('olive', 3), ('cypress', 2), ('fruit', 3)):
    for i in range(n):
        a = side(kind, 11 * i + 5); a = a.filter(ImageFilter.GaussianBlur(.6)); a.resize((a.width * 3 // 5, a.height * 3 // 5), Image.LANCZOS).save(f'{out}/{kind}{i}.png'); b = top(kind, 11 * i + 5).filter(ImageFilter.GaussianBlur(.6)); b.resize((420, 420), Image.LANCZOS).save(f'{out}/{kind}{i}_top.png')
