"""Building principles of alternative 1, drawn on the real 3D model (town_3d.html + town.json), one picture per principle.
Usage: building_rules.py TOWN_JSON THREE_DIR FONT_DIR OUT_DIR   (THREE_DIR holds node_modules/three)
POSTER=1 draws one A1 sheet instead (English): the whole model in the middle, the six principles in circles around it, each with a line to its place.
Only what the principle is about has a colour; everything else is pale. All numbers are measured on the model."""
import sys, os, json, base64, functools, asyncio
from shapely.geometry import Polygon, Point
from playwright.sync_api import sync_playwright
town, three, fonts, out = sys.argv[1:5]; here = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(town)); B = D['b']; os.makedirs(out, exist_ok=True)
r = lambda q: list(zip(q[::2], q[1::2])); G = [Polygon(r(b['p'][0])) for b in B]; stops = [Point(p) for p in D['stops']]
fl = [b['f'] for b in B]; k = [b['k'] for b in B]; t = [b.get('t') for b in B]
tot = list(fl)                                                       # homes over offices are one building: count all its floors
for i, b in enumerate(B):
    if b['z'][0] > .1:
        under = [j for j, c in enumerate(B) if j != i and abs(c['z'][-1] - b['z'][0]) < .5 and G[j].intersection(G[i]).area > 50]; n = fl[i] + max([fl[j] for j in under] or [0]); print('stacked', k[i], fl[i], 'over', [(k[j], fl[j]) for j in under], '=', n, round(G[i].area), [round(v) for v in G[i].centroid.coords[0]])
        for j in under + [i]: tot[j] = max(tot[j], n)
gfa = lambda s: sum(G[i].area * fl[i] for i in s); al = range(len(B)); near = gfa([i for i in al if min(G[i].distance(p) for p in stops) < 300]) / gfa(al)
print('floors within 300 m of the stops %.2f' % near); [print(q, sorted({fl[i] for i in al if t[i] == q and k[i] == 'home'}), sum(t[i] == q for i in al)) for q in ('rows', 'villas')]
town_ = [Polygon(q[1][0] if isinstance(q[1][0][0], list) else r(q[1][0])).buffer(0) for q in D['town']]; import collections; from shapely.strtree import STRtree; T_ = STRtree(town_)
print('floors within 100 m of today\'s buildings', sorted(collections.Counter(tot[i] for i in al if len(T_.query(G[i], predicate='dwithin', distance=100))).items()), 'all', sorted(collections.Counter(tot).items()))
YEL, ORA, RED, DARK, BLUE, GRN = '#F2D27C', '#E08A45', '#B8473A', '#7E1F1F', '#8FB0D6', '#93A650'
at = lambda i, dz=8: [round(G[i].centroid.x, 1), B[i]['z'][-1] + dz, round(G[i].centroid.y, 1)]
def pick(f, x, y): return min((i for i in al if f(i)), key=lambda i: G[i].centroid.distance(Point(x, y)))
o16, o9, o2 = pick(lambda i: fl[i] == 16, 571, 273), pick(lambda i: fl[i] == 9, 565, -27), pick(lambda i: k[i] == 'office' and fl[i] == 2, 409, -15)
work = [i for i in al if k[i] in ('office', 'lab', 'uni')]; home = [i for i in al if k[i] in ('home', 'student')]
P = json.load(open(os.path.join(here, 'building_rules.json'))); PO = json.load(open(os.path.join(here, 'building_rules_poster.json')))
band = lambda a, b: [i for i in al if a <= tot[i] <= b]
hi = {'height': [[band(1, 3), YEL], [band(4, 5), ORA], [band(6, 9), RED], [band(10, 99), DARK]], 'ground': [[[i for i in al if k[i] == 'office'], ORA, 5]], 'size': [[work, ORA], [home, YEL]], 'north': [[[i for i in home if t[i] == 'rows'], RED], [[i for i in home if t[i] == 'villas'], YEL]], 'green': [], 'old': []}
JS = """window.__paint = (a, green, old) => { S.background = new THREE.Color('#FBF8F0'); S.fog = new THREE.Fog('#FBF8F0', 1500, 5200); const pale = c => c.lerp(new THREE.Color('#FBF8F0'), .62); if (!S.userData.p) { S.userData.p = 1; S.userData.m = []; S.traverse(o => { const m = o.material; if (!m || !m.color || o.isInstancedMesh) return; if (!m.userData.c) { if (m.map) { m.map = null; m.color.set('#D3D49A'); m.needsUpdate = true; } m.userData.c = m.color.clone(); S.userData.m.push(m); } }); S.traverse(o => { if (o.isInstancedMesh) { o.userData.t = 1; o.castShadow = false; } }); }
  S.userData.m.forEach(m => { m.color.copy(m.userData.c); const h = '#' + m.color.getHexString(); if (green && ['#9daa68', '#a5b36b', '#a9b27a'].includes(h)) m.color.set('#93A650'); else pale(m.color); }); S.traverse(o => { if (o.isInstancedMesh) { o.visible = !!green || !!old; } });
  if (S.userData.g) S.remove(S.userData.g); const g = S.userData.g = new THREE.Group(); g.position.y = y; S.add(g); const put = (ps, c, top) => { const m = new THREE.MeshLambertMaterial({ color: c, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, side: THREE.DoubleSide }); for (const q of [walls(ps.map(([p, a, b]) => [p, a, b, 1])), ...(top ? [mergeGeometries(ps.map(([p, a, b]) => flat([p], b)))] : [])]) { const k = new THREE.Mesh(q, m); k.receiveShadow = true; g.add(k); } };
  for (const [ids, c, band] of a) if (ids.length) put(ids.map(i => [D.b[i].p, D.b[i].z[0], band || D.b[i].z.at(-1)]), c, !band); if (old) put(D.old.map(p => [p, 0, 7]), old, 1); };
  window.__xy = (x, h, z) => { const v = new THREE.Vector3(x, h, -z).project(cam); return [(v.x + 1) / 2 * innerWidth, (1 - v.y) / 2 * innerHeight]; };
"""
page = open(os.path.join(here, 'town_3d.html')).read().replace("window.__ready = 1;", JS + "window.__ready = 1;")
ff = ''.join("@font-face{font-family:PH;font-weight:%d;src:url(data:font/ttf;base64,%s)}" % (w, base64.b64encode(open(f'{fonts}/IBMPlexSansHebrew-{n}.ttf', 'rb').read()).decode()) for w, n in ((400, 'Regular'), (600, 'SemiBold'), (700, 'Bold')) if os.path.exists(f'{fonts}/IBMPlexSansHebrew-{n}.ttf'))
W, H = 1500, 1190
def route(rt):
    u = rt.request.url; f = None
    if 'cdn.jsdelivr' in u: f = three + '/node_modules/' + u.split('/npm/')[1].replace('three@0.160.0', 'three')
    elif u.endswith('town.json'): f = town
    elif u == 'http://a.test/': return rt.fulfill(body=page, content_type='text/html')
    if f and os.path.exists(f): return rt.fulfill(path=f, content_type='application/json' if f.endswith('json') else 'text/javascript')
    rt.fulfill(status=404, body='')
