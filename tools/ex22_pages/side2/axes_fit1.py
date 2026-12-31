"""Where the axes map lies: match its building shapes with OpenStreetMap buildings (scale, shift)."""
import pickle,json,glob,os,sys,numpy as np; from scipy.spatial import cKDTree; from shapely.geometry import shape,Polygon; from pyproj import Transformer
TR=Transformer.from_crs(4326,25830,always_xy=True); S=os.environ['SIDE2_WORK'].rstrip('/')+'/'
sub=pickle.load(open(S+'axes/subs.pkl','rb')); P=sub[2]; c=np.array([Polygon(q).centroid.coords[0] if len(q)>3 and Polygon(q).area>0 else np.mean(q,0) for q in P]); a=np.array([abs(Polygon(q).area) if len(q)>3 else 0 for q in P])
fn=S+'geo/city.pkl'
if not os.path.exists(fn):
    B={}
    for f in glob.glob(os.path.dirname(os.path.abspath(__file__))+'/../../../data/vec/buildings/*_*.json'):
        x,y=[int(v) for v in os.path.basename(f)[:-5].split('_')[:2]]
        if 440<=x<=449 and 4107<=y<=4118:
            for q in json.load(open(f))['features']:
                g=shape(q['geometry']); 
                for h in getattr(g,'geoms',[g]):
                    xs,ys=TR.transform(*np.array(h.exterior.coords).T); B[(round(xs[0],1),round(ys[0],1),len(xs))]=(Polygon(list(zip(xs,ys))),q['properties'].get('lv'))
    pickle.dump(list(B.values()),open(fn,'wb'))
B=pickle.load(open(fn,'rb')); bc=np.array([g.centroid.coords[0] for g,l in B]); ba=np.array([g.area for g,l in B]); print('ours',len(B),'theirs',len(c))
big=a>np.quantile(a,.35); T=cKDTree(bc[ba>30]); bb=bc[ba>30]; C=c[big]; best=None
for rot in (-.36,0,.36):
    for k0 in (20.45,20.55,20.65):
        t=np.radians(rot); R_=np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]]); M=(k0*R_@np.array([[1,0],[0,-1]])); m0=np.array([302.2,107.3]); b0=np.array([446785.,4114800.])
        # the shift that puts most shapes on a building
        for dx in range(-120,121,40):
            for dy in range(-120,121,40):
                A_=M.copy(); b=b0+(dx,dy)-A_@m0
                for it in range(14):
                    q=C@A_.T+b; d,i=T.query(q); r=max(10,70-it*5); ok=d<r; X=np.c_[C[ok],np.ones(ok.sum())]; sol,*_=np.linalg.lstsq(X,bb[i[ok]],rcond=None); A_=sol[:2].T; b=sol[2]
                q=C@A_.T+b; d,i=T.query(q); sc=(d<4).mean()
                if best is None or sc>best[0]: best=(sc,A_.copy(),b.copy(),np.median(d),rot,k0,dx,dy); print(round(sc,3),round(np.median(d),2),rot,k0,dx,dy,flush=True)
            if best[0]>.8: break
        if best[0]>.8: break
    if best[0]>.8: break
sc,A_,b,md,*_=best; print('matrix',A_.tolist(),'shift',b.tolist(),'within 4 m',sc,'median',md); print('metres to a point',np.hypot(*A_[:,0]),np.hypot(*A_[:,1]),'turned',np.degrees(np.arctan2(A_[1,0],A_[0,0])))
json.dump(dict(A=A_.tolist(),b=b.tolist()),open(S+'axes/fit.json','w'))
for n,(p,q) in {'long':((48.47,329.1),(367.77,50.88)),'sabika':((201.2,83.25),(403.09,132.83)),'mauror':((211.69,56.86),(392.62,159.22)),'alixares':((238.17,26.14),(366.15,189.95)),'sepulcro':((279.3,6.66),(324.99,209.45))}.items(): print(n,[(np.array(v)@A_.T+b).round().tolist() for v in (p,q)])

