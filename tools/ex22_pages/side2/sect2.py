"""Section C-D of side 2: from the houses of Churriana over the metro line and the fence to the end of the runway. True heights, no stretching."""
import sys; from common import *; import sect; from sect import Section,num
from scipy.interpolate import RegularGridInterpolator
class Sec(Section):
    """the depth behind the cut is squeezed, so that a flat town stays flat"""
    def T(s,t): return s.d0*(1-math.exp(-max(t,0)/s.d0)) if t>0 else t
    def house(s,g,lv,c,sw=.1,win=True):
        t0=g.centroid.y; k=min(.78,max(0,t0)/s.depth*.9); d=s.depth; s.depth=1e9; r=super().house(Polygon([(a,s.T(t)) for a,t in g.exterior.coords]),lv,mix(c,k),sw,win and k<.7); s.depth=d; return r
def ceil():
    z=np.load(T+'ceil_wide.npz'); return RegularGridInterpolator((z['ys'],z['xs']),z['A'],bounds_error=False,fill_value=np.nan)
def make(C,D,mm,o,depth=300,d0=130,ox=.30,oy=.17,side=1):
    base=[g for g,p in o['base_edge'] if p['k']=='base'][0]; far=LineString([C,D]).buffer(depth+60)
    B=[(q,num(p.get('lv')),p) for g,p in o['buildings'] if g.intersects(far) for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon']
    s=Sec(C,D,mm,depth=depth,ve=1.,ox=ox,oy=oy); s.d0=d0
    if side<0: s.v=(-s.v[0],-s.v[1])
    s.depth=depth; a,n=s.behind(B); c,n2=s.cut(B); return s,a,c,n,n2,base
