const {chromium}=require('playwright');
const {PDFDocument}=require('pdf-lib');
const path=require('node:path');
const fs=require('node:fs');
const {pathToFileURL}=require('node:url');
const assert=require('node:assert/strict');
const target=path.resolve(__dirname,'../../../output/pdf/OEC-Raft-Buoy-Sarabun');
const screenshot=(page,fn)=>page.screenshot({path:path.join(__dirname,fn+'.png')});
const sample={team:"ตัวอย่างตรวจตำแหน่งชื่อทีมในเอกสาร",school:"โรงเรียนสำหรับทดสอบข้อความยาวในหน้าปก อำเภอเมืองชลบุรี",local:"ข้อความจำลองสำหรับทดสอบการจัดวางในสไลด์ ข้อความจำลองสำหรับตรวจการจัดวางและการพิมพ์เท่านั้น",fund:"ข้อความทดสอบสำหรับช่องแหล่งเงินทุ่นต้นแบบ"};
const inspect=async(p)=>p.evaluate(()=>{
 let dims={};
 let box=sel=>document.querySelector(sel).getBoundingClientRect();
 for(const [a,b] of [['.edition','.coverMain'],['.coverMain','.home'],['.issueContent','.issue footer'],['.work','.system footer'],['.route','.pilot footer'],['.closing','.shared footer']])dims[a]=Math.round(box(b).top-box(a).bottom);
 return {dimensions:dims,overflow:document.documentElement.scrollWidth-window.innerWidth, count:document.querySelectorAll(".slide").length,position:document.querySelector('#counter').textContent, pics:[...document.images].map(i=>i.naturalWidth)};
});
async function pageReport(p,fn){
 const info=await inspect(p);console.log(fn,info);return info;
}
(async()=>{
 const browser=await chromium.launch({headless:true,channel:'msedge'});
 try{
 const p=await browser.newPage({viewport:{width:1440,height:940},acceptDownloads:true});
 p.setDefaultTimeout(5000);
 const errors=[];p.on('pageerror',e=>errors.push(String(e)));
 const fileURL=pathToFileURL(target+'.html').href;
 await p.goto(fileURL);await p.evaluate(()=>document.fonts.ready);
 await p.waitForTimeout(150);await screenshot(p,'browser'); let data=await pageReport(p,'DESKTOP');
 assert.equal(data.count,5);assert.equal(data.overflow,0);
 assert.ok(data.pics.every(v=>v>0));
 for(const n of [2,3,4,5]){await p.click('#next');await p.waitForTimeout(75);assert.equal(await p.textContent('#counter'),n+' / 5');}
 await p.keyboard.press("Home");await p.waitForTimeout(100);
 await p.click('#show');await p.waitForTimeout(260);
 await p.keyboard.press("ArrowRight");await p.keyboard.press("ArrowRight");await p.waitForTimeout(150);
 console.log('Show',await p.textContent('#counter'));assert.equal(await p.textContent('#counter'),'3 / 5');
 await screenshot(p,'present');await p.keyboard.press('Escape');await p.waitForTimeout(120);
 await p.click('#open');await screenshot(p,'editor');
 for(const [key,val] of Object.entries(sample)){await p.fill('[name='+key+']',val)}
 await p.click("button[type=submit]");await p.waitForTimeout(50);
 await screenshot(p,'entry');await pageReport(p,'EDITED');
 const downloaded=p.waitForEvent('download');await p.click('#save');const file=await downloaded;
 const dest=await file.path();
 const content=fs.readFileSync(dest,'utf8');
 assert.ok(content.includes(sample.local)); assert.equal(fs.readFileSync(target+'.html','utf8').includes(sample.local),false);
 await p.setContent(content,{waitUntil:'load'});await p.evaluate(()=>document.fonts.ready);
 assert.ok((await p.textContent('#teamline')).includes(sample.team));
 await p.emulateMedia({media:'print'});await p.waitForTimeout(80);
 const printState=await pageReport(p,'TEAM PRINT');
 const personal=await p.pdf({printBackground:true,preferCSSPageSize:true});
 assert.equal((await PDFDocument.load(personal)).getPageCount(),5);
 console.log('offline copy restored, 5-page PDF with test fields, originals intact');
 for(const [k,v] of Object.entries(printState.dimensions))if(v<3)console.log('potential collision',k,v);
 await p.emulateMedia({media:'screen'}); await p.setViewportSize({width:390,height:844});
 await p.goto(fileURL);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(180);await screenshot(p,'mobile');
 const mobile=await pageReport(p,'MOBILE');console.log('mobile nav',await p.evaluate(()=>[document.querySelector("nav").scrollWidth,window.innerWidth]));
 for(const n of [2,3,4,5]){await p.click('#next');await p.waitForTimeout(80);assert.equal(await p.textContent('#counter'),n+' / 5');}
 for(const n of [4,3,2,1]){await p.click('#prev');await p.waitForTimeout(80);assert.equal(await p.textContent('#counter'),n+' / 5');}
 await p.setViewportSize({width:360,height:740});await p.waitForTimeout(110);
 assert.equal(await p.evaluate(()=>document.querySelector("nav").scrollWidth<=innerWidth),true);
 console.log('Errors',errors);assert.equal(errors.length,0);
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
