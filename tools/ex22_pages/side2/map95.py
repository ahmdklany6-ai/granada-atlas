"""The land of the base before the airfield, one grey picture of 2 pixels a metre (EPSG:25830) put together from old sheets:
first survey 1:25,000 of the Instituto Geografico (Alhendin 1895, Gabia la Chica 1896, Armilla and Ogijares 1895 to 1897; CC BY 4.0 IGN) and
land register plans of Gabia la Grande (1910) and Churriana (1920; Archivo Historico Provincial de Granada), from the IECA map library.
The squares of the IGN map service are placed already; the other sheets are bent on to places that have not moved:
corners of the town borders (muni.json), the Alhama road along the north of the base, the bridges over the Dilar.
use: map95.py fetch | small | join   (SIDE2_WORK = work folder; sheets in ieca/orig/<number>-color.jpg)"""
import sys,os,json,subprocess,time; S=os.environ['SIDE2_WORK'].rstrip('/')+'/'; D=S+'s95/'; X0,Y1,W,H=440800,4111500,4200,3800
# picture x, picture y, east, north
_a=lambda *q:[((e-X0)*2,(Y1-n)*2,a,b) for e,n,a,b in q]
CTL={
 'ign':_a((443385,4109345,443348,4109308),(443165,4108770,443124,4108745),(443850,4110123,443840,4110143),(444035,4110343,444062,4110409),(444126,4110298,444140,4110335),(444340,4110057,444375,4110116),(444578,4109872,444571,4109887),(443668,4108378,443638,4108369),(444046,4109629,444045,4109629),(444016,4109249,443992,4109249),(443975,4108916,443946,4108916),(443890,4108365,443862,4108365),(442035,4108545,441939,4108557),(441668,4108450,441569,4108422),(441460,4108400,441437,4108382),(441395,4108205,441344,4108177),(441300,4108015,441296,4108022)),   # only the Alhendin sheet: the service lays it 30 to 70 m off
 '20299902-color':[(4015,1915,442358,4110604),(4108,1888,442563,4110675),(4013,1940,442366,4110560),(4126,1926,442597,4110611),(4238,2114,442867,4110079),(4303,2197,443055,4109881),(4325,2243,443097,4109758),(4350,2305,443178,4109613),(4420,2420,443348,4109308),(4345,2650,443124,4108745),(4190,2703,442820,4108685),(4120,2820,442650,4108418),(4015,2740,442315,4108595),(3777,2790,441690,4108432)],
 '110615500-color':[(2145,2310,442358,4110604),(2420,2045,442563,4110675),(2525,2127,442595,4110611),(3745,1160,443409,4110791),(3640,2745,442928,4110015),(3870,2830,443055,4109881),(4420,3265,443178,4109613),(4965,3580,443348,4109308),(5165,1315,444062,4110409),(4770,1285,443859,4110460)],
 '110616000-color':[(4663,4894,443859,4110460),(3741,4662,443409,4110791),(4524,4183,443864,4110894),(4292,4837,443654,4110559),(3944,4779,443501,4110692),(3451,4523,443295,4110928),(3002,4291,443059,4111145)],
 '110658500-color':[(900,2443,441392,4110343),(1400,2305,441809,4110437),(2070,2124,442368,4110557),(2070,2062,442358,4110604),(1120,1320,441600,4111265),(1117,972,441566,4111556),(1649,3090,442018,4109730)],
 '110658600-color':[(1765,1937,441392,4110343),(1400,2020,441088,4110276),(1975,830,441600,4111265),(2340,2480,441855,4109835),(1985,2848,441559,4109532),(1700,2832,441364,4109591)],
 '110658700-color':[(2185,2060,441585,4111285),(1685,2385,441095,4110985),(1885,2060,441240,4111255)]}
SM={'ign':20,'20299902-color':20,'110615500-color':20,'110616000-color':0,'110658500-color':20,'110658600-color':0,'110658700-color':0}
def simil(n):
    import numpy as np; c=np.array(CTL[n],float); A=[];b=[]
    for x,y,e,m in c: A+=[[x,y,1,0],[y,-x,0,1]]; b+=[e,-m]
    # east = a x + b y + tx ; -north = a y - b x + ty
    a,s,tx,ty=np.linalg.lstsq(np.array(A),np.array(b),rcond=None)[0]; return lambda p:np.c_[a*p[:,0]+s*p[:,1]+tx,-(a*p[:,1]-s*p[:,0]+ty)],np.hypot(a,s)