POSTER = os.environ.get('POSTER') == '1'
def poster(b, g):
    MM, PW, PH_, DI = 3, 841, 594, 142                                  # css px per mm on the big picture; page; circle diameter
    g.set_viewport_size({'width': PW * MM, 'height': PH_ * MM}); g.wait_for_timeout(300); g.evaluate('v=>__view(v)', PO['view']); g.wait_for_timeout(600); g.screenshot(path=out + '/big.png', timeout=90000); tg = {q['id']: [v / MM for v in g.evaluate('p=>__xy(...p)', q['at'])] for q in PO['items']}; print({a: [round(v) for v in c] for a, c in tg.items()})
    g.set_viewport_size({'width': 1000, 'height': 1000}); g.wait_for_timeout(300); s = ln = ''; uri = lambda f, m='png': 'data:image/%s;base64,' % m + base64.b64encode(open(f, 'rb').read()).decode()
    for n, q in enumerate(PO['items']):
        g.evaluate('([v,a,gr,old])=>{__paint(a,gr,old);__view(v)}', [q['view'], hi[q['id']], q['id'] == 'green', '#C99F4C' if q['id'] == 'old' else None]); g.wait_for_timeout(300); f = f"{out}/c_{q['id']}.png"; g.screenshot(path=f, timeout=60000)
        x, y = 20 + (n % 3) * 273, (16 if n < 3 else PH_ - 14 - DI); cx, cy = x + DI / 2, y + DI / 2; tx, ty = tg[q['id']]; d = ((tx - cx) ** 2 + (ty - cy) ** 2) ** .5; e = DI / 2 / d
        ln += f'<path d="M{cx + (tx - cx) * e:.1f} {cy + (ty - cy) * e:.1f}L{tx:.1f} {ty:.1f}" stroke="#992B2A" stroke-width=".9"/><circle cx="{tx:.1f}" cy="{ty:.1f}" r="2.6" fill="#fff" stroke="#992B2A" stroke-width="1.2"/>'
        s += f'<img style="left:{x}mm;top:{y}mm;width:{DI}mm;height:{DI}mm" src="{uri(f)}"><div style="left:{x + DI + 6}mm;top:{y}mm;height:{DI}mm"><h2>{q["title"]}</h2><p>{q["text"]}</p><p class="k">' + ''.join(f'<span><i style="background:{c}"></i>{t}</span>' for c, t in q['key']) + '</p></div>'
    ef = ''.join("@font-face{font-family:PL;font-weight:%d;src:url(data:font/ttf;base64,%s)}" % (w, base64.b64encode(open(f"{os.environ['FONT_DIR']}/IBMPlexSans-{n}.ttf", 'rb').read()).decode()) for w, n in ((400, 'Regular'), (600, 'SemiBold')))
    c = b.new_page(); c.set_content(f'<!doctype html><meta charset="utf-8"><style>{ef}@page{{size:{PW}mm {PH_}mm;margin:0}}*{{box-sizing:border-box;margin:0}}body{{width:{PW}mm;height:{PH_}mm;position:relative;overflow:hidden;font-family:PL;color:#29100C}}.b,svg{{position:absolute;inset:0;width:100%;height:100%}}img.b{{border:0;border-radius:0}}img{{position:absolute;border-radius:50%;border:1.4mm solid #992B2A;background:#fff}}div{{position:absolute;width:100mm;display:flex;flex-direction:column;justify-content:center}}h2{{font-size:10.4mm;font-weight:600;line-height:1.14;color:#992B2A;margin-bottom:4mm}}p{{font-size:7mm;line-height:1.35}}.k{{margin-top:4mm;font-size:6mm}}.k span{{display:block}}.k i{{display:inline-block;width:6mm;height:6mm;margin-right:3mm;vertical-align:-.8mm}}</style><img class="b" src="{uri(out + "/big.png")}"><svg viewBox="0 0 {PW} {PH_}">{ln}</svg>{s}'); c.wait_for_timeout(500); c.pdf(path=out + '/poster.pdf', prefer_css_page_size=True, print_background=True)
