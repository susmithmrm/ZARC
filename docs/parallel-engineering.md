# Parallel engineering increments

Three independent increments are integrated against the current requirements candidate.

| Increment | Executable scope | Deliberate limit |
|---|---|---|
| Engineering facts | Versioned benign fact revisions, exact base digest, equal value provenance, conflicting values and units block resolution | No external supplier authority or approved change decision |
| Change impact | Existing requirement and path links, parent/child review candidates, explicit unresolved paths and unmapped IDs | No accepted evidence reuse, no mandatory test waiver, no complete dependency graph |
| Observation topology | Compare expected source/binary/provider identities against bounded offline reference recordings, report missing, unexpected, stale receipt and mismatched observations | No authenticated live telemetry, clock synchronization, 3D vehicle twin or physical state |

Run the CTest suite from a clean full checkout. The individual Python tests can also run directly. These are candidate implementation and verification paths, not closed normative obligations.

`python tools/change_impact.py --path src/control.c` reports review candidates for a proposed change, not the complete affected verification scope. Never use its output to skip CI.

The topology manifest is a declared offline reference inventory, not discovered or authenticated vehicle configuration. Receipt age uses a caller-controlled logical clock distinct from the recording's logical sample time. Missing or stale reports do not yield a usable value. The matching simulated result retains fault and raw input quality fields.

The engineering-fact tool preserves base and submitted revisions even when no resolution is possible. Its proposed result has no admission authority. Unit conversion, deletion, external identity validation and reviewed resolution are not implemented.

## Reference impact evaluation

ZARC-ENG-008 and ZARC-VER-021 candidate scope: `python tools/change_impact.py --reference-cases cases.json` compares the proposed review-check selection with explicit caller-supplied reference labels. The JSON input is an array of cases; each has `id`, `paths`, `changed_requirements`, `affected_checks`, `unaffected_checks` and `unknown_checks`. The latter three arrays must be a complete, disjoint partition of the current verification ID inventory; unknowns must not be silently classified as unaffected. Each case must identify a change. The report lists missed known-affected checks, unnecessary selected known-unaffected checks, uncertain checks, unresolved triage and unknown paths; totals are counts across cases, not unique checks or effort savings.

The existing tests exercise manually declared synthetic reference labels, including known misses, false inclusions and malformed partitions. They do not establish an independently approved reference corpus, complete dependencies, or permission to omit tests. Even a perfect fixture result leaves acceptance and independent approval OPEN.
