"""Section 08: the ten busiest links of the Granada area (transport plan, table 2, all of them to the city) and the borders of the five towns (IGN)."""
from parts import *
import glob,os,shapely,numpy as np
from shapely.geometry import box,shape,LineString
from pyproj import Transformer
# trips a day, February 2020, and where the name stands: dx, dy in mm from the town's centre, anchor; the towns north of the map get their names where their road comes in
LINKS={'ARMILLA':(63317,1.75,-3.05,'start'),'LA ZUBIA':(30158,2.4,-.6,'start'),'HUÉTOR VEGA':(27121,1.6,-5.4,'middle'),'LAS GABIAS':(27048,.6,4.2,'middle'),'CHURRIANA':(23233,0,4.2,'middle'),'OGÍJARES':(21867,2.4,-1.5,'start')}
NORTH=[('MARACENA',44668,443806,-2.6,4.,'end'),('ALBOLOTE',28461,443806,-2.6,11.4,'end'),('ATARFE',18279,443806,-2.6,18.8,'end'),('PULIANAS',18236,446147,3.4,4.,'start')]
CITY=(446750,4114550)
WD={'residential':.1,'unclassified':.1,'living_street':.1,'pedestrian':.1,'tertiary':.18,'secondary':.27,'primary':.34,'trunk':.45,'motorway':.55}
def ground(fr):
    """the street map of the earlier version of this section (draw2.flows: same classes, same greys), read from the atlas tiles so that all ten towns are on it"""
    t=Transformer.from_crs(4326,25830,always_xy=True); L={}
    for fn in sorted(glob.glob(R+'data/vec/streets/*_*.json')):
        x,y=[int(v)*1000 for v in os.path.basename(fn)[:-5].split('_')[:2]]
        if not box(x-300,y-300,x+1300,y+1300).intersects(fr.box): continue
        for q in json.load(open(fn))['features']:
            if q['properties'].get('hw') in WD:
                g=shapely.transform(shape(q['geometry']),lambda a:np.column_stack(t.transform(a[:,0],a[:,1]))); c=g.centroid; L[(q['properties'].get('id'),round(c.x),round(c.y))]=(g,q['properties'])
    st=streets(fr,dict(streets=list(L.values())),WD,tol=8); print(len(L),'streets')
    return '<g fill="none" stroke-linejoin="round" stroke-linecap="round">'+''.join(f'<path d="{st[k]}" stroke="{"#D5D1CA" if WD[k]<.15 else "#C6C1B9"}" stroke-width="{WD[k]}"/>' for k in WD if st[k])+'</g>'
