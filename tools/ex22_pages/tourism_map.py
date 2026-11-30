"""Presentation · tourism map, A1 at 1:25,000, in the studio's map language (owner, 29 Nov 2026: "make sure the hotels are in the right
places, improve the map and the file, redo it in our design language and make it readable").
Rebuilds a supplied draft (granada-tourism-map-A1-2024.pdf). The draft's base was our own A1 plan, but its hotel dots had been placed
in longitude/latitude on that UTM base: rotated about 0.37° (the meridian convergence at Granada), so every dot was 10–60 m off.
Here every point is projected to EPSG:25830 like the base, so it sits exactly where OpenStreetMap has it.
Layers:
  base      the drawn plan (base_plan.py, black roads, white rivers) with plan_labels.py names (NO_METRO=1), lightened (FADE)
  stays     data/vec/fac_stay.json (OpenStreetMap via Overpass, snapshot 30 Oct 2026): hotels, hostels & guest houses, apartments
  rooms     a JSON {osm id: rooms} — the room counts the draft showed (circle area ∝ rooms; read back from its circles), not re-checked
  landmarks five drawings from the draft (recoloured to #992B2A), visitor figures 2024 as given in the draft, OSM / Overture positions
  inset     the historic centre enlarged (MAG), drawn from the OSM tiles, symbols at the same size as on the map
Usage: python3 tools/ex22_pages/tourism_map.py <frame.json> <base_labels.png> <rooms.json> <illustrations dir> <out.png>
  env FONT_DIR (IBM Plex Sans), FADE (0..1, default 0.5). Writes <out>.png and <out>_A1.pdf (the page).
  SLIDE=1 (owner, 30 Nov: "make them 16:9"): the same map as a 16:9 slide cut from the whole-page plan: its full width, the band
  SLIDE_OY px below the page's top (default 715, the hotels centred); drawings moved up with it (the Alhambra and the Cartuja kept
  inside the top edge), legend bottom left, the scale bar without "on A1". Writes <out>.png at the plan's pixels (9933 x 5587) and
  <out>_3840.png; no PDF.
The page is A1 landscape at 300 dpi. With the plan built for the whole page (frame 21,025 x 14,850 m, base_plan.py + osm_extra.py +
dem_extend.py; owner, 29 Nov: "every map on A1, no frame, the map over the whole page") the map reaches every edge; with the older
800 mm plan it sits centred with a white strip on each side. The drawings and the inset are placed in page pixels, so they stay
where they were. The two side strips were checked for accommodation in OSM (29 Nov 2026): none that the atlas does not have.
Not part of the site or of the tests."""
import os, sys, json, glob, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import shape, Point
from shapely import transform as st_
from pyproj import Transformer
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _bw
Image.MAX_IMAGE_PIXELS = None

