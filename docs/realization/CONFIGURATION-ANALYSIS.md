# SWE.2 configuration feasibility and first interface slice

Copyright (c) 2026 Susmith Manalil Radhakrishnan. SPDX-License-Identifier: MIT.

This is a subordinate analysis of [the software architecture](SOFTWARE-ARCHITECTURE.md), frozen [Z12](../architecture/12-Requirements-Verification.csv) and [Z09](../architecture/09-Verification-Engineering.md). [Reference design data](reference-design.json) and [selection model](selection-model.json) are proposed design artifacts, not accepted configurations, new requirements or production evidence. All requirement acceptance remains OPEN.

## 1. Configuration-specific timing and resources

All four native simulator manifests allocate two illustrative contexts. The existing [response-time analysis](../../tools/timing_analysis.py) supports constrained deadlines, fully preemptive fixed priority, one core and no self-suspension. Applying its recurrence to the declared values yields the following **conditional arithmetic only**.

| Context | Period us | Deadline us | Execution us | Blocking us | Jitter us | Conditional response us | Conditional margin us |
|---|---:|---:|---:|---:|---:|---:|---:|
| controller_owner | 10000 | 8000 | 1000 | 4000 | 100 | 5100 | 2900 |
| virtual_device | 10000 | 8000 | 500 | 0 | 100 | 1600 | 6400 |

For both declared contexts, execution utilization is 15%; allocated stacks total 10,240 bytes (15.625% of declared 65,536-byte RAM), leaving 55,296 bytes before all other memory costs. This is not total RAM consumption or proof of headroom. The 262,144-byte flash budget has no actual section/partition accounting here. Queue budgets are four core and two bulk slots, not measured queue high-water. The provider command and reply queues are each two slots in the current source; their mapping to allocated classes remains unresolved. No CPU, startup, energy, jitter or actual memory margin is asserted.

**Admission blocked.** The source [provider fixture](../../platform/zephyr/runtime/src/provider_fixture.c) has a synchronous reply wait of up to 4 ms per exchange. The [main loop](../../platform/zephyr/runtime/src/main.c) calls sampling and can call effect exchange in one iteration, with additional selected lifecycle, observation and protocol work; two waits alone can reach the 8 ms candidate deadline before execution or jitter. Its 1 ms sleep is not evidence of a complete periodic activation model. The lower-priority worker is event-driven, not proven to have the declared minimum interarrival. The existing RTA therefore does not apply to actual behavior. Kernel/system work, callbacks, IRQs and I/O costs are not reconciled. The simulator has no physical timing, flash, wake or energy qualification.

Preferred design: keep the native RT owner serialized and separate bounded provider transfer/completion from the periodic control path, using native synchronization and static buffers. Revalidate the actual runnable inventory, release policy, queue arrival/service model and WCET/blocking/interrupt/interference allocations before applying a suitable analysis. If a justified selected architecture retains suspension, use a supported suspension-aware method instead; do not pass false assumptions to the current tool. Native zbus listener context and workqueue coalescing are evaluated for the pinned Zephyr version, not assumed asynchronous. Do not implement a parallel scheduler or driver facade.

The four simulator profiles are candidate fixtures, not equivalent physical proof. Companion and zone currently have no selected physical UART/CAN/LIN, and integrated IPC is simulated. No G1-C-LAB allocation follows merely from a companion profile. The frozen 24 h/10 ms, 100 ms nominal UART, 20% headroom and strict queue occupancy criteria remain scoped to their approved physical reference only.

## 2. Minimum-core analysis slice — standalone virtual indicator

Use the edge simulator manifest as an independent minimum-core analysis example. The frozen Z00 baseline specifies companion-first implementation; the example does not supersede that sequence. The companion design must pass the applicable review gates before its SWE.3 admission. This is deliberately a narrow benign scope: endpoint 1, 10 ms release period, 8 ms allocated deadline, 50 ms feedback age, 40 ms health limit, maximum 100 ms request validity. These are manifest allocations, not new Z12 thresholds. No remote link, physical actuator, production safety function or AI is admitted.

| Boundary | Proposed concrete port | Direction and ownership | Capacity / timing |
|---|---|---|---|
| P01 | Sample | Virtual provider to local owner | One latest value; explicit coalescing and sample age |
| P02 | Local intent | Trusted local policy to local owner | One pending operation, exclusive validity |
| P03 | Effect token | Owner to virtual provider | One outstanding token until synchronized release |
| P04 | Snapshot | Owner to authorized local engineering view | One coherent latest generation, freshness/loss explicit |
| P05 | Progress | Runnable owner to supervisor | Latest progress with deadline/miss accounting |

