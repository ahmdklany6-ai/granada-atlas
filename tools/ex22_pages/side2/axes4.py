"""The map of the five lines, with the lines in their true directions. Figure 192 of the thesis is printed turned: its north arrow leans 26 degrees.
On the students' map the angles had been taken from the page as if north were up. Here the lines are turned back (turn/own_check.py finds 26.0 degrees by laying the figure on the real
buildings; turn/lines.py fits the directions), the buildings the lines cross are picked again, and the part past the end of the study's line (the fair ground in Armilla) is drawn as ours."""
from parts import *
from parts import fields_
from shapely import STRtree
CR=(446803.,4114558.); DIR={'ALBAICÍN':23.1,'SABIKA':79.5,'MAUROR':94.7,'ALIXARES':117.,'SANTO SEPULCRO':141.5}
ENDS={'ALBAICÍN':(-2941,2608),'SABIKA':(-1213,1651),'MAUROR':(-1406,1301),'ALIXARES':(-2285,2805),'SANTO SEPULCRO':(-4089,2678)}      # from the end points printed in the thesis, metres from the crossing
def way(k,a,b): n=(math.sin(math.radians(DIR[k])),math.cos(math.radians(DIR[k]))); return LineString([(CR[0]+n[0]*a,CR[1]+n[1]*a),(CR[0]+n[0]*b,CR[1]+n[1]*b)])
def first(q): return float(re.search(r'[Mm]\s*(-?[\d.]+)',q).group(1))
def axes_true(o,x0,y0,w=146.77,show=None,small=0):
    """small = units cut off on the left; then the map is one column wide, with heavier hairlines and smaller names"""
    P=json.load(open(T+'axes/paths.json')); F=json.load(open(T+'axes/fit.json')); A=np.linalg.inv(np.array(F['A'])); b=np.array(F['b']); base=base_of(o); k=w/(415.5-small if small else 415.757); hv=1.75 if small else 1; U=lambda c:(np.array(c,float).reshape(-1,2)-b)@A.T
    pth=lambda c:'M'+'L'.join(f'{v[0]:.1f} {v[1]:.1f}' for v in U(c)); ring=lambda c:pth(list(c)[:-1])+'Z'
    G,R=pickle.load(open(T+'turn/build.pkl','rb')); mk=lambda s:Polygon(s).buffer(0); L={n:way(n,*ENDS[n]) for n in DIR}; al=[mk(s) for s in G+R]; raw=G+R; t=STRtree(al); hit=set()
    for l in L.values(): hit|={int(i) for i in t.query(l,predicate='intersects') if al[int(i)].intersection(l).length>5}
    hit={i for i in hit if al[i].area>12}; grey=''.join(pth(raw[i])+'Z' for i in range(len(G),len(raw)) if i not in hit); red=''.join(pth(raw[i])+'Z' for i in hit); print('red buildings',len(hit),'of',len(raw))
    q=U(base.exterior.coords); d='M'+'L'.join(f'{v[0]:.2f} {v[1]:.2f}' for v in q)+'Z'; r=U([RA,RB])
    s=f'<rect width="415.5" height="429.7" fill="#fff"/><image href="file://{T}axes/shade.png" x="-.18" y="-.2" width="416.18" height="432.38" preserveAspectRatio="none"/><path d="{fields_(A,b)}" fill="{FIELD}" style="mix-blend-mode:multiply"/>'+P[1]+P[2]+f'<path d="{grey}" fill="none" stroke="#B4AEA7" stroke-width="{.156*hv:.3f}"/>'
    s+=f'<path d="{d}" fill="#fff" stroke="#fff" stroke-width="7" stroke-linejoin="round"/><path d="M{r[0][0]:.1f} {r[0][1]:.1f}L{r[1][0]:.1f} {r[1][1]:.1f}" stroke="#D9D5CE" stroke-width="1.6"/><path d="{d}" fill="none" stroke="{BLK}" stroke-width="{1.7*(1.4 if small else 1):.2f}" stroke-linejoin="round"/>'
    s+=f'<path d="{red}" fill="{RED}" stroke="{RED}" stroke-width=".31" stroke-linejoin="round"/>'
    s+=''.join(f'<path d="{pth(l.coords)}" stroke="{BLK}" stroke-width="{.45*hv:.2f}" stroke-dasharray="{3.7*hv:.1f} {2.55*hv:.1f}" fill="none"/>' for l in L.values())
    tip=min(base.exterior.coords,key=lambda c:c[1]); a=math.cos(math.radians(DIR['ALBAICÍN'])); far=(CR[1]-tip[1]+110)/a; e=way('ALBAICÍN',ENDS['ALBAICÍN'][0],-far); eu=U(e.coords)
    s+=f'<path d="{pth(e.coords)}" stroke="{BLK}" stroke-width="{1.25*hv:.2f}" stroke-dasharray="0 {3.1*hv:.1f}" stroke-linecap="round" fill="none"/><circle cx="{eu[0][0]:.1f}" cy="{eu[0][1]:.1f}" r="1.9" fill="#fff" stroke="{BLK}" stroke-width=".9"/>'
    cu=U([CR])[0]; s+=f'<path d="M{cu[0]-1.6:.1f} {cu[1]+1.9:.1f}L{271:.1f} {129.6:.1f}" stroke="#fff" stroke-width="1.7" fill="none"/><path d="M{cu[0]-1.6:.1f} {cu[1]+1.9:.1f}L{271:.1f} {129.6:.1f}" stroke="{BLK}" stroke-width=".6" fill="none"/><circle cx="{cu[0]:.1f}" cy="{cu[1]:.1f}" r="2.3" fill="#fff" stroke="{BLK}" stroke-width=".9"/>'; print('crossing at',cu)
    s+=''.join(f'<g transform="translate(28 0)">{q}</g>' if small and q==min(P[25],P[27],key=first) else q for q in (P[25],P[27]))      # small: the bar moves in from the cut edge, whole
    def tx(u,v,t,z,c=BLK,an='middle',halo='#fff',hw=3.2,sp=.09): z_=z*.35278/k; return f'<text x="{u}" y="{v}" font-size="{z_:.2f}" font-weight="700" letter-spacing="{z_*sp:.2f}" fill="{c}" text-anchor="{an}"'+(f' stroke="{halo}" stroke-width="{hw}" paint-order="stroke" stroke-linejoin="round"' if halo else '')+f'>{t}</text>'
    c=U([[442600,4109900]])[0]; s+=tx(round(c[0],1),round(c[1],1),'AIR BASE',5.6 if small else 9,halo=None)
    N=dict(ALB=(343,38,'ALBAICÍN',6.8,BLK,'start'),SAB=(384,90,'SABIKA',6.8,BLK,'middle'),MAU=(367,120.5,'MAUROR',6.8,BLK,'start'),ALI=(409,176,'ALIXARES',6.8,BLK,'end'),SAN=(379,226,'SANTO SEPULCRO',6.8,BLK,'middle'),CAT=(283,137,'CATHEDRAL',6.8,BLK,'end'),
           CHU=(18,257.5,'CHURRIANA DE LA VEGA',6.8,BLK,'start'),ARM=(203.5,277,'ARMILLA',6.8,BLK,'end'))
    if small:
        N=dict(ALB=(336,34,'ALBAICÍN',5.4,BLK,'start'),SAB=(386,88,'SABIKA',5.4,BLK,'middle'),MAU=(362,122,'MAUROR',5.4,BLK,'start'),ALI=(411,178,'ALIXARES',5.4,BLK,'end'),SAN=(411,229,'SANTO SEPULCRO',5.4,BLK,'end'),CAT=(279,141,'CATHEDRAL',5.4,BLK,'end'),CHU=(38,257,'CHURRIANA DE LA VEGA',5.4,BLK,'start'),ARM=(214,282,'ARMILLA',5.4,BLK,'end'))
        s+=''.join(tx(*v,hw=6) for v in N.values())+tx(190,179,'VEGA',6.4,'#77716B','end',FIELD)+tx(190,192,'PROTECTED FIELDS',5,'#6B6836','end',FIELD,4,.07)+tx(214,356,'THE PART WE ADDED',5,BLK,'start','#fff',5,.07)+tx(89,423.5,'1 km',5.4,BLK,'start',None,0,.02)+tx(401.6,395.5,'N',5.4,BLK,'middle',None,0,0)
        return f'<g transform="translate({f(x0-small*k)},{f(y0)}) scale({k:.6f})"><clipPath id="ax"><rect x="{small}" width="{415.5-small}" height="429.7"/></clipPath><g clip-path="url(#ax)">{s}</g></g>'
    s+=''.join(tx(*v) for v in N.values())+tx(201,180,'VEGA',8,'#77716B','end',FIELD)+tx(201,187,'PROTECTED FIELDS',5.4,'#6B6836','end',FIELD,2.6,.07)+tx(217,352,'THE PART WE ADDED',5.4,BLK,'start','#fff',2.6,.07)+tx(61,422.1,'1 km',6.2,BLK,'start',None,0,.02)+tx(401.6,397.2,'N',6.4,BLK,'middle',None,0,0)
    return f'<g transform="translate({f(x0)},{f(y0)}) scale({k:.6f})"><clipPath id="ax"><rect width="415.5" height="429.7"/></clipPath><g clip-path="url(#ax)">{s}</g></g>'
