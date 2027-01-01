"""Side 2 of the folded sheet, seventh version (1 Jan 2027): the red column of page4.py on the left without the large red map, 08 in one column beside it, 09 under 07, 10 under 08, and one long section along the foot of the sheet.
usage: page6.py out.html [names of drawings to draw again | all]      also writes out.json for the InDesign file (idml5.py)"""
from page5 import *
import page5,longsec,fence10,series1 as series
from shapely.geometry import LineString
from shapely.ops import unary_union,linemerge
import os; MI=1 if os.environ.get('TODAY')=='left' else 3      # the map of today: columns 4 and 5 under the photo of 1956 (right), or columns 2 and 3 under the trips map (TODAY=left); the text of 10 takes the other pair
COL_=(-BL,-BL,P_+BL,H+2*BL); K=(X[1],85.5,CW2,PH_[1]+PH_[3]-85.5); X0_,Y1_,M_=436950,4115560,92; L10.Z=1.2; L10.PROT='#F4D8D4'; L10.GAPS=[(82.4,54.6,94.3,62.4),(91.1,82.4,106.2,94)]; L10.COL.update({k:(L10.COL[k][0],L10.COL[k][1]+d,L10.COL[k][2]) for k,d in (('CHURRIANA',-1.1),('ARMILLA',1))}); LS=(P_,266.,W+BL-P_,H+BL-266.); YL=305.; L10.LW,L10.DOT=.5,.95
MH=61.; B06=MH+8+8.6; AH=CW/415.757*429.7; AY=132.; BS=(5.,150.,68.3,39.5); R2,R3=100.2,192.7                                                  # the owner's notes of 1 Jan 2027: old map above the text of 06, the five lines small under it, the shares on the red column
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
    w=X[1]+CW-RX; s=block('09',RX,R2,w,True)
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
def sheet():
    upper(); D[:]=[d for d in D if not d['name'].startswith(('ten_links','old_map','five_lines','photo','homes'))]
    MT=(8.,100.5,193.)                                      # the three maps, one under the other in columns 4-5: the same frame and scale
    for n,y0,fn in zip(('map_1956','map_trips','map_today'),MT,(series.old,series.trips,series.now)):
        b=(X[3],y0,CW2,series.H_); add(n,'Maps',part('ser2_'+n,lambda o,fn=fn,y0=y0:clip(n,*b,fn(o,X[3],y0))),b,solid=True)
    y=[v+series.H_+3.9 for v in MT]; cw=lambda x,y,t:label(x,y-.1,t,5.4,RED,a='start'); yr=lambda y,t:label(X[3],y,t,7.6,RED,sp=.01,a='start'); key=lambda n,x,y,c:add(n,'Drawings',f'<rect x="{f(x)}" y="{f(y-1.75)}" width="2.8" height="1.75" fill="{c}" stroke="{RED}" stroke-width=".1"/>',(x-.1,y-1.85,3,1.95),native=True)
    add('key_streets','Drawings',f'<rect x="{f(X[4])}" y="{f(y[0]-1.05)}" width="2.8" height=".3" fill="#B5AFA6"/>',(X[4]-.1,y[0]-1.3,3,.8),native=True); key('key_fields',X[4],y[1],series.PK); key('key_old',X[3]+9.6,y[0],RED); key('key_now',X[3]+11.4,y[2],RED); key('key_possible',X[3]+48.4,y[2],fence10.PLANNED); add('bead','Drawings',fence10.bead_path(X[4]+12.4,y[2]-.95),(X[4]+11.2,y[2]-2.15,2.4,2.4),native=True)
    add('map_words','Captions',yr(y[0],'1956')+cw(X[3]+13.6,y[0],'HOMES OF THE FIVE TOWNS')+cw(X[4]+4,y[0],'STREETS OF TODAY')+yr(y[1],'2020')+cw(X[3]+9.6,y[1],'TRIPS A DAY IN FEBRUARY, BOTH WAYS')+cw(X[4]+4,y[1],'FIELDS PROTECTED BY THE PLAN OF 1999')+yr(y[2],'TODAY')+cw(X[3]+15.4,y[2],'HOMES OF THE FIVE TOWNS')+cw(X[3]+52.4,y[2],'NOT BUILT')+cw(X[4]+14.6,y[2],'13 STREETS AND PATHS STOP AT THE FENCE'),(0,0,1,1))
    add('homes_by_decade','Drawings',bars(X[1],U0+48.6,CW,9.6).replace('>HOMES BY DECADE<','>TODAY’S HOMES, BY DECADE BUILT<'),(X[1]-.5,U0+32.2,CW+1,21),native=True)
    M=(X[5],8.,CW,MH); add('old_map_1895_1920','Maps',white(*M)+part('m95_7',lambda o:m95(o,*M,img='m95n.png')[0]),M,solid=True); add('old_map_year','Captions',label(M[0],M[1]+M[3]+3.9,'1895–1920',7.6,RED,sp=.01,a='start'),(0,0,1,1))
    add('five_lines_map','Five lines',part('axes_owner_v6',lambda o:axes4.axes_owner(o,X[5],AY,CW)),(X[5],AY,CW,AH),solid=True)
    D.insert(0,dict(name='streets',layer='Background',svg=part('back4',lambda o:'<!--split-->'.join(back(o,BL))).split('<!--split-->')[0],box=[-BL,-BL,W+2*BL,H+2*BL],hidden=False,dpi=300,solid=True))
    D.insert(1,dict(name='red_column',layer='Background',svg=f'<rect x="{f(COL_[0])}" y="{f(COL_[1])}" width="{f(COL_[2])}" height="{f(COL_[3])}" fill="{RED}"/>',box=[round(v,3) for v in COL_],hidden=False,native=True))
    F_=(COL_[0],COL_[1],COL_[2]-.1,COL_[3]); D.insert(2,dict(name='streets_on_red',layer='Background',svg=f'<rect x="{f(F_[0])}" y="{f(F_[1])}" width="{f(F_[2])}" height="{f(F_[3])}" fill="{RED}"/>'+part('foot7',lambda o:red6.foot(o,*F_,X0=444143,Y1=4115250)),box=[round(v,3) for v in F_],hidden=False,dpi=400,solid=True))
    add('long_section','Drawings',part('long7',lambda o:longsec.draw(o,P_,W+BL,YL,H+BL)[0]),LS); ln,tx=longsec.words(o_(),P_,W+BL,YL,label); add('long_section_lines','Drawings',ln,LS,native=True); add('long_section_words','Captions',tx,(0,0,1,1))
    add('shares','Drawings',part('shares10',lambda o:shares(o,*BS)[0])+label(9.1,BS[1]+BS[3]+3.4,'SHARES OF THE BASE’S LAND',5.4,'#fff',a='start'),BS,native=True)
    q=(1.6,2.4,79.6,44.78); add('plane','Drawings',img(O+'plane.png',*q),q,photo=(O+'plane.png',*q))
