"""Exercise 2.2 · the triangle programme sheets: everything drawn on the finished picture (triangle_view.py calls finish()).
3D sheet: names on the ground, soft arrows of movement with words along them, round callouts on leaders (the drawings come from
triangle_pictos.py), the title bottom-left, a small key. Plan sheet: title band, zone labels with their areas, entrances, the
programme table (areas, uses, floors, floor area, dwellings as an ESTIMATE), key, scale bar and north arrow.
The layout's "story" (written by triangle_programme.py) says what the arrows, callouts and labels are; nothing here invents numbers:
they are measured from the layout's geometry by triangle_view.stats().
Not part of the site or of the tests."""
import os, math, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, substring
from axo import fnt, mix, polys, lines
import triangle_style as ts
from triangle_style import REF as R, WHITE

INK, TXT, G5, G4 = R['line'], (62, 62, 62), (140, 140, 138), (176, 176, 174)
COL = lambda k: (R.get(k, WHITE if k == 'white' else R['terra']) if isinstance(k, str) else (tuple(k) if k is not None else R['orange']))
def n0(v): return '{:,}'.format(int(round(v)))
def n100(v): return '{:,}'.format(int(round(v / 100.0)) * 100)


def halo_text(d, xy, text, font, fill, anchor='mm', halo=WHITE, hw=5):
    d.text(xy, text, font=font, fill=tuple(fill) + (255,), anchor=anchor, stroke_width=hw, stroke_fill=tuple(halo) + (255,))


def caps(d, xy, text, size, fill, weight='r', spacing=0.12, anchor='l'):
    """letter-spaced capitals (the reference's title hand)"""
    f = fnt(weight, size); x, y = xy; ws = [d.textlength(ch, font=f) + spacing * size for ch in text]; tot = sum(ws) - spacing * size
    if anchor == 'm': x -= tot / 2
    elif anchor == 'r': x -= tot
    for ch, w in zip(text, ws): d.text((x, y), ch, font=f, fill=tuple(fill) + (255,), anchor='ls'); x += w
    return tot


def chip(d, x, y, s, col, kind='box', line=None):
    if kind == 'box': d.rectangle([x, y - s, x + s * 1.5, y], fill=tuple(col) + (255,), outline=(tuple(line) + (255,)) if line else None, width=2)
    elif kind == 'line': d.line([(x, y - s / 2), (x + s * 1.5, y - s / 2)], fill=tuple(col) + (255,), width=max(4, int(s * 0.3)))
    elif kind == 'tree': d.ellipse([x + s * 0.25, y - s, x + s * 1.25, y], fill=tuple(col) + (255,), outline=(139, 158, 131, 255), width=2)
    elif kind == 'rim':
        d.rectangle([x, y - s, x + s * 1.5, y], fill=R['orange'] + (255,), outline=INK + (255,), width=2); d.rectangle([x + s * 0.28, y - s * 0.78, x + s * 1.22, y - s * 0.22], fill=WHITE + (255,), outline=INK + (255,), width=2)
        d.rectangle([x + s * 0.42, y - s * 0.64, x + s * 1.08, y - s * 0.36], fill=R['roof'] + (255,))
    elif kind == 'roof':
        d.rectangle([x, y - s, x + s * 1.5, y], fill=WHITE + (255,), outline=INK + (255,), width=2); d.rectangle([x + s * 0.16, y - s * 0.84, x + s * 1.34, y - s * 0.16], fill=tuple(col) + (255,))


def north(d, x, y, s=1.0, col=INK):
    d.polygon([(x, y - 110 * s), (x - 32 * s, y), (x, y - 26 * s), (x + 32 * s, y)], fill=tuple(col) + (255,)); d.text((x, y - 128 * s), 'N', font=fnt('b', 40 * s), fill=tuple(col) + (255,), anchor='ms')


def scale_bar(d, x, y, px_per_m, step=50, n=4, size=28):
    seg = step * px_per_m
    for i in range(n): d.rectangle([x + i * seg, y - 16, x + (i + 1) * seg, y], fill=(INK if i % 2 == 0 else WHITE) + (255,), outline=INK + (255,), width=2)
    for i in range(n + 1): d.text((x + i * seg, y + 40), ('%d' % (i * step)) + (' m' if i == n else ''), font=fnt('r', size), fill=INK + (255,), anchor='ms')


