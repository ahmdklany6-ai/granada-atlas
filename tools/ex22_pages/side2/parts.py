"""Side 2 of the folded sheet: the drawings. Every function returns SVG in millimetres of the sheet (470.24 x 320.3)."""
import sys,re,random; from common import *; import draw2
from collections import Counter
W,H=470.24,320.3; CX=[5+78.37*i for i in range(6)]; CW=68.4
BLK=INK
def clip(i,x,y,w,h,s): return f'<clipPath id="{i}"><rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}"/></clipPath><g clip-path="url(#{i})">{s}</g>'
def g(st,cols,wd): return '<g fill="none" stroke-linejoin="round" stroke-linecap="round">'+''.join(f'<path d="{st[k]}" stroke="{cols(k)}" stroke-width="{wd[k]}"/>' for k in wd if st[k])+'</g>'
def hal(l,c,w,hc,hw,extra=''): return f'<path d="{l}" fill="none" stroke="{hc}" stroke-width="{hw}" stroke-linejoin="round" {extra}/><path d="{l}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" {extra}/>'
def base_of(o): return [q for q,p in o['base_edge'] if p['k']=='base'][0]
# ------------------------------------------------------------------ the pale street map behind the page, and the same on the red panel
def back(o,bl=0):
    t=.1 if bl else 0; fr=Frame(437000-26*bl,4113750+26*bl,26,-bl,-bl,W+2*bl,H+2*bl); wd={'residential':.11,'unclassified':.11,'living_street':.11,'pedestrian':.11,'tertiary':.18,'secondary':.24,'primary':.3,'trunk':.36,'motorway':.42}
    s=g(streets(fr,o,wd,tol=5),lambda k:'#F1EFEC' if wd[k]<.15 else '#EDEBE7',wd)
    fr=Frame(444200-19*bl,4115200+19*t,19,-bl,155-t,78.37+bl,165.3+t+bl); wd={k:v*1.15 for k,v in wd.items()}; r=g(streets(fr,o,wd,tol=4),lambda k:mix(RED,.10) if wd[k]<.15 else mix(RED,.16),wd)
    return s,clip('pn',-bl,155-t,78.37+bl,165.3+t+bl,r)
