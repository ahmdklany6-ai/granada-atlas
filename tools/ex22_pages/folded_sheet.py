"""The folded sheet of the Granada project, 47 x 32 cm, 6 x 2 panels a side: one layout, written as an InDesign file (IDML), a PDF and an HTML page.
Usage:  python3 folded_sheet.py <package folder>        (the folder that holds Links/ and "Document fonts/")
Change a text, a picture or a position in side_1() / side_2() (all sizes in millimetres from the top left corner) and run it again.
The IDML needs only Python; the PDF also needs node + playwright (without them it is skipped)."""
import json, os, subprocess, sys, zipfile
from xml.sax.saxutils import escape, quoteattr
PK = os.path.abspath(sys.argv[1]); NAME = 'Granada_folded_sheet'; W, H, P = 470.0, 320.0, 470 / 6
RED, INK, BLUE, GREEN, ORANGE, GREY, WHITE = '#992B2A', '#1E1B1A', '#2F5D7C', '#4F7A28', '#E08A1E', '#6B6662', '#FFFFFF'
# paragraph styles: size pt, leading pt, bold, colour, alignment, Hebrew, space after mm
ST = {'Number': (9, 11, 1, RED, 'left', 0, 0), 'Title EN': (12.5, 14.5, 1, INK, 'left', 0, 0), 'Title HE': (12.5, 14.5, 1, INK, 'right', 1, 0),
      'Text EN': (7.6, 10.8, 0, INK, 'left', 0, 1.6), 'Text HE': (7.8, 10.8, 0, INK, 'right', 1, 1.6), 'Map name': (8, 10, 1, INK, 'center', 0, 0), 'Map note': (7, 9, 0, INK, 'center', 0, 0),
      'Figure': (17, 18, 1, RED, 'left', 0, 0), 'Figure note': (7, 9, 0, INK, 'left', 0, 0), 'Key': (6.8, 9, 0, INK, 'left', 0, 0), 'Section label': (7.6, 9, 1, INK, 'center', 0, 0),
      'Cover title': (29, 32, 1, WHITE, 'center', 0, 0), 'Cover country': (11, 13, 0, WHITE, 'center', 0, 0), 'Cover names': (8, 11, 0, WHITE, 'center', 0, 0),
      'Cover text EN': (7.6, 11, 0, WHITE, 'left', 0, 2), 'Cover text HE': (7.8, 11, 0, WHITE, 'right', 1, 2), 'Cover head EN': (10, 13, 1, WHITE, 'left', 0, 0), 'Cover head HE': (10, 13, 1, WHITE, 'right', 1, 0)}
O = []                                                                          # the objects of the side being drawn
def img(f, x, y, w, h, round_=False, line=None, layer='Maps'): O.append(dict(k='img', f=f, x=x, y=y, w=w, h=h, r=round_, s=line, l=layer))
def disc(f, cx, cy, d): img(f, cx - d / 2, cy - d / 2, d, d, True, (INK, .25))
def txt(x, y, w, h, *paras, col=None): h += 2; O.append(dict(k='txt', x=x, y=y, w=w, h=h, p=paras, c=col, l='Text'))          # paras: (style, text); a new line in a text is \n
def rect(x, y, w, h, fill=None, line=None, round_=False): O.append(dict(k='rect', x=x, y=y, w=w, h=h, c=fill, s=line, r=round_, l='Marks'))
def line(x1, y1, x2, y2, col=INK, w=.3): O.append(dict(k='line', x=x1, y=y1, x2=x2, y2=y2, s=(col, w), l='Marks'))
def head(x, y, n, en, he, ten, the, w=P - 10):
    txt(x + 5, y, 20, 5, ('Number', n)); a = w * (.5 if w > 100 else .56); txt(x + 5, y + 5, a, 12, ('Title EN', en)); txt(x + 5 + a, y + 5, w - a, 12, ('Title HE', he))
    if w > 100: b = min(w / 2 - 4, 110); txt(x + 5, y + 14, b, 16, ('Text EN', ten)); txt(x + 5 + w - b, y + 14, b, 16, ('Text HE', the))
    else: txt(x + 5, y + 19, w, 34, ('Text HE', the), ('Text EN', ten))
