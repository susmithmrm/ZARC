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
for(const kind of ["automatic","parking","weather","body","fault","manual"]){
 const rows=context.zarcTelemetry.simulatedChannelsAt(17,kind);
 assert.equal(rows.length,50);assert.ok(rows.every(row=>row.quality==="SIMULATED"));
}
assert.equal(context.zarcTelemetry.simulatedChannelsAt(17,"fault").find(c=>c.id==="BENCH-046").value,0);
assert.equal(context.zarcTelemetry.simulatedChannelsAt(17,"manual",new Map([["BENCH-021",1]])).find(c=>c.id==="BENCH-021").value,1);
console.log("Sedan telemetry provenance, freshness and scenario contracts passed");
