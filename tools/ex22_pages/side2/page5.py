"""Side 2 of the folded sheet, sixth version (1 Jan 2027): the order the owner built row by row (page3.py), with the titles, the texts and the five lines of page4.py.
usage: page5.py out.html [names of drawings to draw again | all]      also writes out.json for the InDesign file"""
from page4 import *
import page4,red6
D.clear()
# the text of 06 in two halves, each beside its own map
BASE=dict(en='The base opened in June 1922. Before that, about 14 kilometres of roads crossed its land.',he='הבסיס נפתח ביוני 1922. לפני כן עברו בשטחו כ־14 ק״מ של דרכים.',ar='افتُتحت القاعدة في حزيران 1922. وقبل ذلك مرّ في أرضها نحو 14 كيلومترًا من الطرق.')
LINES={}
for l in('en','he','ar'):
    t=TX['06'][l]; cut={'en':' The base opened','he':' הבסיס נפתח','ar':' افتُتحت'}[l]; assert t.count(cut)==1; LINES[l]=t[:t.index(cut)]; assert t[t.index(cut)+1:]==BASE[l],(l,t[t.index(cut)+1:])
TX['06'].update(BASE)
U0=7.7; AX0=78.; PH_=(X[2],63.5,CW2,CW2*5060/6120); LK=(X[0],68.1,CW2,PH_[1]+PH_[3]-68.1)
def white(x,y,w,h): return f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" fill="#fff"/>'
def upper():
    M=(X[4],8.,CW,61.); add('old_map_1895_1920','Maps',white(*M)+part('m95_5',lambda o:m95(o,*M,img='m95n.png')[0]),M,solid=True); add('old_map_year','Captions',label(M[0],M[1]+M[3]+3.9,'1895–1920',7.6,RED,sp=.01,a='start'),(0,0,1,1))
    add('five_lines_map','Five lines',part('axes6',lambda o:axes4.axes_true(o,X[4],AX0,CW2)),(X[4],AX0,CW2,CW2*429.7/415.757),solid=True)
    fr=Frame(440060,4111740,6120/CW2,*PH_); add('photo_1956','Photo 1956',clip('h5',*PH_,img(O+'h56s.jpg',*PH_)+part('photo6',lambda o:f'<path d="{fr.area(base_of(o))}" fill="none" stroke="{BLK}" stroke-width=".35" stroke-linejoin="round"/>')),PH_,photo=(O+'h56s.jpg',*PH_))
    y=PH_[1]+PH_[3]+3.9; add('photo_year','Captions',label(X[2],y,'1956',7.6,RED,sp=.01,a='start')+label(X[2]+9.6,y-.1,'HOMES OF THAT TIME IN RED',5.4,RED,a='start'),(0,0,1,1))
    add('homes_by_decade','Drawings',bars(X[2],U0+48.6,CW,9.6).replace('>HOMES BY DECADE<','>TODAY’S HOMES, BY DECADE BUILT<'),(X[2]-.5,U0+32.2,CW+1,21),native=True)
    add('ten_links_map','Maps',white(*LK)+part('links5',lambda o:L10.links_big(o,*LK)),LK,solid=True); add('ten_links_year','Captions',label(X[0],y,'TRIPS A DAY, BOTH WAYS',5.4,RED,a='start')+label(X[0]+30.2,y,'FEBRUARY 2020',5.4,RED,a='start'),(0,0,1,1))
# ------------------------------------------------------------------ the lower half: a proposal with the parts of the fifth version that the upper half does not hold
T2=194.4; RB=(-BL,194.5,2*P_+BL,H+BL-194.5); FT=(2*P_-.2,273.,2*P_+.2,H+BL-273.); MX,MY=438823,4113418; LOW,LOWL='Lower half','Lower half labels'
def redmap(o):
    s,fr=red6.red6(o,*RB,MX,MY); return clip('r6',*RB,s+red6.fade(*RB,[([(-20,170),(180,170),(180,226),(126,226),(122,222.8),(61,222.8),(58.5,239.5),(-20,239.5)],2.3,.95),([(150.5,262),(180,262),(180,340),(150.5,340)],3.2,.95),([(122.5,314.6),(180,314.6),(180,345),(122.5,345)],1.2,.95)]))