FRM, BASE, ROOMS, ILL, OUT = sys.argv[1:6]
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
FD = os.environ.get('FONT_DIR', '')
X0, Y0, X1, Y1 = json.load(open(FRM))['frame']
T = Transformer.from_crs(4326, 25830, always_xy=True)
hexrgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
RED = hexrgb(_bw._P['red']); INK = (26, 26, 26); GREY = (95, 95, 95); WHITE = (255, 255, 255)
fnt = lambda w, pt: ImageFont.truetype(os.path.join(FD, {'b': 'IBMPlexSans-SemiBold.ttf', 'r': 'IBMPlexSans-Regular.ttf'}[w]) if FD else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', int(round(pt * 300 / 72)))
mm = lambda v: v / 25.4 * 300

# ---- page: A1 landscape at 300 dpi; the plan centred on it (it fills the page when it was built for the whole page)
base = Image.open(BASE).convert('L'); W, H = base.size; RES = (X1 - X0) / W
SLIDE = os.environ.get('SLIDE') == '1'
if SLIDE:   # a 16:9 band of the whole-page plan, at its own pixels
    OY = int(os.environ.get('SLIDE_OY', 715)); H2 = round(W * 9 / 16)
    base = base.crop((0, OY, W, OY + H2)); Y1 -= OY * RES; Y0 = Y1 - H2 * RES; H = H2
FADE = float(os.environ.get('FADE', 0.5))
b = np.asarray(base, np.float32); b = 255 - (255 - b) * FADE
PW, PH = (W, H) if SLIDE else (int(round(mm(841))), int(round(mm(594)))); MX = (PW - W) // 2; MY = (PH - H) // 2
page = Image.new('RGB', (PW, PH), WHITE); page.paste(Image.fromarray(b.astype(np.uint8)).convert('RGB'), (MX, MY))
P = lambda x, y: (MX + (x - X0) / RES, MY + (Y1 - y) / RES)          # EPSG:25830 → page px
LL = lambda lon, lat: P(*T.transform(lon, lat))

# ---- accommodation
CLS = {'hotel': 'hotel', 'motel': 'hotel', 'hostel': 'hostel', 'guest_house': 'hostel', 'apartment': 'apartment'}
rooms = json.load(open(ROOMS))
stays = []
for f in json.load(open(os.path.join(ROOT, 'data', 'vec', 'fac_stay.json')))['features']:
    x, y = T.transform(*f['geometry']['coordinates'])
    if not (X0 < x < X1 and Y0 < y < Y1): continue
    stays.append(dict(x=x, y=y, c=CLS[f['properties']['cls']], r=rooms.get(f['properties']['id']), nm=f['properties'].get('nm')))
RR = lambda n: 9.0 * math.sqrt(n)                                      # circle radius (px at 300 dpi) for n rooms: area ∝ rooms
DOT = {'hotel': 13, 'hostel': 12, 'apartment': 10}


def draw_stays(img, to_px, clip=None):
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for s in sorted([s for s in stays if s['r']], key=lambda s: -s['r']):
        X, Y = to_px(s['x'], s['y']); r = RR(s['r'])
        ld.ellipse([X - r, Y - r, X + r, Y + r], fill=RED + (38,), outline=RED + (150,), width=3)
    for c in ('apartment', 'hostel', 'hotel'):
        for s in stays:
            if s['c'] != c: continue
            X, Y = to_px(s['x'], s['y']); r = DOT[c]
            if c == 'hotel': ld.ellipse([X - r, Y - r, X + r, Y + r], fill=RED + (255,), outline=WHITE + (255,), width=3)
            elif c == 'hostel': ld.ellipse([X - r, Y - r, X + r, Y + r], fill=WHITE + (255,), outline=RED + (255,), width=5)
            else: ld.ellipse([X - r, Y - r, X + r, Y + r], fill=INK + (255,), outline=WHITE + (255,), width=3)
    if clip is not None: lay.putalpha(Image.fromarray(np.minimum(np.asarray(lay)[..., 3], np.asarray(clip)).astype(np.uint8)))
    img.alpha_composite(lay) if img.mode == 'RGBA' else img.paste(lay, (0, 0), lay)


# ---- landmarks: positions from OSM buildings (data/vec/buildings) and, for the abbey, Overture places (data/vec/places.json)
LM = [dict(n=1, name='Alhambra & Generalife', v='2,722,161', ll=(-3.5893, 37.1767), img='alhambra', at=(7573, 669), w=1453),
      dict(n=2, name='Granada Cathedral', v='616,459', ll=(-3.59914, 37.17651), img='cathedral', at=(2931, 2803), w=763),
      dict(n=3, name='Royal Chapel', v='536,591', ll=(-3.59862, 37.17629), img='royal_chapel', at=(2832, 5032), w=763),
      dict(n=4, name='Cartuja Monastery', v='85,647', ll=(-3.59943, 37.19197), img='cartuja', at=(1732, 1174), w=763),
      dict(n=5, name='Sacromonte Abbey', v='51,336', ll=(-3.577252, 37.18285), img='sacromonte', at=(7648, 4097), w=703)]
# drawings where the draft had them (owner, 29 Nov: "no need for the circle, put it back as it was"); 'at' = centre in page pixels
if SLIDE:
    for lm in LM: lm['at'] = (lm['at'][0], {1: 560, 4: 480}.get(lm['n'], lm['at'][1] - OY))


def spaced(d, x, y, s, f, fill, sp=0.12, anchor='l', halo=0):
    w = sum(d.textlength(c, font=f) for c in s) + f.size * sp * (len(s) - 1)
    cx = x - w / 2 if anchor == 'm' else x
    for c in s:
        d.text((cx, y), c, font=f, fill=fill, anchor='ls', stroke_width=halo, stroke_fill=WHITE); cx += d.textlength(c, font=f) + f.size * sp
    return w


def disc(d, x, y, n, r=34):
    d.ellipse([x - r, y - r, x + r, y + r], fill=RED, outline=WHITE, width=5)
    d.text((x, y + 2), str(n), font=fnt('b', 15 * r / 34), fill=WHITE, anchor='mm')


# ---- inset: the historic centre enlarged
IC = T.transform(-3.5950, 37.1762); IR_M = 1150.0; MAG = 2.4
ICX, ICY, IRP = 7962, 2000, IR_M / RES * MAG                            # circle on the page (px)
s2 = MAG / RES
Q = lambda x, y: (ICX + (x - IC[0]) * s2, ICY - (y - IC[1]) * s2)


def inset():
    L = Image.new('RGBA', (PW, PH), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.ellipse([ICX - IRP, ICY - IRP, ICX + IRP, ICY + IRP], fill=(244, 244, 244, 255))
    area = Point(*IC).buffer(IR_M * 1.05)
    tile = lambda f: tuple(int(v) * 1000 for v in os.path.basename(f)[:-5].split('_'))
    near = lambda f: abs(tile(f)[0] + 500 - IC[0]) < 2200 and abs(tile(f)[1] + 500 - IC[1]) < 2200
    to = lambda g: st_(g, lambda c: np.column_stack(T.transform(c[:, 0], c[:, 1])))
    bl = []
    for f in [f for f in glob.glob(os.path.join(ROOT, 'data', 'vec', 'buildings', '*_*.json')) if near(f)]:
        for ft in json.load(open(f))['features']:
            g = to(shape(ft['geometry']))
            if g.intersects(area): bl += [g] if g.geom_type == 'Polygon' else list(getattr(g, 'geoms', []))
    for g in bl: d.polygon([Q(*c) for c in g.exterior.coords], fill=(255, 255, 255, 255), outline=(150, 150, 150, 255))
    W_ = {'primary': 7, 'secondary': 6, 'tertiary': 5, 'trunk': 8, 'motorway': 8}
    for f in [f for f in glob.glob(os.path.join(ROOT, 'data', 'vec', 'streets', '*_*.json')) if near(f)]:
        for ft in json.load(open(f))['features']:
            g = to(shape(ft['geometry']))
            if not g.intersects(area): continue
            w_ = W_.get(ft['properties'].get('hw'), 2)
            for ln in ([g] if g.geom_type == 'LineString' else list(getattr(g, 'geoms', []))):
                d.line([Q(*c) for c in ln.coords], fill=(60, 60, 60, 255) if w_ > 2 else (120, 120, 120, 255), width=w_, joint='curve')
    for ft in json.load(open(os.path.join(ROOT, 'data', 'vec', 'water.json')))['features']:
        nm = ft['properties'].get('nm') or ''
        if not (nm.startswith('Río') or ft['properties'].get('ww') == 'river') or ft['geometry']['type'] not in ('LineString', 'MultiLineString'): continue
        g = to(shape(ft['geometry']))
        if not g.intersects(area): continue
        for ln in ([g] if g.geom_type == 'LineString' else list(g.geoms)):
            pts = [Q(*c) for c in ln.coords]; d.line(pts, fill=(90, 90, 90, 255), width=26, joint='curve'); d.line(pts, fill=WHITE + (255,), width=20, joint='curve')
    m = Image.new('L', (PW, PH), 0); ImageDraw.Draw(m).ellipse([ICX - IRP, ICY - IRP, ICX + IRP, ICY + IRP], fill=255)
    draw_stays(L, Q)
    d = ImageDraw.Draw(L)
    for nm, ll in (('ALBAICÍN', (-3.5920, 37.1822)), ('CENTRO', (-3.6010, 37.1735)), ('REALEJO', (-3.5945, 37.1712)), ('ALHAMBRA', (-3.5872, 37.1748)),
                   ('SACROMONTE', (-3.5800, 37.1838))):
        x, y = Q(*T.transform(*ll)); spaced(d, x, y, nm, fnt('b', 15), (70, 70, 70), 0.2, 'm', halo=8)
    for lm in LM:
        x, y = Q(*T.transform(*lm['ll']))
        if math.hypot(x - ICX, y - ICY) < IRP - 40: disc(d, x, y, lm['n'], 22)
    L.putalpha(Image.fromarray(np.minimum(np.asarray(L)[..., 3], np.asarray(m)).astype(np.uint8)))
    return L


# ---- compose
pg = page.convert('RGBA')
draw_stays(pg, P)
d = ImageDraw.Draw(pg)
if os.environ.get('INSET') == '1':   # the historic centre enlarged — off since the owner's note of 29 Nov
    sx, sy = P(*IC); sr = IR_M / RES
    dx, dy = ICX - sx, ICY - sy; dist = math.hypot(dx, dy); a = math.atan2(dy, dx); bb = math.acos((IRP - sr) / dist)
    for sg in (1, -1):
        t = a + sg * bb
        d.line([(sx - sr * math.cos(t), sy - sr * math.sin(t)), (ICX - IRP * math.cos(t), ICY - IRP * math.sin(t))], fill=INK, width=4)
    pg.alpha_composite(inset())
    d = ImageDraw.Draw(pg)
    d.ellipse([ICX - IRP, ICY - IRP, ICX + IRP, ICY + IRP], outline=INK, width=7)
    d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], outline=INK, width=5)
    d.text((ICX - IRP * 0.70, ICY + IRP + 70), 'THE HISTORIC CENTRE, ENLARGED ×%.1f' % MAG, font=fnt('b', 14), fill=INK, anchor='ls')
    sb = 250 * s2; sbx, sby = ICX + IRP * 0.30, ICY + IRP + 60
    d.rectangle([sbx, sby - 5, sbx + sb, sby + 5], fill=INK); d.text((sbx + sb / 2, sby + 48), '250 m', font=fnt('r', 12), fill=INK, anchor='mm')