_c={}
def bend(n):
    """(picture -> land, land -> picture): one turn and size for the whole sheet, then a soft bend through the fixed places"""
    if n in _c: return _c[n]
    import numpy as np; from scipy.interpolate import RBFInterpolator as R
    c=np.array(CTL[n],float); f,k=simil(n); p=c[:,:2]; q=c[:,2:]; r=q-f(p); lo,hi=p.min(0),p.max(0); m=(hi-lo).max()*.9
    far=np.array([[lo[0]-m,lo[1]-m],[hi[0]+m,lo[1]-m],[lo[0]-m,hi[1]+m],[hi[0]+m,hi[1]+m]]); P=np.r_[p,far]; V=np.r_[r,np.zeros((4,2))]
    g=R(P/1000,V,kernel='linear' if len(p)<5 else 'thin_plate_spline',smoothing=SM[n]/1e4); to=lambda a:f(np.asarray(a,float))+g(np.asarray(a,float)/1000)
    A=np.linalg.lstsq(np.c_[f(p*1.)-f(p[:1]*1.),np.ones(len(p))],p,rcond=None)[0]; o=f(p[:1]*1.)
    def back(e):
        e=np.asarray(e,float); a=np.c_[e-o,np.ones(len(e))]@A
        for _ in range(12): d=e-to(a); a=a+np.c_[d,np.zeros(len(d))]@A
        return a
    _c[n]=(to,back,k,np.hypot(*(to(p)-q).T)); return _c[n]
def sheet(n,box):
    """the sheet on the land, only inside box=(x0,y0,x1,y1)"""
    import cv2,numpy as np; _,back,_,_=bend(n); st=20; xs=np.arange(box[0]-st,box[2]+2*st,st); ys=np.arange(box[3]+st,box[1]-2*st,-st); G=np.array([(x,y) for y in ys for x in xs]); p=back(G).reshape(len(ys),len(xs),2).astype(np.float32)
    im=cv2.imread(D+'ign.png' if n=='ign' else f'{S}ieca/orig/{n}.jpg'); w,h=int(box[2]-box[0])*2,int(box[3]-box[1])*2
    u=(np.arange(w,dtype=np.float32)/2+st)/st; v=(np.arange(h,dtype=np.float32)/2+st)/st; U,V=np.meshgrid(u,v); mx=cv2.remap(p[...,0],U,V,cv2.INTER_LINEAR); my=cv2.remap(p[...,1],U,V,cv2.INTER_LINEAR)
    out=np.full((H*2,W*2,3),255,np.uint8); i,j=int((Y1-box[3])*2),int((box[0]-X0)*2); a=cv2.remap(im,mx,my,cv2.INTER_LINEAR,borderValue=(255,255,255)); i0,j0=max(i,0),max(j,0); b=a[i0-i:i0-i+H*2-i0,j0-j:j0-j+W*2-j0]; out[i0:i0+b.shape[0],j0:j0+b.shape[1]]=b; return out
def _get(f,b,w,h,t):
    u=f'https://www.ign.es/wms/minutas-cartograficas?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS=Minutas&STYLES=&CRS=EPSG:25830&BBOX={",".join(map(str,b))}&WIDTH={w}&HEIGHT={h}&FORMAT=image/png'
    subprocess.run(['curl','-sS','-m',str(t),'-A','map-client/1.0','-o',f,u]); return os.path.exists(f) and open(f,'rb').read(4)==b'\x89PNG'
def fetch():
    from concurrent.futures import ThreadPoolExecutor
    def one(t):
        i,j=t; f=f'{D}t{i}_{j}.png'; b=(X0+i*700,Y1-(j+1)*760,X0+(i+1)*700,Y1-j*760)
        for k in range(8):
            if _get(f,b,1400,1520,50): return 1
            time.sleep(2)
        return 0
    T=[(i,j) for i in range(6) for j in range(5)]; T=[t for t in T if not (os.path.exists(f'{D}t{t[0]}_{t[1]}.png') and open(f'{D}t{t[0]}_{t[1]}.png','rb').read(4)==b'\x89PNG')]
    with ThreadPoolExecutor(8) as p: print(list(zip(T,p.map(one,T))))
def small():
    import cv2,numpy as np; M=np.full((1520,1400,3),255,np.uint8)          # the one square that the service refuses, in pieces
    for i in range(4):
        for j in range(4):
            x,y=X0+700+i*175,Y1-4*760-j*190; f=D+'p.png'
            if any(_get(f,(x,y-190,x+175,y),350,380,12) for k in range(3)): M[j*380:j*380+380,i*350:i*350+350]=cv2.imread(f)
            else: print('no',i,j)
    cv2.imwrite(D+'t1_4.png',M)
