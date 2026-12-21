// Renders the icons_*.html sheets written by group_icons.py to PNG (2x) and one PDF page each.
// Usage: node tools/ex22_pages/group_icons_render.js <dir> [file prefix, default icons_]
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const dir = process.argv[2];
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1600, height: 1000 }, deviceScaleFactor: 2 });
  for (const f of fs.readdirSync(dir).filter(f => f.startsWith(process.argv[3] || 'icons_') && f.endsWith('.html')).sort()) {
    await p.goto('file://' + path.resolve(dir, f)); await p.evaluate(() => document.fonts.ready);
    const [w, h] = await p.evaluate(() => [document.body.scrollWidth, document.body.scrollHeight]);   // pages may be taller than 1000 px
    await p.setViewportSize({ width: w, height: h });
    const base = path.resolve(dir, f.replace(/\.html$/, ''));
    await p.screenshot({ path: base + '.png' });
    await p.pdf({ path: base + '.pdf', width: w + 'px', height: h + 'px', printBackground: true, pageRanges: '1' });
    await p.setViewportSize({ width: 1600, height: 1000 });
    console.log(base);
  }
  await b.close();
})();