# landmarks: drawing, number, name, visitors; a thin red leader to the place
for lm in LM:
    im = Image.open(os.path.join(ILL, lm['img'] + '.png')); h = int(im.height * lm['w'] / im.width); im = im.resize((lm['w'], h), Image.LANCZOS)
    ax, ay = lm['at']
    tx, ty = LL(*lm['ll'])
    # the leader leaves the whole block (drawing + name + figure) on the side facing the place, so it never crosses the text
    yy = ay + h / 2 + 150
    tw = max(d.textlength(lm['name'], font=fnt('b', 22)) + 90, d.textlength(lm['v'], font=fnt('b', 46)))
    bx0, bx1, by0, by1 = ax - lm['w'] / 2, max(ax + lm['w'] / 2, ax - lm['w'] / 2 + tw), ay - h / 2, yy + 290
    hw, hh = lm['w'] / 2 * 0.95, h / 2 * 0.95                            # first try the drawing's own edge
    vx, vy = tx - ax, ty - ay; kx, ky = (hw / abs(vx) if vx else 1e9), (hh / abs(vy) if vy else 1e9)
    lx, ly = ax + vx * min(kx, ky), ay + vy * min(kx, ky)
    if ky < kx and vy > 0:                                                # it would leave downwards, through the text: use the block
        cx_, cy_ = (bx0 + bx1) / 2, (by0 + by1) / 2
        vx, vy = tx - cx_, ty - cy_; k_ = min((bx1 - bx0) / 2 / abs(vx) if vx else 1e9, (by1 - by0) / 2 / abs(vy) if vy else 1e9)
        lx, ly = cx_ + vx * k_ * 1.03, cy_ + vy * k_ * 1.03
    d.line([(lx, ly), (tx, ty)], fill=RED + (255,), width=4)
    pg.alpha_composite(im, (int(ax - lm['w'] / 2), int(ay - h / 2)))
    d = ImageDraw.Draw(pg)
    d.ellipse([lx - 9, ly - 9, lx + 9, ly + 9], fill=RED)
    d.ellipse([tx - 16, ty - 16, tx + 16, ty + 16], fill=WHITE, outline=RED, width=7); d.ellipse([tx - 6, ty - 6, tx + 6, ty + 6], fill=RED)
    disc(d, ax - lm['w'] / 2 + 34, yy - 30, lm['n'])
    d.text((ax - lm['w'] / 2 + 90, yy), lm['name'], font=fnt('b', 22), fill=INK, anchor='ls', stroke_width=8, stroke_fill=WHITE)
    d.text((ax - lm['w'] / 2, yy + 190), lm['v'], font=fnt('b', 46), fill=RED, anchor='ls', stroke_width=10, stroke_fill=WHITE)
    d.text((ax - lm['w'] / 2, yy + 260), 'visitors in 2024', font=fnt('r', 15), fill=GREY, anchor='ls', stroke_width=6, stroke_fill=WHITE)

