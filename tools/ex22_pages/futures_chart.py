"""Unit 03 · two presentation diagrams after slides the owner sent (30 Dec 2026: the look only, own content, our colours).
1  The planning principles of alternative 1 as a tree: urban skeleton, then built space and open space.
2  The four whole-base alternatives on one scale of five agendas: what leads each one (left), how far it takes each agenda, its name (right).
Pages, 1920 x 1080 px each: the tree, the empty scale, one page for each alternative (with its measured values), all four together.

The values were measured on 29 Dec 2026 on the zone shapes of each alternative (alternative 1: the model written by town_3d.py; 2, 3 and 4: the
shapes dumped by skeleton_streets.py, skeleton_centres.py and skeleton_compact.py; those dumps are not in the repo): km2 of fields, of park
(gardens and green walks), of work (offices + labs), of homes (homes + student homes), and the share of the homes ground (without student
homes) within 400 m, straight line, of one of the three stops of the main street.
A level is the value as a share of the highest of the four: ++ 90 % and more, + 75 %, +- 60 %, - 45 %, -- less (LEVELS below).
The short names of the alternatives and of what leads each one are a proposal, not yet approved by the owner.

With the word "our" after the file name: three pages for the team's own alternative (30 Dec 2026, the plan of their Rhino model and land-use map):
its principles as a tree (only what that map and model show), its line on the agendas, and the same beside the four earlier alternatives.
Its values are those printed by layers_stack_model.py: the model's blocks do not include their streets, so every piece of ground of the base
is counted with the nearest use, the main street with the blocks along it (the zone shapes of the four others run on under their streets); work = offices and public services,
homes = homes + shops below homes; only the three stops of the main street count (the light rail has none on the map). The highest values stay those of the four, so their levels do not move.
Usage: FONT_DIR=.. futures_chart.py OUT_HTML [our]      then print the HTML with a 1920 x 1080 px page"""
import sys, os, base64, html
from PIL import ImageFont
FD = os.environ['FONT_DIR']; WHICH = (sys.argv + [''])[2]; W, H = 1920, 1080; RED, GREY, PALE = '#992B2A', '#7A6A62', '#F4E7E3'
FILES = {400: 'Regular', 600: 'SemiBold'}; ff = ''.join("@font-face{font-family:Plex;font-weight:%d;src:url(data:font/ttf;base64,%s)}" % (w, base64.b64encode(open('%s/IBMPlexSans-%s.ttf' % (FD, n), 'rb').read()).decode()) for w, n in FILES.items())
_f = {}
def wd(s, size, weight=400):                                                  # the real width of a word in our font
    f = _f.setdefault(weight, ImageFont.truetype('%s/IBMPlexSans-%s.ttf' % (FD, FILES[weight]), 200)); return f.getlength(s) * size / 200
esc = lambda s: html.escape(s, quote=False)
def T(x, y, s, size, c=RED, weight=400, anchor='start', extra=''): return '<text x="%.1f" y="%.1f" font-size="%s" font-weight="%s" fill="%s" text-anchor="%s" %s>%s</text>' % (x, y, size, weight, c, anchor, extra, esc(s))
def frame(bold, rest, sub):                                                   # the white page with its title bar and one line under it
    o = ['<rect width="%d" height="%d" fill="#fff"/>' % (W, H), '<rect x="120" y="74" width="%.1f" height="62" fill="%s"/>' % (wd(bold, 38, 600) + (wd(rest, 38) + 11 if rest else 0) + 44, RED)]
    o.append('<text x="142" y="118" font-size="38" fill="#fff"><tspan font-weight="600">%s</tspan>%s</text>' % (esc(bold), '<tspan font-weight="400" dx="11">%s</tspan>' % esc(rest) if rest else ''))
    return o + [T(120, 190, sub, 31, RED, 600)]
# ---- 1  the tree
TREE = ('Urban skeleton', [('1.1', 'Main street with train'), ('1.2', 'Three cross streets'), ('1.3', 'Green walks and water canals')],
        [('Built space', [('2.1', 'The old base stays, public'), ('2.2', 'High at the stops, low by the towns'), ('2.3', 'Shops and cafés on the ground floor'), ('2.4', 'Big work buildings, small homes')]),
         ('Open space', [('3.1', 'A square at every stop'), ('3.2', 'Brick lanes without cars'), ('3.3', 'Fields and greenhouses'), ('3.4', 'Park and river park')])])
TREE_OUR = ('Urban skeleton', [('1.1', 'Main street with rail'), ('1.2', 'Two cross streets'), ('1.3', 'Light rail along the edge')],
            [('Built space', [('2.1', 'The old base stays, with new uses'), ('2.2', 'Homes from Churriana to the long cross street'), ('2.3', 'Shops below the homes at the light rail'), ('2.4', 'Offices along the main street'), ('2.5', 'A farming school with test fields')]),
             ('Open space', [('3.1', 'A square with theatre and market'), ('3.2', 'A park among the homes'), ('3.3', 'Green walks without cars'), ('3.4', 'Fields with water canals and a pool'), ('3.5', 'River park')])])
