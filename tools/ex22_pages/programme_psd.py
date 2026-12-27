"""Editable Photoshop file of the programme map: every area, street, stop, word and near building is its own layer (plain pixel layers: Photoshop redrew live shapes and text wrongly on opening).
Reads <dir>/skeleton_programme.html + layers.json (skeleton_programme_v4.py), writes <dir>/psd.json; programme_psd.js then writes the .psd (needs the npm packages ag-psd and @napi-rs/canvas).
Buildings within NEAR metres of the base get a layer each; Photoshop stops at 8,000 layers, so the farther ones share layers by town, each building still its own path.
usage: programme_psd.py <dir> [--bubbles]; node programme_psd.js <dir> <out.psd>"""
import sys, re, json, math
from lxml import etree
from shapely.geometry import Polygon, Point
from shapely.strtree import STRtree
D, NEAR, DPI = sys.argv[1], 150, 200
h = open(D + '/skeleton_programme.html').read(); root = etree.fromstring(re.search(r'<svg.*</svg>', h, re.S)[0].encode(), etree.XMLParser(recover=True, huge_tree=True))   # recover: some pens name their join twice
vx, vy, VW, VH = map(float, root.get('viewBox').split()); K = 841 / 25.4 * DPI / VW; L = json.load(open(D + '/layers.json'))
tag = lambda e: etree.QName(e).localname if isinstance(e.tag, str) else ''
TOWN = {'Churriana': (1725, -35), 'Armilla': (4122, 217), 'Las Gabias': (-460, 1327), 'Alhendín': (1725, 3540), 'Ogíjares': (5110, 2615), 'Granada': (5775, -1220)}
def rings(d):
    out, x, y = [], 0, 0
    for c, a in re.findall(r'([MLHVlhvZ])([^MLHVlhvZ]*)', d):
        n = list(map(float, re.findall(r'-?[\d.]+', a)))
        if c == 'Z': out[-1][1] = 1; continue
        if c in 'ML': P = list(zip(n[::2], n[1::2]))
        elif c == 'l': P = [(x + n[0], y + n[1])]
        else: P = [(n[0] if c == 'H' else x + n[0] if c == 'h' else x, n[0] if c == 'V' else y + n[0] if c == 'v' else y)]
        if c == 'M': out.append([[], 0])
        out[-1][0].extend(P); x, y = P[-1]
    for r in out:
        if r[1] or (len(r[0]) > 3 and r[0][0] == r[0][-1]):
            r[1] = 1; r[0] = r[0][:-1] if r[0][0] == r[0][-1] else r[0]
    return [r for r in out if len(r[0]) > 1]
X = lambda M, p: [round((M[0] + p[0] * M[2] - vx) * K, 2), round((M[1] + p[1] * M[2] - vy) * K, 2)]
def item(e, M, rot):
    n = tag(e); g = lambda k, d=0: float(e.get(k, d)); st = e.get('stroke') if e.get('stroke', 'none') != 'none' else None; fl = e.get('fill', '#000000'); fl = None if fl == 'none' else fl
    o = dict(fill=fl, stroke=st, w=g('stroke-width', 1) * M[2] * K, dash=[float(v) * M[2] * K for v in e.get('stroke-dasharray', '').split()], cap=e.get('stroke-linecap', 'butt'), join=e.get('stroke-linejoin', 'miter'))
    if n == 'path':
        rs = rings(e.get('d') or ''); o.update(kind='shape', rings=[dict(p=[X(M, p) for p in r], closed=c) for r, c in rs])
        if not e.get('fill') and st: o['fill'] = None
        return o if rs else None
    if n == 'circle': return dict(o, kind='circle', c=X(M, (g('cx'), g('cy'))), r=g('r') * M[2] * K)
    if n == 'rect':
        x, y, w, q = g('x'), g('y'), g('width'), g('height'); return dict(o, kind='shape', blur=50 * K if e.get('filter') else 0, rings=[dict(p=[X(M, p) for p in ((x, y), (x + w, y), (x + w, y + q), (x, y + q))], closed=1)])
    if n == 'text':
        p = (g('x'), g('y'))
        if rot: t, a, b = rot; c, s = math.cos(math.radians(t)), math.sin(math.radians(t)); p = (a + (p[0] - a) * c - (p[1] - b) * s, b + (p[0] - a) * s + (p[1] - b) * c)
        return dict(kind='text', text=e.text, at=X(M, p), size=g('font-size') * K, bold=g('font-weight', 400) > 500, fill=fl, align={'middle': 'center', 'end': 'right'}.get(e.get('text-anchor'), 'left'), rot=rot[0] if rot else 0)
