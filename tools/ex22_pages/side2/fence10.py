"""The map of section 10: the fence today, under the photo of 1956, the same width and the same scale. White ground, buildings of today red, the fields the regional plan of 1999 protects in a light colour,
the fence black, and the thirteen streets and paths that end at it (OpenStreetMap)."""
from parts import *
def fence(o,x0,y0,w,h,X0=440060,Y1=4111115,m=6120/146.67):
    fr=Frame(X0,Y1,m,x0,y0,w,h); base=base_of(o); B=fr.box; s=white_(x0,y0,w,h)
    fl=unary_union([shape(v).buffer(0) for v in json.load(open(T+'prot/prot.json')).values()]).intersection(B).difference(base).simplify(4); s+=f'<path d="{fr.area(unary_union([p for p in getattr(fl,"geoms",[fl]) if p.geom_type=="Polygon" and p.area>3e3]))}" fill="{FIELD}" fill-rule="evenodd"/>'
    pub=lambda q,p:not(p.get('hw') in('service','track','path') and q.intersects(base.buffer(-15)))
    wd={'track':.06,'path':.05,'service':.05,'residential':.1,'unclassified':.1,'living_street':.1,'pedestrian':.1,'tertiary':.24,'secondary':.3,'primary':.34,'trunk':.45,'motorway':.6}
    s+=g(streets(fr,o,wd,keep=pub),lambda k:'#CFCAC2' if wd[k]<.08 else '#C6C0B7',wd)
    bl=[q for q,p in o['buildings'] if q.area>25 and q.intersects(B)]; out=[q for q in bl if not q.centroid.within(base)]; ins=[q for q in bl if q.centroid.within(base)]
    s+=f'<path d="{"".join(fr.area(q.simplify(1).intersection(B)) for q in out)}" fill="{RED}" fill-rule="evenodd"/><path d="{fr.area(base)}" fill="#fff"/><path d="{fr.line(LineString([RA,RB]))}" stroke="#D9D5CE" stroke-width="{f(40/m)}" fill="none"/><path d="{"".join(fr.area(q.simplify(.8)) for q in ins)}" fill="{MIDG}"/>'
    ed=base.exterior; T_=sorted(ed.project(v[0]) for v in o['base_edge'] if v[1]['k']=='deadend'); gap=1.75*m                       # thirteen ends: beads on the fence; two that stand closer than a bead are moved apart by less than 1 mm
    for _ in range(60):
        for i in range(len(T_)-1):
            d=gap-(T_[i+1]-T_[i])
            if d>0: T_[i]-=d/2; T_[i+1]+=d/2
    print('ends',len(T_),'closest',round(min(b-a for a,b in zip(T_,T_[1:]))/m,2),'mm')
    s+=f'<path d="{fr.area(base)}" fill="none" stroke="{BLK}" stroke-width=".6" stroke-linejoin="round"/>'+''.join(bead(*fr.p(*ed.interpolate(t).coords[0])) for t in T_)
    return clip('fn',x0,y0,w,h,s)+words(fr),fr
def bead(x,y): return f'<circle cx="{f(x)}" cy="{f(y)}" r=".72" fill="#fff" stroke="{BLK}" stroke-width=".42"/>'
def words(fr):
    s=''
    for e,n,t,z,c,hc,a in((442520,4110190,'AIR BASE',7.6,BLK,None,'middle'),(442130,4110930,'CHURRIANA',5.6,BLK,'#fff','middle'),(444560,4110420,'ARMILLA',5.6,BLK,'#fff','middle'),(440760,4109930,'LAS GABIAS',5.6,BLK,'#fff','middle'),(442560,4107960,'ALHENDÍN',5.6,BLK,'#fff','middle'),(445280,4108560,'OGÍJARES',5.6,BLK,'#fff','middle')): s+=label(*fr.p(e,n),t,z,c,hc,1.1,a=a)
    x,y=fr.p(442330,4109930); return s+bead(x-2.2,y-.68)+''.join(label(x,y+i*2.5,t,5.4,BLK,a='start',sp=.06) for i,t in enumerate(('13 STREETS','AND PATHS STOP','AT THE FENCE')))
def white_(x,y,w,h): return f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" fill="#fff"/>'
