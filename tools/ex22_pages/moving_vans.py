"""Presentation · animation "Where do people go?" (owner, 1 Dec 2026: "a map with only the five towns, and an animation of cars
loaded with household things that lift off the ground and land on the five towns; it should express and answer where people
go" — then "make the cars 3D").
The zoomed-out 16:9 frame of the population-change slide, on the same drawn plan: only the five towns are coloured (where people
live), the city of Granada in the grey of the population map. 3D moving vans (van3d.py: a pickup loaded with boxes, an armchair and
a lamp) lift off from the city, fly on an arc with their shadow on the ground, and land on the five towns. Each van is PER people
who moved house from the city of Granada to that town in the years YEARS (INE EMCR microdata, emcr_flows.py). The towns fill with
red as their vans land, a counter beside each name counts the people, and a thin red line stays behind every van, so the bundles
show where people go. Start and end points inside a municipality and the routes are schematic (INE records municipalities only);
the key says so.
Usage: python3 tools/ex22_pages/moving_vans.py <layers.npz (income_rent_map.py DUMP=)> <emcr_flows.json> <out dir>
  env FONT_DIR, YEARS (default 2023-2025: the years INE names all five towns), PER (people per van, default 50), FPS (30),
  SECONDS (at least 20), WIDTH (3840; smaller for a quick look), SEED, STILLS=s1,s2,… (write only those moments as PNG).
  writes <out>/where_do_people_go_<WIDTH>.mp4 (H.264) and where_do_people_go_end.png (the last frame).
Not part of the site or of the tests."""
import os, sys, json, math, subprocess, time
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from shapely import wkb
from pyproj import Transformer
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _bw, van3d

LAYERS, FLOWS, OUT = sys.argv[1:4]
os.makedirs(OUT, exist_ok=True)
FD = os.environ.get('FONT_DIR', ''); _fc = {}


def fnt(w, size):
    key = (w, max(1, int(round(size))))
    if key not in _fc:
        _fc[key] = ImageFont.truetype(os.path.join(FD, {'b': 'IBMPlexSans-SemiBold.ttf', 'r': 'IBMPlexSans-Regular.ttf'}[w]) if FD else
                                      '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', key[1])
    return _fc[key]


hx = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
AN = _bw._P['analysis']
RED, DARK, ROSE, BLUSH, TINT = (hx(AN[c]) for c in ('red', 'blue', 'rose', 'blush', 'redTint'))
CITY = hx(AN['tour']['chg'][0]); INK, WHITE, GREYT = (26, 26, 26), (255, 255, 255), (95, 95, 95)
OW = int(os.environ.get('WIDTH', 3840)); OH = OW * 9 // 16; k = OW / 3840.0
FPS = int(os.environ.get('FPS', 30)); PER = int(os.environ.get('PER', 50))
Y0, Y1 = map(int, os.environ.get('YEARS', '2023-2025').split('-'))
rng = np.random.default_rng(int(os.environ.get('SEED', 11)))
STILLS = [float(v) for v in os.environ.get('STILLS', '').split(',') if v]
K = lambda v: max(1, int(round(v * k)))

# ---- layers from income_rent_map.py (DUMP=): the faded plan, where people live, the census sections, the municipal outlines
z = np.load(LAYERS); FX0, FY0, FX1, FY1, RES = map(float, z['frame'])
base, built, L, cumun = z['base'], z['built'], z['L'], list(z['cumun'])
munis = {c: wkb.loads(h, hex=True) for c, h in json.loads(str(z['munis'])).items()}
TOWNS = [('Armilla', '18021', 'ARMILLA', (-3.623, 37.141)), ('Las Gabias', '18905', 'LAS GABIAS', (-3.668, 37.134)),
         ('Ogíjares', '18145', 'OGÍJARES', (-3.606, 37.120)), ('Churriana de la Vega', '18062', 'CHURRIANA', (-3.646, 37.145)),
         ('Alhendín', '18014', 'ALHENDÍN', (-3.644, 37.108))]
GRA = '18087'
tix = {c: i for i, (_, c, _, _) in enumerate(TOWNS)}; tix[GRA] = 5
sec_t = np.array([tix.get(c, -1) for c in cumun], np.int16)
tp = np.where(L > 0, sec_t[np.maximum(L - 1, 0)], -1).astype(np.int16); tp[~built] = -1
if base.shape[1] != OW:
    base = np.asarray(Image.fromarray(base).resize((OW, OH), Image.LANCZOS))
    tp = np.asarray(Image.fromarray((tp + 1).astype(np.uint8)).resize((OW, OH), Image.NEAREST)).astype(np.int16) - 1
