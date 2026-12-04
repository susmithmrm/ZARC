# Implementation status and open gates

The authoritative development inventory is [CURRENT-IMPLEMENTATION.csv](../requirements/CURRENT-IMPLEMENTATION.csv). The ledger records the 2.0.0 implementation candidate obligations and current mappings. The [5.0.0 requirements register](requirements/5.0.0/README.md) has its own scope and evidence state. These mappings apply only to the 2.0.0 candidate. Use the generated [requirements explorer](https://zarc-labs.github.io/ZARC/requirements.html) for the published view, or run `python tools/workstream_inventory.py --lanes 30` at the exact revision under review. Every acceptance is NOT RUN; independent review is OPEN. A partial mapping is not a completed requirement.

The [port progress ledger](../requirements/PORT-PROGRESS.csv) records a proposed replacement or historical-only disposition for all 25 deferred paths; ten feature paths have scoped replacements. The source ledger, not the label, determines remaining obligations.

## What can be demonstrated

Portable C logic, single-node composition, host and Zephyr virtual replay, QEMU and Renode candidate execution, SIL Kit recording exchange and coordinated participants, recorded and running local observation including the native twin stream, finite SSE replay, seeded host and Zephyr scenarios including QEMU and Renode, ordered observation epoch contract, MDF cross-reader comparison, narrow VSS mapping, synthetic plant and upstream FMI/Chrono reference candidates, engineering facts, change impact, offline topology, host endurance/structural coverage, scoped supplier evidence, conservative correlation, incident reproduction, logical coordination, coherent observation links, scoped component exchange and release-review input checks. These have distinct scopes and evidence maturity. Compare exact-revision artifacts through [provider inventory](provider-inventory.md).

The combined virtual provider workflow, running synthetic C-to-browser observation, source-built FMI, closed-loop Chrono/C and actual native_sim-to-browser observation have scoped verification paths. Consult their exact workflow artifacts; this does not establish a fully coupled vehicle model or physical validation.

## Priorities

| Priority | Work | Evidence needed |
|---|---|---|
| 1 | Same-revision provider evidence | Actual artifacts, source and configuration identity, oracle comparison; cross-provider seeded execution remains open |
| 1 | Requirements coverage and review | Resolve unmapped and partial paths, independent necessity and applicability decisions |
| 1 | Physical verification | Approved benign fixtures, board execution, calibrated measurements, comparison with virtual reference |
| 2 | Integrated vehicle experiment | Actual component-to-geometry allocation, coupled models, representative signals and feedback |
| 2 | Engineering lifecycle | Explicit multi-node allocation, communication, authority, recovery, security and evidence reuse |
| 2 | Comparative evaluation | Equivalent workload, exact baselines, measured effort, uncertainty and independent review |

The proposed ST and NXP boards are build-only candidates. No HIL or qualified timing claim exists. Public stakeholder evidence covers 63 of 69 entries, not customer endorsement. Requirements 2.0.0 remains not frozen. See [review readiness](review-readiness.md), [freeze gates](requirements-v2/FREEZE-GATES.md) and [physical targets](physical-build-candidates.md).
