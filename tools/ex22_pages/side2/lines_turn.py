# usage: lines_turn.py thesis.pdf      at which angle do the red buildings of figure 192 fall on the real buildings of the map?
import os,pymupdf,sys,json,re,pickle,numpy as np,cv2
T=os.environ['SIDE2_WORK'].rstrip('/')+'/'; q=4.0                                       # metres to a pixel
d=pymupdf.open(sys.argv[1]); pg=d[149]; r=pymupdf.Rect(524,70.5,737,492.5); z=8; px=pg.get_pixmap(matrix=pymupdf.Matrix(z,z),clip=r); a=np.frombuffer(px.samples,np.uint8).reshape(px.h,px.w,px.n)[...,:3].astype(int)
red=((a[...,0]>90)&(a[...,1]<70)&(a[...,2]<70)).astype(np.uint8); print('figure',red.shape,'red share %.4f'%red.mean()); cv2.imwrite(T+'turn/f192.png',a[...,::-1].astype(np.uint8))
# buildings of the map
P=json.load(open(T+'axes/paths.json')); F=json.load(open(T+'axes/fit.json')); A=np.array(F['A']); b=np.array(F['b'])
def subs(p):
    dd=re.search(r' d="([^"]*)"',p).group(1); tr=re.search(r'transform="matrix\(([^)]*)\)',p); m=[float(v) for v in re.split(r'[ ,]+',tr.group(1))] if tr else [1,0,0,1,0,0]; out=[]; cur=[]
    for t in re.findall(r'([MLCZHV])([^MLCZHV]*)',dd):
        v=[float(x) for x in t[1].split()]
        if t[0]=='M':
            if len(cur)>2: out.append(cur)
            cur=[v[:2]]
        elif t[0] in'L': cur+= [v[i:i+2] for i in range(0,len(v),2)]
        elif t[0]=='C': cur+= [v[i+4:i+6] for i in range(0,len(v),6)]
    if len(cur)>2: out.append(cur)
    M=np.array(m).reshape(3,2); return [np.array(c)@M[:2]+M[2] for c in out]
B=[s@A.T+b for s in subs(P[2])]; R=[s@A.T+b for s in subs(P[8])]; pickle.dump((B,R),open(T+'turn/build.pkl','wb')); print('buildings',len(B),'red',len(R), 'extent',np.vstack(B).min(0),np.vstack(B).max(0))
X0,Y1=444000,4117000; N=1400; G=np.zeros((N,N),np.uint8)
for s in B+R: cv2.fillPoly(G,[np.array([((x-X0)/q,(Y1-y)/q) for x,y in s],np.int32)],1)
g=G.astype(np.float32); g-=g[:,:].mean(); Fg=np.fft.rfft2(g,(2048,2048)); res=[]
bar=(1122-943)/1500*850.394*z/1000                                                             # pixels of the figure to a metre, from its scale bar
for sc in (.97,.985,1,1.015,1.03):
    for th in np.arange(-40,11,2.0) if sc!=1 else np.arange(-40,11,1.0):
        k=1/(bar*sc*q); h,w=red.shape; S=900; M=cv2.getRotationMatrix2D((w/2,h/2),0,1); c,s=np.cos(np.radians(th)),np.sin(np.radians(th)); M=np.float32([[k*c,-k*s,S/2-k*(c*w/2-s*h/2)],[k*s,k*c,S/2-k*(s*w/2+c*h/2)]])
        m=cv2.warpAffine(red.astype(np.float32),M,(S,S),flags=cv2.INTER_AREA); C=np.fft.irfft2(Fg*np.conj(np.fft.rfft2(m,(2048,2048))),(2048,2048)); i=np.unravel_index(C.argmax(),C.shape); res.append((C.max()/m.sum(),sc,th,i,M))
res.sort(key=lambda v:-v[0]); print('best:'); [print('score %.3f scale %.3f turned %.1f deg (minus = anticlockwise) shift %s'%r[:4]) for r in res[:6]]
z0=max(r for r in res if r[2]==0); print('not turned at all: %.3f'%z0[0]); bt={}
for r in res: bt[r[2]]=max(bt.get(r[2],0),r[0])
print({k:round(float(v),3) for k,v in sorted(bt.items())})
# the crossing and the five directions in the real world
v,sc,th,(iy,ix),M=res[0]; iy=iy-2048 if iy>1400 else iy; ix=ix-2048 if ix>1400 else ix; pickle.dump(dict(M=M,ix=ix,iy=iy,q=q,X0=X0,Y1=Y1,z=z,r=tuple(r_ for r_ in (524,70.5)),th=th,sc=sc),open(T+'turn/fit192.pkl','wb'))
w_=lambda u,v_:(X0+(M[0,0]*u+M[0,1]*v_+M[0,2]+ix)*q, Y1-(M[1,0]*u+M[1,1]*v_+M[1,2]+iy)*q); u=(1096-925)/374.5*red.shape[1]; vv=(462-125)/743*red.shape[0]; print('cathedral block of the figure stands at',w_(u,vv))
ov=np.zeros((N,N,3),np.uint8)+255; ov[G>0]=(205,205,205); S=900; m=cv2.warpAffine(red.astype(np.float32),M,(S,S),flags=cv2.INTER_AREA); ys,xs=np.nonzero(m>.4); ys+=iy; xs+=ix; ok=(ys>=0)&(ys<N)&(xs>=0)&(xs<N); ov[ys[ok],xs[ok]]=(42,43,153); cv2.imwrite(T+'turn/own_check.png',ov[:1100,250:1350])
