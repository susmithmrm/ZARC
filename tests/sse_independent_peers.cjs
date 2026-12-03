// SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
// SPDX-License-Identifier: MIT

const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { createRequire } = require("node:module");
const { chromium } = createRequire(path.join(__dirname, "../lab/twin/package.json"))("playwright");

const [port, recordingPath] = process.argv.slice(2);
assert.match(port, /^[1-9][0-9]{0,4}$/);
assert(Number(port) <= 65535);
const origin = `http://127.0.0.1:${port}`;
const record = JSON.parse(fs.readFileSync(recordingPath, "utf8"));

function collect({url, cycles}) {
  return new Promise((resolve, reject) => {
    const source = new globalThis.EventSource(url);
    const events = [];
    let completed = 0;
    let errors = 0;
    const timeout = setTimeout(() => {
      source.close();
      reject(new Error("bounded recorded replay wait expired"));
    }, 10000);
    source.addEventListener("error", () => { errors++; });
    for (const kind of ["recording", "frame", "complete"]) {
      source.addEventListener(kind, event => {
        try {
          if (events.length >= 32) throw new Error("recorded replay event limit");
          events.push({ kind, id: event.lastEventId, data: JSON.parse(event.data) });
          if (kind === "complete" && ++completed === cycles) {
            clearTimeout(timeout);
            source.close();
            resolve({ events, errors });
          }
        } catch (error) {
          source.close();
          clearTimeout(timeout);
          reject(error);
        }
      });
    }
  });
}

function checkFirstReplay(events) {
  assert.deepEqual(events.map(e => e.kind), ["recording", ...record.frames.map(() => "frame"), "complete"]);
  const header = events[0].data;
  assert.equal(header.mode, "recorded-replay");
  assert.equal(header.source_commit, record.source_commit);
  assert.equal(header.binary_sha256, record.binary_sha256);
  assert.equal(header.start_generation, 0);
  assert.equal(header.frame_count, record.frames.length);
  assert.match(header.recording_sha256, /^[0-9a-f]{64}$/);
  for (const [generation, event] of events.slice(1, -1).entries()) {
    assert.equal(event.id, `${header.recording_sha256}:${generation}`);
    assert.equal(event.data.recording_sha256, header.recording_sha256);
    assert.deepEqual(event.data.frame, record.frames[generation]);
  }
  assert.equal(events.at(-1).data.live, false);
  assert.equal(events.at(-1).data.frame_count, record.frames.length);
  return header.recording_sha256;
}

async function main() {
  assert.equal(typeof EventSource, "function", "start Node with --experimental-eventsource");
  const node = await collect({url: `${origin}/events`, cycles: 1});
  assert.equal(node.errors, 0);
  const digest = checkFirstReplay(node.events);
  const options = { headless: true };
  if (process.env.ZARC_CHROMIUM_EXECUTABLE) options.executablePath = process.env.ZARC_CHROMIUM_EXECUTABLE;
  const browser = await chromium.launch(options);
  let browserVersion;
  try {
    browserVersion = browser.version();
    const page = await browser.newPage();
    // Load the service's plain same-origin 404 page and use the browser's
    // EventSource implementation. Do not copy a cursor into request headers.
    await page.goto(`${origin}/`);
    const captured = await page.evaluate(collect, {url: `${origin}/events`, cycles: 2});
    const first = captured.events.slice(0, node.events.length);
    assert.equal(checkFirstReplay(first), digest);
    assert.deepEqual(first, node.events);
    assert.equal(captured.errors, 1, "one finite response ended before native cursor reconnect");
    const resumed = captured.events.slice(node.events.length);
    assert.deepEqual(resumed.map(e => e.kind), ["recording", "complete"]);
    assert.equal(resumed[0].data.start_generation, record.frames.length);
    assert.equal(resumed[0].data.recording_sha256, digest);
    assert.equal(resumed[1].data.live, false);
    assert.equal(resumed[1].data.frame_count, record.frames.length);
  } finally {
    await browser.close();
  }
  console.log(JSON.stringify({
    schema: 1,
    profile: "ZARC finite local SSE recorded-replay schema 1",
    source_commit: record.source_commit,
    binary_sha256: record.binary_sha256,
    recording_sha256: digest,
    qualification_asserted: false,
    peers: [
      { peer: "Node.js EventSource", version: process.version,
        verified: ["initial recorded stream", "typed events", "frame identities"],
        not_checked: ["native cursor reconnect"] },
      { peer: "Chromium EventSource", version: browserVersion,
        verified: ["initial recorded stream", "typed events", "frame identities",
                   "native final-cursor reconnect without repeat frames"],
        not_checked: ["mid-stream loss and resume"] },
    ],
    out_of_scope: ["production admission", "encrypted remote transport", "live observations",
                   "cross-provider interoperability", "external certification"],
  }));
}

main().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
