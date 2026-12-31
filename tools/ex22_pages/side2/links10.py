"""Section 08: the ten busiest links of the Granada area (transport plan, table 2, all of them to the city) and the borders of the five towns (IGN)."""
from parts import *
# trips a day, February 2020; town centres in EPSG:25830; where the name goes: dx, dy in mm from the town's end of the line, anchor; where the line meets the ring round the city (degrees, 0 = east, up positive); how far it bows, mm
LINKS=[('ARMILLA',63317,(444700,4110950),(2.5,.3,'start'),241,0),('MARACENA',44668,(443680,4118080),(-2.4,.2,'end'),139,0),('LA ZUBIA',30158,(448058,4108433),(2.2,2.4,'start'),292,0),('ALBOLOTE',28461,(441728,4120678),(-2.2,.4,'end'),121,1.2),('HUÉTOR VEGA',27121,(449258,4111477),(2.2,1.6,'start'),311,0),
 ('LAS GABIAS',27048,(440550,4110000),(-2.2,1,'end'),199,2.6),('CHURRIANA',23233,(442750,4111420),(-2.4,-17,'middle'),218,0),('OGÍJARES',21867,(445900,4108100),(3.2,11.4,'middle'),270,-4),('ATARFE',18279,(439061,4119898),(-2.2,.4,'end'),160,-2.6),('PULIANAS',18236,(445909,4119641),(2.2,.4,'start'),99,0)]
CITY=(446750,4114550); RING=7.6
def links10(o,x0,y0,w,h,X0=430500,Y1=4122050):
    fr=Frame(X0,Y1,150,x0,y0,w,h); m={k:shape(v) for k,v in json.load(open(T+'muni/muni.json')).items()}; b=base_of(o); tint=mix(RED,.9)
    tw=''.join(f'<path d="{fr.area(m[k].intersection(fr.box.buffer(300)))}"/>' for k in TOWNS); s=f'<g fill="{tint}" stroke="{BLK}" stroke-width=".3" stroke-linejoin="round">{tw}</g><path d="{fr.area(b)}" fill="#fff" stroke="{BLK}" stroke-width=".45" stroke-linejoin="round"/>'
    c=fr.p(*CITY); L='';N=''
    for n,v,p,(dx,dy,an),deg,bow in LINKS:
        a=fr.p(*p); t=math.radians(deg); e=(c[0]+RING*math.cos(t),c[1]-RING*math.sin(t)); wd=v/27000; l=math.dist(a,e); u=((e[0]-a[0])/l,(e[1]-a[1])/l); q=((a[0]+e[0])/2+u[1]*bow*2,(a[1]+e[1])/2-u[0]*bow*2)
        e=(e[0]-math.cos(t)*1.5,e[1]+math.sin(t)*1.5); L+=f'<path d="M{f(a[0])} {f(a[1])}Q{f(q[0])} {f(q[1])} {f(e[0])} {f(e[1])}" stroke-width="{f(wd)}" fill="none" stroke="{RED}"/><circle cx="{f(a[0])}" cy="{f(a[1])}" r="{f(max(.95,wd*.62))}" fill="{RED}"/>'
        inn=n in('ARMILLA','LAS GABIAS'); hc,hw=(tint,.7) if inn else ('#fff',1)
        N+=label(a[0]+dx,a[1]+dy,n,6.4,BLK,hc,hw,a=an)+label(a[0]+dx,a[1]+dy+3.2,f'{v:,}',7.6,RED,hc,hw,sp=.02,a=an)
    s+=L+f'<circle cx="{f(c[0])}" cy="{f(c[1])}" r="{RING}" fill="{RED}"/>'+N+label(c[0],c[1]+.8,'GRANADA',6.6,'#fff')
    q=fr.p(440900,4105300); s+=label(q[0],q[1],'ALHENDÍN',6.4,BLK); q=b.centroid; s+=label(fr.x(q.x)-.7,fr.y(q.y)+.4,'AIR BASE',5.8,BLK)
    return clip('l10',x0,y0,w,h,s)
