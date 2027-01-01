"""Side 2 of the folded sheet, fifth version (1 Jan 2027): the order of the fourth version, the newer drawings of 06, 07 and 08, the partner's list of changes.
usage: page4.py out.html [names of drawings to draw again | all]      also writes out.json (drawings, labels) for the InDesign file (idml4.py)"""
import sys,os,json; sys.argv=[sys.argv[0],*sys.argv[1:]]
from page2 import *
import page2,parts,axes4,links10 as L10
W,H=470.,320.; P_=W/6; X=[5+P_*i for i in range(6)]; CW=P_-10; CW2=2*P_-10; BL=3; FOLDS=[P_*i for i in range(1,6)]; FH=160.
# ------------------------------------------------------------------ texts
TT={'06':('Before the base','לפני הבסיס','قبل القاعدة'),'07':('The towns come closer','העיירות מתקרבות','البلدات تقترب'),'08':('The long way round','הדרך הארוכה','الطريق الأطول'),
    '09':('Whose land is it?','של מי הקרקע?','لمن هذه الأرض؟'),'10':('A fence and a ceiling','גדר ותקרה','سياج وسقف')}
for k,v in TT.items(): TX[k]['t']=v
TX['06'].update(
 en='A doctoral study draws five straight lines through Granada, one for each hill. They are not streets. They meet at the cathedral. We extended one of them ourselves: it passes beside today’s air base. The base opened in June 1922. Before that, about 14 kilometres of roads crossed its land.',
 he='עבודת דוקטורט משרטטת חמישה קווים ישרים דרך גרנדה, אחד לכל גבעה. אלה לא רחובות. הם נפגשים בקתדרלה. את אחד מהם המשכנו בעצמנו: הוא עובר ליד הבסיס האווירי של היום. הבסיס נפתח ביוני 1922. לפני כן עברו בשטחו כ־14 ק״מ של דרכים.',
 ar='ترسم رسالة دكتوراه خمسة خطوط مستقيمة عبر غرناطة، خطًا لكل تلة. هي ليست شوارع. تلتقي عند الكاتدرائية. مدَدنا واحدًا منها بأنفسنا، وهو يمر بجانب القاعدة الجوية الحالية. افتُتحت القاعدة في حزيران 1922. وقبل ذلك مرّ في أرضها نحو 14 كيلومترًا من الطرق.')
TX['08'].update(      # not "the ten busiest": the plan's table 3.1 (printed p. 9) is called so, but volume II of the same plan (printed p. 30) gives about 38,000 trips a day between Peligros with its industrial estate and the city, and Peligros is not in the table
 en='Churriana and Alhendín are 3.9 kilometres apart in a straight line, but 5.8 on foot around the fence. The busiest travel links in the area lead to the city. None of the ten on this map joins two towns.',
 he='בין צ׳וריאנה לאלהנדין יש 3.9 ק״מ בקו ישר, אבל 5.8 ק״מ ברגל מסביב לגדר. קשרי התחבורה העמוסים ביותר באזור מובילים לעיר. אף אחד מהעשרה שבמפה לא מחבר בין שתי עיירות.',
 ar='المسافة بين تشوريانا وألهندين 3.9 كيلومترات بخط مستقيم، لكنها 5.8 كيلومترات مشيًا حول السياج. أكثر مسارات التنقّل ازدحامًا في المنطقة تؤدي إلى المدينة. ولا يربط أي من العشرة على الخريطة بين بلدتين.')
def swap(n,l,a,b): assert TX[n][l].count(a)==1,a; TX[n][l]=TX[n][l].replace(a,b)
swap('07','en','Half of today’s homes','About half of today’s homes'); swap('07','he','חצי מהדירות שיש בהן היום','כמחצית מהדירות של היום'); swap('07','ar','نصف المساكن الموجودة فيها اليوم','نحو نصف مساكن اليوم'); swap('07','ar','كثيرًا منها حتى السياج','كثيرًا من الحقول حتى السياج')
swap('10','he','המגבלה היא כ־20 מ׳ בלבד','גובהה כ־20 מ׳ בלבד'); swap('10','ar','يبلغ هذا الحدّ نحو 20 مترًا','يبلغ ارتفاع هذا الحدّ نحو 20 مترًا'); swap('10','ar','جدّدته الدولة في عام 2019','جدّدته الدولة عام 2019')
SRC4='IGN (CC BY 4.0) · IECA, Junta de Andalucía · Archivo Histórico Provincial de Granada · © OpenStreetMap contributors · Ministerio de Defensa · Five lines: B. Espigares Rooney, doctoral thesis, Universidad de Granada, 2015 · Residents: INE, 1996 and 2025 · Homes, shares of the base: Catastro, 2026 · Trips: metropolitan transport plan, report of April 2021, 18 to 20 February 2020 · Regional plan: POTAUG, 1999, articles 4.27, 4.28, map ORD-3'
# the plan of 1999 (rules, article 4.27, printed page 249): only fields that the plan protects are meant, and one plan for all the land
PLAN=('The regional plan of 1999 protects the fields of the Vega. No protected field lies inside the base. The plan aims to remove the base and to plan all its land together, with homes, public buildings and services for the five towns.',
 'התוכנית האזורית מ־1999 שומרת על שדות הווגה. אף שדה מוגן לא נמצא בתוך הבסיס. התוכנית מבקשת לפרק את הבסיס ולתכנן את כל שטחו יחד, עם דירות, מבני ציבור ושירותים לחמש העיירות.',
 'الخطة الإقليمية لعام 1999 تحمي حقول الفيغا. ولا يقع أي حقل محمي داخل القاعدة. وتهدف الخطة إلى تفكيك القاعدة ووضع مخطط واحد لكل أرضها، فيه مساكن ومبانٍ عامة وخدمات للبلدات الخمس.')
