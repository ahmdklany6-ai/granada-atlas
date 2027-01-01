"""Side 2 as an InDesign file, sixth version (idml4.py made the fifth). IDML: InDesign CS6 and later open it, then Save As .indd; with its folder of pictures.
Reads what page5.py and shots4.js wrote (fin6/p6.json, fin6/p6_text.json, pack/links6). The lower half is a proposal and stands on three layers of its own. Every word on the sheet is live text; maps are pictures without words.
usage: idml5.py out_folder [test]      test = with free fonts that are installed here, to open it in Scribus"""
import json,os,re,sys,zipfile,shutil,math
from xml.sax.saxutils import escape,quoteattr
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
T=os.environ['SIDE2_WORK'].rstrip('/')+'/'; OUT=sys.argv[1]; TEST='test' in sys.argv[2:]; NAME='Granada_side_2'
W,H,BL=470.,320.,3.; P=W/6; RED,INK='#992B2A','#1E1B1A'; pt=lambda mm:mm*72/25.4; n3=lambda v:('%.3f'%v).rstrip('0').rstrip('.') if '.' in '%.3f'%v else '%.3f'%v
V7=os.environ.get('SHEET','6')=='7'; PG='fin7/p7' if V7 else 'fin6/p6'; D=json.load(open(T+PG+'.json')); TXT=json.load(open(T+PG+'_text.json'))      # SHEET=7: the page of page6.py, with the red column and without the layers of the lower half
LOWT='Text' if V7 else 'Lower half text'; os.makedirs(OUT+'/Links',exist_ok=True)
LAT,ARA=('Figtree','Almarai') if TEST else ('Liebling Pro TRIAL','Almarai'); HEB='Rubik' if TEST else LAT
def hexc(c):
    if c.startswith('#'): c=c.upper(); return c if len(c)==7 else '#'+''.join(v*2 for v in c[1:4])
    return '#%02X%02X%02X'%tuple(int(float(v)) for v in re.findall(r'[\d.]+',c)[:3])
# ------------------------------------------------------------------ layers, from below to above
LAYERS=[('Background','Side 2 background','Gray',True),('Maps','Side 2 maps','LightBlue',True),('Five lines','Side 2 five lines','Cyan',True),('Photo 1956','Side 2 photo 1956','Blue',True),('Drawings','Side 2 drawings','Green',True),('Labels','Side 2 labels','Magenta',True),('Text','Side 2 text','Red',True),('Lower half','Side 2 lower half, pictures','Gold',True),('Lower half labels','Side 2 lower half, labels','Orange',True),('Lower half text','Side 2 lower half, text','Teal',True)]
if V7: LAYERS=LAYERS[:-3]
LID={k:'uL%d'%i for i,(k,*_) in enumerate(LAYERS)}
ITEMS=[]                                                                                   # (layer, xml), written in this order, the topmost last
STORIES={}; COLORS={}; STY={}; uid=[0x200]
def U(p='u'): uid[0]+=1; return '%s%x'%(p,uid[0])
def col(c):
    if c is None: return 'Swatch/None'
    c=hexc(c); nm={'#992B2A':'red','#1E1B1A':'ink','#FFFFFF':'white'}.get(c,'tone'); COLORS[c]=f'Side 2 {nm} {c[1:]}'; return 'Color/Side 2 %s %s'%(nm,c[1:])
