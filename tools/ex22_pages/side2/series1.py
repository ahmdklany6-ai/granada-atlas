"""The three maps of series.py (1956, trips, today; one frame, one scale) in the language of the maps on side 1 of the sheet: white ground, thin grey streets, one subject in solid red, black names. The land of the base is the light grey of side 1."""
from series import *
import series,homes56
FR=None; HOMES_ALL=False      # page6.py: its own frame for a map; all homes on the frame, or only those of the five towns
def frame(x0,y0): return FR or series.frame(x0,y0)
def air(fr,o): q=base_of(o).centroid; return label(fr.x(q.x)-(8.2 if FR else .6),fr.y(q.y)-(6 if FR else 0),'AIR BASE',6.4,BLK,sp=.05)
LAND='#E9E7E2'; VG='#8D877F'; PK='#F2D5D1'
def homes_1956():
    """the built blocks of 1956 (homes56.py, pic56.py) as outlines"""
    q=.75; g=cv2.imread(T+'p56/all.png',0); m=np.zeros(g.shape,np.uint8); P=lambda r:np.array([((x-440000)/q,(4112100-y)/q) for x,y in r],np.int32); A,Hh=homes56.world()
    for r in A: cv2.fillPoly(m,[P(r)],255)
    for r in Hh: cv2.fillPoly(m,[P(r)],0)
    s=cv2.GaussianBlur(g,(0,0),1.6).astype(np.float32); loc=cv2.GaussianBlur(g.astype(np.float32),(0,0),45)
    def bright(d,least,k,area):
        b=cv2.morphologyEx((s>np.maximum(loc+d,least)).astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k))); n_,l,sv,_=cv2.connectedComponentsWithStats(b); return np.isin(l,1+np.flatnonzero((sv[1:,4]>area)&(np.maximum(sv[1:,2],sv[1:,3])>46)))
    m[bright(20,150,9,420)|bright(14,132,5,260)]=0; n_,l,sv,_=cv2.connectedComponentsWithStats(m); m=np.where(np.isin(l,1+np.flatnonzero(sv[1:,4]>150)),255,0).astype(np.uint8)
    m=(cv2.GaussianBlur(m,(0,0),1.6)>127).astype(np.uint8); C,_=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); d=Polygon()
    R=[[(440000+u*q,4112100-v*q) for u,v in cv2.approxPolyDP(c,1.3,True)[:,0]] for c in C if cv2.contourArea(c)>90]; print('outlines of 1956',len(R)); return [r for r in R if len(r)>2]
def ground(fr,o):
    b=base_of(o); return f'<rect x="{f(fr.ox)}" y="{f(fr.oy)}" width="{f(fr.w)}" height="{f(fr.h)}" fill="#fff"/>'+'<!--F-->'+L10.ground(fr).replace('#D5D1CA','#BFBAB1').replace('#C6C1B9','#B5AFA6')+f'<path d="{fr.area(b)}" fill="{LAND}"/>'
def fence(fr,o): return f'<path d="{fr.area(base_of(o))}" fill="none" stroke="{BLK}" stroke-width=".5" stroke-linejoin="round"/>'
def name(x,y,t,z=6,c=BLK,a='middle',sp=.07): return label(x,y,t,z,c,'#fff',1.1,a=a,sp=sp)
def towns(fr): return ''.join(name(*fr.p(*v),k) for k,v in TW.items())
def old(o,x0,y0):
    fr=frame(x0,y0); return ground(fr,o)+f'<path d="{"".join("M"+"L".join(f(fr.x(u))+" "+f(fr.y(v)) for u,v in r)+"Z" for r in homes_1956())}" fill="{RED}" fill-rule="evenodd"/>'+fence(fr,o)+air(fr,o)+towns(fr)
def now(o,x0,y0):
    fr=frame(x0,y0); base=base_of(o); B=fr.box; F5=five(); hm=[q for q in fence10.homes(o,B,base) if HOMES_ALL or q.centroid.within(F5)]; pl=[Polygon(v['r']).buffer(0) for v in json.load(open(T+'geo/possible_homes.json')) if len(v['r'])>3]
    s=ground(fr,o)+f'<path d="{"".join(fr.area(q) for q in pl)}" fill="{fence10.PLANNED}"/><path d="{"".join(fr.area(q.simplify(.8)) for q in hm)}" fill="{RED}" fill-rule="evenodd"/>'+fence(fr,o)
    ed=base.exterior; t=sorted(ed.project(v[0]) for v in o['base_edge'] if v[1]['k']=='deadend'); gap=(1.95 if FR else 1.75)*fr.m
    for _ in range(80):
        for i in range(len(t)-1):
            d=gap-(t[i+1]-t[i])
            if d>0: t[i]-=d/2; t[i+1]+=d/2
    return s+''.join(f'<circle cx="{f(a)}" cy="{f(b)}" r=".7" fill="#fff" stroke="{BLK}" stroke-width=".45"/>' for a,b in (fr.p(*ed.interpolate(v).coords[0]) for v in t))+air(fr,o)+towns(fr)
def trips(o,x0,y0):
    fr=frame(x0,y0); base=base_of(o); pr=shapely.unary_union([shape(x).buffer(0) for x in json.load(open(T+'prot/prot.json')).values()]).intersection(fr.box).difference(base)
    s=ground(fr,o).replace('<!--F-->',f'<path d="{"".join(fr.area(q.simplify(5)) for q in getattr(pr,"geoms",[pr]) if q.area>3e3)}" fill="{PK}" fill-rule="evenodd"/>')+fence(fr,o)
    RT={k:v for k,v in json.load(open(T+'muni/routes.json')).items() if k in('ARMILLA','LAS GABIAS','CHURRIANA','OGÍJARES')}; d=''.join(fr.line(LineString(v).intersection(fr.box).simplify(4)) for v in RT.values()); s+=f'<path d="{d}" fill="none" stroke="{RED}" stroke-width=".8" stroke-linejoin="round"/>'
    gx=fr.x(445562); s+=f'<path d="M{f(gx)} {f(y0+.5)}l-1.5 2.6h3z" fill="{RED}"/>'+name(gx+3,y0+3.4,'TO GRANADA',7.4,a='start')
    for n,dx,dy,a in(('CHURRIANA',-1.9,.2,'end'),('ARMILLA',9,9.6,'start'),('LAS GABIAS',0,3.6,'middle'),('OGÍJARES',1.9,-.6,'start')):
        p=fr.p(*RT[n][0]); s+=f'<circle cx="{f(p[0])}" cy="{f(p[1])}" r="1.05" fill="{RED}"/>'+name(p[0]+dx,p[1]+dy,n,a=a)+name(p[0]+dx,p[1]+dy+3,f'{L10.LINKS[n][0]:,}',7.8,RED,a,.01)
    hal=lambda x,y:label(x,y,'VEGA',7.4,VG,PK,1.,sp=.14)
    return s+name(*fr.p(*TW['ALHENDÍN']),'ALHENDÍN')+hal(*fr.p(443350,4111960))+hal(*fr.p(446650,4110650))+hal(*fr.p(441720,4108300))