def cap(cx, y, w, t, note='', col=None): txt(cx - w / 2, y, w, 4, ('Map name', t), col=col); txt(cx - w / 2, y + 3.6, w, 7, ('Map note', note)) if note else None
def fig(x, y, big, note, w=33): txt(x, y, w + 6, 7, ('Figure', big)); txt(x, y + 7, w, 8, ('Figure note', note))
def key(x, y, items, dx=0, dy=4.4, sw=4):
    for n, (c, t, *wd) in enumerate(items):
        a, b = (x + sum(i[2] for i in items[:n]), y) if dx else (x, y + n * dy); rect(a, b, sw, 2.3, c); txt(a + sw + 1.4, b - .55, (wd[0] if wd else 36) - sw - 1.4, 4, ('Key', t))
def scale(x, y, mm, t): rect(x, y, mm, .8, INK); txt(x, y - 4, 20, 4, ('Key', t))

def side_1():
    img('background.jpg', 0, 0, W, H, layer='Background'); c = 5 * P; img('cover.jpg', c, 0, P, H, layer='Background'); img('crest.png', c + P / 2 - 10, 22, 20, 32.9)
    txt(c, 60, P, 13, ('Cover title', 'GRANADA')); txt(c, 73.6, P, 6, ('Cover country', 'SPAIN')); [rect(c + a, 76, 15, .35, WHITE) for a in (15.5, 47.8)]; txt(c, 81, P, 6, ('Cover names', 'Ahmad Zaid · Yara Bashir'))
    txt(c + 9, 106, P - 18, 18, ('Cover text HE', 'בסיס אווירי סגור יושב באמצע הצמיחה הדרומית של גרנדה. איך הוא מעצב את הדרך שבה חמש העיירות סביבו גדלות ומתחברות?'))
    txt(c + 9, 124, P - 18, 20, ('Cover text EN', "A closed air base sits in the middle of Granada's southern growth. How does it shape the way the five towns around it grow and connect?"))
    txt(c + 9, 186, P - 18, 28, ('Cover head HE', 'גרנדה'), ('Cover text HE', 'מדינה | ספרד\nשטח | 88.02 קמ״ר\nתושבים | 233,975 (2025)\nצפיפות | 2,658 לקמ״ר'))
    txt(c + 9, 222, P - 18, 28, ('Cover head EN', 'Granada'), ('Cover text EN', 'Country | Spain\nArea | 88.02 km²\nResidents | 233,975 (2025)\nDensity | 2,658 per km²'))
    txt(c + 9, 288, P - 18, 16, ('Cover text EN', 'Studio: Urban Transformation as a Regional Laboratory\n2026–2027'))
    head(0, 8, '01', 'Where', 'איפה', 'Granada sits in the south of Spain, at the foot of the Sierra Nevada.', 'גרנדה יושבת בדרום ספרד, למרגלות הרי הסיירה נבדה.')
    disc('01_spain.jpg', 27, 71, 40); disc('01_province.jpg', 51, 104, 40); disc('01_city.jpg', 27, 137, 40); line(35, 83.4, 43.5, 85.5, RED, .35); line(42.2, 111, 34, 118.6, RED, .35)
    cap(58, 62, 20, 'Spain'); cap(18, 102, 24, 'Province'); cap(58, 140, 20, 'City')
    head(P, 8, '02', 'The city grew', 'העיר גדלה', 'Until 1956 the city stayed small. From the 1970s it spread north and south, until it reached the towns of the Vega.',
         'עד 1956 העיר נשארה קטנה. משנות השבעים היא גדלה צפונה ודרומה, עד שהגיעה לעיירות של הווגה.', 2 * P - 10)
    for j, (y, km) in enumerate((('1932', 3), ('1956', 4), ('1975', 9), ('1990', 11), ('2000', 15), ('2020', 19))):
        cx, cy = P + 29.4 + j % 3 * 48.9, 65 + j // 3 * 57; disc(f'02_growth_{y}.jpg', cx, cy, 43); cap(cx, cy + 22.6, 46, y, f'≈ {km} km²', RED)
    head(3 * P, 8, '03', 'People move south', 'האנשים עוברים דרומה', 'In ten years Granada lost residents while the southern towns grew.', 'בעשר שנים גרנדה איבדה תושבים, ועיירות הדרום גדלו.', 2 * P - 10)
    fig(3 * P + 5, 38, '−0.8 %', 'residents of Granada\n2015 to 2025', 45); fig(3 * P + 52, 38, '+15.3 %', 'residents of the five towns\n2015 to 2025', 45); fig(3 * P + 101, 38, '91,476', 'live in the five towns\n38,607 in 1996', 45)
    img('03_people_move_south.jpg', 3 * P + 5, 59, 146.7, 90); key(3 * P + 5, 152, [('#CACACA', 'fewer', 17), ('#F0DFDF', '0–5 %', 18), ('#DBB6B6', '5–10 %', 19), ('#BF7777', '10–15 %', 20), (RED, '15–20 %', 20), ('#641919', '20 % and more', 30)], 1)
    head(0, 168, '04', 'The base in the middle', 'הבסיס באמצע', 'The base has been closed since 1922. The five towns grew around it until they reached the fence.', 'הבסיס סגור מאז 1922. חמש העיירות גדלו סביבו עד שהגיעו לגדר.')
    disc('04_hangar.jpg', 21, 236, 31); disc('04_from_the_air.jpg', 57, 236, 31); cap(21, 253, 34, 'The hangar'); cap(57, 253, 34, 'From the air')
    img('04_five_towns.jpg', P + 2, 168, 146, 101)
    head(3 * P, 168, '05', 'A fence between the towns', 'גדר בין העיירות', 'Thirteen streets end at the fence. Anyone walking from Churriana to Alhendín has to go around.', 'שלושה עשר רחובות נגמרים בגדר. מי שהולך מצ׳וריאנה לאלהנדין חייב להקיף את הבסיס.')
    fig(3 * P + 5, 226, '13', 'streets end\nat the fence'); fig(3 * P + 42, 226, '8.7 km', 'of fence'); fig(3 * P + 5, 248, '3.71 km²', 'area of the base'); fig(3 * P + 42, 248, '42 %', 'of the fence runs\nalong houses')
    img('05_dead_ends.jpg', 4 * P + 2, 168, 73, 73 * 1180 / 1100); disc('05_fence.jpg', 4 * P + 22, 260.5, 21); disc('05_path.jpg', 4 * P + 55, 260.5, 21)
    J = json.load(open(PK + '/Links/05_long_section.json')); k = 381.7 / J['w']; hh = J['h'] * k; y0 = 311 - hh; img('05_long_section.jpg', 5, y0, 381.7, hh)
    txt(5, 276, 120, 5, ('Figure note', 'Section, Churriana de la Vega to Alhendín')); X = lambda d: (d * 1.7724 - 80.5) * k; G = lambda d: y0 + J['top'][min(len(J['top']) - 1, int(X(d) / k / 10))] * k
    for d, t, up, col in ((262, 'Churriana de la Vega', 10, INK), (492, 'Fence', 10, RED), (723, 'Air base, closed, 1.5 km', 14, RED), (955, 'Fence', 10, RED), (1140, 'Vega, farmland', 10, GREEN), (1270, 'Orchards', 10, GREEN), (1519, 'Alhendín', 10, INK)):
        x, g = 5 + X(d), G(d); line(x, g - .3, x, g - up, col, .25); rect(x - .8, g - up - .8, 1.6, 1.6, col, round_=True); txt(x - 25, g - up - 5.2, 50, 4, ('Section label', t), col=col)
    for d, t in ((478, 'Road and cycle path'), (985, 'Cycle path, Río Dílar, road')): txt(5 + X(d) - 25, 311.6, 50, 4, ('Map note', t))
    rect(5, 314.4, 500 * 269 / 500 * k, .8, INK); txt(5 + 269 * k + 1.5, 313, 20, 4, ('Key', '500 m'))