# ------------------------------------------------------------------ the page as a list of things; every drawing knows its layer and its box
D=[]
def add(name,layer,svg,box,hidden=False,**k): D.append(dict(name=name,layer=layer,svg=svg,box=[round(v,3) for v in box],hidden=hidden,**k)); return svg
#   dpi: of the picture for InDesign; native=True: simple shapes, written as InDesign shapes; photo=(file, x, y, w, h): placed as it is, the rest of the drawing as shapes
def img(file,x,y,w,h): return f'<image href="file://{file}" x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" preserveAspectRatio="none"/>'
def photo56(o,fr):
    """only the homes of 1956 in red; thin black line: the base of today"""
    L=lambda e,n,t,a='middle',z=7.4:label(fr.x(e),fr.y(n),t,z,'#fff',BLK,1.05,a=a)
    return f'<path d="{fr.area(base_of(o))}" fill="none" stroke="{BLK}" stroke-width=".4" stroke-linejoin="round"/>'+L(442210,4111290,'CHURRIANA DE LA VEGA','end')+L(445080,4110730,'ARMILLA','start')+L(440790,4109520,'LAS GABIAS')+L(442330,4107330,'ALHENDÍN','end')+L(445640,4107800,'OGÍJARES')+L(442760,4109750,'AIR BASE')
def built56(o,fr):
    """the version of the partner's remarks: what was built since 1956 in red"""
    L=lambda e,n,t,a='middle',z=7.6:label(fr.x(e),fr.y(n),t,z,'#fff',BLK,1.05,a=a)
    return f'<path d="{fr.area(base_of(o))}" fill="none" stroke="#fff" stroke-width=".7" stroke-linejoin="round"/>'+L(441980,4110980,'CHURRIANA DE LA VEGA')+L(444500,4110700,'ARMILLA')+L(440760,4109930,'LAS GABIAS')+L(442560,4107700,'ALHENDÍN')+L(445500,4108500,'OGÍJARES')+L(442500,4109760,'AIR BASE')
def block(n,x,top,w=None,wide=False,extra=''):
    global CW
    d=TX[n]; t=d['t']; w=w or CW; hd=f'<div class="num">{n}</div><div class="tt"><b dir="ltr">{t[0]}</b><b dir="rtl" class="he">{t[1]}</b></div><div class="ta" dir="rtl">{t[2]}</div>'
    e,h,a=(f'<p class="{c}" dir="{r}" lang="{c}">{nb(d[c])}</p>' for c,r in(('en','ltr'),('he','rtl'),('ar','rtl')))
    body=f'<div class="two" style="grid-template-columns:{f(CW)}mm {f(CW)}mm;column-gap:10mm"><div>{e}</div><div>{h}{a}</div></div>' if wide else h+e+a
    return f'<div class="sec" id="s{n}" style="left:{f(x)}mm;top:{f(top)}mm;width:{f(w)}mm">{hd}<div class="bd">{body}</div></div>'
