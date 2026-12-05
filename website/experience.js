/* Original procedural 3D concept. No remote assets, vehicle telemetry or external rendering dependencies. */
"use strict";
(() => {
  const $ = id => document.getElementById(id);
  const scene = $("vehicle-scene"), canvas = $("vehicle-canvas"), viewport = $("vehicle-viewport");
  const controls = $("model-controls");
  document.querySelectorAll("[data-profile-filter]").forEach(button => button.addEventListener("click", () => {
    const filter = button.dataset.profileFilter;
    document.querySelectorAll("[data-profile-filter]").forEach(b => b.setAttribute("aria-pressed", String(b === button)));
    document.querySelectorAll("[data-profile-group]").forEach(group => {
      group.hidden = filter !== "all" && group.dataset.profileGroup !== filter;
    });
  }));
  document.querySelectorAll(".profile").forEach(card => card.addEventListener("toggle", () => {
    if (card.open) document.querySelectorAll(".profile[open]").forEach(other => { if (other !== card) other.open = false; });
  }));
  const adoption = $("adoption-explorer");
  const modes = {
    reference:["Reference stack","Evaluate the applicable reference configuration; no automatic qualification."],
    selective:["ZARC components","Compose selected ZARC components alongside the existing stack; admission is configuration-specific."],
    exchange:["Offline exchange","Keep the product stack and exchange scoped engineering evidence; no vehicle runtime required."]
  };
  document.querySelectorAll("[data-adoption]").forEach(button => button.addEventListener("click", () => {
    const mode = button.dataset.adoption;
    adoption.dataset.mode = mode;
    $("adoption-label").textContent = modes[mode][0];
    $("adoption-caption").textContent = modes[mode][1];
    document.querySelectorAll("[data-adoption]").forEach(b=>b.setAttribute("aria-pressed",String(b===button)));
  }));
  if (!canvas || !canvas.getContext) return;
  const ctx = canvas.getContext("2d");
  if (!ctx) return;
  const fallback = viewport.querySelector("svg");
  let yaw = -.48, zoom = 1, cutaway = true, drag = null, frame = 0, lastPhase = 0;
  let width = 0, height = 0, selected = null, activeTopology = null;
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  const faces = [], wheelFaces = [];
  const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
  // X: longitudinal, Y: lateral, Z: height. Concept proportions, not CAD dimensions.
  function shell(rings, colors, target) {
    for(let i=0;i<rings.length-1;i++) {
      const [x,w,z,t]=rings[i], [nx,nw,nz,nt]=rings[i+1];
      const a=[[x,-w,z],[x,w,z],[x,w,t],[x,-w,t]], b=[[nx,-nw,nz],[nx,nw,nz],[nx,nw,nt],[nx,-nw,nt]];
      for(let j=0;j<4;j++)target.push({p:[a[j],a[(j+1)%4],b[(j+1)%4],b[j]],color:colors[j]});
    }
  }
  shell([[-2.35,.72,.28,.58],[-2.05,.94,.18,.79],[-1.45,1.03,.22,.85],[1.45,1.03,.22,.83],[2.12,.91,.20,.72],[2.38,.67,.29,.51]],["#142b40","#274c65","#6b9eb6","#345a73"],faces);
  shell([[-1.28,.86,.81,.82],[-.65,.78,.85,1.40],[.65,.75,.84,1.44],[1.45,.84,.82,.84]],["#152739","#1f4d65","#77a1b5","#183f57"],faces);
  for(const x of [-1.43,1.43])for(const side of [-1,1]){
    const y=side*1.03, r=.40, z=.40;
    for(let k=0;k<24;k++){
      const a=k*Math.PI/12,b=(k+1)*Math.PI/12, p=(angle,yy,rr)=>[x+Math.cos(angle)*rr,yy,z+Math.sin(angle)*rr];
      wheelFaces.push({p:[p(a,y-.13,r),p(b,y-.13,r),p(b,y+.13,r),p(a,y+.13,r)],color:k%2?"#14222f":"#253748"});
      const outer=y+side*.135;
      wheelFaces.push({p:[[x,outer,z],p(a,outer,r*.91),p(b,outer,r*.91)],color:k%3===0?"#a5bac6":"#354e60"});
      wheelFaces.push({p:[[x,outer+side*.005,z],p(a,outer+side*.005,r*.26),p(b,outer+side*.005,r*.26)],color:"#a1c4d2"});
    }
  }
  const topologies={
    distributed:{nodes:[[-1.7,-.64,.77,"ECU"],[-1.7,.64,.77,"ECU"],[0,-.67,.82,"ECU"],[0,.67,.82,"ECU"],[1.65,-.64,.77,"ECU"],[1.65,.64,.77,"ECU"]],edges:[[0,2],[2,4],[1,3],[3,5],[2,3]]},
    zonal:{nodes:[[-1.58,-.55,.82,"ZONE"],[1.58,.55,.82,"ZONE"],[0,0,.92,"GATEWAY"],[.58,-.22,1.10,"HOST"]],edges:[[0,2],[1,2],[2,3]]},
    central:{nodes:[[-1.65,-.63,.8,"I/O"],[1.65,.63,.8,"I/O"],[0,0,.99,"HPC"],[.63,-.43,.93,"RT"],[0,0,2.0,"CLOUD"]],edges:[[0,2],[1,2],[2,3],[2,4]]}
  };
  const componentDescriptions = {
    ECU:"Existing local controller. Optional adapter or evidence exchange.",
    ZONE:"Zone controller terminates local I/O. Product-specific local authority remains.",
    GATEWAY:"Declared network mapping and boundary; no automatic interoperability claim.",
    HOST:"Optional host or broker integration. Host isolation needs evidence.",
    "I/O":"Local sensors and actuators; physical authority remains product-owned.",
    HPC:"Central heterogeneous compute. AI proposals remain advisory.",
    RT:"Independent real-time domain with explicit timing and resource allocation.",
    CLOUD:"External backend; not a mandatory ZARC-hosted service."
  };
  function componentButtons(){
    const key=scene.dataset.topology;
    if(activeTopology===key)return;
    activeTopology=key;selected=null;
    const group=$("component-controls"), info=$("component-info");
    group.replaceChildren();
    [...new Set((topologies[key]||topologies.zonal).nodes.map(n=>n[3]))].forEach(name=>{
      const button=document.createElement("button");button.type="button";button.textContent=name;button.setAttribute("aria-pressed","false");
      button.addEventListener("click",()=>{
        selected=selected===name?null:name;
        Array.from(group.children).forEach(b=>b.setAttribute("aria-pressed",String(b.textContent===selected)));
        info.textContent=selected?componentDescriptions[selected]:"Select a component to inspect its boundary.";
        refresh();
      });
      group.append(button);
    });
    group.hidden=false;info.hidden=false;info.textContent="Select a component to inspect its boundary.";
  }
  function project(p){
    const c=Math.cos(yaw),s=Math.sin(yaw), x=p[0]*c-p[1]*s, y=p[0]*s+p[1]*c;
    const unit=Math.min(width/6.1,height/3.5)*zoom;
    const depth=y*.8+p[2]*.55, perspective=1+depth*.035;
    return {x:width/2+x*unit*perspective,y:height*.66+(y*.49-p[2]*.87)*unit*perspective,d:depth};
  }
  function polygon(face, opacity=1) {
    const ps=face.p.map(project);
    ctx.beginPath();ps.forEach((p,i)=>i?ctx.lineTo(p.x,p.y):ctx.moveTo(p.x,p.y));ctx.closePath();
    ctx.globalAlpha=opacity;ctx.fillStyle=face.color;ctx.fill();ctx.strokeStyle="#8bb4ca";ctx.lineWidth=.55;ctx.stroke();ctx.globalAlpha=1;
  }
  function draw(phase){
    if (!width || !height) return;
    ctx.clearRect(0,0,width,height);
    const grid=ctx.createRadialGradient(width*.5,height*.55,0,width*.5,height*.55,width*.47);
    grid.addColorStop(0,"#15384c");grid.addColorStop(1,"#08131f");ctx.fillStyle=grid;ctx.fillRect(0,0,width,height);
    ctx.strokeStyle="#214556";ctx.lineWidth=.7;
    for(let i=-5;i<=5;i++){
      const a=project([i*.65,-3.3,0]),b=project([i*.65,3.3,0]),c=project([-3.3,i*.65,0]),d=project([3.3,i*.65,0]);
      ctx.beginPath();ctx.moveTo(a.x,a.y);ctx.lineTo(b.x,b.y);ctx.moveTo(c.x,c.y);ctx.lineTo(d.x,d.y);ctx.stroke();
    }
    const model=[...faces.map(f=>({...f,alpha:cutaway?.28:1})),...wheelFaces.map(f=>({...f,alpha:1}))];
    model.sort((a,b)=>a.p.reduce((n,p)=>n+project(p).d,0)/a.p.length-b.p.reduce((n,p)=>n+project(p).d,0)/b.p.length);
    model.forEach(f=>polygon(f,f.alpha));
    const topology=topologies[scene.dataset.topology]||topologies.zonal;
    const nodes=topology.nodes.map(n=>project(n));
    const zarc=scene.dataset.zarc==="on";
    ctx.strokeStyle=zarc?"#5af5de":"#9eb1c5";ctx.lineWidth=1.6;
    topology.edges.forEach(([a,b],i)=>{
      const p=nodes[a],q=nodes[b];ctx.beginPath();ctx.moveTo(p.x,p.y);ctx.lineTo(q.x,q.y);ctx.stroke();
      const f=(phase+i*.17)%1;ctx.beginPath();ctx.arc(p.x+(q.x-p.x)*f,p.y+(q.y-p.y)*f,3,0,Math.PI*2);ctx.fillStyle=ctx.strokeStyle;ctx.fill();
    });
    topology.nodes.forEach((n,i)=>{
      const p=nodes[i];ctx.fillStyle="#0a1e2b";ctx.strokeStyle=zarc?"#51f2df":"#b3c5d3";
      if(selected===n[3]){ctx.strokeStyle="#f3b66b";ctx.lineWidth=3;}else ctx.lineWidth=1.5;
      ctx.fillRect(p.x-21,p.y-10,42,20);ctx.strokeRect(p.x-21,p.y-10,42,20);
      ctx.fillStyle="#eaf7fa";ctx.font="bold 10px system-ui";ctx.textAlign="center";ctx.textBaseline="middle";ctx.fillText(n[3],p.x,p.y);
    });
    ctx.textAlign="left";ctx.textBaseline="alphabetic";ctx.fillStyle=zarc?"#51f2df":"#a9bdca";ctx.font="bold 12px system-ui";ctx.fillText(zarc?"OPTIONAL ZARC · CONCEPT":"EXISTING STACK · CONCEPT",12,20);
  }
  function resize(){
    const r=canvas.getBoundingClientRect(); if(!r.width||!r.height)return;
    const ratio=Math.min(2,window.devicePixelRatio||1);width=r.width;height=r.height;
    canvas.width=Math.round(width*ratio);canvas.height=Math.round(height*ratio);ctx.setTransform(ratio,0,0,ratio,0,0);draw(lastPhase);
  }
  let visible=true;
  function tick(time){
    if(!reduced.matches&&scene.dataset.paused!=="true")lastPhase=(time/1300)%1;
    draw(lastPhase);
    frame=visible&&!reduced.matches&&scene.dataset.paused!=="true"?requestAnimationFrame(tick):0;
  }
  function refresh(){componentButtons();draw(lastPhase);if(!frame&&visible&&!reduced.matches&&scene.dataset.paused!=="true")frame=requestAnimationFrame(tick);}
  canvas.hidden=false;controls.hidden=false;fallback.hidden=true;
  resize();
  if("ResizeObserver" in window)new ResizeObserver(resize).observe(canvas);else window.addEventListener("resize",resize);
  if("IntersectionObserver" in window)new IntersectionObserver(entries=>{
    visible=entries[0].isIntersecting;
    if(!visible&&frame){cancelAnimationFrame(frame);frame=0;}else refresh();
  }).observe(canvas);
  if(reduced.addEventListener)reduced.addEventListener("change",()=>{if(frame){cancelAnimationFrame(frame);frame=0;}refresh();});
  document.querySelectorAll("[data-view]").forEach(button=>button.addEventListener("click",()=>{
    switch(button.dataset.view){
      case "left":yaw-=.26;break;case "right":yaw+=.26;break;
      case "zoom-in":zoom=clamp(zoom+.15,.65,1.45);break;case "zoom-out":zoom=clamp(zoom-.15,.65,1.45);break;
      case "cutaway":cutaway=!cutaway;button.setAttribute("aria-pressed",String(cutaway));break;
      case "reset":yaw=-.48;zoom=1;cutaway=true;document.querySelector('[data-view="cutaway"]').setAttribute("aria-pressed","true");break;
    }refresh();
  }));
  canvas.addEventListener("pointerdown",event=>{drag=event.clientX;canvas.setPointerCapture(event.pointerId);});
  canvas.addEventListener("pointermove",event=>{if(drag!==null){yaw+=(event.clientX-drag)*.009;drag=event.clientX;refresh();}});
  ["pointerup","pointercancel","lostpointercapture"].forEach(name=>canvas.addEventListener(name,()=>{drag=null;}));
  new MutationObserver(refresh).observe(scene,{attributes:true,attributeFilter:["data-topology","data-zarc","data-paused"]});
  refresh();
})();
