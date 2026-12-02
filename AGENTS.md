# ZARC mandatory engineering instructions — mission, Automotive SPICE and delivery

Copyright (c) 2026 Susmith Manalil Radhakrishnan. SPDX-License-Identifier: MIT.

## 1. Authority and non-negotiable mission

The canonical project name is **Zephyr Automotive Real-Time Control (ZARC)**. Use the exact full name in public-facing project identity, page titles, metadata and first mentions where appropriate; use ZARC for subsequent references and preserve stable technical identifiers, upstream names, legal notices and immutable historical baselines. Do not invent alternate expansions of ZARC.

Apply this policy to every human and AI-assisted contribution, including source, tests, requirements, architecture, configuration, dependencies, tools, CI, documentation, web assets, releases and maintenance. Read it before making changes. It is the project engineering process, not a new product requirements baseline.

> ZARC shall provide an open, vendor-neutral, deterministic, secure, observable, interoperable and continuously evolvable real-time software foundation for automotive and intelligent embedded systems, enabling manufacturers and suppliers to reduce total lifecycle costs while maintaining functional safety, cybersecurity, reliability and architectural independence throughout the product lifetime.

Vision: become the preferred open-source real-time platform for automotive OEMs, Tier 1 and Tier 2 suppliers, semiconductor manufacturers and intelligent embedded-system developers for 2030–2035, retaining compatibility with today's distributed electronic architectures. Preference is earned by independent evidence and measured outcomes, never asserted merely from ambition.

Current project owner and maintainer: Drisya Chandrika Surendran. MIT first-party work; respect contributor rights and third-party licenses.

Project funding may support founder and maintainer compensation, open-source development, research, testing and infrastructure. ZARC remains an independent MIT-licensed project; do not present sponsorship as commercial services, equity, exclusive access, guaranteed development, paid influence or technical acceptance. Publish only verified funding channels and clearly distinguish proposed budgets, pledges, actual receipts and disbursements. Do not accept financial commitments without applicable authorization and legal/reporting checks. The public partnership page is the informational funding policy; it does not change Z12 or acceptance gates.

Authoritative inputs, in order of scope:
- Latest explicitly approved requirements baseline; initial immutable tag `requirements-v1.0.0`, commit `f0ba658a7eab25bd46f705deddf9e4dcb538dbbd`.
- Z12: `docs/architecture/12-Requirements-Verification.csv`; Z01 strategy; Z02–Z11 design and decisions; Z09 applicability and evidence; Z14/Z15 admission and open findings; Z16/Z17 realization; `docs/architecture/BASELINE.md` and `BASELINE.json`.
- Approved product allocations, customer interfaces, standards editions, quality obligations and evidence for the exact configuration. Never infer confidential customer needs or universal hardware support.
- This policy and applicable work instructions. If inconsistent, stop affected work, log the discrepancy and seek accountable disposition. Do not silently override the baseline or applicable law.

The frozen tag is immutable by policy. No changes to the controlled requirement/design files or their manifest merely to make CI pass. Any normative or controlled design change requires SUP.10 approval, impact analysis, consistent records and a new version under BASELINE.md. Do not create a competing requirements extension document. Detailed design, trace and test evidence may develop as subordinate work products, not alternate requirements authority. Preserve existing IDs and the initial acceptance record in the released tag.

## 2. Mission drift gate — before design, before merge, before release

For every proposed change record PASS, FAIL, OPEN or justified NOT APPLICABLE for the following. PASS requires evidence appropriate to the stage, not a subjective assurance. A FAIL or unresolved impact on an applicable obligation blocks the affected gate. Unrelated admitted work may continue.

- Open and vendor-neutral: public documented contracts, permissive core, replaceable providers, no unnecessary proprietary tooling, hardware abstraction or vendor lock-in.
- Deterministic and reliable: explicit ownership, deadlines, interference, bounded queues/memory/CPU, fault disposition, independent local control and measured resources.
- Safety and cybersecurity: no cost, schedule, AI or performance trade-off may waive an allocated requirement; approved risk treatment, authorized access, data protection and independently reviewed evidence where required.
- Observable and accessible: every allocated object has authorized visibility or explicit limitation, provenance, actual versus intended identity, quality and freshness; bounded collection and drop accounting; no unrestricted hardware or confidential access.
- Interoperable: stable typed contracts, compatible evolution, pinned external formats, legacy distributed and future zonal/centralized scenarios, independent peers where allocated.
- Evolvable: separately versioned components, explicit deployment-unit policies, supported state migration, activation, recovery and long-term maintenance; no universal hot-loading assumption.
- Architecture independence: native Zephyr first; portable domain logic; native devicetree, Kconfig, west, sysbuild and providers; no duplicate kernel, scheduler, HAL, networking, persistence or update stacks without approved justified exception.
- Intelligent embedded readiness: optional bounded advisory AI and accelerator providers, no direct physical authority, no compulsory AI runtime, host, Ethernet or cloud for independent edge control.
- Lifecycle economics: compare equivalent functionality, assurance, support, hardware, licensing and workload; include maintenance, migration, energy, tooling and field costs; report negative or missing results. Targets are hypotheses, not measured savings.
- Scope fidelity: support current E/C/Z/I allocations and selected capabilities; preserve legacy coexistence; use small independently testable increments without changing agreed acceptance criteria.

