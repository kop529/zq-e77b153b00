const fs=require('node:fs'),path=require('node:path');
const {chromium}=require('playwright'),{pathToFileURL}=require('node:url');
const q=require('./form.json');
const text=file=>fs.readFileSync(file,'utf8');
const name='OEC-Form-Answers';
const root=path.resolve('../../..');
const out=path.join(root,'output','pdf',name);
const fmt=n=>n.toLocaleString('en-US');
const faces=['THSarabunNew.ttf','THSarabunNew Bold.ttf'].map((f,i)=>'@font-face{font-family:"TH Sarabun New";font-weight:'+(i?700:400)+';font-style:normal;font-display:swap;src:url(data:font/ttf;base64,'+fs.readFileSync(path.join(process.env.WINDIR,'Fonts',f)).toString('base64')+') format("truetype")}').join('\n');
const word=/แพลงก์ตอนบลูม|รายงานว่า|ปลายเชือก|ผู้เลี้ยง|อ่างศิลา|คลองตำหรุ|น้ำชั้นบน|ความเค็ม|ความลึก|หัววัด|ประมงอำเภอ|มหาวิทยาลัยบูรพา|คำเตือน|แพจริง|น้ำกร่อย|มิลลิกรัมต่อลิตร|ออกซิเจน|มาตรฐาน|เวลารับมือ|เครือข่าย 4G|สัปดาห์|คำตอบ|ตัวอักษร|ทุ่นลูกเดียวกัน|เชือกเส้นเดียวกัน|[0-9.,]+ ใน \d+ (?:ครั้ง|คน)|[0-9.,]+ (?:มิลลิกรัมต่อลิตร|คน|น\.|ราย|เมตร|ฟาร์ม|ลูก|แปลง|บาท|นาที)/g;
const p=t=>'<p>'+t.replace(word,'<span class="keep">$&</span>')+'</p>';
const links=[
 '<span>ที่มา &nbsp; </span><a href="https://www.onep.go.th/?p=84693" target="_blank" rel="noopener">สผ. 24 ก.ย. 2566</a> &nbsp; · &nbsp; <a href="https://doi.org/10.3389/fmars.2025.1708069" target="_blank" rel="noopener">Kaewkhong และคณะ</a> &nbsp; · &nbsp; <a href="https://eqmplatform.onep.go.th/public-success/detail/1442" target="_blank" rel="noopener">สถานีบางแสนและวอนนภา ม.บูรพา</a>',
 '<span class="print">ค่าที่ใช้ในตัวอย่างเป็นข้อมูลจำลอง เกณฑ์เตือนอยู่ระหว่างการออกแบบ</span>',
 '<span class="print">งบประมาณและจำนวนฟาร์มเป็นตัวเลขที่ใช้วางแผนการทดลอง</span>'
];
const project='ทุ่นเฝ้าระวังระดับแพ',location='ตำบลอ่างศิลาและตำบลคลองตำหรุ อำเภอเมืองชลบุรี จังหวัดชลบุรี';
const identity='<span class="mark">OEC HACKATHON SEASON 3</span>';
const copy='<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="8" y="8" width="13" height="13" rx="2"/><path d="M15 5V4a1 1 0 0 0-1-1H5a2 2 0 0 0-2 2v9a1 1 0 0 0 1 1h1"/></svg>';
const html = sizes=>{
 const blocks=q.map((v,i)=>{
  const answer=v.paragraphs.join('\n\n');
  const n=Array.from(answer.replace(/\s/g,'')).length;
  if(n<v.min)throw Error('length');
  const vars=sizes?'style="--body-size:'+sizes[i].size+'px;--para:'+sizes[i].pad+'px;--lead:'+sizes[i].lead+'"':'';
  const intro=i===0?'<div class="print cover"><strong>'+project+'</strong><p><b>ชุมชนเป้าหมาย</b> &nbsp;'+location+'</p></div>':'';
  return '<section id="q'+(i+1)+'" '+vars+'><div class="print folio">'+identity+'<span>'+(i===0?'คำตอบใบสมัคร':project)+'</span></div>'+intro+
  '<div class="prompt"><h2>'+v.question.replace('ของท่าน ไปต่อยอด','ของท่าน <br class="print">ไปต่อยอด')+'</h2><p>'+v.hint+'</p></div>'+
  '<div class="tools"><div class="qty"><b>'+fmt(n)+' ตัวอักษร</b>ขั้นต่ำ '+fmt(v.min)+' ตัวอักษร <span class="how">(ไม่รวมช่องว่าง)</span></div>'+
  '<button class="copy" type="button">'+copy+'<span aria-live="polite">คัดลอกข้อ '+(i+1)+'</span></button></div>'+
  '<div class="alert" role="status"></div><article class="body">'+v.paragraphs.map(p).join('')+'</article>'+
  '<footer><div class="refs">'+links[i]+'</div><strong class="print">0'+(i+1)+' &nbsp;/&nbsp; 03</strong></footer></section>';
 }).join('\n');
 return '<!DOCTYPE html><html lang="th"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>คำตอบใบสมัคร | '+project+'</title><style>'+faces+'\n'+text('layout.css')+'</style></head><body>'+
 '<header class="mast"><div>'+identity+'<h1>'+project+'</h1><p>อ่างศิลาและคลองตำหรุ จังหวัดชลบุรี</p></div><a href="https://forms.gle/hoxxuXgUPRFHZ5EV7" target="_blank" rel="noopener">เปิดใบสมัคร ↗</a></header>'+
 '<nav aria-label="ไปยังคำตอบ"><div>'+['ปัญหา','แนวคิด','แผนลงพื้นที่'].map((t,i)=>'<a href="#q'+(i+1)+'">'+(i+1)+'. '+t+'</a>').join('')+'</div></nav><main>'+blocks+'</main><script>'+text('copy.js')+'</script></body></html>';
};
(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true});
 try{
 const page=await browser.newPage();
 await page.emulateMedia({media:'print'});
 const show=async()=>{
  await page.goto(pathToFileURL(out+'.html').href);await page.evaluate(async()=>{await document.fonts.ready});
 };
 fs.writeFileSync(out+'.html',html(null));await show();
 const sizes=await page.evaluate(()=>{
  let list=[...document.querySelectorAll('section')];
  return list.map((s,i)=>{
   const gap=()=>s.querySelector('footer').getBoundingClientRect().top-s.querySelector('article').getBoundingClientRect().bottom;
   const gaps=s.querySelectorAll('article p').length-1;
   let size=i===0?25.6:24.6, pad=13, lead=1.26;
   const set=()=>{s.style.setProperty('--body-size',size+'px');s.style.setProperty('--lead',lead);s.style.setProperty('--para',pad+'px')};
   set();
   while(gap()<38 && size>20.2){size=Number((size-.1).toFixed(1));set()}
   while(gap()>70 && lead<1.34){lead=Number((lead+.01).toFixed(2));set()}
   pad=Math.max(11,Math.min(23,Math.floor(pad+(gap()-45)/gaps)));set();
   return {size,pad,lead,remaining:gap()};
  })
 });
 console.log(sizes);
 fs.writeFileSync(out+'.html',html(sizes));await show();
 const data=await page.evaluate(()=>{
  document.body.classList.add('render');
  return Array.from(document.querySelectorAll('section'),s=>{
   const b=s.getBoundingClientRect(),box=e=>{let r=s.querySelector(e).getBoundingClientRect();return [r.left-b.left,r.top-b.top,r.width,r.height]};
   const gap=box('footer')[1]-box('article')[1]-box('article')[3];
   const bad=[...s.querySelectorAll('p,h2,article,div')].filter(e=>e.clientWidth && e.scrollWidth>e.clientWidth+1).map(e=>e.innerText.slice(0,18));
   return {header:box('.prompt'),tools:box('.tools'),footer:box('footer'),gap,bad}
  });
 });
 if(data.some(d=>d.gap<28||d.bad.length))throw Error(JSON.stringify(data));
 fs.writeFileSync('print-layout.json',JSON.stringify(data));
 await page.pdf({path:'typeset.pdf',preferCSSPageSize:true,printBackground:true,tagged:true});
 fs.writeFileSync(out+'.txt',q.map((v,i)=>(i+1)+'. '+v.question+'\n\n'+v.paragraphs.join('\n\n')).join('\n\n\n').replace(/\n/g,'\r\n'),'utf8');
 await page.close();
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
