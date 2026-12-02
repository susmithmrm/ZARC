# Composition model

A composition declares one node, its placement, available function memory and CPU allocation, named resources, exact package versions, function instances and directed port bindings.

Run the compiler with Python 3.10 or later.

```sh
python3 tools/compose.py examples/thermal/composition.json
```

Schema 1 produces a structural validation summary. Schema 2 adds a contract catalog and resolves the selected packages and bindings into a JSON plan. Invalid input exits with status 1 and reports the error on stderr. A successful plan includes sorted instance-to-package assignments, bindings and referenced contracts, plus a dependency-first package order with deterministic ties. Reordering declarations leaves the emitted JSON unchanged.

## Schema 2

- Each contract is uniquely keyed by `id` and exact numeric `version` (major.minor.patch). Every package port references one catalog entry by `contract` and `version`. A binding requires the same entry at both endpoints. Publish a new version for a changed contract.
- Each entry declares an integer `type` (`i32` or `u32`), a `unit` (`millidegree_celsius`, `permille` or `count`) and inclusive `min` and `max`. Bounds must fit both the integer representation and the unit domain. Unit conversion requires a separately modeled function.
- The `quality` models are `valid_invalid` and `valid_invalid_unavailable`. Invalid represents rejected data, while unavailable represents absence of a usable observation. The `clock` is `node_monotonic` and `max_age_ms` is a positive unsigned 32-bit bound measured from the sample timestamp on that clock. These fields describe local metadata. Runtime producers and consumers must enforce the contract.
- Each package declares permitted `placements` and mandatory `dependencies`. Dependencies are exact `id` and `version` pairs. Each dependency of a selected package must have an instance in the same composition. Dependency order applies to package releases. Port bindings describe data flow, and several instances may share a package release.
- The compiler rejects duplicate definitions, missing versions, unsupported placements, dependency cycles, incompatible bindings, multiple producers, unbound required inputs, unknown or ambiguous resource owners and declared budget overruns.

The thermal model describes a sample source, thermal function and observer. Its demand is simulated data. The example uses logical roles within the host experiment and includes no physical resources. Declaration checks cover named exclusive ownership and aggregate budgets. CPU permille is an accounting allocation. All budgets and timing metadata are author declarations. The plan carries `admission: none`. Runtime authorization, execution schedules, code identity, queue capacity, physical timing, multi-node routing and hardware isolation require separate evidence and admission.

## Requirements trace

The links below identify candidate host verification against the published 1.1.0 requirements and the integrated [2.0.0 candidate](requirements-v2/Z12.csv). The [implementation allocation](../requirements/IMPLEMENTATION-ALLOCATION.csv) retains proposed links. No host fixture closes physical or independent acceptance.

| Z12 requirement and measure | Candidate evidence and open scope |
|---|---|
| ZARC-SYS-011 / T-SYS-011 | Exact package versions, typed ports, placement, declared allocations and dependency checks in `tools/compose.py`. Host fixtures reject missing packages, duplicate instances and incompatible ports. Independent component substitution, lifecycle and the remaining descriptor fields are open. |
| ZARC-SYS-017 / T-SYS-017 | `tests/test_compose.py` rejects a binding between cataloged versions and validates declared clock, age and quality. Transport, initial validity, restart and runtime delivery behavior remain open. |
| ZARC-SVC-002 / T-SVC-002 | Host fixtures reject a cycle and a cataloged dependency version without an instance. Release admission remains open. |
| ZARC-PL-003 / T-PL-003 | Host fixtures reject unsupported placement and conflicting logical ownership. Target capabilities, execution modes and physical conflicts remain open. |

Candidate PL-003 additionally requires exact and over-budget aggregate fixtures; SYS-017 includes explicit port units, bounds and clock contracts. TEC-012 and TEC-013 govern allocated sample admission and ordered-stream semantics. Independent review, cross-node/runtime evidence and Z12 acceptance remain open.
