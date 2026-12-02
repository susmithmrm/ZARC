const fs=require("node:fs"),path=require("node:path"),vm=require("node:vm"),assert=require("node:assert/strict");
const elements={};
class Element{
 constructor(tag){this.tagName=tag;this.dataset={};this.textContent="";this.value="http://127.0.0.1:8765/snapshot";this.events={};this.children=[];this.attributes={};}
 addEventListener(k,fn){this.events[k]=fn;}
 setAttribute(k,v){this.attributes[k]=v;}
 append(...nodes){this.children.push(...nodes);}
 replaceChildren(...nodes){this.children=[...nodes];}
}
for(const id of ["telemetry-endpoint","telemetry-connect","telemetry-state","telemetry-sample","telemetry-quality","telemetry-epoch","telemetry-simulated-state","telemetry-simulated-channels"])elements[id]=new Element(id);
let now=10000;
const context={document:{getElementById:id=>elements[id],createElement:tag=>new Element(tag)},Date:{now:()=>now},setInterval:()=>1,clearInterval:()=>{},fetch:async()=>({ok:false})};
vm.runInNewContext(fs.readFileSync(path.join(__dirname,"..","..","site","telemetry.js"),"utf8"),context);
assert.equal(elements["telemetry-state"].dataset.state,"simulated");
assert.match(elements["telemetry-state"].textContent,/SIMULATED/);
context.zarcTelemetry.render({schema:1,provenance:"simulated_controller",status:"COMPLETED",value:1,quality:1,generation:8,boot:42,captured_at_ms:now});
assert.equal(elements["telemetry-state"].dataset.state,"live");
assert.match(elements["telemetry-state"].textContent,/LIVE.*simulated reference controller/);
assert.equal(elements["telemetry-sample"].textContent,"ON");
assert.equal(elements["telemetry-epoch"].textContent,"42 / 8");
now+=2000;context.zarcTelemetry.freshness();
assert.equal(elements["telemetry-state"].dataset.state,"stale");
assert.match(elements["telemetry-state"].textContent,/STALE/);
context.zarcTelemetry.render({schema:1,provenance:"simulated_controller",status:"COMPLETED",value:0,quality:2,generation:9,boot:42,captured_at_ms:now});
assert.equal(elements["telemetry-state"].dataset.state,"stale");
assert.equal(elements["telemetry-quality"].textContent,"STALE");
const channels=Array.from({length:50},(_,i)=>({id:`BENCH-${String(i+1).padStart(3,"0")}`,name:`Signal ${i+1}`,group:"reference",direction:"input",source:"deterministic_reference_scenario",value:i===0?0:i,unit:"count",quality:"SIMULATED",sample_tick_ms:0,provenance:"simulated_reference_bench",value_min:0,value_max:49}));
const catalogue={schema:1,catalogue_id:"reference-bench-50-v1",status:"SIMULATED",provenance:"simulated_reference_bench",sample_tick_ms:0,channels};
assert.equal(context.zarcTelemetry.renderSimulatedCatalogue(catalogue),true);
assert.match(elements["telemetry-simulated-state"].textContent,/SIMULATED.*separate from controller feedback/);
const table=elements["telemetry-simulated-channels"].children[0];
assert.equal(table.tagName,"table");
assert.equal(table.children[1].children.length,50);
for(const row of table.children[1].children){
 assert.equal(row.dataset.provenance,"simulated_reference_bench");
 assert.equal(row.children[4].dataset.provenance,"simulated");
 assert.match(row.children[4].textContent,/SIMULATED/);
}
assert.equal(context.zarcTelemetry.renderSimulatedCatalogue({...catalogue,provenance:"simulated_controller"}),false);
assert.equal(context.zarcTelemetry.renderSimulatedCatalogue({...catalogue,channels:channels.slice(0,49)}),false);
const record={schema:2,provenance:"external_bench_observation",channels:[{id:"BENCH-021",unit:"state",value:1,quality:"VALID",captured_at_ms:now,source:"fixture"}]};
assert.equal(context.zarcTelemetry.validateObservation(record,now).length,1);
assert.equal(context.zarcTelemetry.inspectObservation(record,now+2000).reported[0].displayQuality,"STALE");
assert.equal(context.zarcTelemetry.inspectObservation(record,now-1).reported[0].displayQuality,"FUTURE");
assert.equal(context.zarcTelemetry.inspectObservation({...record,channels:[{...record.channels[0],quality:"FAULT"}]},now).reported[0].displayQuality,"FAULT");
assert.equal(context.zarcTelemetry.validateObservation({...record,channels:[{...record.channels[0],value:.5}]},now),null);
assert.equal(context.zarcTelemetry.validateObservation(record,now+2000).length,0);
assert.equal(context.zarcTelemetry.validateObservation(record,now-1).length,0);
assert.equal(context.zarcTelemetry.validateObservation({...record,channels:[{...record.channels[0],value:2}]},now),null);
assert.equal(context.zarcTelemetry.validateObservation({...record,channels:[...record.channels,...record.channels]},now),null);
assert.equal(context.zarcTelemetry.validateObservation(record,now+2000,true).length,1);
assert.equal(context.zarcTelemetry.validateReplay(record).length,1);
assert.equal(context.zarcTelemetry.validateReplay({schema:3,provenance:"recorded_bench_observations",frames:[record,record]}).length,2);
assert.equal(context.zarcTelemetry.validateReplay({schema:3,provenance:"recorded_bench_observations",frames:Array(121).fill(record)}),null);
assert.equal(context.zarcTelemetry.validateReplay({schema:3,provenance:"recorded_bench_observations",frames:[record,{}]}),null);
const rt={provenance:"virtual_lab_only",timebase:"logical_ms",tick:0,boot:1,sequence:1,capability:1,value:1,quality:1,ready:true,generation:1,sample_tick:0,source_sequence:1};
const jsonl=rows=>rows.map(r=>JSON.stringify(r)).join("\n");
const frames=context.zarcTelemetry.parseRuntimeReplay(jsonl([rt,{...rt,tick:50,sample_tick:50,sequence:2,value:2,source_sequence:2}]));
assert.equal(frames.length,2);
assert.equal(frames[1].provenance,"virtual_runtime_replay");
assert.equal(context.zarcTelemetry.inspectObservation(frames[1],0,true).valid[0].value,1);
assert.equal(context.zarcTelemetry.validateObservation(frames[1],0),null);
assert.equal(context.zarcTelemetry.parseRuntimeReplay(jsonl([rt,rt])),null);
assert.equal(context.zarcTelemetry.parseRuntimeReplay(jsonl([{...rt,quality:1,value:3}])),null);
assert.equal(context.zarcTelemetry.parseRuntimeReplay(jsonl([{...rt,capability:2}])),null);
assert.equal(context.zarcTelemetry.parseRuntimeReplay(jsonl([rt,{...rt,tick:50,boot:2}])),null);
assert.equal(context.zarcTelemetry.parseRuntimeReplay(jsonl(Array(121).fill(rt))),null);
for(const kind of ["automatic","parking","weather","body","fault","manual"]){
 const rows=context.zarcTelemetry.simulatedChannelsAt(17,kind);
 assert.equal(rows.length,50);assert.ok(rows.every(row=>row.quality==="SIMULATED"));
}
assert.equal(context.zarcTelemetry.simulatedChannelsAt(17,"fault").find(c=>c.id==="BENCH-046").value,0);
assert.equal(context.zarcTelemetry.simulatedChannelsAt(17,"manual",new Map([["BENCH-021",1]])).find(c=>c.id==="BENCH-021").value,1);
console.log("Sedan telemetry provenance, freshness and scenario contracts passed");

