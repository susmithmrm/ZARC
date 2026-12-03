// SPDX-License-Identifier: MIT
const select=document.getElementById("sample"),start=document.getElementById("live-start"),stop=document.getElementById("live-stop");
let epoch=0;
const local=location.protocol==="http:"&&location.hostname==="127.0.0.1"&&location.pathname.startsWith("/portal/twin/")&&new URLSearchParams(location.search).get("live")==="1";
if(local){start.hidden=false;stop.hidden=false;start.addEventListener("click",()=>{++epoch;});}
select.addEventListener("change",async()=>{
  const id=++epoch,scenario=select.value;
  if(!/^(native-)?(nominal|stale|invalid|duplicate)$/.test(scenario))return;
  try{
    const r=await fetch("../evidence/"+scenario+".json",{credentials:"same-origin"});
    if(!r.ok)throw Error("recording unavailable");
    const blob=await r.blob();if(id!==epoch)return;
    const dt=new DataTransfer();
    dt.items.add(new File([blob],scenario+".json",{type:"application/json"}));
    const input=document.getElementById("record");input.files=dt.files;input.dispatchEvent(new Event("change"));
  }catch(e){if(id===epoch)document.getElementById("status").textContent="UNAVAILABLE — "+e.message;}
});
document.getElementById("record").addEventListener("change",()=>{++epoch;});
select.dispatchEvent(new Event("change"));