def finish(MODE, ax, img, D, L, ZONE, STATS, G, OUT):
    story = L.get('story', {}); W, H = img.size
    (finish_plan if MODE == 'plan' else finish_3d)(ax, img, D, L, ZONE, STATS, G, story)
    out = Image.new('RGB', img.size, WHITE); out.paste(img, (0, 0), img); out.save(OUT, optimize=True, dpi=(300, 300))
    print('written', OUT, out.size)


# ------------------------------------------------------------------------------------------------------------------ 3D
def _cross(a, b, c, d_):
    """do the segments a–b and c–d cross"""
    def o(p, q, r): return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return (o(a, b, c) * o(a, b, d_) < 0) and (o(c, d_, a) * o(c, d_, b) < 0)


def place_bubbles(bubs, avoid, W, H, r, margin=70, gap=46, region=None):
    """round callouts round the scene: each on a free spot off the plan (not on the coloured zones, not on another callout, inside
    the page), as close to its anchor as it can be, leaders not crossing. Bubbles that carry 'at' keep it."""
    from scipy.optimize import linear_sum_assignment
    step = 40; cand = []
    reg = box(*region) if region else box(margin + r, margin + r, W - margin - r, H - margin - r)
    av = unary_union(avoid)
    for x in range(int(margin + r), int(W - margin - r) + 1, step):
        for y in range(int(margin + r), int(H - margin - r) + 1, step):
            p = Point(x, y)
            if reg.contains(p) and p.distance(av) >= r: cand.append((x, y))
    if not cand: print('no room for the callouts'); return
    todo = [b for b in bubs if 'at' not in b]; fixed = [b for b in bubs if 'at' in b]
    import numpy as _np
    C = _np.array(cand, float)
    # first a global assignment by distance (no two on one spot), then repair overlaps greedily
    cost = _np.array([[math.dist(b['_anc'], c) if b['_anc'] else 0.0 for c in cand] for b in todo])
    ri, ci = linear_sum_assignment(cost)
    order = sorted(range(len(todo)), key=lambda i: cost[i, ci[list(ri).index(i)]])
    placed = [(tuple(b['at']), b['_anc']) for b in fixed]
    for i in order:
        b = todo[i]; best = None
        for j in _np.argsort(cost[i]):
            c = cand[j]
            if any(math.dist(c, p) < 2 * r + gap for p, _ in placed): continue
            if b['_anc'] and any(a2 and _cross(c, b['_anc'], p, a2) for p, a2 in placed): continue
            if b['_anc'] and any(LineString([c, b['_anc']]).distance(Point(p)) < r + 8 for p, _ in placed): continue
            best = c; break
        if best is None: best = cand[int(_np.argmin(cost[i]))]; print('callout squeezed:', b['caption'][:40])
        b['at'] = best; placed.append((best, b['_anc']))