def side_2():
    img('background.jpg', 0, 0, W, H, layer='Background')
    head(0, 8, '06', 'Five readings of the place', 'חמש קריאות של המקום', 'Transport, growth, economy, farmland and flight limits. Each one sets what can be built around the base.', 'תחבורה, צמיחה, כלכלה, חקלאות ומגבלות הטיסה. כל נושא קובע מה אפשר לבנות סביב הבסיס.', 2 * P - 10)
    for j, (f, t, n, c) in enumerate((('transport', 'Transport', 'metro today, new line, bus stops, path', BLUE), ('growth', 'Growth', 'land the towns plan to build on', '#4F6C80'), ('economy', 'Economy', 'industry and business land', '#7A6330'), ('farmland', 'Farmland', 'protected land of the Vega', '#857533'), ('flight_limits', 'Flight limits', 'the darker, the lower you can build', '#2F3A44'))):
        cx, cy = (29.4 + j * 48.9, 65) if j < 3 else (53.9 + (j - 3) * 48.9, 124); disc(f'06_{f}.jpg', cx, cy, 43); cap(cx, cy + 22.6, 48.5, t, n, c)
    head(2 * P, 8, '07', 'Half of the base opens', 'חצי מהבסיס נפתח', 'The runway stays in use. The western part opens: a new train, a park along the river, streets that continue Churriana, and a strip of offices and shops.',
         'המסלול נשאר פעיל. החלק המערבי נפתח: רכבת חדשה, פארק לאורך הנהר, רחובות שממשיכים את צ׳וריאנה ורצועת משרדים ומסחר.', 4 * P - 10)
    for n, (a, b) in enumerate((('2.17 km²', 'of the base opens'), ('1.54 km²', 'stay with the runway'), ('0.29 km²', 'new river park'), ('3', 'streets of today go on inside'))): fig(2 * P + 5 + n * 77, 42, a, b, 60)
    for j, (f, t, n, c) in enumerate((('base_divided', 'Base divided', 'opened part, base', RED), ('new_train', 'New train', 'around the base', BLUE), ('river_park', 'River park', 'along the Río Dílar', '#5F6B2E'), ('walk_bike', 'Walk and bike', 'around the base', GREEN), ('new_streets', 'New streets', 'joined to streets of today', RED), ('offices_shops', 'Offices and shops', 'beside the train', '#6B5B95'))):
        cx = 2 * P + 5 + 25 + j * 50.7; disc(f'07_{f}.jpg', cx, 92, 46); cap(cx, 117, 50, t, n, c)
    img('07_all_together.jpg', 5, 164, 3 * P - 10, 151); key(9, 285, [(RED, 'New street'), (ORANGE, 'Street we join'), (BLUE, 'New train'), (GREEN, 'Walk and bike'), ('#B4C274', 'River park'), ('#6B5B95', 'Offices, shops')])
    scale(3 * P - 40, 308, 500 * .44 * 151 / 2010, '500 m')