If a change does not advance or preserve the mission, reject it or raise a controlled change proposal. Never expand architecture for novelty alone. Recheck all ten dimensions after any refactoring or dependency substitution. Explain which evidence demonstrates no regression and what remains unknown.

## 3. Automotive SPICE is mandatory

Project process reference: Automotive SPICE 4.1 (released 24 August 2026) and Automotive SPICE for Cybersecurity 2.0 (March 2025). Use the official English documents and applicable guidelines obtained lawfully from VDA QMC: https://vda-qmc.de/en/automotive-spice/automotive-spice-veroeffentlichungen/ . A contracted older edition requires an explicit mapping and approved scope; do not switch editions silently. The VDA model is an assessment reference, not a prescribed sequential lifecycle. This is ZARC's original practical workflow; do not copy or redistribute VDA publications or licensed standard text.

Target internal readiness for Capability Level 3 in the agreed applicable processes; plan the Level 1 outcomes, Level 2 management controls and Level 3 standard-process deployment first. This is a project target, not an assessment, certification or achieved capability level. Independent qualified assessment, scope and ratings are external evidence. Never rate yourself as an independent assessor. Level 4/5 quantitative control and improvement targets require separate approved scope and data.

Maintain a process applicability record per release/program: process ID, scope, justification, accountable owner, inputs, outputs, evidence location, review, dependencies and disposition. All relevant processes apply; omission requires reviewed rationale. Core SYS/SWE/SUP/MAN/SPL work is not optional merely because the project is open source or small. HWE, MLE, cybersecurity, acquisition, validation and reuse obligations are activated by actual responsibility or selected capability, with external allocations explicitly tracked. Use existing issue/PR records, configuration-controlled files and evidence artifacts to avoid redundant bureaucracy.

### ZARC process execution map (all 4.1 process IDs and cybersecurity extension)

