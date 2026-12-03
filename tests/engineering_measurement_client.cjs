// SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
// SPDX-License-Identifier: MIT

const assert = require("node:assert/strict");
const { execFileSync, spawnSync } = require("node:child_process");
const fs = require("node:fs");
const path = require("node:path");

const [recording] = process.argv.slice(2);
const program = path.join(__dirname, "../tools/engineering_measurement_view.py");
const source = JSON.parse(fs.readFileSync(recording, "utf8"));
assert.equal(source.scenario, "invalid");

const args = (role, profile, ...request) => [program, recording, "--role", role, "--profile", profile, ...request];
function query(role, ...request) {
  const view = JSON.parse(execFileSync("python3", args(role, "thermal-engineering-read-v1", ...request),
                                      {encoding: "utf8", timeout: 5000}));
  assert.equal(view.control_authority, false);
  assert.equal(view.current_measurement, false);
  assert.equal(view.calibration_authority, "UNALLOCATED");
  return view;
}
const allowed = "measurement-reader";
const descriptions = query(allowed, "describe");
assert.equal(descriptions.status, "RECORDED_SCOPE");
assert.deepEqual(descriptions.result.operations, ["describe", "read"]);
assert.deepEqual(descriptions.result.fields, {
  "fixture-quality": {type: "uint8", unit: "fixture-code", nullable: false},
  "logical-time": {type: "uint64", unit: "logical-ms", nullable: false},
  temperature: {type: "int32", unit: "mC", nullable: true},
});
const good = query(allowed, "read", "--generation", "2", "--channel", "temperature");
assert.equal(good.status, "RECORDED_VALUE");
assert.deepEqual(good.result, {generation: 2, type: "int32", unit: "mC", value: source.frames[2].temperature_mc});
assert.equal(good.scope_sha256, descriptions.scope_sha256);
assert.equal(good.reference_sha256, descriptions.reference_sha256);
assert.match(good.reference_sha256, /^[0-9a-f]{64}$/);

const rejectedInput = query(allowed, "read", "--generation", "3", "--channel", "temperature");
assert.equal(rejectedInput.status, "UNAVAILABLE_QUALITY");
assert.deepEqual(rejectedInput.result, {generation: 3, type: "int32", unit: "mC", value: null});
const withoutPermission = query("timing-reader", "read", "--generation", "2", "--channel", "temperature");
assert.equal(withoutPermission.status, "NOT_ADMITTED");
assert.equal(withoutPermission.result, null);
assert.notEqual(withoutPermission.scope_sha256, good.scope_sha256);
assert.equal(query(allowed, "read", "--generation", "100", "--channel", "temperature").status,
             "UNAVAILABLE_GENERATION");
const mismatch = JSON.parse(execFileSync("python3", args(allowed, "other-profile", "describe"),
                                        {encoding: "utf8", timeout: 5000}));
assert.equal(mismatch.status, "PROFILE_MISMATCH");
assert.equal(mismatch.result, null);
const unsupported = spawnSync("python3", args(allowed, "thermal-engineering-read-v1", "calibrate"),
                              {encoding: "utf8", timeout: 5000});
assert.equal(unsupported.status, 2);
assert.equal(unsupported.stdout, "");
console.log(JSON.stringify({profile: good.profile, node: process.version,
                            source_commit: source.source_commit, binary_sha256: source.binary_sha256,
                            checked: ["typed describe", "historical read", "unavailable-quality null",
                                      "scoped field refusal", "version refusal", "calibration unallocated"]}));
