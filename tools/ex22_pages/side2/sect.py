"""A cut through the houses in the drawing language of side 1: what is cut is solid red, what stands behind is drawn in lines and fades away.
section(...) returns SVG (mm) for a line C-D: footprints and floors from the atlas tiles, ground from MDT25; roofs and windows are drawn, not surveyed."""
import json,math,pickle,sys,numpy as np
from scipy.ndimage import map_coordinates,gaussian_filter
from shapely.geometry import Polygon,LineString,Point,box
from shapely.affinity import affine_transform
R=__import__('os').path.abspath(__import__('os').path.join(__import__('os').path.dirname(__file__),'../../..'))+'/'; _m=json.load(open(R+'data/manifest.json'))['terrain']['dem']
_Z=gaussian_filter(np.fromfile(R+'data/'+_m['file'],'<i2').reshape(_m['height'],_m['width']).astype(float),1.2)
def ground(x,y): return float(map_coordinates(_Z,[[(_m['oy']-y)/_m['py']-.5],[(x-_m['ox'])/_m['px']-.5]],order=1)[0])
RED,GREY='#992B2A','#A8A29A'
def mix(c,k,to=(255,255,255)): a=[int(c[i:i+2],16) for i in(1,3,5)]; return '#%02x%02x%02x'%tuple(round(u+(v-u)*k) for u,v in zip(a,to))
f=lambda v:('%.2f'%v).rstrip('0').rstrip('.')
def num(v,d=2):
    try: return max(1,int(float(v)))
    except (TypeError,ValueError): return d