def axes_owner(o,x0,y0,w):
    """the owner's own map as it is (every line, building and contour of the PDF), for one column: hairlines heavier, the words set again in a size that can be read.
    Its angles are the ones of the turned figure (26 degrees off, see the head of this file): the owner asked for this picture on 1 Jan 2027."""
    P=json.load(open(T+'axes/paths.json')); k=w/415.757; hv=1.75; fat=lambda q,m=hv:re.sub(r'stroke-width="([\d.]+)"',lambda z:f'stroke-width="{float(z.group(1))*m:.3f}"',q)
    s=f'<rect width="415.757" height="429.7" fill="#fff"/><image href="file://{T}axes/shade.png" x="-.18" y="-.2" width="416.18" height="432.38" preserveAspectRatio="none"/>'+fat(P[1])+fat(P[2],1.5)+''.join(fat(q) for q in P[3:8])+P[8]+fat(P[25])+fat(P[27])
    def tx(u,v,t,z=5.4,c=BLK,an='middle',hw=6,sp=.09): z_=z*.35278/k; return f'<text x="{u}" y="{v}" font-size="{z_:.2f}" font-weight="700" letter-spacing="{z_*sp:.2f}" fill="{c}" text-anchor="{an}"'+(f' stroke="#fff" stroke-width="{hw}" paint-order="stroke" stroke-linejoin="round"' if hw else '')+f'>{t}</text>'
    for q in ((410,44,'ALBAICÍN',5.4,BLK,'end'),(410,114,'SABIKA',5.4,BLK,'end'),(410,165.5,'MAUROR',5.4,BLK,'end'),(410,203,'ALIXARES',5.4,BLK,'end'),(325,229,'SANTO SEPULCRO',5.4,BLK,'middle'),(271,120,'CATHEDRAL',5.4,BLK,'end'),(183,160,'VEGA',6.4,'#77716B'),(9,241,'CHURRIANA',5.4,BLK,'start'),(9,253.5,'DE LA VEGA',5.4,BLK,'start')): s+=tx(*q)
    s+=tx(61,424.3,'1 km',5.4,BLK,'start',5,.02)+tx(401.6,395.5,'N',5.4,BLK,'middle',5,0)
    return f'<g transform="translate({f(x0)},{f(y0)}) scale({k:.6f})"><clipPath id="ax"><rect width="415.757" height="429.7"/></clipPath><g clip-path="url(#ax)">{s}</g></g>'