def finish_3d(ax, img, D, L, ZONE, STATS, G, story):
    W, H = img.size; d = ImageDraw.Draw(img, 'RGBA'); ax.img = img; ax.df = d
    Pf = lambda p, z=0.0: ax.Pf(p[0], p[1], z)
    # names on the ground (quiet, grey)
    for lb in story.get('ground_labels', []):
        a, b = lb['line']; ax.ground_text(lb['text'], a, b, lb.get('size', 30), tuple(lb.get('col', G5)), WHITE, 0.0, lb.get('weight', 'r'), lb.get('spacing', 0.14), lb.get('dy', 0.0))
    d = ImageDraw.Draw(img, 'RGBA')
    # movement: soft arrows along the ground
    for a in story.get('arrows', []):
        pts = [Pf(p, a.get('z', 0.0)) for p in a['line']]
        ts.soft_arrow(img, pts, a.get('w', 58), COL(a.get('col', 'teal')), a.get('alpha', 165), a.get('text'), COL(a['text_col']) if a.get('text_col') else None, a.get('size'), a.get('head', 1.9), a.get('taper', 0.0), a.get('smooth', 3), a.get('text_offset', 0.5))
    # bands (a soft wide stroke with words: a front of shops, a promenade)
    for b in story.get('bands', []):
        pts = [Pf(p, b.get('z', 0.0)) for p in b['line']]; pts = ts.chaikin(pts, 3)
        lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        for k in range(b.get('n', 3)):
            off = (k - (b.get('n', 3) - 1) / 2) * b.get('gap', 18)
            try: ln = LineString(pts).parallel_offset(abs(off), 'left' if off >= 0 else 'right') if abs(off) > 0.1 else LineString(pts)
            except Exception: ln = LineString(pts)
            for l in lines(ln): ld.line(list(l.coords), fill=COL(b.get('col', 'red')) + (b.get('alpha', 150),), width=b.get('w', 8), joint='curve')
        img.alpha_composite(lay)
        if b.get('text'): ts.text_on_path(img, pts, b['text'], b.get('size', 34), COL(b.get('text_col', b.get('col', 'red'))), 'b', 0.10, b.get('text_offset', 0.5))
    d = ImageDraw.Draw(img, 'RGBA')
    # plain labels with a thin leader (owner, 5 Dec: "without the symbols and the circles")
    for lb in story.get('labels', []):
        x0, y0 = Pf(lb['anchor'], lb.get('z', 0.0)); up = lb.get('lift', 400) > 0; ty = y0 - lb.get('lift', 400); x = x0 + lb.get('dx', 0)
        d.line([(x0, y0), (x, ty + (14 if up else -14))], fill=(70, 70, 70, 255), width=3)
        d.ellipse([x0 - 6, y0 - 6, x0 + 6, y0 + 6], fill=(70, 70, 70, 255))
        if up:
            d.text((x, ty - 40), lb['title'], font=fnt('b', 36), fill=(40, 40, 40, 255), anchor='ms', stroke_width=7, stroke_fill=(255, 255, 255, 235))
            if lb.get('sub'): d.text((x, ty - 4), lb['sub'], font=fnt('r', 28), fill=(110, 110, 108, 255), anchor='ms', stroke_width=6, stroke_fill=(255, 255, 255, 235))
        else:
            d.text((x, ty + 14), lb['title'], font=fnt('b', 36), fill=(40, 40, 40, 255), anchor='mt', stroke_width=7, stroke_fill=(255, 255, 255, 235))
            if lb.get('sub'): d.text((x, ty + 58), lb['sub'], font=fnt('r', 28), fill=(110, 110, 108, 255), anchor='mt', stroke_width=6, stroke_fill=(255, 255, 255, 235))
    # callouts
    try:
        import triangle_pictos as tp
    except Exception as e:
        tp = None; print('no pictograms:', e)
    r = story.get('bubble_r', 262)
    bubs = story.get('bubbles', [])
    for b in bubs: b['_anc'] = Pf(b['anchor'], b.get('z', 0.0)) if b.get('anchor') else None
    if any('at' not in b for b in bubs):
        core = unary_union([Polygon([Pf(p) for p in q.exterior.coords]) for k in ('park', 'strip', 'res', 'school') for q in polys(ZONE[k].simplify(2))])
        avoid = [core.buffer(story.get('core_pad', 24))] + [box(*bx) for bx in story.get('avoid_px', [])]
        place_bubbles(bubs, avoid, W, H, r, story.get('bubble_margin', 70), story.get('bubble_gap', 46), story.get('bubble_region'))
    for b in bubs:
        pic = None
        if tp and b.get('picto'):
            try: pic = tp.picto(b['picto'], 400, 230)
            except Exception as e: print('picto failed', b['picto'], e)
        ts.bubble(img, tuple(b['at']), b.get('r', r), pic, b['caption'], COL(b.get('col', 'terra')), b['_anc'], b.get('size', 31), b.get('title'))
    json.dump([dict(caption=b['caption'], at=[round(v) for v in b['at']], anchor_px=[round(v) for v in b['_anc']] if b['_anc'] else None) for b in bubs], open('/tmp/_bubbles.json', 'w'))
    d = ImageDraw.Draw(img, 'RGBA')
    # the title, bottom-left, in spaced capitals (the reference's hand)
    tl = story.get('title', ['THE OPEN TRIANGLE', 'A RIVER PARK, SHOPS, HOMES AND A SCHOOL']); x, y = 150, H - 150 - (len(tl) - 1) * 62
    for i, t in enumerate(tl): caps(d, (x, y + i * 62), t, 46, (70, 70, 70), 'r', 0.10)
    sub = story.get('subtitle')
    if sub: d.text((x, H - 96), sub, font=fnt('r', 25), fill=G5 + (255,), anchor='ls')
    # the key: the four zones with their measured areas
    ky = H - 96; items = story.get('key') or []
    if items:
        f = fnt('r', 27); widths = [44 * 1.5 + 14 + d.textlength(t, font=f) + 46 for _, _, t in items]; kx = W - 150 - sum(widths) + 46
        for (kind, col, t), w_ in zip(items, widths):
            chip(d, kx, ky + 2, 30, COL(col), kind, INK if kind in ('box',) and col in ('white',) else None); d.text((kx + 44 * 1.5 - 8, ky), t, font=f, fill=TXT + (255,), anchor='ls'); kx += w_
    note = story.get('note')
    if note: d.text((W - 150, H - 150), note, font=fnt('r', 23), fill=G5 + (255,), anchor='rs')
    nx, ny = story.get('north_at', (W - 190, 330))
    # north on the ground: an arrow turned with the view
    a0 = ax.Pf(ax.cx, ax.cy, 0); a1 = ax.Pf(ax.cx, ax.cy + 100, 0); ang = math.atan2(a1[1] - a0[1], a1[0] - a0[0]); ux, uy = math.cos(ang), math.sin(ang); vx, vy = -uy, ux
    d.polygon([(nx + ux * 62, ny + uy * 62), (nx - ux * 22 + vx * 22, ny - uy * 22 + vy * 22), (nx - ux * 6, ny - uy * 6), (nx - ux * 22 - vx * 22, ny - uy * 22 - vy * 22)], fill=(110, 110, 108, 255))
    d.text((nx + ux * 92, ny + uy * 92), 'N', font=fnt('b', 32), fill=(110, 110, 108, 255), anchor='mm')


