"""The map of section 10: the fence today, under the photo of 1956, the same width and the same scale. The team's own plan from the presentation, black and white with its textures (base_plan.py: RES=2.12 LIGHTER=1 ROADS_BLACK=1
RIVER_TONE=white ROADS_K=.5 NOSCALE=1, frame 440060 4107818 446180 4111115, its picture as out/bw10.png), drawn again at this scale; fields as lines along the parcel, orchards as rows of dots, as in clean_map.py;
the homes of today red, as the homes of 1956 above (OpenStreetMap: buildings tagged as homes, and untagged ones on residential land); the thirteen streets and paths that end at the fence (OpenStreetMap) as black beads on it, explained under the map (the owner had the words inside the base taken out). On the owner's word the map also shows possible homes on the empty plots north-west of the base, in a lighter red with their own key (not built): the houses of the 2040 projection (west_plan.py BASELINE=1, geo/planned_homes.json) and houses on the other gaps inside the ring the owner drew (fill_gaps.py, geo/possible_homes.json). No protected fields on it: the owner's word, 1 Jan 2027."""
from parts import *
from shapely import contains_xy
FR_=(440060,4107818,446180,4111115)
def axis(q):
    c=list(q.minimum_rotated_rectangle.exterior.coords); u=max(((c[i+1][0]-c[i][0],c[i+1][1]-c[i][1]) for i in(0,1)),key=lambda v:math.hypot(*v)); n=math.hypot(*u); return u[0]/n,u[1]/n
def lines(q,gap):
    ux,uy=axis(q); c=q.centroid; R_=math.hypot(q.bounds[2]-q.bounds[0],q.bounds[3]-q.bounds[1])/2+2; inn=q.buffer(-3)
    for s_ in np.arange(-R_,R_,gap):
        z_=LineString([(c.x-uy*s_-ux*R_,c.y+ux*s_-uy*R_),(c.x-uy*s_+ux*R_,c.y+ux*s_+uy*R_)]).intersection(inn)
        for z in getattr(z_,'geoms',[z_]):
            if z.geom_type=='LineString' and z.length>8: yield z
def dots(fr,q,gap):
    ux,uy=axis(q); c=q.centroid; R_=math.hypot(q.bounds[2]-q.bounds[0],q.bounds[3]-q.bounds[1])/2+2; a,b=np.meshgrid(np.arange(-R_,R_,gap),np.arange(-R_,R_,gap)); x,y=c.x+ux*a-uy*b,c.y+uy*a+ux*b; m=contains_xy(q.buffer(-4),x,y)
    return ''.join(f'M{f(fr.x(u))} {f(fr.y(v))}h0' for u,v in zip(x[m],y[m]))