# ------------------------------------------------------------------ the big map
RA,RB=(443555.3,4110490.8),(443503.3,4109192.3)
def hero(o,bld=0):
    fr=Frame(438680-36*bld,4111950+36*bld,36,-bld,-bld,230.12+bld,155+bld); base=base_of(o); B=fr.box; s=f'<rect x="{-bld}" y="{-bld}" width="{230.12+bld}" height="{155+bld}" fill="{RED}"/>'
    pub=lambda q,p:not(p.get('hw')=='service' and q.intersects(base.buffer(-15)))
    wd={'track':.06,'path':.05,'service':.05,'residential':.12,'unclassified':.12,'living_street':.12,'pedestrian':.12,'tertiary':.2,'secondary':.27,'primary':.32,'trunk':.36,'motorway':.42}
    s+=g(streets(fr,o,wd,keep=pub),lambda k:mix(RED,.26) if wd[k]<.1 else mix(RED,.62) if wd[k]<.15 else mix(RED,.85),wd)
    riv=''.join(fr.line(q.intersection(B).simplify(3)) for q,p in o['water'] if p.get('nm')=='Río Dílar' and q.intersects(B)); s+=f'<path d="{riv}" fill="none" stroke="{mix(RED,.42)}" stroke-width=".5" stroke-linejoin="round" stroke-linecap="round"/>'
    bl=[q for q,p in o['buildings'] if q.area>25 and q.intersects(B)]; out=[q for q in bl if not q.centroid.within(base)]; ins=[q for q in bl if q.centroid.within(base)]
    s+=f'<path d="{"".join(fr.area(q.simplify(.8).intersection(B)) for q in out)}" fill="#fff" fill-rule="evenodd"/>'
    lim=unary_union([m.boundary for m in MUNI.values()]).difference(base.buffer(1)).intersection(B); lim=linemerge(lim) if lim.geom_type!='LineString' else lim
    s+=hal(fr.line(lim.simplify(4)),'#fff','.8',RED,'1.7')
    s+=f'<path d="{fr.area(base)}" fill="none" stroke="{RED}" stroke-width="2.8" stroke-linejoin="round"/><path d="{fr.area(base)}" fill="#fff"/>'
    inl=unary_union([m.boundary for m in PIECE.values()]).difference(base.boundary.buffer(3)); inl=linemerge(inl) if inl.geom_type=='MultiLineString' else inl
    s+=f'<path d="{fr.line(LineString([RA,RB]))}" stroke="#D9D5CE" stroke-width="{f(32/36)}" fill="none"/><path d="{"".join(fr.area(q.simplify(.8)) for q in ins)}" fill="{MIDG}"/>'
    s+=f'<path d="{fr.line(inl.simplify(3))}" fill="none" stroke="{RED}" stroke-width=".55" stroke-linejoin="round"/><path d="{fr.area(base)}" fill="none" stroke="{BLK}" stroke-width=".85" stroke-linejoin="round"/>'
    # thirteen ends: the street that arrives (black, white edge) and a bar along the fence that stops it
    from shapely.ops import substring
    ed=base.exterior; net=[q for q,p in o['streets'] if q.distance(base)<520 and p.get('hw')!='motorway']; und=ov=''; E_=[v[0] for v in o['base_edge'] if v[1]['k']=='deadend']
    def trace(q,n):
        """walk back along the street from its end, as straight as possible at every corner"""
        P_=[(q.x,q.y)]; used=set(); u=None; got=0
        while got<n:
            best=None; e0=Point(P_[-1])
            for k,l in enumerate(net):
                if k in used or l.distance(e0)>(3 if len(P_)==1 else 1.2): continue
                t=l.project(e0)
                for w in (substring(l,t,l.length),substring(l,t,0)):
                    if w.geom_type!='LineString' or w.length<4: continue
                    z=w.interpolate(min(18,w.length)); d=math.dist((z.x,z.y),P_[-1]) or 1; e=((z.x-P_[-1][0])/d,(z.y-P_[-1][1])/d); a=e[0]*u[0]+e[1]*u[1] if u else base.distance(z)/100
                    if u and (a<-.35 or base.distance(z)<base.distance(e0)-12): continue
                    if best is None or a>best[0]: best=(a,k,w)
            if not best or (best[0]<.3 and u and got>=40): break
            _,k,l=best; used.add(k); left=n-got; w=[(l.interpolate(t).x,l.interpolate(t).y) for t in np.arange(5,min(l.length,left)+.1,5)]+([l.coords[-1]] if l.length<=left else []); got+=min(l.length,left); P_+=w; a=P_[-min(4,len(P_))]; d=math.dist(a,P_[-1]) or 1; u=((P_[-1][0]-a[0])/d,(P_[-1][1]-a[1])/d)
        return P_
    for q in E_:
        t=ed.project(q); a=ed.interpolate(t); p1,p2=ed.interpolate(max(0,t-25)),ed.interpolate(min(ed.length,t+25)); k=math.hypot(p2.x-p1.x,p2.y-p1.y); T_=((p2.x-p1.x)/k,(p2.y-p1.y)/k)
        crowd=min(math.dist((q.x,q.y),(r.x,r.y)) for r in E_ if r is not q); h=(1.7 if crowd>150 else max(.55,min(1.1,crowd*.40/36)))*36; P_=trace(q,230 if crowd>150 else 130); d=fr.line(LineString(P_)) if len(P_)>1 else ''
        bar=fr.line(LineString([(q.x-T_[0]*h,q.y-T_[1]*h),(q.x+T_[0]*h,q.y+T_[1]*h)])); z=1 if crowd>150 else .72
        print('end',round(q.x),round(q.y),'street',round(LineString(P_).length) if len(P_)>1 else 0)
        und+=f'<path d="{d}" stroke-width="{f(1.5*z)}"/><path d="{bar}" stroke-width="{f(2*z)}" stroke-linecap="square"/>'; ov+=f'<path d="{d}" stroke-width="{f(.72*z)}"/><path d="{bar}" stroke-width="{f(1.15*z)}"/>'
    # the way on foot from Churriana to Alhendin round the fence, and the straight line between them
    way={v[1]['k']:v[0] for v in o['base_edge'] if v[1].get('r')=='churriana_alhendin'}; r_=way['route']; off=base.buffer(54).exterior; W_=[r_.interpolate(t) for t in np.arange(0,r_.length+1,8)]; W_=[off.interpolate(off.project(q)) if base.distance(q)<54 else q for q in W_]; W_=[(q.x,q.y) for q in W_]; w0,w1=fr.p(*W_[0]),fr.p(*W_[-1])   # beside the fence the line is moved out so that both can be read
    V_=np.array(W_); K_=np.ones(5)/5; V_[2:-2]=np.column_stack([np.convolve(V_[:,i],K_,'valid') for i in (0,1)]); d=fr.line(LineString(V_).simplify(3))
    s+=f'<path d="M{f(w0[0])} {f(w0[1])}L{f(w1[0])} {f(w1[1])}" stroke="{BLK}" stroke-width=".38" stroke-dasharray="1.5 .9" fill="none"/><g fill="none" stroke-linejoin="round" stroke-linecap="round"><path d="{d}" stroke="#fff" stroke-width="1.75"/><path d="{d}" stroke="{BLK}" stroke-width=".95" stroke-dasharray="0 1.62"/></g>'
    s+=''.join(f'<circle cx="{f(q[0])}" cy="{f(q[1])}" r="1.25" fill="#fff" stroke="{BLK}" stroke-width=".6"/>' for q in (w0,w1))
    s+=f'<g fill="none" stroke="#fff" stroke-linejoin="round">{und}</g><path d="{fr.area(base)}" fill="none" stroke="{BLK}" stroke-width=".85" stroke-linejoin="round"/><g fill="none" stroke="{BLK}" stroke-linejoin="round">{ov}</g>'
    L=lambda x,y,t,z=9,fill='#fff',halo=RED,hw=1.7,**k:label(x,y,t,z,fill,halo,hw,**k)
    s+=L(108,10.2,'CHURRIANA DE LA VEGA')+L(169.5,25,'ARMILLA')+L(50.5,56,'LAS GABIAS')+L(116.5,130,'ALHENDÍN')+L(199,88,'OGÍJARES')
    I=lambda x,y,t,z,fill=BLK:label(x,y,t,z,fill)
    s+=label(107.6,60.6,'AIR BASE',12,BLK,'#fff',2.4)
    s+=label(95.4,74.2,'5.8 km',9,'#fff',RED,1.5,sp=.02)+label(95.4,77.2,'ON FOOT',5.2,'#fff',RED,1.2)+label(115.4,108.6,'3.9 km',7.4,'#fff',RED,1.5,sp=.02,a='start')+label(115.4,111.4,'STRAIGHT',5.2,'#fff',RED,1.2,a='start')
    # the streets that kept the name of the town on the other side
    nm={}
    for q,p in o['streets']:
        if p.get('nm') in('Camino de Gabia','Camino Churriana') and q.intersects(B): nm.setdefault(p['nm'],[]).append(q)
    s+='<!--L-->'
    P=lambda x,y:fr.p(x,y); c,d_=(443544.4,4110469.2),(443565.4,4110993.8); a,b=P(*c),P(*d_); h_=LineString([c,d_]).difference(base.buffer(24)); s+=f'<path d="{fr.line(h_)}" stroke="#fff" stroke-width="1.5" fill="none"/><path d="M{f(a[0])} {f(a[1])}L{f(b[0])} {f(b[1])}" stroke="{BLK}" stroke-width=".5" stroke-dasharray="2.2 .8 .5 .8"/>'
    s+=label(a[0]-2.6,a[1]+1.2,'C',8,BLK,'#fff',1)+label(b[0]-2.8,b[1]+1.2,'D',8,BLK,'#fff',1.2)
    km=1000/36; s+=f'<path d="M{f(224-km-.2)} 149.6H224.2" stroke="{RED}" stroke-width="2.2"/><path d="M{f(224-km)} 149.6H224" stroke="#fff" stroke-width=".55"/>'+label(224-km-1.4,150.5,'1 km',6.4,'#fff',sp=.02,a='end',w=600)
    return clip('he',-bld,-bld,230.12+bld,155+bld,s),fr