# ------------------------------------------------------------------------------------------------------------------ plan
def finish_plan(ax, img, D, L, ZONE, STATS, G, story):
    W, H = img.size; d = ImageDraw.Draw(img, 'RGBA'); ax.img = img; ax.df = d; HB = 300
    Pf = lambda p: ax.Pf(p[0], p[1], 0.0)
    # entrances: a small arrow into the quarter at each point where the plan meets the streets around it
    ST = G['ST']; net = unary_union([s['g'] for s in ST]) if ST else None
    ECOL = {'car': INK, 'ped': R['water_d'], 'bridge': R['water_d'], 'bike': R['water_d']}
    for e in ([] if story.get('no_symbols') else L.get('entrances', [])):
        p = Point(e['at']); x, y = Pf(e['at']); col = ECOL.get(e.get('kind'), INK)
        ang = None
        if net is not None:
            s = min(ST, key=lambda s: s['g'].distance(p))['g']; t = s.project(p); q = s.interpolate(min(s.length, t + 14) if t < s.length / 2 else max(0, t - 14))
            a, b = Pf((p.x, p.y)), Pf((q.x, q.y))
            if math.dist(a, b) > 3: ang = math.atan2(b[1] - a[1], b[0] - a[0])
        if e.get('kind') == 'car': d.ellipse([x - 19, y - 19, x + 19, y + 19], fill=WHITE + (255,), outline=col + (255,), width=5)
        if ang is not None:
            ux, uy = math.cos(ang), math.sin(ang); vx, vy = -uy, ux; k = 15 if e.get('kind') == 'car' else 13
            d.polygon([(x + ux * k, y + uy * k), (x - ux * k * 0.7 + vx * k * 0.8, y - uy * k * 0.7 + vy * k * 0.8), (x - ux * k * 0.7 - vx * k * 0.8, y - uy * k * 0.7 - vy * k * 0.8)], fill=col + (255,))
        else: d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=col + (255,))
    # names on the ground
    for lb in story.get('ground_labels', []):
        if lb.get('plan') is False: continue
        a, b = lb['line']; ax.ground_text(lb['text'], a, b, lb.get('plan_size', lb.get('size', 30)), tuple(lb.get('col', G5)), WHITE, 0.0, lb.get('weight', 'r'), lb.get('spacing', 0.14), lb.get('dy', 0.0))
    d = ImageDraw.Draw(img, 'RGBA')
    # zone labels: the name in capitals, the measured area under it
    for z in story.get('zone_labels', []):
        x, y = Pf(z['at']); f1, f2 = fnt('b', z.get('size', 40)), fnt('r', z.get('size', 40) * 0.8); col = COL(z.get('col', INK))
        rows = z['lines']; y0 = y - (len(rows) - 1) * z.get('size', 40) * 0.62
        for i, t in enumerate(rows):
            halo_text(d, (x, y0 + i * z.get('size', 40) * 1.24), t, f1 if i == 0 else f2, col if i == 0 else TXT, 'mm', WHITE, 7)
    for n_ in story.get('plan_notes', []):                       # small notes with a leader
        x, y = Pf(n_['at']); tx, ty = x + n_.get('dx', 0), y + n_.get('dy', -90); f = fnt('r', n_.get('size', 28))
        d.line([(x, y), (tx, ty)], fill=G5 + (255,), width=2); d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=TXT + (255,))
        rows = n_['text'].split('\n'); a = n_.get('anchor', 'm')
        for i, t in enumerate(rows): halo_text(d, (tx, ty - (len(rows) - 1 - i) * n_.get('size', 28) * 1.2 - 10 if n_.get('dy', -90) < 0 else ty + 22 + i * n_.get('size', 28) * 1.2), t, f, TXT, {'m': 'ms', 'l': 'ls', 'r': 'rs'}[a], WHITE, 6)
    # the title band
    d.rectangle([0, 0, W, HB], fill=WHITE + (255,))
    tl = story.get('plan_title', 'PROGRAMME'); d.text((70, 130), tl, font=fnt('b', 110), fill=INK + (255,), anchor='ls')
    y = 200
    for t in story.get('plan_bullets', []):
        d.ellipse([82, y - 21, 94, y - 9], fill=R['red'] + (255,)); d.text((116, y), t, font=fnt('r', 34), fill=INK + (255,), anchor='ls'); y += 48
    # key, in the band on the right
    items = story.get('plan_key') or []; f = fnt('r', 27); cols = story.get('plan_key_cols', 3); cw = story.get('plan_key_w', 520); kx0 = W - 60 - cols * cw; ky0 = 74
    for i, (kind, col, t) in enumerate(items):
        kx = kx0 + (i % cols) * cw; ky = ky0 + (i // cols) * 46
        chip(d, kx, ky + 2, 28, COL(col), kind); d.text((kx + 58, ky), t, font=f, fill=TXT + (255,), anchor='ls')
    # the programme table
    tb = story.get('table')
    if tb:
        x0, y0 = tb['at']; colw = tb['colw']; rows = tb['rows']; rh = tb.get('rh', 50); fs = tb.get('size', 27); wtot = sum(colw) + 44; htot = (len(rows)) * rh + 44 + (len(tb.get('foot', [])) * (fs * 1.25) + 16 if tb.get('foot') else 0)
        sh = Image.new('L', img.size, 0); ImageDraw.Draw(sh).rounded_rectangle([x0 + 4, y0 + 8, x0 + wtot + 4, y0 + htot + 8], 16, fill=80); sh = sh.filter(ImageFilter.GaussianBlur(12)); img.paste((120, 120, 118), (0, 0), sh); d = ImageDraw.Draw(img, 'RGBA')
        d.rounded_rectangle([x0, y0, x0 + wtot, y0 + htot], 16, fill=WHITE + (246,), outline=G4 + (255,), width=2)
        y = y0 + 22
        for ri, row in enumerate(rows):
            x = x0 + 22; head = ri == 0
            if not head and row[0][0] if isinstance(row[0], (list, tuple)) else False: pass
            for ci, cell in enumerate(row):
                col_chip = None
                if isinstance(cell, (list, tuple)): col_chip, cell = cell
                ff = fnt('b' if (head or ci == 0) else 'r', fs if not head else fs * 0.86); tx = x + 6
                if col_chip: d.rectangle([x + 2, y + rh * 0.5 - 13, x + 34, y + rh * 0.5 + 13], fill=COL(col_chip) + (255,)); tx = x + 46
                if ci == 0 or tb.get('left', ()) and ci in tb['left']: d.text((tx, y + rh * 0.5), cell, font=ff, fill=(G5 if head else TXT) + (255,), anchor='lm')
                else: d.text((x + colw[ci] - 8, y + rh * 0.5), cell, font=ff, fill=(G5 if head else TXT) + (255,), anchor='rm')
                x += colw[ci]
            y += rh
            if ri < len(rows) - 1: d.line([(x0 + 22, y), (x0 + wtot - 22, y)], fill=((G4 if head else (226, 226, 224)) + (255,)), width=2 if head else 1)
        yy = y + 14
        for t in tb.get('foot', []): d.text((x0 + 26, yy + fs * 0.5), t, font=fnt('r', fs * 0.82), fill=G5 + (255,), anchor='lm'); yy += fs * 1.25
    # scale bar and north arrow (as on the "today" plan), credit line
    d = ImageDraw.Draw(img, 'RGBA')
    d.rounded_rectangle([W - 880, H - 210, W - 40, H - 40], 12, fill=WHITE + (235,))
    scale_bar(d, W - 820, H - 120, ax.s); north(d, W - 130, H - 140)
    cr = story.get('credit', 'Proposal (studio, exercise 2.2) · existing buildings: Catastro / OpenStreetMap contributors (ODbL)')
    f = fnt('r', 20); tw = d.textlength(cr, font=f); d.rounded_rectangle([56, H - 52, 84 + tw, H - 12], 8, fill=WHITE + (225,)); d.text((70, H - 24), cr, font=f, fill=G5 + (255,), anchor='ls')
