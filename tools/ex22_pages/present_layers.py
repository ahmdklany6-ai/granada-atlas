"""Exercise 2.2 · the PRESENT STATE around the Armilla air base as a clean layered base to draw on (owner, 22 Dec 2026: "give it
to me clean, as it is today; an Illustrator and a Photoshop file with a layer for streets, river, base boundary, train route,
stations"). A1 landscape at 1:10,000, EPSG:25830, north up. No words, no proposal.

Writes armilla_present.ai (Illustrator 8 text format: real layers, every line live; it carries a small PostScript prolog so
Ghostscript can draw it as a check), .svg (same layers), .psd (300 dpi, same layers) and a flat .png.
Streets, water, buildings, metro: OpenStreetMap; the runway: zones_alt1.json. The metro extension is mapped in OSM while under
construction: only its terminus is mapped, so no stops are drawn between Armilla and Las Gabias.

usage: python3 tools/ex22_pages/present_layers.py <zones_alt1.json> <out dir>        (needs psd_tools, cairosvg)
Not part of the site or of the tests."""
import os, sys, json, glob
from concurrent.futures import ProcessPoolExecutor
from shapely.geometry import shape, box, Point, LineString, Polygon
from shapely.geometry.polygon import orient
from shapely.ops import transform, linemerge
from pyproj import Transformer
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); VEC = os.path.join(ROOT, 'data', 'vec')
ZONES, OUT = sys.argv[1:3]
T = Transformer.from_crs(4326, 25830, always_xy=True).transform
WM, HM, SC = 8410, 5940, 10000                                 # metres on the ground: A1 at 1:10,000
FR = box(442200 - WM / 2, 4109400 - HM / 2, 442200 + WM / 2, 4109400 + HM / 2)
K = 1000 / SC * 72 / 25.4                                       # points per metre
PW, PH, DPI = WM * K, HM * K, 300
X0, Y0 = FR.bounds[:2]


def load(fn): return [(f['properties'], transform(T, shape(f['geometry']))) for f in json.load(open(fn))['features']]


def tiles(kind):
    seen = set()
    for fn in glob.glob(os.path.join(VEC, kind, '*_*.json')):
        tx, ty = map(int, os.path.basename(fn)[:-5].split('_'))
        if not box(tx * 1000, ty * 1000, tx * 1000 + 1000, ty * 1000 + 1000).buffer(1000).intersects(FR): continue
        for p, g in load(fn):
            key = g.wkb
            if key in seen or not g.intersects(FR): continue
            seen.add(key); yield p, g


def lines(gs):
    """clipped to the sheet, pieces joined end to end"""
    out = []
    for g in gs:
        g = g.intersection(FR); out += [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'LineString' and q.length > .5]
    if not out: return []
    m = linemerge(out); return [q.simplify(.4) for q in getattr(m, 'geoms', [m])]


def polys(g):
    g = g.buffer(0).intersection(FR); return [orient(q.simplify(.3)) for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and q.area > 4]


STREET = list(tiles('streets'))
hw = lambda *k: [g for p, g in STREET if p.get('hw') in k]
WATER = load(os.path.join(VEC, 'water.json'))
RIVER_NM = ('Río Dílar', 'Río Genil', 'Río. Genil', 'Río Monachil')
isriver = lambda p: p.get('ww') == 'river' or (p.get('nm') in RIVER_NM and p.get('ww') != 'weir')
BASE = [g for p, g in load(os.path.join(VEC, 'base_edge.json')) if p['k'] == 'base'][0]
RWY = shape(json.load(open(ZONES))['runway'])
L1 = json.load(open(os.path.join(ROOT, 'data/ex21/metro_l1.json')))
SM = load(os.path.join(VEC, 'south_metro.json'))
NOW = [transform(T, LineString(r)) for r in L1['lines']]
EXT = [g for p, g in SM if p['k'] == 'track']
STOPS = [transform(T, Point(s['lonlat'])) for s in L1['stops']]
STOPS = [q for q in STOPS if FR.contains(q)]
TERM = [g for p, g in SM if p['k'] == 'terminus']

