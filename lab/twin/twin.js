// SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
// SPDX-License-Identifier: MIT
import * as THREE from "three";
import {OrbitControls} from "three/addons/controls/OrbitControls.js";
import {GLTFLoader} from "three/addons/loaders/GLTFLoader.js";
import {GLTFExporter} from "three/addons/exporters/GLTFExporter.js";
import {inspectAsset,validateRecord,MAX_ASSET} from "./contracts.js";
const el=id=>document.getElementById(id);
let record=null, model=null, scene=null, renderer=null, camera=null, controls=null, indicator=null;
let recordingEpoch=0, assetEpoch=0, connection=null, liveMode=false;
function mesh(shape,color,x,y,z){
  const m=new THREE.Mesh(shape,new THREE.MeshStandardMaterial({color}));
  m.position.set(x,y,z);return m;
}
function defaultVehicle(){
  const g=new THREE.Group();g.name="IllustrativeVehicle";
  g.add(mesh(new THREE.BoxGeometry(4.2,.65,1.8),0x466a90,0,.65,0));
  g.add(mesh(new THREE.BoxGeometry(2.2,.65,1.5),0x92aec7,-.15,1.2,0));
  for(const x of [-1.4,1.4])for(const z of [-.95,.95]){
    const wheel=mesh(new THREE.CylinderGeometry(.36,.36,.25,20),0x20262c,x,.36,z);
    wheel.rotation.x=Math.PI/2;g.add(wheel);
  }return g;
}
function redraw(){if(renderer){controls.update();renderer.render(scene,camera)}}
function init(){
  model=defaultVehicle();
  try{
    scene=new THREE.Scene();scene.background=new THREE.Color(0xe8eef3);
    camera=new THREE.PerspectiveCamera(42,1,.1,100);camera.position.set(5,3.8,5);
    renderer=new THREE.WebGLRenderer({antialias:true});
    renderer.setPixelRatio(Math.min(window.devicePixelRatio,2));
    el("viewport").append(renderer.domElement);
    controls=new OrbitControls(camera,renderer.domElement);controls.target.set(0,.8,0);
    controls.addEventListener("change",()=>renderer.render(scene,camera));
    scene.add(new THREE.HemisphereLight(0xffffff,0x65727c,2));
    const light=new THREE.DirectionalLight(0xffffff,2);light.position.set(5,8,2);scene.add(light);
    scene.add(model);scene.add(new THREE.GridHelper(12,12,0x99a9b5,0xc0ccd4));
    indicator=mesh(new THREE.SphereGeometry(.18,16,12),0x888888,0,2.1,0);scene.add(indicator);
    const resize=()=>{const v=el("viewport");renderer.setSize(Math.max(v.clientWidth,1),Math.max(v.clientHeight,1),false);camera.aspect=v.clientWidth/Math.max(v.clientHeight,1);camera.updateProjectionMatrix();redraw()};
    new ResizeObserver(resize).observe(el("viewport"));resize();
    el("render-status").textContent="3D view available — drag to rotate, scroll to zoom";
  }catch(e){
    renderer=null;el("render-status").textContent="3D unavailable — recorded values remain visible below";
  }
}
function dispose(object){object?.traverse(o=>{if(o.isMesh){o.geometry?.dispose();for(const m of Array.isArray(o.material)?o.material:[o.material])m?.dispose()}})}
function show(){
  el("data").replaceChildren();
  if(!record){el("status").textContent="UNAVAILABLE — no usable recording";el("identity").textContent="No provider identity";el("generation").disabled=true;
    if(indicator)indicator.material.color.setHex(0x888888);redraw();return;}
  const f=record.frames[Number(el("generation").value)];
  el("status").textContent=(liveMode?"RUNNING SYNTHETIC — provisional until oracle completion":"RECORDED / SIMULATED — not live")+(f.fault!==0?" — fault "+f.fault:"");
  const values={"Generation":f.generation,"Logical time (ms)":f.now_ms,"Measured logical time (ms)":f.measured_ms,
    "Raw temperature (m°C)":f.temperature_mc,"Raw input quality":f.input_quality===1?"VALID flag":"INVALID flag",
    "Reference simulated demand (‰)":f.simulated_demand_permille,"Reference fault":f.fault,"Sequence":f.sequence};
  for(const [name,value] of Object.entries(values)){
    const row=document.createElement("tr"),th=document.createElement("th"),td=document.createElement("td");
    th.textContent=name;td.textContent=String(value);row.append(th,td);el("data").append(row);
  }
  el("identity").textContent="Provider: "+record.provider+"\nScenario: "+record.scenario+"\nSource: "+record.source_commit+
    "\nBinary SHA-256: "+record.binary_sha256+"\n"+record.limitations;
  if(indicator)indicator.material.color.setHex(f.fault?0xd34b43:f.simulated_demand_permille?0x258d58:0x888888);
  redraw();
}
el("record").addEventListener("change",async e=>{
  disconnect();const id=++recordingEpoch;record=null;show();
  try{
    const file=e.target.files[0];if(!file||file.size>65536)throw Error("recording size");
    const candidate=validateRecord(JSON.parse(await file.text()));
    if(id!==recordingEpoch)return;
    record=candidate;el("generation").max=String(record.frames.length-1);el("generation").value="0";el("generation").disabled=false;show();
  }catch(e){if(id===recordingEpoch){record=null;show();el("status").textContent="UNAVAILABLE — rejected recording: "+e.message}}
});
el("generation").addEventListener("input",show);
el("geometry").addEventListener("change",async e=>{
  const id=++assetEpoch;let candidate=null;
  try{
    const file=e.target.files[0];if(!file||file.size>MAX_ASSET)throw Error("geometry size");
    const buffer=await file.arrayBuffer(), info=inspectAsset(buffer);
    const gltf=await new GLTFLoader().parseAsync(info.glb?buffer:JSON.stringify(info.doc),"");
    candidate=gltf.scene;let vertices=0;
    candidate.traverse(o=>{if(o.isMesh){const p=o.geometry.getAttribute("position");
      vertices+=p.count;for(let i=0;i<p.count;i++)if(![p.getX(i),p.getY(i),p.getZ(i)].every(v=>Number.isFinite(v)&&Math.abs(v)<=10000))throw Error("geometry coordinate bounds");
      const index=o.geometry.index;if(index)for(let i=0;i<index.count;i++)if(index.getX(i)>=p.count)throw Error("geometry index bounds");
    }});
    const box=new THREE.Box3().setFromObject(candidate),size=box.getSize(new THREE.Vector3()),center=box.getCenter(new THREE.Vector3());
    if(!vertices||vertices>100000||![size.x,size.y,size.z,center.x,center.y,center.z].every(Number.isFinite)||Math.max(size.x,size.y,size.z)>10000||center.length()>10000)throw Error("geometry extent");
    if(id!==assetEpoch){dispose(candidate);return}
    if(scene)scene.remove(model);dispose(model);model=candidate;if(scene)scene.add(model);
    el("geometry-status").textContent="Imported local geometry — no physical signal binding";redraw();
  }catch(e){if(candidate)dispose(candidate);if(id===assetEpoch)el("geometry-status").textContent="Rejected geometry: "+e.message}
});
async function save(binary){
  el("geometry-status").textContent="Exporting geometry";
  try{
    const result=await new GLTFExporter().parseAsync(model,{binary,onlyVisible:true});
    const bytes=binary?result:new TextEncoder().encode(JSON.stringify(result)).buffer;
    inspectAsset(bytes);
    const url=URL.createObjectURL(new Blob([bytes],{type:binary?"model/gltf-binary":"model/gltf+json"}));
    const link=document.createElement("a");link.href=url;link.download=binary?"zarc-reference.glb":"zarc-reference.gltf";document.body.append(link);link.click();link.remove();
    setTimeout(()=>URL.revokeObjectURL(url),2000);
    el("geometry-status").textContent="Exported illustrative geometry only";
  }catch(e){el("geometry-status").textContent="Export failed: "+e.message}
}
el("export-glb").addEventListener("click",()=>save(true));
el("export-gltf").addEventListener("click",()=>save(false));
function disconnect(){
  if(connection){connection.close();connection=null}
  liveMode=false;el("live-stop").disabled=true;el("live-start").disabled=false;
}
function failLive(message){
  disconnect();record=null;show();el("status").textContent="UNAVAILABLE — "+message;
}
el("live-stop").addEventListener("click",()=>failLive("execution disconnected"));
el("live-start").addEventListener("click",()=>{
  ++recordingEpoch;disconnect();record=null;show();liveMode=true;
  el("live-start").disabled=true;el("live-stop").disabled=false;
  el("status").textContent="WAITING — running synthetic reference";
  let metadata=null,epoch=null,frames=[],done=false;
  const source=new EventSource("/live-events");connection=source;
  const receive=(name,fn)=>source.addEventListener(name,e=>{
    if(connection!==source)return;
    try{if(e.data.length>8192)throw Error("event size");fn(JSON.parse(e.data),e)}
    catch(error){failLive(error.message)}
  });
  receive("execution",data=>{
    if(metadata||data.mode!=="live-synthetic-execution"||data.frame_count!==5||
       typeof data.execution_id!=="string"||!/^[a-f0-9]{32}$/.test(data.execution_id))throw Error("execution metadata");
    const {execution_id,mode,frame_count,...meta}=data;metadata=meta;epoch=execution_id;
  });
  receive("frame",(data,e)=>{
    if(!metadata||done||data.execution_id!==epoch||frames.length>=5||
       e.lastEventId!==epoch+":"+frames.length)throw Error("execution identity or generation");
    frames.push(data.frame);record=validateRecord({...metadata,frames:[...frames]});
    el("generation").max=String(frames.length-1);el("generation").value=String(frames.length-1);
    el("generation").disabled=true;show();
  });
  receive("complete",data=>{
    if(done||!metadata||data.execution_id!==epoch||frames.length!==5||data.frame_count!==5||
       data.oracle!=="exact"||data.live!==false)throw Error("completion mismatch");
    done=true;disconnect();el("generation").disabled=false;show();
    el("status").textContent="COMPLETE — synthetic execution oracle passed"+(frames[4].fault?" — fault "+frames[4].fault:"");
  });
  receive("execution-error",()=>failLive("producer or oracle failed"));
  source.onerror=()=>{if(connection===source&&!done)failLive("execution stream interrupted")};
});
init();show();
