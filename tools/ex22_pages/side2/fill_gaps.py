"""Houses on the gaps of the town inside the ring the owner drew on the fence map (geo/owner_ring.json).
A house (11 x 10 m, like the 2040 projection) is set only where the ground is free: town land (OpenStreetMap land use), 4 m from every
building, off streets, parks and courts, and bare earth on the PNOA photo (no garden, pool or paving). They are possible homes, not plans:
the key on the sheet says so. Overlapping and very thin shapes of the 2040 projection are laid out again the same way. Writes geo/possible_homes.json.
    python3 py/fill_gaps.py <photo 1 m/px, upper left 440100 4112000>"""
import sys,json,math; sys.path.insert(0,__file__.rsplit('/',1)[0])
import numpy as np
from fence10 import *
from base2 import data
from shapely import STRtree,prepare,affinity
from scipy.ndimage import uniform_filter
from PIL import Image
o=data(); ring=Polygon(json.load(open(T+'geo/owner_ring.json'))).buffer(0)&box(*FR_); base=base_of(o)
old=[Polygon(v['r']).buffer(0) for v in json.load(open(T+'geo/planned_homes.json')) if len(v['r'])>3]; t=STRtree(old)
bad={i for i,q in enumerate(old) if q.intersects(ring) and any(int(j)!=i and q.intersection(old[int(j)]).area>.03*q.area for j in t.query(q))}
def thin(q):
    c=list(q.minimum_rotated_rectangle.exterior.coords); d=sorted((math.dist(c[0],c[1]),math.dist(c[1],c[2]))); return d[0]<7.5 or d[0]<10.5 and d[1]>1.9*d[0]
bad|={i for i,q in enumerate(old) if q.within(ring) and thin(q)}
keep=[q for i,q in enumerate(old) if i not in bad]
W=dict(motorway=12,trunk=12,primary=11,secondary=10,tertiary=9,residential=7,living_street=7,unclassified=7,service=5)
near=ring.buffer(60); road=unary_union([q.buffer(W.get(p.get('hw'),2.5)/2+2.5) for k in ('streets','streets_major') for q,p in o[k] if q.intersects(near)])
nb=[q for q,p in o['buildings'] if q.intersects(near)]
zone=unary_union([q.buffer(0) for q,p in o['landuse'] if p.get('lu') in ('residential','greenfield','construction','brownfield') and q.intersects(ring)])&ring
taken=unary_union([q.buffer(4) for q in nb]+[q.buffer(5) for q in keep if q.intersects(near)]+[road,base.buffer(6)]+[q.buffer(3) for q,p in o['parks'] if q.intersects(near)])
free=zone.difference(taken); free=free.buffer(-4.5).buffer(4.5)
x0,y0,x1,y1=[int(v) for v in ring.bounds]; a=np.asarray(Image.open(sys.argv[1]).crop((x0-440100,4112000-y1,x1-440100,4112000-y0))).astype(int); r,g,b=a[...,0],a[...,1],a[...,2]
bare=uniform_filter(((r>=g)&(r-b>21)&(r>115)).astype(float),11)
ht=STRtree(nb); new=[]; left=free
for turn in range(3):
    for part in sorted(getattr(free,'geoms',[free]),key=lambda q:-q.area):
        if part.area<120: continue
        q=nb[int(ht.nearest(part))]; c=list(q.minimum_rotated_rectangle.exterior.coords); e=max(zip(c,c[1:]),key=lambda e:math.dist(*e)); an=math.degrees(math.atan2(e[1][1]-e[0][1],e[1][0]-e[0][0]))
        ro=affinity.rotate(part,-an,origin=(0,0)); best=[]
        for w,d in ((11,10),(10,11)):
            for ox in range(0,w+6,3):
                for oy in range(0,d+6,3):
                    bx=ro.bounds; L=[]
                    prepare(ro)
                    for i in range(int((bx[2]-bx[0])/(w+6))+2):
                        for j in range(int((bx[3]-bx[1])/(d+6))+2):
                            h=box(bx[0]+ox-w+i*(w+6),bx[1]+oy-d+j*(d+6),bx[0]+ox+i*(w+6),bx[1]+oy+j*(d+6))
                            if not ro.contains(h): continue
                            h=affinity.rotate(h,an,origin=(0,0)); m=h.centroid; px,py=int(m.x-x0),int(y1-m.y)
                            if 0<=px<bare.shape[1] and 0<=py<bare.shape[0] and bare[py,px]>.55: L.append(h)
                    if len(L)>len(best): best=L
        new+=best
    left=free=free.difference(unary_union([q.buffer(5) for q in new]))
print('projection kept',len(keep),'laid out again',len(bad),'new',len(new),'free m2',round(free.area))
json.dump([dict(r=[list(p[:2]) for p in q.exterior.coords]) for q in keep+new],open(T+'geo/possible_homes.json','w'))