def walk(e, M=(0, 0, 1), rot=None):                                                                                  # -> groups of items; paths drawn with one pen in one <g> are one shape
    out = []; tf = e.get('transform') or ''
    if 'rotate' in tf: rot = tuple(map(float, re.findall(r'-?[\d.]+', tf)))
    elif tf: a, b = map(float, re.search(r'translate\(([-\d.]+)[ ,]+([-\d.]+)\)', tf).groups()); k = float((re.search(r'scale\(([\d.]+)\)', tf) or [0, 1])[1]); M = (M[0] + a * M[2], M[1] + b * M[2], M[2] * k)
    for c in e:
        if tag(c) == 'g': out.append(walk(c, M, rot))
        elif tag(c) in ('path', 'circle', 'rect', 'text'):
            i = item(c, M, rot)
            if i is None: continue
            q = out[-1] if out and isinstance(out[-1], dict) else None
            if q and i['kind'] == q['kind'] == 'shape' and not i['fill'] and not q['fill'] and i['stroke'] == q['stroke'] and i['dash'] == q['dash'] and abs(i['w'] / q['w'] - 1) < .1: q['rings'] += i['rings']
            else: out.append(i)
    return [o[0] if isinstance(o, list) and len(o) == 1 else o for o in out if o]
flat = lambda t: [i for o in t for i in (flat(o) if isinstance(o, list) else [o])]
base = Polygon([X((0, 0, 1), p) for p in max(rings(next(e for e in root if e.get('id') == next(l['id'] for l in L if l['name'] == 'Base boundary')).find('.//{*}path').get('d')), key=lambda r: len(r[0]))[0]])
PM = 1000 * K / 1000                                                                                                 # px in a metre: 1 unit = 1 m at 1:10,000
town = lambda p: min(TOWN, key=lambda t: math.dist(X((0, 0, 1), TOWN[t]), p))
def split(it, n=10 ** 6):
    if len(it) <= n: return [it]
    a = max((0, 1), key=lambda a: max(c[a] for c, _ in it) - min(c[a] for c, _ in it)); it = sorted(it, key=lambda q: q[0][a]); return split(it[:len(it) // 2], n) + split(it[len(it) // 2:], n)
def share(i, what):                                                                                                  # one long path -> a few layers for each town
    by = {}
    for r in i['rings_']: by.setdefault(town(r[0]), []).append(r)
    res = []
    for t in TOWN:
        ps = split(by.get(t, [])); res += [dict(i, name='%s %s%s' % (t, what, ' %d' % (k + 1) if len(ps) > 1 else ''), rings=[q for _, rr in p for q in rr], rings_=None) for k, p in enumerate(ps) if p]
    return res
def houses(i):                                                                                                       # outer rings with their holes
    P = [Polygon(r['p']) if len(r['p']) > 2 else None for r in i['rings']]; ok = [k for k, p in enumerate(P) if p is not None and p.area > 0]; tr = STRtree([P[k] for k in ok]); dep = {}
    for k in ok:
        q = P[k].representative_point() if P[k].is_valid else Point(i['rings'][k]['p'][0]); dep[k] = [ok[j] for j in tr.query(q, 'within') if ok[j] != k and P[ok[j]].area > P[k].area]
    B = {k: [i['rings'][k]] for k in ok if len(dep[k]) % 2 == 0}
    for k in ok:
        if len(dep[k]) % 2: B[min(dep[k], key=lambda j: P[j].area)].append(dict(i['rings'][k], hole=1))
    return [((P[k].centroid.x, P[k].centroid.y), v, P[k].distance(base)) for k, v in B.items()]
top, n1 = [], 0; F = {'1': 'The towns', '2': 'Our plan', '3': 'Streets and trains', '4': 'Streets and trains', '5': 'Words'}
SING = {'Homes': 'Homes', 'Fields': 'Field', 'Labs': 'Lab', 'Offices, shops below': 'Offices', 'Gardens and green walks': 'Garden', 'Cross streets': 'Cross street', 'Green walks': 'Green walk', 'Train stops': 'Stop'}
for l in L:
    t = walk(next(e for e in root if e.get('id') == l['id'])); nm = l['name']; ch = []
    if not t: continue
    if nm in ('Buildings', 'Houses 2040'):
        i = flat(t)[0]; H = houses(i); lone = [q for q in H if nm != 'Buildings' or q[2] < NEAR * PM]; far = [(q[0], q[1]) for q in H if q not in lone] if nm == 'Buildings' else []
        if far: ch += [dict(name='Farther buildings, by town', closed=1, children=share(dict(i, rings_=far), 'buildings'))]
        by = {}
        for q in sorted(lone, key=lambda q: (q[0][1] // 150, q[0][0])): by.setdefault(town(q[0]), []).append(q)
        for tw, qs in by.items(): ch.append(dict(name='%s, one by one' % tw if nm == 'Buildings' else tw, closed=1, children=[dict(i, name='%s %03d' % ('Building' if nm == 'Buildings' else 'House', k + 1), rings=q[1]) for k, q in enumerate(qs)]))
        n1 += len(lone)
    elif nm in ('Small streets', 'Main roads'): i = flat(t)[0]; ch = share(dict(i, rings_=[(r['p'][0], [r]) for r in i['rings']]), nm.lower())
    else:
        for i in flat(t):                                                                                            # areas are whole: no hole where another layer lies on top
            if '--bubbles' not in sys.argv and i['kind'] == 'shape' and i['fill'] and len(i['rings']) > 1: q = [Polygon(r['p']) for r in i['rings']]; i['rings'] = [r for r, z in zip(i['rings'], q) if not any(o is not z and o.contains(z.representative_point()) and o.area > z.area for o in q)]
        if nm == 'Fields' and '--bubbles' not in sys.argv: t = [dict(flat(t)[0], rings=[dict(p=[list(q) for q in base.exterior.coords][:-1], closed=1)])]           # the fields lie under the whole base: moving a piece shows field, not white
        if nm == 'Key':                                                                                              # one layer for each line of the key
            rows = {}
            for i in flat(t):
                if i.get('blur'): bl = i; continue
                y = i['at'][1] if i['kind'] == 'text' else sum(q[1] for q in i['rings'][0]['p']) / len(i['rings'][0]['p']) + 12; x = i['at'][0] if i['kind'] == 'text' else i['rings'][0]['p'][0][0]; rows.setdefault((x > 1150, round(y / 14)), []).append(i)
            R = []
            for (c, y), v in sorted(rows.items()):
                if R and R[-1][0] == c and y - R[-1][1] <= 2: R[-1][2].extend(v)
                else: R.append([c, y, list(v)])
            t = [bl] + [dict(kind='many', items=v) for c, y, v in R]
        elif nm.startswith(('Metro', 'New metro')): t = [dict(kind='many', items=[i for i in flat(t) if i['kind'] != 'circle'])] + [i for i in flat(t) if i['kind'] == 'circle']
        else: t = [dict(kind='many', items=flat(o)) if isinstance(o, list) and len(flat(o)) > 1 else o for o in (t[0] if len(t) == 1 and isinstance(t[0], list) and nm != 'Main street' and not ('--bubbles' in sys.argv and l['folder'][0] == '2') else t)]
        k = 0; s = SING.get(nm, nm)
        def name(i, k, many):
            if l.get('names') and len(l['names']) == len(t): return l['names'][k - 1]                                  # real street names, when the map gives them
            if nm == 'Key' and i['kind'] == 'many': return next(q['text'] for q in i['items'] if q['kind'] == 'text')
            if i['kind'] == 'text': return i['text']
            if i.get('blur'): return 'White behind the key'
            if nm == 'Key': return 'Sign'
            if nm.startswith(('Metro', 'New metro')): return 'Stop' if i['kind'] == 'circle' else 'White edge' if i.get('stroke') == '#fff' else 'Line'
            return '%s %d' % (s, k) if many else s
        for o in t:
            k += 1
            if isinstance(o, list): ch.append(dict(name='Line and its white edge' if nm.startswith(('Metro', 'New metro')) else name(flat(o)[0], k, len(t) > 1), children=[dict(i, name=name(i, k, len(t) > 1) + (', head' if j else '') if nm not in ('Key',) and not nm.startswith(('Metro', 'New metro')) else name(i, k, 1)) for j, i in enumerate(flat(o))]))
            else: ch.append(dict(o, name=name(o, k, len(t) > 1)))
    if not top or top[-1]['name'] != F[l['folder'][0]]: top.append(dict(name=F[l['folder'][0]], children=[]))
    top[-1]['children'].append(ch[0] | {'name': nm} if len(ch) == 1 and 'children' not in ch[0] else dict(name=nm, closed=1, children=ch))
cnt = lambda c: sum(cnt(q['children']) + 1 if 'children' in q else 1 for q in c); print('layers and folders', cnt(top), 'single buildings', n1)
json.dump(dict(W=round(VW * K), H=round(VH * K), dpi=DPI, top=top), open(D + '/psd.json', 'w'))
