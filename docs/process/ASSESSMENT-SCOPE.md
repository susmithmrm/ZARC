# Automotive SPICE assessment preparation — internally agreed initial scope

Copyright (c) 2026 Susmith Manalil Radhakrishnan. SPDX-License-Identifier: MIT.

Record date: 2026-11-30. Inspected main: `0564acb59f4b2cd83585ef0c823c2e32bf6672ac`. Status: initial engineering scope internally authorized on 2026-11-30; exact configuration admission and independent review remain OPEN. No capability rating. Reference: [VDA QMC Automotive SPICE publications](https://vda-qmc.de/en/automotive-spice/automotive-spice-veroeffentlichungen/), PAM 4.1 (August 2026); Cybersecurity 2.0 where allocated. Paid guidelines not reviewed. Apply [AGENTS.md](../../AGENTS.md). Target CL2 readiness per selected process for this initial increment; CL1 outcomes must first be evidenced. The project-wide CL3 readiness target remains unchanged under AGENTS.md. Do not equate this preparation record with an assessment.

## Scope and responsibility

Initial assessment sample: benign companion native-simulator configuration, portable C core and associated host/test/evidence tooling; exact identity and selection remain subject to A01–A07. Intended use: non-production low-voltage laboratory indicator and independent local control demonstration. No actual vehicle actuation or qualification. Physical companion bench, other profiles, multi-vendor/legacy portfolio, hardware integration and optional AI retain their obligations; no approved N/A or scope exemption is made by this record. The sponsor prototype is a planned separate physical program increment. No spending authorization.

Current accountable maintainer: Drisya Chandrika Surendran; internal scope and continuation approved in [issue #9](https://github.com/zarc-labs/ZARC/issues/9) on 2026-11-30; maintainer account `NewtonRedRing` covers project, system, software and configuration management where independence is not required. Additional roles: System/Program, Platform/Native Integration, RT/Hardware, Verification/Quality, Security/Safety, supplier and stakeholder representative. Named assignments and reviewer independence are OPEN; AI is a drafting and engineering assistant, not a responsible person, independent reviewer or assessor. One maintainer may fulfill several roles when independence is not required, with conflicts recorded. External stakeholders and suppliers not assumed to have agreed.

## Process applicability and gap register

The following is a planning scope, not PAM text, formal ratings or blanket exclusions. CORE means proposed for the initial engineering scope; CONDITIONAL means responsibilities must be decided, with external/deferred evidence retained. Each listed owner is a role, not an appointment. Existing inputs: Z12, logical baseline, source, tests, approved changes. Outputs: identified work products, actual review/acceptance and trace evidence. Review all decisions through issue #9.

| Process | Proposed scope | Owner role | Existing evidence / next evidence |
| --- | --- | --- | --- |
| SYS.1 | CORE | System | Strategy and objectives; record sourced needs and affected-party agreement |
| SYS.2 | CORE | System | Z12; analyze consistency, feasibility and scoped allocation |
| SYS.3 | CORE | System | Logical topology; approve element and resource allocation |
| SYS.4 | CORE | Integration | Simulator fixtures; plan and execute selected system integration |
| SYS.5 | CORE | Verification | Criteria; execute and review scoped system measures |
| SWE.1 | CORE | Software/System | Z12 and catalog; agree software requirements, trace and applicability |
| SWE.2 | CORE | Platform | Logical baseline; close A01–A07 with actual evidence |
| SWE.3 | CORE | Software | Six packages, observed APIs and implementation; approve unit contracts and trace |
| SWE.4 | CORE | Verification | Unit tests; derive measures, capture expected/actual and coverage |
| SWE.5 | CORE | Integration | Native and host fixtures; exact interface and integration measures |
| SWE.6 | CORE | Verification | Acceptance criteria; execute scoped software requirements verification |
| VAL.1 | CORE | System/Stakeholder | Intended use proposal; agreed representative validation and results |
| SUP.1 | CORE | Quality | Policy; establish review plan, actual independent review and escalation |
| SUP.8 | CORE | Configuration | Tags, manifest, Git; status accounting, recovery and release audit |
| SUP.9 | CORE | Maintainer | D01–D15 and RF01–RF14; problem workflow and correction verification |
| SUP.10 | CORE | Maintainer | Baseline policy; impact, authorization, implementation and closure |
| MAN.3 | CORE | Program | WP01–WP06; assign people, estimates, schedule and monitor progress |
| MAN.5 | CORE | Program | Z11 risks; likelihood, impact, treatment, trigger and decision |
| MAN.6 | CORE | Verification | CI metrics; agreed purpose, units, collection and actions |
| SPL.2 | CORE | Release | Snapshot tags; release scope, verification, actual approval and delivery |
| REU.2 | CORE | Platform | Zephyr reuse and catalogs; selection, license and requalification |
| PIM.3 | CORE | Quality | Policy and repair history; review improvements and effectiveness |
| ACQ.4 | CONDITIONAL | Program/Supplier | Selected dependencies and vendor obligations; agreements and monitoring |
| HWE.1–4 | CONDITIONAL | Hardware | Planned bench; electrical requirements/design and physical verification when responsibility selected |
| MLE.1–4 | CONDITIONAL | ML | Advisory design only; model requirements, architecture, development responsibility and verification |
| SUP.11 | CONDITIONAL | ML/Data | No model dataset evidence; data rights, quality and lifecycle when selected |
| ACQ.2, MAN.7, SEC.1–4 | CONDITIONAL | Security | Security design intent; scope, risk, approved controls and defensive verification/validation |

Review other PAM processes for contractual, acquisition, delivery or organizational responsibilities when program scope changes. Record explicit rationale and approval; no omission is automatically N/A.

## Level 2 preparation and management

For every applicable process: establish process objective, plan work, schedule and resources, assign authority and competence, manage dependencies and deviations; identify each work product, quality criteria, version, storage, access and review. Record actual performance against the plan, corrective actions, reviewer decisions and release status. A plan alone is not proof of process performance.

Initial milestone order: P0-1 scope agreement (#9), P0-2 candidate trace (#10) in parallel with P0-3 architecture evidence (#11) and P0-4 problem disposition (#12); then SWE.3–6 verification and physical integration when authorized. Estimate and dates pending actual owner availability and no-cost support. Weekly review proposed; record actual date, changes, blockers and next action in issue/PR records. Escalate independent review, unavailable hardware and unresolved safety/cybersecurity decisions rather than closing them by default.

Measures: candidate trace count (rows with existing reviewed code/test references, denominator 267), accepted requirement count (approved evidence only), open architecture gate/deviation count, exact-revision CI pass/fail and unexecuted tests separately, issue aging (calendar days from creation to disposition). Review these at each milestone; avoid treating aggregate counts as capability ratings. Maintain explicit source and measurement uncertainty.

Approval record: internal scope and continuation authorized 2026-11-30 by the accountable maintainer, as recorded in [issue #9](https://github.com/zarc-labs/ZARC/issues/9), against reviewed revision `047f395f8ae5358838ecaa7b53b02d4745082d4f`. The approved initial benign companion engineering scope and CL2 readiness milestone do not admit an exact product configuration, establish acceptance, waive physical or portfolio obligations, or authorize spending. External agreement, exact technical allocation, named independent reviewer, verification evidence and applicable acceptance decisions remain OPEN. Keep issue #9 open until these residual obligations are dispositioned.

## Continuing engineering authorization — 2026-12-01

The current project owner and maintainer explicitly authorized ongoing engineering work in the project conversation: requirements refinement and proposed successor baselines; architecture and interfaces; WP01–WP06; trace gaps, deviations and findings; A01–A07 engineering; implementation and safe removal of obsolete functionality; automated tests, simulator evidence, documentation and localization; CI-gated integration; validated internal baselines; restoration of repository and evidence protections; and technical research. Record decisions and scope in the relevant issue/PR, parallelize independent changes, and keep historical evidence and legal notices intact. Frozen baselines remain immutable; any successor follows the existing change-control process. This authority does not include spending, external legal commitments, fabricated evidence, product admission by fiat, or waiving applicable independent review. The verified engineering starting point is commit `d9957dad5c6b10d50280472c1ec85489793187ec`. This record supplements the prior approval; it does not close #9 or any admission gate.

## Owner deviation disposition authorization — 2026-12-01

The project owner explicitly stated acceptance of all deviations and instructed implementation of everything. For the existing internal benign engineering scope, the owner authorizes design decisions and corrective implementation for every recorded architecture deviation and review finding, including parallel independent engineering, regression testing and CI-gated integration. The verified main checkpoint at the time of this increment is `7a412bb16778bc9d339500c73a4b231ac63eb56b`. This is permission to implement and review corrections, not a blanket technical closure or waiver of missing evidence. Physical validation remains deferred; independent assurance, external provider evidence, exact configuration admission, applicable acceptance criteria and historical records remain unchanged. No spending or external commitments are authorized. Each disposition must retain its actual evidence and residual obligations; no open deviation or gate is closed solely by this authorization.