def geom(rings,closed): return '<PathGeometry>'+''.join('<GeometryPathType PathOpen="%s"><PathPointArray>%s</PathPointArray></GeometryPathType>'%('false' if closed else 'true',''.join('<PathPointType Anchor="{0}" LeftDirection="{0}" RightDirection="{0}"/>'.format(n3(x)+' '+n3(y)) for x,y in r)) for r in rings)+'</PathGeometry>'
def com(layer,x,y): me=U(); return me,f'Self="{me}" ItemLayer="{LID[layer]}" Locked="false" LocalDisplaySetting="Default" AppliedObjectStyle="ObjectStyle/$ID/[None]" Visible="true" Name="$ID/" ItemTransform="1 0 0 1 {n3(pt(x-W/2))} {n3(pt(y-H/2))}"'
box_=lambda w,h:[[(0,0),(0,pt(h)),(pt(w),pt(h)),(pt(w),0)]]
WRAP='<TextWrapPreference Inverse="false" ApplyToMasterPageOnly="false" TextWrapSide="BothSides" TextWrapMode="None"><Properties><TextWrapOffset Top="0" Left="0" Bottom="0" Right="0"/></Properties></TextWrapPreference>'
def shape(layer,pts,closed,fill=None,stroke=None,sw=0):
    """pts in mm on the page"""
    x0,y0=min(p[0] for p in pts),min(p[1] for p in pts); me,c=com(layer,x0,y0); q=[(pt(a-x0),pt(b-y0)) for a,b in pts]; tag='GraphicLine' if len(pts)==2 else 'Rectangle' if closed and len(pts)==4 else 'Polygon'
    ITEMS.append((layer,f'<{tag} ContentType="Unassigned" {c} FillColor="{col(fill)}" StrokeWeight="{n3(pt(sw))}" StrokeColor="{col(stroke)}" StrokeType="StrokeStyle/$ID/Solid" EndCap="ButtEndCap" EndJoin="RoundEndJoin"><Properties>{geom([q],closed)}</Properties>{WRAP}</{tag}>'))
