"""Exercise 2.2 · the west corner, where the metro meets the base (owner, 1 Dec 2026: "plan here; deal with the train line and the
stations, how people reach them and what could be there; much more detail for schools and homes, so one sees the difference between a
home, a school and a public place; also an option that builds on top of the existing buildings, with heights; one drawing with several
phases and one with details" — in the manner of planning offices' diagrams, as the references).
  detail   one bird's-eye 3D plan of the corner (looking NNE): the Los Chopos stop and its square, the metro walk through Parque
           Periurbano, the school, row houses on the serviced empty plots of Los Llanos, floors added on low homes, and — only if the base
           opens its corner — blocks, a square with a market roof and a park along the old fence. Homes, school and public places are
           drawn differently (use colours and façades); tags give floors, areas and phases.
  phases   eight numbered diagrams: the metro arrives (the whole marked area, 500 m around the stops) · reach it · places at the
           stop · fill the gaps · grow upward · a school by the park · open the corner of the base · and a section that sets a home, a
           school and a public place side by side with their heights.
Data and design: west_design.py (Catastro, OSM, PNOA, Junta de Andalucía; proposals schematic, ours).
Usage: python3 tools/ex22_pages/west_plan.py <detail|phases> data/ex22/frame_NW.json <out.png>   env FONT_DIR, PALETTE=red (no blue, no sand)
  (the frame: FRAME=440950,4109300,442450,4110900 … OUT=data/ex22/frame_NW.json tools/build_ex22_frame.py, see HANDOFF §42.6)
Not part of the site or of the tests."""
import os, sys, json, math, random
import numpy as np
from PIL import Image, ImageDraw
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, substring
from shapely import affinity
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import west_design as wd, axo
from axo import (Axo, fnt, mix, polys, lines, PAPER, RED, RDK, ROSE, RTINT, BLUSH, INK, DARK, WHITE, G1, G2, G3, G4, G5, G6,
                 BLUE_K, BLUE_D, BLUE_M, BLUE_P, WATER, SAND, KHAKI, OLIVE_M, LAWN, LAWN_D)

MODE, FRAME, OUT = sys.argv[1:4]
D = wd.load(FRAME); G = wd.design(D); N = G['N']
REDPAL = os.environ.get('PALETTE') == 'red'
PUB = BLUSH if REDPAL else SAND                       # the ground of public places
PUB_L = mix(PUB, WHITE, 0.45)
rng = random.Random(11)
W, H = 3840, 2160
chop, term, corner, base = D['chop'], D['term'], D['corner'], D['base']
Q = G['quarter']
lots_u = unary_union([p.buffer(0.6, join_style=2) for p in G['lots']]).buffer(-0.6, join_style=2)
near_lots = unary_union([p for p in G['lots'] if p.distance(corner) < 400 and p.centroid.x < 441840])
FIT = unary_union([G['station_sq'], G['school_plot'], Q, near_lots, G['gate']])
FOCUS = unary_union([G['station_sq'].buffer(45), G['school_site'].buffer(20), G['walk'].buffer(45), Q.buffer(22), lots_u.buffer(14), Point(441470, 4110368).buffer(60)]).buffer(18).buffer(-8)
infocus = lambda g: FOCUS.contains(g if g.geom_type == 'Point' else g.representative_point())
TREE_TONE = 'red' if REDPAL else 'green'

# ---------------------------------------------------------------- "a little of everything" (owner, 2 Dec 2026: public things — a sports
# centre, a complex, a market, a street of shops — and taller new buildings, up to 15 floors). On by default; MIX=0 gives the earlier plan.
MIX = os.environ.get('MIX', '1') != '0'
if MIX:
    O_ = np.array([441481.0, 4110337.0]); e_ = np.array([0.968, 0.252]); s_ = np.array([0.252, -0.968])
    W2 = lambda te, ts: tuple(O_ + e_ * te + s_ * ts)
    rect = lambda te0, te1, ts0, ts1: Polygon([W2(te0, ts0), W2(te1, ts0), W2(te1, ts1), W2(te0, ts1)])
    tsof = lambda g: float(np.dot(np.array(g.centroid.coords[0]) - O_, s_)); teof = lambda g: float(np.dot(np.array(g.centroid.coords[0]) - O_, e_))
    ax_ = G['axes_te']; shop_axis = LineString([W2(ax_[min(1, len(ax_) - 1)], -12), W2(ax_[min(1, len(ax_) - 1)], 262)])
    # the public pieces, each on one block between the new streets
    blocks_free = Q.difference(unary_union([l.buffer(6.5, cap_style=2) for l in G['new_streets']])).difference(G['corner_park'].buffer(4)).difference(G['corner_square'].buffer(6)).difference(G['corner_front'])
    def block_at(te, ts):
        pt = Point(W2(te, ts)); c = [q for q in polys(blocks_free) if q.distance(pt) < 1]
        return max(c, key=lambda q: q.area).buffer(-3, join_style=2) if c else None
    sport_b, cplx_b = block_at(ax_[-1] + 40, 140), block_at((ax_[0] + ax_[1]) / 2 if len(ax_) > 1 else 120, 140)
    PUBX = []
    if sport_b is not None and not sport_b.is_empty:
        sb_ = sport_b.minimum_rotated_rectangle.intersection(sport_b)
        half = sb_.intersection(rect(-60, 400, 98, 150))
        hall = half.buffer(-4, join_style=2)
        pitch_g = sb_.difference(half.buffer(4)); pitch_g = max(polys(pitch_g), key=lambda q: q.area) if not pitch_g.is_empty else pitch_g
        PUBX.append(dict(g=hall, h=12.0, name='sports'))
        G['pitch_x'] = pitch_g
    if cplx_b is not None and not cplx_b.is_empty:
        ring_ = cplx_b.difference(cplx_b.buffer(-16, join_style=2))
        PUBX.append(dict(g=ring_, h=16.0, name='complex'))
        G['complex_court'] = cplx_b.buffer(-16, join_style=2)
    G['public_x'] = PUBX
    taken = unary_union([p_['g'].buffer(8) for p_ in PUBX] + ([G['pitch_x'].buffer(4)] if G.get('pitch_x') is not None else []))
    cb = [b for b in G['corner_blocks'] if not b['g'].intersects(taken)]
    # heights: 6 floors, 8 on the Carretera de Gabia, towers of 12 and 15 floors where the new streets cross
    crossings_ = [W2(te, ts) for te in ax_ for ts in (0.0, 98.0, 190.0)]
    tower_ids = set()
    for k_, cp in enumerate(crossings_):
        near_ = sorted(range(len(cb)), key=lambda i: cb[i]['g'].distance(Point(cp)))
        for i in near_[:1]:
            if cb[i]['g'].distance(Point(cp)) < 30: tower_ids.add(i)
    for i, b in enumerate(cb):
        on_road = tsof(b['g']) < 40
        b['fl'] = 8 if on_road else 6
        if i in tower_ids: b['fl'] = 15 if (i % 2 == 0) else 12
        b['shop'] = bool(b['shop'] or b['g'].distance(shop_axis) < 12 or on_road)
    G['corner_blocks'] = cb; G['shop_axis'] = shop_axis.intersection(Q)
    for b in G['infill']: b['fl'] = b['fl'] + 2                                       # 4–5 floors on the empty plots of Los Llanos
    N['corner_gfa'] = round(sum(b['g'].area * b['fl'] for b in cb), -2)
    N['corner_homes'] = round((N['corner_gfa'] - sum(b['g'].area for b in cb if b['shop'])) / 100 / 10) * 10
    N['infill_homes'] = round(sum(b['g'].area * b['fl'] for b in G['infill']) / 110 / 10) * 10
    N['max_fl'] = max(b['fl'] for b in cb)
if os.environ.get('DUMP_SOLIDS'):                    # the new volumes (EPSG:25830, metres) for the laser-engraved panel
    _sol = [dict(r=list(b['g'].exterior.coords), z0=0.0, z1=b['fl'] * 3.0 + (0.6 if b.get('shop') else 0), k='home') for b in G['corner_blocks']]
    _sol += [dict(r=list(q.exterior.coords), z0=0.0, z1=p_['h'], k='public') for p_ in G.get('public_x', []) for q in polys(p_['g'])]
    _sol += [dict(r=list(b['g'].exterior.coords), z0=0.0, z1=b['fl'] * 3.0, k='home') for b in G['infill']]
    _sol += [dict(r=list(q.exterior.coords), z0=0.0, z1=s_['h'], k='school') for s_ in G['school'] for q in polys(s_['g'])]
    json.dump(_sol, open(os.environ['DUMP_SOLIDS'], 'w')); print('dumped', len(_sol)); sys.exit(0)


def rand_in(g, n, seed, margin=1.5):
    rg = random.Random(seed); out = []; q = g.buffer(-margin)
    if q.is_empty: return out
    x0, y0, x1, y1 = q.bounds
    for _ in range(n * 30):
        if len(out) >= n: break
        p = Point(rg.uniform(x0, x1), rg.uniform(y0, y1))
        if q.contains(p): out.append((p.x, p.y))
    return out


