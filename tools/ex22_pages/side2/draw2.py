import sys; from common import *; import sect2; from sect2 import Sec,ceil,num
from collections import Counter,defaultdict
# ------------------------------------------------------------------ section C (runway) - D (town), seen from the east, so the town is on the right
def section(o,w=146.7,LEN=525,off=10,soil=1.5):
    base=[g for g,p in o['base_edge'] if p['k']=='base'][0]; u=(.04003,.99920); v=(-u[1],u[0]); A=(443555.3,4110490.8)
    C=(A[0]+v[0]*off-u[0]*22,A[1]+v[1]*off-u[1]*22); D=(C[0]+u[0]*LEN,C[1]+u[1]*LEN); mm=w/LEN; far=LineString([C,D]).buffer(420)
    B=[(q,num(p.get('lv')),p) for g,p in o['buildings'] if g.intersects(far) and not g.centroid.within(base) for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon']
    s=Sec(C,D,mm,depth=270,ve=1.,ox=.55,oy=.085); s.d0=115; a,n=s.behind(B,sw=.09); c,n2=s.cut(B); ln=LineString([C,D]); P=lambda a,z=0:(a*mm,-(s.gz(a)+z)*mm)
    F=ceil(); X=lambda g:Point(C).distance(ln.intersection(g).centroid); fe=X(base.exterior); trk=[g for g,p in o['south_metro'] if p['k']=='track'][0]; me=X(trk)
    cl=[(t,max(0,float(F((C[1]+u[1]*t,C[0]+u[0]*t))))) for t in np.linspace(0,LEN,60)]; z=np.array([q[1] for q in cl]); from scipy.ndimage import gaussian_filter1d; h=gaussian_filter1d(np.array([s.gz(t)+q for t,q in cl]),1.2)
    top='M'+'L'.join(f(t*mm)+' '+f(-y*mm) for (t,_),y in zip(cl,h)); info=dict(C=C,D=D,fence=fe,metro=me,mm=mm,limit={k:float(np.interp(k,[q[0] for q in cl],z)) for k in (fe,LEN,22,me)},behind=n,cut=n2,runway=(7,37))
    G=s.soil(0,fe,GREY,soil)+s.soil(fe,LEN,RED,soil); return dict(svg=a+c+G,limit=top,P=P,info=info,s=s)
# ------------------------------------------------------------------ the fence laid out straight
def strip(o,w,h):
    E=o['base_edge']; base=[g for g,p in E if p['k']=='base'][0]; ex=base.exterior; L=ex.length; ccw=ex.is_ccw
    pos=lambda p:(ex.project(p) if not ccw else L-ex.project(p)); st=pos(Point(441479,4110336)); q=lambda p:(pos(p)-st)%L
    fe=sorted([(q(g.centroid),p['c'],g) for g,p in E if p['k']=='fence'],key=lambda v:v[0]); ends=sorted(q(g) for g,p in E if p['k']=='deadend'); r=[]
    for a,c,g in fe:
        m=g.centroid; n=ex.interpolate(ex.project(m)); t=ex.project(m); p1,p2=ex.interpolate(max(0,t-5)),ex.interpolate(min(L,t+5)); k=math.hypot(p2.x-p1.x,p2.y-p1.y) or 1; nx,ny=(p2.y-p1.y)/k,-(p2.x-p1.x)/k
        if base.contains(Point(n.x+nx*20,n.y+ny*20)): nx,ny=-nx,-ny
        z=Point(n.x+nx*45,n.y+ny*45); r.append((a,c,min(MUNI,key=lambda t_:MUNI[t_].distance(z))))
    return dict(L=L,pieces=r,ends=ends)
# ------------------------------------------------------------------ trips a day between the towns and the city
TRIPS={'Las Gabias':27048,'Churriana de la Vega':23233,'Armilla':63317,'Ogíjares':21867}
def flows(o,fr,Wmax=7.4):
    base=[g for g,p in o['base_edge'] if p['k']=='base'][0]; wd={'residential':.09,'unclassified':.09,'living_street':.09,'pedestrian':.09,'tertiary':.16,'secondary':.24,'primary':.3,'trunk':.42,'motorway':.5}
    pub=lambda g,p:not(p.get('hw')=='service'); st=streets(fr,o,wd,tol=6,keep=pub); s='<g fill="none" stroke-linejoin="round" stroke-linecap="round">'+''.join(f'<path d="{st[k]}" stroke="{"#D5D1CA" if wd[k]<.1 else "#C6C1B9"}" stroke-width="{wd[k]}"/>' for k in wd if st[k])+'</g>'
    tw=json.load(open(R+'data/vec/tour_towns.json')); from pyproj import Transformer; from shapely.ops import transform; TR=Transformer.from_crs(4326,25830,always_xy=True).transform
    T_={x['properties']['nm']:transform(TR,shape(x['geometry'])) for x in tw['features']}; T_={k:v.difference(base) for k,v in T_.items()}
    red=unary_union([v.intersection(fr.box) for v in T_.values()]); clip=streets(fr,o,wd,tol=6,keep=lambda g,p:pub(g,p) and g.intersects(red))
    s+=f'<path d="{"".join(fr.area(v.intersection(fr.box).simplify(12)) for v in T_.values())}" fill="{mix(RED,.60)}"/><g fill="none" stroke="#fff" stroke-linejoin="round">'+''.join(f'<path d="{fr.line(unary_union([g for g,p in o["streets"] if p.get("hw")==k and g.intersects(red)]).intersection(red).simplify(6))}" stroke-width="{f(wd[k]*1.1)}" stroke-opacity=".8"/>' for k in ('residential','living_street','tertiary','secondary','primary'))+'</g>'
    s+=f'<path d="{fr.area(base)}" fill="#fff" stroke="{INK}" stroke-width=".45" stroke-linejoin="round"/>'
    import random; rnd=random.Random(4); c=TR(-3.5988,37.1737); cx,cy=fr.p(*c); b=''; lab={}
    H=[g.centroid for g,p in o['buildings'] if g.area>60 and fr.box.contains(g)]; city=[(q.x,q.y) for q in H if 445300<q.x<448000 and 4111900<q.y<4114700 and not any(m.contains(q) for m in MUNI.values())]
    # one thread = 1,000 trips a day; it starts at a house of the town and ends at a house in the city
    gate={'Las Gabias':(444250,4112650),'Churriana de la Vega':(444420,4112560),'Armilla':(444900,4112350),'Ogíjares':(445430,4111900)}
    for n in ('Las Gabias','Churriana de la Vega','Ogíjares','Armilla'):
        N=round(TRIPS[n]/1000); inn=[(q.x,q.y) for q in H if T_[n].contains(q)]; A=rnd.sample(inn,N); Z=sorted(rnd.sample(city,N),key=lambda v:v[0]-v[1]*.6); A=sorted(A,key=lambda v:v[0]-v[1]*.6); g=gate[n]; d=''
        for i,(a,z) in enumerate(zip(A,Z)):
            t=(i-(N-1)/2)*19; gx,gy=g[0]+t*.80,g[1]-t*.60; a_,z_=fr.p(*a),fr.p(*z); q=fr.p(gx,gy); u=(.60,-.80)
            La,Lz=math.dist(a_,q),math.dist(q,z_); d+=f'M{f(a_[0])} {f(a_[1])}Q{f(q[0]-u[0]*La*.45)} {f(q[1]-u[1]*La*.45)} {f(q[0])} {f(q[1])}Q{f(q[0]+u[0]*Lz*.45)} {f(q[1]+u[1]*Lz*.45)} {f(z_[0])} {f(z_[1])}'
        b+=f'<path d="{d}" fill="none" stroke="{RED}" stroke-width=".15" stroke-linecap="round"/>'
        b+=''.join(f'<circle cx="{f(fr.x(a[0]))}" cy="{f(fr.y(a[1]))}" r=".22" fill="{RED}"/>' for a in A)
    return dict(svg=s,bands=b,lab=lab,city=(cx,cy),base=fr.p(base.centroid.x,base.centroid.y),towns={k:fr.p(v.centroid.x,v.centroid.y) for k,v in T_.items()})
