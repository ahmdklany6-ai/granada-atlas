import os
"""Pictures of side 2 in the language of side 1: cut-outs with a white edge, printed dots, one red."""
import sys,json,pickle,numpy as np,cv2
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
R=__import__('os').path.abspath(__import__('os').path.join(__import__('os').path.dirname(__file__),'../../..'))+'/'; T=os.environ['SIDE2_WORK'].rstrip('/')+'/'; O=T+'out/'; OLD=T+'old_maps/'
RED=np.array([0x99,0x2B,0x2A],float); INK=np.array([0x1E,0x1B,0x1A],float); W=np.array([255.,255,255])
def screen(h,w,p):                                                                    # a 45 degree dot screen, 0..1
    y,x=np.mgrid[0:h,0:w]; u,v=(x+y)/2**.5,(x-y)/2**.5; return .5+.25*(np.cos(2*np.pi*u/p)+np.cos(2*np.pi*v/p))
def tone(g,k=2.6,p=9.,mix_=.62):                                                       # grey 0..1 -> printed grey
    s=screen(*g.shape,p); d=np.clip((g-s)*k+.5,0,1); return np.clip(g*(1-mix_)+d*mix_,0,1)
def ink(g): return INK+(W-INK)*g[...,None]
def sv(a,f,al=None):
    a=np.clip(a,0,255).astype(np.uint8)
    if al is not None: a=np.dstack([a,np.clip(al*255,0,255).astype(np.uint8)])
    Image.fromarray(a).save(O+f,optimize=True); print(f,a.shape)
