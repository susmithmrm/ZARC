// SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
// SPDX-License-Identifier: MIT
const assert = require("node:assert/strict");
const { spawnSync } = require("node:child_process");
const { createHash } = require("node:crypto");
const { appendFileSync } = require("node:fs");
const { Given, When, Then } = require("@cucumber/cucumber");

Given("the {string} native recorder scenario", function (scenario) {
  assert(["nominal", "stale", "invalid", "duplicate"].includes(scenario), "unknown scenario");
  this.scenario = scenario;
});
When("I run the native recorder", function () {
  const recorder = process.env.ZARC_SIL_RECORDER;
  const result = spawnSync(recorder, [this.scenario], { timeout: 5000, maxBuffer: 16384 });
  assert.ifError(result.error);
  assert.equal(result.status, 0, "native recorder unsuccessful");
  assert(result.stdout.length > 0, "empty recorder output");
  this.sha256 = createHash("sha256").update(result.stdout).digest("hex");
  this.frames = result.stdout.toString("utf8").trimEnd().split("\n").map(line => JSON.parse(line));
});
Then("the demand is {string} and the fault codes are {string}", function (demand, faults) {
  const parse = (input) => input.split(",").map(token => {
    assert(/^[0-9]+$/.test(token), "unknown vector token");
    return Number(token);
  });
  const result = {
    scenario: this.scenario,
    sha256: this.sha256,
    demand: this.frames.map(frame => frame.simulated_demand_permille),
    faults: this.frames.map(frame => frame.fault),
  };
  assert(result.demand.concat(result.faults).every(Number.isSafeInteger), "non-integer recorder output");
  assert.deepEqual([result.demand, result.faults], [parse(demand), parse(faults)], "logical vectors differ");
  appendFileSync(process.env.ZARC_SIL_TRACE, JSON.stringify(result) + "\n", { mode: 0o600 });
});