def block(cx, y, title, items):                                               # a name with its numbered lines, set from one left edge and centred on cx
    w = max([wd(title, 46, 600)] + [74 + wd(t, 32) for n, t in items]); x = cx - w / 2; s = T(x, y, title, 46, RED, 600)
    return s + ''.join(T(x, y + 62 + 50 * i, n, 32, RED, 600) + T(x + 74, y + 62 + 50 * i, t, 32) for i, (n, t) in enumerate(items))
def tree(sub='Alternative 1: Fields and labs', tr=TREE):
    o = frame('Planning principles', '', sub); xa, xb, yr = 540, 1400, 320 if max(len(it) for t, it in tr[2]) < 5 else 300
    o.append(block(960, yr, tr[0], tr[1])); y1 = yr + 62 + 50 * (len(tr[1]) - 1) + 34; y2 = y1 + 44; y3 = y2 + 70
    o.append('<path d="M960 %dV%dM%d %dV%dH%dV%d" fill="none" stroke="%s" stroke-width="6" stroke-linejoin="miter"/>' % (y1, y2, xa, y3, y2, xb, y3, RED))
    return o + [block(x, y3 + 66, t, it) for x, (t, it) in zip((xa, xb), tr[2])]
# ---- 2  the alternatives on the scale of agendas
AG = [('Fields', 'km²', ('ground for fields',)), ('Park', 'km²', ('gardens and', 'green walks')), ('Work', 'km²', ('ground for offices', 'and labs')), ('Homes', 'km²', ('ground for homes', 'and student homes')),
      ('Homes near a stop', '%', ('homes within 400 m of a', 'stop on the main street'))]
ALT = [('Alternative 1', 'Fields and labs', 'Farm research', 'Test fields with labs along the main street, homes on the town edges.', '#6B7A33', (1.5423, .6260, .6247, .5922, 14.53)),
       ('Alternative 2', 'The streets go on', 'Streets of the towns', 'Nine streets and walks of today go on into the base; the areas are what they cut out.', '#D9772B', (1.4359, .6167, .7287, .5989, 13.14)),
       ('Alternative 3', 'Centres at the stops', 'The train', 'Offices and shops only round the three stops; the homes go on from the towns towards them.', '#1B3557', (1.3859, .4736, .5046, 1.0166, 48.54)),
       ('Alternative 4', 'The compact town', 'Fields of the Vega', 'Everything new stays in the east; the west and the south stay fields.', '#5F92B5', (1.8338, .4969, .5285, .5216, 49.13))]
OUR = ('Our alternative', 'Town and fields', 'The town edge', 'Homes go on from Churriana and end at one long cross street; beyond the homes, the fields stay.', '#29100C', (1.7588, .2440, .4432, .7615, 8.68))
if WHICH == 'our': ALT.append(OUR)
LEVELS = (.90, .75, .60, .45); SC = ('++', '+', '+−', '−', '−−'); AX = [440 + 262.5 * i for i in range(len(AG))]; LY = [452 + 88 * k for k in range(5)]
top = [max(a[5][i] for a in ALT) for i in range(len(AG))]; LEV = [[sum(a[5][i] / top[i] < t for t in LEVELS) for i in range(len(AG))] for a in ALT]
for a, l in zip(ALT, LEV): print(a[0], [SC[k] for k in l], ['%.0f%%' % (100 * a[5][i] / top[i]) for i in range(len(AG))])
def spread(ys, gap, hi=None):                                                 # move labels apart until none touches the next, keeping them near their places and above hi
    order = sorted(range(len(ys)), key=lambda j: ys[j]); p = [ys[j] for j in order]
    for j in range(1, len(p)): p[j] = max(p[j], p[j - 1] + gap)
    sh = sum(p[j] - ys[order[j]] for j in range(len(p))) / len(p); p = [v - sh for v in p]
    if hi is not None and p and p[-1] > hi:
        p[-1] = hi
        for j in range(len(p) - 2, -1, -1): p[j] = min(p[j], p[j + 1] - gap)
    out = [0] * len(ys)
    for j, k in enumerate(order): out[k] = p[j]
    return out