SIDES = []
for f in (side_1, side_2): O.clear(); f(); SIDES.append(list(O))

# ------------------------------------------------------------------ HTML and PDF
def html():
    o = ['<!doctype html><meta charset="utf-8"><title>Granada, folded sheet</title><style>']
    for fam, f, w in (('Plex', 'IBMPlexSans-Regular', 400), ('Plex', 'IBMPlexSans-SemiBold', 600), ('PlexHe', 'IBMPlexSansHebrew-Regular', 400), ('PlexHe', 'IBMPlexSansHebrew-SemiBold', 600)): o.append('@font-face{font-family:%s;font-weight:%d;src:url("Document fonts/%s.ttf")}' % (fam, w, f))
    o.append('@page{size:470mm 320mm;margin:0}*{margin:0;padding:0;box-sizing:border-box}body{-webkit-print-color-adjust:exact}.s{position:relative;width:470mm;height:320mm;overflow:hidden;break-after:page}.s>*{position:absolute}')
    for n, (z, ld, b, c, al, he, af) in ST.items(): o.append('.%s{font:%d %spt/%spt %s;color:%s;text-align:%s;margin-bottom:%smm;white-space:pre-line%s}' % (n.replace(' ', '-'), 600 if b else 400, z, ld, 'PlexHe,Plex' if he else 'Plex,PlexHe', c, al, af, ';direction:rtl' if he else ''))
    o.append('</style>')
    for S in SIDES:
        o.append('<div class="s">')
        for q in S:
            st = 'left:%.3fmm;top:%.3fmm;width:%.3fmm;height:%.3fmm;' % (q['x'], q['y'], q.get('w', 0), q.get('h', 0)); bd = 'border-radius:50%;' if q.get('r') else ''
            if q['k'] == 'img': o.append('<img src="Links/%s" style="%sobject-fit:cover;%s%s">' % (q['f'], st, bd, 'box-shadow:0 0 0 %smm %s;' % (q['s'][1], q['s'][0]) if q['s'] else ''))
            elif q['k'] == 'rect': o.append('<div style="%s%sbackground:%s"></div>' % (st, bd, q['c']))
            elif q['k'] == 'line': o.append('<svg style="left:0;top:0;width:470mm;height:320mm" viewBox="0 0 470 320"><path d="M%.3f %.3fL%.3f %.3f" stroke="%s" stroke-width="%s"/></svg>' % (q['x'], q['y'], q['x2'], q['y2'], *q['s']))
            else: o.append('<div style="%s">%s</div>' % (st, ''.join('<p class="%s"%s>%s</p>' % (s.replace(' ', '-'), ' style="color:%s"' % q['c'] if q['c'] else '', escape(t)) for s, t in q['p'])))
        o.append('</div>')
    open(f'{PK}/{NAME}.html', 'w', encoding='utf-8').write(''.join(o))