# legend, bottom left: one block, sized to its content, a red rule on its left edge (owner, 29 Nov: "can this be improved?")
LW, PAD = 1700, 95
LG = Image.new('RGBA', (LW, 3200), WHITE + (255,)); g = ImageDraw.Draw(LG)
n_r = sum(1 for s in stays if s['r'])


def head(y, t):
    spaced(g, PAD, y, t, fnt('b', 11.5), GREY, 0.16); return y + 100


def wrap(y, t, f, fill, width, lh):
    line = ''
    for w_ in t.split():
        if g.textlength((line + ' ' + w_).strip(), font=f) > width and line: g.text((PAD, y), line, font=f, fill=fill, anchor='ls'); y += lh; line = w_
        else: line = (line + ' ' + w_).strip()
    if line: g.text((PAD, y), line, font=f, fill=fill, anchor='ls'); y += lh
    return y


y = PAD + 75
g.text((PAD, y), 'Tourist accommodation', font=fnt('b', 26), fill=INK, anchor='ls'); y += 78
g.text((PAD, y), 'OpenStreetMap · %d places in this frame' % len(stays), font=fnt('r', 14), fill=GREY, anchor='ls'); y += 120
y = head(y, 'TYPE')
for c, lab in (('hotel', 'Hotel'), ('hostel', 'Hostel or guest house'), ('apartment', 'Tourist apartments')):
    r = 24; cx_, cy_ = PAD + 30, y - 20
    if c == 'hotel': g.ellipse([cx_ - r, cy_ - r, cx_ + r, cy_ + r], fill=RED, outline=WHITE, width=4)
    elif c == 'hostel': g.ellipse([cx_ - r, cy_ - r, cx_ + r, cy_ + r], fill=WHITE, outline=RED, width=8)
    else: g.ellipse([cx_ - r, cy_ - r, cx_ + r, cy_ + r], fill=INK, outline=WHITE, width=4)
    g.text((PAD + 100, y), lab, font=fnt('r', 17), fill=INK, anchor='ls')
    g.text((LW - PAD, y), str(sum(1 for s in stays if s['c'] == c)), font=fnt('b', 17), fill=INK, anchor='rs'); y += 92
