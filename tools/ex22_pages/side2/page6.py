"""Side 2 of the folded sheet, seventh version (1 Jan 2027): the red column of page4.py on the left without the large red map, 08 in one column beside it, 09 and 10 under 08 and 07.
usage: page6.py out.html [names of drawings to draw again | all]      also writes out.json for the InDesign file (idml5.py)"""
from page5 import *
import page5
from shapely.geometry import LineString
from shapely.ops import unary_union,linemerge
COL_=(-BL,-BL,P_+BL,H+2*BL); K=(X[1],85.5,CW,PH_[1]+PH_[3]-85.5); Y1_=4116830; L10.GAPS=[(a,c+(Y1_-4116350)/140,d,e+(Y1_-4116350)/140) for a,c,d,e in L10.GAPS]; SY,SG=290.,302.3
def shares(o,x0,y0,w,h,m=86):
    """the land of the base and its five towns, and the line of the section"""
    b=base_of(o); c=b.bounds; fr=Frame((c[0]+c[2])/2-w*m/2,c[3]+1.2*m,m,x0,y0,w,h); inl=unary_union([v.boundary for v in MUNI_PIECES().values()]).difference(b.boundary.buffer(3)); inl=linemerge(inl) if inl.geom_type=='MultiLineString' else inl
    s=f'<path d="{fr.area(b.simplify(3))}" fill="#fff"/><path d="{fr.line(inl.simplify(6))}" fill="none" stroke="{RED}" stroke-width=".35" stroke-linejoin="round"/><path d="{fr.area(b.simplify(3))}" fill="none" stroke="{BLK}" stroke-width=".6" stroke-linejoin="round"/>'
    a,d=fr.p(443544.4,4110469.2),fr.p(443565.4,4110993.8); return s+f'<path d="M{f(a[0])} {f(a[1])}L{f(d[0])} {f(d[1])}" stroke="{BLK}" stroke-width=".3"/>'+label(a[0]-1.2,a[1]+1.4,'C',5.6,BLK,a='end')+label(d[0]-1.1,d[1]+.4,'D',5.6,BLK,a='end')+names(fr),fr
def names(fr):
    s=''
    for n,v,a,e,dx,dy in (('CHURRIANA',29,'end',(442890,4110650),-6,-2.6),('LAS GABIAS',41,'end',(441930,4109900),-3,3),('ARMILLA',3,'start',(443900,4110600),5.6,-.8),('ALHENDÍN',25,'start',(443950,4109300),5,0),('OGÍJARES',2,'start',(443800,4108400),5.5,1)):
        x,y=fr.p(*e); k=1 if a=='start' else -1; s+=f'<path d="M{f(x)} {f(y)}L{f(x+dx)} {f(y+dy)}" stroke="{BLK}" stroke-width=".2" fill="none"/>'+label(x+dx+k*.8,y+dy+.5,f'{v}%',9,RED,sp=0,a=a)+label(x+dx+k*.8,y+dy+2.9,n,5.3,BLK,sp=.05,a=a)
    return s
def MUNI_PIECES():
    from parts import PIECE; return PIECE
def sheet():
    upper(); D[:]=[d for d in D if not d['name'].startswith('ten_links')]
    D.insert(0,dict(name='streets',layer='Background',svg=part('back4',lambda o:'<!--split-->'.join(back(o,BL))).split('<!--split-->')[0],box=[-BL,-BL,W+2*BL,H+2*BL],hidden=False,dpi=300,solid=True))
    D.insert(1,dict(name='red_column',layer='Background',svg=f'<rect x="{f(COL_[0])}" y="{f(COL_[1])}" width="{f(COL_[2])}" height="{f(COL_[3])}" fill="{RED}"/>',box=[round(v,3) for v in COL_],hidden=False,native=True))
    F_=(COL_[0],COL_[1],COL_[2]-.1,COL_[3]); D.insert(2,dict(name='streets_on_red',layer='Background',svg=f'<rect x="{f(F_[0])}" y="{f(F_[1])}" width="{f(F_[2])}" height="{f(F_[3])}" fill="{RED}"/>'+part('foot7',lambda o:red6.foot(o,*F_,X0=444143,Y1=4115250)),box=[round(v,3) for v in F_],hidden=False,dpi=400,solid=True))
    add('ten_links_map','Maps',white(*K)+part('links7',lambda o:L10.links_col(o,*K,Y1=Y1_)),K,solid=True); y=K[1]+K[3]+3.9; add('ten_links_year','Captions',label(K[0],y,'TRIPS A DAY, BOTH WAYS',5.4,RED,a='start')+label(K[0]+30.2,y,'FEBRUARY 2020',5.4,RED,a='start'),(0,0,1,1))
    page5.SY=SY
    add('fence_strip','Drawings',part('strip7',lambda o:strip(o,X[2],SY,CW2,5.2,True)[0]).replace('<!--N-->',note7()),(X[2]-1.5,SY-11.2,CW2+3,25),native=True); add('section_C_D','Drawings',part('sect6',lambda o:section(o,X[4],SG,CW2)),(X[4]-1,SG-18.5,CW2+2,34))
    add('shares','Drawings',part('shares7',lambda o:shares(o,X[1],274.4,CW,43.)[0]),(X[1],274,CW,43),native=True)
    q=(1.6,114.6,79.6,44.78); add('plane','Drawings',img(O+'plane.png',*q),q,photo=(O+'plane.png',*q))