html()
try: subprocess.run(['node', '-e', "const{chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://'+encodeURI(process.argv[1]));await p.evaluate(()=>document.fonts.ready);await p.pdf({path:process.argv[2],width:'470mm',height:'320mm',printBackground:true});await b.close()})()", f'{PK}/{NAME}.html', f'{PK}/{NAME}.pdf'], check=True)
except Exception as e: print('PDF skipped:', e)

# ------------------------------------------------------------------ IDML (InDesign CS4 and later)
from struct import unpack
pt = lambda mm: mm * 72 / 25.4; ns = 'xmlns:idPkg="http://ns.adobe.com/AdobeInDesign/idml/1.0/packaging" DOMVersion="7.5"'; HD = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
def dims(f):
    b = open(f'{PK}/Links/{f}', 'rb').read()
    if b[:4] == b'\x89PNG': return unpack('>II', b[16:24])
    i = 2
    while True:
        n, = unpack('>H', b[i + 2:i + 4])
        if b[i + 1] in (0xC0, 0xC1, 0xC2): h, w = unpack('>HH', b[i + 5:i + 9]); return w, h
        i += 2 + n
cols = sorted({c for S in SIDES for q in S for c in (q.get('c'), (q.get('s') or [None])[0]) if c} | {v[3] for v in ST.values()}); cid = lambda c: 'Color/c' + c[1:] if c else 'Swatch/None'
gx = HD + f'<idPkg:Graphic {ns}>' + ''.join('<Color Self="Color/c%s" Model="Process" Space="RGB" ColorValue="%d %d %d" ColorOverride="Normal" Name="%s" ColorEditable="true" ColorRemovable="true" Visible="true" SwatchCreatorID="7937"/>' % (c[1:], *(int(c[i:i + 2], 16) for i in (1, 3, 5)), c[1:]) for c in cols) + '<Swatch Self="Swatch/None" Name="None" ColorEditable="false" ColorRemovable="false" Visible="true" SwatchCreatorID="7937"/><StrokeStyle Self="StrokeStyle/$ID/Solid" Name="$ID/Solid"/></idPkg:Graphic>'
fam = lambda he: 'IBM Plex Sans Hebrew' if he else 'IBM Plex Sans'
fx = HD + f'<idPkg:Fonts {ns}>' + ''.join('<FontFamily Self="ff%d" Name="%s">%s</FontFamily>' % (he, fam(he), ''.join('<Font Self="ff%dFontn%s" FontFamily="%s" Name="%s" PostScriptName="%s" Status="Installed" FontStyleName="%s" FontType="TrueType" WritingScript="0" FullName="%s" FullNameNative="%s"/>' % (he, s, fam(he), fam(he) + ' ' + s, p, s, fam(he) + ' ' + s, fam(he) + ' ' + s) for s, p in (('Regular', 'IBMPlexSans' + 'Hebrew' * he), ('SemiBold', 'IBMPlexSans' + 'Hebrew' * he + '-SmBld')))) for he in (0, 1)) + '</idPkg:Fonts>'
def pstyle(n, v):
    z, ld, b, c, al, he, af = v
    return '<ParagraphStyle Self="ParagraphStyle/%s" Name="%s" Imported="false" NextStyle="ParagraphStyle/%s" FillColor="%s" FontStyle="%s" PointSize="%s" SpaceAfter="%.2f" Hyphenation="false" Justification="%s" ParagraphDirection="%s" AppliedLanguage="$ID/%s" Composer="HL Composer Optyca"><Properties><BasedOn type="string">$ID/[No paragraph style]</BasedOn><Leading type="unit">%s</Leading><AppliedFont type="string">%s</AppliedFont></Properties></ParagraphStyle>' % (n, n, n, cid(c), 'SemiBold' if b else 'Regular', z, pt(af), {'left': 'LeftAlign', 'right': 'RightAlign', 'center': 'CenterAlign'}[al], 'RightToLeftDirection' if he else 'LeftToRightDirection', 'Hebrew' if he else 'English: UK', ld, fam(he))
