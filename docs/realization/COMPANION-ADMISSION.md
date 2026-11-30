# Companion reference — SWE.2 admission increment

Copyright (c) 2026 Susmith Manalil Radhakrishnan. SPDX-License-Identifier: MIT.

Baseline [requirements-v1.0.0](https://github.com/susmithmrm/ZARC/releases/tag/requirements-v1.0.0). Work package SWA-001 / companion-first analysis. This is a configuration-specific engineering work product subordinate to [Z12](../architecture/12-Requirements-Verification.csv), [software architecture](SOFTWARE-ARCHITECTURE.md) and [reference design](reference-design.json), not a second requirements baseline. The [machine-readable admission record](companion-admission.json) preserves exact source observations, candidate facts, proposed allocations and review gates.

## Current candidate and target direction

The native simulator companion manifest has four services, one virtual indicator, a lab-local framed queue, virtual PM, zbus and NVS. It selects no physical UART/CAN or IPC. The same main thread performs provider exchange, control, observation and lab-wire dispatch. This is useful regression coverage but not an independent host or physical G1-C-LAB reference.

The proposed native architecture separates local authority, native device execution, independent supervision and local policy from optional host-facing session and guest coordination. A bounded native provider handoff must not suspend the periodic owner. Owner admission is not whole-system smoke-test success. Observation failure invalidates the view, not an unrelated local function. Persistence policy must distinguish required identity facts from optional storage. No new general scheduler, HAL or compulsory host service.

## Resource and execution analysis

The 10 ms period and 8 ms deadline, 64 KiB RAM and 256 KiB flash declarations are candidate allocations. A synchronous sample exchange may wait 4 ms, and a same-iteration effect exchange may wait another 4 ms. Their combined wait allowance equals the candidate deadline before execution, jitter or observer work. The current 1 ms polling sleep does not establish periodic release. Native IRQ/kernel/worker inventory is incomplete; the previous conditional RTA cannot admit this implementation.

The source declares two command slots, two reply slots, two lab-frame slots and four observation slots: ten physical queue slots across four different queues, excluding other retention. The manifest's four core/two bulk budgets are not reconciled with their element sizes, simultaneous occupancy or class mapping. No conclusion of either compliance or exact byte overrun follows from summing unlike queues. Require per-class mapping, buffer ownership, bounded arrivals and service, usable capacity and actual high-water, plus separate retained-history accounting.

For the proposed benign workload, allocate one sample opportunity per period and one outstanding effect per endpoint; the remote arrival/service, history, observer cost and worker priority/deadline allocations remain OPEN. Capture actual native build and runtime inventory and choose a supported timing method only after its assumptions are verified. All startup/CPU/energy/headroom and other quantitative budgets require accountable approval and appropriate measurements.

## Applicability and verification

The admission record evaluates all 101 selection expressions against limited source-backed candidate facts. Unknown facts remain unknown; even a true or false candidate value is not an approved applicability or N/A verdict. The local lab queue is not proof of an admitted external link or trusted host, so those product facts remain unresolved. Preserve all mandatory portfolio obligations. All 267 acceptance records remain OPEN. Twelve planned verification scenarios link to exact canonical IDs; they are not substitutes for the full applicable Z12 acceptance and have not been executed by this work.

## Admission decision

A01 agreement, A06 lifecycle/authority and A07 verification/reviewer approval are OPEN. A02 native composition, A03 approved applicability, A04 timing feasibility and A05 resources are BLOCKED. Do not admit this design to product implementation solely on CI or candidate arithmetic. Before affected SWE.3 work, agree exact interface and workload bounds, local benign fallback, scope, owners and review authority. A separately approved engineering experiment to capture native build/runtime inventory or evaluate handoff can provide evidence without claiming product acceptance. Physical, supplier and independent assurance evidence remains external.

## Controlled architecture experiment

The isolated [native handoff probe](../../platform/zephyr/architecture-probe/src/main.c) exercises native one-slot queues, delayed provider completion, local progress without waiting, busy/exhausted identity refusal, stale completion rejection, separate feedback and an expired queued effect. In the expiry scenario, elapsed time does not release the owner’s token: quiescence and reuse remain refused until a matching provider response reports that the operation was not applied. The change is an isolated SWE.2/SWE.3 experiment, not the retained application or complete timing/safety evidence; exact-head native CI is required before this scenario is recorded as executed. The native CI workflow also captures the exact companion build's generated configuration, DTS/map/ELF identities, native configuration fields and selected symbol sizes using [the build probe](../../tools/architecture_build_probe.py). Host ELF sections are not target RAM/flash measurements. The results can inform A02/A04/A05; all gate verdicts remain unchanged until evidence and approved allocations are reviewed.

The [candidate selection executable](../../tools/architecture_selection.py) derives the 101 expression results and all 267 requirement dispositions from the existing model and source-bound companion facts. It rejects duplicate/unproven facts, global scope overrides and invalid types, propagates blocked dependencies and preserves portfolio obligations. The design validator reuses the same evaluation functions; the dedicated regression suite checks missing/contradictory facts and transitive blockers. CI archives the candidate-only result; no automatic applicability approval is possible.

## Latest verified engineering evidence

At reviewed commit `dbb9a6a574612542eff6c14c4bac3f91cb4d4b36`, native CI [run 46207708036](https://github.com/susmithmrm/ZARC/actions/runs/46207708036) completed all steps successfully, including native simulator tests and companion build inventory capture. Design CI [run 46207707996](https://github.com/susmithmrm/ZARC/actions/runs/46207707996) passed selection regression and artifact archive. These are narrow experiment and collection results, not verification of actual application timing or closure of A02–A05. Raw inventory values have not been independently assessed.
