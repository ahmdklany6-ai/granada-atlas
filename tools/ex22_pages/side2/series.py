"""Three maps of the same place for side 2 (draft after the partner's remark that the maps do not speak one language): the same frame, the same scale, the same grey aerial photo,
the same thin black line for the fence; red is the one subject of each map. 1956: homes of that time; trips a day; today: homes, fence and the thirteen ends.
usage (pictures): series.py"""
import sys,json,glob,re,numpy as np,cv2
from base2 import *
from fence10 import base_of,BLK,RED
def img(file,x,y,w,h): return f'<image href="file://{file}" x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" preserveAspectRatio="none"/>'
from shapely.geometry import shape,LineString,Point,Polygon,box as bx
import shapely,fence10,links10 as L10
M=56; X0,Y1=439300,4112300; W_,H_=146.67,80.; K_=.5                # metres to a millimetre; upper left corner; size on the sheet; pixels to a metre
FIVE=('Armilla','Churriana de la Vega','Las Gabias','Alhendín','Ogíjares'); R0=np.array([0x99,0x2B,0x2A],np.float32); INK_=np.array([0x1E,0x1B,0x1A],np.float32); PINK=np.array([0xF7,0xCD,0xC8],np.float32)
w,h=round(W_*M),round(H_*M); SZ=(round(w*K_),round(h*K_))
def five(): d=json.load(open(T+'muni/muni.json')); return shapely.unary_union([shape(d[k]).buffer(0) for k in FIVE])
def grey(g,lo,mean=None):
    v=cv2.createCLAHE(1.4,(8,8)).apply(g).astype(np.float32)/255
    if mean: v=np.clip((v-v.mean())*(mean[1]/v.std())+mean[0],0,1)
    return v,INK_+(255-INK_)*(lo+(1-lo)*np.clip((v-.08)/.84,0,1))[...,None]
def mask(gs,q=2):
    m=np.zeros((SZ[1]*q,SZ[0]*q),np.uint8)
    for g in gs:
        for p in getattr(g,'geoms',[g]):
            if p.geom_type!='Polygon' or p.is_empty: continue
            P=lambda r:np.array([((x-X0)*K_*q,(Y1-y)*K_*q) for x,y in r.coords],np.int32); cv2.fillPoly(m,[P(p.exterior)],255)
            for i in p.interiors: cv2.fillPoly(m,[P(i)],0)
    return cv2.resize(m,SZ,interpolation=cv2.INTER_AREA).astype(np.float32)[...,None]/255