# ------------------------------------------------------------------ the axes map of the user, with today's base on it
def fields_(A,b):
    """fields protected for their farming value by the regional plan of 1999 (POTAUG, map ORD-3, articles 3.35 to 3.37 and the farmed free space), read by prot.py, in the units of the axes map"""
    g=unary_union([shape(v).buffer(0) for v in json.load(open(T+'prot/prot.json')).values()]).intersection(box(440400,4107900,449300,4117000)).simplify(4); d=''
    for p in getattr(g,'geoms',[g]):
        if p.area>3e3:
            for r in [p.exterior,*p.interiors]: d+='M'+'L'.join(f'{v[0]:.1f} {v[1]:.1f}' for v in (np.array(r.coords)-b)@A.T)+'Z'
    return d
FIELD='#E7E4C4'
def axes(o,x0=CX[4],y0=8.,w=146.77,fields=False):
    P=json.load(open(T+'axes/paths.json')); F=json.load(open(T+'axes/fit.json')); A=np.linalg.inv(np.array(F['A'])); b=np.array(F['b']); base=base_of(o); k=w/415.757
    q=(np.array(base.exterior.coords)-b)@A.T; d='M'+'L'.join(f'{v[0]:.2f} {v[1]:.2f}' for v in q)+'Z'; r=(np.array([RA,RB])-b)@A.T; col=lambda p,c:re.sub(r'stroke="rgb\([^"]*"',f'stroke="{c}"',p)
    s=f'<rect width="415.5" height="429.7" fill="#fff"/><image href="file://{T}axes/shade.png" x="-.18" y="-.2" width="416.18" height="432.38" preserveAspectRatio="none"/>'+(f'<path d="{fields_(A,b)}" fill="{FIELD}" style="mix-blend-mode:multiply"/>' if fields else '')+P[1]+P[2]
    s+=f'<path d="{d}" fill="#fff" stroke="#fff" stroke-width="7" stroke-linejoin="round"/><path d="M{r[0][0]:.1f} {r[0][1]:.1f}L{r[1][0]:.1f} {r[1][1]:.1f}" stroke="#D9D5CE" stroke-width="1.6"/><path d="{d}" fill="none" stroke="{BLK}" stroke-width="1.7" stroke-linejoin="round"/>'
    s+=''.join(P[3:29])
    c=(np.array([[442600,4109900]])-b)@A.T; s+=f'<text x="{c[0][0]:.1f}" y="{c[0][1]:.1f}" font-size="9" font-weight="700" letter-spacing=".8" fill="{BLK}" text-anchor="middle">AIR BASE</text>'
    if fields:                                                                          # two short names, clear of the fold
        N=lambda u,v,t,c:f'<text x="{u}" y="{v}" font-size="{5.4*.35278/k:.2f}" font-weight="700" letter-spacing="{5.4*.35278*.07/k:.2f}" fill="{c}" stroke="{FIELD}" stroke-width="{.9/k:.2f}" paint-order="stroke" stroke-linejoin="round" text-anchor="end">{t}</text>'; s+=N(201,186.9,'PROTECTED FIELDS','#6B6836')+N(146,233,'THE PART WE ADDED',BLK)
    return f'<g transform="translate({f(x0)},{f(y0)}) scale({k:.6f})"><clipPath id="ax"><rect width="415.5" height="429.7"/></clipPath><g clip-path="url(#ax)">{s}</g></g>'