Detailed field types, ranges, lifetime and test directions are in the reference design data. Four additional proposed local ports cover lifecycle, catalog, actual deployment identity and authorization (P06–P09); their time/size allocations require approval. These are logical port schemas, not frozen C ABI or physical wire layouts. All fields have versioned schema identity in the resolved graph. Only C02 may admit a local effect; C04 owns the simulated device execution, and a subsequent independent sample establishes observed state. P02 timeout does not reverse or prove a physical effect. P04 is read-only and cannot be used as an output-control path. P01/P04 latest-value semantics are explicit and do not replace counted event channels where allocated. Counters saturate/report exhaustion or require a new epoch rather than silently wrapping.

Proposed lifecycle: reset -> not ready -> initialize -> fresh sample and required checks -> ready; quiesce refuses new work; suspend/resume invalidates old readiness; stop releases ownership after pending work is resolved. Timeout, missed deadline and missing feedback yield approved unavailable/degraded disposition for this benign fixture; the exact fallback and completion deadlines remain approval items, not inferred from a physical safety goal. No host link or persistent state dependency is required by the minimal architecture merely because the existing simulator build currently links storage.

The proposed minimum-core static graph in the reference design data has eight logical nodes, startup dependencies, one resource authority with phase ownership and a single whole-image deployment unit. It is deliberately not the actual resolved edge build. Current NVS, zbus and virtual PM selections need explicit reconciliation before feature-off claims. The design checker rejects startup cycles, duplicate resource IDs and missing deployment membership. Metadata and authority allocations do not necessarily imply executable services.

## 3. Applicability and configuration model

The [derived predicate model](selection-model.json) covers every canonical expression, with source facts, derived aliases and explicit prerequisite checks. Inputs come from approved product selections, resolved native bindings/ports, graph, lifecycle and data assessment, with source/version. Three-valued evaluation distinguishes true, false and unknown. A missing fact, unknown prerequisite or contradiction blocks affected admission; false is not an approved N/A until rationale and reviewer are recorded. Scope proposals per requirement are in the component catalog; program, release and portfolio obligations cannot disappear through an image selection. The checker exercises representative tri-state/implication cases (unknown facts, AI OR, zonal derivation, companion UART selection, missing broker prerequisites and contradictory update dependency). This is a design-level sanity check, not a production resolver or complete VER-023 verification. Conditional subcases (e.g. TSN synchronization, service inventory, cyclic transport and per-artifact activation) require product allocation.

## 4. All four profile allocations and lifecycle

The [reference design data](reference-design.json) describes companion, edge, zonal and integrated RT profile placement, local versus selected remote contract families, actual manifest endpoint IDs, dependencies, verification direction and unresolved allocations. Companion-first sequencing is preserved. The local authority, health, observation and native provider contracts remain common. Each additional link, endpoint, guest or processor domain requires its own allocation and approved bounds. Nine additional cross-profile contract instances describe selected link, remote intent, snapshot/event, guest mode, routing, domain compatibility, deployment, authorization and optional advisory boundaries. Local endpoint ports are instantiated per resolved endpoint rather than hard-coded to endpoint 1. The D09 lifecycle transition table and all five deployment-unit classes are explicitly represented, with owner, eligibility and failure behavior; all quantitative transition/recovery bounds remain OPEN. No simulated profile is accepted as physical topology or target evidence.

## 5. Admission criteria and architecture decisions

See [the companion-first admission increment](COMPANION-ADMISSION.md) for source-bound candidate facts, context and queue inventory, proposed local dependencies and verification cases. It refines this analysis without closing any admission gate.

| Gate | Evidence required before affected SWE.3 admission | Current disposition |
|---|---|---|
| A01 | Accountable scope and architecture/port agreement, reviewer and dependencies | OPEN |
| A02 | Resolved native graph, required port compatibility, ownership and feature-off dependency check | OPEN |
| A03 | Complete applicable requirement selection with reviewed exclusions and scope | OPEN |
| A04 | Exact runnable inventory, workload, supported response-time method and approved bounds | BLOCKED |
| A05 | Linker/resource accounting, queue analysis, startup/CPU/energy budgets | OPEN |
| A06 | Approved transition and fallback behavior, local data/access policy and observation catalog | OPEN |
| A07 | Planned independent verification cases and evidence identity, reviewer independence | OPEN |

No accepted entry to implementation is claimed. Work on an isolated build-time design/verification prototype may be reviewed separately as a controlled engineering work product, not as product software acceptance. For physical admission, HSI, target protection, actual timing and independent bench remain separate. For partner and regulatory obligations, accountable external reviewers and evidence are required.

References: [official VDA QMC publications](https://vda-qmc.de/en/automotive-spice/automotive-spice-veroeffentlichungen/), [Zephyr 4.2.0 documentation](https://docs.zephyrproject.org/4.2.0/). Use the applicable controlled standards editions and licensed guidelines for independent review.
