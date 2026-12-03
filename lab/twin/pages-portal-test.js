// SPDX-License-Identifier: MIT
import {chromium} from "playwright";
import assert from "node:assert/strict";
import {readFile,stat} from "node:fs/promises";
import {resolve} from "node:path";
const base="http://127.0.0.1:8760/";
const dir=resolve("../../build/pages");
const browser=await chromium.launch({headless:true,args:["--enable-unsafe-swiftshader"]});
const axe=resolve("node_modules/axe-core/axe.min.js");
try{
  const manifest=JSON.parse(await readFile(resolve(dir,"evidence-manifest.json"),"utf8"));
  const inventory=JSON.parse(await readFile(resolve(dir,"requirements.json"),"utf8"));
  assert.equal(inventory.source_commit,manifest.source_commit);
  assert.ok(inventory.rows.length>0);
  const full=process.env.FULL_PUBLICATION==="true";
  if(full){
    assert.equal(manifest.publication_scope,"full");
    assert.equal(manifest.artifacts.length,12);
    const providers=JSON.parse(await readFile(resolve(dir,"evidence/provider-comparison.json"),"utf8"));
    assert.equal(providers.source_commit,manifest.source_commit);
    assert.equal(providers.all_present,true);
    assert.equal(Object.keys(providers.providers).length,4);
    assert.ok(Object.values(providers.providers).every(p=>p.status==="MATCHED_LOGICAL_FRAMES"));
    const board=JSON.parse(await readFile(resolve(dir,"evidence/board-build-facts.json"),"utf8"));
    assert.equal(board.source_commit,manifest.source_commit);
    assert.equal(board.physical_execution,"NOT RUN");
    assert.equal(board.boards.length,2);
    assert.ok(board.boards.every(b=>b.disposition==="BUILD_ONLY"&&b.qualification_asserted===false));
  }else{
    assert.equal(manifest.publication_scope,"partial");
    assert.equal(manifest.artifacts.length,6);
  }
  const lanes=JSON.parse(await readFile(resolve(dir,"workstreams.json"),"utf8"));
  assert.equal(lanes.source_commit,manifest.source_commit);
  assert.equal(lanes.lanes.length,30);
  const laneIds=lanes.lanes.flatMap(l=>l.requirements.map(r=>r.id)).sort();
  assert.deepEqual(laneIds,inventory.rows.map(r=>r.Requirement_ID).sort());
  assert.equal(lanes.agents_dispatched,0);
  for(const entry of manifest.artifacts){
    const {createHash}=await import("node:crypto");
    assert.equal(createHash("sha256").update(await readFile(resolve(dir,entry.path))).digest("hex"),entry.sha256);
  }
  for(const name of ["index.html","styles.css","portal.css","portal.js","controller.wasm"])assert.ok((await stat(resolve(dir,name))).size<=250000,"asset budget "+name);
  assert.ok((await stat(resolve(dir,"search.json"))).size<=8000000,"search index budget");
  const p=await browser.newPage({viewport:{width:360,height:800},reducedMotion:"reduce"});
  const errors=[];p.on("pageerror",e=>errors.push(String(e)));
  const routes=["platform","solutions","architecture","laboratory","requirements","evidence","hardware","benchmarks","documentation","roadmap","research","releases","evaluators","search","about"];
  for(const route of routes){
    const started=Date.now();
    const r=await p.goto(base+route+".html",{waitUntil:"load"});
    assert.equal(r.status(),200,route);
    assert.ok(Date.now()-started<10000,"local page-load budget "+route);
    assert.equal(await p.locator("h1").count(),1,route);
    const widths=await p.evaluate(()=>[document.documentElement.scrollWidth,document.documentElement.clientWidth]);
    assert.ok(widths[0]<=widths[1]+1,"overflow "+route+" "+widths);
    assert.match(await p.locator("footer").innerText(),new RegExp(manifest.source_commit.slice(0,12)));
  }
  await p.goto(base+"requirements.html?q="+inventory.rows[0].Requirement_ID);
  await p.locator(".req-item").first().waitFor();
  assert.ok((await p.locator(".req-item").first().innerText()).includes(inventory.rows[0].Requirement_ID));
  await p.locator("#req-query").fill("no-such-zarc-requirement-xyz");
  await p.waitForFunction(()=>document.querySelector("#req-count").textContent.startsWith("0 requirements"));
  await p.goto(base+"search.html?q=thermal");
  await p.locator(".search-item").first().waitFor();
  await p.goto(base+"architecture.html");
  await p.locator(".zone").first().waitFor();
  assert.equal(await p.locator(".zone").count(),1);
  await p.selectOption("#layout","zonal");
  assert.equal(await p.locator(".zone").count(),2);
  assert.match(await p.locator("#allocation").textContent(),/Synthetic test inventory/);
  await p.goto(base+"hardware.html");
  await p.fill("#hardware-query","NXP");
  assert.equal(await p.locator("#hardware tbody tr:visible").count(),1);
  await p.goto(base+"roadmap.html");
  assert.equal(await p.locator("tbody tr").count(),30);
  await p.goto(base+"evidence.html");
  if(full)assert.equal(await p.getByText("MATCHED_LOGICAL_FRAMES",{exact:true}).count(),4);
  await p.goto(base+"laboratory.html");
  await p.waitForFunction(()=>!document.getElementById("step").disabled);
  await p.fill("#temperature","20");await p.click("#step");
  assert.match(await p.locator("#wasm-status").textContent(),/0 ‰; fault code: 0/);
  await p.fill("#temperature","45");await p.click("#step");
  assert.match(await p.locator("#wasm-status").textContent(),/1000 ‰; fault code: 0/);
  await p.uncheck("#quality");await p.click("#step");
  assert.match(await p.locator("#wasm-status").textContent(),/fault code: 3/);
  await p.check("#quality");await p.click("#step");
  assert.match(await p.locator("#wasm-status").textContent(),/fault code: 3/);
  await p.click("#reset");await p.fill("#temperature","20");await p.click("#step");
  assert.match(await p.locator("#wasm-status").textContent(),/0 ‰; fault code: 0/);
  await p.goto(base+"twin/index.html");
  await p.waitForFunction(()=>document.getElementById("status").textContent.includes("RECORDED"));
  await p.selectOption("#sample","invalid");
  await p.waitForFunction(()=>document.getElementById("identity").textContent.includes("Scenario: invalid"));
  assert.equal(await p.locator("#live-start").isVisible(),false);
  if(full){
    await p.selectOption("#sample","native-invalid");
    await p.waitForFunction(()=>document.getElementById("identity").textContent.includes("Provider: zephyr-native-sim"));
    assert.match(await p.locator("#identity").textContent(),/Scenario: invalid/);
  }
  const download=p.waitForEvent("download");await p.click("#export-glb");
  assert.equal((await download).suggestedFilename(),"zarc-reference.glb");
  const ap=await browser.newPage({viewport:{width:360,height:800},bypassCSP:true});
  for(const route of ["requirements","architecture","laboratory","search","documentation","evaluators"]){
    await ap.goto(base+route+".html");
    await ap.addScriptTag({path:axe});
    const result=await ap.evaluate(async()=>window.axe.run({runOnly:{type:"tag",values:["wcag2a","wcag2aa","wcag21a","wcag21aa"]}}));
    assert.deepEqual(result.violations.map(v=>({id:v.id,impact:v.impact,nodes:v.nodes.map(n=>n.target)})),[],"accessibility "+route);
  }
  for(const route of ["architecture","laboratory","requirements","evidence","documentation","releases"]){
    await p.goto(base+route+".html");
    await p.screenshot({path:resolve("../../build/pages-preview",route+"-mobile.png"),fullPage:false});
  }
  assert.deepEqual(errors,[]);
  console.log("Portal: navigation, budgets, manifest, filtering, resolved graph, actual WASM, recording and axe gates passed");
}finally{await browser.close()}