R = RES / k
T = Transformer.from_crs(4326, 25830, always_xy=True)
px = lambda x, y: ((x - FX0) / R, (FY1 - y) / R)
pxll = lambda ll: px(*T.transform(*ll))

# ---- the figures
F = json.load(open(FLOWS))['years']; yrs = [str(y) for y in range(Y0, Y1 + 1)]
for y in yrs:
    if not all(F[y]['named'].values()): sys.exit(f'{y}: INE does not name every town that year (under 10,000 residents) — choose other YEARS')
n_to = [sum(F[y]['to'][t] for y in yrs) for t, *_ in TOWNS]
n_back = sum(sum(F[y]['back'].values()) for y in yrs); n_out = sum(F[y]['out_total'] for y in yrs); TOT = sum(n_to)
nv = [max(1, int(round(n / PER))) for n in n_to]
YL = f'{Y0}–{Y1}' if Y1 > Y0 else str(Y0)
share = TOT / n_out
print('to the five', dict(zip([t for t, *_ in TOWNS], n_to)), 'total', TOT, 'vans', nv, 'back', n_back, 'leaving the city', n_out, f'share {share:.3f}')

# ---- the background: the plan, the city in grey, the five towns filling from blush to red
b3 = np.repeat(base[..., None], 3, 2).astype(np.float32)
static = b3.copy(); g = tp == 5; static[g] = b3[g] * (np.array(CITY) / 255.0); static = static.astype(np.uint8); del b3
boxes, masks = [], []
for i in range(5):
    ys, xs = np.nonzero(tp == i); bb = (ys.min(), ys.max() + 1, xs.min(), xs.max() + 1)
    boxes.append(bb); masks.append(tp[bb[0]:bb[1], bb[2]:bb[3]] == i)
STOPS = [np.array(c, float) for c in (BLUSH, TINT, ROSE, RED)]


def ramp(p):
    p = min(1.0, max(0.0, p)) * 3; i = min(2, int(p)); f = p - i
    return STOPS[i] * (1 - f) + STOPS[i + 1] * f


lim = []
for c in [GRA] + [c for _, c, *_ in TOWNS]:
    gm = munis.get(c)
    for p in ([] if gm is None else [gm] if gm.geom_type == 'Polygon' else list(gm.geoms)): lim.append([px(*xy) for xy in p.exterior.coords])
_bgc = {}


def background(prog):
    if prog in _bgc: return _bgc[prog]
    arr = static.copy()
    for i in range(5):
        y0, y1, x0, x1 = boxes[i]; m = masks[i]; sub = arr[y0:y1, x0:x1]
        sub[m] = (base[y0:y1, x0:x1][m][:, None] * (ramp(prog[i]) / 255.0)).astype(np.uint8)
    im = Image.fromarray(arr); d = ImageDraw.Draw(im)
    for ln in lim: d.line(ln, fill=(70, 70, 70), width=K(3), joint='curve')
    _bgc.clear(); _bgc[prog] = im
    return im


# ---- names (above the lines, under the vans)
labels = Image.new('RGBA', (OW, OH), (0, 0, 0, 0)); ld = ImageDraw.Draw(labels)


def spaced(d, t, cx, y, f, fill, sp, stroke):
    w = sum(d.textlength(ch, font=f) for ch in t) + f.size * sp * (len(t) - 1); x = cx - w / 2
    for ch in t: d.text((x, y), ch, font=f, fill=fill, anchor='lm', stroke_width=stroke, stroke_fill=WHITE); x += d.textlength(ch, font=f) + f.size * sp
    return w


for t, ll in (('ALBAICÍN', (-3.592, 37.184)), ('CENTRO', (-3.603, 37.174)), ('NORTE', (-3.610, 37.200)), ('BEIRO', (-3.611, 37.188)),
              ('CHANA', (-3.626, 37.182)), ('RONDA', (-3.614, 37.170)), ('ZAIDÍN', (-3.598, 37.155)), ('GENIL', (-3.585, 37.164))):
    x, y = pxll(ll); spaced(ld, t, x, y, fnt('b', 26 * k), (80, 80, 80), 0.2, K(3))
x, y = pxll((-3.640, 37.192)); spaced(ld, 'GRANADA', x, y, fnt('b', 66 * k), INK, 0.14, K(7))
TL = []
for t, c, lab, ll in TOWNS:
    x, y = pxll(ll); spaced(ld, lab, x, y, fnt('b', 40 * k), INK, 0.1, K(5)); TL.append((x, y))

