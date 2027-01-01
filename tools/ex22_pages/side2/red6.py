"""The lower half of side 2, sixth version: the red map at 1:50,000 under the big sentence, and the pale streets of the red foot.
The same things as on the large red map (parts.hero): five towns, the borders, the shares of the base, the way on foot, the thirteen ends, the line of the section."""
from parts import *
from shapely.ops import substring
from PIL import Image,ImageDraw,ImageFilter
K_=.82                                                                                   # the lines are a little thinner than on the map at 1:36,000
def fade(x0,y0,w,h,polys,px=6):
    """the sheet's red with soft edges: the words stand on it, the map comes out under it; polys = [(points, blur in mm, strength)]"""
    al=np.zeros((int(h*px),int(w*px)))
    for poly,blur,top in polys:
        pad=int(5*blur*px); im=Image.new('L',(int(w*px)+2*pad,int(h*px)+2*pad),0); ImageDraw.Draw(im).polygon([((x-x0)*px+pad,(y-y0)*px+pad) for x,y in poly],fill=255); v=np.asarray(im.filter(ImageFilter.GaussianBlur(blur*px)),float)[pad:-pad,pad:-pad]/255*top; al=1-(1-al)*(1-v)
    out=Image.new('RGBA',al.shape[::-1],tuple(int(RED[i:i+2],16) for i in(1,3,5))+(255,)); out.putalpha(Image.fromarray((al*255).round().astype('uint8'))); out.save(O+'fade6.png')
    return f'<image href="file://{O}fade6.png" x="{f(x0)}" y="{f(y0)}" width="{f(w)}" height="{f(h)}" preserveAspectRatio="none"/>'
