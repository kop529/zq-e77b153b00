const fs = require('node:fs');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const sharp = require('sharp');
const {chromium} = require('playwright');
const root = path.resolve(__dirname,'../../..');
const fonts = path.join(process.env.LOCALAPPDATA,'Microsoft','Windows','Fonts');
const images = path.join(root,'output','imagegen');
const target = path.join(root,'output','pdf','OEC-Raft-Buoy-Rev2');
const src = path.join(__dirname,'source.html');
const fragment = fn=>fs.readFileSync(path.join(__dirname,fn),'utf8');
async function pack(){
  const pics = ['cover','mussels','section','kit','community'];
  const data = {};
  for(const id of pics){
    const revised = ['cover','section'].includes(id);
    const imgPath = path.join(images,id+(revised?'-technical':'')+'.png');
    if(revised) data[id] = 'data:image/png;base64,' + fs.readFileSync(imgPath).toString('base64');
    else {
      const buf=await sharp(imgPath).jpeg({quality:94, chromaSubsampling:'4:4:4',mozjpeg:true}).toBuffer();
      data[id]='data:image/jpeg;base64,'+buf.toString('base64');
    }
  }
  const fontCss = Object.entries({400:'Regular',500:'Medium',600:'SemiBold',700:'Bold'}).map(([n,f])=>{
    const encoded=fs.readFileSync(path.join(fonts,'IBMPlexSansThai-'+f+'.ttf')).toString('base64');
    return '@font-face{font-family:Plex;font-style:normal;font-weight:'+n+';font-display:block;src:url(data:font/ttf;base64,'+encoded+') format("truetype")}';
  }).join('\n');
  const styles=fragment('style.css');
  const viewer=fragment('viewer.js');
  const page=fs.readFileSync(src,'utf8').replace('/*STYLE*/',()=>styles).replace('/*VIEWER*/',()=>viewer).replace('/*FONTS*/',()=>fontCss).replace(/\{\{(cover|mussels|section|kit|community)\}\}/g,(str,id)=>data[id]);
  fs.writeFileSync(target+'.html',page);
}
async function render(){
 const browser=await chromium.launch({channel:'msedge',headless:true});
 try {
  const page=await browser.newPage({viewport:{width:1376,height:960},deviceScaleFactor:1});
  page.on('pageerror',e=>console.error('PAGE ERR',e));
  await page.goto(pathToFileURL(target+'.html').href);
  await page.emulateMedia({media:'print'});
  await page.evaluate(async()=>{await document.fonts.ready;await Promise.all([...document.images].map(i=>i.decode()))});
  const report=await page.evaluate(()=>[...document.querySelectorAll('.slide')].map((s,n)=>{
    const rect = s.getBoundingClientRect();
    const dims = r=>[r.left-rect.left,r.top-rect.top,r.width,r.height].map(Math.round).join(',');
    const headings = [...s.querySelectorAll('h1,h2,h3')].map(x=>x.textContent);
    const lines=[...s.querySelectorAll('h1,h2,h3,p,.fact,.mark,td,footer,figcaption,.kicker,.stat,.meta,.metric,.value')].filter(x=>x.offsetWidth).map(x=>[x.className||x.tagName,x.textContent.trim().slice(0,23),dims(x.getBoundingClientRect())]);
    const out = [...s.querySelectorAll('*')].filter(x=> {
     const b=x.getBoundingClientRect();
     return b.width>1&&(b.bottom>rect.bottom+0.99||b.top<rect.top-1||b.right>rect.right+1||b.left<rect.left-1||(x.clientWidth>0 && x.scrollWidth>x.clientWidth+2)||(x.clientHeight>0&&['hidden','clip'].includes(getComputedStyle(x).overflowY)&&x.scrollHeight>x.clientHeight+2))
    }).map(x=>[x.className,x.tagName,x.textContent.trim().slice(0,50)]);
    return {page:n+1,headings,lines,out};
  }));
  if(report.length!==5 || report.some(s=>s.headings.some(h=>h.trim().endsWith('.')))) throw Error('Wrong slide count or heading punctuation');
  fs.writeFileSync(path.join(__dirname,'layouts.json'),JSON.stringify(report,null,2));
  for(const s of report) console.log(s.page,s.headings[0],JSON.stringify(s.out));
  await page.pdf({path:target+'.pdf',printBackground:true,preferCSSPageSize:true,displayHeaderFooter:false,tagged:true,outline:true,margin:{bottom:0,top:0,left:0,right:0}});
  console.log('Bytes PDF, HTML',fs.statSync(target+'.pdf').size,fs.statSync(target+'.html').size);
 } finally {await browser.close()}
}
(async()=>{ await pack();await render(); })().catch(e=>{console.error(e);process.exitCode=1});
