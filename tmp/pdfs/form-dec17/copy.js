(function(){
 document.documentElement.classList.add('js');
 const blocks = Array.from(document.querySelectorAll('section'));
 const tabs = Array.from(document.querySelectorAll('nav a'));
 function position(){
  const idx=blocks.reduce((v,s,i)=>s.getBoundingClientRect().top<=95?i:v,0);
  tabs.forEach((a,i)=>i===idx?a.setAttribute('aria-current','location'):a.removeAttribute('aria-current'));
 }
 window.addEventListener('scroll',position,{passive:true});
 position();
 blocks.forEach((section,i)=>{
  const button=section.querySelector('.copy'), msg=section.querySelector('.alert');
  const label=button.querySelector('span'), base=label.textContent;
  let timer;
  button.addEventListener('click',async()=>{
   clearTimeout(timer);
   const area=section.querySelector('.body');
   const data=Array.from(area.querySelectorAll('p'),p=>p.textContent).join('\n\n');
   let passed=false;
   try{
    await navigator.clipboard.writeText(data);
    passed=true;
   }catch(e){
    const r=document.createRange();r.selectNodeContents(area);
    const s=window.getSelection();s.removeAllRanges();s.addRange(r);
    try{passed=document.execCommand('copy');}catch(e){}
    if(passed)s.removeAllRanges();
   }
   if(passed){
    button.classList.add('ok');label.textContent='คัดลอกแล้ว';
    msg.textContent='';
    timer=setTimeout(()=>{button.classList.remove('ok');label.textContent=base},2400);
   }else{
    label.textContent=base;button.classList.remove('ok');
    msg.textContent='เลือกข้อความข้อ '+(i+1)+' ให้แล้ว กดคัดลอกจากเมนูของอุปกรณ์ได้เลย';
   }
  });
 });
})();
