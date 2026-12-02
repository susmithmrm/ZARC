<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Composition and package resolution

Composition describes a concrete single node: placement, memory and CPU allocation, named resources, package versions, function instances and directed bindings. It is a declaration and verification tool, not a scheduler or deployment admission service.

Run with Python 3.10+:

    python tools/compose.py examples/thermal/composition.json

Schema 1 validates structure. Schema 2 resolves typed contracts and exact versions, returning a deterministic JSON plan with sorted assignments, bindings and referenced contracts and dependency-first package order. Invalid input returns exit status 1 and a diagnostic on stderr.

## Contract catalog

| Field | Current schema |
|---|---|
| Identity | Unique id and exact numeric major.minor.patch version; both binding endpoints use the same catalog entry |
| Type | i32 or u32; inclusive min/max within representation and unit domain |
| Unit | millidegree_celsius, permille or count; explicit conversion function for other semantics |
| Quality | valid_invalid or valid_invalid_unavailable |
| Time | node_monotonic clock and positive uint32 max_age_ms |
| Packages | Exact id/version dependencies, permitted placements and instances |

Rejected plans include duplicate definitions, missing versions, unsupported placement, cycles, incompatible bindings, multiple producers, unbound required inputs, ambiguous or unknown owners and aggregate declared budget overruns.

The thermal composition has a source, control function and observer, no physical resources. CPU permille and memory budgets are declared accounting values, not measurements. Output carries admission: none. Actual scheduling, identity, authorization, queues, runtime behavior, multi-node routing and physical isolation require separate evidence.

## Candidate trace

| Requirement | Scope and unresolved evidence |
|---|---|
| ZARC-SYS-011 / T-SYS-011 | Exact packages, typed ports, placement, declared allocations; component substitution and lifecycle remain open |
| ZARC-SYS-017 / T-SYS-017 | Version binding, clock, age and quality; runtime delivery, restart and initial validity open |
| ZARC-SVC-002 / T-SVC-002 | Missing dependency and cycle rejection; release admission open |
| ZARC-PL-003 / T-PL-003 | Ownership, unsupported placement and budgets; actual target capability and physical conflicts open |

TEC-012 and TEC-013 concern sample admission and ordered-stream semantics. See [tests](../tests/test_compose.py), [implementation allocation](../requirements/IMPLEMENTATION-ALLOCATION.csv) and [candidate requirements](requirements-v2/Z12.csv). None of these host fixtures closes independent acceptance.
