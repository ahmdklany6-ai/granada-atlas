"""Section 08: the ten busiest links of the Granada area (transport plan, table 2, all of them to the city) and the borders of the five towns (IGN)."""
from parts import *
import glob,os,shapely,numpy as np
from shapely.geometry import box,shape
from pyproj import Transformer
# trips a day, February 2020; town centres in EPSG:25830; where the name goes: dx, dy in mm from the town's end of the line, anchor; where the line meets the ring round the city (degrees, 0 = east, up positive); how far it bows, mm
LINKS=[('ARMILLA',63317,(444700,4110950),(2.5,.3,'start'),241,0),('MARACENA',44668,(443680,4118080),(-2.4,.2,'end'),139,0),('LA ZUBIA',30158,(448058,4108433),(2.2,2.4,'start'),292,0),('ALBOLOTE',28461,(441728,4120678),(-2.2,.4,'end'),121,1.2),('HUÉTOR VEGA',27121,(449258,4111477),(2.2,1.6,'start'),311,0),
 ('LAS GABIAS',27048,(440550,4110000),(-2.2,1,'end'),199,2.6),('CHURRIANA',23233,(442750,4111420),(-2.4,-17,'middle'),218,0),('OGÍJARES',21867,(445900,4108100),(3.2,11.4,'middle'),270,-4),('ATARFE',18279,(439061,4119898),(-2.2,.4,'end'),160,-2.6),('PULIANAS',18236,(445909,4119641),(2.2,.4,'start'),99,0)]
CITY=(446750,4114550); RING=7.6
WD={'residential':.07,'unclassified':.07,'living_street':.07,'pedestrian':.07,'tertiary':.13,'secondary':.2,'primary':.26,'trunk':.36,'motorway':.42}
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
    return '<g fill="none" stroke-linejoin="round" stroke-linecap="round">'+''.join(f'<path d="{st[k]}" stroke="{"#D5D1CA" if WD[k]<.1 else "#C6C1B9"}" stroke-width="{WD[k]}"/>' for k in WD if st[k])+'</g>'
def links10(o,x0,y0,w,h,X0=432650,Y1=4121600,m_=135):
    fr=Frame(X0,Y1,m_,x0,y0,w,h); m={k:shape(v) for k,v in json.load(open(T+'muni/muni.json')).items()}; b=base_of(o)
    tw=''.join(f'<path d="{fr.area(m[k].intersection(fr.box.buffer(300)))}"/>' for k in TOWNS); s=ground(fr)+f'<g fill="none" stroke="{BLK}" stroke-width=".32" stroke-linejoin="round">{tw}</g><path d="{fr.area(b)}" fill="#fff" stroke="{BLK}" stroke-width=".6" stroke-linejoin="round"/>'
    c=fr.p(*CITY); L='';N=''
    for n,v,p,(dx,dy,an),deg,bow in LINKS:
        a=fr.p(*p); t=math.radians(deg); e=(c[0]+RING*math.cos(t),c[1]-RING*math.sin(t)); wd=v/27000; l=math.dist(a,e); u=((e[0]-a[0])/l,(e[1]-a[1])/l); q=((a[0]+e[0])/2+u[1]*bow*2,(a[1]+e[1])/2-u[0]*bow*2)
        e=(e[0]-math.cos(t)*1.5,e[1]+math.sin(t)*1.5); L+=f'<path d="M{f(a[0])} {f(a[1])}Q{f(q[0])} {f(q[1])} {f(e[0])} {f(e[1])}" stroke-width="{f(wd)}" fill="none" stroke="{RED}"/><circle cx="{f(a[0])}" cy="{f(a[1])}" r="{f(max(.95,wd*.62))}" fill="{RED}"/>'
        hc,hw='#fff',1.1
        N+=label(a[0]+dx,a[1]+dy,n,6.4,BLK,hc,hw,a=an)+label(a[0]+dx,a[1]+dy+3.2,f'{v:,}',7.6,RED,hc,hw,sp=.02,a=an)
    s+=L+f'<circle cx="{f(c[0])}" cy="{f(c[1])}" r="{RING}" fill="{RED}"/>'+N+label(c[0],c[1]+.8,'GRANADA',6.6,'#fff')
    q=fr.p(441300,4106700); s+=label(q[0],q[1],'ALHENDÍN',6.4,BLK,'#fff',1.1); q=b.centroid; s+=label(fr.x(q.x)-.7,fr.y(q.y)+.4,'AIR BASE',5.8,BLK)
    return clip('l10',x0,y0,w,h,s)