only = sys.argv[5].split(',') if len(sys.argv) > 5 else None
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get('CHROME', '/opt/pw-browsers/chromium'), args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']); g = b.new_page(viewport={'width': W, 'height': H}, device_scale_factor=float(os.environ.get('DPR', 1))); g.on('pageerror', lambda e: print('ERR', e)); g.route('**/*', route); g.goto('http://a.test/'); g.wait_for_function('window.__ready', timeout=70000)
    g.add_style_tag(content=ff + '.bar,.top{display:none!important}#lb{position:fixed;inset:0;pointer-events:none;direction:rtl}#lb b{position:absolute;transform:translate(-50%,-100%);font:600 27px PH;color:#29100C;background:#fff;padding:4px 12px;border-radius:5px;white-space:nowrap}#lb i{position:absolute;width:2.5px;background:#29100C;transform:translateX(-50%)}#lb s{position:absolute;width:11px;height:11px;border-radius:9px;background:#29100C;transform:translate(-50%,-50%)}'); g.evaluate("document.body.insertAdjacentHTML('beforeend','<div id=lb></div>')")
    if POSTER: poster(b, g); b.close(); sys.exit()
    for q in P:
        if only and q['id'] not in only: continue
        g.evaluate('([v,a,gr,old])=>{__paint(a,gr,old);__view(v)}', [q['view'], hi[q['id']], q['id'] == 'green', '#C99F4C' if q['id'] == 'old' else None])
        g.evaluate("""L=>{const e=document.getElementById('lb');e.innerHTML='';for(const [x,h,z,t,up] of L){const [a,b]=__xy(x,h,z),u=up??60;e.insertAdjacentHTML('beforeend',`<i style="left:${a}px;top:${b-u}px;height:${u}px"></i><s style="left:${a}px;top:${b}px"></s><b style="left:${a}px;top:${b-u}px">${t}</b>`)}}""", q['labels']); g.wait_for_timeout(400); g.screenshot(path=f"{out}/{q['id']}.png", timeout=60000)
    # the board, A2 landscape
    key = lambda q: ''.join(f'<span><i style="background:{c}"></i>{n}</span>' for c, n in q.get('key', []))
    h = f'<!doctype html><html lang="he" dir="rtl"><meta charset="utf-8"><style>{ff}@page{{size:594mm 420mm;margin:0}}*{{box-sizing:border-box;margin:0}}body{{width:594mm;height:420mm;padding:15mm 16mm;font-family:PH;color:#29100C;background:#fff}}h1{{font-size:13mm;line-height:1;color:#992B2A;margin-bottom:7mm}}main{{display:grid;grid-template-columns:repeat(3,1fr);gap:9mm 10mm}}img{{width:100%;display:block}}h2{{font-size:7.4mm;line-height:1.15;margin:4mm 0 1.6mm}}h2 em{{font-style:normal;color:#992B2A;margin-inline-end:3mm}}p{{font-size:5mm;line-height:1.35}}.k{{display:flex;gap:6mm;font-size:4.4mm;margin-top:2.4mm}}.k i{{display:inline-block;width:5mm;height:5mm;margin-inline-end:2mm;vertical-align:-.8mm}}</style><h1>עקרונות הבינוי</h1><main>' + ''.join(f'<section><img src="data:image/png;base64,{base64.b64encode(open(out + "/" + q["id"] + ".png", "rb").read()).decode()}"><h2><em>{i + 1}</em>{q["title"]}</h2><p>{q["text"]}</p><div class="k">{key(q)}</div></section>' for i, q in enumerate(P)) + '</main></html>'
    if not only:
        c = b.new_page(); c.set_content(h); c.wait_for_timeout(500); c.pdf(path=out + '/principles.pdf', prefer_css_page_size=True, print_background=True)
    b.close()
