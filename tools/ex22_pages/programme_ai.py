"""Unit 03: skeleton_programme.html as an Illustrator file (AI 8 text format, as present_layers.py: real layers, every line live, words as outlines) and as an SVG with live words.
usage: FONT_DIR=<dir> programme_ai.py <dir with skeleton_programme.html and layers.json>"""
import os, re, sys, json, math
from lxml import etree
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from shapely.geometry import Polygon, Point, LineString
from shapely.prepared import prep
D = sys.argv[1]; L = json.load(open(D + '/layers.json')); h = open(D + '/skeleton_programme.html').read()
root = etree.fromstring(re.sub(r'\sclass="off"', '', h[h.index('<svg'):h.index('</svg>') + 6]).replace('stroke-linejoin="round" stroke-linecap="round" stroke-linejoin="round"', 'stroke-linejoin="round" stroke-linecap="round"').encode()); vx, vy, VW, VH = map(float, root.get('viewBox').split())
K = 841 / 25.4 * 72 / VW; PW, PH = VW * K, VH * K; tag = lambda e: etree.QName(e).localname if isinstance(e.tag, str) else ''
_p = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'present_layers.py')).read(); exec(_p[_p.index('def cmyk(c):'):_p.index('def ai_ring(')]); PROLOG = re.search(r'PROLOG = r"""(.*?)"""', _p, re.S).group(1)
PROLOG = PROLOG[:PROLOG.index('/f { closepath')] + """/C { curveto } bind def /op 0 def /pt { /op exch def cmp { closepath } { closepath vis { op 2 ne { op 1 eq { gsave ff grestore } { ff } ifelse } if op 0 ne { ss } if } if } ifelse } bind def
/f { 0 pt } bind def /b { 1 pt } bind def /s { 2 pt } bind def /S { vis { ss } if } bind def
/*u { /cmp true def newpath } bind def /*U { /cmp false def vis { op 1 eq { gsave ff grestore ss } { ff } ifelse } if } bind def"""
hx = lambda c: tuple(int((c[1:] if len(c) == 7 else ''.join(x * 2 for x in c[1:]))[i:i + 2], 16) / 255 for i in (0, 2, 4)); hatch = {}
def subs(d):                                                                                                        # path data: straight lines only
    out, c, st, t, i, op = [], (0, 0), (0, 0), re.findall(r'[MLHVZmlhvz]|-?[\d.]+', d), 0, ''
    while i < len(t):
        if t[i].isalpha(): op = t[i]; i += 1
        if op in 'Zz': out[-1][1] = True; c = st; continue
        if op in 'MmLl': x, y = float(t[i]), float(t[i + 1]); i += 2; c = (x, y) if op.isupper() else (c[0] + x, c[1] + y)
        elif op in 'Hh': c = (float(t[i]) + (0 if op == 'H' else c[0]), c[1]); i += 1
        else: c = (c[0], float(t[i]) + (0 if op == 'V' else c[1])); i += 1
        if op in 'Mm': out.append([[c], False]); st = c; op = 'L' if op == 'M' else 'l'
        else:
            if out[-1][1]: out.append([[st], False])
            out[-1][0].append(c)
    return out