def areas():
    """which sheet is shown where"""
    from shapely.geometry import shape,Polygon,box; from shapely.ops import unary_union
    m={k:shape(v) for k,v in json.load(open(S+'muni/muni.json')).items()}; ch=m['Churriana de la Vega']; gb=m['Las Gabias']; P=lambda n,p:Polygon(bend(n)[0](p)).buffer(0)
    p1=P('110658500-color',[(1040,972),(1117,960),(1330,1040),(1450,1125),(1480,1290),(1620,1440),(1760,1600),(1880,1770),(1990,1920),(2075,2045),(2085,2130),(2045,2370),(2010,2450),(1915,2660),(1890,2770),(1745,2970),(1660,3110),(1600,3170),(1350,3050),(1180,2920),(1010,2770),(900,2580),(862,2440),(858,2080),(910,1850),(1010,1660),(1070,1450),(1080,1330),(1095,1200)])
    p2=P('110658600-color',[(1965,800),(1800,930),(1690,1040),(1500,1140),(1170,1335),(1080,1600),(1010,2050),(1050,2450),(700,2500),(800,2800),(1100,3100),(1215,2920),(1330,2925),(1540,2860),(1700,2835),(1990,2850),(2015,2740),(2060,2720),(2170,2775),(2195,2610),(2330,2480),(2350,2450),(2100,2330),(1900,2200),(1800,2050),(1780,1900),(1790,1600),(1850,1300),(1960,1050),(1990,900)]).difference(p1)
    p3=P('110658700-color',[(1000,2950),(1370,2610),(1420,2560),(1685,2392),(2200,2050),(2190,1700),(1000,1500)]).difference(unary_union([p1,p2]))
    k=bend('110615500-color')[0]([(2050,500),(2870,868),(3000,890),(3290,1010),(3460,1060),(3745,1155),(3960,1205),(4300,1265),(4770,1285)]); n2=ch.intersection(Polygon([*k,(443859,4110460),(444062,4110409),(444400,4111700),(442700,4111700)]).buffer(0))
    west=unary_union([p1,p2,p3]).difference(ch); al=m['Alhendín'].buffer(22).difference(Polygon([(444062,4110412),(444140,4110338),(444375,4110119),(444590,4109895),(445400,4110300),(444300,4110900)])).difference(unary_union([ch,gb])); return {'ign':al,'20299902-color':gb.difference(west),'110658700-color':p3.difference(ch),'110658600-color':p2.difference(ch),'110658500-color':p1.difference(ch),'110615500-color':ch.difference(n2),'110616000-color':n2}
def join():
    import cv2,numpy as np; from concurrent.futures import ThreadPoolExecutor
    o=np.full((H*2,W*2,3),255,np.uint8)
    for i in range(6):
        for j in range(5):
            a=cv2.imread(f'{D}t{i}_{j}.png')
            if a is not None: o[j*1520:(j+1)*1520,i*1400:(i+1)*1400]=a
    cv2.imwrite(D+'ign.png',o)
    def grey(a,k=.3):
        g=(a.min(2)*.5+cv2.cvtColor(a,cv2.COLOR_BGR2GRAY)*.5).astype(np.float32); s=cv2.resize(g,None,fx=.1,fy=.1,interpolation=cv2.INTER_AREA)
        bg=cv2.GaussianBlur(cv2.morphologyEx(s,cv2.MORPH_CLOSE,np.ones((13,13))),(0,0),8); v=np.clip((g/cv2.resize(bg,(g.shape[1],g.shape[0]))-k)/(.93-k),0,1)
        b=a.astype(np.int16); red=((b[...,2]-b[...,1]>38)&(b[...,2]>90)).astype(np.uint8); v[cv2.dilate(red,np.ones((7,7)))>0]=1; return v   # red ink was added to the sheets later: left out
    def mask(p):
        z=np.zeros((H*2,W*2),np.uint8)
        for q in getattr(p,'geoms',[p]):
            if q.geom_type=='Polygon': cv2.fillPoly(z,[np.round((np.array(q.exterior.coords)-[X0,Y1])*[2,-2]).astype(np.int32)],1)
        return z>0
    A=areas()
    def one(n):
        b=A[n].bounds; b=(max(b[0]-40,X0),max(b[1]-40,Y1-H),min(b[2]+40,X0+W),min(b[3]+40,Y1)); return grey(sheet(n,b))
    with ThreadPoolExecutor(4) as p: G=dict(zip(A,p.map(one,A)))
    v=grey(o)
    for n,p in A.items(): z=mask(p); v[z]=G[n][z]
    cv2.imwrite(D+'all.png',(v*255).astype(np.uint8)); cv2.imwrite(S+'out/m95.png',cv2.resize((v*255).astype(np.uint8),(W,H),interpolation=cv2.INTER_AREA))   # 1 pixel a metre is 1,270 dots an inch on the sheet
    for n in CTL: print(n,'%.3f m a pixel'%bend(n)[2],'left over at the fixed places, m',bend(n)[3].round(0))
if __name__=='__main__': globals()[sys.argv[1]]()