# ------------------------------------------------------------------ 1956, and what was built since
def p56(o,x0,y0,w,h,m=41.2,X0=440110,Y1=4111260):
    fr=Frame(X0,Y1,m,x0,y0,w,h); base=base_of(o); s=f'<image href="file://{O}f56w.jpg" x="{f(x0)}" y="{f(y0)}" width="{f(6050/m)}" height="{f(3500/m)}" preserveAspectRatio="none"/>'
    s+=f'<path d="{fr.area(base)}" fill="none" stroke="#fff" stroke-width=".7" stroke-linejoin="round"/>'
    L=lambda e,n,t,z=7.6,fill='#fff':label(fr.x(e),fr.y(n),t,z,fill,BLK,1.05)
    s+=L(442560,4110980,'CHURRIANA DE LA VEGA')+L(444500,4110700,'ARMILLA')+L(440760,4109930,'LAS GABIAS')+L(443060,4107960,'ALHENDÍN')+L(445500,4108500,'OGÍJARES')+L(442700,4109760,'AIR BASE')
    return clip('ph',x0,y0,w,h,s),fr
# ------------------------------------------------------------------ 1931: the roads that ran over the land of the base
def m31(o,x0,y0,w,h,m=50,X0=441080,Y1=4111100):
    """hand-drawn draft of the 1931 map in greys; the roads of the base in thin red to the edge of the map; today's base a black line"""
    import roads31; from shapely.geometry import LineString as LS; fr=Frame(X0,Y1,m,x0,y0,w,h); base=base_of(o)
    s=f'<g opacity=".5"><image href="file://{O}m31d.png" x="{f(fr.x(440800))}" y="{f(fr.y(4111500))}" width="{f(4200/m)}" height="{f(3800/m)}" preserveAspectRatio="none"/></g>'
    s+=f'<path d="{fr.area(base)}" fill="none" stroke="{mix(BLK,.35)}" stroke-width=".32" stroke-linejoin="round"/>'
    d=''.join(fr.line(LS(v)) for v in [*roads31.ROADS.values(),*roads31.OUT.values()]); s+=f'<path d="{d}" fill="none" stroke="{RED}" stroke-width=".28" stroke-linejoin="round" stroke-linecap="round"/>'
    return clip('mm',x0,y0,w,h,s),fr
