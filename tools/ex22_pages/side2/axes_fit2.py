"""Second step: picture against picture. Both sets of outlines are drawn at 4 m to a pixel and shifted over each other in blocks (phase correlation)."""
import os,pickle,json,numpy as np,cv2; S=os.environ['SIDE2_WORK'].rstrip('/')+'/'
sub=pickle.load(open(S+'axes/subs.pkl','rb')); B=pickle.load(open(S+'geo/city.pkl','rb')); F=json.load(open(S+'axes/fit.json')); A=np.array(F['A']); b=np.array(F['b'])
X0,Y1,m,W,H=440400,4117200,3.0,2960,3100
def draw(R):
    im=np.zeros((H,W),np.uint8)
    for r in R:
        q=np.array(r); im=cv2.polylines(im,[np.round(np.c_[(q[:,0]-X0)/m,(Y1-q[:,1])/m]*8).astype(np.int32)],False,255,1,cv2.LINE_AA,3)
    return cv2.GaussianBlur(im,(0,0),1.2).astype(np.float32)
ours=draw([g.exterior.coords for g,l in B]); P=[np.array(q) for q in sub[2]]
for it in range(6):
    th=draw([q@A.T+b for q in P]); pts=[]; n=[420,320,256,200,160,160][it]; win=cv2.createHanningWindow((n,n),cv2.CV_32F)
    for y in range(0,H-n,n//2):
        for x in range(0,W-n,n//2):
            t,o=th[y:y+n,x:x+n],ours[y:y+n,x:x+n]
            if (t>60).sum()<n*n*.05 or (o>60).sum()<n*n*.05: continue
            (dx,dy),r=cv2.phaseCorrelate(t,o,win)
            if r>.10 and abs(dx)<n/4 and abs(dy)<n/4: pts.append((x+n/2,y+n/2,dx,dy,r))
    p=np.array(pts); src=np.c_[X0+p[:,0]*m,Y1-p[:,1]*m]; dst=src+np.c_[p[:,2]*m,-p[:,3]*m]; w=np.ones(len(p))
    for _ in range(8):
        X=np.c_[src,np.ones(len(src))]; sol,*_=np.linalg.lstsq(X*w[:,None],dst*w[:,None],rcond=None); e=np.hypot(*(X@sol-dst).T); w=1/(1+(e/6)**2)
    M=sol[:2].T; c=sol[2]; A=M@A; b=M@b+c; print(it,'blocks',len(p),'left over: median %.1f m'%np.median(e),'shift now %.1f m'%np.median(np.hypot(p[:,2],p[:,3])*m),flush=True)
print('matrix',A.tolist(),'shift',b.tolist(),'metres to a point %.3f %.3f'%(np.hypot(*A[:,0]),np.hypot(*A[:,1])),'turned %.3f'%np.degrees(np.arctan2(A[1,0],A[0,0]))); json.dump(dict(A=A.tolist(),b=b.tolist()),open(S+'axes/fit.json','w'))
from scipy.spatial import cKDTree; from shapely.geometry import Polygon
c=np.array([Polygon(q).centroid.coords[0] for q in P if len(q)>3 and Polygon(q).area>.05]); T=cKDTree(np.array([g.centroid.coords[0] for g,l in B])); d,_=T.query(c@A.T+b); print('building centres: median %.2f m, within 3 m %.2f'%(np.median(d),(d<3).mean()))
for n,(p,q) in {'long':((48.47,329.1),(367.77,50.88)),'sabika':((201.2,83.25),(403.09,132.83)),'mauror':((211.69,56.86),(392.62,159.22)),'alixares':((238.17,26.14),(366.15,189.95)),'sepulcro':((279.3,6.66),(324.99,209.45))}.items(): print(n,[(np.array(v)@A.T+b).round().tolist() for v in (p,q)])