GREY, RED, WBLUE, INK = (.74, .76, .77), (.6, .169, .165), (.45, .64, .72), (.16, .16, .16)
MAINW = {'motorway': 2.8, 'trunk': 2.4, 'primary': 1.9, 'secondary': 1.5, 'tertiary': 1.1}
# (name, visible, [(geometries, fill, stroke, width pt, dash)]) — bottom first
LAYERS = [
    ('Buildings', 1, [([q for _, g in tiles('buildings') for q in polys(g)], (.91, .91, .9), None, 0, ())]),
    ('Streams and canals', 0, [(lines([g for p, g in WATER if p.get('ww') in ('stream', 'canal', 'ditch', 'drain') and not isriver(p)]), None, WBLUE, .5, ())]),
    ('River', 1, [(lines([g for p, g in WATER if isriver(p)]), None, WBLUE, 3.4, ())]),
    ('Paths', 0, [(lines(hw('footway', 'path', 'track', 'cycleway', 'pedestrian', 'steps')), None, GREY, .3, ())]),
    ('Small streets', 1, [(lines(hw('residential', 'living_street', 'unclassified', 'service')), None, GREY, .5, ())]),
    ('Main streets', 1, [(lines(hw(k)), None, GREY, w, ()) for k, w in reversed(MAINW.items())] +
                        [(lines(hw(*[k + '_link' for k in MAINW])), None, GREY, 1, ())]),
    ('Runway', 1, [(polys(RWY if RWY.geom_type == 'Polygon' else RWY.buffer(24, cap_style=2)), (.87, .87, .86), None, 0, ())]),
    ('Base boundary', 1, [(polys(BASE), None, INK, 1.8, (9, 5))]),
    ('Metro - under construction', 1, [(lines(EXT), None, RED, 3, (8, 6))]),
    ('Metro - today', 1, [(lines(NOW), None, RED, 3, ())]),
    ('Stations', 1, [([q.buffer(6.2 / K, 32) for q in STOPS], (1, 1, 1), RED, 3, ()), ([q.buffer(5 / K, 32) for q in TERM], (1, 1, 1), RED, 1.6, ())]),
]
xy = lambda c: ((c[0] - X0) * K, (c[1] - Y0) * K)


# ---------------------------------------------------------------- Illustrator 8 text format
def cmyk(c):
    k = 1 - max(c); return '%.3f %.3f %.3f %.3f' % (*[(1 - v - k) / (1 - k) for v in c], k)


def ai_ring(r, op, closed):
    p = [xy(c) for c in r.coords]
    if closed: p = p[:-1] + p[:1]
    s = ['%.3f %.3f m' % p[0]] + ['%.3f %.3f L' % q for q in p[1:]]
    return '\r'.join(s + [op])


def ai_layer(i, name, vis, parts):
    s = ['%AI5_BeginLayer', '%d 1 1 1 0 0 %d %s Lb' % (vis, i % 27, ' '.join(str(int(255 * v)) for v in ((parts[0][2] or parts[0][1])))), '(%s) Ln' % name, '0 A', '0 R']
    for gs, fill, stroke, w, dash in parts:
        s.append('u')                                          # one group per kind, so a kind can be picked at once
        if fill: s.append(cmyk(fill) + ' k')
        if stroke: s += [cmyk(stroke) + ' K', '1 J 1 j %.2f w 4 M [%s]0 d' % (w, ' '.join(map(str, dash)))]
        for g in gs:
            if g.geom_type == 'LineString': s.append(ai_ring(g, 'S', False)); continue
            op = 'b' if fill and stroke else 'f' if fill else 's'
            if g.interiors: s += ['*u'] + [ai_ring(r, op, True) for r in [g.exterior] + list(g.interiors)] + ['*U']
            else: s.append(ai_ring(g.exterior, op, True))
        s.append('U')
    return '\r'.join(s + ['LB', '%AI5_EndLayer--'])


PROLOG = r"""/pj { } def /cmp false def /FC [0 0 0 1] def /SC [0 0 0 1] def
/m { cmp { } { newpath } ifelse moveto } bind def /L { lineto } bind def /l /L load def
/k { 4 array astore /FC exch def } bind def /K { 4 array astore /SC exch def } bind def
/w { setlinewidth } bind def /J { setlinecap } bind def /j { setlinejoin } bind def /M { setmiterlimit } bind def /d { setdash } bind def
/A { pop } bind def /R { pop } bind def /u { } def /U { } def
/ff { FC aload pop setcmykcolor fill } bind def /ss { SC aload pop setcmykcolor stroke } bind def
/vis true def /Lb { 9 { pop } repeat 1 eq /vis exch def } bind def /Ln { pop } bind def /LB { } def
/f { closepath cmp { } { vis { ff } if } ifelse } bind def
/s { closepath vis { ss } if } bind def /S { vis { ss } if } bind def
/b { closepath vis { gsave ff grestore ss } if } bind def
/*u { /cmp true def newpath } bind def /*U { /cmp false def vis { ff } if } bind def"""