def note7():
    x=X[2]+98.27; r=X[2]+CW2; return label(x,SY-5.1,'13 STREETS AND PATHS',5.6,BLK,a='start',sp=.06)+label(x,SY-2.5,'STOP AT THE FENCE',5.6,BLK,a='start',sp=.06)+label(r,SY-2.5,'FENCE, 8.73 km',5.6,BLK,a='end',sp=.06)+f'<rect x="{f(r-13.5)}" y="{f(SY-6.65)}" width="1.6" height="1.6" fill="{mix(RED,.55)}"/>'+label(r,SY-5.1,'INDUSTRY',5.6,BLK,a='end',sp=.06)
def words():
    e,h,a=(f'<p class="{c}" dir="{r}" lang="{c}">{nb(LINES[c])}</p>' for c,r in(('en','ltr'),('he','rtl'),('ar','rtl')))
    s=block('06',X[5],U0)+''.join(f'<div class="sec" data-f="{n}" style="left:{f(X[i])}mm;top:{f(AX0+CW2*429.7/415.757+3.6)}mm;width:{f(CW)}mm"><div class="bd" style="margin:0">{t}</div></div>' for n,i,t in(('lines en',4,e),('lines he ar',5,h+a)))+block('07',X[2],U0,CW2,True)+block('08',X[1],U0)+block('09',X[1],T2)+block('10',X[2],T2,CW2,True)
    pl=''.join(f'<p class="{c}" dir="{d}" lang="{c}">{nb(PLAN[i])}</p>' for i,c,d in((1,'he','rtl'),(0,'en','ltr'),(2,'ar','rtl'))); c0='left:9.1mm;width:60.6mm;top'
    st=lambda n,y,i,l,d,k='':f'<div class="pan" data-f="sentence {l}" style="left:{9.1 if i==0 else 4.7}mm;width:{67 if i==0 else 65}mm;top:{y}mm"><div class="st{k}" style="margin:0" dir="{d}" lang="{l}">{STM[i] if i==0 else STM[i].replace(". ",".<br>")}</div></div>'
    li=lambda L,d,x,w:f'<div class="fx" data-f="facts {d}" dir="{d}" style="left:{f(x)}mm;width:{f(w)}mm;top:273.6mm;display:block"><h4>{"AIR BASE" if d=="ltr" else "בסיס אווירי"}</h4><div class="l">'+''.join(f'<div>{q} | {v}</div>' for q,v in L)+'</div></div>'
    return s+st('he',166.6,1,'he','rtl')+st('en',182.,0,'en','ltr')+st('ar',197.4,2,'ar','rtl',' arb')+f'<div class="pan" data-f="plan all" style="{c0}:215.6mm"><div class="pl" style="margin:0">{pl}</div></div>'+li(FEN,'ltr',9.1,26)+li(FHE,'rtl',43.7,26)+f'<div class="src" data-f="sources" dir="ltr" style="{c0}:300.6mm">{SRC4.replace(" ·","&nbsp;·").replace("4.27, 4.28","4.27,&nbsp;4.28")}</div>'
if __name__=='__main__': sheet(); write(OUT,words())
