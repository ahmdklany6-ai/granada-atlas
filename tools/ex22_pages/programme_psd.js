// second half of programme_psd.py: psd.json -> .psd with plain pixel layers, and <dir>/psd_flat.png (the same picture, for checking)
const fs = require('fs'), { createCanvas, GlobalFonts } = require('@napi-rs/canvas'), { writePsdBuffer } = require('ag-psd');
const [D, OUT] = process.argv.slice(2), J = JSON.parse(fs.readFileSync(D + '/psd.json')), { W, H } = J;
GlobalFonts.registerFromPath(process.env.FONT_DIR + '/IBMPlexSans-SemiBold.ttf', 'PB'); GlobalFonts.registerFromPath(process.env.FONT_DIR + '/IBMPlexSans-Regular.ttf', 'PR');
const all = createCanvas(W, H), A = all.getContext('2d'); A.fillStyle = '#fff'; A.fillRect(0, 0, W, H);
function draw(c, i, ox, oy) {
  if (i.kind === 'many') { i.items.forEach(q => draw(c, q, ox, oy)); return; }
  c.setTransform(1, 0, 0, 1, -ox, -oy);
  if (i.kind === 'text') { c.translate(...i.at); c.rotate(i.rot * Math.PI / 180); c.font = i.size + 'px ' + (i.bold ? 'PB' : 'PR'); c.textAlign = i.align; c.fillStyle = i.fill; c.fillText(i.text, 0, 0); return; }
  if (i.blur) c.filter = `blur(${i.blur}px)`;
  c.beginPath(); if (i.kind === 'circle') c.arc(...i.c, i.r, 0, 7); else for (const r of i.rings) { r.p.forEach((p, k) => k ? c.lineTo(...p) : c.moveTo(...p)); if (r.closed) c.closePath(); }
  if (i.fill) { c.fillStyle = i.fill; c.fill('evenodd'); }
  if (i.stroke) { c.strokeStyle = i.stroke; c.lineWidth = i.w; c.lineCap = i.cap; c.lineJoin = i.join; c.setLineDash(i.dash); c.stroke(); }
  c.filter = 'none';
}
function box(i) {
  if (i.kind === 'many') { const b = i.items.map(box); return [0, 1].map(k => Math.min(...b.map(q => q[k]))).concat([2, 3].map(k => Math.max(...b.map(q => q[k])))); }
  let x0, y0, x1, y1, m = (i.stroke ? i.w * .8 : 0) + (i.blur || 0) * 3 + 2;
  if (i.kind === 'text') { A.setTransform(1, 0, 0, 1, 0, 0); A.font = i.size + 'px ' + (i.bold ? 'PB' : 'PR'); A.textAlign = 'left'; const w = A.measureText(i.text).width, s = { left: 0, center: -w / 2, right: -w }[i.align], t = i.rot * Math.PI / 180, q = [[s, -i.size], [s + w, -i.size], [s + w, i.size * .35], [s, i.size * .35]].map(([x, y]) => [i.at[0] + x * Math.cos(t) - y * Math.sin(t), i.at[1] + x * Math.sin(t) + y * Math.cos(t)]); x0 = Math.min(...q.map(p => p[0])); x1 = Math.max(...q.map(p => p[0])); y0 = Math.min(...q.map(p => p[1])); y1 = Math.max(...q.map(p => p[1])); }
  else if (i.kind === 'circle') [x0, y0, x1, y1] = [i.c[0] - i.r, i.c[1] - i.r, i.c[0] + i.r, i.c[1] + i.r];
  else { x0 = y0 = 1e9; x1 = y1 = -1e9; for (const r of i.rings) for (const [x, y] of r.p) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); } }
  return [Math.max(0, Math.floor(x0 - m)), Math.max(0, Math.floor(y0 - m)), Math.min(W, Math.ceil(x1 + m)), Math.min(H, Math.ceil(y1 + m))];
}
let n = 0;
function layer(i) {
  if (i.children) return { name: i.name, opened: !i.closed, children: i.children.map(layer).filter(Boolean) };
  const [x0, y0, x1, y1] = box(i); if (x1 <= x0 || y1 <= y0) return null;                                             // outside the sheet
  const cv = createCanvas(x1 - x0, y1 - y0), c = cv.getContext('2d'); draw(c, i, x0, y0); draw(A, i, 0, 0); n++;
  const l = { name: i.name, left: x0, top: y0, right: x1, bottom: y1, imageData: c.getImageData(0, 0, x1 - x0, y1 - y0) };
  return l;
}
const bg = createCanvas(W, H), b = bg.getContext('2d'); b.fillStyle = '#fff'; b.fillRect(0, 0, W, H);
const children = [{ name: 'White paper', left: 0, top: 0, imageData: b.getImageData(0, 0, W, H) }, ...J.top.map(layer)]; for (const g of children.slice(1)) g.opened = true;
A.setTransform(1, 0, 0, 1, 0, 0);
const psd = { width: W, height: H, children, imageData: A.getImageData(0, 0, W, H), imageResources: { resolutionInfo: { horizontalResolution: J.dpi, horizontalResolutionUnit: 'PPI', widthUnit: 'Centimeters', verticalResolution: J.dpi, verticalResolutionUnit: 'PPI', heightUnit: 'Centimeters' } } };
fs.writeFileSync(OUT, writePsdBuffer(psd, { generateThumbnail: false })); fs.writeFileSync(D + '/psd_flat.png', all.toBuffer('image/png')); console.log(n, 'layers', W, H, Math.round(fs.statSync(OUT).size / 1e6) + ' MB');
