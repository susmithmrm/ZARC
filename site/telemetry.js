(() => {
 "use strict";
 const $=id=>document.getElementById(id);
 const endpoint=$("telemetry-endpoint"),button=$("telemetry-connect"),state=$("telemetry-state");
 const sample=$("telemetry-sample"),quality=$("telemetry-quality"),epoch=$("telemetry-epoch");
 const simulatedState=$("telemetry-simulated-state"),simulatedChannels=$("telemetry-simulated-channels");
 if(!endpoint||!button||!state||!simulatedState||!simulatedChannels)return;
 const staleAfterMs=1500;
 let timer=null,lastGood=null,inFlight=false;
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
     Number.isFinite(record.captured_at_ms)&&Date.now()-record.captured_at_ms<=staleAfterMs){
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
  try{
   const url=new URL(endpoint.value);
   if(url.protocol!=="http:"||!(url.hostname==="127.0.0.1"||url.hostname==="localhost")||url.pathname!=="/snapshot")
    throw new Error("Use the localhost /snapshot bridge URL");
   const response=await fetch(url.href,{cache:"no-store",mode:"cors"});
   if(!response.ok)throw new Error("bridge unavailable");
   render(await response.json());
  }catch(_error){freshness();}
  finally{inFlight=false;}
 }
 button.addEventListener("click",()=>{
  if(timer!==null){clearInterval(timer);timer=null;button.textContent="Connect read only";freshness();return;}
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
 loadSimulatedCatalogue();
 // Candidate visualization-only observation contract. No producer authentication claim.
 const benchSpecs=[["BENCH-001","Bench supply voltage",12.4,"V",0,16],["BENCH-002","Bench branch current",0.55,"A",0,5],["BENCH-003","Controller board temperature",34,"degC",-40,125],["BENCH-004","Ambient temperature",22.5,"degC",-40,85],["BENCH-005","Cabin humidity",47,"%",0,100],["BENCH-006","Ambient light",315,"lx",0,100000],["BENCH-007","Rain sensor level",4,"%",0,100],["BENCH-008","Front left time-of-flight distance",648,"mm",0,4000],["BENCH-009","Front right time-of-flight distance",652,"mm",0,4000],["BENCH-010","Rear left time-of-flight distance",1208,"mm",0,4000],["BENCH-011","Rear right time-of-flight distance",1192,"mm",0,4000],["BENCH-012","Front left ultrasonic distance",711,"mm",0,5000],["BENCH-013","Front right ultrasonic distance",704,"mm",0,5000],["BENCH-014","Rear left ultrasonic distance",1360,"mm",0,5000],["BENCH-015","Rear right ultrasonic distance",1373,"mm",0,5000],["BENCH-016","Front left wheel Hall pulses",1200,"count",0,65535],["BENCH-017","Front right wheel Hall pulses",1182,"count",0,65535],["BENCH-018","Rear left wheel Hall pulses",1213,"count",0,65535],["BENCH-019","Rear right wheel Hall pulses",1207,"count",0,65535],["BENCH-020","Steering encoder angle",2.5,"deg",-720,720],["BENCH-021","Driver door switch",0,"state",0,1],["BENCH-022","Passenger door switch",0,"state",0,1],["BENCH-023","Rear left door switch",1,"state",0,1],["BENCH-024","Rear right door switch",0,"state",0,1],["BENCH-025","Trunk switch",0,"state",0,1],["BENCH-026","Hood switch",0,"state",0,1],["BENCH-027","Front left window position",100,"%",0,100],["BENCH-028","Front right window position",100,"%",0,100],["BENCH-029","Rear left window position",40,"%",0,100],["BENCH-030","Rear right window position",40,"%",0,100],["BENCH-031","Seat load sensor",12,"kg",0,200],["BENCH-032","Cooling fan tachometer",840,"rpm",0,8000],["BENCH-033","Wiper position feedback",0,"deg",-90,90],["BENCH-034","Front left lamp feedback",1,"state",0,1],["BENCH-035","Front right lamp feedback",1,"state",0,1],["BENCH-036","Rear left lamp feedback",1,"state",0,1],["BENCH-037","Rear right lamp feedback",1,"state",0,1],["BENCH-038","Cabin lamp feedback",0,"state",0,1],["BENCH-039","Left indicator feedback",0,"state",0,1],["BENCH-040","Right indicator feedback",0,"state",0,1],["BENCH-041","Cooling fan output duty",28,"%",0,100],["BENCH-042","Wiper servo position",0,"deg",-90,90],["BENCH-043","Left window motor state",0,"state",0,1],["BENCH-044","Right window motor state",0,"state",0,1],["BENCH-045","Central lock feedback",1,"state",0,1],["BENCH-046","CAN link state",1,"state",0,1],["BENCH-047","UART link state",1,"state",0,1],["BENCH-048","IPC queue depth",0,"count",0,64],["BENCH-049","Controller health state",1,"state",0,1],["BENCH-050","Diagnostic fault count",0,"count",0,255]];
 const benchById=new Map(benchSpecs.map(s=>[s[0],s]));
 function validateObservation(record,now,replay=false){
  if(!record||record.schema!==2||record.provenance!=="external_bench_observation"||!Array.isArray(record.channels)||record.channels.length>50)return null;
  const seen=new Set(),valid=[];
  for(const c of record.channels){
   const s=c&&typeof c==="object"&&!Array.isArray(c)&&Object.keys(c).length===6&&benchById.get(c.id);
   if(!s||seen.has(c.id)||c.unit!==s[3]||!Number.isFinite(c.value)||c.value<s[4]||c.value>s[5]||!["VALID","STALE","FAULT","UNKNOWN"].includes(c.quality)||!Number.isSafeInteger(c.captured_at_ms)||c.captured_at_ms<0||typeof c.source!=="string"||!c.source.trim()||c.source.length>120)return null;
   seen.add(c.id);
   if(c.quality==="VALID"&&(replay||(c.captured_at_ms<=now&&now-c.captured_at_ms<=staleAfterMs)))valid.push({...c,name:s[1]});
  }
  return valid;
 }
 const mode=$("twin-mode"),file=$("twin-file"),twinStatus=$("twin-status"),signals=$("twin-signals");
 let twinGeneration=0,twinBusy=false,twinTick=0,replayRecord=null;
 function showTwin(label,channels){
  if(!mode||!twinStatus||!signals)return;
  twinStatus.textContent=label;
  signals.replaceChildren();
  for(const c of channels){const item=document.createElement("span");item.textContent=c.name+": "+c.value+" "+c.unit+" · "+c.quality+(c.source?" · "+c.source:"");signals.append(item);}
  if(globalThis.zarcSedan)globalThis.zarcSedan.observe(mode.value,channels);
 }
 async function twinUpdate(){
  if(!mode)return;
  if(mode.value==="simulation"){
   twinTick++;
   const channels=benchSpecs.map(([id,name,value,unit,min,max])=>({id,name,unit,value:id==="BENCH-021"?Math.floor(twinTick/8)%2:id==="BENCH-033"?Math.round(45*Math.sin(twinTick/3)):id==="BENCH-034"||id==="BENCH-035"?Math.floor(twinTick/10)%2:Math.min(max,Math.max(min,value)),quality:"SIMULATED",source:"synthetic browser scenario"}));
   showTwin("SIMULATION · synthetic scenario; not measurements",channels);return;
  }
  if(mode.value==="replay"){
   const channels=validateObservation(replayRecord,Date.now(),true);
   showTwin(channels?"REPLAY · recorded snapshot; not live":"REPLAY · select a valid recorded snapshot",channels||[]);return;
  }
  if(twinBusy)return;
  const generation=twinGeneration;twinBusy=true;
  try{
   const url=new URL(endpoint.value);
   if(url.protocol!=="http:"||!["127.0.0.1","localhost"].includes(url.hostname)||url.pathname!=="/snapshot"||url.username||url.password||url.search||url.hash)throw new Error("invalid loopback endpoint");
   url.pathname="/observations";
   const response=await fetch(url.href,{cache:"no-store",mode:"cors",redirect:"error",credentials:"omit",signal:AbortSignal.timeout(1000)});
   if(!response.ok)throw new Error("unavailable");
   const body=await response.text();if(body.length>65536)throw new Error("oversized");
   const channels=validateObservation(JSON.parse(body),Date.now());
   if(generation!==twinGeneration)return;
   showTwin(channels?.length?"EXTERNAL FEED · fresh producer-declared bench observations; mapping not independently verified":"STALE / INVALID · no eligible observations",channels||[]);
  }catch(_error){if(generation===twinGeneration)showTwin("DISCONNECTED · external observations unavailable",[]);}
  finally{twinBusy=false;}
 }
 if(mode&&file&&twinStatus&&signals){
  mode.addEventListener("change",()=>{twinGeneration++;showTwin("No current observation",[]);twinUpdate();});
  file.addEventListener("change",async()=>{const selected=file.files?.[0],generation=twinGeneration;try{const parsed=selected&&selected.size<=65536?JSON.parse(await selected.text()):null;if(generation!==twinGeneration)return;replayRecord=parsed;}catch(_error){replayRecord=null;}if(mode.value==="replay")twinUpdate();});
  twinUpdate();setInterval(twinUpdate,500);
 }
 globalThis.zarcTelemetry={render,poll,freshness,renderSimulatedCatalogue,loadSimulatedCatalogue,validateObservation};
})();
