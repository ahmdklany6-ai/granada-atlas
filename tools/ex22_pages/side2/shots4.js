// reads the drawings of page4.py: writes each one without words as a picture (600 dpi) and as a vector PDF, and lists every label and every text block with its place in millimetres
const {chromium}=require('playwright'),fs=require('fs');
(async()=>{const [,,json,html,out,links,vec,mode]=process.argv; const D=JSON.parse(fs.readFileSync(json)); const b=await chromium.launch();
const K=96/25.4, R={};
if(mode!=='text'){ const only=mode&&mode!=='all'?mode.split(','):null;
 for(const d of D){ if(only&&!only.includes(d.name))continue; if(!d.box||d.box[2]<2||d.native||d.photo)continue; const [x,y,w,h]=d.box, dpi=d.dpi||600, whole=v=>Math.ceil(v*K/24)*24, cw=whole(w), ch=whole(h);      // 24 css pixels are a whole number of picture pixels at 300, 400 and 600 dpi: nothing is stretched; idml4.py cuts the rest off
  const pg=await b.newPage({viewport:{width:cw,height:ch},deviceScaleFactor:dpi/96});
  const doc=`<!doctype html><meta charset=utf-8><style>@page{size:${w}mm ${h}mm;margin:0}html,body{margin:0;background:${d.solid?'#fff':'transparent'}}svg{display:block;width:${w}mm;height:${h}mm}text{display:none!important}</style><svg xmlns="http://www.w3.org/2000/svg" viewBox="${x} ${y} ${w} ${h}">${d.svg}</svg>`;
  fs.writeFileSync(out+'/_one.html',doc); await pg.goto('file://'+out+'/_one.html'); 
  const f=links+'/side2_'+d.name+(d.jpg?'.jpg':'.png'); await pg.screenshot({path:f,clip:{x:0,y:0,width:cw,height:ch},omitBackground:!d.solid,type:d.jpg?'jpeg':'png',...(d.jpg?{quality:93}:{})});
  if(vec) await pg.pdf({path:vec+'/side2_'+d.name+'.pdf',preferCSSPageSize:true,printBackground:true,pageRanges:'1'});
  await pg.close(); console.log(d.name,Math.round(w*dpi/25.4)+'x'+Math.round(h*dpi/25.4),Math.round(fs.statSync(f).size/1024)+' KB'); }}
const pg=await b.newPage({viewport:{width:1800,height:1300}}); await pg.goto('file://'+html); await pg.evaluate(()=>document.fonts.ready);
// hidden drawings are put back for the list
R.labels=await pg.evaluate((D)=>{const K=96/25.4,s=document.querySelector('svg.pg'),NS='http://www.w3.org/2000/svg',o=[]; while(s.firstChild)s.removeChild(s.firstChild);
 for(const d of D){const g=document.createElementNS(NS,'g'); s.appendChild(g); g.innerHTML=d.svg; for(const t of g.querySelectorAll('text')){const c=getComputedStyle(t),m=t.getScreenCTM(),bb=t.getBoundingClientRect(),sc=Math.hypot(m.a,m.b)/K; const p=new DOMPoint(+t.getAttribute('x')||0,+t.getAttribute('y')||0).matrixTransform(m);
  o.push({d:d.name,layer:d.layer,hidden:d.hidden,t:t.textContent,x:p.x/K,y:p.y/K,size:parseFloat(c.fontSize)*sc/.352778,w:c.fontWeight,sp:(parseFloat(c.letterSpacing)||0)/parseFloat(c.fontSize),fill:c.fill,op:+c.opacity*(+c.fillOpacity),a:c.textAnchor,halo:c.stroke==='none'?null:c.stroke,hw:c.stroke==='none'?0:parseFloat(c.strokeWidth)*sc,rot:Math.atan2(m.b,m.a)*180/Math.PI,bb:[bb.x/K,bb.y/K,bb.width/K,bb.height/K]});}} return o;},D);
const p2=await b.newPage({viewport:{width:1800,height:1300}}); await p2.goto('file://'+html); await p2.evaluate(()=>document.fonts.ready);
R.blocks=await p2.evaluate(()=>{const K=96/25.4,o=[]; const probe=(e,end)=>{const i=document.createElement('span'); i.style.cssText='display:inline-block;width:0;height:0'; end?e.appendChild(i):e.insertBefore(i,e.firstChild); const y=i.getBoundingClientRect().bottom/K; i.remove(); return y;};
 for(const e of document.querySelectorAll('.num,.tt b,.ta,.bd p,.st,.pl p,.fx h4,.fx .l div,.src')){const c=getComputedStyle(e),r=e.getBoundingClientRect(),sec=e.closest('.sec'); const fr=e.closest('[data-f]'),fb=fr&&fr.getBoundingClientRect(); o.push({f:fr?fr.dataset.f:null,fx:fr?fb.x/K:0,fw:fr?fb.width/K:0,cls:e.className||e.tagName.toLowerCase(),par:e.parentElement.className,sec:sec?sec.id:(e.closest('.pan')?'pan':e.closest('.fx')?'fx':'src'),dir:c.direction,t:e.innerText,x:r.x/K,y:r.y/K,w:r.width/K,h:r.height/K,size:parseFloat(c.fontSize)*.75,lh:parseFloat(c.lineHeight)/K,w8:c.fontWeight,color:c.color,b0:probe(e,0),b1:probe(e,1)});} return o;});
fs.writeFileSync(out+'/'+require('path').basename(json,'.json')+'_text.json',JSON.stringify(R,null,1)); console.log('labels',R.labels.length,'blocks',R.blocks.length); await b.close();})();
