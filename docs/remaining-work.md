# Implementation status and open gates

The authoritative development inventory is [CURRENT-IMPLEMENTATION.csv](../requirements/CURRENT-IMPLEMENTATION.csv). At the source revision e136d7ae8f07bd54a1a2e7d532636e80c3909537 (2026-12-02), it records 329 candidate obligations: 65 with scoped executable or verification candidate paths and 264 unmapped. Every acceptance is NOT RUN; independent review is OPEN. A partial mapping is not a completed requirement.

The [port progress ledger](../requirements/PORT-PROGRESS.csv) records a proposed replacement or historical-only disposition for all 25 deferred paths; ten feature paths have scoped replacements. The source ledger, not the label, determines remaining obligations.

## What can be demonstrated

Portable C logic, single-node composition, host and Zephyr virtual replay, QEMU and Renode candidate execution, SIL Kit recording exchange and coordinated participants, recorded and running local observation, finite SSE replay, seeded host scenario variation, ordered observation epoch contract, MDF cross-reader comparison, narrow VSS mapping, synthetic plant and upstream FMI/Chrono reference candidates, engineering facts, change impact and offline topology. These have distinct scopes and evidence maturity. Compare exact-revision artifacts through [provider inventory](provider-inventory.md).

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
