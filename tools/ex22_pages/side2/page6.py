"""Side 2 of the folded sheet, seventh version (1 Jan 2027): the red column of page4.py on the left without the large red map, 08 in one column beside it, 09 under 07, 10 under 08, and one long section along the foot of the sheet.
usage: page6.py out.html [names of drawings to draw again | all]      also writes out.json for the InDesign file (idml5.py)"""
from page5 import *
import page5,longsec,fence10,series1
from shapely.geometry import LineString
from shapely.ops import unary_union,linemerge
import os; MI=1 if os.environ.get('TODAY')=='left' else 3      # the map of today: columns 4 and 5 under the photo of 1956 (right), or columns 2 and 3 under the trips map (TODAY=left); the text of 10 takes the other pair
COL_=(-BL,-BL,P_+BL,H+2*BL); K=(X[1],85.5,CW2,PH_[1]+PH_[3]-85.5); X0_,Y1_,M_=436950,4115560,92; L10.SIDE1=True; L10.PROT='#F2D5D1'; PHOTO=os.environ.get('PHOTO')=='1'      # 1956: the photo, or the homes drawn as on side 1
L10.Z=1.2; L10.GAPS=[(82.4,54.6,94.3,62.4),(91.1,82.4,106.2,94)]; L10.COL.update({k:(L10.COL[k][0],L10.COL[k][1]+d,L10.COL[k][2]) for k,d in (('CHURRIANA',-1.1),('ARMILLA',1))}); LS=(P_,266.,W+BL-P_,H+BL-266.); YL=305.; L10.LW,L10.DOT=.7,1.05
MH=61.; B06=MH+8+8.6; AH=CW/415.757*429.7; AY=132.; BS=(5.,60.,68.3,39.5)                                                  # the owner's notes of 1 Jan 2027: old map above the text of 06, the five lines small under it, the shares on the red column
L10.ONLY=('ARMILLA','LAS GABIAS','CHURRIANA','OGÍJARES')      # the owner's marks on sheet-side2-v4: only the towns of the base
for l,a,b in (('en','lead to the city. None of the ten on this map joins two towns.','lead to the city, not from town to town.'),('he','לעיר. אף אחד מהעשרה שבמפה לא מחבר בין שתי עיירות.','לעיר, ולא מעיירה לעיירה.'),('ar','إلى المدينة. ولا يربط أي من العشرة على الخريطة بين بلدتين.','إلى المدينة، لا من بلدة إلى بلدة.')):
    assert TX['08'][l].count(a)==1,(l,TX['08'][l]); TX['08'][l]=TX['08'][l].replace(a,b)
for l,a,b in (('en','ourselves: it passes beside today’s air base.','ourselves, towards Churriana de la Vega.'),('he','את אחד מהם המשכנו בעצמנו: הוא עובר ליד הבסיס האווירי של היום.','את אחד מהם המשכנו בעצמנו, לכיוון צ׳וריאנה דה לה וגה.'),('ar','بأنفسنا، وهو يمر بجانب القاعدة الجوية الحالية.','بأنفسنا، باتجاه تشوريانا دي لا فيغا.')):
    assert LINES[l].count(a)==1,(l,LINES[l]); LINES[l]=LINES[l].replace(a,b)
# 10 over two columns (the owner's note on sheet-side2-v11): more to read at the same size. Classes of the fence and the thirteen ends: tools/build_base_edge.py; six ends lie on 430 m of the east side, none on 3.1 km of the river side; heights: flight_ceiling.py; 20 m = six floors of 3.2 m
TX['10'].update(
 en='Homes stand along 42% of the fence, and open land along another 33%. Thirteen streets and paths stop at it. Six of them end close together on the east side, within 450 metres. On the river side there is not one for three kilometres. Above the fence there is a second border, the flight limit. In front of the runway it is only about 20 metres high at the north fence, or about six floors, and about 15 metres at the south fence. Farther away it rises. It sets how high people may build near the base. The State renewed it in 2019.',
 he='לאורך 42% מהגדר עומדים בתים, ולאורך עוד 33% שטח פתוח. 13 רחובות ושבילים נעצרים בה. שישה מהם נגמרים זה ליד זה בצד המזרחי, לאורך 450 מ׳. בצד הנחל אין אף אחד לאורך 3 ק״מ. מעליה גבול שני: מגבלת הטיסה. מול המסלול גובהה רק כ־20 מ׳ ליד הגדר הצפונית, כשש קומות, וכ־15 מ׳ ליד הגדר הדרומית. רחוק יותר היא עולה. היא קובעת כמה גבוה מותר לבנות ליד הבסיס. המדינה חידשה אותה ב־2019.',
 ar='تمتد البيوت على طول 42٪ من السياج، وعلى طول 33٪ أخرى أرض مفتوحة. يتوقف عنده 13 شارعًا وممرًا، ستة منها تنتهي متقاربة في الجهة الشرقية، على طول 450 مترًا. وفي جهة النهر لا يوجد أي منها على طول ثلاثة كيلومترات. وفوق السياج حدّ ثانٍ هو حدّ الطيران. أمام المدرج يبلغ ارتفاعه نحو 20 مترًا فقط عند السياج الشمالي، أي نحو ستة طوابق، ونحو 15 مترًا عند السياج الجنوبي، ثم يرتفع كلما ابتعدنا. وهو يحدد الارتفاع المسموح به للبناء قرب القاعدة. جدّدته الدولة عام 2019.')