/* Real-browser integration against the actual local Python bridge.
 * Synthetic CI fixture only, not hardware. */
if(typeof process!=="undefined"&&process.argv.includes("--browser")){
 async function browserIntegration(){
  const {spawn}=require("node:child_process"),os=require("node:os");
  const root=path.resolve(__dirname,"..",".."),directory=fs.mkdtempSync(path.join(os.tmpdir(),"zarc-studio-"));
  const signalFile=path.join(directory,"snapshot.json"),origin="http://127.0.0.1:8000";
  const delay=ms=>new Promise(resolve=>setTimeout(resolve,ms));
  let bridge,chrome,ws,publisher,port=0,door=1;
  const waitFor=async(fn,label,timeout=10000)=>{const end=Date.now()+timeout;let lastError;while(Date.now()<end){try{const result=await fn();if(result)return result;}catch(e){lastError=e;}await delay(100);}throw Error(label+" timed out"+(lastError?": "+lastError:""));};
  const frame=(value,capture=Date.now())=>({schema:2,provenance:"external_bench_observation",channels:[
   {id:"BENCH-021",unit:"state",value,quality:"VALID",captured_at_ms:capture,source:"CI synthetic fixture (not hardware)"},
   {id:"BENCH-022",unit:"state",value:0,quality:"VALID",captured_at_ms:capture-5000,source:"CI stale fixture"},
   {id:"BENCH-023",unit:"state",value:1,quality:"FAULT",captured_at_ms:capture,source:"CI fault fixture"}]});
  const publish=()=>{fs.writeFileSync(signalFile+".tmp",JSON.stringify(frame(door)),"utf8");fs.renameSync(signalFile+".tmp",signalFile);};
  try{
   publish();
   bridge=spawn("python",["tools/lab/telemetry_bridge.py","--signal-file",signalFile,"--http-port","0","--allow-origin",origin],{cwd:root,env:{...process.env,PYTHONPATH:path.join(root,"host")},stdio:["ignore","pipe","inherit"]});
   let bridgeOutput="";bridge.stdout.on("data",chunk=>{bridgeOutput+=String(chunk);const match=/127\.0\.0\.1:(\d+)\/snapshot/.exec(bridgeOutput);if(match)port=Number(match[1]);});
   await waitFor(()=>port,"bridge startup");
   const profile=path.join(directory,"chrome");
   const chromePath=process.argv[process.argv.indexOf("--browser")+1];assert.ok(chromePath);
   chrome=spawn(chromePath,["--headless","--no-sandbox","--disable-dev-shm-usage","--remote-debugging-port=0","--user-data-dir="+profile,"about:blank"],{stdio:"ignore"});
   const debugPort=await waitFor(()=>{const p=path.join(profile,"DevToolsActivePort");return fs.existsSync(p)&&Number(fs.readFileSync(p,"utf8").split("\n")[0]);},"browser debugging port");
   const target=await waitFor(async()=>{const tabs=await (await fetch("http://127.0.0.1:"+debugPort+"/json/list")).json();return tabs.find(t=>t.type==="page"&&t.webSocketDebuggerUrl);},"browser target");
   ws=new WebSocket(target.webSocketDebuggerUrl);
   await new Promise((resolve,reject)=>{const timer=setTimeout(()=>reject(Error("DevTools socket timeout")),5000);ws.addEventListener("open",()=>{clearTimeout(timer);resolve();},{once:true});ws.addEventListener("error",()=>{clearTimeout(timer);reject(Error("DevTools socket error"));},{once:true});});
   let next=0;const pending=new Map();
   ws.addEventListener("message",e=>{const msg=JSON.parse(e.data),entry=pending.get(msg.id);if(!entry)return;pending.delete(msg.id);clearTimeout(entry.timer);if(msg.error)entry.reject(Error(msg.error.message));else entry.resolve(msg.result);});
   const cdp=(method,params={})=>new Promise((resolve,reject)=>{const id=++next,timer=setTimeout(()=>{pending.delete(id);reject(Error(method+" timed out"));},5000);pending.set(id,{resolve,reject,timer});ws.send(JSON.stringify({id,method,params}));});
   const evalPage=async expression=>{const reply=await cdp("Runtime.evaluate",{expression,returnByValue:true,awaitPromise:true});if(reply.exceptionDetails)throw Error(reply.exceptionDetails.exception?.description||reply.exceptionDetails.text);return reply.result.value;};
   await cdp("Page.enable");
   const startupUrl=new URL(origin+"/modern-architecture.html");
   startupUrl.searchParams.set("telemetry","http://127.0.0.1:"+port+"/snapshot");
   startupUrl.searchParams.set("connect","1");startupUrl.searchParams.set("twin","external");
   await cdp("Page.navigate",{url:startupUrl.href});
   await waitFor(()=>evalPage("Boolean(globalThis.zarcTelemetry && globalThis.zarcSedan && document.getElementById('twin-signals').children.length===50)"),"studio initialization");
   const status="document.getElementById('twin-status').textContent",overlay="Boolean(document.querySelector('[data-signal=BENCH-021]'))";
   assert.equal(await evalPage("document.getElementById('twin-mode').value"),"external");
   assert.equal(await evalPage("document.getElementById('twin-connect').getAttribute('aria-pressed')"),"true");
   publisher=setInterval(publish,200);publish();
   await waitFor(()=>evalPage(status+".includes('EXTERNAL FEED') && "+overlay),"real HTTP observation and door overlay");
   assert.equal(await evalPage("document.querySelectorAll('#twin-signals [data-quality=FAULT]').length"),1);
   assert.equal(await evalPage("document.querySelectorAll('#twin-signals [data-quality=STALE]').length"),1);
   await evalPage("document.getElementById('twin-record').click()");
   await waitFor(()=>evalPage("!document.getElementById('twin-export').disabled"),"bounded recording");
   door=0;publish();await waitFor(()=>evalPage("!"+overlay),"changed external observation");
   clearInterval(publisher);publisher=null;
   await waitFor(()=>evalPage(status+".includes('STALE')"),"stale observation");
   assert.equal(await evalPage(overlay),false);
   await evalPage("document.getElementById('twin-connect').click()");assert.match(await evalPage(status),/DISCONNECTED/);
   const recording={schema:3,provenance:"recorded_bench_observations",frames:[frame(1,10000),frame(0,10500)]};
   await evalPage("(()=>{const mode=document.getElementById('twin-mode');mode.value='replay';mode.dispatchEvent(new Event('change'));const f=new File(["+JSON.stringify(JSON.stringify(recording))+"],'fixture.json',{type:'application/json'}),dt=new DataTransfer();dt.items.add(f);const input=document.getElementById('twin-file');input.files=dt.files;input.dispatchEvent(new Event('change'));})()");
   await waitFor(()=>evalPage(status+".includes('frame 1/2') && "+overlay),"replay file and first frame");
   await evalPage("(()=>{const seek=document.getElementById('twin-seek');seek.value='1';seek.dispatchEvent(new Event('input'));})()");
   await waitFor(()=>evalPage(status+".includes('frame 2/2') && !"+overlay),"replay scrub");
   console.log("Real Chrome + loopback bridge integration passed (synthetic fixture only)");
  }finally{
   if(publisher)clearInterval(publisher);
   if(ws)ws.close();
   for(const child of [chrome,bridge])if(child&&!child.killed)child.kill();
   await delay(350);
   fs.rmSync(directory,{recursive:true,force:true,maxRetries:3,retryDelay:100});
  }
 }
 browserIntegration().catch(error=>{console.error(error);process.exitCode=1;});
}