# ---- the key, bottom left (small, no box, white halo — as on the other slides)
key = Image.new('RGBA', (OW, OH), (0, 0, 0, 0)); kd = ImageDraw.Draw(key)
fS, fR, fN = fnt('r', 19 * k), fnt('r', 21 * k), fnt('r', 17 * k); HAL = K(6)
icon, ianc = van3d.sprite(200, 0, 1.05 * k, halo=1)
rows = [('van', f'{PER} people who moved house'), ('town', 'the five towns (coloured where people live)'), ('city', 'the city of Granada'),
        ('line', 'one move, city → town')]
sub = [f'Moves from the city of Granada to the five towns, {YL}', 'INE · Estadística de Migraciones y Cambios de Residencia (EMCR), microdata']
notes = ['Start and end points inside a municipality and the routes are schematic: INE records the municipality only.',
         f'INE names a municipality only from 10,000 residents (Alhendín from 2023), hence {YL}.']
RH = 44 * k; SWW, SWH = 58 * k, 26 * k
kh = len(sub) * 30 * k + 16 * k + len(rows) * RH + 14 * k + len(notes) * 26 * k
x0, y = 44 * k, OH - 40 * k - kh
for t in sub: y += 30 * k; kd.text((x0, y), t, font=fS, fill=(70, 70, 70), anchor='ls', stroke_width=HAL, stroke_fill=WHITE)
y += 16 * k
for kind, t in rows:
    y += RH; cy = y - SWH / 2 - 2 * k
    if kind == 'van': key.alpha_composite(icon, (int(x0 + SWW / 2 - icon.width / 2), int(cy - icon.height / 2)))
    elif kind == 'line':
        kd.rectangle([x0 - 2 * k, cy - 8 * k, x0 + SWW + 2 * k, cy + 8 * k], fill=WHITE)
        kd.line([(x0, cy + 5 * k), (x0 + SWW / 2, cy - 4 * k), (x0 + SWW, cy - 5 * k)], fill=RED, width=K(3), joint='curve')
    else:
        kd.rectangle([x0 - 2 * k, y - SWH - 2 * k, x0 + SWW + 2 * k, y + 2 * k], fill=WHITE)
        kd.rectangle([x0, y - SWH, x0 + SWW, y], fill=RED if kind == 'town' else CITY)
    kd.text((x0 + SWW + 22 * k, y - 4 * k), t, font=fR, fill=INK, anchor='ls', stroke_width=HAL, stroke_fill=WHITE)
y += 14 * k
for t in notes: y += 26 * k; kd.text((x0, y), t, font=fN, fill=(90, 90, 90), anchor='ls', stroke_width=HAL, stroke_fill=WHITE)
KB = key.getbbox(); key = key.crop(KB)

# ---- the question and its answer, top right (as info_block.py: right-aligned, white halo, no box)
info = Image.new('RGBA', (OW, OH), (0, 0, 0, 0)); idr = ImageDraw.Draw(info)
XR = 3770 * k; y = 92 * k; IH = K(8)
idr.text((XR, y), 'WHERE DO PEOPLE GO?', font=fnt('b', 46 * k), fill=RED, anchor='rm', stroke_width=K(9), stroke_fill=WHITE); y += 74 * k
for t in ('People who moved house from the city of Granada', f'to the five towns around the air base, {YL}'):
    idr.text((XR, y), t, font=fnt('r', 31 * k), fill=INK, anchor='rm', stroke_width=IH, stroke_fill=WHITE); y += 48 * k
NUM_Y = y + 62 * k
END = [('r', 31, INK, 'one in seven of everyone who moved from the city'),
       ('r', 31, INK, f'to somewhere else in Spain ({n_out:,})'),
       ('g', 27, GREYT, f'The other way, from the five towns to the city: {n_back:,}')]
IB = info.getbbox(); info = info.crop(IB)

