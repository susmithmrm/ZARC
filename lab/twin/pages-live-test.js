// SPDX-License-Identifier: MIT
import assert from "node:assert/strict";
import {chromium} from "playwright";
const base="http://127.0.0.1:8767";
const browser=await chromium.launch({headless:true,args:["--enable-unsafe-swiftshader"]});
try{
  const p=await browser.newPage();
  const response=await p.goto(base+"/portal/twin/?live=1");
  assert.equal(response.status(),200);
  await p.waitForFunction(()=>document.querySelector("#status").textContent.includes("RECORDED"));
  assert.equal(await p.locator("#live-start").isVisible(),true);
  await p.click("#live-start");
  await p.waitForFunction(()=>document.querySelector("#status").textContent.includes("COMPLETE"),{},{timeout:20000});
  assert.match(await p.locator("#status").textContent(),/oracle passed/);
  assert.match(await p.locator("#identity").textContent(),/Scenario: invalid/);
  assert.equal(await p.locator("#generation").isEnabled(),true);
  const api=await p.request.get(base+"/portal/requirements.json");
  assert.equal(api.status(),200);
  const denied=await p.request.post(base+"/live-events");
  assert.equal(denied.status(),405);
  const absent=await p.request.get(base+"/portal/no-such-file.json");
  assert.equal(absent.status(),404);
  console.log("Matching loopback portal: actual running C stream and read-only routes passed");
}finally{await browser.close()}