RX,RW=9.1,60.6                                                                            # the English of 09 on the red column, its Hebrew and Arabic in column 2
def block09():
    w=X[1]+CW-RX; s=block('09',RX,U0,w,True)
    for a,b in ((f'grid-template-columns:{f(CW)}mm {f(CW)}mm;column-gap:10mm',f'grid-template-columns:{f(RW)}mm {f(CW)}mm;column-gap:{f(w-RW-CW)}mm'),('<b dir="ltr">','<b dir="ltr" style="color:#fff">'),('<p class="en"','<p style="color:#fff" class="en"')): assert s.count(a)==1,a; s=s.replace(a,b)
    return s
def shares(o,x0,y0,w,h,m=78):
    """the land of the base and its five towns, white on the red column"""
    b=base_of(o); c=b.bounds; fr=Frame((c[0]+c[2])/2-w*m/2,c[3]+1.2*m,m,x0+1,y0,w,h); inl=unary_union([v.boundary for v in MUNI_PIECES().values()]).difference(b.boundary.buffer(3)); inl=linemerge(inl) if inl.geom_type=='MultiLineString' else inl
    s=f'<path d="{fr.area(b.simplify(3))}" fill="#fff"/><path d="{fr.line(inl.simplify(6))}" fill="none" stroke="{RED}" stroke-width=".5" stroke-linejoin="round"/>'
    return s+names(fr),fr
def names(fr):
    s=''
    for n,v,a,e,dx,dy in (('CHURRIANA',29,'end',(442890,4110650),-6,-2.6),('LAS GABIAS',41,'end',(441930,4109900),-3,3),('ARMILLA',3,'start',(443900,4110600),5.6,-.8),('ALHENDÍN',25,'start',(443950,4109300),5,0),('OGÍJARES',2,'start',(443800,4108400),5.5,1)):
        x,y=fr.p(*e); k=1 if a=='start' else -1; s+=f'<path d="M{f(x)} {f(y)}L{f(x+dx)} {f(y+dy)}" stroke="#fff" stroke-width=".25" fill="none"/>'+label(x+dx+k*.8,y+dy+.5,f'{v}%',9.6,'#fff',sp=0,a=a)+label(x+dx+k*.8,y+dy+2.9,n,5.3,'#fff',sp=.05,a=a)
    return s
def MUNI_PIECES():
    from parts import PIECE; return PIECE
def one(o,fn,fr,b,tw):
    """a map of series1.py on the frame and place it has on this sheet"""
    series1.FR=fr; series1.HOMES_ALL=True; series1.TW.clear(); series1.TW.update(tw); s=clip('o'+fn.__name__,*b,fn(o,b[0],b[1])); series1.FR=None; return s
