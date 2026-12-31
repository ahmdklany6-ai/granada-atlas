"""1956 photo in greys, only the homes of that time in red. usage: pic56.py x0 y0 x1 y1"""
import os,sys,cv2,numpy as np,homes56
T=os.environ['SIDE2_WORK'].rstrip('/')+'/'; q=.75; X0,Y1=440000,4112100; RED=np.array([0x99,0x2B,0x2A],np.float32)
g=cv2.imread(T+'p56/all.png',0); m=np.zeros(g.shape,np.uint8); P=lambda r:np.array([((x-X0)/q,(Y1-y)/q) for x,y in r],np.int32); A,H=homes56.world()
for r in A: cv2.fillPoly(m,[P(r)],255)
for r in H: cv2.fillPoly(m,[P(r)],0)
s=cv2.GaussianBlur(g,(0,0),1.6).astype(np.float32); loc=cv2.GaussianBlur(g.astype(np.float32),(0,0),45)
def bright(d,least,k,area):                                                    # streets and yards: brighter than their surroundings, k pixels wide, not single roofs
    b=cv2.morphologyEx((s>np.maximum(loc+d,least)).astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k))); n,l,sv,_=cv2.connectedComponentsWithStats(b); return np.isin(l,1+np.flatnonzero((sv[1:,4]>area)&(np.maximum(sv[1:,2],sv[1:,3])>46)))
m[bright(20,150,9,420)|bright(14,132,5,260)]=0
n,l,sv,_=cv2.connectedComponentsWithStats(m); m=np.where(np.isin(l,1+np.flatnonzero(sv[1:,4]>150)),255,0).astype(np.uint8); print('built blocks %.2f km2'%((m>0).sum()*q*q/1e6))
a=cv2.GaussianBlur(m,(0,0),1.1).astype(np.float32)[...,None]/255
v=cv2.createCLAHE(1.4,(8,8)).apply(g).astype(np.float32)/255; w=(.36+.64*np.clip((v-.08)/.84,0,1))[...,None]; ink=np.array([0x1E,0x1B,0x1A],np.float32); grey=ink+(255-ink)*w
red=RED*(.66+.52*v[...,None]); o=np.clip(grey*(1-a)+red*a,0,255)
x0,y0,x1,y1=map(float,sys.argv[1:5]); o=o[int((Y1-y1)/q):int((Y1-y0)/q),int((x0-X0)/q):int((x1-X0)/q)]; cv2.imwrite(T+'out/h56.jpg',o[...,::-1].astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,93]); print(o.shape)
z=cv2.resize(o,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA); cv2.imwrite(T+'p56/look.jpg',z[...,::-1].astype(np.uint8))
