"""Presentation · "Granada 2076": the board that explains all the categories together (owner, 30 Nov 2026: "at the end, something
that explains all the categories together"). 16:9, white, studio red, IBM Plex Sans. Five columns as the research checklist
(01 transport … 05 air base); in each, what is planned, its legal status (in force / under construction / proposal / announced /
nothing), the key figures and the source. Every statement is from the research reports of 30 Nov 2026 (<G>/reports).
Usage: python3 tools/ex22_pages/g2076_board.py <out.png>   env FONT_DIR. Not part of the site or of the tests."""
import os, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _bw
OUT = sys.argv[1]; FD = os.environ.get('FONT_DIR', '')
f = lambda w, p: ImageFont.truetype(os.path.join(FD, {'b': 'IBMPlexSans-SemiBold.ttf', 'r': 'IBMPlexSans-Regular.ttf', 'm': 'IBMPlexSans-Medium.ttf'}[w]) if FD else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', p)
RED = tuple(int(_bw._P['red'][i:i + 2], 16) for i in (1, 3, 5)); INK = (26, 26, 26); GREY = (100, 100, 100); LINE = (210, 210, 210)
W, H = 3840, 2160; im = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(im)
STATUS = {'force': ('IN FORCE', RED, 'white'), 'built': ('BUILT / TESTING', RED, 'white'), 'proc': ('IN PROCESS', (255, 255, 255), RED),
          'prop': ('PROPOSAL', (255, 255, 255), RED), 'none': ('NO PLAN', (235, 235, 235), GREY)}
COLS = [
 ('01', 'TRANSPORT', [
   ('built', 'Metro line 1, southern extension', '4.6 km, 7 stops, Armilla → Churriana → Las Gabias, along the base\'s north edge. €87.4 M (EU Next Generation). Opening "in the coming months".'),
   ('proc', 'VAU-5 bypass', 'A-44 at Las Gabias → Granada, ~1 km NW of the base. Preliminary design; public information ended 21 Jul 2026. Contested.'),
   ('built', 'Cycle-pedestrian ring', '~8.5 km round the base, complete 26 May 2026 (last 3.4 km: Diputación, €1.43 M).'),
   ('none', 'More metro', 'Only a "corridor" Alhendín–Ogíjares–Granada in the transport plan (2025); master plan being drafted.')]),
 ('02', 'HOUSING', [
   ('force', 'Plans in force', 'Ogíjares 1993 · Las Gabias 1997/2009 · Alhendín 2005 · Armilla 2007 (partly) · Churriana 2015.'),
   ('force', 'Growth reserves', 'Las Gabias +5,216 dwellings · Alhendín 12 sectors, 94.7 ha · Churriana 562 + 388 dw. Armilla: growth land refused 2023.'),
   ('prop', 'Ogíjares new PGOM', '6 areas, ~191 ha, ~2,181 dw, PTS extension. Initial approval 2024 and Apr 2026 — not in force.'),
   ('force', 'Population', 'Five towns 91,682 (2025) → 105,109 (2040, IECA): +14.6 %.')]),
 ('03', 'ECONOMY', [
   ('force', 'Health Science Park (PTS)', '8,900 jobs, 130 firms (2024); phase 3 pending; extension proposed in Ogíjares.'),
   ('force', 'Industrial land', 'P.I. Río Dílar, Paseo de la Habana, P.T. San Nicolás; Alhendín IND-01 "ALÍN", 344 ha.'),
   ('force', 'CITAI, Escúzar', '≈393 ha, 10.7 km south: IFMIF-DONES (EU €202 M, 2025), Lidl, Amazon, Knauf.'),
   ('none', 'On the base', 'No employment use planned on the base land.')]),
 ('04', 'ENVIRONMENT', [
   ('force', 'Vega protection', 'POTAUG 1999: exceptional / high productive value; Dílar corridor as metropolitan open space.'),
   ('proc', 'Plan Especial de la Vega', 'Initially approved 2017; not in force.'),
   ('prop', '"Colonia Dávila" park', '10.5 ha asked for a metropolitan park (Diputación, 2024); announced by Churriana (2025). No decision found.'),
   ('built', 'The ring as a green edge', 'The new path follows the Dílar and the fence.')]),
 ('05', 'MILITARY AIR BASE', [
   ('force', 'POTAUG art. 4.27–4.30', 'Aim: dismantle the base; then ONE Plan Especial for the five towns (housing, facilities, services); nothing built meanwhile.'),
   ('force', 'Height limits', 'RD 118/2019 easements; since Ley 8/2025 changed by ministerial order.'),
   ('none', 'Relocation', 'No official plan. Defence is investing (~€13 M, 2026) — the base stays for now.'),
   ('none', 'Town plans', 'No town zones the base; Churriana and Alhendín only restate the POTAUG.')])]
M = 120; d.text((M, 150), 'GRANADA 2076', font=f('b', 96), fill=RED, anchor='ls')
d.text((M, 225), 'What is planned around the Armilla air base — five categories, their legal status, Nov 2026', font=f('r', 46), fill=INK, anchor='ls')
cw = (W - 2 * M) / 5; top = 330
for i, (n, title, items) in enumerate(COLS):
    x = M + i * cw; xr = x + cw - 50
    d.text((x, top + 70), n, font=f('b', 88), fill=RED, anchor='ls'); d.text((x + 140, top + 62), title, font=f('b', 38), fill=INK, anchor='ls')
    d.line([(x, top + 105), (xr, top + 105)], fill=RED, width=5); y = top + 160
    for st, head, body in items:
        lab, bg, fg = STATUS[st]; tw = d.textlength(lab, font=f('b', 28))
        d.rounded_rectangle([x, y - 23, x + tw + 36, y + 25], radius=24, fill=bg, outline=RED if bg == (255, 255, 255) else bg, width=3)
        d.text((x + 18, y + 1), lab, font=f('b', 28), fill=fg, anchor='lm'); y += 70
        d.text((x, y), head, font=f('b', 42), fill=INK, anchor='ls'); y += 58
        line = ''
        for w in body.split():
            if d.textlength((line + ' ' + w).strip(), font=f('r', 35)) > xr - x and line: d.text((x, y), line, font=f('r', 35), fill=(60, 60, 60), anchor='ls'); y += 48; line = w
            else: line = (line + ' ' + w).strip()
        if line: d.text((x, y), line, font=f('r', 35), fill=(60, 60, 60), anchor='ls'); y += 48
        y += 64
    if i: d.line([(x - 25, top), (x - 25, H - 220)], fill=LINE, width=2)
d.line([(M, H - 170), (W - M, H - 170)], fill=LINE, width=2)
d.text((M, H - 110), 'The conflict in one line: the regional plan wants the base dismantled and turned into the five towns\' shared centre; the State keeps it and invests in it; meanwhile every town grows around it.',
       font=f('m', 34), fill=INK, anchor='ls')
d.text((M, H - 55), 'Sources: POTAUG (Decreto 244/1999) · municipal plans (BOJA, BOP Granada) · Diputación de Granada IDE · Junta de Andalucía (metro, VAU-5, PTMAGR) · RD 118/2019, Ley 8/2025 · IECA · BOPA 49/2026 · press (Ideal, Granada Hoy, Ahora Granada)',
       font=f('r', 26), fill=GREY, anchor='ls')
im.save(OUT, optimize=True); print('written', OUT)
