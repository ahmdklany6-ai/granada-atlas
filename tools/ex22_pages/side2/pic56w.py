"""1956 photo in greys, only the homes of that time in red, on a wider frame so that all five towns are on it (the mask is the one of pic56.py).
usage: pic56w.py X0 Y1 width height (metres) pixels-a-metre"""
import os,sys,cv2,numpy as np,homes56
T=os.environ['SIDE2_WORK'].rstrip('/')+'/'; q=.75; X0,Y1=440000,4112100; RED=np.array([0x99,0x2B,0x2A],np.float32)
g=cv2.imread(T+'p56/all.png',0); m=np.zeros(g.shape,np.uint8); P=lambda r:np.array([((x-X0)/q,(Y1-y)/q) for x,y in r],np.int32); A,H=homes56.world()
for r in A: cv2.fillPoly(m,[P(r)],255)
for r in H: cv2.fillPoly(m,[P(r)],0)
s=cv2.GaussianBlur(g,(0,0),1.6).astype(np.float32); loc=cv2.GaussianBlur(g.astype(np.float32),(0,0),45)
def bright(d,least,k,area):
    b=cv2.morphologyEx((s>np.maximum(loc+d,least)).astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k))); n,l,sv,_=cv2.connectedComponentsWithStats(b); return np.isin(l,1+np.flatnonzero((sv[1:,4]>area)&(np.maximum(sv[1:,2],sv[1:,3])>46)))
m[bright(20,150,9,420)|bright(14,132,5,260)]=0
n,l,sv,_=cv2.connectedComponentsWithStats(m); m=np.where(np.isin(l,1+np.flatnonzero(sv[1:,4]>150)),255,0).astype(np.uint8); print('built blocks %.2f km2'%((m>0).sum()*q*q/1e6))
x0,y1,w,h,k=map(float,sys.argv[1:6]); W,Hh=round(w*k),round(h*k)
wide=cv2.imread(T+'w56/wide.png',0); M=np.float32([[1/k,0,x0-439200],[0,1/k,4112100-y1]]); G=cv2.warpAffine(wide,M,(W,Hh),flags=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP) if k>=1 else cv2.resize(wide[int(4112100-y1):int(4112100-y1+h),int(x0-439200):int(x0-439200+w)],(W,Hh),interpolation=cv2.INTER_AREA)
M2=np.float32([[1/k/q,0,(x0-X0)/q],[0,1/k/q,(Y1-y1)/q]]); ms=cv2.warpAffine(cv2.GaussianBlur(m,(0,0),1.1),M2,(W,Hh),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
a=ms.astype(np.float32)[...,None]/255; v=cv2.createCLAHE(1.4,(8,8)).apply(G).astype(np.float32)/255; w_=(.36+.64*np.clip((v-.08)/.84,0,1))[...,None]; ink=np.array([0x1E,0x1B,0x1A],np.float32); grey=ink+(255-ink)*w_
red=RED*(.66+.52*v[...,None]); o=np.clip(grey*(1-a)+red*a,0,255); cv2.imwrite(T+'out/h56x.jpg',o[...,::-1].astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,93]); print(o.shape)