def write_ai(fn):
    head = ['%!PS-Adobe-3.0 ', '%%Creator: Adobe Illustrator(R) 8.0', '%%AI8_CreatorVersion: 8.0', '%%For: ()', '%%Title: (armilla_present.ai)', '%%CreationDate: (12/22/2026) (12:00)',
            '%%%%BoundingBox: 0 0 %d %d' % (round(PW + .5), round(PH + .5)), '%%%%HiResBoundingBox: 0 0 %.4f %.4f' % (PW, PH),
            '%%DocumentProcessColors: Cyan Magenta Yellow Black', '%AI5_FileFormat 4.0', '%AI3_ColorUsage: Color', '%AI7_ImageSettings: 0',
            '%%AI3_TemplateBox: %.2f %.2f %.2f %.2f' % (PW / 2, PH / 2, PW / 2, PH / 2), '%%AI3_TileBox: 0 0 %d %d' % (PW, PH), '%AI3_DocumentPreview: None',
            '%%AI5_ArtSize: %.4f %.4f' % (PW, PH), '%AI5_RulerUnits: 1', '%AI5_ArtFlags: 0 0 0 1 0 0 1 0 0', '%AI5_TargetResolution: 800', '%%AI5_NumLayers: %d' % len(LAYERS),
            '%%PageOrigin:0 0', '%%EndComments', '%%BeginProlog', PROLOG.replace('\n', '\r'), '%%EndProlog', '%%BeginSetup', '%%EndSetup']
    body = [ai_layer(i, *l) for i, l in enumerate(LAYERS)]
    tail = ['showpage', '%%Trailer', '%%EOF', '']
    open(fn, 'w', newline='').write('\r'.join(head + body + tail))


# ---------------------------------------------------------------- SVG, PSD
def d_of(g):
    f = lambda r, z: 'M' + 'L'.join('%.2f,%.2f' % (x, PH - y) for x, y in map(xy, r.coords)) + z
    return f(g, '') if g.geom_type == 'LineString' else ''.join(f(r, 'Z') for r in [g.exterior] + list(g.interiors))


def svg_layer(name, vis, parts, force=False):
    h = lambda c: 'none' if c is None else '#%02X%02X%02X' % tuple(round(255 * v) for v in c)
    s = '<g id="%s"%s>' % (name.replace(' - ', '_').replace(' ', '_'), '' if vis or force else ' display="none"')
    for gs, fill, stroke, w, dash in parts:
        s += '<g fill="%s" fill-rule="evenodd" stroke="%s" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round"%s>' % (
            h(fill), h(stroke), w, ' stroke-dasharray="%s"' % ' '.join(map(str, dash)) if dash else '')
        s += '\n'.join('<path d="%s"/>' % d_of(g) for g in gs) + '</g>'
    return s + '</g>'


HEAD = '<svg xmlns="http://www.w3.org/2000/svg" width="841mm" height="594mm" viewBox="0 0 %.3f %.3f">' % (PW, PH)


def raster(i):
    import cairosvg
    from PIL import Image
    fn = os.path.join(OUT, 'layer_%02d.png' % i); n, v, p = LAYERS[i]
    cairosvg.svg2png((HEAD + svg_layer(n, v, p, True) + '</svg>').encode(), write_to=fn, output_width=round(841 / 25.4 * DPI), output_height=round(594 / 25.4 * DPI), unsafe=True)
    return fn


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); o = lambda s: os.path.join(OUT, 'armilla_present.' + s)
    for n, v, p in LAYERS: print('%-28s %s %d shapes' % (n, 'on ' if v else 'off', sum(len(q[0]) for q in p)))
    write_ai(o('ai'))
    open(o('svg'), 'w').write(HEAD + ''.join(svg_layer(*l) for l in LAYERS) + '</svg>')
    from PIL import Image
    from psd_tools import PSDImage
    from psd_tools.api.layers import PixelLayer
    from psd_tools.constants import Compression
    Image.MAX_IMAGE_PIXELS = None
    with ProcessPoolExecutor(4) as ex: fns = list(ex.map(raster, range(len(LAYERS))))
    size = Image.open(fns[0]).size; psd = PSDImage.new('RGB', size, color=(255, 255, 255)); flat = Image.new('RGBA', size, 'white')
    psd.append(PixelLayer.frompil(Image.new('RGBA', size, 'white'), psd, 'White background', 0, 0, Compression.RLE))
    for fn, (n, v, p) in zip(fns, LAYERS):
        im = Image.open(fn).convert('RGBA'); bb = im.getbbox()
        cols = {c for q in p for c in q[1:3] if c}
        if len(cols) == 1:                                      # one flat colour: crisp edges when recoloured, and a small file
            a = im.getchannel('A'); im = Image.new('RGBA', size, tuple(round(255 * v) for v in cols.pop())); im.putalpha(a)
        if v: flat.alpha_composite(im)
        l = PixelLayer.frompil(im.crop(bb), psd, n, bb[1], bb[0], Compression.RLE); l.visible = bool(v); psd.append(l)
    flat.convert('RGB').save(o('png'), dpi=(DPI, DPI))
    from psd_tools.constants import Resource
    from psd_tools.psd.image_data import ImageData
    from psd_tools.psd.image_resources import ImageResource, ResoulutionInfo
    psd.image_resources[Resource.RESOLUTION_INFO] = ImageResource(key=Resource.RESOLUTION_INFO, data=ResoulutionInfo(DPI << 16, 1, 2, DPI << 16, 1, 2).tobytes())
    idata = ImageData(Compression.RLE); idata.set_data([c.tobytes() for c in flat.convert('RGB').split()], psd._record.header)
    psd._record.image_data = idata
    with open(o('psd'), 'wb') as f: psd._record.write(f)         # save() would redraw the preview, uncompressed