def picture(layer,src,name,fr,im=None,q=None,dpi_=None):
    """src goes to Links as name; fr = frame in mm, im = where the whole picture stands (mm); dpi_ = a drawing of shots4.js: its pixels are kept at their true size, cut to the frame"""
    im=im or fr; dst=f'{OUT}/Links/{name}'; i=Image.open(src); i.load()
    if dpi_: i=i.crop((0,0,*(math.ceil(v*dpi_/25.4-.02) for v in fr[2:]))); im=(fr[0],fr[1],*(v/dpi_*25.4 for v in i.size))
    w,h=i.size; dpi=w/im[2]*25.4
    if name.endswith('.jpg'): i.convert('RGB').save(dst,quality=q or 92,subsampling=0,dpi=(round(dpi),)*2)
    else: i.save(dst,dpi=(dpi,dpi),optimize=False,compress_level=7)
    dd=Image.open(dst).info.get('dpi',(72,72)); nw,nh=w*72/dd[0],h*72/dd[1]; sx,sy=pt(im[2])/nw,pt(im[3])/nh; me,c=com(layer,fr[0],fr[1]); tp='$ID/JPEG' if name.endswith('.jpg') else '$ID/Portable Network Graphics (PNG)'; a,e='%d'%round(dd[0]),'%d'%round(dd[0]/sx)
    ITEMS.append((layer,f'<Rectangle ContentType="GraphicType" {c.replace(chr(34)+"$ID/"+chr(34),quoteattr(name))} FillColor="Swatch/None" StrokeWeight="0" StrokeColor="Swatch/None"><Properties>{geom(box_(fr[2],fr[3]),True)}</Properties>{WRAP}<FrameFittingOption FittingOnEmptyFrame="None" FittingAlignment="TopLeftAnchor"/><Image Self="{me}i" Space="$ID/#Links_RGB" ActualPpi="{a} {a}" EffectivePpi="{e} {e}" ImageRenderingIntent="UseColorSettings" LocalDisplaySetting="Default" ImageTypeName="{tp}" AppliedObjectStyle="ObjectStyle/$ID/[None]" ItemTransform="{sx:.6f} 0 0 {sy:.6f} {n3(pt(im[0]-fr[0]))} {n3(pt(im[1]-fr[1]))}" Visible="true" Name="$ID/"><Properties><Profile type="string">$ID/None</Profile><GraphicBounds Left="0" Top="0" Right="{n3(nw)}" Bottom="{n3(nh)}"/></Properties>{WRAP}<Link Self="{me}l" AssetURL="$ID/" AssetID="$ID/" LinkResourceURI="file:Links/{name}" LinkResourceFormat="{tp}" StoredState="Normal" LinkClassID="35906" LinkClientID="257" LinkResourceModified="false" LinkObjectModified="false" ShowInUI="true" CanEmbed="true" CanUnembed="true" CanPackage="true" ImportPolicy="NoAutoImport" ExportPolicy="NoAutoExport"/></Image></Rectangle>'))
    print('  picture',name,f'{w}x{h}',e,'ppi',os.path.getsize(dst)//1024,'KB')
# ------------------------------------------------------------------ text
def sty(name,size,lead,bold,color,al,lang,track=0):
    """a paragraph style; the same name must mean the same look"""
    v=(size,lead,bool(bold),hexc(color),al,lang,track); assert STY.setdefault(name,v)==v,(name,STY[name],v); return name
def frame(layer,x,y,w,h,paras,halo=None):
    """paras = [(style, text, space after in pt or None, leading or None)]; y = top; halo = (colour, mm)"""
    sid=U(); b=''; rtl=STY[paras[0][0]][5]!='en'
    for i,(st,t,sa,ld) in enumerate(paras):
        t=t.replace('&nbsp;','\xa0'); ex=(f' SpaceAfter="{n3(sa)}"' if sa is not None else ''); pr=f'<Properties><Leading type="unit">{n3(ld)}</Leading></Properties>' if ld else ''; parts=[v for v in t.split('\n')]
        b+=f'<ParagraphStyleRange AppliedParagraphStyle="ParagraphStyle/{st}"{ex}><CharacterStyleRange AppliedCharacterStyle="CharacterStyle/$ID/[No character style]">{pr}'+''.join(['<Content>'+'\u2028'.join(escape(v) for v in parts)+'</Content>'])+('<Br/>' if i<len(paras)-1 else '')+'</CharacterStyleRange></ParagraphStyleRange>'
    STORIES[sid]=f'<Story Self="{sid}" AppliedTOCStyle="n" TrackChanges="false" StoryTitle="$ID/" AppliedNamedGrid="n"><StoryPreference OpticalMarginAlignment="false" OpticalMarginSize="12" FrameType="TextFrameType" StoryOrientation="Horizontal" StoryDirection="{"RightToLeftDirection" if rtl else "LeftToRightDirection"}"/><InCopyExportOption IncludeGraphicProxies="true" IncludeAllResources="false"/>{b}</Story>'
    me,c=com(layer,x,y); gl=f'<TransparencySetting><OuterGlowSetting Applied="true" BlendMode="Normal" Opacity="100" Noise="0" EffectColor="{col(halo[0])}" Technique="Softer" Spread="100" Size="{n3(pt(halo[1]))}"/></TransparencySetting>' if halo else ''
    ITEMS.append((layer,f'<TextFrame ParentStory="{sid}" PreviousTextFrame="n" NextTextFrame="n" ContentType="TextType" {c} FillColor="Swatch/None" StrokeWeight="0" StrokeColor="Swatch/None"><Properties>{geom(box_(w,h),True)}</Properties>{gl}<TextFramePreference TextColumnCount="1" TextColumnFixedWidth="{n3(pt(w))}" FirstBaselineOffset="LeadingOffset" VerticalJustification="TopAlign" IgnoreWrap="true"/>{WRAP}</TextFrame>'))
def labels():
    L=TXT['labels']; used=set(); AL={'start':'LeftAlign','middle':'CenterAlign','end':'RightAlign'}
    for i,a in enumerate(L):
        if i in used: continue
        g=[a]; used.add(i)
        for j,b in enumerate(L):                                                            # the number under a name stays with the name
            if j not in used and b['d']==a['d'] and b['a']==a['a'] and abs(b['x']-g[-1]['x'])<.06 and 1<b['y']-g[-1]['y']<3.7: g.append(b); used.add(j)
        w=max(q['bb'][2] for q in g)*1.22+3; x={'start':a['x'],'middle':a['x']-w/2,'end':a['x']-w}[a['a']]; lead=a['size']*1.2; ps=[]
        for k,q in enumerate(g):
            z=round(q['size']*10)/10; tr=round(q['sp']*100)*10; he='en'; c=hexc(q['fill']); bold=int(q['w'])>=600; nm='Side 2 label %s%s %s%s'%(('%.1f'%z).rstrip('0').rstrip('.'),'' if bold else ' light',{'#992B2A':'red','#1E1B1A':'ink','#FFFFFF':'white'}.get(c,c[1:]),{'start':'','middle':' centre','end':' right'}[q['a']])
            nm+='' if nm not in STY or STY[nm][6]==tr else f' {tr}'; ld=pt(q['y']-g[k-1]['y']) if k else None; ps.append((sty(nm,z,round(z*1.2,2),bold,c,AL[q['a']],'en',tr),q['t'],None,ld if k else lead))
        y=a['y']-lead*25.4/72; h=(g[-1]['y']-y)+a['size']*.45*25.4/72+.6; ha=(hexc(a['halo']),a['hw']/2) if a['halo'] else None
        frame('Lower half labels' if a['layer']=='Lower half' else 'Labels',x,y,w,h,ps,ha)
def blocks():
    B=TXT['blocks']; J={'en':'LeftAlign','he':'RightAlign','ar':'RightAlign'}; lead=lambda b:round(pt(b['lh']),2)
    lang=lambda b:'ar' if re.search('[\u0600-\u06ff]',b['t']) else 'he' if re.search('[\u0590-\u05ff]',b['t']) else 'en'
    def gaps(l): return [pt(c['b0']-b['b1'])-lead(c) for b,c in zip(l,l[1:])]+[0]
    def one(layer,l,names,x,w,h,c=None,al=None):
        ps=[(sty(n,round(b['size'],1),lead(b),int(b['w8'])>=600,c or hexc(b['color']),al or J[lang(b)],lang(b)),b['txt'] if 'txt' in b else b['t'],g,None) for b,n,g in zip(l,names,gaps(l))]; frame(layer,x,l[0]['b0']-l[0]['lh'],w,h,ps)
    for s in ('s06','s07','s08','s09','s10'):
        S=[b for b in B if b['sec']==s and not b['f']]; num=S[0]; en,he=[b for b in S if b['par']=='tt']; ar=[b for b in S if 'ta' in b['cls'].split()][0]; ps=[b for b in S if b['cls'] in('he','en','ar') and b['par']!='tt']; x,w=num['x'],num['w']; wide=w>100; L=LOWT if s in('s09','s10') else 'Text'
        one(L,[num],['Side 2 number'],x+w-20,20,5.4,al='RightAlign'); one(L,[en],['Side 2 title EN'+(' on red' if s=='s09' and V7 else '')],x,50 if wide else 68.333*.62,6); one(L,[he],['Side 2 title HE'],x+w-68.333*.5,68.333*.5,6); one(L,[ar],['Side 2 title AR'],x+w-68.333,68.333,6.4)
        room=dict(s06=130 if V7 else 75,s07=62,s08=274 if V7 else 66,s09=68 if V7 else 274,s10=272.5 if V7 else 274)[s]
        for l in ([[b for b in ps if b['cls']=='en'],[b for b in ps if b['cls']!='en']] if wide else [ps]):
            red=s=='s09' and V7 and l[0]['cls']=='en'; one(L,l,['Side 2 text '+b['cls'].upper()+(' on red top' if red else '') for b in l],l[0]['x'] if not wide else (x if l[0]['cls']=='en' else x+w-68.333),60.6 if red else 68.333,(47.5 if s=='s07' and l[0]['cls']=='en' else 54 if red else room)-(l[0]['b0']-l[0]['lh']))
    for fr in dict.fromkeys(b['f'] for b in B if b['f']):                                       # the other words: one frame for each group of page5.py
        l=[b for b in B if b['f']==fr]; x,w=l[0]['fx'],l[0]['fw']; top=l[0]['b0']-l[0]['lh']; L='Text' if fr.startswith('lines') else LOWT
        if fr.startswith('sentence'): l[0]['txt']=l[0]['t'].strip() if lang(l[0])!='en' else l[0]['t'].replace('\n',' '); one(L,l,['Side 2 sentence '+lang(l[0]).upper()],x,w,l[0]['h']+2.6)
        elif fr.startswith('facts'): one(L,l,['Side 2 facts '+('head ' if b['cls']=='h4' else '')+lang(b).upper() for b in l],x if 'ltr' in fr else x-4,w+4,25.4)
        elif fr.startswith('sources'): one(L,l,['Side 2 sources'],x,w,H-2-top,'#FFFFFF')
        else: one(L,l,['Side 2 text '+('' if fr.startswith('lines') else 'on red ')+b['cls'].upper() for b in l],x,w,(272.5 if fr=='plan all' else H-2 if 'lines' not in fr else 266 if V7 else 262.5)-top if fr!='plan en' else 22)
# ------------------------------------------------------------------ simple drawings as InDesign shapes
def native(layer,svg,clip=None):
    for m in re.finditer(r'<(rect|path)\b([^>]*?)/?>',svg):
        a=dict(re.findall(r'([\w-]+)="([^"]*)"',m.group(2))); g=lambda k:float(a.get(k,0))
        if m.group(1)=='rect': x,y,w,h=g('x'),g('y'),g('width'),g('height'); shape(layer,[(x,y),(x,y+h),(x+w,y+h),(x+w,y)],True,a.get('fill'))
        else:
            for sub in re.findall(r'M[^M]*',a['d']):
                cur=None; pts=[]
                for c,v in re.findall(r'([MLHVZ])([^MLHVZ]*)',sub):
                    v=[float(t) for t in re.findall(r'-?\d*\.?\d+',v)]
                    if c in'ML': pts+=[(v[i],v[i+1]) for i in range(0,len(v),2)]
                    elif c=='H': pts.append((v[0],pts[-1][1]))
                    elif c=='V': pts.append((pts[-1][0],v[0]))
                fl=a.get('fill'); shape(layer,pts,'Z' in sub,None if fl in(None,'none') else fl,a.get('stroke'),g('stroke-width'))
def drawings():
    for d in D:
        L,b=d['layer'],d['box']
        if d.get('native'): native(L,re.sub(r'<text.*?</text>','',d['svg']))
        elif d.get('photo'):
            f,*im=d['photo']; picture(L,f,'side2_'+d['name']+('.png' if f.endswith('png') else '.jpg'),b,im); rest=re.sub(r'<text.*?</text>','',d['svg'].split('<image',1)[1]); native(L,rest[rest.index('>')+1:])
        elif d['layer']=='Captions': pass
        else: picture(L,f'{T}pack/links{7 if V7 else 6}/side2_{d["name"]}.png','side2_'+d['name']+'.png',b,dpi_=d.get('dpi') or 600)
# ------------------------------------------------------------------ the package
NS='xmlns:idPkg="http://ns.adobe.com/AdobeInDesign/idml/1.0/packaging" DOMVersion="7.5"'; HD='<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
def write():
    drawings(); blocks(); labels(); col(INK); [col(v[3]) for v in STY.values()]; pw,ph=pt(W),pt(H); order=[k for k,*_ in LAYERS]; ITEMS.sort(key=lambda i:order.index(i[0]))
    FAM={'en':LAT,'he':HEB,'ar':ARA}; LANG={'en':'$ID/English: UK','he':'$ID/Hebrew','ar':'$ID/Arabic'}; PS={'Liebling Pro TRIAL':'LieblingProTRIAL','Almarai':'Almarai','Figtree':'Figtree','Rubik':'Rubik'}
    graphic=HD+f'<idPkg:Graphic {NS}><Color Self="Color/Black" Model="Process" Space="CMYK" ColorValue="0 0 0 100" ColorOverride="Specialblack" AlternateSpace="NoAlternateColor" AlternateColorValue="" Name="Black" ColorEditable="false" ColorRemovable="false" Visible="true" SwatchCreatorID="7937"/><Color Self="Color/Paper" Model="Process" Space="CMYK" ColorValue="0 0 0 0" ColorOverride="Specialpaper" AlternateSpace="NoAlternateColor" AlternateColorValue="" Name="Paper" ColorEditable="true" ColorRemovable="false" Visible="true" SwatchCreatorID="7937"/>'+''.join(f'<Color Self="Color/{n}" Model="Process" Space="RGB" ColorValue="{int(c[1:3],16)} {int(c[3:5],16)} {int(c[5:7],16)}" ColorOverride="Normal" AlternateSpace="NoAlternateColor" AlternateColorValue="" Name="{n}" ColorEditable="true" ColorRemovable="true" Visible="true" SwatchCreatorID="7937"/>' for c,n in COLORS.items())+'<Swatch Self="Swatch/None" Name="None" ColorEditable="false" ColorRemovable="false" Visible="true" SwatchCreatorID="7937"/><StrokeStyle Self="StrokeStyle/$ID/Solid" Name="$ID/Solid"/></idPkg:Graphic>'
    fams=sorted({FAM[v[5]] for v in STY.values()}); fonts=HD+f'<idPkg:Fonts {NS}>'+''.join(f'<FontFamily Self="di{i}" Name="{fa}">'+''.join(f'<Font Self="di{i}Fontn{fa} {s}" FontFamily="{fa}" Name="{fa} {s}" PostScriptName="{PS[fa]}-{s}" Status="Installed" FontStyleName="{s}" FontType="{"OpenTypeCFF" if fa.startswith("Lieb") else "TrueType"}" WritingScript="0" FullName="{fa} {s}" FullNameNative="{fa} {s}" FontStyleNameNative="{s}" PlatformName="$ID/"/>' for s in('Regular','Bold'))+'</FontFamily>' for i,fa in enumerate(fams))+'</idPkg:Fonts>'
    def ps(n,v):
        z,ld,b,c,al,la,tr=v; return f'<ParagraphStyle Self="ParagraphStyle/{n}" Name="{n}" Imported="false" NextStyle="ParagraphStyle/{n}" KeyboardShortcut="0 0" FillColor="{col(c)}" FontStyle="{"Bold" if b else "Regular"}" PointSize="{n3(z)}" Tracking="{tr}" Hyphenation="false" Justification="{al}" ParagraphDirection="{"LeftToRightDirection" if la=="en" else "RightToLeftDirection"}" AppliedLanguage="{LANG[la]}" Composer="{"HL Composer" if la=="en" else "HL Composer Optyca"}"{"" if la=="en" else ' DigitsType="ArabicDigits"'}><Properties><BasedOn type="string">$ID/[No paragraph style]</BasedOn><Leading type="unit">{n3(ld)}</Leading><AppliedFont type="string">{FAM[la]}</AppliedFont></Properties></ParagraphStyle>'
    styles=HD+f'<idPkg:Styles {NS}><RootCharacterStyleGroup Self="u65"><CharacterStyle Self="CharacterStyle/$ID/[No character style]" Imported="false" Name="$ID/[No character style]"/></RootCharacterStyleGroup><RootParagraphStyleGroup Self="u64"><ParagraphStyle Self="ParagraphStyle/$ID/[No paragraph style]" Name="$ID/[No paragraph style]" Imported="false" FillColor="Color/Black" FontStyle="Regular" PointSize="12" HorizontalScale="100" KerningMethod="$ID/Metrics" Ligatures="true" StrokeWeight="1" Tracking="0" Composer="HL Composer" StrokeColor="Swatch/None" VerticalScale="100" AppliedLanguage="$ID/English: UK" Hyphenation="true" SpaceBefore="0" SpaceAfter="0"><Properties><Leading type="enumeration">Auto</Leading><AppliedFont type="string">{ARA}</AppliedFont></Properties></ParagraphStyle><ParagraphStyle Self="ParagraphStyle/$ID/NormalParagraphStyle" Name="$ID/NormalParagraphStyle" Imported="false" NextStyle="ParagraphStyle/$ID/NormalParagraphStyle" KeyboardShortcut="0 0"><Properties><BasedOn type="string">$ID/[No paragraph style]</BasedOn></Properties></ParagraphStyle>'+''.join(ps(n,v) for n,v in STY.items())+'</RootParagraphStyleGroup><RootObjectStyleGroup Self="u75"><ObjectStyle Self="ObjectStyle/$ID/[None]" Name="$ID/[None]" AppliedParagraphStyle="ParagraphStyle/$ID/[No paragraph style]" FillColor="Swatch/None" FillTint="-1" StrokeWeight="0" StrokeType="StrokeStyle/$ID/Solid" StrokeColor="Swatch/None" StrokeTint="-1"/><ObjectStyle Self="ObjectStyle/$ID/[Normal Graphics Frame]" Name="$ID/[Normal Graphics Frame]"><Properties><BasedOn type="string">$ID/[None]</BasedOn></Properties></ObjectStyle><ObjectStyle Self="ObjectStyle/$ID/[Normal Text Frame]" Name="$ID/[Normal Text Frame]"><Properties><BasedOn type="string">$ID/[None]</BasedOn></Properties></ObjectStyle></RootObjectStyleGroup></idPkg:Styles>'
    b3=n3(pt(BL)); prefs=HD+f'<idPkg:Preferences {NS}><DocumentPreference PageHeight="{ph:.4f}" PageWidth="{pw:.4f}" PagesPerDocument="1" FacingPages="false" DocumentBleedTopOffset="{b3}" DocumentBleedBottomOffset="{b3}" DocumentBleedInsideOrLeftOffset="{b3}" DocumentBleedOutsideOrRightOffset="{b3}" DocumentBleedUniformSize="true" Intent="PrintIntent" PageBinding="LeftToRight" ColumnDirection="Horizontal"/><ViewPreference HorizontalMeasurementUnits="Millimeters" VerticalMeasurementUnits="Millimeters" RulerOrigin="SpreadOrigin" ShowRulers="true"/></idPkg:Preferences>'
    mg=f'<MarginPreference ColumnCount="1" ColumnGutter="12" Top="{n3(pt(5))}" Bottom="{n3(pt(5))}" Left="{n3(pt(5))}" Right="{n3(pt(5))}" ColumnDirection="Horizontal" ColumnsPositions="0 {n3(pw-2*pt(5))}"/>'
    page=lambda s,nm,m,ex='':f'<Page Self="{s}" GeometricBounds="0 0 {ph:.4f} {pw:.4f}" ItemTransform="1 0 0 1 {-pw/2:.4f} {-ph/2:.4f}" Name="{nm}" AppliedMaster="{m}" OverrideList="" MasterPageTransform="1 0 0 1 0 0" TabOrder="" GridStartingPoint="TopOutside" UseMasterGrid="true">{mg}{ex}</Page>'
    gd=''.join(f'<Guide Self="{U()}" Orientation="{o}" Location="{n3(pt(v))}" FitToPage="true" ViewThreshold="5" Locked="false" ItemLayer="{LID["Text"]}" PageIndex="0"><Properties><GuideColor type="enumeration">Cyan</GuideColor></Properties></Guide>' for o,v in [('Vertical',P*i) for i in range(1,6)]+[('Horizontal',160)])
    master=HD+f'<idPkg:MasterSpread {NS}><MasterSpread Self="uM1" ItemTransform="1 0 0 1 0 0" OverriddenPageItemProps="" Name="S2-Master" NamePrefix="S2" BaseName="Master" ShowMasterItems="true" PageCount="1">{page("uM2","S2","n")}</MasterSpread></idPkg:MasterSpread>'
    spread=HD+f'<idPkg:Spread {NS}><Spread Self="uS1" FlattenerOverride="Default" AllowPageShuffle="true" ItemTransform="1 0 0 1 0 0" ShowMasterItems="true" PageCount="1" BindingLocation="0">{page("uS2","1","uM1",gd)}{"".join(x for _,x in ITEMS)}</Spread></idPkg:Spread>'
    dm=HD+f'<?aid style="50" type="document" readerVersion="6.0" featureSet="257" product="7.5(142)" ?>\n<Document {NS} Self="d" StoryList="{" ".join(STORIES)}" Name="{NAME}.indd" ZeroPoint="0 0" ActiveLayer="{LID["Text"]}"><Language Self="Language/$ID/English%3a UK" Name="$ID/English: UK" SingleQuotes="‘’" DoubleQuotes="“”" PrimaryLanguageName="$ID/English" SublanguageName="$ID/UK" Id="525" HyphenationVendor="Proximity" SpellingVendor="Proximity"/>'+''.join(f'<Language Self="Language/$ID/{l}" Name="$ID/{l}" SingleQuotes="‘’" DoubleQuotes="“”" PrimaryLanguageName="$ID/{l}" SublanguageName="$ID/"/>' for l in('Hebrew','Arabic'))+'<idPkg:Graphic src="Resources/Graphic.xml"/><idPkg:Fonts src="Resources/Fonts.xml"/><idPkg:Styles src="Resources/Styles.xml"/><idPkg:Preferences src="Resources/Preferences.xml"/>'+''.join(f'<Layer Self="{LID[k]}" Name="{n}" Visible="{str(v).lower()}" Locked="false" IgnoreWrap="false" ShowGuides="true" LockGuides="false" UI="true" Expendable="true" Printable="true"><Properties><LayerColor type="enumeration">{c}</LayerColor></Properties></Layer>' for k,n,c,v in LAYERS)+'<idPkg:MasterSpread src="MasterSpreads/MasterSpread_uM1.xml"/><idPkg:Spread src="Spreads/Spread_uS1.xml"/><Section Self="uS3" Length="1" Name="" ContinueNumbering="true" IncludeSectionPrefix="false" Marker="" PageStart="uS2" SectionPrefix=""><Properties><PageNumberStyle type="enumeration">Arabic</PageNumberStyle></Properties></Section>'+''.join(f'<idPkg:Story src="Stories/Story_{s}.xml"/>' for s in STORIES)+'</Document>'
    fn=f'{OUT}/{NAME}{"_test" if TEST else ""}.idml'
    with zipfile.ZipFile(fn,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr(zipfile.ZipInfo('mimetype'),'application/vnd.adobe.indesign-idml-package'); z.writestr('designmap.xml',dm); z.writestr('META-INF/container.xml',HD+'<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="designmap.xml" media-type="text/xml"></rootfile></rootfiles></container>')
        for k,v in (('Graphic',graphic),('Fonts',fonts),('Styles',styles),('Preferences',prefs)): z.writestr(f'Resources/{k}.xml',v)
        z.writestr('MasterSpreads/MasterSpread_uM1.xml',master); z.writestr('Spreads/Spread_uS1.xml',spread)
        for s,v in STORIES.items(): z.writestr(f'Stories/Story_{s}.xml',HD+f'<idPkg:Story {NS}>{v}</idPkg:Story>')
    import xml.dom.minidom as md; z=zipfile.ZipFile(fn); [md.parseString(z.read(n)) for n in z.namelist() if n.endswith('.xml')]; print(os.path.basename(fn),len(STORIES),'texts',len(ITEMS),'objects',len(STY),'styles',os.path.getsize(fn)//1024,'KB')
write()
