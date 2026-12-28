// Unit 03: the programme map of alternative 1 as separate pictures, one per row of its key (owner, 28 Dec 2026). Nothing is redrawn: the same map, the other layers pale, the key cut to the row.
// usage: node programme_one_by_one.js <skeleton_programme.html of skeleton_mixed.py> <out dir> [n/m: every m-th page from n]
const { chromium } = require('playwright'), [, , src, out, part = '0/1'] = process.argv, [k0, m0] = part.split('/').map(Number);
const PG = [ // file, layers in full, rows of the key [column, row], words on the map
  ['fields', [5], [[0, 0]], ['Fields']], ['gardens', [6], [[0, 1]], []], ['homes', [7], [[0, 2]], ['Homes#1']], ['homes_shops_below', [8, 14], [[0, 3]], ['Homes#0']], ['student_homes', [9, 15], [[0, 4]], ['Student homes']],
  ['offices_shops_below', [10, 16], [[0, 5]], ['Offices']], ['labs', [11], [[0, 6]], ['Labs']], ['old_base', [12], [[0, 7]], ['Old base']], ['university', [13], [[0, 8]], ['University']], ['river_park', [4, 18], [[0, 10], [1, 6]], []],
  ['main_street', [24], [[1, 0]], []], ['cross_streets', [22], [[1, 1]], []], ['green_walks', [23], [[1, 2]], []], ['new_train', [24, 25, 26, 27, 28], [[1, 3], [1, 0]], []], ['metro_today', [20], [[1, 4]], []], ['new_metro_line', [21], [[1, 5]], []], ['river', [18], [[1, 6]], []], ['base_boundary', [19], [[1, 7], [0, 9]], []]];
// skeleton_greenhouses.py has one layer more (Greenhouses) and one row more in the key
const names = JSON.parse(require('fs').readFileSync(require('path').join(require('path').dirname(src), 'layers.json'))).map(l => l.name), gh = names.indexOf('Greenhouses');
if (gh >= 0) { for (const q of PG) q[1] = q[1].map(n => n >= gh ? n + 1 : n); PG[0][1].push(gh); PG[0][2].push([0, 11]); PG.push(['greenhouses', [gh], [[0, 11]], []]); }
(async () => {
  const b = await chromium.launch();
  for (let i = k0; i <= PG.length; i += m0) {
    const p = await b.newPage(); p.setDefaultTimeout(90000); await p.goto('file://' + src); await p.evaluate(() => document.fonts.ready); const q = PG[i], name = String(i + 1).padStart(2, '0') + '_' + (q ? q[0] : 'all_together');
    if (q) await p.evaluate(([, on, rows, words, names]) => {
      const X = names.indexOf('Greenhouses') < 0 ? 0 : 1, N = 'http://www.w3.org/2000/svg', L = n => document.getElementById('l' + String(n).padStart(2, '0')), pale = document.createElementNS(N, 'g'); pale.setAttribute('opacity', .17); L(3).after(pale);
      const TOWN = ['Churriana', 'Armilla', 'Las Gabias', 'Alhendín', 'Ogíjares', 'Granada'];
      const full = document.createElementNS(N, 'g'); pale.after(full);
      for (let n = 4; n < 29 + X; n++) (on.includes(n) || n === 19 + X ? full : pale).append(L(n));                       // the boundary stays in full on every picture
      let h = 0; for (const t of [...L(29 + X).querySelectorAll('text')]) { const s = t.textContent, id = s === 'Homes' ? 'Homes#' + h++ : s; if (!TOWN.includes(s) && !words.includes(id)) t.remove(); }
      const c = [...L(30 + X).children].filter(e => e.tagName !== 'filter').slice(1), bx = c.map(e => { const r = e.getBoundingClientRect(); return [r.left, r.top + r.height / 2, r.width]; });
      const text = c.map((e, j) => [e, bx[j]]).filter(([e]) => e.tagName === 'text'), a = text.find(([e]) => e.textContent === 'Fields')[1], a2 = text.find(([e]) => e.textContent === 'Gardens and green walks')[1], st = a2[1] - a[1], m = text.find(([e]) => e.textContent === 'Main street')[1];
      const ctm = L(30 + X).getScreenCTM().a, box = {};
      c.forEach((e, j) => { const col = bx[j][0] > m[0] - 60 ? 1 : 0, row = Math.round((bx[j][1] - a[1]) / st), at = rows.findIndex(r => r[0] === col && r[1] === row); if (at < 0) return e.remove();
        const g = document.createElementNS(N, 'g'); e.replaceWith(g); g.append(e); (box[at] = box[at] || []).push([g, bx[j], col, row]); });
      const left = Math.min(...bx.map(r => r[0])), left2 = Math.min(...bx.filter(r => r[0] > m[0] - 60).map(r => r[0]));
      for (const at in box) for (const [g, r, col, row] of box[at]) g.setAttribute('transform', `translate(${col ? (left - left2) / ctm : 0} ${(at - row) * st / ctm})`);
    }, [...q.slice(0, 4), names]);
    await p.pdf({ path: out + '/' + name + '.pdf', width: '841mm', height: '594mm', printBackground: true, pageRanges: '1' }); await p.close();
  }
  await b.close();
})();