y += 60
y = head(y, 'ROOMS · CIRCLE AREA')
cx_, base_y = PAD + RR(300) + 10, y + 2 * RR(300)
for n in (300, 100, 30):
    r = RR(n); lay = Image.new('RGBA', LG.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).ellipse([cx_ - r, base_y - 2 * r, cx_ + r, base_y], fill=RED + (38,), outline=RED + (170,), width=4)
    LG.alpha_composite(lay); g = ImageDraw.Draw(LG)
    g.line([(cx_, base_y - 2 * r), (cx_ + RR(300) + 120, base_y - 2 * r)], fill=(140, 140, 140), width=2)
    g.text((cx_ + RR(300) + 140, base_y - 2 * r + 17), '%d rooms' % n, font=fnt('r', 15), fill=INK, anchor='ls')
y = base_y + 130
y = head(y, 'LANDMARKS')
cx_, cy_ = PAD + 30, y - 20
g.ellipse([cx_ - 18, cy_ - 18, cx_ + 18, cy_ + 18], fill=WHITE, outline=RED, width=8); g.ellipse([cx_ - 7, cy_ - 7, cx_ + 7, cy_ + 7], fill=RED)
g.text((PAD + 100, y), 'Landmark, numbered as on its drawing', font=fnt('r', 17), fill=INK, anchor='ls'); y += 82
y += 10; g.text((PAD, y), '000,000', font=fnt('b', 21), fill=RED, anchor='ls')
g.text((PAD + g.textlength('000,000', font=fnt('b', 21)) + 30, y), 'visitors in 2024', font=fnt('r', 17), fill=INK, anchor='ls'); y += 100
g.line([(PAD, y), (LW - PAD, y)], fill=(200, 200, 200), width=3); y += 75
f = fnt('r', 12)
y = wrap(y, 'Rooms are drawn for %d of the %d places, where OpenStreetMap gives a room count; the others are dots only (count not mapped).' % (n_r, len(stays)), f, GREY, LW - 2 * PAD, 52)
y += 18
y = wrap(y, 'Visitors 2024: Cathedral and Royal Chapel from the Archdiocese of Granada report 2023–24; Alhambra, Cartuja and Sacromonte as given in the draft, to be confirmed.', f, GREY, LW - 2 * PAD, 52)
LH = int(y + PAD - 30)
LG = LG.crop((0, 0, LW, LH)); g = ImageDraw.Draw(LG)
g.rectangle([0, 0, 15, LH], fill=RED)                                     # the studio red, as a rule on the block's edge
lx0, ly0 = MX + 70, MY + H - 70 - LH
pg.alpha_composite(LG, (lx0, ly0)); d = ImageDraw.Draw(pg)
d.rectangle([lx0, ly0, lx0 + LW, ly0 + LH], outline=(205, 205, 205), width=2)