def sheet():
    upper(); D[:]=[d for d in D if not d['name'].startswith(('ten_links','old_map','five_lines','photo','homes'))]
    G7=(X[3],*PH_[1:]); fr=Frame(440060,4111740,6120/CW2,*G7);
    if PHOTO: add('photo_1956','Photo 1956',clip('h5',*G7,img(O+'h56s.jpg',*G7)+part('photo7',lambda o:f'<path d="{fr.area(base_of(o))}" fill="none" stroke="{BLK}" stroke-width=".35" stroke-linejoin="round"/>')),G7,photo=(O+'h56s.jpg',*G7))      # 07 in columns 4-5, as the owner drew it
    else: add('map_1956','Maps',part('m56_side1',lambda o:one(o,series1.old,fr,G7,dict(CHURRIANA=(441700,4111300),ARMILLA=(444950,4110480),ALHENDÍN=(443420,4106980),OGÍJARES=(445080,4108420),**{'LAS GABIAS':(440700,4109540)}))),G7,solid=True)
    y=G7[1]+G7[3]+3.9; add('photo_year','Captions',label(X[3],y,'1956',7.6,RED,sp=.01,a='start')+label(X[3]+9.6,y-.1,'HOMES OF THAT TIME IN RED',5.4,RED,a='start')+('' if PHOTO else label(X[4]+4,y-.1,'STREETS OF TODAY',5.4,RED,a='start')),(0,0,1,1))
    if not PHOTO: add('key_streets','Drawings',f'<rect x="{f(X[4])}" y="{f(y-1.05)}" width="2.8" height=".3" fill="#B5AFA6"/>',(X[4]-.1,y-1.3,3,.8),native=True)
    N=(X[MI],193.,CW2,79.); add('fence_map','Maps',part('today_side1_'+str(MI),lambda o:one(o,series1.now,Frame(fence10.FR_[0],fence10.FR_[3],6120/CW2,*N),N,dict(CHURRIANA=(442130,4110930),ARMILLA=(444980,4110420),ALHENDÍN=(442560,4107960),OGÍJARES=(445280,4108560),**{'LAS GABIAS':(440760,4109930)}))),N,solid=True); y=N[1]+N[3]+3.9
    add('fence_map_key','Drawings',f'<rect x="{f(X[MI]+31.4)}" y="{f(y-1.75)}" width="2.8" height="1.75" fill="{fence10.PLANNED}" stroke="{RED}" stroke-width=".1"/>',(X[MI]+31.3,y-1.85,3,1.95),native=True)
    add('fence_map_bead','Drawings',fence10.bead_path(X[MI+1]+1,y-.95),(X[MI+1]-.2,y-2.15,2.4,2.4),native=True)
    add('fence_map_words','Captions',label(X[MI+1]+3.2,y-.1,'13 STREETS AND PATHS STOP AT THE FENCE',5.4,RED,a='start')+label(X[MI],y,'TODAY',7.6,RED,sp=.01,a='start')+label(X[MI]+11.4,y-.1,'HOMES IN RED',5.4,RED,a='start')+label(X[MI]+35.4,y-.1,'POSSIBLE HOMES, NOT BUILT',5.4,RED,a='start'),(0,0,1,1))
    add('homes_by_decade','Drawings',bars(X[3],U0+48.6,CW,9.6).replace('>HOMES BY DECADE<','>TODAY’S HOMES, BY DECADE BUILT<'),(X[3]-.5,U0+32.2,CW+1,21),native=True)
    M=(X[5],8.,CW,MH); add('old_map_1895_1920','Maps',white(*M)+part('m95_main',lambda o:m95(o,*M,img='m95n.png',only=__import__('roads95').MAIN)[0]),M,solid=True); add('old_map_year','Captions',label(M[0],M[1]+M[3]+3.9,'1895–1920',7.6,RED,sp=.01,a='start')+label(M[0]+16.4,M[1]+M[3]+3.8,'MAIN ROADS IN RED',5.4,RED,a='start'),(0,0,1,1))
    add('five_lines_map','Five lines',part('axes_owner_v6',lambda o:axes4.axes_owner(o,X[5],AY,CW)),(X[5],AY,CW,AH),solid=True)
    D.insert(0,dict(name='streets',layer='Background',svg=part('back4',lambda o:'<!--split-->'.join(back(o,BL))).split('<!--split-->')[0],box=[-BL,-BL,W+2*BL,H+2*BL],hidden=False,dpi=300,solid=True))
    D.insert(1,dict(name='red_column',layer='Background',svg=f'<rect x="{f(COL_[0])}" y="{f(COL_[1])}" width="{f(COL_[2])}" height="{f(COL_[3])}" fill="{RED}"/>',box=[round(v,3) for v in COL_],hidden=False,native=True))
    F_=(COL_[0],COL_[1],COL_[2]-.1,COL_[3]); D.insert(2,dict(name='streets_on_red',layer='Background',svg=f'<rect x="{f(F_[0])}" y="{f(F_[1])}" width="{f(F_[2])}" height="{f(F_[3])}" fill="{RED}"/>'+part('foot7',lambda o:red6.foot(o,*F_,X0=444143,Y1=4115250)),box=[round(v,3) for v in F_],hidden=False,dpi=400,solid=True))
    add('ten_links_map','Maps',white(*K)+part('links_side1',lambda o:L10.links_col(o,*K,X0=X0_,Y1=Y1_,m_=M_)),K,solid=True); y=K[1]+K[3]+3.9; add('ten_links_key','Drawings',f'<rect x="{f(X[2])}" y="{f(y-1.65)}" width="2.8" height="1.75" fill="{L10.PROT}" stroke="#CC9C97" stroke-width=".1"/>',(X[2]-.1,y-1.75,3,1.95),native=True); add('ten_links_year','Captions',label(X[2]+4,y,'FIELDS PROTECTED BY THE PLAN OF 1999',5.4,RED,a='start')+label(K[0],y,'TRIPS A DAY, BOTH WAYS',5.4,RED,a='start')+label(K[0]+30.2,y,'FEBRUARY 2020',5.4,RED,a='start'),(0,0,1,1))
    add('long_section','Drawings',part('long7',lambda o:longsec.draw(o,P_,W+BL,YL,H+BL)[0]),LS); ln,tx=longsec.words(o_(),P_,W+BL,YL,label); add('long_section_lines','Drawings',ln,LS,native=True); add('long_section_words','Captions',tx,(0,0,1,1))
    add('shares','Drawings',part('shares9',lambda o:shares(o,*BS)[0])+label(9.1,BS[1]+BS[3]+3.4,'SHARES OF THE BASE’S LAND',5.4,'#fff',a='start'),BS,native=True)
    q=(1.6,114.6,79.6,44.78); add('plane','Drawings',img(O+'plane.png',*q),q,photo=(O+'plane.png',*q))