sx = HD + f'<idPkg:Styles {ns}><RootCharacterStyleGroup Self="rcs"><CharacterStyle Self="CharacterStyle/$ID/[No character style]" Imported="false" Name="$ID/[No character style]"/></RootCharacterStyleGroup><RootParagraphStyleGroup Self="rps"><ParagraphStyle Self="ParagraphStyle/$ID/[No paragraph style]" Name="$ID/[No paragraph style]" Imported="false" FillColor="{cid(INK)}" FontStyle="Regular" PointSize="8"><Properties><AppliedFont type="string">IBM Plex Sans</AppliedFont></Properties></ParagraphStyle>' + ''.join(pstyle(n, v) for n, v in ST.items()) + '</RootParagraphStyleGroup><RootObjectStyleGroup Self="ros"><ObjectStyle Self="ObjectStyle/$ID/[None]" Name="$ID/[None]"/></RootObjectStyleGroup></idPkg:Styles>'
px_ = HD + f'<idPkg:Preferences {ns}><DocumentPreference PageHeight="{pt(H):.3f}" PageWidth="{pt(W):.3f}" PagesPerDocument="2" FacingPages="false" DocumentBleedTopOffset="8.504" DocumentBleedBottomOffset="8.504" DocumentBleedInsideOrLeftOffset="8.504" DocumentBleedOutsideOrRightOffset="8.504" DocumentBleedUniformSize="true" Intent="PrintIntent"/><ViewPreference HorizontalMeasurementUnits="Millimeters" VerticalMeasurementUnits="Millimeters"/></idPkg:Preferences>'
stories = {}; spreads = {}; pageW, pageH = pt(W), pt(H)
def path(w, h, oval):
    if oval:
        k = .5523; a, b = w / 2, h / 2; q = [((a, 0), (a - a * k, 0), (a + a * k, 0)), ((w, b), (w, b - b * k), (w, b + b * k)), ((a, h), (a + a * k, h), (a - a * k, h)), ((0, b), (0, b + b * k), (0, b - b * k))]
    else: q = [((x, y),) * 3 for x, y in ((0, 0), (0, h), (w, h), (w, 0))]
    return geom(q, False)
