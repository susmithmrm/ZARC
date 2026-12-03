// SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
// SPDX-License-Identifier: MIT
// Browser smoke test for the dependency-free public documentation build.
import {chromium} from "playwright";
import assert from "node:assert/strict";
import {mkdir} from "node:fs/promises";
import {resolve} from "node:path";

const base="http://127.0.0.1:8760/";
const output=resolve("../../build/pages-preview");
await mkdir(output,{recursive:true});
const browser=await chromium.launch({headless:true});
try {
  for (const [width,height] of [[360,800],[768,1024],[1440,1000]]) {
    const page=await browser.newPage({viewport:{width,height},reducedMotion:"reduce"});
    const errors=[],external=[];
    page.on("pageerror",error=>errors.push(String(error)));
    await page.route("**/*",route=>{
      if(route.request().url().startsWith(base))return route.continue();
      external.push(route.request().url());return route.abort();
    });
    try {
      const response=await page.goto(base,{waitUntil:"load"});
      assert.equal(response.status(),200);
      assert.equal(await page.locator("h1").count(),1);
      assert.match(await page.locator("h1").textContent(),/traceable evidence/);
      assert.equal(await page.locator("main section#documentation").count(),1);
      assert.equal(await page.locator(".metrics article").count(),4);
      const sizes=await page.evaluate(()=>({
        viewport:document.documentElement.clientWidth,
        content:document.documentElement.scrollWidth,
        placeholders:document.body.textContent.includes("{{"),
        meter:Number(document.querySelector("meter").value),
        values:[...document.querySelectorAll(".metrics strong")].map(e=>Number(e.textContent))
      }));
      assert.ok(sizes.content<=sizes.viewport+1,JSON.stringify({width,...sizes}));
      assert.equal(sizes.placeholders,false);
      assert.ok(sizes.values.every(Number.isSafeInteger));
      assert.ok(sizes.values[0]>0&&sizes.values[1]+sizes.values[2]===sizes.values[0]);
      assert.ok(Math.abs(sizes.meter-100*sizes.values[1]/sizes.values[0])<=0.051);
      await page.keyboard.press("Tab");
      assert.equal(await page.evaluate(()=>document.activeElement.textContent.trim()),"Skip to content");
      await page.keyboard.press("Enter");
      await page.waitForURL(url=>url.hash==="#main");
      assert.equal(new URL(page.url()).hash,"#main");
      await page.locator('nav a[href="#documentation"]').click();
      await page.waitForURL(url=>url.hash==="#documentation");
      assert.equal(new URL(page.url()).hash,"#documentation");
      await page.evaluate(()=>window.scrollTo(0,0));
      await page.screenshot({path:resolve(output,`zarc-${width}.png`),fullPage:true});
      assert.deepEqual(errors,[]);
      assert.deepEqual(external,[]);
    } finally { await page.close(); }
  }
  console.log("Public site: mobile, tablet and desktop layout, counts and navigation passed");
} finally { await browser.close(); }