def plane():
    im=cv2.imread(T+'img/b-001.jpg'); im=cv2.resize(im,(1920,1080),interpolation=cv2.INTER_LANCZOS4); g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY); H,Wd=g.shape
    P=lambda *pts:np.array(pts,np.int32)
    wing=[P((28,272),(60,262),(140,258),(430,228),(505,205),(905,85),(1145,12),(1200,0),(1480,0),(1560,15),(1612,55),(1612,85),(1585,108),(1330,155),(1150,200),(870,272),(700,292),(620,300),(540,322),(430,318),(110,305),(50,290)),
      P((178,152),(205,155),(206,200),(188,310),(168,430),(150,470),(132,560),(118,640),(104,600),(108,470),(118,420),(135,330),(150,250),(168,170)),
      P((165,335),(195,302),(290,310),(420,345),(560,378),(620,400),(655,372),(745,402),(760,440),(880,488),(890,545),(1010,520),(1160,502),(1340,487),(1440,510),(1420,560),(1200,612),(1010,655),(760,642),(650,632),(530,606),(440,590),(300,560),(200,540),(165,470)),
      P((95,305),(108,305),(118,440),(104,440)),P((735,180),(765,180),(775,552),(750,552)),P((895,250),(920,250),(936,530),(910,530)),P((1130,40),(1150,40),(1171,497),(1147,497)),P((1310,120),(1331,120),(1346,488),(1321,488)),
      P((505,235),(525,235),(541,412),(520,412)),P((597,290),(615,290),(620,412),(605,412)),P((668,295),(685,295),(692,452),(675,452)),
      P((368,580),(402,585),(398,700),(370,700)),P((435,580),(470,585),(522,700),(495,722)),P((556,622),(602,630),(442,747),(418,728)),P((598,632),(638,635),(584,712),(560,700)),P((400,752),(490,762),(490,778),(400,770))]
    m=np.zeros((H,Wd),np.uint8); cv2.fillPoly(m,wing,255); cv2.circle(m,(378,757),66,255,-1); cv2.ellipse(m,(549,768),(69,72),0,0,360,255,-1)
    sky=np.zeros_like(m); cv2.fillPoly(sky,[P((90,230),(1620,0),(1620,160),(1345,330),(1322,400),(760,400),(640,380),(520,365),(420,340),(200,300))],255)
    dark=((g<118)&(sky>0)).astype(np.uint8)*255; m=cv2.bitwise_or(m,cv2.dilate(dark,np.ones((2,2),np.uint8)))
    ppl=[P((765,462),(800,452),(845,460),(850,490),(836,500),(838,535),(885,570),(896,640),(894,745),(888,790),(888,860),(893,900),(928,985),(930,1005),(900,1020),(858,1012),(878,990),(863,890),(835,830),(805,872),(772,888),(757,940),(746,1010),(738,1028),(690,1012),(660,997),(700,985),(718,960),(723,880),(726,820),(743,770),(750,700),(756,640),(763,570),(785,540),(780,500),(765,490)),
      P((1008,450),(1040,437),(1077,455),(1080,490),(1072,510),(1112,535),(1137,590),(1152,680),(1146,755),(1128,790),(1112,800),(1107,860),(1122,930),(1143,980),(1138,997),(1068,1000),(1093,970),(1083,900),(1070,850),(1057,900),(1047,960),(1044,1007),(1020,1020),(993,997),(1013,965),(1028,900),(1033,830),(1024,770),(1000,792),(986,770),(993,740),(1003,640),(1008,570),(1023,530),(1013,490)),
      P((1212,475),(1240,445),(1290,439),(1321,480),(1318,497),(1302,500),(1342,535),(1380,565),(1383,590),(1367,605),(1372,680),(1384,770),(1352,800),(1357,935),(1327,947),(1338,1012),(1310,1022),(1266,1032),(1273,945),(1238,935),(1238,800),(1225,828),(1188,842),(1178,760),(1170,700),(1198,673),(1210,660),(1213,600),(1218,540),(1250,510),(1245,500),(1213,492)),
      P((1412,450),(1450,435),(1520,440),(1532,470),(1520,505),(1540,560),(1565,1000),(1552,1042),(1480,1048),(1403,1033),(1393,900),(1393,790),(1373,740),(1353,640),(1373,590),(1418,530),(1423,500),(1413,480)),
      P((1523,395),(1570,386),(1617,405),(1614,425),(1607,440),(1602,470),(1652,505),(1682,570),(1702,680),(1702,745),(1682,790),(1642,800),(1627,850),(1617,900),(1622,1010),(1660,1025),(1657,1052),(1590,1057),(1575,1072),(1528,1067),(1558,1010),(1563,920),(1558,850),(1533,780),(1513,700),(1498,650),(1508,560),(1528,520),(1533,490),(1533,440),(1523,420))]
    q=np.zeros_like(m); cv2.fillPoly(q,ppl,255); sure=cv2.erode(q,np.ones((15,15),np.uint8)); may=cv2.dilate(q,np.ones((9,9),np.uint8))
    gc=np.full((H,Wd),cv2.GC_BGD,np.uint8); gc[may>0]=cv2.GC_PR_BGD; gc[q>0]=cv2.GC_PR_FGD; gc[sure>0]=cv2.GC_FGD; cv2.grabCut(im,gc,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK)
    pm=((gc==1)|(gc==3)).astype(np.uint8)*255; pm=cv2.bitwise_or(pm,cv2.erode(q,np.ones((7,7),np.uint8))); pm=cv2.morphologyEx(pm,cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); cv2.line(pm,(1672,775),(1758,1052),255,7)
    def tidy(a,small,hole):                                                               # no crumbs, no pinholes
        n,l,st,_=cv2.connectedComponentsWithStats((a>127).astype(np.uint8));
        for i in range(1,n):
            if st[i,4]<small: a[l==i]=0
        n,l,st,_=cv2.connectedComponentsWithStats((a<=127).astype(np.uint8),connectivity=4)
        for i in range(1,n):
            if st[i,4]<hole: a[l==i]=255
        return a
    m=tidy(m,5000,1100); pm=tidy(pm,5000,500)
    xs=np.arange(Wd); c_=np.interp(xs,[0,1090,1180,1300,1430,1540,1640,1919],[0,0,9,14,17,27,60,60]); m[np.arange(H)[:,None]<c_[None,:]]=0                  # the photo ends above the wing: a soft edge instead of a straight one
    k=1.5; sz=(int(Wd*k),int(H*k)); G=cv2.resize(g,sz,interpolation=cv2.INTER_CUBIC).astype(float)/255; G=np.clip((G-.06)/.80,0,1)**.92
    up=lambda a:cv2.GaussianBlur(cv2.resize(a,sz,interpolation=cv2.INTER_CUBIC),(0,0),1.6).astype(float)/255
    A=np.clip((up(m)-.35)*3.4,0,1); B=np.clip((up(pm)-.35)*3.4,0,1); d=lambda a,r:cv2.dilate((a>.5).astype(np.uint8)*255,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)))
    edgeP=cv2.GaussianBlur(d(B,17),(0,0),1.5)/255.; edgeA=cv2.GaussianBlur(d(A,11),(0,0),1.5)/255.; t=ink(tone(G,p=9))
    out=np.full(t.shape,255.); al=np.maximum(edgeA,edgeP)                              # white edge, then the plane, white edge, then the people
    out=out*(1-A[...,None])+t*A[...,None]; out=out*(1-edgeP[...,None])+255*edgeP[...,None]; out=out*(1-B[...,None])+t*B[...,None]; al=np.maximum(al,np.maximum(A,B)); sv(out,'plane.png',al)