# ---- the vans: stratified launches, so every town fills at the same pace
from scipy import ndimage   # start points: the city itself (its largest built-up piece), not the municipality's outlying patches
_gm = tp == 5; _lb, _n = ndimage.label(ndimage.binary_dilation(_gm, iterations=K(6)))
cityp = np.argwhere(_gm & (_lb == 1 + int(np.argmax(ndimage.sum(_gm, _lb, range(1, _n + 1))))))
vans = []; TA, TB = 0.8, 11.5
for i in range(5):
    dest = np.argwhere(tp == i)
    for j in range(nv[i]):
        oy, ox = cityp[rng.integers(len(cityp))]; dy, dx = dest[rng.integers(len(dest))]
        P0, P2 = np.array([ox, oy], float), np.array([dx, dy], float); c = P2 - P0; D = float(np.hypot(*c))
        P1 = (P0 + P2) / 2 + np.array([-c[1], c[0]]) / D * D * rng.uniform(0.07, 0.17)
        es = np.linspace(0, 1, 60)[:, None]
        vans.append(dict(town=i, t0=TA + (j + rng.uniform(0.15, 0.85)) / nv[i] * (TB - TA), dur=1.3 + D / (620 * k),
                         P=(P0, P1, P2), H=(58 + 0.05 * D / k) * k, path=(1 - es) ** 2 * P0 + 2 * (1 - es) * es * P1 + es ** 2 * P2))
for v in vans: v['t1'] = v['t0'] + v['dur']
T_END = max(v['t1'] for v in vans) + 0.6
SEC = max(float(os.environ.get('SECONDS', 20)), T_END + 3.2); NF = int(round(SEC * FPS))
bez = lambda v, e: (1 - e) ** 2 * v['P'][0] + 2 * (1 - e) * e * v['P'][1] + e ** 2 * v['P'][2]

# ---- sprites (cached): heading in 5° steps, pitch in 5 steps, size in steps of 0.04
UNIT = 2.2 * k; SE = math.sin(math.radians(van3d.ELEV)); _sp, _sh = {}, {}


def van_sprite(yaw_i, pitch_i, s):
    key_ = (yaw_i, pitch_i, s)
    if key_ not in _sp:
        if (yaw_i, pitch_i) not in _sp: _sp[(yaw_i, pitch_i)] = van3d.sprite(yaw_i * 5, pitch_i * 6, UNIT * 1.12, halo=2)
        im, (ax, ay) = _sp[(yaw_i, pitch_i)]; f = s / 1.12
        _sp[key_] = (im.resize((max(1, round(im.width * f)), max(1, round(im.height * f))), Image.LANCZOS), (ax * f, ay * f))
    return _sp[key_]


def van_shadow(yaw_i, s):
    if yaw_i not in _sh: _sh[yaw_i] = van3d.shadow(yaw_i * 5, UNIT * 1.12)
    im, (ax, ay) = _sh[yaw_i]; f = s / 1.12
    return im.resize((max(1, round(im.width * f)), max(1, round(im.height * f))), Image.BILINEAR), (ax * f, ay * f)


def ribbon(pts, w):
    pts = np.asarray(pts, float)
    if len(pts) < 2: return None
    tg = np.gradient(pts, axis=0); n = np.column_stack([-tg[:, 1], tg[:, 0]]); n /= np.maximum(1e-9, np.hypot(n[:, 0], n[:, 1]))[:, None]
    a, b = pts + n * w / 2, pts - n * w / 2
    return [tuple(p) for p in a] + [tuple(p) for p in b[::-1]]


