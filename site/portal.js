// SPDX-License-Identifier: MIT
const $=id=>document.getElementById(id);
const el=(tag,text,cls)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n};
const json=async path=>{const r=await fetch(path,{credentials:"same-origin"});if(!r.ok)throw Error("Data unavailable: "+path);return r.json()};
const query=()=>new URLSearchParams(location.search).get("q")||"";
const normalize=s=>String(s).normalize("NFKC").toLowerCase();
const includes=(value,q)=>normalize(value).includes(normalize(q));
function debounced(fn){let t;return()=>{clearTimeout(t);t=setTimeout(fn,120)}}
function error(id,e){if($(id))$(id).textContent="Unavailable: "+e.message}
async function requirements(){
  const data=await json("requirements.json"),q=$("req-query"),status=$("req-status"),results=$("req-results");
  q.value=query();
  const render=()=>{
    const terms=normalize(q.value).trim().split(/\s+/).filter(Boolean);
    const rows=data.rows.filter(r=>(!status.value||r.Mapping_status===status.value)&&terms.every(t=>includes(Object.values(r).join(" "),t)));
    $("req-count").textContent=rows.length+" requirements · "+data.source_commit.slice(0,12);
    results.replaceChildren();
    for(const r of rows){
      const detail=el("details",undefined,"req-item"),summary=el("summary",r.Requirement_ID+" · "+r.Domain+" · "+r.Mapping_status);
      detail.append(summary,el("p",r.Requirement));const dl=el("dl");
      for(const key of ["Level","Parent","Need_links","Scope","Owner","Verification_ID","Verification_method","Acceptance","Candidate_implementation_paths","Scope_and_remaining_gap","Evidence","Independent_review"]){
        dl.append(el("dt",key),el("dd",r[key]||"Not recorded"));
      }
      detail.append(dl);
      if(r.Candidate_implementation_paths){
        const paths=el("ul");
        for(const p of r.Candidate_implementation_paths.split(";").map(s=>s.trim()).filter(Boolean)){
          if(!/^[A-Za-z0-9_./-]+$/.test(p)||p.split("/").includes(".."))continue;
          const a=el("a",p);a.href="https://github.com/zarc-labs/ZARC/blob/"+data.source_commit+"/"+p.split("/").map(encodeURIComponent).join("/");
          const li=el("li");li.append(a);paths.append(li);
        }
        detail.append(paths);
      }
      results.append(detail);
    }
  };
  q.addEventListener("input",debounced(render));status.addEventListener("change",render);render();
}
async function search(){
  const rows=await json("search.json"),q=$("search-query"),results=$("search-results");
  q.value=query();
  const render=()=>{
    const terms=normalize(q.value).trim().split(/\s+/).filter(Boolean);
    results.replaceChildren();
    if(!terms.length){$("search-count").textContent="Enter search terms.";return}
    const matches=rows.filter(r=>terms.every(t=>includes(r.title+" "+r.path+" "+r.text,t)));
    $("search-count").textContent=matches.length+" matches; showing up to 100";
    for(const r of matches.slice(0,100)){
      const a=el("a",r.title);a.href=r.url;
      const item=el("article",undefined,"search-item"),h=el("h2");h.append(a);
      const idx=normalize(r.text).indexOf(terms[0]);
      item.append(h,el("p",r.path,"meta"),el("p",r.text.slice(Math.max(0,idx-50),Math.max(0,idx-50)+240)));results.append(item);
    }
  };q.addEventListener("input",debounced(render));render();
}
async function graph(){
  const graphs=await json("architecture.json"),layout=$("layout"),component=$("component");
  const render=()=>{
    const g=graphs[layout.value],d=$("graph");d.replaceChildren();
    for(const n of g.nodes){
      const box=el("section",undefined,"zone");
      box.append(el("h3",n.id),el("p",n.board));
      for(const c of g.components.filter(c=>c.node===n.id))box.append(el("p",c.id+" · "+c.version));
      d.append(box);
    }
    for(const r of g.routes)d.append(el("p",r.source.join(".")+" → "+r.sink.join(".")+" · "+r.transport,"route"));
    const c=g.components.find(c=>c.id===component.value);
    $("allocation").textContent=JSON.stringify({component:c,owned:g.resource_owners.filter(r=>r.component===c.id),wake_order:g.wake_order,qualification_asserted:false,fixture:"Synthetic test inventory; not extracted hardware"},null,2);
  };layout.addEventListener("change",render);component.addEventListener("change",render);render();
}
async function wasm(){
  const status=$("wasm-status");
  const response=await fetch("controller.wasm",{credentials:"same-origin"});if(!response.ok)throw Error("WebAssembly not published");
  const {instance}=await WebAssembly.instantiate(await response.arrayBuffer(),{});
  const api=instance.exports;if(typeof api.zarc_step!=="function"||typeof api.zarc_reset!=="function")throw Error("Missing controller exports");
  const reset=()=>{api.zarc_reset();status.textContent="Ready — synthetic controller reset.";};
  reset();$("step").disabled=false;$("reset").disabled=false;
  $("reset").addEventListener("click",reset);
  $("step").addEventListener("click",()=>{
    const n=Number($("temperature").value);
    if($("temperature").value===""||!Number.isFinite(n)||n< -40||n>125){status.textContent="Enter a temperature from -40 to 125 °C.";return}
    const result=api.zarc_step(Math.round(n*1000),$("quality").checked?1:0)>>>0;
    status.textContent="Simulated demand: "+(result&65535)+" ‰; fault code: "+(result>>>16)+".";
  });
}
if($("req-query"))requirements().catch(e=>error("req-count",e));
if($("search-query"))search().catch(e=>error("search-count",e));
if($("layout"))graph().catch(e=>error("graph",e));
if($("wasm-status"))wasm().catch(e=>error("wasm-status",e));
if($("hardware-query"))$("hardware-query").addEventListener("input",()=>{for(const r of $("hardware").querySelectorAll("tbody tr"))r.hidden=!includes(r.textContent,$("hardware-query").value)});