def lopez():
    im=np.asarray(Image.open(T+'thesis/09b_our_towns_zoom.jpg').convert('RGB'),float); k=2392/1500; x0,y0,x1,y1=[int(v*k) for v in (150,118,1130,935)]; im=im[y0:y1,x0:x1]
    im=cv2.resize(im,None,fx=1.35,fy=1.35,interpolation=cv2.INTER_CUBIC); im=np.clip(im,0,255); r,g,b=im[...,0],im[...,1],im[...,2]; L=im.min(2)
    bg=cv2.GaussianBlur(cv2.dilate(L.astype(np.uint8),np.ones((41,41),np.uint8)).astype(float),(0,0),30); lum=(r*.3+g*.59+b*.11); n=np.clip(lum/np.maximum(bg,120),0,1)
    red=np.clip((r-(g+b)/2-26)/38,0,1); red=cv2.GaussianBlur(red,(0,0),1.1); green=np.clip((g-(r+b)/2-10)/25,0,1)
    d=np.clip((.93-n)/.62,0,1)**1.05; d=d*(1-.45*green); a=ink(1-d); rr=W+(RED-W)*np.clip(red*1.25,0,1)[...,None]; out=np.minimum(a,255)*(1-red[...,None])+rr*red[...,None]; sv(out,'lopez.png')
