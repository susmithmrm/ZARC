# Problem resolution and deviation tracking

Copyright (c) 2026 Susmith Manalil Radhakrishnan. SPDX-License-Identifier: MIT.

SUP.9/SUP.10 working instructions; no normative changes. Canonical observed deviations and findings remain in [architecture-completion.json](../detailed-design/architecture-completion.json). GitHub issue #12 tracks individual disposition checkboxes; do not duplicate or overwrite canonical records merely to claim closure. All 15 D entries OPEN at inspection. 13 RF entries OPEN; RF14 CORRECTED_IN_RECORD, not an accepted product verdict.

| ID | Owner role (assignment pending) | Affected gates | Next disposition |
| --- | --- | --- | --- |
| D01 | Real-Time/Services | A04, A06 | Define and verify observation-failure containment without weakening mandatory readiness or local safety policy. |
| D02 | Platform/Lifecycle | A06 | Approve transition/state mapping and deadlines before claiming lifecycle conformance or changing the ABI. |
| D03 | Connectivity/Host | A06, A07 | Keep unsupported; specify authorized mode semantics and vectors before implementation. |
| D04 | Connectivity/Observability | A06, A07 | Document snapshot semantics; design bounded persistent delivery separately if selected. |
| D05 | Connectivity | A06 | Reconcile version source and compatibility policy under reviewed change. |
| D06 | Observability/Security | A06 | Approve versioned observation/catalog schema and authorized visibility before extending the ABI. |
| D07 | Verification/Real-Time | A05, A07 | Allocate measurement source, units, overhead, uncertainty and retention; do not infer resource fit from current counters. |
| D08 | Platform/SDK | A02, A06 | Review WP01 metadata experiment and integrate only an approved native descriptor contract. |
| D09 | Real-Time/System | A06 | Allocate clock identity, units, monotonicity, wrap/rebasing and cross-domain uncertainty per contract. |
| D10 | Real-Time/Native Integration | A04, A05 | Replace or bound handoff and repeat timing analysis; conditional no-self-suspension arithmetic is not feasibility evidence. |
| D11 | Storage/Security/Update | A05, A06 | Approve provider, integrity/authentication/anti-rollback, interruption/endurance and recovery evidence for exact hardware. |
| D12 | ML/Platform | A06, A07 | Keep advisory optional and non-authoritative; approve provider/job/output/fallback and evaluation contracts before implementation. |
| D13 | System/Real-Time | A02, A05 | Generate or approve per-configuration capacities and prove memory, queue, timing and overload behavior. |
| D14 | Program/Integration | A01, A02, A05, A07 | Obtain approved targets, independent peers/providers, physical evidence and partner acceptance. |
| D15 | Platform/Verification | A02, A03, A07 | Reconcile native inputs, actual artifacts and deployment observations without promoting candidate projections to admission. |

For each deviation/finding: identify exact observed revision and source; assess affected Z12 IDs, configuration, interfaces, safety/security, timing, compatibility and dependent work; classify severity and priority with actual owner; propose corrective change or justified deferral; obtain approval before modifying normative requirements or controlled design; implement separately; run positive, negative, boundary and regression measures; attach actual logs, commit, configuration and limitations; independent review if allocated; record disposition and communication. A deferred issue remains open with accountable rationale and trigger. No self-certified closure.

Initial prioritization proposal: D01, D10, D13, D15 first because local autonomy, timing and configuration evidence gate other work. Then D02, D03, D04, D05, D06, D07, D08, D09, D11; D12 and D14 require selected provider/physical scope and external evidence. Reassess with actual risk owner; no priority changes to frozen requirements. Review all RF01–RF13 in the same issue without assuming one-to-one mapping to deviations.

Use issue #9 for scope, #10 for trace, #11 for admission, #12 for problem resolution. Track actual review decisions and changes in their PRs; no automated approval masquerading as human review.
