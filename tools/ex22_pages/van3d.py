"""Presentation · a small 3D moving van (a pickup loaded with boxes, an armchair and a lamp) rendered as sprites for
moving_vans.py (owner, 1 Dec 2026: "make the cars 3D").
A low-poly model of convex pieces (boxes, an extruded cab, wheel cylinders, a lamp shade), drawn with an orthographic camera
looking north at ELEV degrees above the ground: back faces culled, pieces painted far to near, faces shaded by one light, dark
outlines, supersampled, then a thin white halo (as every name and key on the maps). Colours only from the analysis palette.
sprite(yaw, pitch, unit) -> (RGBA image, anchor): yaw 0 = heading east, counter-clockwise, in degrees; pitch > 0 = nose up;
unit = pixels per model unit (the van is 50 units long); anchor = the pixel of the ground point under the van's middle.
shadow(yaw, unit) -> (L image, anchor): the van's footprint on the ground, blurred.
Not part of the site or of the tests."""
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _bw

_A = _bw._P['analysis']; _hx = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
RED, DARK, ROSE, BLUSH, TINT, GREY = (_hx(_A[k]) for k in ('red', 'blue', 'rose', 'blush', 'redTint', 'grey'))
ELEV = 42.0
_SE, _CE = math.sin(math.radians(ELEV)), math.cos(math.radians(ELEV))
_TOWARD = np.array([0.0, -_CE, _SE])                         # from the scene toward the camera
_LIGHT = np.array([-0.55, -0.45, 0.75]); _LIGHT /= np.linalg.norm(_LIGHT)


def _newell(V):
    n = np.zeros(3)
    for i in range(len(V)):
        a, b = V[i], V[(i + 1) % len(V)]
        n += [(a[1] - b[1]) * (a[2] + b[2]), (a[2] - b[2]) * (a[0] + b[0]), (a[0] - b[0]) * (a[1] + b[1])]
    return n / (np.linalg.norm(n) or 1)


def _obj(faces, decals=()):
    """faces: [(V, colour)] of one convex piece (orientation fixed outward here); decals: [(V, colour, outward hint)]"""
    allv = np.vstack([V for V, _ in faces]); c = allv.mean(0)
    out = []
    for V, col in faces:
        V = np.asarray(V, float); n = _newell(V)
        if np.dot(n, V.mean(0) - c) < 0: V = V[::-1]
        out.append((V, col))
    dec = []
    for V, col, hint in decals:
        V = np.asarray(V, float) + np.asarray(hint, float) * 0.12; n = _newell(V)
        if np.dot(n, hint) < 0: V = V[::-1]
        dec.append((V, col))
    return {'faces': out, 'decals': dec}


