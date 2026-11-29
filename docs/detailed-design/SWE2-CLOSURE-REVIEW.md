# SWE.2 architecture closure review — scoped native evidence increment

Copyright (c) 2026 Susmith Manalil Radhakrishnan. SPDX-License-Identifier: MIT.

Scope: internal architecture engineering; original frozen requirements and logical architecture unchanged. Baseline requirements-v1.0.0 / architecture-v1.0.0. Exact reviewed native main build b80f37d85b74cbae691521907828b3bb35d6b80a, run [46232649785](https://github.com/susmithmrm/ZARC/actions/runs/46232649785), succeeded. No production implementation change or admission.

Process reference: [VDA Automotive SPICE 4.1](https://vda-qmc.de/en/automotive-spice/automotive-spice-veroeffentlichungen/), released 24 August 2026, SWE.2 section 4.4.2, pp. 46–47. This original project review maps to the five base practices; no reproduction of the PAM or licensed guidelines. The public PAM permits architectural analysis using prototypes, simulations and qualitative analysis; exact ZARC acceptance criteria and admission gates remain binding. Neither physical qualification of the entire platform nor SWE.6 execution is itself a universal SWE.2 base practice. Exact project scope and credible architecture feasibility and agreement are required.

| Practice | Evidence / unresolved |
|---|---|
| BP1 | Frozen 28 responsibility areas, 18 interfaces and 4 profile directions. Actual native relationships, selected external interfaces and resolved component placement still need admission. |
| BP2 | Frozen dynamic/lifecycle and authority models, companion handoff experiment. Current owner self-suspension, native context inventory and concrete allocated bounds unresolved. |
| BP3 | Native build review, component replacement fixture, comparative design rationale and timing assumptions. Add independently reviewed estimates, workload, resources and supported analysis; unresolved native/physical assumptions explicitly allocated. |
| BP4 | 267 unique primary allocations and verification references verified; keep semantic consistency and software versus external/process responsibility review separate from structural links. |
| BP5 | Logical snapshot publication and main integration recorded. No affected-party approval for exact configuration or independent reviewer evidence. |

## Evidence experiment

SWE2 native evidence reconciliation workflow reads only the archive of the exact successful native main run (no artifact code execution). Verify source bytes for the reviewed runtime/build/config paths, match companion inventory and general build provenance, hash raw archived Kconfig/DTS/map files, and reconcile profile/feature declarations using existing WP01 graph and native manifest validator when raw configuration is present. Missing files, conflicting profiles and unsupported assumptions remain explicit. The reported ELF sections and symbols are observations from the original CI collector; if ELF is missing the binary hash cannot be independently recomputed. Host ELF sections do not establish MCU resource budget. No changes to the released evidence manifest.

## Gate closure responsibilities

| Gate | Required evidence / decision owner role | State |
|---|---|---|
| A01 | Maintainer + affected platform, embedded, verification and selected supplier/system roles: approve exact configuration scope and record agreement or objection. Names and acceptance pending. | OPEN |
| A02 | Platform/embedded: reconcile native features, components, ports, ownership and graph; preserve optional-feature separation. Build archive reconciliation is one input only. | BLOCKED |
| A03 | Platform/system: approve source-backed selected facts, scope assignments and exclusion rationale; no per-ID toggle; preserve portfolio obligations. | BLOCKED |
| A04 | RT/platform: resolve self-suspension with nonblocking native handoff in admitted design, measure and allocate full runnable/IRQ/callback/interference envelope; analyze with valid assumptions. | BLOCKED |
| A05 | RT/platform/verification: allocate actual memory, stack, queue, CPU, startup and energy by workload; derive test budgets and measurement uncertainty. | BLOCKED |
| A06 | System/embedded/assurance: approve exact lifecycle, authority, local independence, typed interfaces and fallback; hardware protection and trust separate. | OPEN |
| A07 | Verification/quality: review scoped C-V01–12 procedures, coverage, measurement method, evidence provenance and independence; preserve external cases. | OPEN |

Acceptance status unchanged: all 267 Z12 verdicts OPEN. Evidence review is not a new requirements register. Mission gate: native-first reuse, no runtime dependency, no hardware/AI/host expansion, no new authority; actual determinism, safety/security, visibility, interoperability, lifecycle cost and qualification claims remain OPEN. SUP.8 configuration, SUP.9 gap resolution, SUP.10 no baseline change, MAN.3/5 scope and risk, SWE.2 BP3/BP4 evidence. Public PAM reviewed; licensed guideline and independent assessment not performed.

**Exit:** no SWE.2 completion declaration until all applicable scope-specific review and analysis obligations are addressed; no project capability rating from self-review. A signed affected-party decision and independently required evidence must be provided by actual responsible people, not manufactured by CI.

## Verified archive deficiency and corrective maintenance

At review commit `dd89eed3cd58c97c08d1d3731fbc3201683c54c0`, [review run 46233333738](https://github.com/susmithmrm/ZARC/actions/runs/46233333738) passed four validator regressions and the raw archive analysis. All 11 reviewed source files matched. 16 archived config/DTS/map entries matched their recorded hashes; 8 were not archived. Every reference profile's raw Kconfig was absent. No actual raw profile feature reconciliation could be accepted. This is a SUP.9 evidence completeness problem, not a native build failure or new requirements issue.

Corrective change (SUP.8/SUP.9/SUP.10 scope review): the live `.github/workflows/zephyr.yml` now includes explicitly listed hidden generated `.config` files and exact simulator ELF files in its artifact, and invokes the evidence reconciliation against the current checkout before archiving. The explicit artifact paths contain generated build evidence, not arbitrary hidden checkout files; read-only CI permissions unchanged. Reuse the existing native build and validator; no duplicate build system or product code change. This changes one **initial evidence snapshot** file identity in the live branch, not any of the 11 frozen logical design files or 54 requirements-controlled files. The original workflow, manifest and exact prior evidence remain immutable at architecture-v1.0.0; no tag is moved. Review change impact limited to CI artifact completeness, provenance and regression. Approval of the corrective maintenance remains subject to PR review. No configuration/requirement acceptance verdict is changed. Fresh run required; do not claim completion before read-back.

## A03 conservative scope review and scenario analysis

A supplemental candidate-only review reuses the frozen selection rules and existing resolver. It lists all predicate inputs with evidence, affected expressions and open decisions; all 267 requirements retain the original accountable owner role and OPEN applicability, and all ten portfolio obligations are retained. Two previously proposed facts are conservatively deferred: absent MCUboot manager alone does not establish the absence of an allocated verified-boot trust chain; a lab-local codec exercise does not establish an external serialization interface allocation. The original frozen record is unmodified. Synthetic scenario tests exercise standalone, legacy distributed, companion, zonal (profile and topology), integrated and AI-disabled/local/external cases, plus missing broker, AI-safety, TSN and service dependencies. These verify the rule behavior, not approved scope or physical support. No alternate predicate dictionary or requirement register; A03 remains BLOCKED until accountable exact-configuration agreement.

## A06/A07 verification evidence cross-check

Reviewed actual main build b80f37d, [Ubuntu Debug desktop job 141251672533](https://github.com/susmithmrm/ZARC/actions/runs/46232649729/job/141251672533): 43 of 43 CTest cases passed. [Native job 141251672457](https://github.com/susmithmrm/ZARC/actions/runs/46232649785/job/141251672457) explicitly reports seven executed configurations passed, one built only, 19 executed cases passed and ten selected cases not run. Do not infer that a built-only scenario executed. The native review tool now cross-checks the archived Twister JSON against its recorded hash and preserves the suite and case verdicts without promoting them to Z12 acceptance.

The following review relates the frozen C-V01–12 plan to the actual scope of existing evidence. It is a working coverage and residual-gap review, not a replacement verification plan, a completed acceptance procedure or a second normative register.

| Case | Relevant reviewed test / evidence | Remaining criterion and review |
|---|---|---|
| C-V01 | Desktop autonomy_contract: local intent while link absent, later remote request, cancellation; native smoke source disconnects after requests. | Actual companion independent function after link/host outage, reconnect and allocated timing; external host and physical fixture not selected here. |
| C-V02 | composition_contract: missing dependency, cycles, failed start, reverse release, independent service readiness. | Exact companion local provider init/timeout and recovery bounds; current aggregate readiness still gates startup. |
| C-V03 | runtime_contract and autonomy_contract: synthetic release/complete, skipped/missed accounting. Reported actual stack settings. | Real independent release/completion timestamps, event-triggered worker, callbacks, kernel and interference; no RTA with invalid no-self-suspension assumption. |
| C-V04 | autonomy_contract: reserved traffic queue and effect release/cancellation. Isolated native handoff source has one-slot fullness, token exhaustion, stale and wrong-kind completion checks. | Confirm individual native suite verdict; full application buffer lifetime, per-queue payload and high-water, synchronized cancellation and core/bulk separation. |
| C-V05 | observation_contract: unknown/stale feedback, barrier, event gaps and epoch change; runtime_contract: observed value and health. | Actual provider feedback/acceptance distinction and loss recovery in selected interface, bounded authorized observation. |
| C-V06 | composition_contract: quiesce refusal, suspend/resume and stop; runtime_contract: stop with outstanding effect refusal. | Exact approved per-transition deadline, fallback, release order and restart policy; actual feedback freshness and reset/retained-state review. |
| C-V07 | observation_contract: gap detection and stale validity. | Observer failure isolation in retained main (currently exits on pump failure), trace-on/off measurement, collection overhead and local progress under overload. |
| C-V08 | Existing target_manifest_contract, WP01 projection and A03 scenario tests; verified native provenance. | Actual resolved feature graph, disabled-code/data inspection, physical wiring/owner reconciliation and approved facts. |
| C-V09 | Related desktop config_migration_contract, diag_store_contract and update_journal_contract pass. | Semantic review of these tests against exact five identity stages and actual deployment unit; power-loss, storage and approved recovery remain open. |
| C-V10 | No accepted role/object policy evidence; fixed lab identity is explicitly a simulation fixture. | Approved scope and authority matrix, bounded eligibility and observation policies; independent review. |
| C-V11 | Related desktop coordination_contract pass; companion smoke source includes virtual readiness reporting. | Selected guest/host agreement, distinct physical readiness, approved guest set, bounded coordination and fallback. |
| C-V12 | No accepted physical G1-C-LAB evidence. | Allocate physical bench, workload and timing source, 24h test, physical memory/queue and UART evidence per frozen Z12. |

All 12 verification cases remain OPEN for exact scope, procedure and accountable review. A06 requires decisions on lifecycle transitions and local/remote independence before admitting the affected configuration. A07 requires a real reviewer to approve the applicable cases, procedures and evidence strategy; completed test execution is not a substitute for agreement. Related desktop test labels alone are not semantic acceptance. The architecture-level analysis can proceed separately from later requirement verification; physical test obligations remain allocated to their correct later stages and cannot be silently waived.

## A02/A05 verified ELF link and static storage inventory

Corrected native CI run 46233479319 executed checkout `7451942ecb1acea77321b9c547957e5da2a97547` (PR head e24f43c). The supplementary review reuses its raw build hashes and Kconfig checks, verifies all archived portable/runtime/config source identities against the review checkout, verifies each profile ELF byte-for-byte against the original provenance, and inspects sized symbols and sections without executing archived binaries. It compares representative IPC symbols between profiles and separates Zephyr queue-object and backing-store symbols, deriving per-slot size only from unique, divisible backing storage and source-reviewed depth. Native context candidates and static storage are not a complete runtime or physical memory inventory. No full disabled-code proof, timing, energy, high-water or admission claim. Run and verdicts must be verified before use.