def pictures():
    import homes56; S_=lambda n,o:cv2.imwrite(O+n,np.clip(o,0,255)[...,::-1].astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,93])
    g=cv2.imread(T+'w56/wide.png',0); n=np.zeros((500,8500),np.uint8)
    for p in glob.glob(T+'dl_56n/n_*.png'): x=int(re.findall(r'n_(\d+)',p)[0]); n[:,x-439200:x-439200+1700]=cv2.imread(p,0)
    a,b=n[300:500,:8500].astype(float),g[:200,:8500].astype(float); print('join of the two cuts of 1956: mean difference',round(abs(a-b).mean(),2))
    big=np.vstack([n[:300],g[:,:8500]]); c=big[4112400-Y1:4112400-Y1+h,X0-439200:X0-439200+w]; c=cv2.resize(c,SZ,interpolation=cv2.INTER_AREA)
    # homes of 1956: the mask of pic56.py (q=.75 m, 440000/4112100)
    q=.75; gg=cv2.imread(T+'p56/all.png',0); m=np.zeros(gg.shape,np.uint8); P=lambda r:np.array([((x-440000)/q,(4112100-y)/q) for x,y in r],np.int32); A,Hh=homes56.world()
    for r in A: cv2.fillPoly(m,[P(r)],255)
    for r in Hh: cv2.fillPoly(m,[P(r)],0)
    s=cv2.GaussianBlur(gg,(0,0),1.6).astype(np.float32); loc=cv2.GaussianBlur(gg.astype(np.float32),(0,0),45)
    def bright(d,least,k,area):
        b=cv2.morphologyEx((s>np.maximum(loc+d,least)).astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k))); n_,l,sv,_=cv2.connectedComponentsWithStats(b); return np.isin(l,1+np.flatnonzero((sv[1:,4]>area)&(np.maximum(sv[1:,2],sv[1:,3])>46)))
    m[bright(20,150,9,420)|bright(14,132,5,260)]=0; n_,l,sv,_=cv2.connectedComponentsWithStats(m); m=np.where(np.isin(l,1+np.flatnonzero(sv[1:,4]>150)),255,0).astype(np.uint8)
    ms=cv2.warpAffine(cv2.GaussianBlur(m,(0,0),1.1),np.float32([[1/K_/q,0,(X0-440000)/q],[0,1/K_/q,(4112100-Y1)/q]]),SZ,flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP).astype(np.float32)[...,None]/255
    LO=.5; v,gr=grey(c,LO); st=(v.mean(),v.std()); print('1956 mean, spread',st); S_('s56.jpg',gr*(1-ms)+R0*(.66+.52*v[...,None])*ms)
    t=np.zeros((4800,8400,3),np.uint8)
    for p in glob.glob(T+'dl_pnoa2/p_*.jpg'): x,y=map(int,re.findall(r'p_(\d+)_(\d+)',p)[0]); t[4112500-y-2400:4112500-y,x-439200:x-439200+2800]=cv2.imread(p)
    for p in glob.glob(T+'dl_pnoa2/h_*.jpg'): x,y=map(int,re.findall(r'h_(\d+)_(\d+)',p)[0]); t[4112500-y-1200:4112500-y,x-439200:x-439200+1400]=cv2.imread(p)
    c=cv2.resize(cv2.cvtColor(t[4112500-Y1:4112500-Y1+h,X0-439200:X0-439200+w],cv2.COLOR_BGR2GRAY),SZ,interpolation=cv2.INTER_AREA); c=seam(c,base_of(data())); v,gr=grey(c,LO,st)
    o=data(); base=base_of(o); B=bx(X0,Y1-h,X0+w,Y1); F5=five(); hm=[q_ for q_ in fence10.homes(o,B,base) if q_.centroid.within(F5)]; print('homes of the five towns',len(hm))
    a=mask(hm); ps=[Polygon(x['r']).buffer(0) for x in json.load(open(T+'geo/possible_homes.json')) if len(x['r'])>3]; b=mask(ps); red=R0*(.9+.2*v[...,None]); S_('snow.jpg',(gr*(1-b)+np.array(hexrgb(fence10.PLANNED),np.float32)*b)*(1-a)+red*a)
    pr=shapely.unary_union([shape(x).buffer(0) for x in json.load(open(T+'prot/prot.json')).values()]).intersection(B).difference(base); k=mask([pr]); v2,g2=grey(c,.62,st); S_('strips.jpg',g2*(1-k)+g2*(PINK/255)*k)
def seam(c,base):
    """two flight sheets of today's photo meet inside the base with a step in brightness: the lower one is lifted to the upper one, fading out over 500 m (brightness only)"""
    k=mask([base.buffer(-30)])[...,0]>.5; c=c.astype(np.float32); m=np.array([c[i][k[i]].mean() if k[i].sum()>60 else np.nan for i in range(len(c))]); r=range(1500,1750); d=[np.nanmean(m[i-6:i])-np.nanmean(m[i+1:i+7]) for i in r]; i=int(np.argmax(np.abs(d))); print('step',round(float(d[i]),1),'at y',Y1-(r[0]+i)/K_)
    ramp=np.zeros(len(c)); j=r[0]+i; ramp[j:]=np.clip(1-np.arange(len(c)-j)/250,0,1)*d[i]; return np.clip(c+ramp[:,None]*mask([base])[...,0],0,255).astype(np.uint8)
