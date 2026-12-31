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
