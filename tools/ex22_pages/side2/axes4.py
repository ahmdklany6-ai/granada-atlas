"""The map of the five lines, with the lines in their true directions. Figure 192 of the thesis is printed turned: its north arrow leans 26 degrees.
On the students' map the angles had been taken from the page as if north were up. Here the lines are turned back (turn/own_check.py finds 26.0 degrees by laying the figure on the real
buildings; turn/lines.py fits the directions), the buildings the lines cross are picked again, and the part past the end of the study's line (the fair ground in Armilla) is drawn as ours."""
from parts import *
from parts import fields_
from shapely import STRtree
CR=(446803.,4114558.); DIR={'ALBAICÍN':23.1,'SABIKA':79.5,'MAUROR':94.7,'ALIXARES':117.,'SANTO SEPULCRO':141.5}
ENDS={'ALBAICÍN':(-2941,2608),'SABIKA':(-1213,1651),'MAUROR':(-1406,1301),'ALIXARES':(-2285,2805),'SANTO SEPULCRO':(-4089,2678)}      # from the end points printed in the thesis, metres from the crossing
def way(k,a,b): n=(math.sin(math.radians(DIR[k])),math.cos(math.radians(DIR[k]))); return LineString([(CR[0]+n[0]*a,CR[1]+n[1]*a),(CR[0]+n[0]*b,CR[1]+n[1]*b)])
def axes_true(o,x0,y0,w=146.77,show=None):
    P=json.load(open(T+'axes/paths.json')); F=json.load(open(T+'axes/fit.json')); A=np.linalg.inv(np.array(F['A'])); b=np.array(F['b']); base=base_of(o); k=w/415.757; U=lambda c:(np.array(c,float).reshape(-1,2)-b)@A.T
    pth=lambda c:'M'+'L'.join(f'{v[0]:.1f} {v[1]:.1f}' for v in U(c)); ring=lambda c:pth(list(c)[:-1])+'Z'
    G,R=pickle.load(open(T+'turn/build.pkl','rb')); mk=lambda s:Polygon(s).buffer(0); L={n:way(n,*ENDS[n]) for n in DIR}; al=[mk(s) for s in G+R]; raw=G+R; t=STRtree(al); hit=set()
    for l in L.values(): hit|={int(i) for i in t.query(l,predicate='intersects') if al[int(i)].intersection(l).length>5}
    hit={i for i in hit if al[i].area>12}; grey=''.join(pth(raw[i])+'Z' for i in range(len(G),len(raw)) if i not in hit); red=''.join(pth(raw[i])+'Z' for i in hit); print('red buildings',len(hit),'of',len(raw))
    q=U(base.exterior.coords); d='M'+'L'.join(f'{v[0]:.2f} {v[1]:.2f}' for v in q)+'Z'; r=U([RA,RB])
    s=f'<rect width="415.5" height="429.7" fill="#fff"/><image href="file://{T}axes/shade.png" x="-.18" y="-.2" width="416.18" height="432.38" preserveAspectRatio="none"/><path d="{fields_(A,b)}" fill="{FIELD}" style="mix-blend-mode:multiply"/>'+P[1]+P[2]+f'<path d="{grey}" fill="none" stroke="#B4AEA7" stroke-width=".156"/>'
    s+=f'<path d="{d}" fill="#fff" stroke="#fff" stroke-width="7" stroke-linejoin="round"/><path d="M{r[0][0]:.1f} {r[0][1]:.1f}L{r[1][0]:.1f} {r[1][1]:.1f}" stroke="#D9D5CE" stroke-width="1.6"/><path d="{d}" fill="none" stroke="{BLK}" stroke-width="1.7" stroke-linejoin="round"/>'
    s+=f'<path d="{red}" fill="{RED}" stroke="{RED}" stroke-width=".31" stroke-linejoin="round"/>'
    s+=''.join(f'<path d="{pth(l.coords)}" stroke="{BLK}" stroke-width=".45" stroke-dasharray="3.7 2.55" fill="none"/>' for l in L.values())
    tip=min(base.exterior.coords,key=lambda c:c[1]); a=math.cos(math.radians(DIR['ALBAICÍN'])); far=(CR[1]-tip[1]+110)/a; e=way('ALBAICÍN',ENDS['ALBAICÍN'][0],-far); eu=U(e.coords)
    s+=f'<path d="{pth(e.coords)}" stroke="{BLK}" stroke-width="1.25" stroke-dasharray="0 3.1" stroke-linecap="round" fill="none"/><circle cx="{eu[0][0]:.1f}" cy="{eu[0][1]:.1f}" r="1.9" fill="#fff" stroke="{BLK}" stroke-width=".9"/>'
    cu=U([CR])[0]; s+=f'<path d="M{cu[0]-1.6:.1f} {cu[1]+1.9:.1f}L{271:.1f} {129.6:.1f}" stroke="#fff" stroke-width="1.7" fill="none"/><path d="M{cu[0]-1.6:.1f} {cu[1]+1.9:.1f}L{271:.1f} {129.6:.1f}" stroke="{BLK}" stroke-width=".6" fill="none"/><circle cx="{cu[0]:.1f}" cy="{cu[1]:.1f}" r="2.3" fill="#fff" stroke="{BLK}" stroke-width=".9"/>'; print('crossing at',cu)
    s+=P[25]+P[27]
    def tx(u,v,t,z,c=BLK,an='middle',halo='#fff',hw=3.2,sp=.09): z_=z*.35278/k; return f'<text x="{u}" y="{v}" font-size="{z_:.2f}" font-weight="700" letter-spacing="{z_*sp:.2f}" fill="{c}" text-anchor="{an}"'+(f' stroke="{halo}" stroke-width="{hw}" paint-order="stroke" stroke-linejoin="round"' if halo else '')+f'>{t}</text>'
    c=U([[442600,4109900]])[0]; s+=tx(round(c[0],1),round(c[1],1),'AIR BASE',9,halo=None)
    N=dict(ALB=(343,38,'ALBAICÍN',6.8,BLK,'start'),SAB=(384,90,'SABIKA',6.8,BLK,'middle'),MAU=(367,120.5,'MAUROR',6.8,BLK,'start'),ALI=(409,176,'ALIXARES',6.8,BLK,'end'),SAN=(379,226,'SANTO SEPULCRO',6.8,BLK,'middle'),CAT=(283,137,'CATHEDRAL',6.8,BLK,'end'),
           CHU=(18,257.5,'CHURRIANA DE LA VEGA',6.8,BLK,'start'),ARM=(203.5,277,'ARMILLA',6.8,BLK,'end'))
    s+=''.join(tx(*v) for v in N.values())+tx(201,180,'VEGA',8,'#77716B','end',FIELD)+tx(201,187,'PROTECTED FIELDS',5.4,'#6B6836','end',FIELD,2.6,.07)+tx(217,352,'THE PART WE ADDED',5.4,BLK,'start','#fff',2.6,.07)+tx(61,422.1,'1 km',6.2,BLK,'start',None,0,.02)+tx(401.6,397.2,'N',6.4,BLK,'middle',None,0,0)
    return f'<g transform="translate({f(x0)},{f(y0)}) scale({k:.6f})"><clipPath id="ax"><rect width="415.5" height="429.7"/></clipPath><g clip-path="url(#ax)">{s}</g></g>'