def links10(o,x0,y0,w,h,X0=439350,Y1=4116350,m_=77):
    """zoom on the base and Granada: the roads themselves in red (routes10.py), the borders of the five towns in black"""
    fr=Frame(X0,Y1,m_,x0,y0,w,h); m={k:shape(v) for k,v in json.load(open(T+'muni/muni.json')).items()}; b=base_of(o); W=dict(fill='#fff')
    tw=''.join(f'<path d="{fr.area(m[k].intersection(fr.box.buffer(300)))}"/>' for k in TOWNS)
    s=ground(fr)+f'<g fill="none" stroke="{BLK}" stroke-width=".32" stroke-linejoin="round">{tw}</g><path d="{fr.area(b)}" fill="#fff" stroke="{BLK}" stroke-width=".7" stroke-linejoin="round"/>'
    RT=json.load(open(T+'muni/routes.json')); d=''.join(fr.line(LineString(v).intersection(fr.box.buffer(200)).simplify(3)) for v in RT.values()); s+=f'<path d="{d}" fill="none" stroke="{RED}" stroke-width="1" stroke-linejoin="round" stroke-linecap="round"/>'; N=''
    def name(x,y,n,v,an,hw=1.1): return label(x,y,n,6.4,BLK,'#fff',hw,a=an)+label(x,y+3.2,f'{v:,}',7.6,RED,'#fff',hw,sp=.02,a=an)
    for n,(v,dx,dy,an) in LINKS.items():
        a=fr.p(*RT[n][0]); s+=f'<circle cx="{f(a[0])}" cy="{f(a[1])}" r="1.35" fill="{RED}"/>'; N+=name(a[0]+dx,a[1]+dy,n,v,an,.45 if n=='ARMILLA' else 1.1)
    for n,v,x,dx,dy,an in NORTH:                                                        # the town lies north of the map: a small arrow beside its name
        k=1 if an=='start' else -1; X=fr.x(x)+dx; Y=y0+dy; N+=f'<path d="M{f(X+k*.6)} {f(Y+.6)}V{f(Y-2.)}m-.75 .8l.75 -.8l.75 .8" fill="none" stroke="#fff" stroke-width="1.1"/><path d="M{f(X+k*.6)} {f(Y+.6)}V{f(Y-2.)}m-.75 .8l.75 -.8l.75 .8" fill="none" stroke="{BLK}" stroke-width=".35"/>'+name(X+k*2.1,Y,n,v,an)
    c=fr.p(*RT['ARMILLA'][-1]); s+=f'<circle cx="{f(c[0])}" cy="{f(c[1])}" r="2.1" fill="{RED}"/>'+N+label(c[0]+3.2,c[1]+1.,'GRANADA',8.4,BLK,'#fff',1.3,a='start')
    q=fr.p(442350,4107750); s+=label(q[0],q[1],'ALHENDÍN',6.4,BLK,'#fff',1.1); q=b.centroid; s+=label(fr.x(q.x)-1.2,fr.y(q.y)-1,'AIR BASE',7.6,BLK)
    return clip('l10',x0,y0,w,h,s)
# the same map over two columns (146.7 mm), for the sheet of the sixth version: moved 6 mm so that no name stands on the fold; a name never lies on a red line, and the borders stop behind it
BIG={'ARMILLA':(-.3,7.9,'start'),'LA ZUBIA':(2.4,-.6,'start'),'HUÉTOR VEGA':(.2,-5.4,'middle'),'LAS GABIAS':(.6,4.2,'middle'),'CHURRIANA':(0,4.2,'middle'),'OGÍJARES':(-4.9,5.,'middle')}
BEHIND=dict(ARMILLA=(-.9,12.3),OGÍJARES=(-7.2,7.2))                                        # how far the border stops to the left and to the right of the name, mm
def links_big(o,x0,y0,w,h,X0=439350-6*77,Y1=4116350,m_=77):
    fr=Frame(X0,Y1,m_,x0,y0,w,h); m={k:shape(v) for k,v in json.load(open(T+'muni/muni.json')).items()}; b=base_of(o); s=ground(fr); RT=json.load(open(T+'muni/routes.json')); at={n:(fr.p(*RT[n][0])[0]+v[0],fr.p(*RT[n][0])[1]+v[1]) for n,v in BIG.items()}
    pg=shapely.transform(shapely.unary_union([m[k].intersection(fr.box.buffer(300)).simplify(4).boundary for k in TOWNS]),lambda a:np.column_stack([x0+(a[:,0]-X0)/m_,y0+(Y1-a[:,1])/m_]))
    pg=pg.difference(shapely.unary_union([box(at[n][0]+a,at[n][1]-2.5,at[n][0]+c,at[n][1]+3.9) for n,(a,c) in BEHIND.items()]))
    tw=''.join('M'+'L'.join(f'{f(u)} {f(v)}' for u,v in q.coords) for q in getattr(shapely.line_merge(pg),'geoms',[pg]) if q.length>.02)
    d=''.join(fr.line(LineString(v).intersection(fr.box.buffer(200)).simplify(3)) for v in RT.values())
    s+=f'<path d="{tw}" fill="none" stroke="{BLK}" stroke-width=".32" stroke-linejoin="round"/><path d="{fr.area(b)}" fill="#fff"/><path d="{d}" fill="none" stroke="{RED}" stroke-width="1" stroke-linejoin="round" stroke-linecap="round"/><path d="{fr.area(b)}" fill="none" stroke="{BLK}" stroke-width=".7" stroke-linejoin="round"/>'; N=''
    def name(x,y,n,v,an,hw=1.1): return label(x,y,n,6.4,BLK,'#fff',hw,a=an)+label(x,y+3.2,f'{v:,}',7.6,RED,'#fff',hw,sp=.02,a=an)
    for n,(dx,dy,an) in BIG.items():
        a=fr.p(*RT[n][0]); s+=f'<circle cx="{f(a[0])}" cy="{f(a[1])}" r="1.35" fill="{RED}"/>'; N+=name(*at[n],n,LINKS[n][0],an)
    for n,v,x,dx,dy,an in NORTH:
        k=1 if an=='start' else -1; X=fr.x(x)+dx; Y=y0+dy; N+=f'<path d="M{f(X+k*.6)} {f(Y+.6)}V{f(Y-2.)}m-.75 .8l.75 -.8l.75 .8" fill="none" stroke="#fff" stroke-width="1.1"/><path d="M{f(X+k*.6)} {f(Y+.6)}V{f(Y-2.)}m-.75 .8l.75 -.8l.75 .8" fill="none" stroke="{BLK}" stroke-width=".35"/>'+name(X+k*2.1,Y,n,v,an)
    c=fr.p(*RT['ARMILLA'][-1]); s+=f'<circle cx="{f(c[0])}" cy="{f(c[1])}" r="2.1" fill="{RED}"/>'+N+label(c[0]+3.2,c[1]+1.,'GRANADA',8.4,BLK,'#fff',1.3,a='start')
    q=fr.p(442350,4107750); s+=label(q[0],q[1],'ALHENDÍN',6.4,BLK,'#fff',1.1); q=b.centroid; s+=label(fr.x(q.x)-1.2,fr.y(q.y)-1,'AIR BASE',7.6,BLK)
    return clip('l11',x0,y0,w,h,s)
