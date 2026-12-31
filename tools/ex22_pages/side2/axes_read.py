"""The axes map the user sent: read its shapes and find where it lies in EPSG:25830 (compare its buildings with OpenStreetMap)."""
import sys,json,glob,os,pickle,numpy as np,warnings; warnings.filterwarnings('ignore'); import fitz
from shapely.geometry import shape,Polygon,box; from scipy.spatial import cKDTree
p=fitz.open(sys.argv[1])[0]; D=p.get_drawings(); subs={}
for n,d in enumerate(D):
    print(n,d['type'],d.get('color'),d.get('fill'),round(d.get('width') or 0,3),len(d['items']),[round(v,1) for v in d['rect']])
    if len(d['items'])>300:
        P=[]; cur=[]; last=None
        for it in d['items']:
            if it[0]=='l': a,b=it[1],it[2]
            elif it[0]=='c': a,b=it[1],it[4]
            elif it[0]=='re': r=it[1]; P.append([(r.x0,r.y0),(r.x1,r.y0),(r.x1,r.y1),(r.x0,r.y1)]); last=None; continue
            else: continue
            if last is None or abs(a.x-last.x)>1e-3 or abs(a.y-last.y)>1e-3:
                if len(cur)>2: P.append(cur)
                cur=[(a.x,a.y)]
            cur.append((b.x,b.y)); last=b
        if len(cur)>2: P.append(cur)
        subs[n]=P; print('   ',len(P),'shapes')
pickle.dump(subs,open(os.environ['SIDE2_WORK']+'/axes/subs.pkl','wb'))
