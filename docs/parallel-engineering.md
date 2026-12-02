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
