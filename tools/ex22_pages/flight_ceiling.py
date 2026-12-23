"""Allowed height above the ground on a 20 m grid west of the runway (RD 118/2019, Ministry of Defence KMZ; same method as
tools/build_ex21_easements.py: an approximation, not the legal value). Used by bone_blocks.py with HALF=1.
usage: python3 tools/ex22_pages/flight_ceiling.py <folder with the KMZ> <out.npz> [x0,y0,x1,y1]"""
import os,sys,glob,numpy as np,json,xml.etree.ElementTree as ET
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); import build_ex21_easements as b
from scipy.interpolate import LinearNDInterpolator
m=json.load(open(b.ROOT+'/data/manifest.json'))['terrain']['dem']
D=np.frombuffer(open(b.ROOT+'/data/'+m['file'],'rb').read(),dtype='<i2').reshape(m['height'],m['width']).astype(float)
from scipy.ndimage import map_coordinates
X0,Y0,X1,Y1=[float(v) for v in (sys.argv[3].split(',') if len(sys.argv)>3 else (441300,4108200,444300,4111000))]; xs=np.arange(X0,X1,20.); ys=np.arange(Y0,Y1,20.); GX,GY=np.meshgrid(xs,ys); low=np.full(GX.shape,np.inf)
for p in sorted(glob.glob(sys.argv[1]+'/*.kmz')):
    r=ET.fromstring(b.kml_of(p)); K=r.tag.split('}')[0]+'}'; pts=[]
    for ls in r.iter(K+'LineString'):
        for c in ls.iter(K+'coordinates'):
            for t in (c.text or '').split():
                a=[float(v) for v in t.split(',')]
                if 600<=a[2]<=2600: pts.append((*b.T.transform(a[0],a[1]),a[2]))
    P=np.array(pts); z=LinearNDInterpolator(P[:,:2],P[:,2])(GX,GY); low=np.where(np.isnan(z),low,np.minimum(low,z)); print(p.split('/')[-1],len(P))
G=map_coordinates(D,[(m['oy']-GY)/m['py']-.5,(GX-m['ox'])/m['px']-.5],order=1,mode='nearest'); A=np.where(np.isinf(low),99,low-G)
np.savez(sys.argv[2],xs=xs,ys=ys,A=A)
if len(sys.argv)<4:
    for y in range(4110750,4108400,-200): print(y,' '.join('%3d'%A[int((y-4108200)/20),int((x-441300)/20)] for x in range(441500,443560,100)))
