"""Exercise 2.2 · the west corner: the five group plans side by side — what each group does with each piece of the site, and the
numbers computed from each plan (areas in m², homes, walks along the network, crossings). Reads the five PNGs + JSONs written by
west_group_plan.py. Usage: python3 tools/ex22_pages/west_groups_board.py <dir with farmers.png … defence.json> <out.png>   env FONT_DIR
Not part of the site or of the tests."""
import os, sys, json, math
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from axo import fnt, mix, PAPER, RED, RDK, INK, DARK, WHITE, G2, G3, G5, G6, BLUE_D, OLIVE_M, RTINT, BLUSH
DIR, OUT = sys.argv[1:3]
GR = ['farmers', 'residents', 'municipality', 'investor', 'defence']
NAME = {'farmers': 'FARMERS', 'residents': 'RESIDENTS', 'municipality': 'MUNICIPALITY', 'investor': 'INVESTOR', 'defence': 'DEFENCE'}
ACC = {'farmers': OLIVE_M, 'residents': RED, 'municipality': BLUE_D, 'investor': RDK, 'defence': (83, 70, 28)}
J = {g: json.load(open(os.path.join(DIR, g + '.json'))) for g in GR}
W, H = 3840, 2160; img = Image.new('RGB', (W, H), PAPER); d = ImageDraw.Draw(img)
d.text((70, 110), 'ONE CORNER, FIVE OWNERS', font=fnt('b', 92), fill=RED, anchor='ls')
d.text((74, 166), 'THE SAME SITE AS EACH GROUP WOULD SHAPE IT · WHAT EACH DOES WITH EVERY PIECE · NUMBERS COMPUTED FROM THE PLANS (m²)', font=fnt('b', 30), fill=G5, anchor='ls')
x0, cw, lw = 70, 700, 0; X = lambda i: 70 + 220 + i * 690
# thumbnails (the map part of each sheet)
for i, g in enumerate(GR):
    im = Image.open(os.path.join(DIR, g + '.png')).crop((520, 380, 3500, 1660)); im = im.resize((660, int(660 * im.height / im.width)), Image.LANCZOS)
    img.paste(im, (X(i), 250)); d.rectangle([X(i), 250, X(i) + 660, 250 + im.height], outline=G3, width=2)
    d.rectangle([X(i), 220, X(i) + 660, 250], fill=ACC[g]); d.text((X(i) + 14, 236), NAME[g], font=fnt('b', 26), fill=WHITE, anchor='lm')
y = 250 + 284 + 70
PIECES = [('Station plot · 2,300 m²\nrural land', ['market stalls\n(no building)', 'station square', 'station square', '5 floors + shops\n(plan change)', 'left empty']),
          ('School plot · 8,860 m²\nurban land', ['left as it is', 'school, 2 floors', 'school, 2 floors', 'flats, 4 floors\n(no school)', 'left empty']),
          ('122 empty plots · 72,400 m²\n87 % urban, 13 % PP-6', ['left as they are', '2-floor houses', 'detached houses\nas zoned', 'rows, +1 floor', 'left empty']),
          ('96 low homes near the stops', ['as they are', 'as they are', 'as they are', '+1–2 floors added', 'as they are']),
          ('Corner of the base · 93,940 m²\nDefence land', ['fields, allotments,\nolive grove, one shed', 'park, pitch, courts,\nplayground', 'park, sports hall,\nhealth centre, homes on road', 'new quarter,\n4–5 floors', 'kept empty,\nsecurity band']),
          ('POTAUG 4.27 for the corner\nhomes, services, facilities', ['against it', 'against it', 'follows it', 'follows it', 'not yet: 4.30\n(farming only)']),
          ('Fence', ['becomes a farm track', 'becomes a path', 'moved back', 'moved back', 'kept + inner fence'])]
def f(v): return f"{int(round(v, -1)):,}"
NUM = [('Homes (estimate)', lambda j: '≈ %d' % j['homes'] if j['homes'] else '—'),
       ('Floor area of homes', lambda j: f(j['gfa_homes']) + ' m²' if j['gfa_homes'] else '—'),
       ('Green (park, sport, buffer)', lambda j: f(j['green']) + ' m²' if j['green'] else '—'),
       ('Fields and orchard', lambda j: f(j['farm']) + ' m²' if j['farm'] else '—'),
       ('Public / farm buildings (floor area)', lambda j: f(j['pub_gfa']) + ' m²' if j['pub_gfa'] else '—'),
       ('New streets (10 m)', lambda j: f(j['new_streets_m']) + ' m' if j['new_streets_m'] else '—'),
       ('Crossings on main roads', lambda j: str(j['crossings'])),
       ('Walk, corner → stop', lambda j: '%s m · %d min' % (f(j['walks'].get('the corner', 0)), math.ceil(j['walks'].get('the corner', 0) / 80))),
       ('Walk, middle of corner → stop', lambda j: ('%s m · %d min' % (f(j['walks']['the middle of the corner']), math.ceil(j['walks']['the middle of the corner'] / 80))) if 'the middle of the corner' in j['walks'] else 'closed')]
d.text((70, y), 'WHAT EACH DOES WITH EACH PIECE', font=fnt('b', 32), fill=RED, anchor='ls'); y += 24
for k, (piece, cells) in enumerate(PIECES):
    rh = 76;
    if k % 2 == 0: d.rectangle([60, y, W - 60, y + rh], fill=(240, 238, 235))
    for li, t in enumerate(piece.split('\n')): d.text((74, y + 38 + li * 34), t, font=fnt('b' if li == 0 else 'r', 28 if li == 0 else 24), fill=INK if li == 0 else G6, anchor='ls')
    for i, c in enumerate(cells):
        bad = 'plan change' in c or 'no school' in c or 'against' in c
        for li, t in enumerate(c.split('\n')): d.text((X(i) + 230, y + 38 + li * 34), t, font=fnt('b' if bad else 'r', 28), fill=RED if bad else INK, anchor='ls')
    y += rh
y += 60; d.text((70, y), 'NUMBERS, COMPUTED FROM EACH PLAN', font=fnt('b', 32), fill=RED, anchor='ls'); y += 24
for k, (lab, fn) in enumerate(NUM):
    rh = 56
    if k % 2 == 0: d.rectangle([60, y, W - 60, y + rh], fill=(240, 238, 235))
    d.text((74, y + 38), lab, font=fnt('r', 28), fill=INK, anchor='ls')
    for i, g in enumerate(GR): d.text((X(i) + 230, y + 38), fn(J[g]), font=fnt('b', 29), fill=INK, anchor='ls')
    y += rh
d.text((70, H - 30), 'Walks along the OSM network plus each plan\'s own streets and paths, to the nearer of Los Chopos (position approx.) and the Las Gabias terminus, 80 m a minute · homes: houses counted, flats 90 m² of 85 % of floor area, added floors 110 m² · shapes schematic, ours · the corner is Defence land: every plan but Defence\'s assumes it is released',
       font=fnt('r', 20), fill=G5, anchor='ls')
img.save(OUT, optimize=True); print('written', OUT, y)
