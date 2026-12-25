"""The pictures of the folded sheet, cut to the size they are printed (300 dpi) into <package>/Links.
python3 folded_links.py <images of the InDesign presentation> <L03..L13.html of one_by_one.py> <svg folder of sheet_maps.py> <package>
Pictures and outputs stay outside the repo."""
import json, os, re, shutil, subprocess, sys
from PIL import Image, ImageOps
Image.MAX_IMAGE_PIXELS = None
IMG, SEQ, SVG, PK = [os.path.abspath(a) for a in sys.argv[1:5]]; L, V = PK + '/Links', PK + '/Maps_svg'
os.makedirs(L, exist_ok=True); os.makedirs(V, exist_ok=True); RED = '#992B2A'
def flat(n): im = Image.open(f'{IMG}/{n}').convert('RGBA'); b = Image.new('RGBA', im.size, 'white'); b.alpha_composite(im); return b.convert('RGB')
def save(im, out, mm):
    w = round(mm / 25.4 * 300); im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS) if im.width > w else im; im.save(f'{L}/{out}.jpg', quality=93, dpi=(72, 72))       # 72: the IDML places every picture by its pixels
sq = lambda cx, cy, r: (cx - r, cy - r, cx + r, cy + r)
for n, b, o, mm in [('3.png', sq(1420, 760, 730), '01_spain', 42), ('4.png', sq(1520, 800, 740), '01_province', 42), ('7.png', sq(1390, 760, 640), '01_city', 42), ('64.png', (640, 500, 2350, 1550), '03_people_move_south', 147),
        ('168.png', (330, 25, 1180, 875), '04_hangar', 32), ('164.png', (250, 40, 1190, 980), '04_from_the_air', 32), ('180.png', (150, 40, 1040, 930), '05_fence', 27), ('183.png', (250, 40, 1050, 840), '05_path', 27)] + [
        (n + '.png', sq(1470, 790, 640), '02_growth_' + y, 44) for n, y in (('39', '1932'), ('40', '1956'), ('41', '1975'), ('42', '1990'), ('43', '2000'), ('44', '2020'))]: save(flat(n).crop(b), o, mm)
m = flat('7.png'); m.paste(m.crop((1230, 900, 1590, 1010)), (1230, 715))                     # the plan without its own word
save(ImageOps.grayscale(m.crop((100, 60, 2860, 1560))).point(lambda v: 255 - round((255 - v) * .075)), 'background', 470)
g = ImageOps.invert(ImageOps.grayscale(m.crop((880, 60, 1254, 1588)))).point(lambda v: min(255, round(v * .75))); save(ImageOps.colorize(g, RED, '#4E1212'), 'cover', 78.4)
Image.open(f'{IMG}/escudo.png').convert('RGBA').save(L + '/crest.png', dpi=(72, 72))
# the long section without its small words: only the ground and what stands on it (4.4 mm above the ground line)
im = flat('189.png'); k = im.width / 2000; im = im.crop((round(55 * k), round(42 * k), round(1945 * k), round(150 * k))); px = im.load(); W, H = im.size; GR = (217, 214, 207); top = []
isg = lambda p: sum(abs(a - b) for a, b in zip(p, GR)) < 14
for x in range(W):
    y = H - 1
    while y > 0 and not isg(px[x, y]): y -= 1
    bot = y
    while y > 0 and isg(px[x, y]): y -= 1
    top.append((y, bot))
import statistics
T = [statistics.median(t for t, _ in top[max(0, x - 40):x + 41]) for x in range(W)]; B = round(statistics.median(b for _, b in top))
for x in range(W):
    for y in list(range(0, max(0, int(T[x] - 15)))) + list(range(B + 1, H)): px[x, y] = (255, 255, 255)
y0 = int(min(T)) - 30; im = im.crop((0, y0, W, B + 1)); im = im.resize((W * 2, im.height * 2), Image.LANCZOS); im.save(L + '/05_long_section.jpg', quality=94)
json.dump({'w': W, 'h': B + 1 - y0, 'top': [round(t - y0, 1) for t in T[::10]]}, open(L + '/05_long_section.json', 'w'))
# the redrawn maps, and the proposal in its own frame, without words on the small ones
def shot(jobs):
    js = """const {chromium}=require('playwright'),fs=require('fs');(async()=>{const b=await chromium.launch();await Promise.all(%s.map(async([f,o,w,h,z])=>{const p=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:z});
    await p.setContent('<style>*{margin:0}svg{display:block}</style>'+fs.readFileSync(f,'utf8'));await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:o,type:'jpeg',quality:94});await p.close()}));await b.close()})()""" % json.dumps(jobs)
    subprocess.run(['node', '-e', js], check=True)
jobs = []
for n, o in (('r1', '06_transport'), ('r2', '06_growth'), ('r3', '06_economy'), ('r4', '06_farmland'), ('r5', '06_flight_limits'), ('towns', '04_five_towns'), ('deadends', '05_dead_ends')):
    shutil.copy(f'{SVG}/{n}.svg', f'{V}/{o}.svg'); w, h = map(int, re.search(r'width="(\d+)" height="(\d+)"', open(f'{SVG}/{n}.svg').read(300)).groups()); jobs.append([f'{V}/{o}.svg', f'{L}/{o}.jpg', w, h, 1])
for n, o, vb, words in [(13, '07_all_together', '265 326 2994 2010', 1)] + [(n, '07_' + o, '1020 320 1520 1520', 0) for n, o in ((3, 'base_divided'), (4, 'new_train'), (6, 'river_park'), (7, 'walk_bike'), (11, 'new_streets'), (12, 'offices_shops'))]:
    t = open(f'{SEQ}/L{n:02d}.html', encoding='utf-8').read(); f = re.search('<style>(.*?)\\*\\{margin', t, re.S).group(1); s = t[t.index('<svg'):t.rindex('</svg>') + 6]; q, qh = (2681, 1800) if words else (620, 620)
    s = s.replace('width="4000" height="2250" viewBox="0 0 4000 2250"', f'width="{q}" height="{qh}" viewBox="{vb}"', 1); i = s.index('>') + 1; k = s.rfind('<rect x="50"'); s = (s[:k] if k > 0 else s[:-6]) + '</svg>'      # the key is live text on the sheet
    s = s[:i] + '<style>' + f + ('' if words else 'text{display:none}') + '</style>' + s[i:]; open(f'{V}/{o}.svg', 'w', encoding='utf-8').write(s); jobs.append([f'{V}/{o}.svg', f'{L}/{o}.jpg', q, qh, 1])
shot(jobs); print(len(os.listdir(L)), 'links')
