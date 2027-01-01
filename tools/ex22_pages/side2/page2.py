"""Side 2 of the folded sheet, put together: drawings (parts.py) and the texts in three languages. usage: page2.py out.html [names of drawings to draw again | all]"""
import sys,os; from parts import *
OUT=sys.argv[1]; REDO=sys.argv[2:]; o=None; G=T+'svg/'
def part(n,fn):
    global o
    p=G+n+'.svg'
    if n in REDO or 'all' in REDO or not os.path.exists(p):
        o=o or data(); open(p,'w').write(fn(o)); print('drawn',n,os.path.getsize(p)//1024,'KB',flush=True)
    return open(p).read()
NM=T+'fonts/'; ff=''.join(f"@font-face{{font-family:'{n}';font-weight:{w};src:url(file://{NM}fontsource-{p}/files/{q}-{w}-normal.woff2)}}" for n,p,q,ws in(('Fig','figtree-','figtree-latin',(400,500,600,700)),('Rub','rubik-','rubik-hebrew',(400,500,600,700)),('Alm','almarai-','almarai-arabic',(400,700,800))) for w in ws for p in [next(d for d in os.listdir(NM) if d.startswith('fontsource-'+p))[len('fontsource-'):]])
X=[5+78.37*i for i in range(6)]
# ------------------------------------------------------------------ texts
TX={
'06':dict(t=('Before the fence','לפני הגדר','قبل السياج'),
 en='Five straight lines cross the city and meet at the cathedral. One goes on over the fields and through Churriana to today’s air base. A military airfield opened here in June 1922. In 1931 about 10 kilometres of roads still ran over the land that is the base today.',
 he='חמישה קווים ישרים חוצים את העיר ונפגשים בקתדרלה. אחד מהם ממשיך מעל השדות, עובר בצ׳וריאנה ומגיע אל הבסיס האווירי של היום. ביוני 1922 נפתח כאן שדה תעופה צבאי. ב־1931 עדיין עברו כ־10 ק״מ של דרכים בשטח הבסיס של היום.',
 ar='خمسة خطوط مستقيمة تعبر المدينة وتلتقي عند الكاتدرائية. أحدها يمتد فوق الحقول ويمر بتشوريانا حتى القاعدة الجوية الحالية. في حزيران 1922 افتُتح هنا مطار عسكري. وفي عام 1931 كان نحو 10 كيلومترات من الطرق ما زال يمر في أرض القاعدة.'),
'07':dict(t=('Up to the fence','עד הגדר','حتى السياج'),
 en='In 1956 there were still fields between the towns. Since then houses have covered many of them, up to the fence. The five towns had 38,607 residents in 1996 and 91,476 in 2025. Half of today’s homes were built between 2000 and 2009.',
 he='ב־1956 עוד היו שדות בין העיירות. מאז נבנו בתים על רבים מהם, עד הגדר. בחמש העיירות גרו 38,607 תושבים ב־1996 ו־91,476 ב־2025. חצי מהדירות שיש בהן היום נבנו בין 2000 ל־2009.',
 ar='في عام 1956 كانت الحقول ما زالت تفصل بين البلدات. منذ ذلك الوقت غطّت البيوت كثيرًا منها حتى السياج. بلغ عدد سكان البلدات الخمس 38,607 عام 1996، و91,476 عام 2025. نصف المساكن الموجودة فيها اليوم بُني بين عامي 2000 و2009.'),
'08':dict(t=('Around the fence','מסביב לגדר','حول السياج'),
 en='Churriana and Alhendín are 3.9 kilometres apart in a straight line, but 5.8 on foot around the fence. In 2016 the towns around Granada had 27,594 fewer jobs than working residents. The ten busiest travel links in the area all lead to the city. None goes from town to town.',
 he='בין צ׳וריאנה לאלהנדין יש 3.9 ק״מ בקו ישר, אבל 5.8 ק״מ ברגל מסביב לגדר. ב־2016 מספר מקומות העבודה בעיירות שסביב גרנדה היה נמוך ב־27,594 ממספר התושבים העובדים. עשרת קשרי הנסיעה העמוסים באזור מובילים כולם לעיר, ואף אחד מהם לא מחבר בין שתי עיירות.',
 ar='المسافة بين تشوريانا وألهندين 3.9 كيلومترات بخط مستقيم، لكنها 5.8 كيلومترات مشيًا حول السياج. في عام 2016 كان عدد الوظائف في البلدات حول غرناطة أقل من عدد السكان العاملين بمقدار 27,594. أكثر عشرة مسارات تنقّل ازدحامًا في المنطقة تؤدي كلها إلى المدينة، ولا يربط أي منها بين بلدتين.'),
'09':dict(t=('Inside the fence','בתוך הגדר','داخل السياج'),
 en='The base is named after Armilla, but only 3% of it lies there. Five towns share its land. Each of them plans its own side of the fence, and inside it the Ministry of Defence decides. Since 1980 the base has been a school for military helicopter pilots. It is still active.',
 he='הבסיס קרוי על שם ארמייה, אבל רק 3% ממנו נמצאים בתחומה. שטחו מתחלק בין חמש עיירות. כל אחת מהן מתכננת את הצד שלה של הגדר, ובתוך הגדר מחליט משרד ההגנה. מאז 1980 הבסיס הוא בית ספר לטייסי מסוקים צבאיים, והוא עדיין פעיל.',
 ar='تحمل القاعدة اسم أرمييا، لكن 3٪ منها فقط تقع في هذه البلدة. أرض القاعدة موزعة على خمس بلدات. كل بلدة تخطط جانبها من السياج، وفي داخله القرار لوزارة الدفاع. القاعدة منذ عام 1980 مدرسة لطياري المروحيات العسكرية، وما زالت تعمل.'),
'10':dict(t=('Above the fence','מעל הגדר','فوق السياج'),
 en='Homes stand along 42% of the fence, and 13 streets and paths stop at it. Above it there is a second border, the flight limit. In front of the runway, at the north fence, it is only about 20 metres high. It sets how high people may build near the base. The State renewed it in 2019.',
 he='לאורך 42% מהגדר עומדים בתים, ו־13 רחובות ושבילים נעצרים בה. מעליה יש גבול שני: מגבלת הטיסה. מול המסלול, ליד הגדר הצפונית, המגבלה היא כ־20 מ׳ בלבד. היא קובעת עד איזה גובה מותר לבנות ליד הבסיס. המדינה חידשה אותה ב־2019.',
 ar='تمتد البيوت على طول 42٪ من السياج، ويتوقف عنده 13 شارعًا وممرًا. وفوقه حدّ ثانٍ هو حدّ الطيران. أمام المدرج، عند السياج الشمالي، يبلغ هذا الحدّ نحو 20 مترًا فقط. وهو يحدد الارتفاع المسموح به للبناء قرب القاعدة. جدّدته الدولة في عام 2019.')}
PLAN=('The regional plan of 1999 protects the fields of the Vega. None of them lies inside the base. The plan aims to remove the base and to plan all its land together, with homes and public buildings for the five towns.','התוכנית האזורית מ־1999 שומרת על שדות הווגה. אף אחד מהם לא נמצא בתוך הבסיס. התוכנית מבקשת לפרק את הבסיס ולתכנן את כל שטחו יחד, עם דירות ומבני ציבור לחמש העיירות.','الخطة الإقليمية لعام 1999 تحمي حقول الفيغا. ولا يقع أي منها داخل القاعدة. وتهدف الخطة إلى تفكيك القاعدة ووضع مخطط واحد لأرضها، فيه مساكن ومبانٍ عامة للبلدات الخمس.')
STM=('Five towns grew up to the fence. No street crosses it.','חמש עיירות גדלו עד הגדר. אף רחוב לא חוצה אותה.','خمس بلدات نمت حتى السياج. ولا شارع يعبره.')
FEN=[('Opened','June 1922'),('Area','3.71 sq km'),('Fence','8.73 km'),('Runway','1,300 m'),('Towns','5')]; FHE=[('נפתח','יוני 1922'),('שטח','3.71 קמ״ר'),('גדר','8.73 ק״מ'),('מסלול','1,300 מ׳'),('עיירות','5')]
SRC='IGN (CC BY 4.0) · © OpenStreetMap contributors · Catastro · INE · Junta de Andalucía · Ministerio de Defensa · Axes after B. Espigares Rooney, Universidad de Granada, 2015'
def nb(t): return re.sub(r'(\d) (kilometres|metres|km|m)\b',r'\1&nbsp;\2',re.sub(r'(\d) (ק״מ|מ׳|كيلومترات|مترًا)',r'\1&nbsp;\2',t))
def sec(n,x,top,w=CW,wide=False,extra=''):
    d=TX[n]; t=d['t']; hd=f'<div class="num">{n}</div><div class="tt"><b dir="ltr">{t[0]}</b><b dir="rtl" class="he">{t[1]}</b></div><div class="ta" dir="rtl">{t[2]}</div>'; e,h,a=(f'<p class="{c}" dir="{r}" lang="{c}">{nb(d[c])}</p>' for c,r in(('en','ltr'),('he','rtl'),('ar','rtl')))
    body=f'<div class="two"><div>{e}{extra}</div><div>{h}{a}</div></div>' if wide else h+e+a
    return f'<div class="sec" style="left:{f(x)}mm;top:{f(top-7.7+7.7)}mm;width:{f(w)}mm">{hd}<div class="bd">{body}</div></div>'
def bars(x,y,w,h):
    D=[('1950',465),('1960',1137),('1970',1954),('1980',4866),('1990',8376),('2000',21492),('2010',2144),('2020',1400)]; st=w/8; s=''
    for i,(d,v) in enumerate(D):
        cx=x+st*(i+.5); bh=v/21492*h; s+=f'<rect x="{f(cx-2.6)}" y="{f(y-bh)}" width="5.2" height="{f(bh)}" fill="{RED if d=="2000" else mix(RED,.45)}"/>'+label(cx,y+4.2,d,6.6,RED,sp=.01)
    s+=f'<path d="M{f(x)} {f(y)}H{f(x+w)}" stroke="{RED}" stroke-width=".3"/>'+label(x+st*5.5,y-h-1.2,'21,492',7,BLK,sp=.01)+label(x,y-5.4,'HOMES BY DECADE',5.4,'#77716B',a='start')
    return s
def section(o,x0,yg,w=146.7):
    r=draw2.section(o,w); i=r['info']; mm=i['mm']; P=r['P']; s=clip('sc',0,-24,w,40,r['svg']+f'<path d="{r["limit"]}" fill="none" stroke="{BLK}" stroke-width=".4" stroke-dasharray="1.8 1"/>')
    fe,me=i['fence'],i['metro']; X=lambda a:a*mm; g=lambda a:P(a)[1]; z=i['limit'][fe]*mm
    s+=f'<path d="M{f(X(fe))} {f(g(fe))}V{f(g(fe)-2.6*mm)}" stroke="{BLK}" stroke-width=".5"/>'                                                     # the fence itself, 2.6 m
    x=X(fe)-3.2; s+=f'<path d="M{f(x)} {f(g(fe)-.15)}V{f(g(fe)-z+.2)}M{f(x-.7)} {f(g(fe)-.15)}h1.4M{f(x-.7)} {f(g(fe)-z+.2)}h1.4" stroke="{BLK}" stroke-width=".22" fill="none"/>'+label(x-1.2,g(fe)-z/2+.8,'20 m',6.2,BLK,sp=.02,a='end')
    for q in (me-1.9,me+1.9): s+=f'<rect x="{f(X(q-1.33))}" y="{f(g(me)-3.6*mm)}" width="{f(2.65*mm)}" height="{f(3.4*mm)}" fill="{BLK}"/>'
    yb=g(me)+5.6; s+=label(X(fe)+1.2,yb,'FENCE',5.6,BLK,a='end',sp=.06)+label(X(me)-1.7,yb,'NEW METRO',5.6,BLK,a='start',sp=.06)+label(0,yb,'RUNWAY',5.6,BLK,a='start',sp=.06)+f'<path d="M0 {f(g(11)-.05)}H{f(X(22))}" stroke="{BLK}" stroke-width=".7"/>'
    a=150; s+=label(X(a),-(i['limit'][22]+6)*mm-6.0,'FLIGHT LIMIT',5.6,BLK,sp=.06)
    top=-15.2; s+=label(0,top,'C',8.5,BLK,a='start')+label(w,top,'D',8.5,BLK,a='end')+label(X(180),top,'AIR BASE',7,'#77716B')+label(X(436),top,'CHURRIANA DE LA VEGA',7,RED)
    s+=f'<path d="M0 {f(12.2)}h{f(50*mm)}" stroke="{BLK}" stroke-width=".3"/>'+label(50*mm+1.4,13,'50 m',5.8,BLK,sp=.02,a='start',w=500)
    return f'<g transform="translate({f(x0)},{f(yg)})">{s}</g>'
def herolab():
    fr=Frame(438680,4111950,36,0,0,230.12,155); s=''
    for x,y,n,v,z in((91.4,49.6,'LAS GABIAS','41%',14),(124.6,46.4,'CHURRIANA','29%',13),(140.4,71.8,'ALHENDÍN','25%',12)): s+=label(x,y,v,z,RED,'#fff',1.6,sp=0)+label(x,y+3.1,n,5.2,RED,'#fff',1.1,sp=.06)
    s+=label(145.5,41.9,'3%',8.5,RED,'#fff',.9,sp=0)+label(140.8,100.2,'2%',6.6,RED,'#fff',.9,sp=0); return s
css=ff+f'''@page{{size:{W}mm {H}mm;margin:0}}*{{box-sizing:border-box}}html,body{{margin:0;padding:0;background:#fff;-webkit-print-color-adjust:exact;print-color-adjust:exact}}body{{position:relative;width:{W}mm;height:{H}mm;overflow:hidden;color:{INK};font-family:'Liebling Pro TRIAL','LieblingProTRIAL','Fig','Rub','Alm',sans-serif}}
svg.pg{{position:absolute;left:0;top:0;width:{W}mm;height:{H}mm}}svg text{{font-family:'Liebling Pro TRIAL','LieblingProTRIAL','Fig',sans-serif}}
.sec{{position:absolute}}.num{{font-size:9pt;font-weight:700;color:{RED};text-align:right;line-height:4mm;height:4mm}}.tt{{display:flex;justify-content:space-between;margin-top:1.12mm;font-size:10.4pt;line-height:4.35mm}}.tt b{{font-weight:700}}.tt .he{{font-size:10.2pt}}
.ta{{font-family:'Alm','Fig';font-weight:700;font-size:11pt;line-height:4.6mm;margin-top:1.08mm;text-align:right}}.bd{{margin-top:2.56mm}}p{{margin:0}}p.he{{font-size:7.7pt;line-height:3.81mm;margin-bottom:2.5mm}}p.en{{font-size:7.6pt;line-height:3.81mm;margin-bottom:2.9mm}}p.ar{{font-family:'Fig','Alm';font-size:7.5pt;line-height:3.7mm}}
.two{{display:grid;grid-template-columns:{CW}mm {CW}mm;column-gap:9.97mm}}
.pan{{position:absolute;left:9.1mm;width:60.6mm;top:170.6mm;color:#fff}}.st{{font-size:13.6pt;font-weight:700;line-height:5.6mm;margin-bottom:4.2mm}}.st.arb{{font-family:'Alm','Fig';font-size:13.4pt;line-height:5.9mm}}.pl{{margin-top:6.4mm}}
.fx{{position:absolute;left:9.1mm;width:60.6mm;top:278.4mm;color:#fff;display:flex;justify-content:space-between}}.fx h4{{margin:0 0 1.2mm;font-size:9pt;font-weight:700;line-height:4mm}}.l div{{font-size:7pt;line-height:3.45mm;white-space:nowrap}}
.src{{position:absolute;left:9.1mm;width:60.6mm;top:305.2mm;color:#fff;font-size:5pt;line-height:2.35mm;opacity:.85}}'''
def write(s,h):
    open(OUT,'w').write(f'<!doctype html><html lang="en"><meta charset="utf-8"><title>Granada, side 2</title><style>{css}</style><body><svg class="pg" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">{s}</svg>{h}</body></html>'); print('written',os.path.getsize(OUT)//1024,'KB')
if __name__=='__main__':
    b=part('back',lambda o:'<!--split-->'.join(back(o))).split('<!--split-->'); PH=(X[3],223.6,146.77,83.4)
    s=b[0]+part('hero',lambda o:hero(o)[0]).replace('<!--L-->',herolab())+f'<rect x="0" y="154.9" width="78.37" height="165.5" fill="{RED}"/>'+b[1]
    s+=part('axes',axes)+part('p56',lambda o:p56(o,*PH)[0])+label(PH[0],PH[1]+PH[3]+3.9,'1956',7.6,RED,sp=.01,a='start')+label(PH[0]+9.6,PH[1]+PH[3]+3.75,'AND WHAT WAS BUILT SINCE',5.4,RED,a='start')
    M=(X[5],245.9,CW,61); s+=part('m31',lambda o:m31(o,*M)[0])+label(M[0],M[1]+M[3]+3.9,'1931',7.6,RED,sp=.01,a='start')
    def tr(o): q,fr=trips(o,X[3],91.5,CW,63.5); return q+triplabels(fr)
    s+=part('trips',tr)+part('strip',lambda o:strip(o,X[1],256.2,146.7,5.2)[0])+part('sect',lambda o:section(o,X[1],293.5))
    s+=label(X[3],158.8,'TRIPS A DAY',5.4,RED,a='start')+label(X[3]+16.6,158.95,'2020',7.6,RED,sp=.01,a='start')
    s+=bars(X[3],216.4,CW,9.6)
    s+=f'<image href="file://{O}plane.png" x="-.4" y="112.6" width="85.6" height="48.15"/>'+label(9.1,166.4,'1922',7.6,'#fff',sp=.01,a='start')
    li=lambda L,c,d:f'<div class="{c}" dir="{d}">'+''.join(f'<div>{a} | {v}</div>' for a,v in L)+'</div>'
    h=sec('06',X[5],168.4-.6)+sec('07',X[3],168.4-.6,146.77,True)+sec('08',X[3],7.7)+sec('09',X[2],168.4-.6)+sec('10',X[1],168.4-.6)
    pl=lambda t,c,d:f'<p class="{c}" dir="{d}" lang="{c}">{nb(t)}</p>'
    h+=f'<div class="pan"><div class="st" dir="rtl" lang="he">{STM[1]}</div><div class="st" dir="ltr">{STM[0]}</div><div class="st arb" dir="rtl" lang="ar">{STM[2]}</div><div class="pl">{pl(PLAN[1],"he","rtl")}{pl(PLAN[0],"en","ltr")}{pl(PLAN[2],"ar","rtl")}</div></div><div class="fx"><div dir="ltr"><h4>AIR BASE</h4>{li(FEN,"l","ltr")}</div><div dir="rtl"><h4>בסיס אווירי</h4>{li(FHE,"l","rtl")}</div></div><div class="src" dir="ltr">{SRC}</div>'
    write(s,h)
