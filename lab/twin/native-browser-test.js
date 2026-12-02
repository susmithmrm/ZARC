// SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
// SPDX-License-Identifier: MIT
import {chromium} from "playwright";
import assert from "node:assert/strict";
const browser=await chromium.launch({headless:true,args:["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader"]});
try{
  const page=await browser.newPage();
  const external=[],errors=[];
  page.on("pageerror",error=>errors.push(String(error)));
  await page.route("**/*",route=>{
    if(route.request().url().startsWith("http://127.0.0.1:8766/"))return route.continue();
    external.push(route.request().url());return route.abort();
  });
  await page.goto("http://127.0.0.1:8766/");
  await page.waitForFunction(()=>document.querySelector("#render-status").textContent.startsWith("3D view available"));
  await page.locator("#live-start").click();
  await page.waitForFunction(()=>document.querySelector("#status").textContent.startsWith("COMPLETE"),{},{timeout:40000});
  assert.match(await page.locator("#status").textContent(),/oracle passed.*fault 3/);
  assert.match(await page.locator("#identity").textContent(),/zephyr-native-sim/);
  assert.match(await page.locator("#data").textContent(),/25000/);
  assert.deepEqual(external,[]);assert.deepEqual(errors,[]);
  console.log("Actual native_sim execution streamed into Chromium and verified");
}finally{await browser.close()}
