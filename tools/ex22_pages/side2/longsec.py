"""The long section of side 2: along the axis of the runway from Alhendin over the base to Churriana, looking west. The ground at its true slope, heights above it x 5.
Ground: MDT25. Houses: footprints and floors from the atlas tiles (3.2 m a floor). Flight limit: our computation from RD 118/2019 (ceil_wide.npz), an approximation."""
from sect2 import *
from scipy.ndimage import gaussian_filter1d
RA,RB=(443555.3,4110490.8),(443503.3,4109192.3); VE=5.
class Flat(Sec):
    """the ground keeps its true slope; only what stands on it is stretched"""
    def gz(s,a): return super().gz(a)/s.ve
A0,A1=-3210.,1540.                                                                       # metres along the axis, 0 = north end of the runway
def setup(o,x0,x1,ylow):
    """x0..x1 in mm hold A0..A1; ylow = the sheet's y of the lowest ground"""
    k=math.dist(RA,RB); u=((RA[0]-RB[0])/k,(RA[1]-RB[1])/k); v=(-u[1],u[0]); xy=lambda a:(RA[0]+a*u[0]+10*v[0],RA[1]+a*u[1]+10*v[1]); mm=(x1-x0)/(A1-A0); base=[g for g,p in o['base_edge'] if p['k']=='base'][0]
    s=Flat(xy(A0),xy(A1),mm,depth=330,ve=VE,ox=.4,oy=0.)       # oy=0: every house stands on the ground line, also those far behind the cut
    s.d0=130
    F=ceil(); t=np.arange(0,A1-A0+.1,10); g=np.array([s.gz(q) for q in t]); L=np.array([float(F(xy(A0+q)[::-1])) for q in t]); top=gaussian_filter1d(g+np.clip(L,0,None),5); gap=top-g; e0=lambda a:np.interp(a-A0,t,gap); top=top-np.where(t+A0>=62,e0(62.)*np.clip(1-(t+A0-62)/150,0,1),0)-np.where(t+A0<=-1362,e0(-1362.)*np.clip(1-(-1362-t-A0)/150,0,1),0)      # the limit begins on the ground
    X=lambda a:x0+(a-A0)*mm; G=lambda a:ylow-np.interp(a-A0,t,g)*VE*mm; T=lambda a:ylow-np.interp(a-A0,t,top)*VE*mm; H=lambda a:float(F(xy(a)[::-1]))
    ln=LineString([xy(A0),xy(A1)]); pos=lambda p:(p[0]-xy(0)[0])*u[0]+(p[1]-xy(0)[1])*u[1]; fe=sorted(pos(p.coords[0]) for p in ln.intersection(base.exterior).geoms); trk=[q for q,p in o['south_metro'] if p['k']=='track'][0]; me=pos(ln.intersection(trk).centroid.coords[0])
    return dict(s=s,X=X,G=G,T=T,H=H,fe=fe,me=me,base=base,mm=mm,ln=ln,pos=pos)
