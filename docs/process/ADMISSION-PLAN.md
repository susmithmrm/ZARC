# Companion admission — closure work plan

Copyright (c) 2026 Susmith Manalil Radhakrishnan. SPDX-License-Identifier: MIT.

Status: proposed actions, not admission. Existing [companion admission](../realization/COMPANION-ADMISSION.md), [SWE.2 review](../detailed-design/SWE2-CLOSURE-REVIEW.md) and [architecture completion](../detailed-design/ARCHITECTURE-COMPLETION.md) remain authoritative. Track issue #11. No changes to frozen design or gate verdicts.

| Gate | State at inspection | Accountable role | Action and exit evidence |
| --- | --- | --- | --- |
| A01 | OPEN | Program/System | Record intended use, exact candidate configuration/commit, owners, stakeholder agreement and independent reviewer need; dated actual approval. |
| A02 | BLOCKED | Platform/Native Integration | Reconcile Kconfig, DTS, Ninja graph, link map, component/port ownership and excluded features; compare actual artifact identities and HSI; review discrepancy disposition. |
| A03 | BLOCKED | System/Program | Run architecture selection candidate; review 101 expressions and all applicable facts, unknowns, exclusions and portfolio obligations; obtain accountable approval of exact selection. |
| A04 | BLOCKED | Real-Time/Verification | Approve workload, release/deadline and context assumptions; demonstrate bounded nonblocking handoff, actual thread/IRQ/callback inventory and valid analysis; run timing measures with uncertainty. No observed max as WCET. |
| A05 | BLOCKED | Real-Time/Hardware/Verification | Allocate and measure startup, CPU, stack, RAM, flash, queues and energy/headroom on exact target; compare with canonical bounds and record uncertainty. |
| A06 | OPEN | System/Security/Safety | Agree lifecycle/state transitions, local authority, typed access, error/fallback, update and recovery policy; disposition D01/D02 and related gaps; verify positive and negative scenarios. |
| A07 | OPEN | Verification/Quality | Review C-V01–12 and applicable Z12 measures, exact configuration, expected/actual, raw hashes, independent review and unresolved gaps. |

## Evidence and dependencies

A01 and A03 define exact scope; A02, A04 and A05 establish technical feasibility for that scope; A06 and A07 require approved behavior and verification. Activities may overlap, but no gate may be declared closed based on an unapproved allocation. Preserve all original requirements and portfolio scope. The native handoff probe is an experiment, not evidence that the retained runtime is nonblocking. Existing historical native CI and candidate graph evidence may be reused only for the same verified inputs and bounded claims.

Commands from repository root (actual execution and artifacts recorded separately):

```sh
python docs/verify_baseline.py
python docs/verify_realization.py
python docs/verify_architecture_completion.py
python tools/verify_evidence.py --trace-only
python tools/architecture_selection.py --out build/companion-selection-candidate.json
```

Use existing native CI for pinned Twister builds and exact artifact inventory; no claim of physical target proof. HIL needs selected donated/borrowed equipment at no personal cost, approved safe low-voltage setup, independent measurement and actual reviewer. No real vehicle use. See [HIL guide](../HIL-AND-EVIDENCE.md) and [Z09](../architecture/09-Verification-Engineering.md).