def m95(o,x0,y0,w,h,m=50,X0=441080,Y1=4111100,img='m95.png',only=None):
    """the survey sheets of 1895 to 1897 and the land register plans of 1910 and 1920 in greys (map95.py); the roads of the base in thin red to the edge of the map; today's base a black line"""
    import roads95; from shapely.geometry import LineString as LS; fr=Frame(X0,Y1,m,x0,y0,w,h); base=base_of(o)
    s=f'<g opacity=".5"><image href="file://{O}{img}" x="{f(fr.x(440800))}" y="{f(fr.y(4111500))}" width="{f(4200/m)}" height="{f(3800/m)}" preserveAspectRatio="none"/></g>'
    s+=f'<path d="{fr.area(base)}" fill="none" stroke="{mix(BLK,.35)}" stroke-width=".32" stroke-linejoin="round"/>'
    d=''.join(fr.line(LS(v)) for k,v in [*roads95.ROADS.items(),*roads95.OUT.items(),*(roads95.PIECES.items() if only else [])] if not only or k in only); s+=f'<path d="{d}" fill="none" stroke="{RED}" stroke-width=".28" stroke-linejoin="round" stroke-linecap="round"/>'
    return clip('mm',x0,y0,w,h,s),fr
# ------------------------------------------------------------------ trips a day: one line = 1,000
def trips(o,x0,y0,w,h):
    fr=Frame(439560,4114780,133,x0,y0,w,h); r=draw2.flows(o,fr); s=r['svg']; rnd=random.Random(11); T_=draw2_towns(o); B=[q.centroid for q,p in o['buildings'] if q.area>60 and fr.box.contains(q)]
    city=[(q.x,q.y) for q in B if 445250<q.x<448050 and 4112000<q.y<4114800 and not any(m.contains(q) for m in MUNI.values())]; d='' ; dots=''
    def spread(pts,n,ax):                                                               # n houses, evenly over the width of the place
        pts=sorted(pts,key=lambda v:v[0]*ax[0]+v[1]*ax[1]); return [pts[int((i+.5)*len(pts)/n+rnd.uniform(-.3,.3)*len(pts)/n)] for i in range(n)]
    for n,v in draw2.TRIPS.items():
        N=round(v/1000); inn=[(q.x,q.y) for q in B if T_[n].contains(q)]; c=np.mean(inn,0); z=np.mean(city,0); u=(z-c)/np.hypot(*(z-c)); ax=(-u[1],u[0]); a_,z_=spread(inn,N,ax),spread(city,N,ax); bend={'Las Gabias':.10,'Churriana de la Vega':.07,'Armilla':0,'Ogíjares':-.10}[n]
        for a,b in zip(a_,z_):
            L=math.dist(a,b); mx,my=(a[0]+b[0])/2+ax[0]*L*bend,(a[1]+b[1])/2+ax[1]*L*bend; p,q,e=fr.p(*a),fr.p(mx,my),fr.p(*b); d+=f'M{f(p[0])} {f(p[1])}Q{f(q[0])} {f(q[1])} {f(e[0])} {f(e[1])}'; dots+=f'<circle cx="{f(p[0])}" cy="{f(p[1])}" r=".24"/>'
    s+=f'<path d="{d}" fill="none" stroke="{RED}" stroke-width=".13" stroke-linecap="round"/><g fill="{RED}">{dots}</g>'
    # the metro: the line of today, and the new part that has not opened
    from pyproj import Transformer; tr=Transformer.from_crs(4326,25830,always_xy=True); m1=[LineString([tr.transform(*c) for c in l]) for l in json.load(open(R+'data/ex21/metro_l1.json'))['lines'] if len(l)>1]; now=''.join(fr.line(l.intersection(fr.box).simplify(4)) for l in m1 if l.intersects(fr.box)); new=[q for q,p in o['south_metro'] if p['k']=='track'][0]
    st=[Point(*v['xy']) for v in json.load(open(R+'tools/ex22_pages/metro_south_stops.json'))['stops']]; st=[new.interpolate(new.project(q)) for q in st]; nl=fr.line(new.simplify(4))
    s+=f'<g fill="none" stroke-linejoin="round"><path d="{now}{nl}" stroke="#fff" stroke-width="1.15"/><path d="{now}" stroke="{BLK}" stroke-width=".55"/><path d="{nl}" stroke="{BLK}" stroke-width=".55" stroke-dasharray="1.1 .6"/></g>'+''.join(f'<circle cx="{f(fr.x(q.x))}" cy="{f(fr.y(q.y))}" r=".62" fill="#fff" stroke="{BLK}" stroke-width=".32"/>' for q in st)
    return clip('tr',x0,y0,w,h,s),fr
