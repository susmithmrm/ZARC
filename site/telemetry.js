(() => {
 "use strict";
 const $=id=>document.getElementById(id);
 const endpoint=$("telemetry-endpoint"),button=$("telemetry-connect"),state=$("telemetry-state");
 const sample=$("telemetry-sample"),quality=$("telemetry-quality"),epoch=$("telemetry-epoch");
 const simulatedState=$("telemetry-simulated-state"),simulatedChannels=$("telemetry-simulated-channels");
 if(!endpoint||!button||!state||!simulatedState||!simulatedChannels)return;
 const launchParams=typeof URLSearchParams==="function"
  ?new URLSearchParams(globalThis.location?.search||""):{get:()=>null};
 const configuredEndpoint=launchParams.get("telemetry");
 let localEndpointConfigured=false;
 if(configuredEndpoint){
  try{
   const url=new URL(configuredEndpoint);
   if(url.protocol==="http:"&&(url.hostname==="127.0.0.1"||url.hostname==="localhost")&&url.pathname==="/snapshot"){
    endpoint.value=url.href;
    localEndpointConfigured=true;
   }
  }catch(_error){}
 }
 const staleAfterMs=1500;
 let timer=null,lastGood=null,inFlight=false,connectionEpoch=0;
 const qualities=["UNKNOWN","VALID","STALE","FAULT"];
 const values=["OFF","ON","FAULT","INVALID"];
 function paint(name,message){state.dataset.state=name;state.textContent=message;}
 function freshness(){
  if(lastGood&&Date.now()-lastGood.captured_at_ms>staleAfterMs){
   paint("stale","STALE · last controller sample is too old");
  }
 }
 function render(record){
  if(!record||record.schema!==1||record.provenance!=="simulated_controller")return;
  if(record.status==="COMPLETED"&&Number.isInteger(record.value)&&values[record.value]&&
     Number.isInteger(record.quality)&&qualities[record.quality]&&
     Number.isFinite(record.captured_at_ms)&&record.captured_at_ms<=Date.now()&&Date.now()-record.captured_at_ms<=staleAfterMs){
   lastGood={value:record.value,quality:record.quality,generation:record.generation,
             boot:record.boot,captured_at_ms:record.captured_at_ms};
   sample.textContent=values[lastGood.value];
   quality.textContent=qualities[lastGood.quality];
   epoch.textContent=String(lastGood.boot)+" / "+String(lastGood.generation);
   if(lastGood.quality===1)paint("live","LIVE · simulated reference controller");
   else paint("stale","STALE · controller quality "+qualities[lastGood.quality]);
  }else{
   freshness();
   if(lastGood&&Date.now()-lastGood.captured_at_ms>staleAfterMs)paint("stale","STALE · last controller sample is too old");
  }
 }
 function renderSimulatedCatalogue(catalogue){
  if(!catalogue||catalogue.schema!==1||catalogue.catalogue_id!=="reference-bench-50-v1"||catalogue.status!=="SIMULATED"||
     catalogue.provenance!=="simulated_reference_bench"||catalogue.sample_tick_ms!==0||
     !Array.isArray(catalogue.channels)||catalogue.channels.length!==50)return false;
  const seen=new Set();
  for(const channel of catalogue.channels){
   if(!channel||typeof channel.id!=="string"||!channel.id||seen.has(channel.id)||
      typeof channel.name!=="string"||!channel.name||typeof channel.group!=="string"||!channel.group||
      typeof channel.source!=="string"||!channel.source||typeof channel.unit!=="string"||!channel.unit||
      !["input","feedback","status"].includes(channel.direction)||
      channel.quality!=="SIMULATED"||channel.provenance!=="simulated_reference_bench"||
      !Number.isFinite(channel.value)||!Number.isFinite(channel.value_min)||
      !Number.isFinite(channel.value_max)||channel.value_min>channel.value||
      channel.value>channel.value_max||channel.sample_tick_ms!==0)return false;
   seen.add(channel.id);
  }
  const table=document.createElement("table");
  table.setAttribute("aria-label","Simulated reference bench channels");
  const head=document.createElement("thead"),headRow=document.createElement("tr");
  for(const label of ["ID","Signal","Value","Unit","Quality / provenance","Scenario tick"]){
   const cell=document.createElement("th");cell.scope="col";cell.textContent=label;headRow.append(cell);
  }
  head.append(headRow);
  const body=document.createElement("tbody");
  for(const channel of catalogue.channels){
   const row=document.createElement("tr");
   for(const value of [channel.id,channel.name,String(channel.value),channel.unit,
                       "SIMULATED · reference fixture",String(channel.sample_tick_ms)]){
    const cell=document.createElement("td");cell.textContent=value;
    if(value.startsWith("SIMULATED"))cell.dataset.provenance="simulated";
    row.append(cell);
   }
   row.dataset.provenance=channel.provenance;
   body.append(row);
  }
  table.append(head,body);
  simulatedChannels.replaceChildren(table);
  simulatedState.textContent="SIMULATED · 50 deterministic channels; separate from controller feedback";
  return true;
 }
 async function loadSimulatedCatalogue(){
  try{
   const url=new URL(endpoint.value);
   if(url.protocol!=="http:"||!(url.hostname==="127.0.0.1"||url.hostname==="localhost")||url.pathname!=="/snapshot")
    throw new Error("Use the localhost telemetry bridge");
   url.pathname="/channels";
   const response=await fetch(url.href,{cache:"no-store",mode:"cors"});
   if(!response.ok||!renderSimulatedCatalogue(await response.json()))throw new Error("invalid simulated catalogue");
  }catch(_error){
   simulatedState.textContent="SIMULATED · reference catalogue unavailable; no controller feedback is used";
   simulatedChannels.replaceChildren();
  }
 }
 async function poll(){
  if(inFlight)return;
  inFlight=true;
  const epochAtStart=connectionEpoch;
  try{
   const url=new URL(endpoint.value);
   if(url.protocol!=="http:"||!(url.hostname==="127.0.0.1"||url.hostname==="localhost")||url.pathname!=="/snapshot")
    throw new Error("Use the localhost /snapshot bridge URL");
   const response=await fetch(url.href,{cache:"no-store",mode:"cors"});
   if(!response.ok)throw new Error("bridge unavailable");
   const record=await response.json();if(epochAtStart===connectionEpoch)render(record);
  }catch(_error){if(epochAtStart===connectionEpoch){freshness();if(!lastGood)paint("error","DISCONNECTED · simulated bridge unavailable");}}
  finally{inFlight=false;}
 }
 button.addEventListener("click",()=>{
  if(timer!==null){clearInterval(timer);timer=null;connectionEpoch++;lastGood=null;button.textContent="Connect read only";sample.textContent=quality.textContent=epoch.textContent="—";paint("simulated","DISCONNECTED · no controller connected");return;}
  try{
   const url=new URL(endpoint.value);
   if(url.protocol!=="http:"||!(url.hostname==="127.0.0.1"||url.hostname==="localhost")||url.pathname!=="/snapshot")
    throw new Error();
  }catch(_error){paint("error","Enter http://127.0.0.1:PORT/snapshot");return;}
  loadSimulatedCatalogue();
  button.textContent="Disconnect";
  poll();timer=setInterval(poll,500);
 });
 paint("simulated","SIMULATED · illustrative baseline; no controller connected");
 // Candidate visualization-only observation contract. No producer authentication claim.
 const benchSpecs=[["BENCH-001","Bench supply voltage",12.4,"V",0,16],["BENCH-002","Bench branch current",0.55,"A",0,5],["BENCH-003","Controller board temperature",34,"degC",-40,125],["BENCH-004","Ambient temperature",22.5,"degC",-40,85],["BENCH-005","Cabin humidity",47,"%",0,100],["BENCH-006","Ambient light",315,"lx",0,100000],["BENCH-007","Rain sensor level",4,"%",0,100],["BENCH-008","Front left time-of-flight distance",648,"mm",0,4000],["BENCH-009","Front right time-of-flight distance",652,"mm",0,4000],["BENCH-010","Rear left time-of-flight distance",1208,"mm",0,4000],["BENCH-011","Rear right time-of-flight distance",1192,"mm",0,4000],["BENCH-012","Front left ultrasonic distance",711,"mm",0,5000],["BENCH-013","Front right ultrasonic distance",704,"mm",0,5000],["BENCH-014","Rear left ultrasonic distance",1360,"mm",0,5000],["BENCH-015","Rear right ultrasonic distance",1373,"mm",0,5000],["BENCH-016","Front left wheel Hall pulses",1200,"count",0,65535],["BENCH-017","Front right wheel Hall pulses",1182,"count",0,65535],["BENCH-018","Rear left wheel Hall pulses",1213,"count",0,65535],["BENCH-019","Rear right wheel Hall pulses",1207,"count",0,65535],["BENCH-020","Steering encoder angle",2.5,"deg",-720,720],["BENCH-021","Driver door switch",0,"state",0,1],["BENCH-022","Passenger door switch",0,"state",0,1],["BENCH-023","Rear left door switch",1,"state",0,1],["BENCH-024","Rear right door switch",0,"state",0,1],["BENCH-025","Trunk switch",0,"state",0,1],["BENCH-026","Hood switch",0,"state",0,1],["BENCH-027","Front left window position",100,"%",0,100],["BENCH-028","Front right window position",100,"%",0,100],["BENCH-029","Rear left window position",40,"%",0,100],["BENCH-030","Rear right window position",40,"%",0,100],["BENCH-031","Seat load sensor",12,"kg",0,200],["BENCH-032","Cooling fan tachometer",840,"rpm",0,8000],["BENCH-033","Wiper position feedback",0,"deg",-90,90],["BENCH-034","Front left lamp feedback",1,"state",0,1],["BENCH-035","Front right lamp feedback",1,"state",0,1],["BENCH-036","Rear left lamp feedback",1,"state",0,1],["BENCH-037","Rear right lamp feedback",1,"state",0,1],["BENCH-038","Cabin lamp feedback",0,"state",0,1],["BENCH-039","Left indicator feedback",0,"state",0,1],["BENCH-040","Right indicator feedback",0,"state",0,1],["BENCH-041","Cooling fan output duty",28,"%",0,100],["BENCH-042","Wiper servo position",0,"deg",-90,90],["BENCH-043","Left window motor state",0,"state",0,1],["BENCH-044","Right window motor state",0,"state",0,1],["BENCH-045","Central lock feedback",1,"state",0,1],["BENCH-046","CAN link state",1,"state",0,1],["BENCH-047","UART link state",1,"state",0,1],["BENCH-048","IPC queue depth",0,"count",0,64],["BENCH-049","Controller health state",1,"state",0,1],["BENCH-050","Diagnostic fault count",0,"count",0,255]];
 const benchById=new Map(benchSpecs.map(s=>[s[0],s]));
 function inspectObservation(record,now,replay=false){
  if(!record||record.schema!==2||(record.provenance!=="external_bench_observation"&&!(replay&&record.provenance==="virtual_runtime_replay"))||!Array.isArray(record.channels)||record.channels.length>50)return null;
  const seen=new Set(),valid=[],reported=[];
  for(const c of record.channels){
   const s=c&&typeof c==="object"&&!Array.isArray(c)&&Object.keys(c).length===6&&benchById.get(c.id);
   if(!s||seen.has(c.id)||c.unit!==s[3]||!Number.isFinite(c.value)||c.value<s[4]||c.value>s[5]||(["state","count"].includes(s[3])&&!Number.isInteger(c.value))||!["VALID","STALE","FAULT","UNKNOWN"].includes(c.quality)||!Number.isSafeInteger(c.captured_at_ms)||c.captured_at_ms<0||typeof c.source!=="string"||!c.source.trim()||c.source.length>120)return null;
   seen.add(c.id);
   const displayQuality=c.quality==="VALID"&&!replay?(c.captured_at_ms>now?"FUTURE":now-c.captured_at_ms>staleAfterMs?"STALE":"VALID"):c.quality;
   const row={...c,name:s[1],displayQuality};reported.push(row);
   if(displayQuality==="VALID")valid.push(row);
  }
  return {valid,reported};
 }
 function validateObservation(record,now,replay=false){return inspectObservation(record,now,replay)?.valid??null;}
 const mode=$("twin-mode"),file=$("twin-file"),twinStatus=$("twin-status"),signals=$("twin-signals");
 const launchExternal=localEndpointConfigured&&launchParams.get("twin")==="external";
 if(launchExternal&&mode)mode.value="external";
 let twinGeneration=0,twinBusy=false,twinTick=0,replayFrames=[],replayIndex=0,playing=false,fileGeneration=0,externalEnabled=launchExternal,externalAbort=null,lastRows=[];
 const scenario=$("twin-scenario"),manualSignal=$("twin-manual-signal"),manualValue=$("twin-manual-value"),apply=$("twin-apply"),play=$("twin-play"),seek=$("twin-seek"),trend=$("twin-trend"),chart=$("twin-chart");
 const manual=new Map(),history=[];
 const connect=$("twin-connect"),signalSearch=$("twin-search"),recordButton=$("twin-record"),exportButton=$("twin-export");
 let recording=false,recordedFrames=[],recordedKey="",recordedBytes=0;
 function syncRecording(){if(recordButton){recordButton.disabled=mode?.value!=="external"||!externalEnabled;recordButton.textContent=recording?"Stop recording ("+recordedFrames.length+"/120)":"Record external observations";recordButton.setAttribute("aria-pressed",String(recording));}if(exportButton)exportButton.disabled=!recordedFrames.length;}
 function captureRecord(record){if(!recording)return;const key=JSON.stringify(record);if(key===recordedKey)return;const size=new TextEncoder().encode(key).byteLength;if(recordedBytes+size+recordedFrames.length>1000000){recording=false;syncRecording();return;}recordedKey=key;recordedFrames.push(record);recordedBytes+=size;if(recordedFrames.length>=120)recording=false;syncRecording();}
 function syncControls(){
  const sim=mode?.value==="simulation",replay=mode?.value==="replay",external=mode?.value==="external";
  for(const control of [scenario,manualSignal,manualValue,apply])if(control)control.disabled=!sim;
  for(const control of [file,play,seek])if(control)control.disabled=!replay;
  if(connect){connect.disabled=!external;connect.textContent=externalEnabled?"Disconnect external feed":"Connect external feed";connect.setAttribute("aria-pressed",String(externalEnabled));}syncRecording();
 }
 function stopExternal(){externalEnabled=false;recording=false;twinGeneration++;externalAbort?.abort();externalAbort=null;syncControls();}
 function renderRows(){
  if(!signals)return;
  const query=(signalSearch?.value||"").trim().toLowerCase();signals.replaceChildren();
  for(const c of lastRows){const quality=c.displayQuality||c.quality;const content=c.id+" · "+c.name+" · "+(quality==="MISSING"?"—":c.value+" "+c.unit)+" · "+quality+(c.source?" · "+c.source:"");if(query&&!content.toLowerCase().includes(query))continue;const item=document.createElement("span");item.dataset.quality=quality;item.textContent=content;if(Number.isSafeInteger(c.captured_at_ms))item.title="Capture epoch ms: "+c.captured_at_ms;signals.append(item);}
 }
 function simulatedChannelsAt(tick,kind="automatic",manualValues=new Map()){
  const phase=(Math.sin(tick/8)+1)/2,slow=(Math.sin(tick/18)+1)/2;
  const auto={};
  if(kind==="automatic"||kind==="parking"){
   for(let n=16;n<=19;n++)auto[n]=(1000+tick*(kind==="parking"?3:17)+(n-16)*11)%65536;
   auto[20]=Math.round(40*Math.sin(tick/9));
   for(let n=8;n<=15;n++)auto[n]=Math.round(180+phase*1600+(n%4)*35);
  }
  if(kind==="automatic"||kind==="weather"){
   auto[7]=Math.round(phase*95);auto[33]=Math.round(55*Math.sin(tick/3));auto[42]=auto[33];auto[4]=Math.round((18+slow*15)*10)/10;auto[32]=Math.round(500+phase*2200);auto[41]=Math.round(20+phase*45);
  }
  if(kind==="automatic"||kind==="body"){
   auto[21]=Math.floor(tick/8)%2;auto[22]=Math.floor(tick/14)%2;auto[25]=Math.floor(tick/20)%2;auto[27]=Math.round(phase*100);auto[28]=Math.round(slow*100);auto[34]=auto[35]=Math.floor(tick/10)%2;auto[39]=Math.floor(tick/2)%2;
  }
  if(kind==="fault"){auto[46]=auto[47]=auto[49]=0;auto[50]=1;}
  return benchSpecs.map(([id,name,value,unit,min,max])=>({id,name,unit,value:Math.min(max,Math.max(min,kind==="manual"?(manualValues.get(id)??value):(auto[Number(id.slice(-3))]??value))),quality:"SIMULATED",source:"synthetic browser scenario"}));
 }
 /* Offline runtime observations are not external bench data. Only the
  * explicit replay path may translate the single synthetic capability. */
 function parseRuntimeReplay(text){
  if(typeof text!=="string"||text.length>1048576)return null;
  const lines=text.trim().split(/\r?\n/);if(!lines.length||lines.length>120)return null;
  const frames=[];let previous=null;
  const fields=["provenance","timebase","tick","boot","sequence","capability","value","quality","ready","generation","sample_tick","source_sequence"];
  for(const line of lines){
   let r;try{r=JSON.parse(line);}catch(_error){return null;}
   if(!r||typeof r!=="object"||Object.keys(r).length!==fields.length||fields.some(k=>!Object.prototype.hasOwnProperty.call(r,k))||
      r.provenance!=="virtual_lab_only"||r.timebase!=="logical_ms"||r.capability!==1||typeof r.ready!=="boolean"||
      ["tick","boot","sequence","value","quality","generation","sample_tick","source_sequence"].some(k=>!Number.isSafeInteger(r[k])||r[k]<0)||
      !r.boot||r.value>3||r.quality>3||r.sample_tick>r.tick||
      (r.quality===1&&r.value!==1&&r.value!==2)||
      (previous&&(r.boot!==previous.boot||r.tick<=previous.tick||r.sequence<previous.sequence||r.generation<previous.generation||r.source_sequence<previous.source_sequence||r.sample_tick<previous.sample_tick)))return null;
   const source="Offline ZARC simulated indicator · boot "+r.boot+" · logical ms "+r.tick;
   const channel={id:"BENCH-034",unit:"state",value:r.value===2?1:0,quality:["UNKNOWN","VALID","STALE","FAULT"][r.quality],captured_at_ms:r.sample_tick,source};
   frames.push({schema:2,provenance:"virtual_runtime_replay",channels:[channel]});
   previous=r;
  }
  return frames;
 }
 function validateReplay(record){
  const frames=record?.schema===3&&record.provenance==="recorded_bench_observations"?record.frames:[record];
  if(!Array.isArray(frames)||!frames.length||frames.length>120||frames.some(frame=>validateObservation(frame,0,true)===null))return null;
  return frames;
 }
 function plot(channels){
  if(!trend||!chart)return;
  const id=trend.value,s=benchById.get(id),current=channels.find(c=>c.id===id);
  if(!s)return;
  history.push(current?.value??null);if(history.length>60)history.shift();
  const ns="http://www.w3.org/2000/svg",nodes=[];
  let segment=[];const flush=()=>{if(!segment.length)return;const p=document.createElementNS(ns,"polyline");p.setAttribute("points",segment.join(" "));p.setAttribute("fill","none");p.setAttribute("stroke","#67e8f9");p.setAttribute("stroke-width","2");nodes.push(p);segment=[];};
  history.forEach((v,i)=>{if(v===null){flush();return;}segment.push((8+i*344/59)+","+(88-80*(v-s[4])/(s[5]-s[4]||1)));});flush();
  chart.replaceChildren(...nodes);chart.setAttribute("aria-label",s[1]+", recent samples, scale "+s[4]+" to "+s[5]+" "+s[3]);
 }
 function showTwin(label,channels,reported=channels,appendTrend=true){
  if(!mode||!twinStatus||!signals)return;
  if(twinStatus.textContent!==label)twinStatus.textContent=label;
  const rows=new Map(reported.map(c=>[c.id,c]));lastRows=benchSpecs.map(([id,name,_value,unit])=>rows.get(id)||{id,name,unit,quality:"MISSING"});renderRows();
  if(appendTrend)plot(channels);
  if(globalThis.zarcSedan)globalThis.zarcSedan.observe(mode.value,channels,lastRows);
 }
 async function twinUpdate(){
  if(!mode)return;
  if(mode.value==="simulation"){
   twinTick++;
   const channels=simulatedChannelsAt(twinTick,scenario?.value||"automatic",manual);
   showTwin("SIMULATION · synthetic scenario; not measurements",channels);return;
  }
  if(mode.value==="replay"){
   const inspected=inspectObservation(replayFrames[replayIndex],Date.now(),true);
   if(seek)seek.value=String(replayIndex);
   showTwin(inspected?(replayFrames[replayIndex]?.provenance==="virtual_runtime_replay"?"SIMULATED RUNTIME REPLAY · frame ":"REPLAY · frame ")+(replayIndex+1)+"/"+replayFrames.length+" · historical, not live":"REPLAY · select valid recorded observations",inspected?.valid||[],inspected?.reported||[],playing||history.length===0);
   if(playing&&replayIndex+1<replayFrames.length)replayIndex++;else if(playing){playing=false;if(play){play.textContent="Play replay";play.setAttribute("aria-pressed","false");}}return;
  }
  if(!externalEnabled){showTwin("DISCONNECTED · select Connect external feed",[],[],false);return;}
  if(twinBusy)return;
  const generation=twinGeneration;twinBusy=true;const controller=new AbortController();externalAbort=controller;const deadline=setTimeout(()=>controller.abort(),1000);
  try{
   const url=new URL(endpoint.value);
   if(url.protocol!=="http:"||!["127.0.0.1","localhost"].includes(url.hostname)||url.pathname!=="/snapshot"||url.username||url.password||url.search||url.hash)throw new Error("invalid loopback endpoint");
   url.pathname="/observations";
   const response=await fetch(url.href,{cache:"no-store",mode:"cors",redirect:"error",credentials:"omit",signal:controller.signal});
   if(!response.ok)throw new Error("unavailable");
   const reader=response.body?.getReader();if(!reader)throw new Error("missing body");
   const decoder=new TextDecoder("utf-8",{fatal:true});let size=0,body="";
   try{while(true){const {done,value}=await reader.read();if(done)break;size+=value.byteLength;if(size>65536)throw new Error("oversized");body+=decoder.decode(value,{stream:true});}body+=decoder.decode();}finally{await reader.cancel().catch(()=>{});}
   const record=JSON.parse(body),inspected=inspectObservation(record,Date.now());
   if(generation!==twinGeneration||!externalEnabled)return;
   if(inspected)captureRecord({schema:2,provenance:"external_bench_observation",channels:record.channels});
   showTwin(inspected?.valid.length?"EXTERNAL FEED · "+inspected.valid.length+"/50 fresh producer-declared observations; mapping unverified":"STALE / INVALID · no eligible observations",inspected?.valid||[],inspected?.reported||[]);
  }catch(_error){if(generation===twinGeneration)showTwin("DISCONNECTED · external observations unavailable",[]);}
  finally{clearTimeout(deadline);if(externalAbort===controller)externalAbort=null;twinBusy=false;}
 }
 if(mode&&file&&twinStatus&&signals){
  mode.addEventListener("change",()=>{stopExternal();history.length=0;playing=false;if(play){play.textContent="Play replay";play.setAttribute("aria-pressed","false");}showTwin("No current observation",[]);twinUpdate();});
  endpoint.addEventListener("change",()=>{stopExternal();history.length=0;if(mode.value==="external")showTwin("DISCONNECTED · endpoint changed",[]);});
  if(connect)connect.addEventListener("click",()=>{if(mode.value!=="external")return;if(externalEnabled){stopExternal();showTwin("DISCONNECTED · stopped by operator",[],[],false);}else{externalEnabled=true;history.length=0;syncControls();twinUpdate();}});
  if(signalSearch)signalSearch.addEventListener("input",renderRows);
  if(recordButton)recordButton.addEventListener("click",()=>{if(mode.value!=="external"||!externalEnabled)return;if(!recording){recordedFrames=[];recordedKey="";recordedBytes=0;}recording=!recording;syncRecording();});
  if(exportButton)exportButton.addEventListener("click",()=>{if(!recordedFrames.length)return;const payload={schema:3,provenance:"recorded_bench_observations",frames:recordedFrames};const blob=new Blob([JSON.stringify(payload)],{type:"application/json"}),url=URL.createObjectURL(blob),link=document.createElement("a");link.href=url;link.download="zarc-bench-recording.json";link.click();setTimeout(()=>URL.revokeObjectURL(url),1000);});
  file.addEventListener("change",async()=>{const selected=file.files?.[0],generation=++fileGeneration;let parsed=null,runtimeFrames=null;try{if(selected&&selected.size<=1048576){const raw=await selected.text();runtimeFrames=parseRuntimeReplay(raw);if(!runtimeFrames)parsed=JSON.parse(raw);}}catch(_error){}if(generation!==fileGeneration)return;replayFrames=runtimeFrames||validateReplay(parsed)||[];replayIndex=0;playing=false;history.length=0;if(play){play.textContent="Play replay";play.setAttribute("aria-pressed","false");}if(seek){seek.max=String(Math.max(0,replayFrames.length-1));seek.value="0";}if(mode.value==="replay")twinUpdate();});
  if(manualSignal&&manualValue&&apply&&scenario&&trend&&play&&seek){
   for(const [id,name] of benchSpecs)for(const select of [manualSignal,trend]){const option=document.createElement("option");option.value=id;option.textContent=name;select.append(option);}
   const bounds=()=>{const s=benchById.get(manualSignal.value);if(!s)return;manualValue.min=String(s[4]);manualValue.max=String(s[5]);manualValue.step=["state","count"].includes(s[3])?"1":"any";manualValue.value=String(manual.get(s[0])??s[2]);};bounds();manualSignal.addEventListener("change",bounds);
   apply.addEventListener("click",()=>{if(mode.value!=="simulation")return;const s=benchById.get(manualSignal.value),v=Number(manualValue.value);if(!s||!manualValue.value.trim()||!Number.isFinite(v)||v<s[4]||v>s[5]||(["state","count"].includes(s[3])&&!Number.isInteger(v)))return;manual.set(s[0],v);scenario.value="manual";twinUpdate();});
   scenario.addEventListener("change",()=>{if(mode.value==="simulation")twinUpdate();});
   trend.addEventListener("change",()=>{history.length=0;chart?.replaceChildren();});
   play.addEventListener("click",()=>{if(mode.value!=="replay"||!replayFrames.length)return;if(!playing&&replayIndex===replayFrames.length-1)replayIndex=0;playing=!playing;play.textContent=playing?"Pause replay":"Play replay";play.setAttribute("aria-pressed",String(playing));});
   seek.addEventListener("input",()=>{if(mode.value!=="replay")return;playing=false;play.textContent="Play replay";play.setAttribute("aria-pressed","false");replayIndex=Math.max(0,Math.min(replayFrames.length-1,Number(seek.value)||0));history.length=0;twinUpdate();});
  }
  syncControls();twinUpdate();setInterval(twinUpdate,500);
 }
 if(localEndpointConfigured&&launchParams.get("connect")==="1")button.click();
 globalThis.zarcTelemetry={render,poll,freshness,renderSimulatedCatalogue,loadSimulatedCatalogue,validateObservation,validateReplay,inspectObservation,simulatedChannelsAt,parseRuntimeReplay};
})();
