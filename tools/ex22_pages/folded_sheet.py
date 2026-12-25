"""The folded sheet (47 x 32 cm, 6 x 2 panels a side): what the project has so far, the rest left empty.
python3 folded_sheet.py <images of the InDesign presentation> <folder with L03..L13.html of one_by_one.py> <Hebrew fonts> <Plex fonts> <out>
Images, fonts and outputs stay outside the repo."""
import os, re, subprocess, sys
from PIL import Image, ImageOps
Image.MAX_IMAGE_PIXELS = None
IMG, SEQ, HE, FO, OUT = [os.path.abspath(a) for a in sys.argv[1:6]]
os.makedirs(OUT + '/c', exist_ok=True)
P, H = 470 / 6, 160.0
RED, INK, GREY = '#992B2A', '#1E1B1A', '#6B6662'

def crop(name, box, out, mm):
    im = Image.open(f'{IMG}/{name}').convert('RGBA')
    bg = Image.new('RGBA', im.size, 'white'); bg.alpha_composite(im)
    im = bg.convert('RGB').crop(box) if box else bg.convert('RGB')
    w = round(mm / 25.4 * 300)
    if im.width > w: im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    im.save(f'{OUT}/c/{out}.jpg', quality=93); return f'c/{out}.jpg'

def sq(cx, cy, r): return (cx - r, cy - r, cx + r, cy + r)

# ---- the maps of the proposal: own frame, no box, no words on the small ones
def layer(n, vb, out, px, words):
    t = open(f'{SEQ}/L{n:02d}.html', encoding='utf-8').read()
    w, h = px
    t = t.replace('width="4000" height="2250" viewBox="0 0 4000 2250"', f'width="{w}" height="{h}" viewBox="{vb}"', 1)
    t = t.replace('width:4000px;height:2250px', f'width:{w}px;height:{h}px', 1)
    if not words: t = t.replace('*{margin:0}', '*{margin:0}text{display:none}', 1)
    open(f'{OUT}/{out}.html', 'w', encoding='utf-8').write(t); return (out, w, h)
jobs = [layer(13, '735 300 2010 2010', 'all', (1800, 1800), True)]
MINI = [(3, 'divided'), (4, 'train'), (6, 'park'), (7, 'walk'), (11, 'streets'), (12, 'work')]
jobs += [layer(n, '1020 320 1520 1520', k, (620, 620), False) for n, k in MINI]
open(OUT + '/shot.js', 'w').write("""const {chromium}=require('playwright');(async()=>{const J=%s;const b=await chromium.launch();
await Promise.all(J.map(async([n,w,h])=>{const p=await b.newPage({viewport:{width:w,height:h}});await p.goto('file://%s/'+n+'.html');await p.evaluate(()=>document.fonts.ready);
await p.screenshot({path:'%s/c/'+n+'.jpg',type:'jpeg',quality:94});await p.close()}));await b.close()})()""" % (str([list(j) for j in jobs]), OUT, OUT))
if '--keep' not in sys.argv: subprocess.run(['node', OUT + '/shot.js'], check=True)

# ---- page parts (all in mm)
B = []
def add(s): B.append(s)
def box(x, y, w, h, inner, cls='', st=''): add(f'<div class="{cls}" style="left:{x:.2f}mm;top:{y:.2f}mm;width:{w:.2f}mm;height:{h:.2f}mm;{st}">{inner}</div>')
def pic(src, x, y, w, h, st=''): add(f'<img src="{src}" style="left:{x:.2f}mm;top:{y:.2f}mm;width:{w:.2f}mm;height:{h:.2f}mm;object-fit:cover;{st}">')
def disc(src, cx, cy, d, st=''): pic(src, cx - d / 2, cy - d / 2, d, d, f'border-radius:50%;box-shadow:0 0 0 .25mm {INK};{st}')
def cap(cx, y, w, big, small='', col=INK): box(cx - w / 2, y, w, 9, f'<b style="color:{col}">{big}</b>' + (f'<br><span>{small}</span>' if small else ''), 'cap')
def title(x, y, n, he, en, the, ten, w=P - 10, wide=False):
    add(f'<div class="ti" style="left:{x + 5:.2f}mm;top:{y:.2f}mm;width:{w:.2f}mm"><i>{n}</i><div class="hh"><h2>{en}</h2><h2 class="he">{he}</h2></div></div>')
    if wide: add(f'<div class="tx two" style="left:{x + 5:.2f}mm;top:{y + 14:.2f}mm;width:{w:.2f}mm"><p>{ten}</p><p class="he">{the}</p></div>')
    else: add(f'<div class="tx" style="left:{x + 5:.2f}mm;top:{y + 19:.2f}mm;width:{w:.2f}mm"><p class="he">{the}</p><p>{ten}</p></div>')