def chart(show, bold, rest, sub, values=False, caps={}):                      # caps: other words under an agenda, by its number
    o = frame(bold, rest, sub); bw = [wd(n, 27, 600) + 44 for n, u, d in AG]
    o.append(T(AX[0] - bw[0] / 2, 270, 'Agendas', 28) + T(318, 270, 'What leads', 28, RED, 400, 'end'))
    for i, (n, u, d) in enumerate(AG):
        x = AX[i]; o.append('<rect x="%.1f" y="%d" width="40" height="%d" fill="%s"/>' % (x - 20, LY[0] - 46, LY[-1] - LY[0] + 70, PALE))
        o.append('<rect x="%.1f" y="292" width="%.1f" height="54" fill="#fff" stroke="%s" stroke-width="3"/>' % (x - bw[i] / 2, bw[i], RED) + T(x, 329, n, 27, RED, 600, 'middle'))
        o.append('<path d="M%.1f 346V384" stroke="%s" stroke-width="3"/><path d="M%.1f 400l-9 -16h18z" fill="%s"/>' % (x, RED, x, RED) + '<path d="M%.1f %dV%d" stroke="%s" stroke-width="3"/>' % (x, LY[0], LY[-1], RED))
        o += ['<circle cx="%.1f" cy="%d" r="15" fill="#fff" stroke="%s" stroke-width="3"/>' % (x, y, RED) + '<rect x="%.1f" y="%d" width="34" height="27" fill="%s"/>' % (x - 17, y - 43, PALE) + T(x, y - 23, s, 22, RED, 600, 'middle') for y, s in zip(LY, SC)]
        o += [T(x, 884 + 24 * j, t, 19, GREY, 400, 'middle') for j, t in enumerate(caps.get(i, d))]
    off = {}
    for i in range(len(AG)):
        for k in range(5):
            g = sorted([a for a in show if LEV[a][i] == k], key=lambda a: -ALT[a][5][i])      # the higher value sits higher
            for j, a in enumerate(g): off[a, i] = (j - (len(g) - 1) / 2) * 15
    Y = lambda a, i: LY[LEV[a][i]] + off[a, i]; n = len(AG) - 1
    if show:
        pl, pr = spread([Y(a, 0) for a in show], 46), spread([Y(a, n) for a in show], 56, 836)
    for j, a in enumerate(show):                                              # the lines first, then the dots and the names on top
        c = ALT[a][4]; xr = AX[n] + 96; wn = wd(ALT[a][1], 25, 600) + 36
        o.append('<path d="M330 %.1fL%.1f %.1f" stroke="%s" stroke-width="5" fill="none"/>' % (pl[j], AX[0] - 34, Y(a, 0), c) + '<path d="M%.1f %.1fl-20 -11v22z" fill="%s"/>' % (AX[0] - 16, Y(a, 0), c))
        o.append('<path d="M%s L%.1f %.1f" stroke="%s" stroke-width="5" fill="none" stroke-linejoin="round"/>' % (' L'.join('%.1f %.1f' % (AX[i], Y(a, i)) for i in range(len(AG))), xr, pr[j], c))
        o.append(T(318, pl[j] + 9, ALT[a][2], 26, c, 600, 'end') + '<rect x="%.1f" y="%.1f" width="%.1f" height="44" fill="%s"/>' % (xr, pr[j] - 22, wn, c) + T(xr + 18, pr[j] + 9, ALT[a][1], 25, '#fff', 600))
    for a in show: o += ['<circle cx="%.1f" cy="%.1f" r="12" fill="%s" stroke="#fff" stroke-width="2"/>' % (AX[i], Y(a, i), ALT[a][4]) for i in range(len(AG))]
    if values and len(show) == 1:
        a = show[0]; o += [T(AX[i], 852, ('%.0f %%' % v) if AG[i][1] == '%' else '%.2f %s' % (v, AG[i][1]), 27, ALT[a][4], 600, 'middle') for i, v in enumerate(ALT[a][5])]
    o.append(T(120, 1022, 'Levels: the value as a share of the highest among the %s alternatives:  ++ 90 %% and more  ·  + from 75 %%  ·  +− from 60 %%  ·  − from 45 %%  ·  −− less than 45 %%' % {4: 'four', 5: 'five'}[len(ALT)], 19, GREY))
    return o
ALL = 'Four alternatives for the air base of Armilla'; SUB = 'What leads each one, and how far it takes each agenda'
pages = [tree(), chart([], ALL, '', SUB)] + [chart([a], ALT[a][0] + ':', ALT[a][1], ALT[a][3], True) for a in range(len(ALT))] + [chart(list(range(len(ALT))), ALL, '', SUB)]
if WHICH == 'our':                                                            # this plan has no labs and no student homes: its own words under the scales, wider words where all five stand
    pages = [tree('Our alternative: ' + OUR[1], TREE_OUR), chart([4], 'Our alternative:', OUR[1], OUR[3], True, {1: ('gardens and green walks,', 'without the river park'), 2: ('ground for offices', 'and public services'), 3: ('ground for homes,', 'also above shops')}),
             chart(list(range(5)), 'Our alternative beside the four earlier ones', '', SUB, caps={3: ('ground for homes,', 'also above shops')})]
open(sys.argv[1], 'w').write('<!doctype html><meta charset="utf-8"><style>%s@page{size:%dpx %dpx;margin:0}body{margin:0}svg{display:block;width:%dpx;height:%dpx;font-family:Plex;page-break-after:always}svg:last-child{page-break-after:auto}</style>%s'
                             % (ff, W, H, W, H, ''.join('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d">%s</svg>' % (W, H, ''.join(p)) for p in pages)))
