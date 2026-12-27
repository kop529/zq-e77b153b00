(() => {
  "use strict";
  const el=id=>document.getElementById(id);
  const slides=Array.from(document.querySelectorAll(".slide"));
  const isShow=()=>document.body.classList.contains("present");
  const editor=el("editor"), form=el("details"), record=el("record");
  const toolsHeight=()=>document.querySelector(".tools").getBoundingClientRect().height;
  let values=JSON.parse(record.textContent), current=0, manualFull=false, targetScroll=null;
  const originalFund="ทีมวางแผนขอทุนจากเทศบาลหรือกองทุนหมู่บ้าน";
  const clean=t=>String(t||"").replace(/\s+/g," ").trim();
  function apply(){
    const put=(id,s)=>{el(id).textContent=s; el(id).hidden=!s;};
    put("teamline",values.team && !/^(ทีม|กลุ่ม)/.test(values.team) ? "ทีม "+values.team : values.team);
    put("schoolline",values.school);
    put("localnote",values.local);
    put("fundline",values.fund?"แหล่งทุนที่ยืนยันแล้ว  "+values.fund:originalFund);
    document.querySelector(".coverText").classList.toggle("hasTeam",Boolean(values.team||values.school));
    document.querySelector(".issue").classList.toggle("withLocal",Boolean(values.local));
    record.textContent=JSON.stringify(values).replace(/</g,"\\u003c").replace(/>/g,"\\u003e").replace(/&/g,"\\u0026");
  }
  function fit(){
    const w=document.documentElement.clientWidth, h=window.innerHeight;
    const pw=297*96/25.4, ph=209.95*96/25.4;
    const factor=isShow() ? Math.min(w/pw,h/ph) : Math.min((w-(w<600?14:52))/pw,(h-88)/(ph+14),1.55);
    const zoom=isShow()?factor:Math.max(factor,Math.min(.62,(w-14)/pw));
    document.documentElement.style.setProperty("--ratio",String(Math.max(.12,zoom)));
  }
  function mark(n){
    current=Math.max(0,Math.min(n,slides.length-1));
    slides.forEach((s,i)=>s.classList.toggle("active",i===current));
    el("counter").textContent=(current+1)+" / "+slides.length;
    el("prev").disabled=!current; el("next").disabled=current===slides.length-1;
  }
  function go(n){
    mark(n);
    if(!isShow()){
      let top=slides[current].getBoundingClientRect().top+window.scrollY-toolsHeight()-12;
      window.scrollTo({top:Math.max(0,top),behavior:"instant"});
      targetScroll=window.scrollY;
    }
  }
  function sync(){
    if(isShow()||editor.open)return;
    if(targetScroll!==null && Math.abs(window.scrollY-targetScroll)<1)return;
    targetScroll=null;
    if(window.scrollY>2 && window.innerHeight+window.scrollY>=document.documentElement.scrollHeight-2){mark(slides.length-1);return;}
    let chosen=0,best=0;
    slides.forEach((s,i)=>{
      const b=s.getBoundingClientRect();
      const visible=Math.min(b.bottom,innerHeight)-Math.max(b.top,toolsHeight());
      if(visible>best+1){best=visible;chosen=i;}
    });
    mark(chosen);
  }
  function exitShow(){
    if(!isShow())return;
    document.body.classList.remove("present");
    if(manualFull&&document.fullscreenElement)document.exitFullscreen().catch(()=>{});
    manualFull=false;fit();go(current);
  }
  el("show").onclick=async()=>{
    el("show").blur();targetScroll=null;document.body.classList.add("present");
    fit();mark(current);window.scrollTo(0,0);
    if(document.documentElement.requestFullscreen&&!document.fullscreenElement){
      try {await document.documentElement.requestFullscreen();manualFull=true;}catch{}
    }
    fit();
  };
  document.addEventListener("fullscreenchange",()=>{if(!document.fullscreenElement)exitShow();else fit()});
  el("prev").onclick=()=>go(current-1); el("next").onclick=()=>go(current+1);
  el("deck").addEventListener("click",e=>{
    if(e.target.closest("a"))return;
    if(!isShow()||window.getSelection().toString())return;
    if(e.clientX<innerWidth*.25)go(current-1);
    else if(current===slides.length-1)exitShow();else go(current+1);
  });
  window.addEventListener("keydown",e=>{
    if(editor.open||e.ctrlKey||e.metaKey||e.altKey)return;
    if(e.key==="Escape"&&isShow()){exitShow();return;}
    if(e.key===" "&&e.target.closest("button,a")&&!isShow())return;
    if(["ArrowRight","ArrowDown","PageDown"," "].includes(e.key)){e.preventDefault();go(current+1);}
    if(["ArrowLeft","ArrowUp","PageUp"].includes(e.key)){e.preventDefault();go(current-1);}
    if(e.key==="Home"||e.key==="End"){e.preventDefault(); go(e.key==="Home"?0:slides.length-1);}
  });
  el("open").onclick=()=>{for(const [key,val] of Object.entries(values))form.elements.namedItem(key).value=val;editor.showModal();};
  el("cancel").onclick=()=>editor.close();
  form.onsubmit=e=>{
    e.preventDefault();
    values=Object.fromEntries([...new FormData(form)].map(([k,v])=>[k,clean(v)]));
    apply();editor.close();go(0);
  };
  el("save").onclick=()=>{
    const copy=document.documentElement.cloneNode(true);
    copy.removeAttribute("style");
    copy.querySelectorAll("input").forEach(x=>x.removeAttribute("value"));
    const blob=new Blob(["<!doctype html>\n",copy.outerHTML],{type:"text/html;charset=utf-8"});
    const a=document.createElement("a");a.href=URL.createObjectURL(blob);a.download="OEC-Raft-Buoy-Sarabun-Team.html";
    document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),5000);
  };
  el("print").onclick=async()=>{await document.fonts.ready;window.print();};
  window.addEventListener("resize",fit);
  window.addEventListener("afterprint",()=>{fit();go(current)});
  window.addEventListener("scroll",sync,{passive:true});
  window.addEventListener("load",()=>{fit();sync()});
  apply();fit();mark(0);
})();