T1,T2=7.7,167.6                                                                          # the first line of the upper and of the lower row
def page(o_=None):
    b=part('back4',lambda o:'<!--split-->'.join(back(o,BL))).split('<!--split-->')
    PAN=(-BL,154.9,P_+BL,H+BL-154.9); add('streets','Background',b[0],(-BL,-BL,W+2*BL,H+2*BL),dpi=300); add('red_panel','Background',f'<rect x="{PAN[0]}" y="{PAN[1]}" width="{f(PAN[2])}" height="{f(PAN[3])}" fill="{RED}"/>',PAN,native=True); add('streets_on_red','Background',b[1],PAN,dpi=400)
    add('red_map','Maps',part('hero4',lambda o:hero(o,BL)[0]).replace('<!--L-->',herolab()),(-BL,-BL,230.12+BL,155+BL))
    add('five_lines_map','Five lines',part('axes5',lambda o:axes4.axes_true(o,X[3],8.,CW2)),(X[3],8,CW2,CW2*429.7/415.757))
    add('five_lines_map_old_angles','Five lines, old angles (hidden)',part('axes4',lambda o:axes(o,X[3],8.,CW2,True)),(X[3],8,CW2,CW2*429.7/415.757),True)      # the map as it was drawn before, kept for the team
    M=(X[5],99.5,CW,55.6); add('old_map_1895_1920','Maps',part('m95_4',lambda o:m95(o,*M,m=51.6,X0=441030,Y1=4110893,img='m95n.png')[0]),M); add('old_map_year','Captions',label(M[0],M[1]+M[3]+3.5,'1895–1920',7.6,RED,sp=.01,a='start'),(0,0,1,1))
    # lower row
    K=(X[3],236.5,CW,70.5); add('ten_links_map','Maps',part('links4',lambda o:L10.links_col(o,*K)),K); add('ten_links_year','Captions',label(K[0],K[1]+K[3]+3.9,'TRIPS A DAY, BOTH WAYS',5.4,RED,a='start')+label(K[0]+30.2,K[1]+K[3]+3.98,'FEBRUARY 2020',5.4,RED,a='start'),(0,0,1,1))
    PH=(X[4],225.,W+BL-X[4],H+BL-225.); fr=Frame(439783,4111700,50,*PH); fb=Frame(440110,4111260,41.2,*PH)
    add('photo_1956','Photo 1956',clip('p4',*PH,img(O+'h56x.jpg',PH[0],PH[1],7733.5/50,4970/50)+part('photo4',lambda o:photo56(o,fr)))+cap('HOMES OF THAT TIME IN RED'),PH,photo=(O+'h56x.jpg',PH[0],PH[1],7733.5/50,4970/50))
    add('photo_1956_built_since','Photo 1956, built since (hidden)',clip('p5',*PH,img(O+'f56x.jpg',PH[0],PH[1],PH[2],PH[3])+part('photo5',lambda o:built56(o,fb)))+cap('AND WHAT WAS BUILT SINCE, IN RED'),PH,True,photo=(O+'f56x.jpg',*PH))
    add('homes_by_decade','Drawings',bars(X[4],217.6,CW,9.6).replace('>HOMES BY DECADE<','>TODAY’S HOMES, BY DECADE BUILT<'),(X[4]-.5,201.2,CW+1,21),native=True)
    add('fence_strip','Drawings',part('strip4',lambda o:strip(o,X[1],256.2,CW2,5.2,True)[0]).replace('<!--N-->',note()),(X[1]-1.5,245,CW2+3,25),native=True)
    add('section_C_D','Drawings',part('sect4',lambda o:section(o,X[1],293.5,CW2)),(X[1]-1,275,CW2+2,34))
    add('plane','Pictures',img(O+'plane.png',-.4,112.6,85.6,48.15),(-.4,112.6,85.6,48.15),photo=(O+'plane.png',-.4,112.6,85.6,48.15))
    return ''.join(d['svg'] if not d['hidden'] else '' for d in D)
def cap(t): return label(X[5],222.6,'1956',7.6,RED,sp=.01,a='start')+label(X[5]+9.6,222.5,t,5.4,RED,a='start')
def note():
    x=181.6; return label(x,251.1,'13 STREETS AND PATHS',5.6,BLK,a='start',sp=.06)+label(x,253.7,'STOP AT THE FENCE',5.6,BLK,a='start',sp=.06)+label(X[1]+CW2,253.7,'FENCE, 8.73 km',5.6,BLK,a='end',sp=.06)+f'<rect x="{f(X[1]+CW2-11.9)}" y="267.55" width="1.6" height="1.6" fill="{mix(RED,.55)}"/>'+label(X[1]+CW2,269.1,'INDUSTRY',5.2,BLK,a='end',sp=.05)
def html():
    li=lambda L,c,d:f'<div class="{c}" dir="{d}">'+''.join(f'<div>{a} | {v}</div>' for a,v in L)+'</div>'; pl=lambda t,c,d:f'<p class="{c}" dir="{d}" lang="{c}">{nb(t)}</p>'
    h=block('06',X[5],T1)+block('07',X[4],T2,CW2,True)+block('08',X[3],T2)+block('09',X[2],T2)+block('10',X[1],T2)
    return h+f'<div class="pan"><div class="st" dir="rtl" lang="he">{STM[1]}</div><div class="st" dir="ltr">{STM[0]}</div><div class="st arb" dir="rtl" lang="ar">{STM[2]}</div><div class="pl">{pl(PLAN[1],"he","rtl")}{pl(PLAN[0],"en","ltr")}{pl(PLAN[2],"ar","rtl")}</div></div><div class="fx"><div dir="ltr"><h4>AIR BASE</h4>{li(FEN,"l","ltr")}</div><div dir="rtl"><h4>בסיס אווירי</h4>{li(FHE,"l","rtl")}</div></div><div class="src" dir="ltr">{SRC4}</div>'
def css4():
    return css+'.pan{top:166.6mm}.fx{top:273.6mm}.src{top:300.6mm}'
if __name__=='__main__':
    s=page(); h=html()
    open(OUT,'w').write(f'<!doctype html><html lang="en"><meta charset="utf-8"><title>Granada, side 2</title><style>{css4()}</style><body><svg class="pg" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {page2.W} {page2.H}">{s}</svg>{h}</body></html>')
    json.dump(D,open(OUT.replace('.html','.json'),'w')); print('written',os.path.getsize(OUT)//1024,'KB',len(D),'things')
