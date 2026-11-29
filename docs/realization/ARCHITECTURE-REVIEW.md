# SWE.2 architecture consistency and review disposition

Copyright (c) 2026 Susmith Manalil Radhakrishnan. SPDX-License-Identifier: MIT.

Baseline: [requirements-v1.0.0](https://github.com/susmithmrm/ZARC/releases/tag/requirements-v1.0.0). Work package SWA-001, internal architecture review, not independent agreement or release admission. Apply [AGENTS.md](../../AGENTS.md). Z12 remains sole normative register. This review records current design gaps and corrections, not old implementation acceptance.

## Frozen document review

| Controlled scope | Cross-check and disposition |
|---|---|
| Z00, Z01 | Exact mission, 2030–2035 vision, companion-first then edge order; restored implementation sequence in subordinate design |
| Z02, D01–D08, D10, D23–D25 | Native composition, local authority, graph, independent components and five-state identity; no parallel scheduler or second hardware database |
| Z03, D03 | Native scheduling/ISR/callback/lifetime and interference requirements; actual self-suspension invalidates assumed timing method, blocked |
| Z04, D08, D23–D24 | Hardware facts, exact target/ABI, all five deployment classes and inventory; physical support and artifact recovery allocations open |
| Z05, D09, D25–D26 | Lifecycle transition table matches diagram; health distinct from readiness; observer gap and storage dependence require implementation-phase correction |
| Z06, D10–D12, D21 | Versioned typed semantics, link/producer epochs, freshness/ordering, independent protocols; concrete per-profile interfaces proposed, approved bounds open |
| Z07, D05–D07, D13–D15, D22, D26 | Host/guest/vehicle independence, optional fleet and AI, IPC ownership; current fixture not physical host/SoC proof |
| Z08, D16–D18 | Scoped safety/cyber assurance, role/object authorization and activation/recovery; independent review, exact policies and product allocations open |
| Z09, D19 | All 101 selection conditions tied to frozen dictionary text; per-scope ALL and 10 protected portfolio IDs, conditional dependency checks; production resolver open |
| Z10, D20 | Open SDK, supplier/IP boundaries, customer obligations and lifecycle economics; partner agreements and independently measured comparisons open |
| Z11, Z14, Z15 | All findings remain subject to evidence; additional source findings in reference design data; no accepted safety or process verdict |
| Z12 | 267 individual design reviews, primary responsibility and canonical verification ID/method/gate consistency; semantic/feasibility agreement open |
| Z13 | Public source register is informative; exact adopted versions, licensed documents and independent review remain required |
| Z16, Z17 | Derived implementation sequence and allocation preserved; no claim of source or test acceptance |
| Z18, Z19 | Legacy distributed plus future domain, zone and RT island, partner evaluation; no compulsory network, AI or cloud |
| Z22, Z23, Z24 | Initial three-controller bench is not four-controller portfolio acceptance; all BOM values planning assumptions; 50 configured contracts separate physical and simulated channels |
| BASELINE, RELEASE-NOTES | Frozen release and change-control authority preserved; historical test-count note is a frozen snapshot, not current test status |
| D01–D26 and atlas | All diagram sources considered in domain cross-check; exact source/atlas equality checked in existing documentation CI, not independent validation of a deployed graph |
| Three engineering templates | Contract fields, target admission and verification record obligations carried forward; exact scope-specific filled records remain open |

## Architecture findings and dispositions

| Finding | Disposition |
|---|---|
| A01: edge-first interpretation conflicts with Z00 | Corrected: companion first, edge is independent minimum-core analysis |
| A02: portfolio/non-applicability scope ambiguity | Corrected derived design: nonwaivable portfolio set, per-ID scope assignment, no ALL false opt-out |
| A03: selected predicate prerequisites not fully explicit | Frozen condition linked verbatim; conditional cases and unknown triggers block affected selection; full resolver and approved facts still open |
| A04: only edge interface instances proposed | Four profile designs and additional remote/IPC/deployment/advisory contract instances documented; numeric bounds and concrete ABI open |
| A05: lifecycle transitions not directly reconciled with D09 | All 14 transitions represented and checked; owner, precondition, failure and open deadline per transition |
| A06: candidate simulator timing proof invalid | Blocked; actual suspension and incomplete inventory, no physical or WCET proof |
| A07: aggregate readiness, observation and maintenance coupling | Current source paths identified in reference design data; proposed independent local admission, bounded visibility and optional persistence; implementation not modified |
| A08: first-slice endpoint field not generalized | Resolve each endpoint per manifest and allocate independent pending/effect state; no assumed shared capacity |
| A09: broad deployment class or profile label could imply physical support | Actual identities, five deployment classes, exact per-profile limitations and external physical evidence explicitly open |
| A10: individual design reviews lacked direct verification linkage | Each references original Z12 verification ID, method and gate; acceptance remains NOT RUN |

## Approval and verification boundaries

Architecture review checks are not a product assessment. The [reference design](reference-design.json) has proposed port fields and transitions, but all selected ports still need exact approved ABI/schema, limits, ownership, state compatibility, runnable inventory, interference and resource analysis. The [selection model](selection-model.json) captures the design of selection conditions, not an executable production configuration authority. Every applicable requirement retains its exact acceptance criteria in Z12; positive, negative, boundary and integration cases or approved exclusions are required for software scope (VER-011). Separate physical, partner, assurance and cost evidence remains necessary where allocated.

The design review records are author-generated; no independent sign-off, reviewer authority, complete source-line audit, hardware suitability, licensed standards conformance or successful product architecture admission is asserted. Current source review is targeted at the architecture boundaries listed in the reference design; actual implementation review follows SWE.3–6. Record agreement and open risk disposition in PR #2 or the authorized review system. Do not close SWE.2 or merge on structural checks alone.

## Final logical baseline review

Re-read all 267 normative statements against their individual realization decisions, and rechecked canonical verification ID/method/gate. Clarified 14 design decisions (mandatory readiness, redundancy synchronization, persistent completion, diagnostic response, configuration-compatible activation, release support policy, coordinated readiness, governance conflicts, advisory timestamps and uncertainty, data anonymization, applicability coverage, physical kit evidence and power-mode metrics). These clarifications do not change Z12 or approved acceptance criteria. See [logical baseline decision](LOGICAL-BASELINE.md) for scope, evidence and open admission gates.