def geom(q, open_): return '<PathGeometry><GeometryPathType PathOpen="%s"><PathPointArray>%s</PathPointArray></GeometryPathType></PathGeometry>' % (str(open_).lower(), ''.join('<PathPointType Anchor="%.3f %.3f" LeftDirection="%.3f %.3f" RightDirection="%.3f %.3f"/>' % (*a, *l, *r) for a, l, r in q))
uid = 0
for n, S in enumerate(SIDES, 1):
    o = []
    for q in S:
        uid += 1; me = 'u%x' % (0x1000 + uid); x, y, w, h = (pt(q.get(k, 0)) for k in 'xywh'); T = 'ItemTransform="1 0 0 1 %.3f %.3f"' % (x - pageW / 2, y - pageH / 2); com = f'Self="{me}" ItemLayer="Layer{q["l"]}" AppliedObjectStyle="ObjectStyle/$ID/[None]" {T}'
        sk = f'StrokeWeight="{pt(q["s"][1]):.3f}" StrokeColor="{cid(q["s"][0])}" StrokeType="StrokeStyle/$ID/Solid"' if q.get('s') else 'StrokeWeight="0" StrokeColor="Swatch/None"'
        if q['k'] == 'img':
            iw, ih = dims(q['f']); s = max(w / iw, h / ih); ox, oy = (w - iw * s) / 2, (h - ih * s) / 2; tag = 'Oval' if q['r'] else 'Rectangle'; tp = '$ID/Portable Network Graphics (PNG)' if q['f'].endswith('png') else '$ID/JPEG'
            o.append(f'<{tag} {com} ContentType="GraphicType" FillColor="Swatch/None" {sk} Name={quoteattr(q["f"])}><Properties>{path(w, h, q["r"])}</Properties><FrameFittingOption FittingOnEmptyFrame="FillProportionally" FittingAlignment="CenterAnchor"/><Image Self="{me}i" Space="$ID/#Links_RGB" ActualPpi="{72 / s:.0f} {72 / s:.0f}" EffectivePpi="{72 / s:.0f} {72 / s:.0f}" ImageTypeName="{tp}" ItemTransform="{s:.6f} 0 0 {s:.6f} {ox:.3f} {oy:.3f}" AppliedObjectStyle="ObjectStyle/$ID/[None]"><Properties><Profile type="string">$ID/Embedded</Profile><GraphicBounds Left="0" Top="0" Right="{iw}" Bottom="{ih}"/></Properties><Link Self="{me}l" AssetURL="$ID/" AssetID="$ID/" LinkResourceURI="file:Links/{q["f"]}" LinkResourceFormat="{tp}" StoredState="Normal" LinkClassID="35906" LinkClientID="257" LinkResourceModified="false" LinkObjectModified="false" ShowInUI="true" CanEmbed="true" CanUnembed="true" CanPackage="true" ImportPolicy="NoAutoImport" ExportPolicy="NoAutoExport"/></Image></{tag}>')
        elif q['k'] == 'rect': tag = 'Oval' if q['r'] else 'Rectangle'; o.append(f'<{tag} {com} ContentType="Unassigned" FillColor="{cid(q["c"])}" {sk}><Properties>{path(w, h, q["r"])}</Properties></{tag}>')
        elif q['k'] == 'line': a, b = (0, 0), (pt(q['x2'] - q['x']), pt(q['y2'] - q['y'])); o.append(f'<GraphicLine {com} ContentType="Unassigned" FillColor="Swatch/None" {sk}><Properties>{geom([(a,) * 3, (b,) * 3], True)}</Properties></GraphicLine>')
        else:
            sid = 's%x' % (0x1000 + uid); body = ''
            for i, (st, t) in enumerate(q['p']):
                f = f' FillColor="{cid(q["c"])}"' if q['c'] else ''; t = t + '\u200f' if ST[st][5] else t; tx = '<Br/>'.join('<Content>%s</Content>' % escape(v) for v in t.split('\n')).replace('<Br/>', '<Content>\u2028</Content>')
                body += f'<ParagraphStyleRange AppliedParagraphStyle="ParagraphStyle/{st}"><CharacterStyleRange AppliedCharacterStyle="CharacterStyle/$ID/[No character style]"{f}>{tx}{"<Br/>" if i < len(q["p"]) - 1 else ""}</CharacterStyleRange></ParagraphStyleRange>'
            stories[sid] = HD + f'<idPkg:Story {ns}><Story Self="{sid}" AppliedTOCStyle="n" TrackChanges="false" StoryTitle="$ID/" AppliedNamedGrid="n"><StoryPreference OpticalMarginAlignment="false" StoryDirection="{"RightToLeftDirection" if ST[q["p"][0][0]][5] else "LeftToRightDirection"}" StoryOrientation="Horizontal"/>{body}</Story></idPkg:Story>'
            o.append(f'<TextFrame {com} ParentStory="{sid}" PreviousTextFrame="n" NextTextFrame="n" ContentType="TextType" FillColor="Swatch/None" {sk}><Properties>{path(w, h, False)}</Properties><TextFramePreference TextColumnCount="1" FirstBaselineOffset="LeadingOffset" VerticalJustification="TopAlign"/></TextFrame>')
    gd = ''.join(f'<Guide Self="g{n}{i}" Orientation="Vertical" Location="{pt(i * P):.3f}" FitToPage="true" ViewThreshold="5" Locked="false" ItemLayer="LayerMarks" PageIndex="0"/>' for i in range(1, 6)) + f'<Guide Self="g{n}h" Orientation="Horizontal" Location="{pt(160):.3f}" FitToPage="true" ViewThreshold="5" Locked="false" ItemLayer="LayerMarks" PageIndex="0"/>'
    spreads[f'sp{n}'] = HD + f'<idPkg:Spread {ns}><Spread Self="sp{n}" PageCount="1" BindingLocation="0" ShowMasterItems="false" AllowPageShuffle="true" ItemTransform="1 0 0 1 0 {(n - 1) * (pageH + 100):.3f}"><Page Self="pg{n}" GeometricBounds="0 0 {pageH:.3f} {pageW:.3f}" ItemTransform="1 0 0 1 {-pageW / 2:.3f} {-pageH / 2:.3f}" Name="{n}" AppliedMaster="n"><MarginPreference ColumnCount="1" ColumnGutter="12" Top="14.17" Bottom="14.17" Left="14.17" Right="14.17"/></Page>{gd}{"".join(o)}</Spread></idPkg:Spread>'
