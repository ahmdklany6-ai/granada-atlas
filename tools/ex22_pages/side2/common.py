"""Shared by the drawings of side 2: data, colours of side 1, a map frame in millimetres."""
import json,pickle,math,os,numpy as np
from shapely.geometry import box,Polygon,LineString,Point,MultiPolygon,shape
from shapely.ops import unary_union,linemerge
R=os.path.abspath(os.path.join(os.path.dirname(__file__),'../../..'))+'/'; T=os.environ['SIDE2_WORK'].rstrip('/')+'/'; O=T+'out/'
RED,INK,WHITE,GREY,PALE,MIDG='#992B2A','#1E1B1A','#FFFFFF','#A8A29A','#ECEAE6','#B5B0AA'
f=lambda v:('%.2f'%v).rstrip('0').rstrip('.')
def mix(c,k,to=(255,255,255)): a=[int(c[i:i+2],16) for i in(1,3,5)]; return '#%02x%02x%02x'%tuple(round(u+(v-u)*k) for u,v in zip(a,to))
def data(): return pickle.load(open(T+'geo/geo.pkl','rb'))
POL=json.load(open(R+'data/ex21/policy.json')); TOWNS=['Las Gabias','Churriana de la Vega','Alhendín','Armilla','Ogíjares']
def poly(v): return unary_union([Polygon(p[0],p[1:]).buffer(0) for p in v])
MUNI={k:poly(v) for k,v in POL['muni'].items()}; PIECE={k:poly(v) for k,v in POL['base_pieces'].items()}
class Frame:
    """X0,Y1 = the upper left corner in EPSG:25830, m = metres to a millimetre, ox,oy = where it stands on the sheet, w,h in mm"""
    def __init__(s,X0,Y1,m,ox,oy,w,h): s.X0,s.Y1,s.m,s.ox,s.oy,s.w,s.h=X0,Y1,m,ox,oy,w,h; s.box=box(X0,Y1-h*m,X0+w*m,Y1)
    def x(s,v): return s.ox+(v-s.X0)/s.m
    def y(s,v): return s.oy+(s.Y1-v)/s.m
    def p(s,x,y): return s.x(x),s.y(y)
    def ring(s,r): return 'M'+'L'.join(f(s.x(q[0]))+' '+f(s.y(q[1])) for q in list(r)[:-1])+'Z'
    def area(s,g):
        d=''
        for q in getattr(g,'geoms',[g]):
            if q.geom_type=='Polygon' and not q.is_empty: d+=s.ring(q.exterior.coords)+''.join(s.ring(i.coords) for i in q.interiors)
        return d
    def line(s,g):
        o=''
        for q in getattr(g,'geoms',[g]):
            if q.geom_type in('LineString','LinearRing') and not q.is_empty: o+='M'+'L'.join(f(s.x(c[0]))+' '+f(s.y(c[1])) for c in q.coords)
            elif q.geom_type=='Polygon': o+=s.ring(q.exterior.coords)+''.join(s.ring(i.coords) for i in q.interiors)
        return o
def streets(fr,o,wd,tol=2,keep=None):
    """{road class: width in mm} -> {class: path data}"""
    r={k:'' for k in wd}
    for g,p in o['streets']:
        k=p.get('hw')
        if k in r and g.intersects(fr.box) and (keep is None or keep(g,p)): r[k]+=fr.line(g.intersection(fr.box).simplify(tol))
    return r
def label(x,y,t,size,fill=INK,halo=None,hw=.9,sp=.09,a='middle',w=700,extra=''):
    """bold spaced capitals, as on side 1; size in pt"""
    h=f' stroke="{halo}" stroke-width="{hw}" paint-order="stroke" stroke-linejoin="round"' if halo else ''
    return f'<text x="{f(x)}" y="{f(y)}" font-size="{f(size*.35278)}" font-weight="{w}" letter-spacing="{f(size*.35278*sp)}" fill="{fill}" text-anchor="{a}"{h} {extra}>{t}</text>'