# the same map for one column (68.3 mm): fewer streets, every name inside the map. town: dx, dy, anchor
COL={'ARMILLA':(3.3,4.9,'middle'),'LA ZUBIA':(0,3.5,'middle'),'HUÉTOR VEGA':(1.95,4.0,'end'),'LAS GABIAS':(-1.9,3.5,'start'),'CHURRIANA':(-.6,-6.4,'middle'),'OGÍJARES':(0,3.5,'middle')}
COLN=[('MARACENA',44668,-3.0,4.2,'end'),('ALBOLOTE',28461,-3.0,11.0,'end'),('ATARFE',18279,-3.0,17.8,'end'),('PULIANAS',18236,2.6,4.2,'start')]
GAPS=[(31.9,40.9,42.2,47.4),(36.6,59.8,48.3,66.3)]                                              # mm from the corner of the map: behind ARMILLA and OGÍJARES
WC={'residential':.05,'unclassified':.05,'living_street':.05,'pedestrian':.05,'tertiary':.11,'secondary':.17,'primary':.22,'trunk':.3,'motorway':.36}
ONLY=None        # page6.py: the names of the links to draw (None = all ten)
SIDE1=False  # the language of the maps on side 1: no borders, the base light grey
PROT=None   # colour of the protected fields (POTAUG 1999, map ORD-3, read by prot.py); None = not drawn
Z=1         # size of the words
LW,DOT=.75,1     # the red lines and their end points; page6.py draws them thinner
def links_col(o,x0,y0,w,h,X0=439990,Y1=4116350,m_=140):
    """section 08 in one column: the ten links in red on the roads themselves, the borders of the five towns in black"""
    global WD; keep,WD=WD,WC
    fr=Frame(X0,Y1,m_,x0,y0,w,h); m={k:shape(v) for k,v in json.load(open(T+'muni/muni.json')).items()}; b=base_of(o); s=ground(fr); WD=keep
    if SIDE1: s=s.replace('#D5D1CA','#BFBAB1').replace('#C6C1B9','#B5AFA6')
    if PROT: g=shapely.unary_union([shape(v).buffer(0) for v in json.load(open(T+'prot/prot.json')).values()]).intersection(fr.box).difference(b); print('protected km2 on the map',round(g.area/1e6,1)); s=f'<path d="{"".join(fr.area(q.simplify(5)) for q in getattr(g,"geoms",[g]) if q.area>3e3)}" fill="{PROT}" fill-rule="evenodd"/>'+s
    pg=shapely.transform(shapely.unary_union([m[k].intersection(fr.box.buffer(300)).simplify(8).boundary for k in TOWNS]),lambda a:np.column_stack([x0+(a[:,0]-X0)/m_,y0+(Y1-a[:,1])/m_]))
    pg=pg.difference(shapely.unary_union([box(x0+a,y0+c,x0+d,y0+e) for a,c,d,e in GAPS])); tw=''.join('M'+'L'.join(f'{f(u)} {f(v)}' for u,v in q.coords) for q in getattr(shapely.line_merge(pg),'geoms',[pg]) if q.length>.02)      # the borders stop behind the two names that stand on them
    s+=('' if SIDE1 else f'<path d="{tw}" fill="none" stroke="{BLK}" stroke-width=".24" stroke-linejoin="round"/>')+f'<path d="{fr.area(b)}" fill="{"#E9E7E2" if SIDE1 else "#fff"}"/>'
    RT={k:v for k,v in json.load(open(T+'muni/routes.json')).items() if not ONLY or k in ONLY}; d=''.join(fr.line(LineString(v).intersection(fr.box.buffer(200)).simplify(6)) for v in RT.values()); s+=f'<path d="{d}" fill="none" stroke="{RED}" stroke-width="{LW}" stroke-linejoin="round" stroke-linecap="round"/><path d="{fr.area(b)}" fill="none" stroke="{BLK}" stroke-width=".55" stroke-linejoin="round"/>'; N=''
    def name(x,y,n,v,an,hw=.95):
        L=n.split(' ') if n=='HUÉTOR VEGA' else [n]; return ''.join(label(x,y+2.2*Z*i,t,5.3*Z,BLK,'#fff',hw,a=an,sp=.05) for i,t in enumerate(L))+label(x,y+(2.2*(len(L)-1)+2.75)*Z,f'{v:,}',6.6*Z,RED,'#fff',hw,sp=.01,a=an)
    for n,(dx,dy,an) in COL.items():
        if n not in RT: continue
        a=fr.p(*RT[n][0]); s+=f'<circle cx="{f(a[0])}" cy="{f(a[1])}" r="{DOT}" fill="{RED}"/>'; N+=name(a[0]+dx*Z,a[1]+dy*Z,n,LINKS[n][0],an)
    for n,v,dx,dy,an in COLN:
        if n not in RT: continue
        x={r[0]:r[2] for r in NORTH}[n]; k=1 if an=='start' else -1; X=fr.x(x)+dx; Y=y0+dy; ar=f'M{f(X+k*.5)} {f(Y+.5)}V{f(Y-1.7)}m-.6 .7l.6 -.7l.6 .7'
        N+=f'<path d="{ar}" fill="none" stroke="#fff" stroke-width="1"/><path d="{ar}" fill="none" stroke="{BLK}" stroke-width=".3"/>'+name(X+k*1.7,Y,n,v,an)
    c=fr.p(*RT['ARMILLA'][-1]); s+=f'<circle cx="{f(c[0])}" cy="{f(c[1])}" r="{f(1.6*Z)}" fill="{RED}"/>'+N+label(c[0]+2.5*Z,c[1]+.9*Z,'GRANADA',7*Z,BLK,'#fff',1.1,a='start')
    q=fr.p(442450,4107300); s+=label(q[0],q[1],'ALHENDÍN',5.3*Z,BLK,'#fff',.95,sp=.05); q=b.centroid; s+=label(fr.x(q.x)-.6,fr.y(q.y)-.2,'AIR BASE',5.3*Z,BLK,sp=.05)
    if PROT: s+=label(x0+61.4,y0+19,'VEGA',8*Z,'#8D877F',PROT,1.1,sp=.16)      # on the large field north of the towns, clear of the fold
    return clip('l10',x0,y0,w,h,s)