def draw2_towns(o):
    from pyproj import Transformer; from shapely.ops import transform; tw=json.load(open(R+'data/vec/tour_towns.json')); TR=Transformer.from_crs(4326,25830,always_xy=True).transform; b=base_of(o); return {x['properties']['nm']:transform(TR,shape(x['geometry'])).difference(b) for x in tw['features']}
def triplabels(fr):
    L=lambda e,n,t,v=None,fill=BLK:label(fr.x(e),fr.y(n),t,6.2,fill,'#fff',1.2)+(label(fr.x(e),fr.y(n)+3.1,v,7.4,RED,'#fff',1.3,sp=.02) if v else '')
    return L(442420,4112380,'CHURRIANA','23,233')+L(446250,4110470,'ARMILLA','63,317')+L(440980,4109080,'LAS GABIAS','27,048')+L(446650,4107750,'OGÍJARES','21,867')+L(442950,4106620,'ALHENDÍN',None,GREY)+label(fr.x(442950),fr.y(4106620)+2.7,'NO DATA',5,GREY,'#fff',1)+L(446700,4114350,'GRANADA')+label(fr.ox+.9,113.0,'NEW METRO,',5,BLK,'#fff',1,a='start',sp=.05)+label(fr.ox+.9,115.4,'NOT OPEN YET',5,BLK,'#fff',1,a='start',sp=.06)
