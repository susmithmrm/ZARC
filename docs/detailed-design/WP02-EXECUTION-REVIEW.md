# WP02 — companion native execution inventory evidence review

Copyright (c) 2026 Susmith Manalil Radhakrishnan. SPDX-License-Identifier: MIT.

This is subordinate evidence review, not a replacement for frozen [companion admission](../realization/COMPANION-ADMISSION.md) or approved execution detailed design. Actual source: [native CI job 141240057899](https://github.com/susmithmrm/ZARC/actions/runs/46228902595/job/141240057899), successful run at architecture-v1.0.0 commit 0a43c27152f935461a81a45b8d492e35f2b7057c. The [CI log extract](companion-build-log-extract.json) contains the actual printed inventory summary; the raw archive has not been independently examined.

| Context | Reported setting / symbol | Disposition |
|---|---:|---|
| Main/controller owner | 8192 bytes | Matches candidate stack declaration, priority 1 |
| Virtual provider worker | 2048 bytes | Matches candidate worker stack symbol |
| System workqueue | 1024 bytes | Not a separate context in the two-task candidate manifest; reported priority -1 |
| ISR stack | 2048 bytes | Interrupt inventory and shared-stack accounting OPEN |
| Idle stack | 256 bytes | Native idle context and actual allocation OPEN |

The two declared application stack sizes total 10240 bytes. Three additional native stack settings total 3328 bytes; these are configuration values, not proof of allocated physical RAM or simultaneous usage. The queue objects commands, replies, lab_queue and zarc_observations each have one reported 72-byte symbol. That is object size, not payload storage or high-water occupancy. Exact linker sections, payload storage, native overhead, alignment, stack watermark, ISR/worker runtime, callbacks and actual scheduling remain unresolved. The reported CONFIG_SMP value is null in the summary; absence is not independent execution topology proof. Actual simulator image is not physical MCU memory accounting.

The [inventory comparator](../../tools/wp02_inventory.py) derives this discrepancy from the recorded evidence and current candidate manifest; it refuses unresolved required stack facts and reports declaration mismatch. Tests cover the actual record, a conflicting size, missing context and nonunique worker symbol. It does not approve a budget or infer deadline feasibility. WP02 application change remains gated: R1 provider waits and incomplete interference assumptions from frozen admission remain open. No actual control code changes made.

Trace: RT-002 and RT-019 context inventory; RT-009 interference; RT-033 instrumentation; RT-034 miss disposition; VER-009 reproducible measurement; ADOPT-048 and ADOPT-053 resource and performance allocation. All exact Z12 acceptance remains OPEN. C03/C04/C06 accountable review and configuration admission A04/A05 remain blocked. Next evidence: obtain full resolved build artifacts and reconcile kernel/runtime contexts and actual memory, allocate arrival/interference bounds, evaluate native nonblocking handoff in approved configuration, then verify timing and resources.
