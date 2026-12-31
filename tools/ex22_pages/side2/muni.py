"""Municipal borders (IGN, unidades administrativas, WFS answers given as arguments) -> muni.json in EPSG:25830; read only, run with -I"""
import sys,json,re
import xml.etree.ElementTree as E
from shapely.geometry import Polygon,mapping
from shapely.ops import unary_union
G='{http://www.opengis.net/gml/3.2}'; o={}
for fn in sys.argv[2:]:
    for u in E.parse(fn).getroot().iter('{http://inspire.ec.europa.eu/schemas/au/4.0}AdministrativeUnit'):
        n=[t.text for t in u.iter() if t.tag.endswith('}text')]; P=[]
        for q in u.iter(G+'PolygonPatch'):
            R=[[float(v) for v in l.text.split()] for l in q.iter(G+'posList')]; R=[list(zip(r[::2],r[1::2])) for r in R]; P.append(Polygon(R[0],R[1:]).buffer(0))
        if not P:
            for q in u.iter(G+'Polygon'): R=[[float(v) for v in l.text.split()] for l in q.iter(G+'posList')]; R=[list(zip(r[::2],r[1::2])) for r in R]; P.append(Polygon(R[0],R[1:]).buffer(0))
        g=unary_union(P)
        if g.is_empty or g.area>4e8: continue
        o[n[0]]=g; print(n[0],[round(v) for v in g.bounds],round(g.area/1e6,1),g.geom_type)
json.dump({k:mapping(g.simplify(3)) for k,g in o.items()},open(sys.argv[1],'w'))