def context(ax, detail=True, focus=True, fence_final=False, bld_fade=0.0, lines_w=1.0, flat=False):
    """the site as it is: ground, parks, water, streets, the base, the existing buildings (queued); only what the picture shows"""
    V = ax.view(); FR = D['FR'].intersection(V); ff = lambda g: 0.0 if (not focus or infocus(g)) else 0.62
    see = lambda g: g.intersects(V)
    ax.fill(FR, (251, 251, 250))
    for g, lu in D['landuse']:
        if lu in ('farmland', 'orchard', 'meadow', 'grass') and see(g): ax.fill(g, mix((240, 238, 222), PAPER, 0.35))
    ax.fill(base.intersection(V), mix(G1, PAPER, 0.2) if not flat else G2)
    for g, nm in D['parks']:
        if not see(g): continue
        ax.fill(g, mix(LAWN, PAPER, ff(g) * 0.7))
        if detail: ax.dots(g, mix(LAWN_D, PAPER, ff(g)), 2.2, 1.1, seed=3)
    for g, k, nm in D['places']:
        if not see(g): continue
        if k in ('park', 'garden'):
            ax.fill(g, mix(LAWN, PAPER, ff(g) * 0.7))
        elif k == 'pitch': ax.fill(g, mix(LAWN_D, PAPER, 0.3 + ff(g) * 0.5), WHITE, 1.0)
        elif k == 'swimming_pool' and detail: ax.fill(g, mix(WATER, PAPER, ff(g)))
    for g, w in D['water']:
        if see(g): ax.fill(g.buffer({'river': 3.2, 'stream': 1.4}.get(w.get('ww'), 0.8), cap_style=2).intersection(FR), mix(WATER, PAPER, 0.15))
    for g, s in D['streets']:
        if not see(g): continue
        hw = s.get('hw'); q = g.buffer(wd.WID.get(hw, 6) / 2, cap_style=2).intersection(FR)
        walk = hw in ('footway', 'cycleway', 'pedestrian', 'path', 'steps')
        ax.fill(q, mix((249, 248, 246) if walk else (234, 234, 233), PAPER, ff(g) * 0.6), mix(G3, PAPER, 0.3 + ff(g) * 0.5), 0.5 * lines_w)
    for g, s in D['streets']:
        if s.get('hw') in ('secondary', 'tertiary', 'primary') and detail and see(g):
            for seg in lines(g.intersection(FR)):
                if seg.length > 6 and (not focus or infocus(seg)): ax.stroke(seg, WHITE, 0.9, 0.02, (3.0, 4.5))
    for g, nm in D['cycle']:
        if see(g): ax.stroke(g.intersection(FR), mix(BLUE_D, PAPER, 0.25), 1.0 * lines_w, 0.03, (4, 3))
    for g, b in D['blds']:
        if not see(g): continue
        if flat: ax.fill(g, mix(G5, PAPER, bld_fade)); continue          # a figure-ground for the overview
        f_ = ff(g); ax.solid(g, 0, (b.get('lv') or 1) * 3.0, 'ex', fade=max(f_, bld_fade), detail=detail and f_ == 0)
    fen = D['fence'] if not fence_final else D['fence'].difference(Q.buffer(4))
    for seg in lines(fen.intersection(V)):
        ax.stroke(seg, mix(INK, PAPER, 0.15), 1.2 * lines_w, 2.4)
        if detail:
            for t in np.arange(0, seg.length, 5.0):
                p = seg.interpolate(t); ax.post(p.x, p.y, 2.4, mix(INK, PAPER, ff(p) * 0.6), 0.8)


def metro(ax, detail=True, fade=0.0):
    tr = D['track']; ax.fill(tr.buffer(2.6, cap_style=2), mix(G3, PAPER, fade))
    for off in (-0.72, 0.72):
        try:
            for l in lines(tr.parallel_offset(abs(off), 'left' if off > 0 else 'right')): ax.stroke(l, mix(RDK, PAPER, fade), 1.1 if detail else 1.6, 0.06)
        except Exception: pass
    if detail:
        for t in np.arange(1, tr.length, 2.4):
            p, q = tr.interpolate(t), tr.interpolate(min(tr.length, t + 0.5)); dx, dy = q.x - p.x, q.y - p.y; n_ = math.hypot(dx, dy) or 1
            ax.stroke(LineString([(p.x - dy / n_ * 1.2, p.y + dx / n_ * 1.2), (p.x + dy / n_ * 1.2, p.y - dx / n_ * 1.2)]), mix(G5, PAPER, fade), 0.6, 0.04)
    pf = G['platform']
    try: side = pf.parallel_offset(3.4, 'left')
    except Exception: side = pf
    ax.solid(side.buffer(1.9, cap_style=2), 0, 0.4, 'plat', fade=fade, detail=False)
    if detail:
        ax.solid(substring(side, 6, side.length - 6).buffer(1.5, cap_style=2), 0, 3.3, 'canopy', fade=fade)
        ax.solid(substring(pf, 4, 36).buffer(1.32, cap_style=2), 0.35, 3.6, 'tram', fade=fade)


def reach(ax, fade=0.0, label=True):
    ax.stroke(G['walk'], mix(PUB, WHITE, 0.2), 4.2 if label else 3.0, 0.04)
    for c, ang in ((G['crossings'][0], math.radians(15)), (G['crossings'][1], math.radians(100)), (G['crossings'][2], math.radians(100))):
        ax.zebra((c[0] - 16 * math.cos(ang + math.pi / 2), c[1] - 16 * math.sin(ang + math.pi / 2)), ang, 6, 6.0, 0.9, 1.0)


def places(ax, detail=True, fade=0.0, people=True):
    for g in (G['station_sq'], G['gate']):
        ax.fill(g, mix(PUB, PAPER, fade), mix(KHAKI if not REDPAL else ROSE, PAPER, 0.3 + fade), 0.8)
        if detail:
            ax.hatch(g, WHITE, 3.0, 0.5, math.radians(15), 0.03, 150); ax.hatch(g, WHITE, 3.0, 0.5, math.radians(105), 0.03, 150)
    sq = G['station_sq']; c = sq.centroid
    if detail:
        ax.solid(Point(c.x - 14, c.y - 6).buffer(3.2, cap_style=3), 0, 3.0, 'kiosk', fade=fade)
        ax.solid(affinity.rotate(box(c.x + 2, c.y - 2, c.x + 22, c.y + 6), -20, origin=(c.x, c.y)), 0, 4.2, 'canopy', fade=fade)
        g = G['gate'].centroid; ax.solid(Point(g.x - 4, g.y + 6).buffer(2.6, cap_style=3), 0, 2.8, 'kiosk', fade=fade)
        for i in range(6): ax.post(g.x - 6 + i * 1.6, g.y - 10, 1.0, mix(BLUE_K, PAPER, fade), 1.0)           # bicycle stands
        for x, y, r in G['trees']['station']: ax.tree(x, y, r, TREE_TONE, fade)
        if people:
            for x, y in rand_in(sq, 14, 5) + rand_in(G['gate'], 5, 6): ax.person(x, y, BLUE_K, fade)


def walk_trees(ax, fade=0.0):
    for x, y, r in G['trees']['walk']: ax.tree(x, y, r, TREE_TONE, fade)
    for x, y in [(p.x, p.y) for p in (G['walk'].interpolate(t) for t in np.arange(20, G['walk'].length - 30, 34))]: ax.person(x - 1.5, y + 1, BLUE_K, fade)


def infill(ax, detail=True, fade=0.0):
    for p in G['lots']:
        ax.fill(p.buffer(-0.6), mix(mix(BLUSH, WHITE, 0.45), PAPER, fade), mix(RTINT, PAPER, fade), 0.5)
    for b in G['infill']: ax.solid(b['g'], 0, b['fl'] * 3.0, 'home', fade=fade, detail=detail)
    if detail:
        for x, y, r in G['trees']['infill']: ax.tree(x, y, r, TREE_TONE, fade)


def upward(ax, detail=True, fade=0.0):
    for a in G['add']: ax.solid(a['g'].buffer(-0.25, join_style=2), a['lv'] * 3.0, (a['lv'] + a['add']) * 3.0, 'add', fade=max(fade, 0.0 if infocus(a['g']) else 0.45), detail=detail, cast=False)


def school(ax, detail=True, fade=0.0):
    ax.fill(G['school_yard'], mix(mix(PUB, WHITE, 0.55), PAPER, fade))
    ax.fill(G['school_court'], mix(BLUE_P if not REDPAL else RTINT, PAPER, fade), WHITE, 1.0)
    ct = G['school_court']
    if detail and not ct.is_empty:
        r = list(ct.minimum_rotated_rectangle.exterior.coords); m0 = ((r[0][0] + r[1][0]) / 2, (r[0][1] + r[1][1]) / 2); m1 = ((r[2][0] + r[3][0]) / 2, (r[2][1] + r[3][1]) / 2)
        e0, e1 = (m0, m1) if math.dist(r[0], r[1]) > math.dist(r[1], r[2]) else (((r[1][0] + r[2][0]) / 2, (r[1][1] + r[2][1]) / 2), ((r[3][0] + r[0][0]) / 2, (r[3][1] + r[0][1]) / 2))
        ax.stroke(LineString([e0, e1]), WHITE, 0.9, 0.04); ax.ring(ct.centroid.coords[0], 2.6, WHITE, 0.9, None)
        ax.stroke(ct.buffer(-1.2).exterior, WHITE, 0.8, 0.04)
    pl = G['school_play']
    if not pl.is_empty:
        ax.fill(pl.centroid.buffer(8), mix(PUB, PAPER, fade), mix(KHAKI if not REDPAL else ROSE, PAPER, 0.3), 0.6)
        if detail: ax.dots(pl.centroid.buffer(8), mix(KHAKI if not REDPAL else ROSE, PAPER, fade), 6, 1.0, seed=8)
    ax.stroke(G['school_plot'].exterior, mix(BLUE_D if not REDPAL else RDK, PAPER, fade), 1.0, 1.3)
    if detail:
        e = G['school_plot'].exterior
        for t in np.arange(0, e.length, 6.0): p = e.interpolate(t); ax.post(p.x, p.y, 1.3, mix(BLUE_D if not REDPAL else RDK, PAPER, fade), 0.7)
    for s in G['school']: ax.solid(s['g'], 0, s['h'], s['kind'], fade=fade, detail=detail)
    if detail:
        for x, y, r in G['trees']['school']: ax.tree(x, y, r, TREE_TONE, fade)
        for x, y in rand_in(G['school_court'], 6, 2) + rand_in(pl.centroid.buffer(7), 5, 3) + rand_in(G['school_yard'], 8, 4): ax.person(x, y, BLUE_K if rng.random() < 0.6 else RDK, fade)