def hexrgb(c): return [int(c[i:i+2],16) for i in(1,3,5)]
def frame(x0,y0): return Frame(X0,Y1,M,x0,y0,W_,H_)
def line(fr,o): return f'<path d="{fr.area(base_of(o))}" fill="none" stroke="#fff" stroke-width=".95" stroke-linejoin="round" stroke-opacity=".8"/><path d="{fr.area(base_of(o))}" fill="none" stroke="{BLK}" stroke-width=".5" stroke-linejoin="round"/>'
TW=dict(CHURRIANA=(441560,4111290),ARMILLA=(444950,4110480),ALHENDÍN=(442560,4107930),OGÍJARES=(445600,4108420)); TW['LAS GABIAS']=(440560,4109560)
def towns(fr,z=5.6): return ''.join(label(*fr.p(*v),k,z,BLK,'#fff',1.2) for k,v in TW.items())
def old(o,x0,y0): fr=frame(x0,y0); return img(O+'s56.jpg',x0,y0,W_,H_)+line(fr,o)+towns(fr)
def now(o,x0,y0):
    fr=frame(x0,y0); ed=base_of(o).exterior; t=sorted(ed.project(v[0]) for v in o['base_edge'] if v[1]['k']=='deadend'); gap=1.75*M
    for _ in range(80):
        for i in range(len(t)-1):
            d=gap-(t[i+1]-t[i])
            if d>0: t[i]-=d/2; t[i+1]+=d/2
    return img(O+'snow.jpg',x0,y0,W_,H_)+line(fr,o)+''.join(f'<circle cx="{f(a)}" cy="{f(b)}" r=".7" fill="#fff" stroke="{BLK}" stroke-width=".45"/>' for a,b in (fr.p(*ed.interpolate(v).coords[0]) for v in t))+towns(fr)
def trips(o,x0,y0):
    fr=frame(x0,y0); s=img(O+'strips.jpg',x0,y0,W_,H_); RT={k:v for k,v in json.load(open(T+'muni/routes.json')).items() if k in('ARMILLA','LAS GABIAS','CHURRIANA','OGÍJARES')}
    d=''.join(fr.line(LineString(v).intersection(fr.box).simplify(4)) for v in RT.values()); s+=f'<path d="{d}" fill="none" stroke="#fff" stroke-width="1.5" stroke-opacity=".8" stroke-linejoin="round"/>'+line(fr,o)+f'<path d="{d}" fill="none" stroke="{RED}" stroke-width=".8" stroke-linejoin="round"/>'
    gx=fr.x(445562); s+=f'<path d="M{f(gx)} {f(y0+.5)}l-1.5 2.6h3z" fill="{RED}"/>'+label(gx+3,y0+3.2,'TO GRANADA',6.6,BLK,'#fff',1.2,a='start',sp=.05)
    for n,dx,dy,a in(('CHURRIANA',-1.9,.2,'end'),('ARMILLA',9,9.6,'start'),('LAS GABIAS',0,3.6,'middle'),('OGÍJARES',1.9,-.6,'start')):
        p=fr.p(*RT[n][0]); s+=f'<circle cx="{f(p[0])}" cy="{f(p[1])}" r="1.05" fill="{RED}" stroke="#fff" stroke-width=".3"/>'+label(p[0]+dx,p[1]+dy,n,5.6,BLK,'#fff',1.2,a=a)+label(p[0]+dx,p[1]+dy+2.9,f'{L10.LINKS[n][0]:,}',7.4,RED,'#fff',1.2,sp=.01,a=a)
    s+=label(*fr.p(*TW['ALHENDÍN']),'ALHENDÍN',5.6,BLK,'#fff',1.2)+label(*fr.p(443350,4111980),'VEGA',6.8,RED,'#fff',0.9,sp=.16)+label(*fr.p(446650,4110650),'VEGA',6.8,RED,'#fff',.9,sp=.16)
    return s
if __name__=='__main__': pictures()