# scale bar and north arrow, bottom right — none on the 16:9 slide (owner, 30 Nov: "remove the scale bar and the north arrow too")
NOSC = SLIDE or os.environ.get('NO_SCALE') == '1'
sbw = 2000 / RES; bx, by = MX + W - 140 - sbw, MY + H - 150
if not NOSC: d.rectangle([bx - 40, by - 120, bx + sbw + 60, by + 110], fill=WHITE)
for i in (range(0) if NOSC else range(4)):
    d.rectangle([bx + i * sbw / 4, by - 8, bx + (i + 1) * sbw / 4, by + 8], fill=INK if i % 2 == 0 else WHITE, outline=INK, width=3)
for i, t in (() if NOSC else ((0, '0'), (2, '1'), (4, '2 km'))): d.text((bx + i * sbw / 4, by + 70), t, font=fnt('r', 13), fill=INK, anchor='mm')
if not NOSC: d.text((bx, by - 50), '1:25,000 on A1', font=fnt('r', 13), fill=INK, anchor='ls')
nx, ny = bx - 160, by - 20
if not NOSC: d.polygon([(nx, ny - 90), (nx + 34, ny + 10), (nx, ny - 14), (nx - 34, ny + 10)], fill=INK); d.text((nx, ny - 120), 'N', font=fnt('b', 15), fill=INK, anchor='mm')

out = pg.convert('RGB')
out.save(OUT, optimize=True)
if SLIDE:
    out.resize((3840, 2160), Image.LANCZOS).save(os.path.splitext(OUT)[0] + '_3840.png', optimize=True)
    print('written', OUT, out.size, 'and the 3840 x 2160 slide | stays', len(stays), 'with rooms', n_r); sys.exit()
from a1pdf import save_a1
save_a1(out, os.path.splitext(OUT)[0] + '_A1.pdf', title='Tourist accommodation and landmarks, Granada, 1:25,000')
print('written', OUT, out.size, '| stays', len(stays), 'with rooms', n_r)
