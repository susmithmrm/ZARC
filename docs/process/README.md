# Automotive SPICE P0 engineering increment

Copyright (c) 2026 Susmith Manalil Radhakrishnan. SPDX-License-Identifier: MIT.

Record date 2026-11-30; reviewed source and tests at `0564acb59f4b2cd83585ef0c823c2e32bf6672ac`. Proposed CL2 readiness work, not assessment. See [scope](ASSESSMENT-SCOPE.md), [gate plan](ADMISSION-PLAN.md), [problem tracking](PROBLEM-TRACKING.md). Issues #9–12 created for the four actions.

## Historical trace review increment (2026-11-30)

The counts below describe the reviewed snapshot, not the current checkout. For current counts and open work, consult the [implementation status](../IMPLEMENTATION-STATUS.md) and run its project-status command.

The reviewed snapshot of the [trace register](../REQUIREMENT-TRACE.csv) contained 22 candidate code/test mappings supported by direct source and test inspection. At that snapshot, every row remained OPEN and all 267 canonical verdicts were NOT RUN. The mapped test source is not an acceptance result or an assertion of complete coverage. At that snapshot, 245 remaining rows required review; external responsibility may be the correct allocation. Do not mechanically infer requirement coverage from catalog membership.

The frozen tag contains the original empty candidate fields. The baseline and architecture validators now permit existing canonical, root-contained candidate paths in the live trace while continuing to reject acceptance promotion and canonical changes. The historical completion model remains unchanged. The frozen manifest and tags are not edited. Regression covers valid links, unsupported status, empty gaps, duplicate/missing/escaping paths. Exact-head CI is required.

| Requirement | Candidate observation and residual evidence |
| --- | --- |
| ZARC-SYS-001 | Local intent and feedback proceed while link.connected is false; physical outage/reconnection, timing, remote unavailable reporting and approved allocation remain unverified. |
| ZARC-SYS-004 | Portable snapshot derives value/quality from supplied feedback; simulated disagreement/cancellation and stale quality exercised. Independent instrument, tolerance and physical feedback evidence pending. |
| ZARC-SYS-006 | Required readiness and failed dependencies exercised; exact mandatory hardware, configuration checks and D01/A06 disposition pending. |
| ZARC-RT-005 | Fixed traffic queues and caller-owned advisory capacity exercise exhaustion refusal and preserved bytes. Full critical-path allocation audit and target measurements remain open. |
| ZARC-RT-008 | Periodic poll/completion tests check skipped and missed releases and backwards tick rejection. Native clock source, counter-wrap and wall-clock independence evidence open. |
| ZARC-RT-014 | Bulk queue filled, extra bulk refused, core frame accepted and popped first. Measured allocated bounds under target load pending. |
| ZARC-SVC-002 | Configure rejects missing dependency, cycle and duplicate fixture. Approved resolved native graph and configuration admission remain open. |
| ZARC-SVC-003 | Required service start failure and unavailable runtime before first feedback exercised. Hardware initialization, delayed dependencies and approved readiness/fallback pending. |
| ZARC-SVC-004 | Failed start releases resource and prevents dependent init; reverse normal release checked. Failed-init resource rollback coverage and approved transition/resource allocation pending. |
| ZARC-SVC-005 | Quiesce prevents admission; stop with outstanding effect refuses. Approved state table, new-work exceptions and timing bounds pending. |
| ZARC-SVC-011 | Valid and refused lifecycle transitions, failed quiesce and stop while effect outstanding exercised. Callbacks do not establish bounded deadline completion; A06/D02 remain open. |
| ZARC-SVC-012 | Denied/in-flight/removed cancellation retains prior observed value and reports unknown outcome. Physical effect removal and feedback causality require approved independent bench evidence. |
| ZARC-SVC-013 | Independent service remains admitted after another start fails; disabling advisory preserves local runtime progress. Actual timeout, restart, resource isolation and physical scope open. |
| ZARC-CON-002 | Separate link instances accept same request ID under distinct principals; disconnect and session renewal exercised. Physical per-link allocation and complete independent reset scenario pending. |
| ZARC-CON-003 | Incompatible major open refused before compatible open. Explicit full state nonmutation and independent peer verification remain open. |
| ZARC-CON-005 | Unknown age refusal, validity tracking and accepted/expired ledger tested; complete expiry/no-effect boundary and approved clock/freshness policy pending. |
| ZARC-CON-006 | Duplicate same-session intent returns retained status; changed desired value conflicts; distinct principal instance independent. Full method/identity and retention scope review open. |
| ZARC-CON-008 | Expired and old-session ledger results unknown rather than confirmed failure. Independent client snapshot reconciliation and approved timeout policy pending. |
| ZARC-CON-012 | Disconnected link reports unavailable and local execution works without link; full remote observation invalidation/reconnect with physical peer remains open. |
| ZARC-CON-015 | Barrier, event gap, producer epoch change and invalidated cache exercised. Complete concurrent snapshot/event handover and independent peer recovery pending. |
| ZARC-CON-016 | Fixed request capacity returns BUSY and old-session outcome unknown; 128 session cycles exercised. Approved eviction policy, load and measured memory/timing remain open. |
| ZARC-ADOPT-054 | Opaque advisory storage disabled while independent runtime progresses. No actual inference, model identity, timeout, overload or physical isolation evidence; D12 open. |

## Repeatable completion procedure

1. Read the canonical need, requirement, gate, acceptance and selection scope. Determine actual responsibility and source/symbol, not merely a filename association.
2. Review exact implementation and corresponding test assertions; enter existing candidate paths and the specifically missing acceptance evidence. Verify reverse links and unallocated source/test coverage. Do not invent evidence or mark a test PASS from source inspection.
3. Derive and review test measures from the canonical acceptance, execute at exact revision/configuration, retain expected/actual, raw artifact identity, instrument/workload/uncertainty where appropriate, reviewer and residual defects.
4. Obtain accountable disposition in the existing trace/evidence process; report any unresolved physical, supplier, review or selection obligation. Run trace-only and design gates, then exact CI. No acceptance changes under this increment.

Original next step: review remaining rows in bounded batches by WP01–WP06; prioritize companion applicable requirements but preserve portfolio scope. Issue #10 records progress, coverage and unresolved allocations. Evidence review is required before any acceptance decision.

## Subsequent engineering increments

See [companion engineering increment](COMPANION-INCREMENT.md) for additional candidate mappings, evidence integrity changes and the pending real-time implementation slice. The 22-row count above describes the initial increment, not the current total.