def draw(o,x0,x1,ylow,bottom,soil='#EFECE7'):
    q=setup(o,x0,x1,ylow); s,X,G,T,H,fe,me,base,mm=(q[k] for k in ('s','X','G','T','H','fe','me','base','mm')); far=q['ln'].buffer(400); z=''
    N,S_=(70.,A1),(A0,-1370.)                                                             # where the limit leaves the ground, north and south of the runway
    for a,b in (S_,N):
        xs=np.linspace(a,b,120); up=[(X(t),T(t)) for t in xs]; dn=[(X(t),G(t)) for t in xs[::-1]]; z+=f'<path d="{s.path(up+dn)}" fill="{mix(RED,.90)}"/>'; d=''.join(f'M{f(X(t))} {f(G(t))}V{f(T(t))}' for t in np.arange(math.ceil(a/25)*25,b,25)); z+=f'<path d="{d}" stroke="{mix(RED,.62)}" stroke-width=".09"/>'
    B=[(p,num(r.get('lv')),r) for g,r in o['buildings'] if g.intersects(far) and not g.centroid.within(base) for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon']
    a_,n=s.behind(B,sw=.07); c_,n2=s.cut(B); z+=f'<g transform="translate({f(x0)},{f(ylow)})">{a_}{c_}</g>'
    xs=np.linspace(A0,A1,300); z+=f'<path d="{s.path([(X(t),G(t)) for t in xs]+[(x1,bottom),(x0,bottom)])}" fill="{soil}"/>'
    def line(a,b,c,w,dy=0,cap='butt'): return f'<path d="M'+'L'.join(f'{f(X(t))} {f(G(t)+dy)}' for t in np.linspace(a,b,max(2,int((b-a)/20))))+f'" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="{cap}"/>'
    z+=line(A0,fe[0],RED,1.1,.43)+line(fe[1],A1,RED,1.1,.43)+line(fe[0],fe[1],INK,.35,.17)+line(-1299.5,0,INK,1.5,.75)
    for a in fe: z+=f'<path d="M{f(X(a))} {f(G(a)+.3)}V{f(G(a)-2.6*VE*mm-.6)}" stroke="{INK}" stroke-width=".55"/>'
    z+=f'<rect x="{f(X(me)-.35)}" y="{f(G(me)-3.6*VE*mm)}" width=".7" height="{f(3.4*VE*mm)}" fill="{INK}"/><rect x="{f(X(me)+.6)}" y="{f(G(me)-3.6*VE*mm)}" width=".7" height="{f(3.4*VE*mm)}" fill="{INK}"/>'
    for a,b in (S_,N): z+='<path d="M'+'L'.join(f'{f(X(t))} {f(T(t))}' for t in np.linspace(a,b,160))+f'" fill="none" stroke="{INK}" stroke-width=".55" stroke-dasharray="2.6 1.3"/>'
    print('behind',n,'cut',n2,'fences',[round(v) for v in fe],'metro',round(me),'heights',{round(v):round(H(v),1) for v in (fe[0],fe[1],-3000,-2500,700,1000,1300)}); return f'<clipPath id="ls"><rect x="{f(x0)}" y="200" width="{f(x1-x0)}" height="130"/></clipPath><g clip-path="url(#ls)">{z}</g>'+heli(X(-560),G(-560)-9.5),q
def heli(x,y,k=1.):
    """a sign, not to scale: the base is a school for helicopter pilots"""
    return f'<g transform="translate({f(x)},{f(y)}) scale({k})" fill="{INK}"><path d="M-3.6 .2C-3.6 -1.1 -2.5 -1.9 -1 -1.9H.9C1.9 -1.9 2.5 -1.5 3 -.9L8.2 -.75L9 -2.3H9.7L9.5 -.1L3.3 .55C2.7 1.2 1.9 1.5 .8 1.5H-1.9C-3 1.5 -3.6 1 -3.6 .2Z"/><path d="M-3 -.1C-2.9 -.9 -2.2 -1.35 -1.2 -1.35V-.1Z" fill="#fff"/><path d="M-6.9 -2.75H6.7" stroke="{INK}" stroke-width=".32" fill="none"/><path d="M-.1 -1.8V-2.9M-1.7 1.4L-2 2.4M1 1.4L1.3 2.4M-3.3 2.15C-3.2 2.4 -3 2.45 -2.7 2.45H2.3" stroke="{INK}" stroke-width=".28" fill="none"/><circle cx="9.5" cy="-1.5" r="1" fill="none" stroke="{INK}" stroke-width=".22"/></g>'
def words(o,x0,x1,ylow,label,ybase=315.4):
    """every word of the drawing, as live text; dark on the pale ground, the towns in red"""
    q=setup(o,x0,x1,ylow); X,G,T,H,fe,me,mm=(q[k] for k in ('X','G','T','H','fe','me','mm')); L=lambda x,y,t,z=5.6,c=INK,a='middle',sp=.06:label(x,y,t,z,c,sp=sp,a=a); z=''; ln=''; over=lambda a,w:min(T(a+d/mm) for d in (-w,0,w))-1.3      # a word above the limit stays clear of it over its whole width
    for a in (-2500,fe[0],fe[1],800,1200):
        h=H(a); t=f'{round(h) if a!=fe[1] else 20} m'; z+=L(X(a),over(a,4.5),t,7.4,INK,sp=.01); ln+=f'<path d="M{f(X(a))} {f(G(a))}V{f(T(a))}M{f(X(a)-.7)} {f(T(a))}H{f(X(a)+.7)}" stroke="{INK}" stroke-width=".28" fill="none"/>'
    for a in (-2160,1000): z+=L(X(a),over(a,9),'FLIGHT LIMIT',5.6,INK)
    for a in fe: ln+=f'<path d="M{f(X(a))} {f(G(a)+4.6 if a==fe[0] else G(a)+1.)}V{f(ybase+.3)}" stroke="{INK}" stroke-width=".18" fill="none"/>'
    z+=L(X(fe[0]),G(fe[0])+3.6,'FENCE')+L(X(fe[1])-1,G(fe[1])+5.,'FENCE',a='end')+L(X(me)+.4,G(fe[1])+5.,'NEW METRO',a='start')+L(X(-820),G(-820)+4.6,'RUNWAY, 1,300 m')
    z+=L(x0+5,ybase,'ALHENDÍN',8,RED,a='start')+L((X(fe[0])+X(fe[1]))/2-6,ybase,'AIR BASE',8,sp=.09)+L(X(fe[1])+24.5,ybase,'CHURRIANA DE LA VEGA',8,RED,a='start')
    b=200*mm; x=128.; ln+=f'<path d="M{f(x)} {f(ybase-.8)}H{f(x+b)}" stroke="{INK}" stroke-width=".35"/>'; z+=L(x+b+1.3,ybase,'200 m',5.8,a='start',sp=.02)+L(188.,ybase,'HEIGHTS ABOVE GROUND × 5',5.6,a='start',sp=.04); return ln,z