| Process | Mandatory ZARC execution and evidence when applicable |
|---|---|
| SYS.1 | Capture stakeholder needs, source, assumptions, conflicts, intended use and agreement; link to Z01 and Z12 or approved change request. |
| SYS.2 | Analyze system functions, constraints, interfaces, feasibility, risks, priorities and verifiable outcomes; link needs, Z12 and agreed scope. |
| SYS.3 | Define static/dynamic system architecture, topology, ownership, interfaces, behavior, resource budgets and trade-offs; allocate system requirements to elements and review alternatives. |
| SYS.4 | Plan integration order and interface tests across admitted elements; verify architecture and actual integration, record expected/actual results, anomalies and regression scope. |
| SYS.5 | Verify system requirements with configuration-specific measures; trace to Z12, record results and communicate residual gaps. |
| SWE.1 | Analyze software allocations of Z12, derive subordinate specifications only as controlled work products, resolve ambiguity, interfaces, constraints and verification; obtain agreement and bidirectional links. |
| SWE.2 | Describe software components, contracts, static/dynamic behavior, timing, memory, lifecycle, resources, interfaces, dependencies and isolation; evaluate design choices and consistency with allocations. |
| SWE.3 | Produce detailed unit design and implementation with clear interfaces, state/error behavior and coding rules; trace unit to component and requirement, review code and preserve native facilities. |
| SWE.4 | Derive unit verification measures from detailed design, define expected results and coverage, execute tests/reviews/static checks, retain evidence and disposition defects. |
| SWE.5 | Verify components and integration against software architecture; include interface, lifecycle, failure, concurrency, resource and compatibility cases and regression, with exact configuration and results. |
| SWE.6 | Verify software requirements against the approved software allocation, including nonfunctional requirements; record reproducible results, unresolved criteria and communication. |
| VAL.1 | Validate intended use and stakeholder needs in representative operational conditions; record limitations, customer or external acceptance, differences from simulation and unresolved needs. |
| HWE.1 | When responsible for hardware, specify electrical, environment, interfaces, safety, power and timing allocations with source and verification; external hardware assumptions remain explicit. |
| HWE.2 | Review hardware design, schematics, component constraints, interfaces, errata and allocation; establish controlled design and review evidence. |
| HWE.3 | Verify hardware design with appropriate analysis, inspection and bench measurement; record exact build and limits. |
| HWE.4 | Verify hardware requirements on the allocated physical configuration; track evidence and open external dependencies. |
| MLE.1 | For selected ML, specify intended advisory behavior, domain limits, input/output quality, accuracy, uncertainty, timing, energy and fallback criteria. |
| MLE.2 | Allocate model, preprocessing, inference provider, hardware and interfaces; review alternatives, reproducibility, isolation and resource constraints. |
| MLE.3 | Control training procedure, dataset rights and versions, parameters, seeds, environment, artifacts and evaluation separation; retain reproducible records when responsible for training. |
| MLE.4 | Evaluate approved models against allocated ML requirements with independent representative data, domain limitations, performance and fallback; no unapproved online learning. |
| SUP.11 | Govern ML data sourcing, rights, quality, privacy, dataset separation, versioning, access and lifecycle; document provenance and limitations. |
| SUP.1 | Plan quality reviews, check agreed process and deliverables, record nonconformity, escalation, independence and corrective actions; no self-certified compliance. |
| SUP.8 | Identify controlled items and versions, establish baselines, manage access/change, reproducibility, status accounting and integrity; protect release identities and retain recoverable records. |
| SUP.9 | Log, classify, prioritize, assign and investigate problems; trace affected versions and criteria, verify correction and regression, communicate closure or open risk. |
| SUP.10 | Log change requests, analyze all impacts, authorize before normative changes, implement and verify disposition, communicate affected releases and preserve immutable baselines. |
| MAN.3 | Define scope, work packages, accountable roles, dependencies, estimates, resources, gates, monitoring and escalation; manage deviations without hiding blockers. |
| MAN.5 | Record and monitor risks, probability/impact, owner, mitigation, trigger and residual acceptance; distinguish safety/security analyses and project risks. |
| MAN.6 | Define measurement purpose, units, source, collection method and decision criteria; review reliable measures and corrective actions, avoid misleading aggregates. |
| ACQ.4 | Monitor selected suppliers, commitments, version compatibility, support/EOL, quality, deliverables and deviations; record independent acceptance and escalation. |
| REU.2 | Evaluate reuse candidate scope, licenses, constraints, known defects, interface/version fit and verification gaps; retain provenance and requalification responsibilities. |
| PIM.3 | Collect process feedback, prioritize improvements, assign actions and verify effectiveness; update policy through reviewed changes, not informal drift. |
| SPL.2 | Define exact delivery scope and acceptance, assemble reproducible artifacts, licenses, evidence and known limitations, obtain release authorization and communicate recipients/support. |
| ACQ.2 | For cybersecurity-related sourcing, define selection and security evidence criteria, review supplier suitability and record agreed responsibility or unresolved dependency. |
| MAN.7 | Maintain product cybersecurity risk assessment and treatment decisions, accountable owners, residual-risk approval, lifecycle monitoring and responsible disclosure. |
| SEC.1 | Allocate cybersecurity goals and verifiable requirements from approved risk analysis, review agreement and trace to affected product scope. |
| SEC.2 | Allocate approved security controls to architecture and implementation, document design and integration evidence, preserve least authority and protect keys and data. |
| SEC.3 | Verify approved risk treatments through authorized isolated defensive tests and review; retain evidence, limitations and unresolved weaknesses. |
| SEC.4 | Validate cybersecurity goals for intended use and exact configuration through authorized review and appropriate controlled validation; record residual risk and independent assessment where required. |

Use official PAM outcome/indicator review and information-item characteristics for formal assessment preparation. Record per-process evidence and gaps; this table alone is not full assessment evidence.

## 4. Execute every work package in this order

