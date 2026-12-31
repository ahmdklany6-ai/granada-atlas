"""The land of the base before the airfield, one grey picture of 2 pixels a metre (EPSG:25830) put together from old sheets:
first survey 1:25,000 of the Instituto Geografico (Alhendin 1895, Gabia la Chica 1896, Armilla and Ogijares 1895 to 1897; CC BY 4.0 IGN) and
land register plans of Gabia la Grande (1910) and Churriana (1920; Archivo Historico Provincial de Granada), from the IECA map library.
The squares of the IGN map service are placed already; the other sheets are bent on to places that have not moved:
corners of the town borders (muni.json) and roads and crossings that can still be seen on the ground in the aerial photo of 1956.
use: map95.py fetch | small | join   (SIDE2_WORK = work folder; sheets in ieca/orig/<number>-color.jpg)"""
import sys,os,json,subprocess,time; S=os.environ['SIDE2_WORK'].rstrip('/')+'/'; D=S+'s95/'; X0,Y1,W,H=440800,4111500,4200,3800
# picture x, picture y, east, north
CTL={
 'ign':[(5170,4310,443348,4109308),(4730,5460,443124,4108745),(6100,2754,443840,4110143),(6470,2314,444062,4110409),(6652,2404,444140,4110335),(7080,2886,444375,4110116),(7556,3256,444571,4109887),(5736,6244,443638,4108369),(6492,3742,444045,4109629),(6432,4502,443992,4109249),(6350,5168,443946,4108916),(6180,6270,443862,4108365),(2470,5910,441939,4108557),(1736,6100,441569,4108422),(1320,6200,441437,4108382),(1190,6590,441344,4108177),(1000,6970,441296,4108022),(5712.7,3850.2,443615,4109570),(5796.7,3775.9,443657.4,4109612.4),(5882.3,3693,443699.9,4109654.9)],
 '20299902-color':[(4015,1915,442358,4110604),(4108,1888,442563,4110675),(4013,1940,442366,4110560),(4126,1926,442597,4110611),(4238,2114,442867,4110079),(4325,2243,443097,4109758),(4420,2420,443348,4109308),(4345,2650,443124,4108745),(4190,2703,442820,4108685),(4120,2820,442650,4108418),(4015,2740,442315,4108595),(3777,2790,441690,4108432),(4191.2,2457.3,442770,4109262),(4212.7,2431.4,442825.2,4109319.9),(4236,2410.1,442888,4109367.8),(4264,2390.8,442950.6,4109413.9),(4281.6,2365.9,442997.3,4109478),(4260.1,2142.1,442925,4110036),(4349.1,2306.4,443158,4109602),(4259.3,2238,442943,4109780),(4102.5,2259.3,442533,4109769),(4296.7,2185.8,443036,4109915)],
 '110615500-color':[(2419.8,2045.1,442553,4110682),(2528.6,2125.3,442600,4110612),(2826.6,1568.4,442806,4110801),(2955.6,1752.3,442845,4110673),(3134.1,1603.1,442956,4110696),(3005.1,1392,442950,4110862),(2327,1339.5,442636,4111050),(2350.2,1535.3,442592,4110945),(2367.5,1753.7,442548,4110831),(2741.4,1394.1,442799,4110925),(2666.5,1167.8,442814,4111055),(3731.7,1151.4,443344,4110788),(3422.1,1055.9,443203,4110929),(3031.1,942.9,443060,4111054),(3394.7,2122.6,442956,4110395),(3563.3,2396.8,442965,4110208),(3698.9,2610.9,443000,4110062),(3828.4,2809.5,443036,4109915),(3645.6,2748,442925,4110036),(4178.8,1972.3,443396,4110250),(4418.7,3276.4,443158,4109602),(4681.5,2869.1,443391,4109753),(4755.4,2642.4,443492,4109824),(4874.9,2356.4,443624,4109932),(4953.8,2174.4,443683,4109976),(3978.8,1205.3,443464,4110675),(4114.7,1235.1,443520,4110638),(4346.4,1264.8,443632,4110563),(4563.9,1275.9,443745,4110490),(2145,2310.1,442358,4110604),(4965.1,3580.1,443348,4109308),(5165,1314.6,444062,4110409),(4770,1285.4,443859,4110460),(4063.5,2993.4,443090,4109774),(2912.5,2365.4,442700,4110401),(3266.2,2613.2,442806,4110192),(3110.2,2493.9,442757,4110291)],
 '110616000-color':[(4663,4894,443859,4110460),(4487.4,4865.2,443745,4110490),(4300,4823,443632,4110563),(4077.2,4796.3,443520,4110638),(3948,4762.2,443464,4110675),(3741,4662,443344,4110788),(3433.9,4529.7,443203,4110929),(3002,4291,442980,4111123),(4131.5,4444.8,443556,4110833),(4524,4183,443862,4110897),(3868.5,4469.2,443468,4110851),(4482.2,4143.1,443818,4110915),(4424,3921.2,443838,4111060)],
 '110658500-color':[(900,2443,441392,4110343),(1400,2305,441809,4110437),(2070,2124,442368,4110557),(2070,2062,442358,4110604),(1120,1320,441600,4111265),(1117,972,441566,4111556),(1649,3090,442018,4109730),(1435.4,2356.2,441816.4,4110361.9),(1501.2,2397.4,441873.5,4110321.5),(1568.8,2437.9,441926.3,4110275.6),(1635.5,2489.7,441983.3,4110235.8),(1697,2543.8,442038.4,4110192.6),(1753,2598.8,442087.7,4110142.9),(1811.8,2644.4,442137.6,4110094.3),(1592,2221.8,441958,4110508)],
 '110658600-color':[(1765,1937,441392,4110343),(1400,2020,441088,4110276),(1975,830,441600,4111265),(2340,2480,441855,4109835),(1985,2848,441559,4109532),(1700,2832,441364,4109591)],
 '110658700-color':[(2185,2060,441585,4111285),(1685,2385,441095,4110985),(1885,2060,441240,4111255)],
}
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
