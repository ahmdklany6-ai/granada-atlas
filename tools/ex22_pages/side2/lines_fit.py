# true directions of the five lines: fitted to the red buildings of figure 192 after turning it to north; compared with the end points printed in the thesis
import os,sys,json,pickle,math,numpy as np,cv2,pymupdf
from pyproj import Transformer
from shapely.geometry import LineString,Point,Polygon
T=os.environ['SIDE2_WORK'].rstrip('/')+'/'; t=Transformer.from_crs(4258,25830,always_xy=True); D=lambda d,m,s:d+m/60+s/3600
E={'ALBAICÍN':((3,35,10.23),(37,11,49.37),(3,36,44.58),(37,9,5.72)),'SABIKA':((3,36,46.5),(37,10,29.49),(3,34,51.45),(37,10,42.83)),'MAUROR':((3,36,54.08),(37,10,37.93),(3,35,5.02),(37,10,27.05)),'ALIXARES':((3,37,26.44),(37,10,56.57),(3,34,21.21),(37,9,43.71)),'SANTO SEPULCRO':((3,37,27.07),(37,12,25.91),(3,34,52.11),(37,9,23.83))}
E={k:(t.transform(-D(*v[0]),D(*v[1])),t.transform(-D(*v[2]),D(*v[3]))) for k,v in E.items()}
f=pickle.load(open(T+'turn/fit192.pkl','rb')); M=f['M']; im=cv2.imread(T+'turn/f192.png').astype(int); red=(im[...,2]>90)&(im[...,1]<70)&(im[...,0]<70); ys,xs=np.nonzero(red); sel=np.random.default_rng(1).choice(len(ys),60000,replace=False); u,v=xs[sel],ys[sel]
W=np.c_[f['X0']+(M[0,0]*u+M[0,1]*v+M[0,2]+f['ix'])*f['q'],f['Y1']-(M[1,0]*u+M[1,1]*v+M[1,2]+f['iy'])*f['q']]; np.save(T+'turn/redpts.npy',W)
C0=np.array([446803.,4114558.]); g0={'ALBAICÍN':23.1,'SABIKA':79.5,'MAUROR':95.,'ALIXARES':117.,'SANTO SEPULCRO':141.6}
# all five through one point: least absolute distances, point and directions together
from scipy.optimize import minimize
K=list(g0); R=W-C0; rr=np.hypot(*R.T); far=(rr>230); Wf=W[far]
def dist(p):
    c=C0+p[:2]; d=Wf-c; return np.min([np.abs(d[:,0]*math.cos(math.radians(a))-d[:,1]*math.sin(math.radians(a))) for a in p[2:]],0)
best=minimize(lambda p:np.minimum(dist(p),60).mean(),[0,0,*g0.values()],method='Nelder-Mead',options=dict(maxiter=6000,xatol=.01,fatol=.001)); p=best.x; C=C0+p[:2]; print('crossing %.0f %.0f'%tuple(C),'mean distance of the red to the lines %.1f m'%best.fun)
base=Polygon(json.load(open(T+'src/base_ring.json'))) if False else None
import pickle as pk
from parts import base_of,data
o=data(); base=base_of(o); tip=min(base.exterior.coords,key=lambda q:q[1]); print('south tip of the base',[round(q) for q in tip])
out={'crossing':[float(q) for q in C],'dir':{}}
for k,a in zip(K,p[2:]):
    A,B=E[k]; ea=math.degrees(math.atan2(A[0]-B[0],A[1]-B[1]))%180; n=np.array([math.sin(math.radians(a)),math.cos(math.radians(a))]); pr=[float(np.dot(np.array(q)-C,n)) for q in (A,B)]; off=[float(np.dot(np.array(q)-C,[n[1],-n[0]])) for q in (A,B)]
    print('%-15s direction %.2f (reader: %.1f, printed end points: %.2f) ends at %.0f and %.0f m from the crossing, printed ends are %.0f and %.0f m beside the line'%(k,a,g0[k],ea,pr[0],pr[1],off[0],off[1])); out['dir'][k]=dict(a=float(a),ends=pr,printed=[list(A),list(B)])
json.dump(out,open(T+'turn/lines.json','w'),ensure_ascii=False,indent=1)
for nm,a in (('line of the figure',out['dir']['ALBAICÍN']['a']),('crossing to the printed end',math.degrees(math.atan2(C[0]-E['ALBAICÍN'][1][0],C[1]-E['ALBAICÍN'][1][1]))),('printed end to end',None)):
    if a is None: A,B=map(np.array,E['ALBAICÍN']); n=(B-A)/np.linalg.norm(B-A); L=LineString([B,B+n*6000])
    else: n=-np.array([math.sin(math.radians(a)),math.cos(math.radians(a))]); L=LineString([C+n*2500,C+n*9000])
    print('%-28s nearest to the base: %.0f m, enters: %s, from the south tip %.0f m'%(nm,L.distance(base),L.intersects(base),L.distance(Point(tip))))
