const fs=require('fs'),path=require('path'),{chromium}=require('playwright');
const data=require('./copy.json');
const fonts=[['THSarabunNew.ttf',400],['THSarabunNew Bold.ttf',700]].map(([f,w])=>'@font-face{font-family:THS;src:url(data:font/ttf;base64,'+fs.readFileSync('C:/Windows/Fonts/'+f).toString('base64')+');font-weight:'+w+'}').join('');
const meta='OEC HACKATHON SEASON 3';
const fmt=v=>v.toLocaleString('en-US');
const guide='https://www.oec-ri.org/hackathon',form='https://forms.gle/hoxxuXgUPRFHZ5EV7';
const link=(href,t)=>'<a href="'+href+'">'+t+'</a>';
const scope='ผู้เลี้ยงหอยแมลงภู่และหอยนางรมในตำบลอ่างศิลาและตำบลคลองตำหรุ';
const rows=[['ชื่อโครงการและชุมชนเป้าหมาย','ระบุในฟอร์ม','มีแล้ว'],['อธิบายปัญหาชุมชน','อย่างน้อย 600 ตัวอักษร','ร่างแล้ว'],['อธิบายแนวคิดนวัตกรรม','อย่างน้อย 1,000 ตัวอักษร','ร่างแล้ว'],['แผนการนำไปใช้จริง','อย่างน้อย 800 ตัวอักษร','ร่างแล้ว']];
const table='<section class="sheet wide"><header><b>'+meta+'</b><i>ใบสมัครรอบแรก</i></header><div class="pic"></div><h1>'+data.name+'</h1><div class="location"><strong>ชุมชนเป้าหมาย</strong> &nbsp;ตำบลอ่างศิลาและตำบลคลองตำหรุ<br>อำเภอเมืองชลบุรี จังหวัดชลบุรี</div><table><colgroup><col style="width:46%"><col style="width:36%"><col style="width:18%"></colgroup><thead><tr><th>รายการ</th><th>ข้อกำหนด</th><th>สถานะ</th></tr></thead><tbody>'+rows.map(r=>'<tr><td>'+r[0]+'</td><td>'+r[1]+'</td><td><span class="tick"></span>'+r[2]+'</td></tr>').join('')+'</tbody></table><footer><span>คำตอบทั้ง 3 ช่องมีความยาวถึงเกณฑ์ขั้นต่ำแล้ว</span><span>'+link(guide,'เกณฑ์การสมัคร')+' &nbsp; &nbsp; '+link(form,'เปิดใบสมัคร')+'</span></footer></section>';
const refs=[
'แหล่งข้อมูล &nbsp; '+link('https://www.onep.go.th/?p=84693','สผ. แพลงก์ตอนบลูมในชลบุรี')+' &nbsp; · &nbsp; '+link('https://doi.org/10.3389/fmars.2025.1708069','Kaewkhong และคณะ')+' &nbsp; · &nbsp; '+link('https://eqmplatform.onep.go.th/public-success/detail/1442','สถานีบางแสน–วอนนภา'),
'ค่าออกซิเจนในตัวอย่างเป็นข้อมูลจำลองสำหรับอธิบายการแจ้งเตือน',
'ค่าใช้จ่ายเป็นประมาณการของทีม &nbsp; · &nbsp; '+link('https://lineforbusiness.com/th/service/line-oa-features','อัตราค่าบริการ LINE Official Account')
];
const full=data.sections.map((s,i)=>{
 const n=s.text.join('').replace(/\s+/g,'').length;
 if(n<s.minimum) throw Error("minimum");
 return '<section class="sheet p'+i+'"><header><b>'+meta+'</b><i>ร่างคำตอบใบสมัคร</i></header>'+
 (i===0?'<div class="project"><h1>'+data.name+'</h1><p><strong>ชุมชนเป้าหมาย</strong> &nbsp; '+data.place+'</p><p><strong>ประเด็นที่เลือก</strong> &nbsp; เศรษฐกิจที่ยั่งยืน</p></div>':'<div class="sub">'+data.name+' &nbsp; / &nbsp; อ่างศิลาและคลองตำหรุ จังหวัดชลบุรี</div>')+
 '<div class="topic"><h2><small>0'+(i+1)+'</small>'+s.title+'</h2><aside>ขั้นต่ำ '+fmt(s.minimum)+' ตัวอักษร<br><b>ร่างนี้ '+fmt(n)+' ตัวอักษร</b> (ไม่รวมช่องว่าง)</aside></div><article>'+s.text.map(t=>'<p>'+t+'</p>').join('')+'</article>'+
 '<footer><span>'+refs[i]+'</span><b>0'+(i+1)+' &nbsp;/&nbsp; 03</b></footer></section>';
}).join('');
(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true});
 try{
 for (let mode of ['table','answers']){
 const wide=mode==='table';
 const page=await browser.newPage();
 await page.emulateMedia({media:'print'});
 await page.setContent('<!DOCTYPE html><html lang="th"><head><meta charset="UTF-8"><style>'+fonts+'@page{size:A4 '+(wide?'landscape':'portrait')+';margin:0}'+fs.readFileSync('sheet.css','utf8')+'</style></head><body>'+(wide?table:full)+'</body></html>');
 const layout=await page.evaluate(async()=>{
  for (const p of document.querySelectorAll('article p')) {
   p.innerHTML=p.textContent.replace(/แพลงก์ตอนบลูม|ผู้เลี้ยง|อ่างศิลา|คลองตำหรุ|ความเค็ม|ความลึก|ความเสี่ยง|หัววัด|ประมงอำเภอ|คำเตือน|แพจริง|ทุ่นต้นแบบ|น้ำกร่อย|\d+ ใน \d+ (?:ครั้ง|คน)|\d+(?:\.\d+)? มิลลิกรัมต่อลิตร|\d+(?:–\d+)? (?:เมตร|ราย|ฟาร์ม|ลูก|สัปดาห์|คน|นาที)|(?:121,400|24,000|405|200) บาท/g,'<span style="white-space:nowrap">$&</span>');
  }
  await document.fonts.ready;
  let sheets=Array.from(document.querySelectorAll('section'));
  const paras=sheets.filter(s=>s.querySelector('article'));
  let size=25.7;
  function gap(s){return s.querySelector('footer').getBoundingClientRect().y-s.querySelector('article').getBoundingClientRect().bottom}
  while(paras.some(s=>gap(s)<39)&&size>=19.2){
   size-=.1;
   paras.forEach(s=>s.querySelector('article').style.fontSize=size+'px');
  }
  for (let s of paras){
   let a=s.querySelector('article');
   let pad=Math.max(0,Math.min(6,(gap(s)-46)/(a.children.length-1)));
   a.style.rowGap=12+pad+'px';
  }
  return sheets.map(sh=>{
   const b=sh.getBoundingClientRect();
   const rect=e=>{let r=e.getBoundingClientRect();return [r.x-b.x,r.y-b.y,r.width,r.height]};
   let first=sel=>sh.querySelector(sel)?rect(sh.querySelector(sel)):null;
   let all=sel=>[...sh.querySelectorAll(sel)].map(rect);
   const a=sh.querySelector('article');
   const excess=[...sh.querySelectorAll('p,div,aside,td,th,h2,span,footer')].filter(el=>el.clientWidth>0&&el.scrollWidth>el.clientWidth+1).map(e=>e.innerText.slice(0,35));
   return {w:b.width,h:b.height,header:first('header'),pic:first('.pic'),topic:first('.topic'),rows:all('tr'),ticks:all('.tick'),footer:first('footer'),fontsize:a?getComputedStyle(a).fontSize:null,gap:a?gap(sh):first('footer')[1]-first('table')[1]-first('table')[3],excess};
  });
 });
 console.log(mode,layout.map(({fontsize,gap,excess})=>({fontsize,gap,excess})));
 fs.writeFileSync(mode+'-layout.json',JSON.stringify(layout));
 await page.pdf({path:mode+'-type.pdf',preferCSSPageSize:true,printBackground:true,tagged:true});
 await page.close();
 }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