def corner_quarter(ax, detail=True, fade=0.0, later=True):
    ax.fill(Q, mix((252, 251, 249), PAPER, fade))
    for l in G['new_streets']:
        ax.fill(l.buffer(5.0, cap_style=2).intersection(Q), mix((234, 234, 233), PAPER, fade), mix(G3, PAPER, 0.4), 0.5)
        if detail:
            for seg in lines(l): ax.stroke(seg, WHITE, 0.8, 0.02, (3.0, 4.5))
    ax.fill(G['corner_front'], mix(mix(PUB, WHITE, 0.6), PAPER, fade))
    for c in G.get('courts', []):
        ax.fill(c, mix(LAWN, PAPER, fade))
        if detail: ax.dots(c, mix(LAWN_D, PAPER, fade), 3.0, 1.0, seed=5)
    pk = G['corner_park']; ax.fill(pk, mix(LAWN, PAPER, fade))
    if detail: ax.dots(pk, mix(LAWN_D, PAPER, fade), 2.6, 1.1, seed=6)
    oldf = base.exterior.intersection(Q.buffer(2)).intersection(pk.buffer(3))
    ax.stroke(oldf, mix(PUB, PAPER, fade), 3.4, 0.04)                                     # the old fence line becomes a path
    sq = G['corner_square']; ax.fill(sq, mix(PUB, PAPER, fade), mix(KHAKI if not REDPAL else ROSE, PAPER, 0.3), 0.8)
    if detail: ax.hatch(sq, WHITE, 3.0, 0.5, math.radians(14.6), 0.03, 150); ax.hatch(sq, WHITE, 3.0, 0.5, math.radians(104.6), 0.03, 150)
    for b in G['corner_blocks']: ax.solid(b['g'], 0, b['fl'] * 3.0 + (0.6 if b['shop'] else 0), 'home', fade=fade, detail=detail, shop=b['shop'])
    if G.get('pitch_x') is not None:
        ax.fill(G['pitch_x'], mix(LAWN_D, PAPER, 0.15 + fade), WHITE, 1.2)
        if detail: ax.stroke(G['pitch_x'].buffer(-3, join_style=2), WHITE, 1.0, 0.04)
    if G.get('complex_court') is not None and not G['complex_court'].is_empty: ax.fill(G['complex_court'], mix(PUB, PAPER, 0.2 + fade), mix(KHAKI if not REDPAL else ROSE, PAPER, 0.3), 0.6)
    for p_ in G.get('public_x', []): ax.solid(p_['g'], 0, p_['h'], 'public', fade=fade, detail=detail)
    if G.get('shop_axis') is not None and detail:
        for seg in lines(G['shop_axis']): ax.stroke(seg, RED, 2.2, 0.06, (6, 4))
    ax.solid(G['market'], 0, 5.6, 'canopy', fade=fade)
    if detail:
        ax.solid(G['kiosk'], 0, 3.0, 'kiosk', fade=fade)
        for x, y, r in G['trees']['corner']: ax.tree(x, y, r, TREE_TONE, fade)
        for x, y in rand_in(sq, 26, 9) + rand_in(G['market'], 8, 10) + rand_in(pk, 12, 12, 3):
            ax.person(x, y, BLUE_K if rng.random() < 0.7 else RDK, fade)
        for l in G['new_streets']:
            for seg in lines(l):
                for t in np.arange(14, seg.length, 31): p = seg.interpolate(t); ax.person(p.x + 3.2, p.y + 1.0, BLUE_K, fade)
    nf = G['new_fence']
    for seg in lines(nf):
        ax.stroke(seg, mix(INK, PAPER, fade * 0.5), 1.4, 2.4, (5, 3))
        for t in np.arange(0, seg.length, 6.0): p = seg.interpolate(t); ax.post(p.x, p.y, 2.4, INK, 0.9)
    if later:
        for b in G['later']: ax.solid(b['g'], 0, 9.0, 'ghost', fade=0.15, detail=False, cast=False)


def legend(d, x, y, items, size=26, gap=46):
    f = fnt('r', size)
    for kind, col, t in items:
        if kind == 'box': d.rectangle([x, y - size, x + size * 1.5, y + 4], fill=col, outline=G4)
        elif kind == 'dash': d.rectangle([x, y - size, x + size * 1.5, y + 4], fill=mix(RED, WHITE, 0.35)); [d.line([(x + i * 9, y - size), (x + i * 9, y + 4)], fill=WHITE, width=2) for i in range(1, 5)]; d.rectangle([x, y - size, x + size * 1.5, y + 4], outline=DARK, width=2)
        elif kind == 'line': d.line([(x, y - size * 0.4), (x + size * 1.5, y - size * 0.4)], fill=col, width=6)
        d.text((x + size * 1.5 + 14, y), t, font=f, fill=INK, anchor='ls'); x += size * 1.5 + 14 + d.textlength(t, font=f) + gap
    return x


def veil(d, y0, y1, grad, top):
    """a band of paper over the drawing (for the title or the key), fading out over grad pixels"""
    if top:
        d.rectangle([0, y0, W, y1 - grad], fill=PAPER + (238,))
        for i in range(grad): d.line([(0, y1 - grad + i), (W, y1 - grad + i)], fill=PAPER + (int(238 * (1 - i / grad)),))
    else:
        d.rectangle([0, y0 + grad, W, y1], fill=PAPER + (238,))
        for i in range(grad): d.line([(0, y0 + i), (W, y0 + i)], fill=PAPER + (int(238 * i / grad),))


USE_KEY = [('box', axo.USE['home'][0], 'homes'), ('box', axo.USE['school'][0], 'school'), ('box', PUB, 'public place'), ('dash', None, 'floors added on existing homes'),
           ('box', WHITE, 'existing (Catastro)'), ('box', LAWN, 'park'), ('line', RDK, 'metro')]

