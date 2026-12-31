"""Cache of the atlas data around the base in EPSG:25830. usage: geo.py $SIDE2_WORK/geo/geo.pkl"""
import json,glob,os,pickle,sys,shapely,numpy as np
from shapely.geometry import shape,box
from pyproj import Transformer
R=__import__('os').path.abspath(__import__('os').path.join(__import__('os').path.dirname(__file__),'../../..'))+'/'; T=Transformer.from_crs(4326,25830,always_xy=True)
def tr(g): return shapely.transform(g,lambda a:np.column_stack(T.transform(a[:,0],a[:,1])))
B=box(436500,4104200,449500,4114800); out={}
for kind in('buildings','streets','landuse','parks'):
    seen={}
    for f in sorted(glob.glob(R+f'data/vec/{kind}/*_*.json')):
        x,y=[int(v)*1000 for v in os.path.basename(f)[:-5].split('_')[:2]]
        if not box(x,y,x+1000,y+1000).intersects(B): continue
        for q in json.load(open(f))['features']:
            i=q['properties'].get('id') or id(q); g=tr(shape(q['geometry'])); k=(i,round(g.centroid.x),round(g.centroid.y)); seen[k]=(g,q['properties'])
    out[kind]=list(seen.values()); print(kind,len(seen))
for n in('water','admin','base_edge','south_metro','tram_1931','bus_stops','streets_major'):
    fs=json.load(open(R+f'data/vec/{n}.json'))['features']; v=[(tr(shape(q['geometry'])),q['properties']) for q in fs if q.get('geometry')]; out[n]=[a for a in v if a[0].intersects(B)]; print(n,len(out[n]))
pickle.dump(out,open(sys.argv[1],'wb'))
