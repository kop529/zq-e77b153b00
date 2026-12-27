const {chromium}=require('playwright'),q=require('./form.json'),{pathToFileURL}=require('url'),path=require('path'),fs=require('fs');
const expect=(r,x)=>{if(!r)throw Error(x)};
(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true});
 try{
 for(const w of [1250,390,320]){
 const page=await browser.newPage({viewport:{width:w,height:w>500?950:844},isMobile:w<500,hasTouch:w<500});
 const problems=[];
 page.on('pageerror',e=>problems.push(e.message));
 await page.addInitScript(()=>{
  Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async t=>{window.stored=t}}});
 });
 await page.goto(pathToFileURL(path.resolve('../../../output/pdf/OEC-Form-Answers.html')).href);
 await page.evaluate(async()=>{await document.fonts.ready});
 const data=await page.evaluate(()=>({maxWidth:document.documentElement.scrollWidth, loaded:Array.from(document.fonts,f=>[f.weight,f.status]),overflows:Array.from(document.querySelectorAll('section,nav,button,article,.mast,nav>div,.tools,.prompt')).filter(x=>x.scrollWidth>x.clientWidth+1).map(e=>e.className)}));
 console.log(w,data);
 expect(data.maxWidth<=w+1&&data.overflows.length===0&&data.loaded.every(e=>e[1]==='loaded'), 'bad layout '+JSON.stringify(data));
 if(w>320)await page.screenshot({path:'mobile-'+w+'.png'});
 for(let j=0;j<3;j++){
  await page.locator('nav a').nth(j).click();
  const b=page.locator('.copy').nth(j);
  await b.click();
  const actual=await page.evaluate(()=>window.stored);
  expect(actual===q[j].paragraphs.join('\n\n'),'answer '+j);
  const txt=fs.readFileSync('../../../output/pdf/OEC-Form-Answers.txt','utf8').replace(/\r/g,'');
  expect(txt.includes(actual),'text '+j);
  const graphemes=[...new Intl.Segmenter('th',{granularity:'grapheme'}).segment(actual.replace(/\s/g,''))].length;
  expect(graphemes>q[j].min,'length '+j);
  if(w===390)console.log('copied',j+1,actual.replace(/\s/g,'').length,'non-whitespace codepoints',graphemes,'graphemes');
  if(w===390&&j===2) await page.screenshot({path:'mobile-end.png'})
 }
 await page.evaluate(()=>{navigator.clipboard.writeText=async()=>{throw Error('denied')};document.execCommand=()=>false});
 await page.locator('.copy').nth(2).click();
 const fallback=await page.evaluate(()=>window.getSelection().toString());
 expect(fallback.replace(/\s/g,'')===q[2].paragraphs.join('').replace(/\s/g,''),'fallback selection');
 expect(!problems.length,String(problems));
 await page.close();
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