# ================================================================== detail
if MODE == 'detail':
    ax = Axo(W, H, FIT, az=30, el=36, box_px=(110, 470, 3730, 1770), ss=2, zfit=12)
    context(ax, True, True, fence_final=True)
    # the 500 m line around the Los Chopos stop
    ax.ring((chop.x, chop.y), 500, ROSE, 1.6, (10, 8))
    metro(ax, True); reach(ax); places(ax, True); walk_trees(ax)
    infill(ax, True); school(ax, True); corner_quarter(ax, True); upward(ax, True)
    # trees of the existing parks: placed schematically after the orthophoto
    for g, nm in D['parks']:
        if nm in ('Parque Periurbano', 'Parque Río Dílar') or (g.area > 15000 and g.centroid.distance(corner) < 300):
            for x, y in rand_in(g, int(g.area / 170), 21, 3): ax.tree(x, y, rng.uniform(2.4, 3.3), TREE_TONE, 0.0 if infocus(Point(x, y)) else 0.6)
    ax.flush()
    # gestures over the model: the way to the stop, the way to the terminus, the streets that go on
    wl = G['walk']; sm = ax.arrow([wl.interpolate(t).coords[0] for t in np.linspace(40, wl.length - 46, 24)], RED, 7, 17, 0.4, 60, 190)
    O = np.array([441481.0, 4110337.0]); e = np.array([0.968, 0.252]); s = np.array([0.252, -0.968])
    for te in G['axes_te']: ax.arrow([tuple(O + e * te + s * (-30)), tuple(O + e * te + s * 6)], RED, 5, 12, 0.4, 90, 220, 1.3, 20)
    pg = G['progreso']; ax.arrow([pg.interpolate(t).coords[0] for t in np.linspace(26, 250, 14)], RED, 7, 17, 0.4, 60, 190)
    img = ax.finish(); d = ax.df
    veil(d, 0, 300, 90, True); veil(d, H - 150, H, 70, False)
    # words on the ground
    ax.ground_text('METRO WALK · %d m · %d MIN' % (N['walk_chop_m'], N['walk_chop_min']), wl.interpolate(110).coords[0], wl.interpolate(290).coords[0], 30, RDK, WHITE, dy=-34)
    ax.ground_text('ARMILLA AIR BASE', tuple(O + e * 380 + s * 150), tuple(O + e * 380 + s * 20), 44, G5, None, spacing=0.12)
    ax.ground_text('LAS GABIAS', (441180, 4110470), (441250, 4110560), 40, G5, None, spacing=0.12)
    ax.ground_text('CARRETERA DE GABIA', tuple(O + e * 150 + s * (-8)), tuple(O + e * 330 + s * (-8)), 24, G6, PAPER)
    rv = max(lines(D['river']), key=lambda l: l.length); r0, r1 = rv.interpolate(rv.project(Point(441398, 4110560))), rv.interpolate(rv.project(Point(441404, 4110470)))
    ax.ground_text('RÍO DÍLAR', (r0.x, r0.y), (r1.x, r1.y), 22, BLUE_D, PAPER)
    ax.ground_text('500 m FROM THE STOP', tuple(np.array([chop.x, chop.y]) + 500 * np.array([math.cos(math.radians(-113)), math.sin(math.radians(-113))])),
                   tuple(np.array([chop.x, chop.y]) + 500 * np.array([math.cos(math.radians(-99)), math.sin(math.radians(-99))])), 22, ROSE, PAPER, dy=-16)
    tr = D['track']; t0 = tr.project(chop); ax.ground_text('METRO · PROLONGACIÓN SUR', tr.interpolate(t0 + 250).coords[0], tr.interpolate(t0 + 110).coords[0], 22, RDK, PAPER, dy=-22)
    if G['later']: c = unary_union([b['g'] for b in G['later'][:6]]).centroid; ax.ground_text('LATER, ALONG THE WEST EDGE', (c.x - 60, c.y + 50), (c.x + 60, c.y - 58), 22, ROSE, PAPER)
    ax.ground_text('TO THE LAS GABIAS TERMINUS · %d m · %d MIN' % (N['walk_term_m'], N['walk_term_min']), pg.interpolate(230).coords[0], pg.interpolate(40).coords[0], 30, RDK, WHITE, dy=-34)
    # "+1 / +2" on the larger added floors
    for a in sorted([a for a in G['add'] if infocus(a['g'])], key=lambda a: -a['g'].area)[:9]:
        c = a['g'].centroid; x, y = ax.Pf(c.x, c.y, (a['lv'] + a['add']) * 3.0)
        d.text((x, y), '+%d' % a['add'], font=fnt('b', 26), fill=WHITE, anchor='mm', stroke_width=5, stroke_fill=RDK)
    # tags
    T = ax.tag
    T((chop.x, chop.y, 3.6), 'LOS CHOPOS STOP', 'metro · position approximate (not published)', 'metro', 'top', True)
    c = G['station_sq'].centroid; T((c.x, c.y, 0), 'STATION SQUARE', 'public place on the empty plot at the stop · phase A', 'square', 'top')
    c = G['school'][0]['g'].centroid; T((c.x, c.y, 7.6), 'SCHOOL · 2 FLOORS · 7.6 m', 'classrooms, hall, court · plot %s m² · phase B' % f"{N['school_site_m2']:,.0f}", 'school', 'top', col=BLUE_D if not REDPAL else RDK)
    c = max(G['infill'], key=lambda b: (b['g'].centroid.distance(corner) < 260) * b['g'].area)['g'].centroid
    T((c.x, c.y, 12.0), 'HOMES ON THE EMPTY PLOTS · 4–5 FLOORS', '%d plots · ≈ %d homes · phase B' % (N['lots_n'], N['infill_homes']), 'home', 'top')
    aa = max([a for a in G['add'] if infocus(a['g']) and a['g'].centroid.x > 441560], key=lambda a: a['g'].area, default=None)
    if aa: c = aa['g'].centroid; T((c.x, c.y, (aa['lv'] + aa['add']) * 3.0), 'FLOORS ADDED ON LOW HOMES', 'option: +1 or +2 floors (3 m each), up to the street\'s own height · %d buildings, +%s m²' % (N['add_n'], f"{N['add_m2']:,.0f}"), 'up', 'top')
    g_ = G['gate'].centroid; T((g_.x, g_.y, 0), 'GATE TO THE METRO WALK', 'kiosk · bicycles · bus stop · phase A', 'bike', 'bottom')
    c = G['market'].centroid; T((c.x, c.y, 5.6), 'MARKET SQUARE', '%s m² · phase C' % f"{N['square_m2']:,.0f}", 'market', 'bottom', col=KHAKI if not REDPAL else RED)
    tw_ = [b for b in G['corner_blocks'] if b['fl'] >= 12]
    if tw_: tb_ = max(tw_, key=lambda b: (b['fl'], b['g'].area)); c = tb_['g'].centroid; T((c.x, c.y, tb_['fl'] * 3.0), 'TOWERS · 12–15 FLOORS · up to 45 m', 'where the new streets cross', 'home', 'top')
    mb_ = [b for b in G['corner_blocks'] if b['fl'] == 6 and not b['shop']]
    if mb_: hb = max(mb_, key=lambda b: b['g'].area); c = hb['g'].centroid; T((c.x, c.y, 18), 'HOMES · 6–8 FLOORS · AROUND COURTS', '≈ %d homes · phase C' % N['corner_homes'], 'home', 'bottom')
    if G.get('shop_axis') is not None and not G['shop_axis'].is_empty:
        p_ = max(lines(G['shop_axis']), key=lambda l: l.length).interpolate(0.55, normalized=True); T((p_.x, p_.y, 0), 'SHOP STREET', 'shops on every ground floor', 'market', 'bottom', col=RED)
    for p_ in G.get('public_x', []):
        c = p_['g'].centroid
        if p_['name'] == 'sports': T((c.x, c.y, p_['h']), 'SPORTS CENTRE · HALL 12 m', 'and an outdoor pitch', 'school', 'bottom', col=BLUE_D if not REDPAL else RDK)
        else: T((c.x, c.y, p_['h']), 'COMMUNITY COMPLEX · 16 m', 'library · health centre · culture', 'school', 'top', col=BLUE_D if not REDPAL else RDK)
    c = G['corner_park'].representative_point(); T((c.x, c.y, 0), 'FENCE PARK', '%.1f ha · the old fence becomes a path' % N['corner_park_ha'], 'tree', 'bottom', col=OLIVE_M if not REDPAL else RED)
    nf = max(lines(G['new_fence']), key=lambda l: l.length); p = nf.interpolate(0.35, normalized=True); T((p.x, p.y, 2.4), 'NEW FENCE LINE', 'the base keeps the rest', 'fence', 'bottom', True)
    ax.draw_tags(top_y=600, bottom_y=1800, size=26)
    # page
    d.text((70, 120), 'A LITTLE OF EVERYTHING', font=fnt('b', 92), fill=RED, anchor='ls')
    d.text((74, 176), '3D PLAN · THE NORTH-WEST CORNER OF THE ARMILLA AIR BASE · LAS GABIAS (LOS LLANOS) · LOOKING NNE', font=fnt('b', 30), fill=G5, anchor='ls')
    d.text((74, 226), 'Homes up to 15 floors, a school, a sports centre, a community complex, a market and a street of shops · %d min walk to the metro.' % N['walk_chop_min'], font=fnt('r', 29), fill=INK, anchor='ls')
    legend(d, 70, H - 84, USE_KEY, 25, 40)
    d.text((70, H - 34), 'Catastro (buildings, floors × 3 m, parcels) · OSM · PNOA (IGN) · Junta de Andalucía (metro) · RD 118/2019: the flight ceiling is %d–%d m here and does not bind · proposals schematic, ours; trees of existing parks schematic'
           % (N['ceil_min'], N['ceil_max']), font=fnt('r', 21), fill=G5, anchor='ls')
    img.save(OUT, optimize=True); print('written', OUT, json.dumps(N))


# ================================================================== today (owner, 2 Dec 2026: "the current situation, to show them the difference")
if MODE == 'today':
    ax = Axo(W, H, FIT, az=30, el=36, box_px=(110, 470, 3730, 1770), ss=2, zfit=12)       # the same camera as 'detail'
    context(ax, True, False, fence_final=False)                                           # everything as it is, the whole fence
    ax.ring((chop.x, chop.y), 500, ROSE, 1.6, (10, 8))
    tr = D['track']; ax.fill(tr.buffer(2.6, cap_style=2), G3)
    for off in ('left', 'right'):
        try:
            for l in lines(tr.parallel_offset(0.72, off)): ax.stroke(l, RDK, 1.1, 0.06)
        except Exception: pass
    # the empty pieces the plans use: outlined and hatched, nothing on them
    EMPTY = [G['station_sq'], G['school_plot'], Q] + list(G['lots'])
    for g in EMPTY:
        ax.fill(g, mix(BLUSH, PAPER, 0.35)); ax.hatch(g, ROSE, 3.2, 0.6, math.radians(45), 0.03, 170); ax.stroke(g, RED, 1.0, 0.05, (5, 3))
    for g, nm in D['parks']:
        if nm in ('Parque Periurbano', 'Parque Río Dílar') or (g.area > 15000 and g.centroid.distance(corner) < 300):
            for x, y in rand_in(g, int(g.area / 170), 21, 3): ax.tree(x, y, rng.uniform(2.4, 3.3), TREE_TONE)
    ax.flush()
    img = ax.finish(); d = ax.df
    veil(d, 0, 300, 90, True); veil(d, H - 150, H, 70, False)
    O = np.array([441481.0, 4110337.0]); e = np.array([0.968, 0.252]); s = np.array([0.252, -0.968])
    ax.ground_text('ARMILLA AIR BASE', tuple(O + e * 380 + s * 150), tuple(O + e * 380 + s * 20), 44, G5, None, spacing=0.12)
    ax.ground_text('LAS GABIAS', (441180, 4110470), (441250, 4110560), 40, G5, None, spacing=0.12)
    ax.ground_text('CARRETERA DE GABIA', tuple(O + e * 150 + s * (-8)), tuple(O + e * 330 + s * (-8)), 24, G6, PAPER)
    ax.ground_text('500 m FROM THE STOP', tuple(np.array([chop.x, chop.y]) + 500 * np.array([math.cos(math.radians(-113)), math.sin(math.radians(-113))])),
                   tuple(np.array([chop.x, chop.y]) + 500 * np.array([math.cos(math.radians(-99)), math.sin(math.radians(-99))])), 22, ROSE, PAPER, dy=-16)
    tr0 = tr.project(chop); ax.ground_text('METRO · PROLONGACIÓN SUR', tr.interpolate(tr0 + 250).coords[0], tr.interpolate(tr0 + 110).coords[0], 22, RDK, PAPER, dy=-22)
    T = ax.tag
    T((chop.x, chop.y, 3.6), 'LOS CHOPOS STOP', 'metro built, not yet in service · position approximate', 'metro', 'top', True)
    c = G['station_sq'].centroid; T((c.x, c.y, 0), 'EMPTY PLOT AT THE STOP', 'rural land · nothing there', 'square', 'top')
    c = G['school_plot'].centroid; T((c.x, c.y, 0), 'EMPTY PLOT · %s m²' % f"{G['school_plot'].area:,.0f}", 'urban land · no school nearer than ≈ 1 km', 'school', 'top', col=BLUE_D)
    c = max(G['lots'], key=lambda q: q.area * (q.centroid.y > 4110600)).centroid
    T((c.x, c.y, 0), '%d EMPTY PLOTS IN LOS LLANOS' % len(G['lots']), '%s m² serviced, unbuilt (Catastro)' % f"{sum(q.area for q in G['lots']):,.0f}", 'home', 'top')
    lo = max(G['add'], key=lambda a: a['g'].area * (a['g'].centroid.x > 441560))
    T((lo['g'].centroid.x, lo['g'].centroid.y, lo['lv'] * 3.0), 'LOW HOMES', '1–2 floors (Catastro)', 'home', 'top')
    c = Q.representative_point(); T((c.x, c.y, 0), 'CLOSED CORNER OF THE BASE · %s m²' % f"{round(Q.area, -3):,.0f}", 'Defence land behind the fence · open ground', 'fence', 'bottom', True)
    p_ = G['walk'].interpolate(200); T((p_.x, p_.y, 0), 'PARQUE PERIURBANO', 'the way to the stop exists, unmarked', 'tree', 'bottom', col=OLIVE_M)
    T((corner.x, corner.y, 0), 'BUS STOP AT THE CORNER', 'the only public transport today', 'bus', 'bottom')
    ax.draw_tags(top_y=600, bottom_y=1800, size=26)
    d.text((70, 120), 'TODAY', font=fnt('b', 92), fill=RED, anchor='ls')
    d.text((74, 176), '3D PLAN · THE NORTH-WEST CORNER OF THE ARMILLA AIR BASE · LAS GABIAS (LOS LLANOS) · AS IT IS NOW', font=fnt('b', 30), fill=G5, anchor='ls')
    d.text((74, 226), 'Empty plots at a metro stop, no school, no square, and a fenced corner that nobody can use.', font=fnt('r', 29), fill=INK, anchor='ls')
    legend(d, 70, H - 84, [('box', mix(BLUSH, PAPER, 0.35), 'empty today (used by the plan)'), ('box', WHITE, 'existing buildings (Catastro)'), ('box', LAWN, 'park'), ('line', RDK, 'metro')], 25, 40)
    d.text((70, H - 34), 'Catastro (buildings, floors × 3 m, parcels) · OSM · PNOA (IGN) · Junta de Andalucía (metro) · trees of existing parks schematic', font=fnt('r', 21), fill=G5, anchor='ls')
    img.save(OUT, optimize=True); print('written', OUT)