def frame(t):
    landed = [sum(1 for v in vans if v['town'] == i and t >= v['t1']) for i in range(5)]
    im = background(tuple(landed[i] / nv[i] for i in range(5))).copy(); d = ImageDraw.Draw(im, 'RGBA')
    # lines left behind (one polygon each, so nothing doubles up inside a line)
    for v in vans:
        tau = (t - v['t0']) / v['dur']
        if tau <= 0: continue
        e = 1.0 if tau >= 1 else 0.5 - 0.5 * math.cos(math.pi * tau)
        m = int(e * 59); pts = list(v['path'][:m + 1]) + [bez(v, e)]
        rb = ribbon(pts, 3.2 * k)
        if rb: d.polygon(rb, fill=RED + (88 if tau >= 1 else 120,))
    im.paste(labels, (0, 0), labels); d = ImageDraw.Draw(im, 'RGBA')
    for i, (x, y) in enumerate(TL):     # counters under the names
        n = round(n_to[i] * landed[i] / nv[i])
        if n: d.text((x, y + 44 * k), f'+{n:,}', font=fnt('b', 34 * k), fill=RED, anchor='mm', stroke_width=K(7), stroke_fill=WHITE)
    # rings: a puff where a van lifts off, a red ring where it lands (flat, on the ground)
    for v in vans:
        u = (t - v['t0']) / 0.5
        if 0 <= u < 1:
            x, y = v['P'][0]; r = (8 + 34 * u) * k
            d.ellipse([x - r, y - r * SE, x + r, y + r * SE], outline=(90, 90, 90, int(150 * (1 - u))), width=K(3))
        u = (t - v['t1']) / 0.8
        if 0 <= u < 1:
            x, y = v['P'][2]; r = (10 + 52 * u) * k
            d.ellipse([x - r, y - r * SE, x + r, y + r * SE], outline=RED + (int(220 * (1 - u)),), width=K(4))
    # shadows, then the vans (far to near)
    live = []
    for v in vans:
        tau = (t - v['t0']) / v['dur']
        if tau < 0 or t > v['t1'] + 0.45: continue
        if tau <= 1:
            e = 0.5 - 0.5 * math.cos(math.pi * tau); gx, gy = bez(v, e)
            de = 0.5 * math.pi * math.sin(math.pi * tau) + 1e-3
            dv = 2 * (1 - e) * (v['P'][1] - v['P'][0]) + 2 * e * (v['P'][2] - v['P'][1])
            h = v['H'] * math.sin(math.pi * tau) ** 0.85; s = 0.8 + 0.32 * math.sin(math.pi * tau)
            pitch = 13 * math.sin(2 * math.pi * tau); alpha = min(1.0, tau / 0.07)
        else:
            u = (t - v['t1']) / 0.45; gx, gy = v['P'][2]; h = 0; s = 0.8 * (1 - 0.3 * u); pitch = 0; alpha = 1 - u; dv = 2 * (v['P'][2] - v['P'][1])
        a = math.atan2(-dv[1], dv[0]); yaw = math.degrees(math.atan2(math.sin(a), math.cos(a) * SE)) % 360
        live.append((gy, gx, h, s, int(round(yaw / 5)) % 72, max(-2, min(2, int(round(pitch / 6)))), alpha, tau))
    for gy, gx, h, s, yi, pi_, alpha, tau in live:
        sh, (ax, ay) = van_shadow(yi, round(s * 25) / 25)
        lift = math.sin(math.pi * min(1, max(0, tau)))
        f = 0.38 * alpha * (1 - 0.55 * lift)
        im.paste((40, 30, 30), (int(round(gx - ax)), int(round(gy - ay))), sh.point(lambda q: int(q * f)))
    for gy, gx, h, s, yi, pi_, alpha, tau in sorted(live, key=lambda r: r[0]):
        sp, (ax, ay) = van_sprite(yi, pi_, round(s * 25) / 25)
        mask = sp.getchannel('A') if alpha >= 0.999 else sp.getchannel('A').point(lambda q: int(q * alpha))
        im.paste(sp, (int(round(gx - ax)), int(round(gy - h - ay))), mask)
    # key and the question with its answer
    im.paste(key, KB[:2], key); im.paste(info, IB[:2], info); d = ImageDraw.Draw(im, 'RGBA')
    shown = sum(round(n_to[i] * landed[i] / nv[i]) for i in range(5))
    f1, f2 = fnt('b', 96 * k), fnt('r', 34 * k)
    wp = d.textlength(' people', font=f2)
    d.text((XR, NUM_Y), ' people', font=f2, fill=INK, anchor='rs', stroke_width=K(8), stroke_fill=WHITE)
    d.text((XR - wp, NUM_Y), f'{shown:,}', font=f1, fill=RED, anchor='rs', stroke_width=K(10), stroke_fill=WHITE)
    u = min(1.0, max(0.0, (t - T_END) / 0.9))
    if u > 0:
        y = NUM_Y + 70 * k; aa = int(255 * u)
        for w_, sz, col, txt in END:
            if w_ == 'g': y += 14 * k
            d.text((XR, y), txt, font=fnt('b' if w_ == 'b' else 'r', sz * k), fill=col + (aa,), anchor='rm', stroke_width=K(8), stroke_fill=WHITE + (aa,))
            y += 46 * k
    return im


t_start = time.time()
if STILLS:
    for s in STILLS:
        frame(s).save(os.path.join(OUT, f'still_{OW}_{s:05.2f}.png')); print('still', s)
    sys.exit(0)
mp4 = os.path.join(OUT, f'where_do_people_go_{OW}.mp4')
ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{OW}x{OH}', '-r', str(FPS), '-i', '-',
                       '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', mp4], stdin=subprocess.PIPE)
for fi in range(NF):
    im = frame(fi / FPS); ff.stdin.write(im.tobytes())
    if fi == NF - 1: im.save(os.path.join(OUT, 'where_do_people_go_end.png'), optimize=True)
    if fi % 60 == 0: print(f'frame {fi}/{NF}  {time.time() - t_start:.0f}s', flush=True)
ff.stdin.close(); ff.wait()
print('written', mp4, f'{NF} frames, {SEC:.1f} s, {time.time() - t_start:.0f}s')