def redlab():
    fr=Frame(MX,MY,50,*RB); L=lambda x,y,t,z=7.2,fill='#fff',halo=RED,hw=1.5,**k:label(x,y,t,z,fill,halo,hw,**k); I=lambda x,y,t,z,sp=0,hw=1.1,fill=RED:label(x,y,t,z,fill,'#fff',hw,sp=sp)
    s=L(80.1,230.4,'CHURRIANA',a='start')+L(116.2,242,'ARMILLA')+L(30.5,264.2,'LAS GABIAS')+L(80.1,314.2,'ALHENDÍN',a='start')+L(137.4,287.3,'OGÍJARES')
    s+=I(67.2,263.9,'41%',10.4)+I(67.2,266.5,'LAS GABIAS',5,.06)+I(84.9,258.4,'29%',10.2)+I(84.9,261.,'CHURRIANA',5,.05)+I(92.7,282.6,'25%',9.8)+I(92.7,285.2,'ALHENDÍN',5,.05)+I(99.,254.2,'3%',7,0,.8)+f'<path d="M97 293.6L99.2 294.5" stroke="{RED}" stroke-width=".35"/><path d="M99.5 294.65L103.2 296.2" stroke="{RED}" stroke-width="1.1"/><path d="M99.5 294.65L103.2 296.2" stroke="#fff" stroke-width=".35"/><circle cx="97" cy="293.6" r=".55" fill="{RED}"/>'+L(103.8,297.6,'2%',7,hw=1.4,sp=0,a='start')+I(64.2,258.9,'AIR BASE',8,.09,1.6,BLK)
    s+=L(64.3,277.6,'5.8 km',8,hw=1.3,sp=.02)+L(64.3,280.2,'ON FOOT',5,hw=1.1)+L(79.7,301.4,'3.9 km',7.4,hw=1.3,sp=.02,a='start')+L(79.7,304,'STRAIGHT',5,hw=1.1,a='start')
    a,b=fr.p(443544.4,4110469.2),fr.p(443565.4,4110993.8); s+=label(a[0]-2.3,a[1]+1.1,'C',7,BLK,'#fff',.9)+label(b[0]-2.4,b[1]+1.1,'D',7,BLK,'#fff',1.1)
    return s+f'<path d="M131.47 317.2H151.87" stroke="{RED}" stroke-width="1.9"/><path d="M131.67 317.2H151.67" stroke="#fff" stroke-width=".5"/>'+label(130.2,318,'1 km',6.2,'#fff',RED,1.1,sp=.02,a='end')
SY=270.6; SG=302.3
def note5():
    x=X[4]+98.27; r=X[4]+CW2; return label(x,SY-5.1,'13 STREETS AND PATHS',5.6,BLK,a='start',sp=.06)+label(x,SY-2.5,'STOP AT THE FENCE',5.6,BLK,a='start',sp=.06)+label(r,SY-2.5,'FENCE, 8.73 km',5.6,BLK,a='end',sp=.06)+f'<rect x="{f(r-13.5)}" y="{f(SY-6.65)}" width="1.6" height="1.6" fill="{mix(RED,.55)}"/>'+label(r,SY-5.1,'INDUSTRY',5.6,BLK,a='end',sp=.06)
def lower():
    D.insert(0,dict(name='streets',layer='Background',svg=part('back4',lambda o:'<!--split-->'.join(back(o,BL))).split('<!--split-->')[0],box=[-BL,-BL,W+2*BL,H+2*BL],hidden=False,dpi=300,solid=True))
    add('red_map','Lower half',part('red6',redmap)+redlab(),RB); add('red_foot',LOW,f'<rect x="{f(FT[0])}" y="{f(FT[1])}" width="{f(FT[2])}" height="{f(FT[3])}" fill="{RED}"/>',FT,native=True); FS=(2*P_+.1,FT[1]+.1,FT[2]-.3,FT[3]-.1); add('streets_on_red',LOW,f'<rect x="{f(FS[0])}" y="{f(FS[1])}" width="{f(FS[2])}" height="{f(FS[3])}" fill="{RED}"/>'+part('foot6',lambda o:red6.foot(o,*FS)),FS,dpi=400)
    add('fence_strip',LOW,part('strip6',lambda o:strip(o,X[4],SY,CW2,5.2,True)[0]).replace('<!--N-->',note5()),(X[4]-1.5,SY-11.2,CW2+3,25),native=True); add('section_C_D',LOW,part('sect6',lambda o:section(o,X[4],SG,CW2)),(X[4]-1,SG-18.5,CW2+2,34))
    q=(3.4,286.2,56.,31.5); add('plane',LOW,img(O+'plane.png',*q),q,photo=(O+'plane.png',*q))
