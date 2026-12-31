"""The roads of the ten busiest links: the fastest way by car on the OpenStreetMap streets of the atlas, from each town to the centre of Granada -> routes.json. usage: routes10.py out.json"""
import sys,json,glob,os,math,shapely,numpy as np
from shapely.geometry import shape,box,LineString
from shapely.ops import linemerge
from pyproj import Transformer
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra,connected_components
from scipy.spatial import cKDTree
R='/home/user/granada-atlas/'; t=Transformer.from_crs(4326,25830,always_xy=True)
KMH=dict(motorway=105,motorway_link=55,trunk=80,trunk_link=45,primary=50,primary_link=35,secondary=42,secondary_link=30,tertiary=33,tertiary_link=25,unclassified=25,residential=18,living_street=10)
TO=(446750,4114550); FROM={'ARMILLA':(444700,4110950),'MARACENA':(443680,4118080),'LA ZUBIA':(448058,4108433),'ALBOLOTE':(441728,4120678),'HUÉTOR VEGA':(449258,4111477),'LAS GABIAS':(440550,4110000),'CHURRIANA':(442750,4111420),'OGÍJARES':(445900,4108100),'ATARFE':(439061,4119898),'PULIANAS':(445909,4119641)}
seen={}; id_={}; P=[]; E={}; hw={}; ex={}
def nd(c):
    k=(round(c[0],1),round(c[1],1))
    if k not in id_: id_[k]=len(P); P.append(c)
    return id_[k]
for fn in sorted(glob.glob(R+'data/vec/streets/*_*.json')):
    x,y=[int(v)*1000 for v in os.path.basename(fn)[:-5].split('_')[:2]]
    if not(437000<=x<=452000 and 4105000<=y<=4123000): continue
    for q in json.load(open(fn))['features']:
        p=q['properties']; k=p.get('hw'); hw[k]=hw.get(k,0)+1
        if len(ex)<3 and k in('primary','motorway','trunk'): ex[k]=p
        if k not in KMH: continue
        g=shape(q['geometry'])
        for l in getattr(g,'geoms',[g]):
            c=np.column_stack(t.transform(*np.array(l.coords)[:,:2].T)); n=[nd(v) for v in c]
            for a,b,ca,cb in zip(n,n[1:],c,c[1:]):
                if a!=b:
                    w=math.hypot(*(ca-cb))/(KMH[k]/3.6); ow=p.get('ow') or p.get('oneway')
                    for i,j,ok in((a,b,ow not in(-1,'-1')),(b,a,ow not in(1,'1','yes',True))):
                        if ok: E[(i,j)]=(min(w,E.get((i,j),(9e9,))[0]),k,p.get('ref') or p.get('nm') or p.get('name'))
print(hw); print(ex); P=np.array(P); ij=np.array(list(E)); M=coo_matrix(([v[0] for v in E.values()],(ij[:,0],ij[:,1])),shape=(len(P),)*2).tocsr()
nc,lab=connected_components(M,directed=True,connection='strong'); big=np.bincount(lab).argmax(); ok=np.flatnonzero(lab==big); print('nodes',len(P),'in the main network',len(ok)); tree=cKDTree(P[ok]); near=lambda c:ok[tree.query(c)[1]]
z=near(TO); S=[near(c) for c in FROM.values()]; D,pr=dijkstra(M,indices=S,return_predecessors=True); out={}
for (n,c),s,d,p in zip(FROM.items(),S,D,pr):
    r=[z]
    while r[-1]!=s: r.append(p[r[-1]])
    r=r[::-1]; L={}; prev=None; nm=[]
    for a,b in zip(r,r[1:]):
        e=E[(a,b)]; l=math.hypot(*(P[a]-P[b])); L[e[1]]=L.get(e[1],0)+l
        if e[2] and e[2]!=prev: nm.append(str(e[2])); prev=e[2]
    out[n]=[[round(float(v),1) for v in P[i]] for i in r]; print(n,'%.1f km %.0f min'%(sum(L.values())/1000,d[z]/60),{k:round(v) for k,v in L.items()},' > '.join(nm)[:420])
json.dump(out,open(sys.argv[1],'w'))