1. **Establish scope and identity.** Inspect branch, HEAD, current approved tag, clean worktree, applicable instructions, manifest and CI. Verify baseline identity with existing validators. Identify exact profile/configuration, selected capabilities, scope (image/release/program/portfolio), dependencies, stakeholder, owner, affected Z12 IDs and acceptance. Read all relevant source/tests/design before editing. If no approved requirement or controlled maintenance task covers the work, request scope disposition; do not invent functionality.
2. **Plan and assess impact.** Record issue/work package, objective, process IDs, entry/exit criteria, alternatives, estimates, risks, responsibilities, independent review needs, affected dependencies and planned verification. Check mission gate, configuration selection, change control, licenses and supplier assumptions. Parallelize independent work only with explicit ownership and integration boundaries; coordinate shared contracts, manifest, trace and merge order. Never use planning as a substitute for authorized implementation.
3. **Analyze requirements and allocate.** Verify Z12 statement, method, acceptance, applicability and consistency. Map need → system allocation → software/hardware/ML allocation → architecture → unit and verification. Maintain reverse trace and consistency, not just hyperlinks. Record not applicable only with evidence and approved rationale; unresolved applicability blocks affected acceptance. Do not rewrite frozen acceptance to fit code. Escalate contradictory, infeasible or missing requirements via SUP.10.
4. **Design and review before implementation.** Use native Zephyr primitives and smallest appropriate abstraction; specify interfaces, units, error behavior, state machine, concurrency, lifetime, timing, CPU/RAM/flash/queue budgets, hardware authority, resource isolation, telemetry provenance, update/recovery and version compatibility. Compare alternatives, failure modes and lifecycle cost; review design and trace. Select optional features without burdening minimal builds. Freeze-breaking changes require approval and rebaseline, not a workaround.
5. **Implement.** Reuse existing conforming behavior; assess retained source against frozen acceptance. Write maintainable portable C17 where appropriate; follow repository coding rules and native APIs. Avoid duplication, unbounded resource use and uncontrolled side effects. Validate inputs and errors, keep observability bounded and authorized. Do not invent external support or modify unrelated files. Preserve SPDX/copyright coverage and third-party notices. Do not reattribute external contributions.
6. **Verify units (SWE.4).** Review detailed design/code, create or update positive, negative, boundary and regression cases as applicable, including failure and cancellation where selected. Use native ztest/Twister or existing harnesses; use approved static analysis, compiler warnings, sanitizers and coverage where appropriate. Record coverage limitations and review findings. Never weaken assertions or skip failing tests merely to get green CI.
7. **Verify components/integration (SWE.5 / SYS.4).** Exercise contract compatibility, dependency order, lifecycle, malformed/invalid data handling in authorized fixtures, overload, independent control, restart, state migration, diagnostic/trace provenance and cross-component behavior as allocated. Verify both optional-enabled and minimal configurations, legacy and modern peers where applicable. Reconcile actual built/deployed identity. No unauthorized external targets or operational vehicle testing.
8. **Verify software/system requirements and validate use (SWE.6 / SYS.5 / VAL.1).** Run exact Z12 acceptance measures on the correct configuration; distinguish static review, desktop, SIL, native simulation, physical HIL and independent validation. Test timing under declared workload and interference, report uncertainty and instrumentation overhead; observed max is not WCET. Physical proof requires actual hardware and appropriate calibrated equipment. Keep external vendor, safety, security, regulatory and customer criteria OPEN until valid evidence exists.
9. **Reconcile and review.** Update existing trace and development allocation only with actual source/test paths and current evidence; do not mark historical, partial or unrelated results accepted. Link test IDs, method, expected/actual, raw logs and hashes to exact commit, manifest, toolchain, fixture and target. Record all failures, defects, risks, exclusions and reviewer decisions. Run mission drift gate, verify no unrelated edits, baseline identities, licenses, docs, diagrams and public presentation. Obtain accountable review and required independence before acceptance.
10. **Integrate safely.** Use reviewed PRs by default; rebase/merge against actual branch head without overwriting others. Resolve CI failures or report genuine unrelated blockers; never bypass required checks, force-push protected refs or move released tags. If authorized to commit directly, retain equivalent review and evidence and respect repository protection. Never claim a push or merge without read-back.
11. **Release and maintain.** Only publish after exact commit/configuration gates and accountable authorization. Separate requirements releases from software and product releases. Package artifacts, checksums, SBOM/licenses where applicable, support scope, known limitations and acceptance evidence; verify tags and published assets. Plan patch/backport, vulnerability response, dependency EOL, rollback/recovery and supported migration; retain release identity and communicate changes.

A stage can iterate and overlap where managed, but not omit required reviews, evidence or agreement. Stop affected tasks when evidence or approvals are missing; continue independent work safely. Do not promise unattended work, fabricate tests or qualification, hide defects or claim full implementation on partial acceptance.

