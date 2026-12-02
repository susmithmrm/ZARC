// SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
// SPDX-License-Identifier: MIT
import {chromium} from "playwright";
import validator from "gltf-validator";
import assert from "node:assert/strict";
import {readFile} from "node:fs/promises";
import {inspectAsset,validateRecord} from "./contracts.js";
const reference=JSON.parse(await readFile("record.json","utf8"));
validateRecord(reference);
assert.throws(()=>validateRecord({...reference,extra:true}),/record fields/);
assert.throws(()=>validateRecord({...reference,provider_details:{}}),/record fields/);
const browser=await chromium.launch({headless:true,args:["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader"]});
try{
  const page=await browser.newPage({acceptDownloads:true});
  const external=[],errors=[];
  page.on("pageerror",error=>errors.push(String(error)));
  await page.route("**/*",route=>{
    if(route.request().url().startsWith("http://127.0.0.1:8766/")||route.request().url().startsWith("data:")||route.request().url().startsWith("blob:"))return route.continue();
    external.push(route.request().url());return route.abort();
  });
  await page.goto("http://127.0.0.1:8766/");
  await page.waitForFunction(()=>document.querySelector("#render-status").textContent.startsWith("3D view available"));
  assert.equal(await page.locator("canvas").count(),1);
  await page.locator("#record").setInputFiles("record.json");
  await page.waitForFunction(()=>document.querySelector("#status").textContent.startsWith("RECORDED"));
  await page.locator("#generation").fill("3");
  assert.match(await page.locator("#status").textContent(),/fault 3/);
  assert.match(await page.locator("#data").textContent(),/INVALID flag/);
  assert.match(await page.locator("#identity").textContent(),/native-host-c-reference/);
  const c=page.locator("canvas");const rect=await c.boundingBox();
  await page.mouse.move(rect.x+rect.width/2,rect.y+rect.height/2);
  await page.mouse.down();await page.mouse.move(rect.x+rect.width/2+80,rect.y+rect.height/2+20,{steps:5});await page.mouse.up();
  for(const kind of ["glb","gltf"]){
    const pending=page.waitForEvent("download").catch(error=>error);
    await page.locator("#export-"+kind).click();
    await page.waitForFunction(()=>/^(Exported|Export failed)/.test(document.querySelector("#geometry-status").textContent));
    const status=await page.locator("#geometry-status").textContent();
    assert.match(status,/^Exported/,status);
    const download=await pending;
    if(download instanceof Error)throw download;
    const path=await download.path(),bytes=await readFile(path);
    const buf=bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength);
    inspectAsset(buf);
    const report=await validator.validateBytes(new Uint8Array(bytes),{maxIssues:100});
    assert.equal(report.issues.numErrors,0,JSON.stringify(report.issues));
    await page.locator("#geometry").setInputFiles({name:"reference."+kind,mimeType:"application/octet-stream",buffer:bytes});
    await page.waitForFunction(()=>document.querySelector("#geometry-status").textContent.startsWith("Imported local"));
  }
  await page.locator("#geometry").setInputFiles({name:"external.gltf",mimeType:"application/json",buffer:Buffer.from(JSON.stringify({asset:{version:"2.0"},buffers:[{byteLength:4,uri:"https://example.invalid/geometry.bin"}]}))});
  await page.waitForFunction(()=>document.querySelector("#geometry-status").textContent.startsWith("Rejected geometry"));
  await page.locator("#record").setInputFiles({name:"bad.json",mimeType:"application/json",buffer:Buffer.from("{}")});
  await page.waitForFunction(()=>document.querySelector("#status").textContent.startsWith("UNAVAILABLE"));
  await page.locator("#live-start").click();
  await page.waitForFunction(()=>document.querySelector("#status").textContent.startsWith("RUNNING SYNTHETIC"));
  await page.waitForFunction(()=>document.querySelector("#status").textContent.startsWith("COMPLETE"));
  assert.match(await page.locator("#status").textContent(),/oracle passed.*fault 3/);
  assert.match(await page.locator("#data").textContent(),/25000/);
  await page.locator("#live-start").click();
  await page.waitForFunction(()=>document.querySelector("#status").textContent.startsWith("RUNNING SYNTHETIC"));
  await page.locator("#live-stop").click();
  assert.match(await page.locator("#status").textContent(),/^UNAVAILABLE/);
  assert.deepEqual(external,[]);assert.deepEqual(errors,[]);
  console.log("Browser replay, 3D rendering, glTF and GLB validator roundtrip passed");
}finally{await browser.close()}