dm = HD + f'<?aid style="50" type="document" readerVersion="6.0" featureSet="257" product="7.5(142)" ?>\n<Document {ns} Self="d" StoryList="{" ".join(stories)}" Name="{NAME}.indd" ZeroPoint="0 0" ActiveLayer="LayerText">' + ''.join(f'<Language Self="Language/$ID/{l}" Name="$ID/{l}" SingleQuotes="‘’" DoubleQuotes="“”" PrimaryLanguageName="$ID/{l.split(":")[0]}" SublanguageName="$ID/{(l.split(": ") + [""])[1]}" Id="{i}" HyphenationVendor="Hunspell" SpellingVendor="Hunspell"/>' for l, i in (('English: UK', 525), ('Hebrew', 269))) + ''.join(f'<idPkg:{k} src="Resources/{k}.xml"/>' for k in ('Graphic', 'Fonts', 'Styles', 'Preferences')) + ''.join(f'<Layer Self="Layer{l}" Name="{l}" Visible="true" Locked="{"true" if l == "Background" else "false"}" IgnoreWrap="false" ShowGuides="true" LockGuides="false" UI="true" Expendable="true" Printable="true"><Properties><LayerColor type="enumeration">{c}</LayerColor></Properties></Layer>' for l, c in (('Background', 'Gray'), ('Maps', 'LightBlue'), ('Marks', 'Green'), ('Text', 'Red'))) + ''.join(f'<idPkg:Spread src="Spreads/Spread_{s}.xml"/>' for s in spreads) + ''.join(f'<idPkg:Story src="Stories/Story_{s}.xml"/>' for s in stories) + '</Document>'
with zipfile.ZipFile(f'{PK}/{NAME}.idml', 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr(zipfile.ZipInfo('mimetype'), 'application/vnd.adobe.indesign-idml-package'); z.writestr('designmap.xml', dm)
    z.writestr('META-INF/container.xml', HD + '<container xmlns="urn:oasis:names:tc:opendocument:xmlns:container" version="1.0"><rootfiles><rootfile full-path="designmap.xml" media-type="text/xml"/></rootfiles></container>')
    for k, v in (('Graphic', gx), ('Fonts', fx), ('Styles', sx), ('Preferences', px_)): z.writestr(f'Resources/{k}.xml', v)
    for s, v in spreads.items(): z.writestr(f'Spreads/Spread_{s}.xml', v)
    for s, v in stories.items(): z.writestr(f'Stories/Story_{s}.xml', v)
import xml.dom.minidom as md
z = zipfile.ZipFile(f'{PK}/{NAME}.idml'); [md.parseString(z.read(n)) for n in z.namelist() if n.endswith('.xml')]; print('IDML ok:', len(stories), 'texts,', sum(q['k'] == 'img' for S in SIDES for q in S), 'pictures')