def num(x, y, big, small, w=30): box(x, y, w, 14, f'<b>{big}</b><span>{small}</span>', 'num')
def line(x1, y1, x2, y2, col=RED, w=.35): add(f'<svg style="left:0;top:0;width:470mm;height:320mm" viewBox="0 0 470 320"><path d="M{x1} {y1}L{x2} {y2}" stroke="{col}" stroke-width="{w}"/></svg>')

_m = Image.open(f'{IMG}/7.png').convert('RGB'); _m.paste(_m.crop((1230, 900, 1590, 1010)), (1230, 715)); _m.save(f'{OUT}/c/plan.png')   # the plan without its own word
_g = ImageOps.grayscale(_m.crop((100, 60, 2860, 1560))).point(lambda v: 255 - round((255 - v) * .075)); _g.save(f'{OUT}/c/ghost.jpg', quality=92)
def back(): pic('c/ghost.jpg', 0, 0, 470, 320)
PH1, PH2 = (150, 40, 1040, 930), (250, 40, 1050, 840)   # the two photos of the fence

def side_a():
    back()
    # cover: right column, both panels
    im = ImageOps.grayscale(_m.crop((880, 60, 1256, 1590)))
    im = ImageOps.colorize(ImageOps.invert(im).point(lambda v: min(255, round(v * .75))), RED, '#4E1212'); im.save(f'{OUT}/c/cover.jpg', quality=93)
    x = 5 * P
    pic('c/cover.jpg', x, 0, P, 320)
    c = Image.open(f'{IMG}/escudo.png').convert('RGBA'); c.save(f'{OUT}/c/crest.png')
    add(f'<img src="c/crest.png" style="left:{x + P / 2 - 10:.2f}mm;top:22mm;width:20mm">')
    box(x, 60, P, 40, '<h1>GRANADA</h1><p class="sp"><u></u>SPAIN<u></u></p><p>Ahmad Zaid · Yara Bashir</p>', 'cov')
    box(x + 9, 106, P - 18, 44, '<p class="he">בסיס אווירי סגור יושב באמצע הצמיחה הדרומית של גרנדה. איך הוא מעצב את הדרך שבה חמש העיירות סביבו גדלות ומתחברות?</p>'
        "<p>A closed air base sits in the middle of Granada's southern growth. How does it shape the way the five towns around it grow and connect?</p>", 'cvt')
    box(x + 9, 186, P - 18, 40, '<h3 class="he">גרנדה</h3><p class="he">מדינה | ספרד<br>שטח | <bdi>88.02 km²</bdi><br>תושבים | <bdi>233,975 (2025)</bdi><br>צפיפות | <bdi>2,658</bdi> לקמ״ר</p>', 'cvt')
    box(x + 9, 222, P - 18, 40, '<h3>Granada</h3><p>Country | Spain<br>Area | 88.02 km²<br>Residents | 233,975 (2025)<br>Density | 2,658 per km²</p>', 'cvt')
    box(x + 9, 288, P - 18, 20, '<p>Studio: Urban Transformation as a Regional Laboratory<br>2026–2027</p>', 'cvt')
    # 01 where
    title(0, 8, '01', 'איפה', 'Where', 'גרנדה יושבת בדרום ספרד, למרגלות הרי הסיירה נבדה.', 'Granada sits in the south of Spain, at the foot of the Sierra Nevada.')
    a = [(27, 71, crop('3.png', sq(1420, 760, 730), 'spain', 44)), (51, 104, crop('4.png', sq(1520, 800, 740), 'prov', 44)), (27, 137, crop('7.png', sq(1390, 760, 640), 'mun', 44))]
    for (cx, cy, s), n in zip(a, ['Spain', 'Province', 'Municipality']): disc(s, cx, cy, 40)
    line(35, 83.4, 43.5, 85.5); line(42.2, 111, 34, 118.6)
    cap(57, 62, 20, 'Spain'); cap(19, 102, 24, 'Province'); cap(57, 140, 20, 'City')
    # 02 growth
    title(P, 8, '02', 'העיר גדלה', 'The city grew', 'עד 1956 העיר נשארה קטנה. משנות השבעים היא גדלה צפונה ודרומה, עד שהגיעה לעיירות של הווגה.',
          'Until 1956 the city stayed small. From the 1970s it spread north and south, until it reached the towns of the Vega.', 2 * P - 10, True)
    for j, (n, yr, km) in enumerate([('39', '1932', '3'), ('40', '1956', '4'), ('41', '1975', '9'), ('42', '1990', '11'), ('43', '2000', '15'), ('44', '2020', '19')]):
        cx, cy = P + 5 + 24.4 + (j % 3) * 48.9, 65 + (j // 3) * 57
        disc(crop(n + '.png', sq(1470, 790, 640), 'g' + yr, 46), cx, cy, 43); cap(cx, cy + 22.6, 46, yr, f'≈ {km} km²', RED)
    # 03 people
    title(3 * P, 8, '03', 'האנשים עוברים דרומה', 'People move south', 'בעשר שנים גרנדה איבדה תושבים, ועיירות הדרום גדלו.', 'In ten years Granada lost residents while the southern towns grew.', 2 * P - 10, True)
    num(3 * P + 5, 38, '−0.8 %', 'residents of Granada<br>2015 → 2025', 45); num(3 * P + 52, 38, '+15.3 %', 'residents of the five towns<br>2015 → 2025', 45); num(3 * P + 101, 38, '91,476', 'live in the five towns<br>38,607 in 1996', 45)
    pic(crop('64.png', (640, 500, 2350, 1550), 'south', 147), 3 * P + 5, 59, 146.7, 90)
    box(3 * P + 3, 150, 110, 6, ''.join(f'<span><em style="background:{c}"></em>{t}</span>' for c, t in [('#CACACA', 'fewer'), ('#F0DFDF', '0–5 %'), ('#DBB6B6', '5–10 %'), ('#BF7777', '10–15 %'), (RED, '15–20 %'), ('#641919', '20 % and more')]), 'leg')
    # 04 the base
    title(0, 168, '04', 'הבסיס באמצע', 'The base in the middle', 'הבסיס סגור מאז 1922. חמש העיירות גדלו סביבו עד שהגיעו לגדר.', 'The base has been closed since 1922. The five towns grew around it until they reached the fence.')
    disc(crop('168.png', (330, 25, 1180, 875), 'planes', 32), 21, 236, 31); disc(crop('164.png', (250, 40, 1190, 980), 'aerial', 32), 57, 236, 31)
    cap(21, 253, 34, 'The hangar'); cap(57, 253, 34, 'From the air')
    pic(crop('174.png', (400, 20, 2560, 1510), 'five', 150), P + 2, 168, 146, 101)
    # 05 the fence
    title(3 * P, 168, '05', 'גדר בין העיירות', 'A fence between the towns', 'שלושה עשר רחובות נגמרים בגדר. מי שהולך מצ׳וריאנה לאלהנדין חייב להקיף את הבסיס.', 'Thirteen streets end at the fence. Anyone walking from Churriana to Alhendín has to go around.')
    num(3 * P + 5, 226, '13', 'streets end<br>at the fence', 32); num(3 * P + 40, 226, '8.7 km', 'of fence', 32); num(3 * P + 5, 248, '3.71 km²', 'area of the base', 34); num(3 * P + 40, 248, '42 %', 'of the fence runs<br>along houses', 34)
    pic(crop('184.png', (1000, 350, 2200, 1440), 'dead', 76), 4 * P + 2, 168, 73, 66.3)
    disc(crop('183.png', PH2, 'path', 26), 4 * P + 58, 254, 26)
    disc(crop('180.png', PH1, 'fence', 26), 4 * P + 24, 254, 26)
    # section along the bottom
    im = Image.open(f'{IMG}/189.png'); k = im.width / 2000
    pic(crop('189.png', (round(55 * k), round(42 * k), round(1945 * k), round(168 * k)), 'sec', 382), 5, 283, 381.7, 25.4)
    box(5, 276, 200, 6, '<b>Churriana de la Vega — air base — Alhendín</b>', 'cap', 'text-align:left')
    box(5, 309, 70, 6, f'<svg viewBox="0 0 70 6" style="position:static;width:70mm;height:6mm"><path d="M0 1.5h37.2" stroke="{INK}" stroke-width="1"/><text x="38.5" y="2.7" font-size="2.6">500 m</text></svg>')

ALT = [('289', 'רשויות', 'Municipalities', 'A shared civic centre for the five towns', [(24.4, '#4F6C80', 'Public facilities'), (22.2, '#A9BECA', 'Housing'), (20.3, '#74332B', 'Employment')]),
       ('290', 'תושבים', 'Residents', 'Homes and a central park for the people of the five towns', [(35.3, '#A9BECA', 'Housing'), (16.0, '#A3914B', 'Parks'), (13.0, '#74332B', 'Workshops')]),
       ('291', 'חקלאים', 'Farmers', 'The Vega comes back: farmland, food and a farming quarter', [(36.0, '#BDAD60', 'Farmland'), (25.2, '#4F6C80', 'Farm school, facilities'), (11.8, '#A3914B', 'Parks')]),
       ('292', 'יזמים', 'Investors', 'A new town quarter by the train: flats, offices and shops', [(41.2, '#A9BECA', 'Housing'), (19.6, RED, 'Shopping street'), (12.0, '#74332B', 'Business park')])]

def side_b():
    back()
    title(0, 8, '06', 'חמש קריאות של המקום', 'Five readings of the place', 'תחבורה, צמיחה, כלכלה, סביבה ומגבלות הטיסה. כל נושא מכתיב מה אפשר לבנות סביב הבסיס.',
          'Transport, growth, economy, environment and flight limits. Each one decides what can be built around the base.', 2 * P - 10, True)
    five = [('214', 'Transportation', '#4F6C80'), ('234', 'Urban growth', '#7F9DAD'), ('251', 'Economy', '#6B5C2E'), ('268', 'Environment', '#A3914B'), ('285', 'Flight limits', '#2F3A44')]
    for j, (n, t, c) in enumerate(five):
        cx, cy = (5 + 24.4 + j * 48.9, 65) if j < 3 else (5 + 48.9 + (j - 3) * 48.9, 122)
        disc(crop(n + '.png', sq(1500, 770, 740), 'five' + n, 46), cx, cy, 43); cap(cx, cy + 22.6, 46, t, '', c)
    title(2 * P, 8, '07', 'ארבע חלופות', 'Four alternatives', 'אותה קרקע, ארבע קבוצות. כל חלופה מתחילה מהצורך של קבוצה אחת.', 'The same land, four groups. Each alternative starts from what one group needs.', 4 * P - 10, True)
    for j, (n, he, en, t, u) in enumerate(ALT):
        x = (2 + j) * P + 4
        pic(crop(n + '.png', (150, 120, 1250, 1190), 'alt' + n, 71), x, 40, 70.3, 68.4)
        box(x, 111, 70.3, 12, f'<div class="hh"><h3>{en}</h3><h3 class="he">{he}</h3></div><p>{t}</p>', 'alt')
        w = 0; s = ''
        for v, c, l in u:
            s += f'<div class="bar"><em style="width:{v * .9:.1f}mm;background:{c}"></em><b>{v:.0f} %</b><span>{l}</span></div>'
        box(x, 127, 70.3, 24, s, 'bars')
    title(0, 168, '08', 'חצי מהבסיס נפתח', 'Half of the base opens', 'המסלול נשאר פעיל. החלק המערבי נפתח: רכבת חדשה, פארק לאורך הנהר, רחובות שממשיכים את צ׳וריאנה ורצועת משרדים ומסחר.',
          'The runway stays in use. The western part opens: a new train, a park along the river, streets that continue Churriana, and a strip of offices and shops.', 2 * P - 10, True)
    tx = [('divided', 'Base divided', '2.17 km² open, 1.54 km² stay', RED), ('train', 'New train', 'around the base', '#2F5D7C'), ('park', 'River park', '0.29 km²', '#5F6B2E'), ('walk', 'Walk and bike', 'along the river', '#4F7A28'), ('streets', 'New streets', 'joined to three streets today', RED), ('work', 'Offices and shops', 'beside the train', '#6B5B95')]
    for j, (k, t, s, c) in enumerate(tx):
        cx, cy = 5 + 24.4 + (j % 3) * 48.9, 226 + (j // 3) * 56
        disc(f'c/{k}.jpg', cx, cy, 42); cap(cx, cy + 22.2, 49, t, s, c)
    pic('c/all.jpg', 2 * P + 2, 168, 146, 146)
    items = [(RED, 'New street'), ('#E08A1E', 'Street we join'), ('#2F5D7C', 'New train'), ('#4F7A28', 'Walk and bike'), ('#B4C274', 'River park'), ('#6B5B95', 'Offices, shops')]
    box(2 * P + 2, 285, 34, 29, ''.join(f'<div><em style="background:{c}"></em>{t}</div>' for c, t in items), 'leg col')
    box(2 * P + 118, 306, 28, 6, f'<svg viewBox="0 0 28 6" style="position:static;width:28mm;height:6mm"><path d="M0 4.6h{500 * K_ALL:.2f}" stroke="{INK}" stroke-width=".8"/><text x="0" y="3" font-size="2.6">500 m</text></svg>')

K_ALL = .44 * 146 / 2010                       # mm a metre on the big map (one_by_one draws .44 px a metre)
CSS = """@font-face{font-family:Plex;font-weight:400;src:url(file://%s/IBMPlexSans-Regular.ttf)}@font-face{font-family:Plex;font-weight:600;src:url(file://%s/IBMPlexSans-SemiBold.ttf)}
@font-face{font-family:PlexHe;font-weight:400;src:url(file://%s/ibm-plex-sans-hebrew-hebrew-400-normal.woff)}@font-face{font-family:PlexHe;font-weight:600;src:url(file://%s/ibm-plex-sans-hebrew-hebrew-600-normal.woff)}
@page{size:470mm 320mm;margin:0}*{margin:0;padding:0;box-sizing:border-box}body{width:470mm;font:400 7.4pt/1.42 Plex,PlexHe;color:#1E1B1A;background:#fff;-webkit-print-color-adjust:exact}
.s{position:relative;width:470mm;height:320mm;overflow:hidden;break-after:page}.s>*{position:absolute}b,h1,h2,h3{font-weight:600}
.he{direction:rtl;text-align:right}.hh{display:flex;justify-content:space-between;align-items:baseline;gap:4mm}.ti i{font:600 9pt/1 Plex;color:#992B2A;display:block;margin-bottom:1.2mm}
h2{font-size:12.5pt;line-height:1.15}h3{font-size:10pt}.tx p{margin-bottom:1.6mm}.two{display:grid;grid-template-columns:1fr 1fr;gap:8mm}
.cap{text-align:center;font-size:7pt;line-height:1.3}.cap b{font-size:8pt}.num b{display:block;font-size:17pt;line-height:1;color:#992B2A;margin-bottom:.8mm}.num span{font-size:7pt;line-height:1.3;display:block}
.leg{font-size:6.6pt;display:flex;gap:3mm;padding:1.4mm 2mm;align-items:center;white-space:nowrap}.leg em{display:inline-block;width:4mm;height:2.4mm;margin-right:1.2mm;vertical-align:-.2mm}.leg.col{display:block;background:#fffe;line-height:1.7}
.cov{color:#fff;text-align:center;font-size:8pt}.cov h1{font-size:29pt;letter-spacing:.04em;line-height:1.1}.sp{display:flex;align-items:center;justify-content:center;gap:3mm;font-size:11pt;margin:1mm 0 2.5mm}.sp u{width:15mm;height:.4mm;background:#fff}
.cvt{color:#fff;font-size:7.6pt;line-height:1.45}.cvt p+p{margin-top:2.5mm}.alt p{font-size:7.4pt;color:#4b4643}.bar{display:flex;align-items:center;height:5mm;font-size:7pt}.bar em{height:3.4mm;margin-right:1.5mm}.bar b{margin-right:1.4mm}svg text{font-family:Plex;fill:#1E1B1A}""" % (FO, FO, HE, HE)
side_a(); A = ''.join(B); B.clear(); side_b(); Bb = ''.join(B)
open(OUT + '/sheet.html', 'w', encoding='utf-8').write(f'<!doctype html><meta charset="utf-8"><style>{CSS}</style><div class="s">{A}</div><div class="s">{Bb}</div>')
open(OUT + '/pdf.js', 'w').write("""const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://%s/sheet.html');await p.evaluate(()=>document.fonts.ready);
await p.pdf({path:'%s/folded_sheet.pdf',width:'470mm',height:'320mm',printBackground:true});await b.close()})()""" % (OUT, OUT))
subprocess.run(['node', OUT + '/pdf.js'], check=True)