def o_():
    from common import data; return data()
def words():
    e,h,a=(f'<p class="{c}" dir="{r}" lang="{c}">{nb(LINES[c])}</p>' for c,r in(('en','ltr'),('he','rtl'),('ar','rtl')))
    s=block('06',X[5],B06)+''.join(f'<div class="sec" data-f="{n}" style="left:{f(X[i])}mm;top:{f(AY+AH+3.4)}mm;width:{f(CW)}mm"><div class="bd" style="margin:0">{t}</div></div>' for n,i,t in(('lines all',5,h+e+a),))+block('07',X[3],U0,CW2,True)+block('08',X[2],U0)+block09()+block('10',X[4-MI],T2,CW2,True)
    pl=''.join(f'<p class="{c}" dir="{d}" lang="{c}">{nb(PLAN[i])}</p>' for i,c,d in((1,'he','rtl'),(0,'en','ltr'),(2,'ar','rtl'))); c0='left:9.1mm;width:60.6mm;top'
    st=lambda n,y,i,l,d,k='':f'<div class="pan" data-f="sentence {l}" style="left:{9.1 if i==0 else 4.7}mm;width:{67 if i==0 else 65}mm;top:{y}mm"><div class="st{k}" style="margin:0" dir="{d}" lang="{l}">{STM[i] if i==0 else STM[i].replace(". ",".<br>")}</div></div>'
    li=lambda L,d,x,w:f'<div class="fx" data-f="facts {d}" dir="{d}" style="left:{f(x)}mm;width:{f(w)}mm;top:273.6mm;display:block"><h4>{"AIR BASE" if d=="ltr" else "בסיס אווירי"}</h4><div class="l">'+''.join(f'<div>{q} | {v}</div>' for q,v in L)+'</div></div>'
    return s+st('he',166.6,1,'he','rtl')+st('en',182.,0,'en','ltr')+st('ar',197.4,2,'ar','rtl',' arb')+f'<div class="pan" data-f="plan all" style="{c0}:215.6mm"><div class="pl" style="margin:0">{pl}</div></div>'+li(FEN,'ltr',9.1,26)+li(FHE,'rtl',43.7,26)+f'<div class="src" data-f="sources" dir="ltr" style="{c0}:300.6mm">{SRC4.replace(" ·","&nbsp;·").replace("4.27, 4.28","4.27,&nbsp;4.28")}</div>'
if __name__=='__main__': sheet(); write(OUT,words())