def fence(o,x0,y0,w,h,m=6120/146.67):
    from PIL import Image
    fr=Frame(FR_[0],FR_[3],m,x0,y0,w,h); base=base_of(o); B=fr.box; s=f'<image href="file://{O}bw10.png" x="{f(x0)}" y="{f(y0)}" width="{f((FR_[2]-FR_[0])/m)}" height="{f((FR_[3]-FR_[1])/m)}" preserveAspectRatio="none"/>'
    im=np.asarray(Image.open(O+'bw10.png').convert('L').resize((306,165),Image.BOX),float); t_=lambda c:np.clip((im[min(max(int((FR_[3]-c.y)/20),0),164),min(max(int((c.x-FR_[0])/20),0),305)]-225)/28,0,1)
    pol=lambda ks:[q for g_,p in o['landuse'] if p.get('lu') in ks and g_.intersects(B) for q in getattr(g_.buffer(0).intersection(B),'geoms',[g_.buffer(0).intersection(B)]) if q.geom_type=='Polygon' and q.area>400 and not q.centroid.within(base)]
    fp,tp=pol(('farmland','meadow','allotments','greenhouse_horticulture','plant_nursery')),pol(('orchard',)); edge=lambda gs:f'<path d="{"".join(fr.area(q.simplify(1)) for q in gs)}" fill="none" stroke="{BLK}" stroke-width=".05" stroke-opacity=".5"/>'
    s+=f'<path d="{"".join(fr.line(z) for q in fp for z in lines(q,13+10*t_(q.centroid)))}" stroke="{BLK}" stroke-width=".05" stroke-opacity=".5" fill="none"/>'+edge(fp)+f'<path d="{"".join(dots(fr,q,17) for q in tp)}" stroke="{BLK}" stroke-width=".16" stroke-opacity=".6" stroke-linecap="round" fill="none"/>'+edge(tp); print('fields',len(fp),'orchards',len(tp))
    s+=f'<path d="{"".join(fr.area(q.simplify(.8)) for q in homes(o,B,base))}" fill="{RED}" fill-rule="evenodd"/>'
    pl=[Polygon(v['r']).buffer(0) for v in json.load(open(T+'geo/possible_homes.json')) if len(v['r'])>3]; print('possible homes',len(pl)); s+=f'<path d="{"".join(fr.area(q) for q in pl)}" fill="{PLANNED}" stroke="{RED}" stroke-width=".07" stroke-linejoin="round"/>'
    r_=fr.line(LineString([RA,RB])); s+=f'<path d="{r_}" stroke="#fff" stroke-width="1.15" fill="none"/><path d="{r_}" stroke="#2E2B29" stroke-width=".8" fill="none"/><path d="{r_}" stroke="#fff" stroke-width=".09" stroke-dasharray=".8 .55" fill="none"/>'
    ed=base.exterior; T_=sorted(ed.project(v[0]) for v in o['base_edge'] if v[1]['k']=='deadend'); gap=1.95*m                       # thirteen ends: beads on the fence; those that stand closer than a bead are moved apart by about 1 mm at most
    T0=list(T_)
    for _ in range(80):
        for i in range(len(T_)-1):
            d=gap-(T_[i+1]-T_[i])
            if d>0: T_[i]-=d/2; T_[i+1]+=d/2
    print('ends',len(T_),'closest',round(min(b-a for a,b in zip(T_,T_[1:]))/m,2),'mm, moved at most',round(max(abs(a-b) for a,b in zip(T_,T0))/m,2),'mm')
    s+=f'<path d="{fr.area(base)}" fill="none" stroke="#fff" stroke-width="1.1" stroke-linejoin="round"/><path d="{fr.area(base)}" fill="none" stroke="{BLK}" stroke-width=".62" stroke-linejoin="round"/>'+''.join(bead(*fr.p(*ed.interpolate(t).coords[0])) for t in T_)
    return clip('fn',x0,y0,w,h,s)+words(fr),fr
PLANNED=mix(RED,.5)
HOME=('house','residential','apartments','semidetached_house','detached','terrace','bungalow','cabin')
def homes(o,B,base):
    from shapely import STRtree
    lu=[(g_.buffer(0),p.get('lu')) for g_,p in o['landuse'] if g_.intersects(B)]; t=STRtree([v[0] for v in lu]); r=[]; n=[0,0]
    for q,p in o['buildings']:
        if q.area<=25 or not q.intersects(B) or q.centroid.within(base): continue
        k=p.get('b')
        if k in HOME: r.append(q); n[0]+=1
        elif k=='yes' and {lu[int(i)][1] for i in t.query(q.centroid,predicate='within')}&{'residential'}: r.append(q); n[1]+=1
    print('homes tagged',n[0],'untagged on residential land',n[1]); return [q.intersection(B) for q in r]
def bead(x,y): return f'<circle cx="{f(x)}" cy="{f(y)}" r=".78" fill="#fff" stroke="{BLK}" stroke-width=".5"/>'
def bead_path(x,y): return '<path d="M'+'L'.join(f'{x+.78*math.cos(t*math.pi/20):.3f} {y+.78*math.sin(t*math.pi/20):.3f}' for t in range(40))+f'Z" fill="#FFFFFF" stroke="{BLK}" stroke-width=".5"/>'        # for the key: the InDesign export takes paths, not circles
def words(fr):
    s=''
    for e,n,t,z in((442130,4110930,'CHURRIANA',5.6),(444560,4110420,'ARMILLA',5.6),(440760,4109930,'LAS GABIAS',5.6),(442560,4107960,'ALHENDÍN',5.6),(445280,4108560,'OGÍJARES',5.6)): s+=label(*fr.p(e,n),t,z,BLK,'#fff',1.3)
    return s