F = {w: TTFont('%s/IBMPlexSans-%s.ttf' % (os.environ['FONT_DIR'], n)) for w, n in ((400, 'Regular'), (600, 'SemiBold'))}
def glyphs(s, w, size, x, y, anchor, sp):                                                                           # one list of contours per letter, svg units
    f = F[w]; cm, gs, u = f.getBestCmap(), f.getGlyphSet(), size / f['head'].unitsPerEm; adv = [gs[cm[ord(c)]].width * u + sp for c in s]; x -= sum(adv) / 2 if anchor == 'middle' else sum(adv) if anchor == 'end' else 0; res = []
    for c, a in zip(s, adv):
        pen = DecomposingRecordingPen(gs); gs[cm[ord(c)]].draw(pen); q = lambda p: (x + p[0] * u, y - p[1] * u); cs = []
        for o, p in pen.value:
            if o == 'moveTo': cs.append([('m', q(p[0]))]); cur = p[0]
            elif o == 'lineTo': cs[-1].append(('L', q(p[0]))); cur = p[0]
            elif o == 'curveTo': cs[-1].append(('C', *map(q, p))); cur = p[-1]
            elif o == 'qCurveTo':
                if p[-1] is None: p = [*p[:-1], ((p[-2][0] + p[0][0]) / 2, (p[-2][1] + p[0][1]) / 2)]; cur = p[-1]; cs.append([('m', q(cur))])
                off = list(p[:-1]); on = [((a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2) for a_, b_ in zip(off, off[1:])] + [p[-1]]
                for m, e in zip(off, on): cs[-1].append(('C', q((cur[0] + 2 / 3 * (m[0] - cur[0]), cur[1] + 2 / 3 * (m[1] - cur[1]))), q((e[0] + 2 / 3 * (m[0] - e[0]), e[1] + 2 / 3 * (m[1] - e[1]))), q(e))); cur = e
        for q_ in cs:
            if math.dist(q_[0][1], q_[-1][-1]) > 1e-6: q_.append(('L', q_[0][1]))
        if cs: res.append(cs)
        x += a
    return res
ROT = []
def turn(p):
    if not ROT: return p
    t, x, y = ROT[-1]; c, s_ = math.cos(math.radians(t)), math.sin(math.radians(t)); return x + (p[0] - x) * c - (p[1] - y) * s_, y + (p[0] - x) * s_ + (p[1] - y) * c
def draw(e, M, S):                                                                                              # closed shapes end on their first point: Illustrator bends the corner otherwise
    n = tag(e); tf = e.get('transform')
    if tf and tf.startswith('rotate') and n == 'g': ROT.append(tuple(map(float, re.findall(r'-?[\d.]+', tf)))); [draw(c, M, S) for c in e]; ROT.pop(); return      # a turned label
    if tf: a, b = map(float, re.search(r'translate\(([-\d.]+)[ ,]+([-\d.]+)\)', tf).groups()); k = float((re.search(r'scale\(([\d.]+)\)', tf) or [0, 1])[1]); M = (M[0] + a * M[2], M[1] + b * M[2], M[2] * k)
    if n == 'defs':
        for p in e: hatch[p.get('id')] = p[-1].get('fill')
        return
    if n in ('g', 'svg'): top = e.getparent() is root; S += [] if top else ['u']; [draw(c, M, S) for c in e]; S += [] if top else ['U']; return      # a line, its white edge and its head are one group
    if n not in ('path', 'circle', 'rect', 'text'): return
    P = lambda p: (lambda p: ((M[0] + p[0] * M[2] - vx) * K, PH - (M[1] + p[1] * M[2] - vy) * K))(turn(p)); at = {**dict(e.attrib), **dict(q.split(':') for q in (e.get('style') or '').split(';') if ':' in q)}; g = lambda k, d=0: float(at.get(k, d))
    fl, st = at.get('fill', '#000'), at.get('stroke', 'none'); hat = re.match(r'url\(#(h\d)\)', fl); hc = hatch[hat[1]] if hat else None
    if hat: c = hx(hc); fl = '#%02x%02x%02x' % tuple(round(255 * (.35 * v + .65)) for v in c)
    if n == 'path' and at.get('fill') is None: fl = 'none'                                                          # the key's lines
    pen = (cmyk(hx(st)) + ' K', '%d J %d j %.3f w 4 M [%s]0 d' % ({'round': 1}.get(at.get('stroke-linecap'), 0), {'round': 1}.get(at.get('stroke-linejoin'), 0), g('stroke-width', 1) * M[2] * K, ' '.join('%.3f' % (float(v) * M[2] * K) for v in at.get('stroke-dasharray', '').split()))) if st != 'none' else ()
    fc = (cmyk(hx(fl)) + ' k',) if fl != 'none' else (); op = 'b' if fc and pen else 'f' if fc else 's'; pt = lambda p: '%.3f %.3f' % P(p); ring = lambda r, o: ['%s m' % pt(r[0])] + ['%s L' % pt(q) for q in r[1:] + ([r[0]] if o != 'S' and r[0] != r[-1] else [])] + [o]; S += ['u', *fc, *pen]
    if n == 'circle':
        x, y, r = g('cx'), g('cy'), g('r'); k = r * .5523; S += ['%s m' % pt((x + r, y))] + [' '.join(map(pt, q)) + ' C' for q in (((x + r, y + k), (x + k, y + r), (x, y + r)), ((x - k, y + r), (x - r, y + k), (x - r, y)), ((x - r, y - k), (x - k, y - r), (x, y - r)), ((x + k, y - r), (x + r, y - k), (x + r, y)))] + [op]
    elif n == 'rect': x, y, w, h_ = g('x'), g('y'), g('width'), g('height'); S += ring([(x, y), (x + w, y), (x + w, y + h_), (x, y + h_)], op)
    elif n == 'text':
        ls = glyphs(e.text, int(g('font-weight', 400)), g('font-size'), g('x'), g('y'), at.get('text-anchor'), g('letter-spacing')); S.pop() if pen else 0
        for halo in ((1, 0) if pen else (0,)):
            S += ['u'] + (list(pen) if halo else [])
            for cs in ls: S += (['*u'] if len(cs) > 1 else []) + [' '.join(map(pt, q[1:])) + ' ' + q[0] if q else ('b' if halo else 'f') for c in cs for q in [*c, None]] + (['*U'] if len(cs) > 1 else [])
            S.append('U')
    else:
        rs = subs(at['d'])
        if not fc:
            for r, cl in rs:
                if len(r) > 1: S += ring(r, 's' if cl else 'S')
        else:
            pol = []
            for r, _ in rs:
                r = r[:-1] if len(r) > 1 and r[0] == r[-1] else r
                if len(r) < 3: continue
                if pol and pol[-1][1].contains(Point(r[0])) and Polygon(r).area < pol[-1][2]: pol[-1][0].append(r)
                else: q = Polygon(r).buffer(0); pol.append([[r], prep(q), q.area])
            ccw = lambda r: sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:] + r[:1])) > 0
            for q, *_ in pol: q = [r if ccw(r) == (i == 0) else r[::-1] for i, r in enumerate(q)]; S += (['*u'] if len(q) > 1 else []) + [z for r in q for z in ring(r, op)] + (['*U'] if len(q) > 1 else [])
            if hat:                                                                                                   # the stripes as real lines
                S += ['u', cmyk(hx(hc)) + ' K', '0 J 0 j %.3f w 4 M []0 d' % (11 * K)]
                for q, *_ in pol:
                    A = Polygon(q[0], q[1:]).buffer(0); x0, y0, x1, y1 = A.bounds; w = x1 - x0 + y1 - y0
                    for i in range(int(w // 48.1) + 1): z = LineString([(x0 - (y1 - y0) + i * 48.1, y1), (x0 + i * 48.1, y0)]).intersection(A); S += [s for l in getattr(z, 'geoms', [z]) if l.geom_type == 'LineString' and l.length > 1 for s in ring(list(l.coords), 'S')]
                S.append('U')
    S.append('U')
grp = {e.get('id'): e for e in root if tag(e) == 'g'}; body = []; PRE = {'0': 'Town plans', '1': 'Towns', '2': 'Plan', '3': 'Skeleton', '4': 'Words'}; pre = lambda l: l['folder'][2:].replace(',', '') if any(q['folder'][0] == '5' for q in L) else PRE[l['folder'][0]]
for e in root.iter():
    if tag(e) == 'rect' and e.get('filter'): del e.attrib['filter']; e.set('height', '1830')                         # no blur in Illustrator 8
for i, l in enumerate(L):
    S = ['%AI5_BeginLayer', '%d 1 1 1 0 0 %d %d %d %d Lb' % (l['on'], i % 27, (79, 200, 60)[i % 3], (128, 60, 160)[i % 3], (255, 60, 80)[i % 3]), '(%s) Ln' % ('%s - %s' % (pre(l), l['name'].replace('é', 'e'))), '0 A', '0 R']; draw(grp[l['id']], (0, 0, 1), S); body.append('\r'.join(S + ['LB', '%AI5_EndLayer--']))
head = ['%!PS-Adobe-3.0 ', '%%Creator: Adobe Illustrator(R) 8.0', '%%AI8_CreatorVersion: 8.0', '%%For: ()', '%%Title: (programme_skeleton.ai)', '%%CreationDate: (12/26/2026) (12:00)', '%%%%BoundingBox: 0 0 %d %d' % (round(PW + .5), round(PH + .5)), '%%%%HiResBoundingBox: 0 0 %.4f %.4f' % (PW, PH),
        '%%DocumentProcessColors: Cyan Magenta Yellow Black', '%AI5_FileFormat 4.0', '%AI3_ColorUsage: Color', '%AI7_ImageSettings: 0', '%%AI3_TemplateBox: %.2f %.2f %.2f %.2f' % (PW / 2, PH / 2, PW / 2, PH / 2), '%%AI3_TileBox: 0 0 %d %d' % (PW, PH), '%AI3_DocumentPreview: None', '%%AI5_ArtSize: %.4f %.4f' % (PW, PH),
        '%AI5_RulerUnits: 1', '%AI5_ArtFlags: 0 0 0 1 0 0 1 0 0', '%AI5_TargetResolution: 800', '%%AI5_NumLayers: %d' % len(L), '%%PageOrigin:0 0', '%%EndComments', '%%BeginProlog', PROLOG.replace('\n', '\r'), '%%EndProlog', '%%BeginSetup', '%%EndSetup']
open(D + '/programme_skeleton.ai', 'w', newline='', encoding='ascii').write('\r'.join(head + body + ['showpage', '%%Trailer', '%%EOF', '']))
# ---- SVG, words live: named groups, the halo is its own text under the word
for l in L:
    e = grp[l['id']]; e.set('id', re.sub(r'[^A-Za-z0-9]+', '_', '%s %s' % (pre(l), l['name'])).strip('_'))
    if not l['on']: e.set('display', 'none')
for t in list(root.iter('{http://www.w3.org/2000/svg}text')):
    t.set('font-family', 'IBM Plex Sans')
    if t.get('paint-order'):
        c = etree.fromstring(etree.tostring(t)); c.tail = None; [t.attrib.pop(k, None) for k in ('stroke', 'stroke-width', 'paint-order', 'stroke-linejoin')]; c.attrib.pop('paint-order'); t.addprevious(c)
root.set('width', '841mm'); root.set('height', '594mm'); etree.ElementTree(root).write(D + '/programme_skeleton.svg', encoding='utf-8', xml_declaration=True); print(len(L), 'layers', os.path.getsize(D + '/programme_skeleton.ai') // 1024, 'KB')