def o_():
    from base2 import data; return data()
def words():
    e,h,a=(f'<p class="{c}" dir="{r}" lang="{c}">{nb(LINES[c])}</p>' for c,r in(('en','ltr'),('he','rtl'),('ar','rtl')))
    s=block('06',X[5],B06)+''.join(f'<div class="sec" data-f="{n}" style="left:{f(X[i])}mm;top:{f(AY+AH+3.4)}mm;width:{f(CW)}mm"><div class="bd" style="margin:0">{t}</div></div>' for n,i,t in(('lines all',5,h+e+a),))+block('07',X[1],U0,CW2,True)+block('08',X[2],R2)+block09()+block('10',X[1],R3,CW2,True)
    pl=''.join(f'<p class="{c}" dir="{d}" lang="{c}">{nb(PLAN[i])}</p>' for i,c,d in((1,'he','rtl'),(0,'en','ltr'),(2,'ar','rtl'))); c0='left:9.1mm;width:60.6mm;top'
    st=lambda n,y,i,l,d,k='':f'<div class="pan" data-f="sentence {l}" style="left:{9.1 if i==0 else 4.7}mm;width:{67 if i==0 else 65}mm;top:{y}mm"><div class="st{k}" style="margin:0" dir="{d}" lang="{l}">{STM[i] if i==0 else STM[i].replace(". ",".<br>")}</div></div>'
    li=lambda L,d,x,w:f'<div class="fx" data-f="facts {d}" dir="{d}" style="left:{f(x)}mm;width:{f(w)}mm;top:273.6mm;display:block"><h4>{"AIR BASE" if d=="ltr" else "בסיס אווירי"}</h4><div class="l">'+''.join(f'<div>{q} | {v}</div>' for q,v in L)+'</div></div>'
    return s+st('he',51.2,1,'he','rtl')+st('en',66.6,0,'en','ltr')+st('ar',82.,2,'ar','rtl',' arb')+f'<div class="pan" data-f="plan all" style="{c0}:215.6mm"><div class="pl" style="margin:0">{pl}</div></div>'+li(FEN,'ltr',9.1,26)+li(FHE,'rtl',43.7,26)+f'<div class="src" data-f="sources" dir="ltr" style="{c0}:300.6mm">{SRC4.replace(" ·","&nbsp;·").replace("4.27, 4.28","4.27,&nbsp;4.28")}</div>'
if __name__=='__main__': sheet(); write(OUT,words())