def m31(x0,y0,x1,y1):
    im=np.asarray(Image.open(OLD+'map_1931_MTN50.jpg').convert('RGB'),float); X=lambda x:int((x-440100)/2); Y=lambda y:int((4112000-y)/2); im=im[Y(y1):Y(y0),X(x0):X(x1)]; print('1931',im.shape)
    r,g,b=im[...,0],im[...,1],im[...,2]; hsv=cv2.cvtColor(im.astype(np.uint8),cv2.COLOR_RGB2HSV).astype(float); h,s,v=hsv[...,0],hsv[...,1],hsv[...,2]
    red=np.clip((r-(g+b)/2-48)/45,0,1)*(np.minimum(h,180-h)<14); green=((h>38)&(h<88)&(s>45)).astype(float); solid=cv2.morphologyEx(green.astype(np.uint8),cv2.MORPH_OPEN,np.ones((9,9),np.uint8)); solid=cv2.morphologyEx(solid,cv2.MORPH_CLOSE,np.ones((13,13),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(solid); big=lab==(1+np.argmax(st[1:,4])); print('airfield of 1931',st[1:,4].max()*4/1e6,'km2')
    big=cv2.morphologyEx(big.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((25,25),np.uint8)).astype(float); lum=r*.3+g*.59+b*.11; d=np.clip((196-lum)/130,0,1); d=np.where((green>0)&(big<.5),d*.42,d); d=np.where(red>.2,0,d)
    np.save(O+'air31.npy',big); a=ink(1-d); a=a*(1-red[...,None])+(W+(RED-W)*.62)*red[...,None]
    f=cv2.GaussianBlur(big,(0,0),1.0)[...,None]; dark=np.clip((112-lum)/60,0,1)[...,None]*(1-red[...,None]); t=RED*(1-dark)+W*dark*1.; a=a*(1-f)+t*f; sv(a,'m31.png')
def f56(x0,y0,x1,y1):
    im=np.asarray(Image.open(OLD+'photo_1956.jpg').convert('L'),float); X=lambda x:int((x-440100)/1.6); Y=lambda y:int((4112000-y)/1.6); g=im[Y(y1):Y(y0),X(x0):X(x1)]/255; print('1956',g.shape)
    g=cv2.createCLAHE(1.6,(6,6)).apply((g*255).astype(np.uint8))/255.; g=np.clip((g-.10)/.80,0,1); k=1.25; sz=(int(g.shape[1]*k),int(g.shape[0]*k)); g=cv2.resize(g,sz,interpolation=cv2.INTER_CUBIC); t=ink(.06+.94*np.clip(g,0,1))
    bp=np.asarray(Image.open(R+'data/ex21/built_period.png').convert('RGBA')); X2=lambda x:int((x-440100)/2); Y2=lambda y:int((4112000-y)/2); bp=bp[Y2(y1):Y2(y0),X2(x0):X2(x1)]; al=bp[...,3]>128; is_=lambda c:(np.abs(bp[...,:3].astype(int)-c).sum(2)<14)&al
    old=is_([47,70,84]); mid=is_([79,110,128]); new=al&~old&~mid
    e=json.load(open(R+'data/ex21/town_edges.json'))['edges']['ams1956']; from shapely.geometry import shape; core=np.zeros(al.shape,np.uint8)
    for tn,geo in e.items():
        for rings in geo or []: cv2.fillPoly(core,[np.array([((x-x0)/2,(y1-y)/2) for x,y in rings[0]],np.int32)],1)
    # the two old quarters of Ogijares, traced on the photo (the atlas has no outline of 1956 for this town)
    for c in ([(320,860),(400,820),(590,820),(700,840),(800,780),(860,800),(720,900),(640,990),(520,1090),(600,1190),(560,1190),(480,1120),(400,1020),(330,930)],[(930,300),(1160,180),(1300,250),(1290,370),(1150,440),(1100,440),(960,560),(940,480),(960,420),(900,330)]): cv2.fillPoly(core,[np.array([((445300+u*.8392-x0)/2,(y1-4109050+v*.8392)/2) for u,v in c],np.int32)],1)
    new=new|(mid&(core==0)); inb=np.zeros(al.shape,np.uint8); base=[q for q,p in pickle.load(open(T+'geo/geo.pkl','rb'))['base_edge'] if p['k']=='base'][0]; cv2.fillPoly(inb,[np.array([((x-x0)/2,(y1-y)/2) for x,y in base.buffer(-8).exterior.coords],np.int32)],1); new=new&(inb==0)
    m=cv2.resize(new.astype(np.uint8)*255,sz,interpolation=cv2.INTER_CUBIC); m=np.clip((cv2.GaussianBlur(m,(0,0),1.0)/255.-.32)*3.2,0,1)[...,None]; red=RED*(.90+.10*t.mean(2,keepdims=True)/255); a=t*(1-m)+red*m
    print('built after the photo, in the frame: %.2f km2 of roofs'%(new.sum()*4/1e6)); a=np.clip(a,0,255).astype(np.uint8); Image.fromarray(a).save(O+'f56.jpg',quality=93,subsampling=0); print('f56',a.shape)
if __name__=='__main__':
    w=sys.argv[1]
    if w=='plane': plane()
    if w=='lopez': lopez()
    if w=='m31': m31(*[float(v) for v in sys.argv[2:6]])
    if w=='f56': f56(*[float(v) for v in sys.argv[2:6]])