def trace(net,base,q,n):
    """walk back along the street from its end, as straight as possible at every corner (as on the large map)"""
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
def red6(o,x0,y0,w,h,X0,Y1,m=50,words=None):
    fr=Frame(X0,Y1,m,x0,y0,w,h); base=base_of(o); B=fr.box; q_=lambda v:f(v*K_); s=f'<rect x="{f(x0)}" y="{f(y0)}" width="{f(w)}" height="{f(h)}" fill="{RED}"/>'
    pub=lambda q,p:not(p.get('hw')=='service' and q.intersects(base.buffer(-15)))
    wd={'track':.05,'path':.04,'service':.04,'residential':.09,'unclassified':.09,'living_street':.09,'pedestrian':.09,'tertiary':.16,'secondary':.22,'primary':.26,'trunk':.3,'motorway':.36}
    s+=g(streets(fr,o,wd,keep=pub),lambda k:mix(RED,.24) if wd[k]<.08 else mix(RED,.6) if wd[k]<.12 else mix(RED,.85),wd)
    riv=''.join(fr.line(q.intersection(B).simplify(3)) for q,p in o['water'] if p.get('nm')=='Río Dílar' and q.intersects(B)); s+=f'<path d="{riv}" fill="none" stroke="{mix(RED,.42)}" stroke-width=".4" stroke-linejoin="round" stroke-linecap="round"/>'
    bl=[q for q,p in o['buildings'] if q.area>25 and q.intersects(B)]; out=[q for q in bl if not q.centroid.within(base)]; ins=[q for q in bl if q.centroid.within(base)]
    s+=f'<path d="{"".join(fr.area(q.simplify(1).intersection(B)) for q in out)}" fill="#fff" fill-rule="evenodd"/>'
    lim=unary_union([v.boundary for v in MUNI.values()]).difference(base.buffer(1)).intersection(B); lim=linemerge(lim) if lim.geom_type!='LineString' else lim; s+=hal(fr.line(lim.simplify(4)),'#fff',q_(.8),RED,q_(1.7))
    s+=f'<path d="{fr.area(base)}" fill="none" stroke="{RED}" stroke-width="{q_(2.8)}" stroke-linejoin="round"/><path d="{fr.area(base)}" fill="#fff"/>'
    inl=unary_union([v.boundary for v in PIECE.values()]).difference(base.boundary.buffer(3)); inl=linemerge(inl) if inl.geom_type=='MultiLineString' else inl
    s+=f'<path d="{fr.line(LineString([RA,RB]))}" stroke="#D9D5CE" stroke-width="{f(32/m)}" fill="none"/><path d="{"".join(fr.area(q.simplify(.8)) for q in ins)}" fill="{MIDG}"/><path d="{fr.line(inl.simplify(3))}" fill="none" stroke="{RED}" stroke-width="{q_(.55)}" stroke-linejoin="round"/>'
    # thirteen ends
    ed=base.exterior; net=[q for q,p in o['streets'] if q.distance(base)<520 and p.get('hw')!='motorway']; und=ov=''; E_=[v[0] for v in o['base_edge'] if v[1]['k']=='deadend']
    for q in E_:
        t=ed.project(q); p1,p2=ed.interpolate(max(0,t-25)),ed.interpolate(min(ed.length,t+25)); k=math.hypot(p2.x-p1.x,p2.y-p1.y); T_=((p2.x-p1.x)/k,(p2.y-p1.y)/k); crowd=min(math.dist((q.x,q.y),(r.x,r.y)) for r in E_ if r is not q); h_=(1.4 if crowd>150 else max(.5,min(1.,crowd*.40/m)))*m; P_=trace(net,base,q,230 if crowd>150 else 62); d=fr.line(LineString(P_)) if len(P_)>1 else ''
        bar=fr.line(LineString([(q.x-T_[0]*h_,q.y-T_[1]*h_),(q.x+T_[0]*h_,q.y+T_[1]*h_)])); z=K_*(1 if crowd>150 else .55); und+=f'<path d="{d}" stroke-width="{f(1.5*z)}"/><path d="{bar}" stroke-width="{f(2*z)}" stroke-linecap="square"/>'; ov+=f'<path d="{d}" stroke-width="{f(.72*z)}"/><path d="{bar}" stroke-width="{f(1.15*z)}"/>'
    print('ends',len(E_))
    # the way on foot from Churriana to Alhendin round the fence, and the straight line
    way={v[1]['k']:v[0] for v in o['base_edge'] if v[1].get('r')=='churriana_alhendin'}; r_=way['route']; gap=54*m/36*.92; off=base.buffer(gap).exterior; W_=[r_.interpolate(t) for t in np.arange(0,r_.length+1,8)]; W_=[off.interpolate(off.project(q)) if base.distance(q)<gap else q for q in W_]; W_=[(q.x,q.y) for q in W_]; w0,w1=fr.p(*W_[0]),fr.p(*W_[-1])
    V_=np.array(W_); k5=np.ones(5)/5; V_[2:-2]=np.column_stack([np.convolve(V_[:,i],k5,'valid') for i in (0,1)]); d=fr.line(LineString(V_).simplify(3))
    s+=f'<path d="M{f(w0[0])} {f(w0[1])}L{f(w1[0])} {f(w1[1])}" stroke="#fff" stroke-width=".85" fill="none"/><path d="M{f(w0[0])} {f(w0[1])}L{f(w1[0])} {f(w1[1])}" stroke="{BLK}" stroke-width=".36" stroke-dasharray="1.3 .8" fill="none"/><g fill="none" stroke-linejoin="round" stroke-linecap="round"><path d="{d}" stroke="#fff" stroke-width="{q_(1.75)}"/><path d="{d}" stroke="{BLK}" stroke-width="{q_(.95)}" stroke-dasharray="0 {q_(1.62)}"/></g>'
    s+=''.join(f'<circle cx="{f(q[0])}" cy="{f(q[1])}" r="1.1" fill="#fff" stroke="{BLK}" stroke-width=".5"/>' for q in (w0,w1))
    s+=f'<g fill="none" stroke="#fff" stroke-linejoin="round">{und}</g><path d="{fr.area(base)}" fill="none" stroke="{BLK}" stroke-width="{q_(.85)}" stroke-linejoin="round"/><g fill="none" stroke="{BLK}" stroke-linejoin="round">{ov}</g>'
    c,d_=(443544.4,4110469.2),(443565.4,4110993.8); a,b=fr.p(*c),fr.p(*d_); hl=LineString([c,d_]).difference(base.buffer(24)); s+=f'<path d="{fr.line(hl)}" stroke="#fff" stroke-width="1.3" fill="none"/><path d="M{f(a[0])} {f(a[1])}L{f(b[0])} {f(b[1])}" stroke="{BLK}" stroke-width=".42" stroke-dasharray="1.9 .7 .45 .7"/>'
    return s,fr
def foot(o,x0,y0,w,h,X0=445150,Y1=4114950,m=19):
    """plain red with the pale streets of the city, as on the panel of the other versions"""
    fr=Frame(X0,Y1,m,x0,y0,w,h); wd={k:v*1.15 for k,v in {'residential':.11,'unclassified':.11,'living_street':.11,'pedestrian':.11,'tertiary':.18,'secondary':.24,'primary':.3,'trunk':.36,'motorway':.42}.items()}
    return clip('ft',x0,y0,w,h,g(streets(fr,o,wd,tol=4),lambda k:mix(RED,.10) if wd[k]<.15 else mix(RED,.16),wd))