# ================================================================== full (owner, 4 Dec 2026: "today, with every building the plan will build — no gaps left")
if MODE == 'full':
    import west_groups as wg
    from shapely.geometry import shape as _shape
    DIP = os.environ['DIP']
    UNITS = []
    for _n in ('CLASIFICACION_DEL_SUELO_6', 'CLASIFICACION_DEL_SUELO_7'):
        for f in json.load(open(os.path.join(DIP, _n + '.geojson')))['features']:
            p_ = f['properties']; nm = (p_.get('NOMBRE') or '').strip()
            if f['geometry'] and p_.get('codigo_ine') == '18905' and nm in ('UE-3', 'UE-4', 'UE-8', 'PP-6'): UNITS.append((nm, _shape(f['geometry']).buffer(0)))
    ax = Axo(W, H, FIT, az=30, el=36, box_px=(110, 470, 3730, 1770), ss=2, zfit=12)
    context(ax, True, False, fence_final=False)
    tr = D['track']; ax.fill(tr.buffer(2.6, cap_style=2), G3)
    # 1 · the empty plots: one detached 2-floor house each (Residencial A: 7 m, 0.40 m²/m², 3 m setbacks)
    BASELINE = os.environ.get('BASELINE') == '1'          # white, like the neighbours: a projection that does not stand out
    def house_on(lot):
        # Residencial A: 3 m from every edge, ground floor ≤ 40 % of the plot, upper floor ≤ 20 % → one 2-floor house (6 m, flat roof
        # like most Catastro houses here) of ≈ 30 % of the plot, set to the street side of the buildable area
        core = lot.buffer(-3.0, join_style=2)
        if core.is_empty: return []
        core = max(polys(core), key=lambda q: q.area)
        ang = wd.main_angle(lot); r = affinity.rotate(core, -math.degrees(ang), origin=core.centroid); bx0, by0, bx1, by1 = r.bounds
        L, Wd = bx1 - bx0, by1 - by0; target = 0.30 * lot.area
        n = max(1, int(lot.area // 900))                              # large plots: several houses, as Residencial A groups allow
        out = []
        for k in range(n):
            cx0 = bx0 + L * k / n; cx1 = bx0 + L * (k + 1) / n; w_ = min(cx1 - cx0 - 2, max(7.0, math.sqrt(target / n)))
            d_ = min(Wd, max(7.0, target / n / max(w_, 1)))
            hb = box((cx0 + cx1) / 2 - w_ / 2, by1 - d_, (cx0 + cx1) / 2 + w_ / 2, by1)
            q = affinity.rotate(hb, math.degrees(ang), origin=core.centroid).intersection(core)
            if not q.is_empty and q.area > 40: out.append(q)
        return out
    if BASELINE:
        houses = [dict(g=q) for lot in G['lots'] for q in house_on(lot)]
        for h in houses: ax.solid(h['g'], 0, 6.0, 'ex')
    else:
        houses = wg.villas_on(G['lots'], D)
        for h in houses: ax.solid(h['g'], 0, 7.0, 'villa', gable=2.6)
    # 2 · the units not yet developed: blocks of 3 floors at the plan's density (1.8 m²/m² net), PP-6: houses
    blds_u = unary_union([g for g, b in D['blds']])
    unit_blocks = []
    for nm, g in UNITS:
        gi = g.intersection(D['FR'])
        if gi.is_empty: continue
        free = gi.difference(blds_u.buffer(4)).buffer(-3, join_style=2)
        for q in polys(free):
            if q.area < 600: continue
            if nm == 'PP-6':
                for h in (house_on(q) if BASELINE else [x['g'] for x in wg.villas_on([q], D)]):
                    ax.solid(h, 0, 6.0 if BASELINE else 7.0, 'ex' if BASELINE else 'villa', gable=0 if BASELINE else 2.6); unit_blocks.append(h)
            else:
                for b_ in wd.bars_in(q, wd.main_angle(q), depth=12.0, gap=16.0, inset=4.0, maxlen=45.0, cut=8.0): ax.solid(b_, 0, 9.0, 'ex' if BASELINE else 'home'); unit_blocks.append(b_)
    for g, nm in D['parks']:
        if nm in ('Parque Periurbano', 'Parque Río Dílar') or (g.area > 15000 and g.centroid.distance(corner) < 300):
            for x, y in rand_in(g, int(g.area / 170), 21, 3): ax.tree(x, y, rng.uniform(2.4, 3.3), TREE_TONE)
    if os.environ.get('DUMP_BAU'):          # the projected houses and blocks (EPSG:25830) for the printed model
        json.dump([dict(r=list(polys(h['g'])[0].exterior.coords), z1=6.0) for h in houses if polys(h['g'])] + [dict(r=list(q.exterior.coords), z1=9.0 if q.area > 300 else 6.0) for b_ in unit_blocks for q in polys(b_)], open(os.environ['DUMP_BAU'], 'w')); print('dumped bau'); sys.exit(0)
    ax.flush()
    img = ax.finish(); d = ax.df
    veil(d, 0, 300, 90, True); veil(d, H - 150, H, 70, False)
    O = np.array([441481.0, 4110337.0]); e = np.array([0.968, 0.252]); s = np.array([0.252, -0.968])
    ax.ground_text('ARMILLA AIR BASE', tuple(O + e * 380 + s * 150), tuple(O + e * 380 + s * 20), 44, G5, None, spacing=0.12)
    ax.ground_text('LAS GABIAS', (441180, 4110470), (441250, 4110560), 40, G5, None, spacing=0.12)
    T = ax.tag if not BASELINE else (lambda *a, **k: None)
    c = houses[len(houses) // 2]['g'].centroid; T((c.x, c.y, 7), '%d NEW HOUSES · 2 FLOORS' % len(houses), 'every empty plot built as the rules allow', 'home', 'top')
    for nm, g in UNITS:
        gi = g.intersection(D['FR'])
        if gi.is_empty or gi.area < 3000: continue
        c = gi.representative_point(); _x, _y = ax.Pf(c.x, c.y, 0)
        if not (300 < _x < W - 300 and 500 < _y < H - 300): continue
        T((c.x, c.y, 9), nm, {'PP-6': '99 homes (approved 2015)', 'UE-3': '209 homes', 'UE-4': '248 homes', 'UE-8': '215 homes'}[nm], 'home', 'top' if nm != 'UE-8' else 'bottom')
    c = Q.representative_point(); T((c.x, c.y, 0), 'BASE CORNER · STILL CLOSED', 'Defence land', 'fence', 'bottom', True)
    c = G['station_sq'].centroid; T((c.x, c.y, 0), 'STATION PLOT · STILL EMPTY', 'rural land', 'square', 'bottom')
    ax.draw_tags(top_y=600, bottom_y=1800, size=26)
    if BASELINE:
        d.text((70, 120), 'BUSINESS AS USUAL · 2040', font=fnt('b', 92), fill=RED, anchor='ls')
        d.text((74, 176), 'IF NOTHING CHANGES: EVERY PLOT BUILT AS THE PLAN IN FORCE ALLOWS', font=fnt('b', 30), fill=G5, anchor='ls')
        d.text((70, H - 34), 'Projection, ours: Catastro parcels built per Las Gabias PGOU-AP 2009 (Residencial A) · year from the building pace 2020–2025 · new houses drawn like their neighbours',
               font=fnt('r', 21), fill=G5, anchor='ls')
        img.save(OUT, optimize=True); print('written', OUT, len(houses), len(unit_blocks)); sys.exit(0)
    d.text((70, 120), 'FULL · ≈ 2040', font=fnt('b', 92), fill=RED, anchor='ls')
    d.text((74, 176), '3D PLAN · LOS LLANOS WHEN EVERY PLOT IS BUILT AS THE PLAN IN FORCE ALLOWS', font=fnt('b', 30), fill=G5, anchor='ls')
    d.text((74, 226), 'No gaps left at the metro stop: about 100 detached houses of 2 floors, and the base corner still closed.', font=fnt('r', 29), fill=INK, anchor='ls')
    legend(d, 70, H - 84, [('box', axo.USE['villa'][0], 'new house (plan in force)'), ('box', axo.USE['home'][0], 'new block, unit UE (3 floors, our reading)'), ('box', WHITE, 'existing (Catastro)'), ('line', RDK, 'metro')], 25, 40)
    d.text((70, H - 34), 'Catastro · OSM · Las Gabias PGOU-AP 2009 (Residencial A; UE-3/4/8, PP-6) · Diputación GIS · the year (≈ 2040) is our estimate from the building pace 2020–2025 · shapes schematic, ours',
           font=fnt('r', 21), fill=G5, anchor='ls')
    img.save(OUT, optimize=True); print('written', OUT, len(houses), len(unit_blocks))

# ================================================================== phases
def wrap(d, text, font, width):
    out, ln = [], ''
    for w_ in text.split():
        if d.textlength((ln + ' ' + w_).strip(), font=font) > width and ln: out.append(ln); ln = w_
        else: ln = (ln + ' ' + w_).strip()
    return out + ([ln] if ln else [])


def marks(ax):
    """the owner's two marks, as traced from the sketch"""
    ax.stroke(D['red'].exterior, RED, 1.6, 0.1, (16, 9)); ax.stroke(D['orange'].exterior, ROSE, 1.6, 0.1, (16, 9))


def stops(ax, r=None, labels=True):
    for nm, p, approx in D['stops']:
        if r: ax.ring((p.x, p.y), r, RED, 1.4, (9, 7), fill_alpha=22)
    for nm, p, approx in D['stops']:
        x, y = ax.P(p.x, p.y, 0.5); rr = 11 * ax.ss
        ax.d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=RDK, outline=WHITE, width=ax.px(2.5))


def elev_panel(pw, ph):
    """home · school · public place, side by side at one scale (an elevation)"""
    im = Image.new('RGB', (pw, ph), PAPER); d = ImageDraw.Draw(im, 'RGBA')
    K = 20.0                                                    # px per metre
    def ground(y, x0, x1):
        d.line([(x0, y), (x1, y)], fill=INK, width=4)
        for x in range(int(x0), int(x1), 12): d.line([(x, y + 4), (x - 9, y + 16)], fill=G4, width=2)
    def dim(x, y, h, text, side=-1):
        yt = y - h * K; d.line([(x, y), (x, yt)], fill=INK, width=2)
        for yy in (y, yt): d.line([(x - 7, yy + 7), (x + 7, yy - 7)], fill=INK, width=3)
        d.text((x + side * 12, (y + yt) / 2), text, font=fnt('b', 22), fill=INK, anchor='rm' if side < 0 else 'lm')
    def person(x, y, h=1.75, col=BLUE_K):
        hp = h * K; w_ = hp * 0.26
        d.ellipse([x - w_ * 0.42, y - hp, x + w_ * 0.42, y - hp + w_ * 0.84], fill=col)
        d.polygon([(x - w_ * 0.5, y - hp + w_ * 0.95), (x + w_ * 0.5, y - hp + w_ * 0.95), (x + w_ * 0.36, y - hp * 0.42), (x - w_ * 0.36, y - hp * 0.42)], fill=col)
        d.line([(x - w_ * 0.18, y - hp * 0.42), (x - w_ * 0.3, y)], fill=col, width=max(2, int(w_ * 0.3))); d.line([(x + w_ * 0.18, y - hp * 0.42), (x + w_ * 0.3, y)], fill=col, width=max(2, int(w_ * 0.3)))
    def home(x, y, wm, floors, shop=False, existing=False, add=0):
        lw_, sw_, roof, line, win = axo.USE['ex' if existing else 'home']
        h = floors * 3.0 + (0.6 if shop else 0); X = lambda m: x + m * K; Y = lambda m: y - m * K
        d.rectangle([X(0), Y(h), X(wm), Y(0)], fill=lw_, outline=line, width=3)
        n = max(1, int(wm / 3.3)); z0 = 0.0
        if shop:
            d.rectangle([X(0), Y(3.6), X(wm), Y(0)], fill=RDK)
            for i in range(n):
                d.rectangle([X((i + 0.12) * wm / n), Y(2.7), X((i + 0.88) * wm / n), Y(0.4)], fill=mix(WHITE, BLUSH, 0.3))
                d.polygon([(X((i + 0.08) * wm / n), Y(3.1)), (X((i + 0.92) * wm / n), Y(3.1)), (X((i + 0.98) * wm / n), Y(2.5)), (X((i + 0.02) * wm / n), Y(2.5))], fill=mix(SAND, WHITE, 0.2), outline=OLIVE_M)
            z0 = 3.6
        for f_ in range(floors - (1 if shop else 0)):
            zb = z0 + f_ * 3.0
            for i in range(n):
                cx_ = (i + 0.5) * wm / n
                if f_ == 0 and not shop and i % 2 == 1: d.rectangle([X(cx_ - 0.5), Y(2.1), X(cx_ + 0.5), Y(0)], fill=RDK if not existing else G5); continue
                d.rectangle([X(cx_ - 0.65), Y(zb + 2.45), X(cx_ + 0.65), Y(zb + 0.95)], fill=win if not existing else G4)
                if (i + f_) % 2 == 0 and (f_ > 0 or shop): d.rectangle([X(cx_ - 1.1), Y(zb + 1.0), X(cx_ + 1.1), Y(zb + 0.15)], fill=mix(WHITE, BLUSH, 0.35) if not existing else WHITE, outline=line, width=2)
            d.line([(X(0), Y(zb)), (X(wm), Y(zb))], fill=line, width=1)
        d.rectangle([X(-0.2), Y(h + 0.35), X(wm + 0.2), Y(h)], fill=roof, outline=line, width=2)
        if add:
            ha = add * 3.0; d.rectangle([X(0.2), Y(h + ha), X(wm - 0.2), Y(h)], fill=mix(RED, WHITE, 0.45))
            for xx in np.arange(X(0.2) + 9, X(wm - 0.2), 9): d.line([(xx, Y(h + ha)), (xx, Y(h))], fill=WHITE, width=2)
            for a_, b_ in (((X(0.2), Y(h + ha)), (X(wm - 0.2), Y(h + ha))), ((X(0.2), Y(h + ha)), (X(0.2), Y(h))), ((X(wm - 0.2), Y(h + ha)), (X(wm - 0.2), Y(h)))):
                L_ = math.dist(a_, b_); t = 0
                while t < L_: t1 = min(L_, t + 10); d.line([(a_[0] + (b_[0] - a_[0]) * t / L_, a_[1] + (b_[1] - a_[1]) * t / L_), (a_[0] + (b_[0] - a_[0]) * t1 / L_, a_[1] + (b_[1] - a_[1]) * t1 / L_)], fill=RDK, width=3); t += 17
            d.text(((X(0) + X(wm)) / 2, Y(h + ha / 2)), '+%d' % add, font=fnt('b', 28), fill=WHITE, anchor='mm', stroke_width=5, stroke_fill=RDK)
        return h + add * 3.0
    def title(x, y, t1, t2, col):
        d.text((x, y), t1, font=fnt('b', 25), fill=col, anchor='ls'); d.text((x, y + 28), t2, font=fnt('r', 21), fill=G6, anchor='ls')
    # row 1: homes
    y1 = 322; ground(y1, 20, pw - 20); x = 80
    h = home(x, y1, 6.6, 2); dim(x - 16, y1, h, '6 m'); title(x - 30, y1 + 44, 'HOME', 'row house · 2 floors', RED); person(x + 6.6 * K + 18, y1)
    x = 322; h = home(x, y1, 6.6, 2, existing=True, add=1); dim(x - 16, y1, h, '9 m'); title(x - 30, y1 + 44, 'HOME + 1 FLOOR', 'on an existing house', RDK)
    x = 574; h = home(x, y1, 13.2, 4, shop=True); dim(x - 16, y1, h, '12.6 m'); title(x - 30, y1 + 44, 'HOMES OVER SHOPS', '4 floors on the Carretera de Gabia', RED); person(x + 13.2 * K + 14, y1); person(x + 3.4 * K, y1, 1.7, RDK)
    # row 2: the school and the public place
    y2 = 592; ground(y2, 20, pw - 20); x = 120
    lw_, sw_, roof, line, win = axo.USE['school']; X = lambda m: x + m * K; Y = lambda m: y2 - m * K
    d.rectangle([X(0), Y(7.6), X(11), Y(0)], fill=lw_, outline=line, width=3)
    for zb in (0.0, 3.8):
        d.rectangle([X(0.7), Y(zb + 2.7), X(10.3), Y(zb + 1.0)], fill=mix(WHITE, BLUE_P, 0.15), outline=line, width=2)
        for m_ in np.arange(0.7 + 1.6, 10.3, 1.6): d.line([(X(m_), Y(zb + 2.7)), (X(m_), Y(zb + 1.0))], fill=line, width=2)
    d.rectangle([X(4.7), Y(2.4), X(6.3), Y(0)], fill=BLUE_K)
    d.rectangle([X(-0.2), Y(7.95), X(11.2), Y(7.6)], fill=roof, outline=line, width=2)
    d.rectangle([X(11), Y(6.4), X(18.6), Y(0)], fill=mix(lw_, sw_, 0.35), outline=line, width=3)                # the hall
    d.rectangle([X(11.8), Y(5.4), X(17.8), Y(3.4)], fill=mix(WHITE, BLUE_P, 0.15), outline=line, width=2)
    for m_ in np.arange(13.3, 17.8, 1.5): d.line([(X(m_), Y(5.4)), (X(m_), Y(3.4))], fill=line, width=2)
    for m_ in np.arange(-1.6, 20.2, 1.2): d.line([(X(m_), Y(1.3)), (X(m_), Y(0))], fill=BLUE_D, width=2)        # the yard's fence
    d.line([(X(-1.6), Y(1.3)), (X(20.0), Y(1.3))], fill=BLUE_D, width=2)
    for m_, hh in ((-0.9, 1.25), (19.0, 1.2), (19.7, 1.32)): person(X(m_), y2, hh, RDK if hh > 1.26 else BLUE_K)
    dim(x - 44, y2, 7.6, '7.6 m'); title(x - 30, y2 + 44, 'SCHOOL', '2 floors of classrooms · a hall · a fenced yard', BLUE_D if not REDPAL else RDK)
    x = 600; X = lambda m: x + m * K
    d.rectangle([X(-1.2), y2 - 5, X(10.2), y2 + 1], fill=PUB)                                                   # paving
    for m_ in (0.6, 3.2, 5.8, 8.4): d.line([(X(m_), Y(5.3)), (X(m_), Y(0))], fill=OLIVE_M, width=4)
    d.polygon([(X(-0.6), Y(5.6)), (X(9.6), Y(5.6)), (X(9.6), Y(5.25)), (X(-0.6), Y(5.25))], fill=mix(SAND, WHITE, 0.4), outline=OLIVE_M, width=2)
    for m_ in (1.0, 6.2):                                                                                       # stalls
        d.rectangle([X(m_), Y(1.0), X(m_ + 2.0), Y(0)], fill=mix(SAND, WHITE, 0.2), outline=OLIVE_M, width=2); d.polygon([(X(m_ - 0.3), Y(2.3)), (X(m_ + 2.3), Y(2.3)), (X(m_ + 2.0), Y(2.0)), (X(m_), Y(2.0))], fill=ROSE)
    for m_, c_ in ((0.1, BLUE_K), (3.9, RDK), (4.8, BLUE_K), (9.0, BLUE_K), (10.4, RDK)): person(X(m_), y2, 1.75, c_)
    tr, (ax_, ay_) = tree_sprite.make_tree(int(7.6 * K), 4, tone=TREE_TONE, shape='tall'); im.paste(tr, (int(X(12.0) - ax_), int(y2 - ay_)), tr); d = ImageDraw.Draw(im, 'RGBA')
    dim(x - 30, y2, 5.6, '5.6 m'); title(x - 30, y2 + 44, 'PUBLIC PLACE', 'a market roof on a square', KHAKI if not REDPAL else RED)
    d.line([(20, 46), (pw - 20, 46)], fill=G5, width=2)
    for xx in range(20, pw - 20, 22): d.line([(xx, 46), (xx + 10, 46)], fill=INK, width=3)
    d.text((pw - 24, 34), 'FLIGHT CEILING %d–%d m ABOVE THE GROUND: FAR ABOVE (not to scale)' % (N['ceil_min'], N['ceil_max']), font=fnt('b', 20), fill=INK, anchor='rs')
    return im


if MODE == 'phases':
    import tree_sprite
    sheet = Image.new('RGB', (W, H), PAPER); sd = ImageDraw.Draw(sheet, 'RGBA')
    MX, TOP, GAP, CAP = 70, 270, 40, 196
    pw = (W - 2 * MX - 3 * GAP) // 4; rh = (H - TOP - 60 - GAP) // 2; ph = rh - CAP
    O = np.array([441481.0, 4110337.0]); e = np.array([0.968, 0.252]); s = np.array([0.252, -0.968])
    wl = G['walk']; pg = G['progreso']
    def new(fit, az=30, el=36, pad=56, zfit=10): return Axo(pw, ph, fit, az=az, el=el, box_px=(pad, pad, pw - pad, ph - pad), ss=2, zfit=zfit)
    def fin(ax): ax.finish(); ax.vignette(); return ax.df
    TG = dict(size=19, xmin=6, xmax=pw - 6, inward=True)
    panels = []
    # 1 · the metro arrives
    ax = new(unary_union([D['red'], D['orange'].intersection(box(440900, 4109560, 442300, 4110900))]), az=22, el=52, pad=70, zfit=0)
    context(ax, False, False, bld_fade=0.25, lines_w=0.6, flat=True); ax.flush(0.0)
    stops(ax, 500); ax.stroke(D['track'], RDK, 3.4, 0.3); marks(ax); stops(ax)
    tr_ = D['track']; ax.arrow([tr_.interpolate(t).coords[0] for t in (60, 40, 20, 0)], RDK, 5, 10, 0.4, 200, 255, 1.4, 16)
    d = fin(ax)
    ax.ground_text('ARMILLA AIR BASE', (441780, 4109890), (442010, 4110090), 24, G6, None, spacing=0.1)
    ax.ground_text('LAS GABIAS', (441040, 4109930), (441210, 4110080), 22, INK, PAPER, spacing=0.1); ax.ground_text('LOS LLANOS', (441620, 4110590), (441830, 4110650), 22, INK, PAPER, spacing=0.1)
    ax.ground_text('500 m', (chop.x + 470, chop.y - 170), (chop.x + 340, chop.y - 367), 20, RED, PAPER)
    ax.ground_text('TO LA GLORIA · GRANADA', (tr_.interpolate(150).x + 40, tr_.interpolate(150).y), (tr_.interpolate(0).x + 40, tr_.interpolate(0).y), 17, RDK, PAPER)
    ax.tag((chop.x, chop.y, 0), 'LOS CHOPOS', 'stop · position approximate', 'metro', 'top', True); ax.tag((term.x + 6, term.y, 0), 'LAS GABIAS', 'terminus', 'metro', 'bottom', True)
    ax.tag((441990, 4110300, 0), 'THE TWO MARKED AREAS', None, None, 'bottom'); ax.draw_tags(8, ph - 8, **TG)
    panels.append((ax.img, 'THE METRO ARRIVES', 'Two stops reach the area: Los Chopos (approx.) and the Las Gabias terminus.'))
    # 2 · reach it
    fit2 = unary_union([wl.buffer(50), G['station_sq'], Point(corner.x, corner.y).buffer(70), substring(pg, 0, 300).buffer(30)])
    ax = new(fit2); context(ax, False, False, bld_fade=0.35); metro(ax, True); reach(ax); ax.flush(0.16)
    ax.arrow([wl.interpolate(t).coords[0] for t in np.linspace(16, wl.length - 30, 24)], RED, 6, 15, 0.4, 90, 235)
    ax.arrow([pg.interpolate(t).coords[0] for t in np.linspace(14, 290, 16)], RED, 6, 15, 0.4, 90, 235)
    for c in G['crossings']: x, y = ax.P(c[0], c[1], 0.3); rr = 15 * ax.ss; ax.d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=RDK, width=ax.px(3))
    stops(ax); fin(ax)
    ax.ground_text('%d m · %d MIN' % (N['walk_chop_m'], N['walk_chop_min']), wl.interpolate(120).coords[0], wl.interpolate(280).coords[0], 26, RDK, WHITE, dy=-28)
    ax.ground_text('%d m · %d MIN' % (N['walk_term_m'], N['walk_term_min']), pg.interpolate(250).coords[0], pg.interpolate(70).coords[0], 26, RDK, WHITE, dy=-28)
    ax.tag((chop.x, chop.y, 3), 'LOS CHOPOS STOP', None, 'metro', 'top', True); ax.tag((corner.x, corner.y, 0), 'BUS STOP AT THE CORNER', 'Rotonda Carretera de Gabia', 'bus', 'bottom')
    ax.tag((wl.interpolate(200).x, wl.interpolate(200).y, 0), 'THROUGH PARQUE PERIURBANO', None, 'walk', 'top'); ax.tag((G['crossings'][1][0], G['crossings'][1][1], 0), 'CROSSINGS MADE SAFE', None, 'walk', 'bottom')
    ax.draw_tags(8, ph - 8, **TG)
    panels.append((ax.img, 'REACH IT', '%d m (%d min) to Los Chopos, %d m (%d min) to the terminus.' % (N['walk_chop_m'], N['walk_chop_min'], N['walk_term_m'], N['walk_term_min'])))
    # 3 · places at the stop
    fit3 = unary_union([G['station_sq'].buffer(26), G['platform'].buffer(24), Point(chop.x, chop.y).buffer(36)])
    ax = new(fit3, pad=60); context(ax, True, False, bld_fade=0.15); metro(ax, True); places(ax, True); ax.flush(0.2); stops(ax); d = fin(ax)
    c = G['station_sq'].centroid; cxp, cyp = ax.Pf(c.x, c.y, 0); R_ = 205; icons_ = ['metro', 'bus', 'bike', 'market', 'tree']
    arc = [(cxp + R_ * math.cos(math.radians(a_)), cyp - 60 - R_ * math.sin(math.radians(a_))) for a_ in np.linspace(168, 12, 60)]
    d.line(arc, fill=BLUE_D if not REDPAL else G6, width=7); a0, a1 = arc[-1], arc[-4]; ang = math.atan2(a0[1] - a1[1], a0[0] - a1[0])
    d.polygon([(a0[0] + 20 * math.cos(ang), a0[1] + 20 * math.sin(ang)), (a0[0] + 15 * math.cos(ang + 2.3), a0[1] + 15 * math.sin(ang + 2.3)), (a0[0] + 15 * math.cos(ang - 2.3), a0[1] + 15 * math.sin(ang - 2.3))], fill=BLUE_D if not REDPAL else G6)
    for i, ic in enumerate(icons_):
        a_ = math.radians(150 - i * 30); x, y = cxp + R_ * math.cos(a_), cyp - 60 - R_ * math.sin(a_)
        d.ellipse([x - 33, y - 33, x + 33, y + 33], fill=WHITE); axo.icon(d, x, y, 29, ic, RED if ic in ('metro', 'bus', 'bike') else (KHAKI if ic == 'market' and not REDPAL else (OLIVE_M if not REDPAL else RED)))
    ax.tag((c.x, c.y, 0), 'STATION SQUARE', 'on the empty plot at the stop', 'square', 'bottom'); ax.tag((chop.x, chop.y, 3.5), 'TRAM AND SHELTER', None, 'metro', 'bottom', True); ax.draw_tags(8, ph - 8, **TG)
    panels.append((ax.img, 'PLACES AT THE STOP', 'A station square: kiosk, shade roof, bicycles, bus bay, trees.'))
    # 4 · fill the gaps
    ax = new(near_lots.buffer(12)); context(ax, False, False, bld_fade=0.3); infill(ax, True); ax.flush(0.2); fin(ax)
    b_ = max(G['infill'], key=lambda b: (b['g'].centroid.distance(corner) < 260) * b['g'].area); ax.tag((b_['g'].centroid.x, b_['g'].centroid.y, 6), 'HOMES · 4–5 FLOORS', None, 'home', 'top')
    ax.ground_text('LOS LLANOS', (441600, 4110560), (441760, 4110602), 24, G6, PAPER, spacing=0.1); ax.draw_tags(8, ph - 8, **TG)
    panels.append((ax.img, 'FILL THE GAPS', '%d empty plots of Los Llanos: homes of 4–5 floors, ≈ %d homes.' % (N['lots_n'], N['infill_homes'])))
    # 5 · grow upward
    adds = [a for a in G['add']]; best = max(adds, key=lambda a: sum(b['g'].area * b['add'] for b in adds if b['g'].centroid.distance(a['g'].centroid) < 60))
    ax = new(best['g'].centroid.buffer(64), pad=40); context(ax, True, False); upward(ax, True); ax.flush(0.2); d = fin(ax)
    V = ax.view(0)
    for a in adds:
        c = a['g'].centroid
        if V.contains(c) and a['g'].area > 60:
            x, y = ax.Pf(c.x, c.y, (a['lv'] + a['add']) * 3.0); d.text((x, y), '+%d' % a['add'], font=fnt('b', 24), fill=WHITE, anchor='mm', stroke_width=5, stroke_fill=RDK)
    for g, b in D['blds']:
        c = g.centroid
        if V.buffer(-12).contains(c) and (b.get('lv') or 1) >= 3 and g.area > 90:
            x, y = ax.Pf(c.x, c.y, (b.get('lv') or 1) * 3.0); d.text((x, y), '%d fl' % b['lv'], font=fnt('b', 19), fill=G6, anchor='mm', stroke_width=4, stroke_fill=WHITE)
    tb = min([a for a in adds if V.buffer(-30).contains(a['g'].centroid)] or [best], key=lambda a: ax.Pf(a['g'].centroid.x, a['g'].centroid.y, 9)[1]); c = tb['g'].exterior.coords[0]
    ax.tag((c[0], c[1], (tb['lv'] + tb['add']) * 3.0), 'FLOORS ADDED', 'up to the street\'s own height', 'up', 'top'); ax.draw_tags(8, ph - 8, **TG)
    panels.append((ax.img, 'GROW UPWARD', 'Low homes near the stops add 1–2 floors: %d buildings, +%s m².' % (N['add_n'], f"{N['add_m2']:,.0f}")))
    # 6 · a school by the park
    sp = G['school_plot']; ax = new(sp.buffer(34), pad=34); context(ax, True, False, bld_fade=0.2); school(ax, True)
    for g, nm in D['parks']:
        if g.distance(sp) < 60:
            for x, y in rand_in(g, int(g.area / 190), 21, 3): ax.tree(x, y, rng.uniform(2.4, 3.2), TREE_TONE)
    ax.flush(0.2); c = sp.centroid
    for a_ in (150, 200, 250, 20):
        p0 = (c.x + 105 * math.cos(math.radians(a_)), c.y + 105 * math.sin(math.radians(a_))); p1 = (c.x + 52 * math.cos(math.radians(a_)), c.y + 52 * math.sin(math.radians(a_)))
        ax.arrow([p0, p1], RED, 5, 13, 0.4, 60, 230, 1.3, 20)
    fin(ax); m_ = G['school'][0]['g'].centroid; ax.tag((m_.x, m_.y, 7.6), 'CLASSROOMS · 2 FLOORS · 7.6 m', None, 'school', 'top', col=BLUE_D if not REDPAL else RDK)
    h_ = G['school'][-1]['g'].centroid; ax.tag((h_.x, h_.y, 6.4), 'HALL · 6.4 m', None, 'school', 'top', col=BLUE_D if not REDPAL else RDK)
    ct = G['school_court'].centroid; ax.tag((ct.x, ct.y, 0), 'COURT AND PLAYGROUND', 'the yard looks at the park', 'tree', 'bottom', col=OLIVE_M if not REDPAL else RED); ax.draw_tags(8, ph - 8, **TG)
    panels.append((ax.img, 'A SCHOOL BY THE PARK', 'A two-floor school with a hall and a court on the %s m² plot.' % f"{N['school_site_m2']:,.0f}"))
    # 7 · open the corner of the base
    ax = new(unary_union([Q.buffer(24), G['gate']]), pad=30); context(ax, False, False, fence_final=True, bld_fade=0.3); corner_quarter(ax, True); ax.flush(0.2)
    for te in G['axes_te']: ax.arrow([tuple(O + e * te + s * (-44)), tuple(O + e * te + s * 8)], RED, 5, 13, 0.4, 90, 235, 1.3, 20)
    fin(ax); c = G['market'].centroid; ax.tag((c.x, c.y, 5.6), 'MARKET', None, 'market', 'bottom', col=KHAKI if not REDPAL else RED)
    nf = max(lines(G['new_fence']), key=lambda l: l.length); p_ = nf.interpolate(0.3, normalized=True); ax.tag((p_.x, p_.y, 2.4), 'NEW FENCE LINE', None, 'fence', 'bottom', True)
    tw_ = [b for b in G['corner_blocks'] if b['fl'] >= 12]
    if tw_: tb_ = max(tw_, key=lambda b: (b['fl'], b['g'].area)); ax.tag((tb_['g'].centroid.x, tb_['g'].centroid.y, tb_['fl'] * 3.0), 'TOWERS · UP TO 15 FLOORS', None, 'home', 'top')
    for p_ in G.get('public_x', []):
        c_ = p_['g'].centroid; ax.tag((c_.x, c_.y, p_['h']), 'SPORTS CENTRE' if p_['name'] == 'sports' else 'COMMUNITY COMPLEX', None, 'school', 'top' if p_['name'] == 'sports' else 'bottom', col=BLUE_D if not REDPAL else RDK)
    if G.get('shop_axis') is not None and not G['shop_axis'].is_empty:
        p_ = max(lines(G['shop_axis']), key=lambda l: l.length).interpolate(0.5, normalized=True); ax.tag((p_.x, p_.y, 0), 'SHOP STREET', None, 'market', 'top')
    ax.draw_tags(8, ph - 8, **TG)
    panels.append((ax.img, 'OPEN THE CORNER OF THE BASE', 'If it opens: towers to 15 floors, sport, complex, market, shops.'))
    # 8 · home, school, public place
    panels.append((elev_panel(pw, ph), 'HOME · SCHOOL · PUBLIC PLACE', 'Home, school and public place side by side, at one scale.'))
    # the sheet
    ft, fc = fnt('b', 34), fnt('r', 25)
    PH_ = ['A', 'A', 'A', 'B', 'B', 'B', 'C', '']
    for i, (im_, t, cap) in enumerate(panels):
        x = MX + (i % 4) * (pw + GAP); y = TOP + (i // 4) * (rh + GAP)
        sheet.paste(im_, (x, y))
        sd.ellipse([x, y + ph + 22, x + 58, y + ph + 80], fill=DARK); sd.text((x + 29, y + ph + 52), str(i + 1), font=fnt('b', 34), fill=WHITE, anchor='mm')
        sd.text((x + 76, y + ph + 64), t, font=ft, fill=RED if i < 7 else INK, anchor='ls')
        if PH_[i]:
            tw = sd.textlength(t, font=ft); bx = x + 76 + tw + 18
            sd.rounded_rectangle([bx, y + ph + 30, bx + 118, y + ph + 72], radius=8, outline=DARK, width=2); sd.text((bx + 59, y + ph + 52), 'PHASE ' + PH_[i], font=fnt('b', 21), fill=DARK, anchor='mm')
        sd.text((x, y + ph + 118), wrap(sd, cap, fc, pw - 4)[0] if sd.textlength(cap, font=fc) > pw - 4 else cap, font=fc, fill=INK, anchor='ls')
    sd.text((MX, 120), 'A LITTLE OF EVERYTHING', font=fnt('b', 92), fill=RED, anchor='ls')
    sd.text((MX + 4, 176), 'EIGHT STEPS · THE WEST CORNER, LAS GABIAS', font=fnt('b', 30), fill=G5, anchor='ls')
    sd.text((MX + 4, 226), 'A: the stop · B: the plots and the school · C: the corner of the base, if it opens', font=fnt('r', 29), fill=INK, anchor='ls')
    legend(sd, MX + 2330, 226, USE_KEY[:4], 24, 34)
    sd.text((MX, H - 26), 'Catastro (buildings, floors × 3 m, parcels) · OSM · PNOA (IGN) · Junta de Andalucía / AOPJA (metro; the Los Chopos stop\'s position is not published: ±100 m) · RD 118/2019 · proposals, sizes and counts schematic, ours',
            font=fnt('r', 21), fill=G5, anchor='ls')
    sheet.save(OUT, optimize=True); print('written', OUT)