# ------------------------------------------------------------------ the fence laid out straight
def strip(o,x0,y0,w,h,note=False):
    r=draw2.strip(o,w,h); K=w/r['L']; run=[]; col={'housing':RED,'open':'#E3E0DA','road':MIDG,'green':'#D0CBC3','industry':mix(RED,.55)}; s=''
    for a,c,m in r['pieces']:
        if run and run[-1][0]==c: run[-1][2]=a+12.6
        else: run.append([c,a-12.6,a+12.6])
    for i,q in enumerate(run):                                                          # a single piece of 25 m is drawn like its neighbour
        if q[2]-q[1]<26: q[0]=run[i-1][0] if i else run[1][0]
    one=[]
    for q in run:
        if one and one[-1][0]==q[0]: one[-1][2]=q[2]
        else: one.append(q)
    run=one
    for c,a,b in run: s+=f'<rect x="{f(x0+max(0,a)*K)}" y="{f(y0)}" width="{f((min(b,r["L"])-max(0,a))*K)}" height="{f(h)}" fill="{col[c]}"/>'
    e=[q*K for q in r['ends']]                                                          # the signs stand at least 1.8 mm apart
    for _ in range(200):
        for i in range(len(e)-1):
            g_=1.8-(e[i+1]-e[i])
            if g_>0: e[i]-=g_/2; e[i+1]+=g_/2
    print('signs moved by up to %.0f m'%max(abs(a/K-b) for a,b in zip(e,r['ends'])))
    s+=''.join(f'<path d="M{f(x0+a)} {f(y0-6.4)}V{f(y0-1.25)}" stroke="{BLK}" stroke-width=".42"/><path d="M{f(x0+a-w_)} {f(y0-1.0)}H{f(x0+a+w_)}" stroke="{BLK}" stroke-width=".8"/>' for i,a in enumerate(e) for w_ in [min(1.25,.36*min(abs(a-b) for b in e if b!=a))])
    s+=label(x0+9.4,y0+h/2+.72,'HOMES',5.4,'#fff',sp=.1)+label(x0+(3216+3942)/2*K,y0+h/2+.72,'ROAD',5.4,BLK,sp=.1)+label(x0+7000*K,y0+h/2+.72,'OPEN LAND',5.4,BLK,sp=.1)+label(x0+8500*K,y0+h/2+.66,'GREEN',5,BLK,sp=.03)+(label(x0+w,y0-2.2,'THE FENCE, 8.73 km',5.6,BLK,a='end',sp=.06) if not note else '<!--N-->')
    twn=[('LAS GABIAS',0,1140),('CHURRIANA',1140,2415),('ARMILLA',2415,3190),('ALHENDÍN',3190,4517),('OGÍJARES',4517,5366),('ALHENDÍN',5366,6293),('LAS GABIAS',6293,r['L'])]
    for i,(n,a,b) in enumerate(twn): s+=(f'<path d="M{f(x0+a*K)} {f(y0-.6)}V{f(y0+h+3.9)}" stroke="{BLK}" stroke-width=".22"/>' if i else '')+label(x0+(a+b)/2*K,y0+h+3.4,n,5.2,BLK,sp=.05)
    return s,run,K

def stops_of(d):
    """the stops file, whatever its form, as points in EPSG:25830"""
    from pyproj import Transformer; TR=Transformer.from_crs(4326,25830,always_xy=True).transform; out=[]
    def walk(v):
        if isinstance(v,dict):
            if 'lon' in v and 'lat' in v: out.append(Point(*TR(v['lon'],v['lat'])))
            elif 'x' in v and 'y' in v: out.append(Point(v['x'],v['y']))
            elif v.get('type')=='Point': c=v['coordinates']; out.append(Point(*(TR(*c[:2]) if abs(c[0])<180 else c[:2])))
            else: [walk(q) for q in v.values()]
        elif isinstance(v,list):
            if len(v)==2 and all(isinstance(q,(int,float)) for q in v): out.append(Point(*(TR(*v) if abs(v[0])<180 else v)))
            else: [walk(q) for q in v]
    walk(d); return out