def _box(x0, x1, y0, y1, z0, z1, col, decals=()):
    V = np.array([[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0], [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]], float)
    F = [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
    return _obj([(V[f], col) for f in F], decals)


def _extrude(prof, y0, y1, col, decals=()):
    """a convex profile [(x, z)] extruded along y"""
    A_ = [(x, y0, z) for x, z in prof]; B_ = [(x, y1, z) for x, z in prof]; n = len(prof)
    faces = [(A_, col), (B_, col)] + [([A_[i], A_[(i + 1) % n], B_[(i + 1) % n], B_[i]], col) for i in range(n)]
    return _obj(faces, decals)


def _wheel(cx, cz, r, y0, y1, n=14):
    ring = [(cx + r * math.cos(2 * math.pi * i / n), cz + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    out = y1 if abs(y1) > abs(y0) else y0; s = 1 if out > 0 else -1
    hub = [(cx + 0.45 * r * math.cos(2 * math.pi * i / 10), out, cz + 0.45 * r * math.sin(2 * math.pi * i / 10)) for i in range(10)]
    return _extrude(ring, y0, y1, DARK, [(hub, GREY, (0, s, 0))])


def _frustum(cx, cy, z0, z1, r0, r1, col):
    b = [(cx - r0, cy - r0, z0), (cx + r0, cy - r0, z0), (cx + r0, cy + r0, z0), (cx - r0, cy + r0, z0)]
    t = [(cx - r1, cy - r1, z1), (cx + r1, cy - r1, z1), (cx + r1, cy + r1, z1), (cx - r1, cy + r1, z1)]
    return _obj([(b, col), (t, col)] + [([b[i], b[(i + 1) % 4], t[(i + 1) % 4], t[i]], col) for i in range(4)])


def _model():
    tape = lambda x0, x1, y, z: [(x0, y - 0.6, z), (x1, y - 0.6, z), (x1, y + 0.6, z), (x0, y + 0.6, z)]
    cab = [(6, 6), (24, 6), (24.6, 13), (21, 14.6), (17, 22.6), (7, 22.6)]
    win = lambda y: [(8.6, y, 15.2), (19.6, y, 15.2), (16.6, y, 21.3), (8.6, y, 21.3)]
    shield = [(20.6, -9.2, 15.4), (20.6, 9.2, 15.4), (17.4, 9.2, 21.8), (17.4, -9.2, 21.8)]
    lamp_f = lambda y0, y1: [(24.62, y0, 8.6), (24.62, y1, 8.6), (24.75, y1, 10.6), (24.75, y0, 10.6)]
    sh_n = (0.894, 0, 0.447)
    return [
        _box(-22, 22, -9, 9, 3.2, 6.2, DARK),                                                    # underbody
        _wheel(-14, 4.3, 4.3, 8.4, 11.4), _wheel(-14, 4.3, 4.3, -11.4, -8.4),
        _wheel(15, 4.3, 4.3, 8.4, 11.4), _wheel(15, 4.3, 4.3, -11.4, -8.4),
        _box(-24, 6, -10.5, 10.5, 6, 12.4, RED, [([(-24, -10, 8.2), (-24, -7.6, 8.2), (-24, -7.6, 10.2), (-24, -10, 10.2)], ROSE, (-1, 0, 0)),
                                                 ([(-24, 7.6, 8.2), (-24, 10, 8.2), (-24, 10, 10.2), (-24, 7.6, 10.2)], ROSE, (-1, 0, 0))]),
        _extrude(cab, -10.5, 10.5, RED, [(win(-10.5), BLUSH, (0, -1, 0)), (win(10.5), BLUSH, (0, 1, 0)), (shield, BLUSH, sh_n),
                                         (lamp_f(-9.4, -6.6), BLUSH, (1, 0, 0)), (lamp_f(6.6, 9.4), BLUSH, (1, 0, 0))]),
        _box(-22.6, -13, -9.2, 1, 12.4, 21, BLUSH, [(tape(-22.6, -13, -4.1, 21), TINT, (0, 0, 1))]),          # boxes
        _box(-22.6, -15, 1.6, 9.2, 12.4, 18.6, BLUSH, [(tape(-22.6, -15, 5.4, 18.6), TINT, (0, 0, 1))]),
        _box(-21, -14.2, -7.6, -0.2, 21, 27, BLUSH, [(tape(-21, -14.2, -3.9, 27), TINT, (0, 0, 1))]),
        _box(-11, 3.4, -8.6, 8.6, 12.4, 16.4, ROSE),                                              # armchair: seat, back, arms
        _box(-11, -8, -8.6, 8.6, 16.4, 25.4, ROSE),
        _box(-8, 3.4, -8.6, -6, 16.4, 20, ROSE), _box(-8, 3.4, 6, 8.6, 16.4, 20, ROSE),
        _box(1.2, 2.4, 6.7, 7.9, 20, 30, DARK),                                                   # floor lamp
        _frustum(1.8, 7.3, 29.2, 33.6, 3.2, 1.7, GREY),
    ]


_MODEL = None


def _xf(V, yaw, pitch):
    p, y = math.radians(pitch), math.radians(yaw)
    x, yy, z = V[:, 0], V[:, 1], V[:, 2] - 12.0
    x1, z1 = x * math.cos(p) - z * math.sin(p), x * math.sin(p) + z * math.cos(p)
    return np.column_stack([x1 * math.cos(y) - yy * math.sin(y), x1 * math.sin(y) + yy * math.cos(y), z1 + 12.0])


_proj = lambda W: (W[:, 0], -(W[:, 1] * _SE + W[:, 2] * _CE))           # screen x, screen y (down)
_near = lambda W: float(np.mean(-W[:, 1] * _CE + W[:, 2] * _SE))


def _shade(col, n):
    f = 0.74 + 0.36 * max(0.0, float(np.dot(n, _LIGHT)))
    return tuple(int(min(255, c * f + (12 if f > 1 else 0))) for c in col)


def sprite(yaw, pitch, unit, ss=4, halo=2, outline=1.0):
    global _MODEL
    _MODEL = _MODEL or _model()
    s = unit * ss; items = []
    for ob in _MODEL:
        W = [(_xf(V, yaw, pitch), col) for V, col in ob['faces']]
        D = [(_xf(V, yaw, pitch), col) for V, col in ob['decals']]
        items.append((_near(np.vstack([w for w, _ in W])), W, D))
    items.sort(key=lambda t: t[0])
    pts = np.vstack([np.column_stack(_proj(w)) for _, W, _ in items for w, _ in W]) * s
    pad = 4 * ss + halo * ss
    ox, oy = -pts[:, 0].min() + pad, -pts[:, 1].min() + pad
    w, h = int(pts[:, 0].max() + ox + pad), int(pts[:, 1].max() + oy + pad)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    lw = max(1, int(round(outline * ss * unit / 2.1)))
    for _, W, D in items:
        for group in (W, D):
            for V, col in group:
                n = _newell(V)
                if np.dot(n, _TOWARD) <= 1e-6: continue
                sx, sy = _proj(V)
                d.polygon(list(zip(sx * s + ox, sy * s + oy)), fill=_shade(col, n) + (255,), outline=DARK + (255,), width=lw)
    im = im.convert('RGBa').resize((max(1, w // ss), max(1, h // ss)), Image.LANCZOS).convert('RGBA')
    if halo:
        a = im.getchannel('A').filter(ImageFilter.MaxFilter(2 * halo + 1))
        base = Image.new('RGBA', im.size, (255, 255, 255, 0)); base.putalpha(a); base.alpha_composite(im); im = base
    return im, (ox / ss, oy / ss)


def shadow(yaw, unit, ss=4, blur=2.2):
    global _MODEL
    _MODEL = _MODEL or _model()
    s = unit * ss
    polys = [np.column_stack([_xf(V, yaw, 0)[:, 0], -_xf(V, yaw, 0)[:, 1] * _SE]) * s for ob in _MODEL for V, _ in ob['faces']]
    allp = np.vstack(polys); pad = (6 + 3 * blur) * ss
    ox, oy = -allp[:, 0].min() + pad, -allp[:, 1].min() + pad
    w, h = int(allp[:, 0].max() + ox + pad), int(allp[:, 1].max() + oy + pad)
    im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im)
    for P in polys: d.polygon([(x + ox, y + oy) for x, y in P], fill=255)
    im = im.resize((max(1, w // ss), max(1, h // ss)), Image.LANCZOS).filter(ImageFilter.GaussianBlur(blur))
    return im, (ox / ss, oy / ss)


if __name__ == '__main__':      # a contact sheet of headings and pitches
    out = sys.argv[1]; U = float(sys.argv[2]) if len(sys.argv) > 2 else 2.1
    tiles = [sprite(yw, p, U) for p in (0, 12, -12) for yw in range(0, 360, 45)]
    tw, th = max(t[0].width for t in tiles) + 10, max(t[0].height for t in tiles) + 10
    sheet = Image.new('RGB', (tw * 8, th * 3), (232, 232, 232))
    for i, (im, _) in enumerate(tiles): sheet.paste(im, ((i % 8) * tw + 5, (i // 8) * th + 5), im)
    sheet.save(out); print('written', out, sheet.size)