class Section:
    def __init__(s,C,D,mm,depth=150,ve=1.25,ox=.34,oy=.30,front=0,floor=3.2):
        s.C,s.L=C,math.dist(C,D); s.u=((D[0]-C[0])/s.L,(D[1]-C[1])/s.L); s.v=(-s.u[1],s.u[0]); s.k=mm; s.depth,s.ve,s.ox,s.oy,s.front,s.fl=depth,ve,ox,oy,front,floor
        s.g=np.array([ground(*s.xy(q,0)) for q in range(-20,int(s.L)+21,5)]); s.g=gaussian_filter(s.g,2); s.ref=s.g.min()
    def xy(s,a,t): return s.C[0]+a*s.u[0]+t*s.v[0],s.C[1]+a*s.u[1]+t*s.v[1]
    def st(s,g): ux,uy=s.u; vx,vy=s.v; return affine_transform(g,[ux,uy,vx,vy,-(s.C[0]*ux+s.C[1]*uy),-(s.C[0]*vx+s.C[1]*vy)])
    def gz(s,a): return float(np.interp(a,range(-20,int(s.L)+21,5),s.g))-s.ref
    def P(s,a,t,z): return a*s.k+t*s.k*s.ox*0+t*s.k*s.ox, -(s.gz(a)*s.ve+z*s.ve+t*s.oy)*s.k
    def path(s,pts): return 'M'+'L'.join(f(x)+' '+f(y) for x,y in pts)+'Z'
    def house(s,g,lv,c,sw=.1,win=True):
        """one building behind the cut"""
        ring=list(Polygon(g.exterior).simplify(.6).exterior.coords)[:-1]; pg=Polygon(ring)
        if not pg.is_valid or pg.area<12: return ''
        if pg.exterior.is_ccw: ring=ring[::-1]                                       # clockwise in (a, t)
        t0=pg.centroid.y; k=min(.86,max(0,t0/s.depth)*.8); col=mix(c,k); pale=mix(c,.80+.12*k); h=lv*s.fl; o=[]; a0=pg.centroid.x; gz=s.gz(a0)
        Q=lambda a,t,z:(a*s.k+t*s.k*s.ox,-(gz*s.ve+z*s.ve+t*s.oy)*s.k)
        r=pg.minimum_rotated_rectangle; gable=lv<=3 and pg.area/r.area>.80 and pg.area<330
        if gable: ring=[q for q in list(r.exterior.coords)[:-1]]; ring=ring if not Polygon(ring).exterior.is_ccw else ring[::-1]
        n=len(ring); W=[]
        for i in range(n):
            (a1,t1),(a2,t2)=ring[i],ring[(i+1)%n]; L=math.dist(ring[i],ring[(i+1)%n])
            if L<.5: continue
            nx,nt=-(t2-t1)/L,(a2-a1)/L                                               # outward for a clockwise ring
            see=-nt+nx*(-s.ox)                                                       # faces the viewer (the eye is in front, to the left of what is behind)
            W.append((see,(t1+t2)/2,(a1,t1),(a2,t2),L,i))
        rid=[]
        if gable:
            e=[math.dist(ring[i],ring[(i+1)%4]) for i in range(4)]; j=0 if e[0]<=e[1] else 1; short=e[j]; rise=min(2.6,short*.26); A=[(ring[j][q]+ring[(j+1)%4][q])/2 for q in(0,1)]; B=[(ring[(j+2)%4][q]+ring[(j+3)%4][q])/2 for q in(0,1)]
        for see,tm,p,q,L,i in sorted([w for w in W if w[0]>0],key=lambda w:-w[1]):
            pts=[Q(*p,0),Q(*q,0),Q(*q,h),Q(*p,h)]
            if gable and i%2==j%2: M=((p[0]+q[0])/2,(p[1]+q[1])/2); pts=[Q(*p,0),Q(*q,0),Q(*q,h),Q(*M,h+rise),Q(*p,h)]
            o.append(f'<path d="{s.path(pts)}" fill="#fff" stroke="{col}" stroke-width="{f(sw)}" stroke-linejoin="round"/>')
            if win and L>3.4:
                nw=max(1,int(L/3.6)); d=''
                for x in range(nw):
                    c0=(x+.5)/nw; w=.5/L
                    for l in range(lv):
                        if l==0 and x==nw//2 and L<14: z0,z1=0,2.2
                        else: z0,z1=l*s.fl+1.0,l*s.fl+2.3
                        d+=s.path([Q(p[0]+(q[0]-p[0])*v,p[1]+(q[1]-p[1])*v,z) for v,z in((c0-w,z0),(c0+w,z0),(c0+w,z1),(c0-w,z1))])
                o.append(f'<path d="{d}" fill="{mix(c,min(.9,k+.12))}"/>')
        if gable:
            sl=[(ring[(j+1)%4],ring[(j+2)%4],B,A),(ring[(j+3)%4],ring[j],A,B)]
            for p,q,r1,r2 in sorted(sl,key=lambda v:-(v[0][1]+v[1][1])): o.append(f'<path d="{s.path([Q(*p,h),Q(*q,h),Q(*r1,h+rise),Q(*r2,h+rise)])}" fill="{pale}" stroke="{col}" stroke-width="{f(sw)}" stroke-linejoin="round"/>')
        else: o.append(f'<path d="{s.path([Q(*q,h) for q in ring])}" fill="{pale}" stroke="{col}" stroke-width="{f(sw)}" stroke-linejoin="round"/>')
        return ''.join(o)
    def behind(s,B,col=lambda g,p:RED,sw=.1):
        """B: (polygon in metres, floors, props); returns the SVG of everything behind the cut, far to near"""
        q=[]
        for g,lv,p in B:
            h=s.st(g); a,t=h.centroid.x,h.centroid.y
            if s.front<t<s.depth and -30<a+t*s.ox and a<s.L+20: q.append((t,h,lv,p))
        return ''.join(s.house(h,lv,col(h,p),sw) for t,h,lv,p in sorted(q,key=lambda v:-(v[1].bounds[1]+v[0])/2)),len(q)
    def cut(s,B,col=lambda g,p:RED):
        ln=LineString([(0,0),(s.L,0)]); o=[]; n=0
        for g,lv,p in B:
            h=s.st(g); i=ln.intersection(h)
            for q in getattr(i,'geoms',[i]):
                if q.geom_type!='LineString' or q.length<2.5: continue
                a,b=q.bounds[0],q.bounds[2]; z=lv*s.fl; r=min(2.4,(b-a)*.2) if lv<=3 and b-a<18 else 0; g0=s.gz((a+b)/2); Q=lambda x,zz:(x*s.k,-(g0+zz)*s.ve*s.k); n+=1
                o.append(f'<path d="{s.path([Q(a,-1.5),Q(a,z),Q((a+b)/2,z+r),Q(b,z),Q(b,-1.5)])}" fill="{col(h,p)}"/>')
        return ''.join(o),n
    def soil(s,a,b,c,th=1.5):
        xs=np.linspace(a,b,max(2,int((b-a)/6))); up=[(x*s.k,-s.gz(x)*s.ve*s.k) for x in xs]; return f'<path d="{s.path(up+[(x,y+th) for x,y in up[::-1]])}" fill="{c}"/>'
if __name__=='__main__':
    o=pickle.load(open(sys.argv[1],'rb')); from collections import Counter
    base=[g for g,p in o['base_edge'] if p['k']=='base'][0]
    B=[(q,num(p.get('lv')),p) for g,p in o['buildings'] for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon']
    F=(442700,4110618); u=(.2198,-.9755); C=(F[0]-330*u[0],F[1]-330*u[1]); E=(F[0]+130*u[0],F[1]+130*u[1])
    s=Section(C,E,146/460); a,n=s.behind(B); c,n2=s.cut(B); print('behind',n,'cut',n2,'ground',round(s.g.min(),1),round(s.g.max(),1))
    ln=LineString([C,E]); i=ln.intersection(base.exterior); print('fence at',[round(Point(C).distance(q)) for q in getattr(i,'geoms',[i])])
    open(sys.argv[2],'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-2 -40 152 48" width="1520" height="480"><rect x="-2" y="-40" width="152" height="48" fill="#fff"/>{a}{c}{s.soil(0,s.L,RED)}</svg>')