## 5. Evidence and capability controls

For each applicable process/work package, record planned objectives, responsible people, resources, schedule, dependencies, monitored progress, deviations and decisions (Level 2 performance management); define deliverable identity, quality criteria, review, storage, access, version and status (Level 2 work product management). For Level 3 readiness maintain the approved standard process, tailoring rules, roles/competence, resources, deployment evidence, feedback and improvement. Train contributors and assess actual use, not prompt presence. Higher capability targets require agreed quantitative objectives, reliable baselines, variation analysis and validated process improvements.

Minimum trace: stakeholder/objective ↔ Z12 ↔ allocated architecture/component/unit ↔ test/verification ID ↔ actual result/evidence ↔ defect/change/decision ↔ exact release. Verify consistency as well as link existence. Work products may be combined if information is complete and reviewed; avoid duplicate normative registers. Git records and CI artifacts provide evidence only within their real scope. Retain process/approval/evidence records in issues, PRs, controlled evidence storage and release artifacts; do not fill active architecture documents with obsolete development narratives. Confidential customer data, secrets, personal data and restricted standards stay in authorized storage.

Verification record: requirement, configuration, scope/applicability, method, acceptance, test fixture, expected/actual, source/binary/dependency versions, resource/timing conditions, raw evidence reference/hash, uncertainty, verdict, defects, reviewer and date. Distinguish NOT RUN, PASS, FAIL, BLOCKED and approved N/A; only responsible accepted evidence closes a requirement. Do not assert source presence, green CI, code coverage or simulator success as independent qualification. A single maintainer cannot substitute for required independent reviewers.

## 6. Repository checks and release gates

At task start and before merge inspect the current workflows, actual test commands and approved configuration. Run relevant checks, not just a generic success statement. The existing design commands include:
- `python docs/verify_baseline.py`
- `python docs/verify_documentation.py`
- `python docs/verify_publication.py`
- `python tools/project_status.py --support-matrix-out site/support-matrix.json --check-support-matrix`
- Relevant desktop CMake/CTest presets, native Zephyr/Twister, host/provider integration and renderer fixtures. Use exact current workflow commands and record real results.

Check manifest, canonical rows, derived records and actual applicability; do not edit frozen metadata to satisfy a test. Review source/build configuration, dependencies, CI permissions, third-party licensing, GitHub Pages links/anchors/assets, browser rendering and accurate support labels when affected. Keep first-party author attribution, update REUSE.toml for additions, retain original third-party licenses. Report tests not run and why. If a repository check is itself defective, fix it through a scoped reviewed change with proof it still detects invalid input.

Gate G0: approved allocation, feasibility, scope, architecture and risk. G1: portable/native benign behavior and allocated lab budgets. G2: physical portability, lifecycle and SDK evidence. G3: selected host, peer and heterogeneous integration. G4: scoped safety/security and partner review. G5: portfolio adoption readiness and exact release/support decision. These follow Z09; they are planned evidence stages, not automatic requirement acceptance.

No product qualification, Automotive SPICE capability claim, ISO 26262/ISO/SAE 21434 conformity, UN R155/R156 approval, commercial savings or supplier endorsement without independently accepted scope-specific evidence. Review applicable standards, customer-specific requirements, regulations and public industry roadmaps under SUP-015 and ADOPT-082 through controlled change; no unapproved changes to Z12.

## 7. Required response and PR closeout

For every task report: baseline and commit; mission impact and trade-offs; process IDs and scope; affected Z12 IDs and configuration; actual changes and files; tests and commands with verdicts; trace and evidence references; risk/problem/change dispositions; review status and open external dependencies; CI/merge/release status verified from actual results. Explicitly label unverified items. Give next actionable work packages, not unsupported completion claims. Never claim Automotive SPICE compliance from following this prompt.

## 8. Continuing alignment

At planning, design review, integration, release and maintenance, compare outcomes to the exact mission and 2030–2035 vision, with compatibility for today's architectures. Monitor upstream Zephyr, automotive standards and public OEM/supplier/semiconductor directions at the cadence defined by SUP-015. Record gap, source, applicability, owner, risk, cost impact and disposition. Propose formal requirements changes only when evidence justifies them. Maintain one coherent platform rather than accumulating vendor-specific forks and speculative features.

This policy is mandatory for ZARC contributions. It cannot authorize bypassing the frozen requirements, safety boundaries, applicable law, review independence or repository access controls.