def low_html():
    li=lambda L,d,x,w:f'<div class="fx" data-f="facts {d}" data-w="{w}" dir="{d}" style="left:{f(x)}mm;width:{f(w)}mm;top:213.6mm;display:block"><h4>{"AIR BASE" if d=="ltr" else "בסיס אווירי"}</h4><div class="l">'+''.join(f'<div>{a} | {v}</div>' for a,v in L)+'</div></div>'
    st=lambda i,x,y:f'<div class="pan" data-f="sentence {i}" style="left:{f(x)}mm;width:{f(CW)}mm;top:{f(y)}mm"><div class="st{" arb" if i==2 else ""}" style="margin:0" dir="{"ltr" if i==0 else "rtl"}" lang="{("en","he","ar")[i]}">{STM[i] if i==0 else STM[i].replace('. ','.<br>')}</div></div>'; pl=lambda i:f'<p class="{("en","he","ar")[i]}" dir="{"ltr" if i==0 else "rtl"}" lang="{("en","he","ar")[i]}">{nb(PLAN[i])}</p>'
    return block('09',X[2],T2)+block('10',X[3],T2)+st(0,X[0],197.7)+st(1,X[1],197.7)+st(2,X[1],210.4)+li(FEN,'ltr',5,24)+li(FHE,'rtl',32,24)+f'<div class="pan" data-f="plan en" style="left:{f(X[2])}mm;width:{f(CW)}mm;top:278.2mm"><div class="pl" style="margin:0">{pl(0)}</div></div><div class="pan" data-f="plan he ar" style="left:{f(X[3])}mm;width:{f(CW)}mm;top:278.2mm"><div class="pl" style="margin:0">{pl(1)}{pl(2)}</div></div><div class="src" data-f="sources" dir="ltr" style="left:{f(X[2])}mm;width:{f(CW)}mm;top:300.6mm">{SRC4.replace(' ·','&nbsp;·').replace('4.27, 4.28','4.27,&nbsp;4.28')}</div>'
def html5():
    e,h,a=(f'<p class="{c}" dir="{r}" lang="{c}">{nb(LINES[c])}</p>' for c,r in(('en','ltr'),('he','rtl'),('ar','rtl')))
    return block('06',X[5],U0)+''.join(f'<div class="sec" data-f="{n}" style="left:{f(X[i])}mm;top:{f(AX0+CW2*429.7/415.757+3.6)}mm;width:{f(CW)}mm"><div class="bd" style="margin:0">{t}</div></div>' for n,i,t in(('lines en',4,e),('lines he ar',5,h+a)))+block('07',X[2],U0,CW2,True)+block('08',X[0],U0,CW2,True)
def write(fn,h):
    s=''.join(d['svg'] if not d['hidden'] else '' for d in D); open(fn,'w').write(f'<!doctype html><html lang="en"><meta charset="utf-8"><title>Granada, side 2</title><style>{css4()}</style><body><svg class="pg" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {page2.W} {page2.H}">{s}</svg>{h}</body></html>'); json.dump(D,open(fn.replace('.html','.json'),'w')); print('written',os.path.basename(fn),os.path.getsize(fn)//1024,'KB',len(D),'things')
if __name__=='__main__':
    upper(); write(OUT,html5()); lower(); write(OUT.replace('p5.html','p6.html'),html5()+low_html())         # p5 = the upper half alone, as in the owner's picture; p6 = with the proposal for the lower half
