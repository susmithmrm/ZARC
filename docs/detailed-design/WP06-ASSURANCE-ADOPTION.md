# WP06 — assurance, SDK, measurement and adoption detailed design

Copyright (c) 2026 Susmith Manalil Radhakrishnan. SPDX-License-Identifier: MIT.

**Work package:** WP06 / candidate SWE.2 supporting engineering design with proposed SWE.3 evidence-unit semantics\
**Status:** `PROPOSED_DESIGN`; not an admitted product work package, software release, assessment or acceptance record\
**Scope:** C20–C28 and interfaces I04, I11, I12, I16, I17 and I18, including the engineering aspects of native hardware facts, engineering export and component/supplier packages\
**Requirements authority:** [Z12](../architecture/12-Requirements-Verification.csv), baseline `requirements-v1.0.0` at `f0ba658a7eab25bd46f705deddf9e4dcb538dbbd`\
**Logical architecture reference:** `architecture-v1.0.0` at `0a43c27152f935461a81a45b8d492e35f2b7057c`; [logical baseline decision](../realization/LOGICAL-BASELINE.md) and [manifest](../realization/LOGICAL-BASELINE.json)\
**Source inspection:** checkout `0fde5ffbd35000ed9e1688b465a5f30c4bfbbbfd`, branch `fix/windows-checkout-eol-verification`; later than the two immutable tags and not itself a released configuration\
**Report artifact:** [WP06-ASSURANCE-ADOPTION.md](WP06-ASSURANCE-ADOPTION.md)

## 0. Label semantics and non-negotiable boundaries

| Label | Meaning in this document |
|---|---|
| `APPROVED_ALLOCATION` | Only the internally frozen Z12 obligation, primary responsibility or logical allocation is authoritative. It does not approve an implementation, target, interface ABI, supplier, product or external claim. |
| `OBSERVED_IMPLEMENTATION` | A source, fixture, test or workflow behavior directly inspected at the source-inspection commit. Observation is not complete implementation coverage or requirement acceptance. |
| `PROPOSED_DESIGN` | A subordinate WP06 design direction requiring scope, schema, owner and review approval before implementation. Proposed IDs, records and unit boundaries are not new requirements. |
| `OPEN_EXTERNAL` | Evidence, agreement, access, hardware, licensed-standard review or independent judgment must come from an accountable external/program owner. Missing evidence remains open and blocks only the affected admission unless it is a portfolio obligation. |

This document itself does not modify Z12, its acceptance conditions, the derived trace, the component/interface catalogs, the logical baseline, source code or tests. The integrated package separately registers structural validation in CMake and the design workflow. This document creates no second requirements register and no runtime service catalogue.

`APPROVED_ALLOCATION` state preservation is exact: all **267** canonical Z12 records remain `BASELINED` with evidence `NOT RUN`; all **267** records in [REQUIREMENT-TRACE.csv](../REQUIREMENT-TRACE.csv) remain `OPEN`. The [logical baseline](../realization/LOGICAL-BASELINE.json) states `configuration_admission: NOT_ADMITTED`. A01/A02/A03/A04/A05/A06/A07 remain respectively **OPEN / BLOCKED / BLOCKED / BLOCKED / BLOCKED / OPEN / OPEN**.

No statement here claims Automotive SPICE capability or assessment, ISO conformity, regulatory approval, supplier endorsement, physical portability, WCET, qualification, commercial savings, completed independent review or current product admission. Structural validation is distinguished from semantic proof throughout. Historical CI/SWE.2 evidence is reusable provenance within its recorded scope, not current admission.

## 1. Authority, scope and source identity

[AGENTS.md](../../AGENTS.md) is the mandatory engineering policy. Authority proceeds from the approved requirements baseline and Z12, through frozen Z02–Z10/Z14/Z15 and Z16/Z17 realization, to approved exact-product allocations and this subordinate design. A conflict is logged and the affected work stops; it is not resolved by silently editing a frozen record. [BASELINE.md](../architecture/BASELINE.md) governs SUP.10 and immutable published versions.

The 72 primary requirements allocated to C20–C28 are traced in section 16. Cross-component requirements remain owned by their original C-area even when WP06 consumes or verifies them. Interface IDs and P/R port IDs identify design relationships, not additional acceptance criteria. The interface catalog is `design-v1`; no concrete ABI or schema is approved by this document.

| Identity source | Verified identity and use |
|---|---|
| Requirements baseline | `requirements-v1.0.0`, commit `f0ba658a7eab25bd46f705deddf9e4dcb538dbbd`; internal-development freeze only. Z12 Git blob identity in the [historical baseline manifest](https://github.com/zarc-labs/ZARC/blob/f0ba658a7eab25bd46f705deddf9e4dcb538dbbd/docs/architecture/BASELINE.json) is `974e7bf3a17cf380afe9da894465a60b12309b0d`. |
| Logical baseline | `architecture-v1.0.0`, commit `0a43c27152f935461a81a45b8d492e35f2b7057c`; internal logical-design prerelease, `NOT_ADMITTED` for exact configuration. |
| Logical manifest | [LOGICAL-BASELINE.json](../realization/LOGICAL-BASELINE.json) pins 28 components, 18 interface families, 101 applicability expressions, four profiles, the exact open gates and controlled file identities. Its reviewed experiment commit is `dbb9a6a574612542eff6c14c4bac3f91cb4d4b36`. |
| WP06 source inspection | `0fde5ffbd35000ed9e1688b465a5f30c4bfbbbfd`; source behavior described as observed refers to this checkout, not to the older architecture tag. |
| Derived state | [IMPLEMENTATION-STATUS.md](../IMPLEMENTATION-STATUS.md) records 267 `NOT RUN` acceptance verdicts and 267 `OPEN` trace records; candidate paths are not accepted implementation evidence. |

The [component catalog](../realization/component-catalog.json) allocates every scoped requirement to `PROPOSED_FOR_REVIEW` with `OPEN_REVIEW_AND_EVIDENCE` and `NOT RUN` verification. The [interface catalog](../realization/interface-catalog.json) supplies authority, data, placement, failure and verification direction. The [reference design](../realization/reference-design.json) supplies proposed P01–P09 and R01–R09 instances and the five identity stages; every port remains open and the reference status is `DESIGN_PROPOSAL_NOT_ADMISSION`.

## 2. Engineering versus runtime placement

C20–C28 are not nine services to link into every ECU. Most are host engineering, laboratory, evidence or accountable external-program responsibilities. The existing [software architecture](../realization/SOFTWARE-ARCHITECTURE.md) already places C21–C25 on the engineering/evidence side and C20/C26/C27/C28 on the physical/external side. Native Zephyr remains the execution foundation; there is no duplicate scheduler, HAL, network, persistence or update stack.

| Placement | WP06 objects | Execution and authority rule |
|---|---|---|
| Embedded admitted image | Selected portable domain behavior, native kernel/drivers, bounded identity/observation and only selected runtime capabilities | Build-time selection and static linking by default. WP06 tools, reviewers, evidence databases and process workflows never execute on the critical target or gate local authority through a host. |
| Engineering workstation / build service | I17 package validation, native manifest and selection, SDK generation, reproducible build, I12 export, I16 evidence checks, change impact and publication projection | Off-target, deterministic, access-controlled tools. They consume public schemas and actual resolved artifacts; they do not become a second native hardware authority or mandatory runtime interpreter. |
| Laboratory | Fixtures, calibration, physical instruments, raw acquisition, HIL orchestration and bench-safety controls | Actual hardware and independent feedback are required for physical claims. Low-voltage current-limited benign fixtures only; no road vehicle, high-voltage or safety-critical actuation. |
| External/program assurance | I18 responsibility allocation, safety/cybersecurity/regulatory records, supplier agreements, independent review and customer acceptance | Controlled off-target records with named accountable organizations and approved access. These obligations are not embedded process services and cannot be closed by a CI string. |
| Portfolio/program management | Target-class evidence, stakeholder evaluations, equivalent-scope economics and lifetime support | Exact release/program/portfolio scope. Image feature flags cannot waive the ten nonwaivable portfolio obligations. |

Engineering tools may write build-time artifacts and read bounded target observations. They must not introduce a synchronous observation-to-control dependency, unbounded log/trace collection, arbitrary device access or an external availability condition for independent local behavior. `PROPOSED_DESIGN`: all WP06 outputs carry schema version, source identity, visibility class and provenance; protected evidence remains in authorized storage.

## 3. Proposed WP06 unit decomposition and entry conditions

`PROPOSED_DESIGN`: the following units are reviewable engineering increments, not authorization to implement product behavior. A unit can produce structural candidate results without admitting a configuration.

| Unit | Responsibility and principal outputs | Entry dependency / accountable role |
|---|---|---|
| WP06-U01 Native resolution | Integrate I17 descriptors, native resolved facts, SYS.018 graph and Z09 selection; emit a deterministic intended/configured selection record and contradiction report | WP01 contracts; Platform/System |
| WP06-U02 SDK and package exchange | Versioned I17 schema, lawful format adapters, offline SDK recipe, replacement and two-variant conformance workflow | U01 contract review; Product/Supplier engineering |
| WP06-U03 Build identity and publication | Five-stage identity chain, dependency/license inventory, per-capability maturity record and generated I12/public status | U01 plus build artifacts; Platform/Verification/Product |
| WP06-U04 Virtual ECU and co-simulation | Model/provider manifest, deterministic scenario record, FMI/equivalent binding contract and physical correlation plan | Approved application ports; Verification/Model owner |
| WP06-U05 Evidence and trace gate | I16 schema, raw-evidence store, bidirectional graph checks, reviewer/independence record and adequacy checklist | Z09 and approved evidence scope; Verification/Quality |
| WP06-U06 Measurement orchestration | Versioned logical stimuli, target fixture/calibration records, runnable/resource/timing/energy acquisition and uncertainty/overhead report | U03 identity and approved budgets; Verification/RT/Lab |
| WP06-U07 Physical portfolio verification | Controlled low-voltage HIL plans, exact board records, two-vendor/target-class/topology evidence and fixture reproduction | `OPEN_EXTERNAL` bench access and safety approval; Platform/Lab/Program |
| WP06-U08 Assurance allocation | I18 allocation records, safety/security/regulatory applicability, tool-confidence plan and external review package | Product/item definition and agreements; Assurance/System approval holder |
| WP06-U09 Supplier and lifetime governance | Admission states, support/EOL/patch/deprecation policy, roadmap review, incident and succession records | Contracts and maintenance ownership; Product/Supplier governance |
| WP06-U10 Economics and adoption | Equivalent-scope baseline, pilot protocol, measured outcomes, sensitivity and missing/negative evidence register | U02/U03/U07 evidence and lawful baseline; Program/Product |

Entry for internal design work is the approved WP06 scope, named owners and reviewer plan. Entry for an affected admitted implementation additionally requires the relevant A01–A07 exits. Physical cases require actual approved equipment and protection; independent cases require a reviewer independent of the work reviewed. No unit inherits approval merely because an earlier fixture test passed.

The ten portfolio obligations remain separately tracked: `ZARC-PL-006`, `ZARC-SUP-015`, `ZARC-SUP-016`, `ZARC-SUP-018`, `ZARC-ADOPT-001`, `ZARC-ADOPT-022`, `ZARC-ADOPT-039`, `ZARC-ADOPT-042`, `ZARC-ADOPT-044` and `ZARC-ADOPT-082`. They are not per-image dependencies and cannot be disabled by Kconfig or an applicability flag.

## 4. Package and SDK architecture

### 4.1 Observed primitives and their limits

`OBSERVED_IMPLEMENTATION`: [wp01_components.py](../../tools/wp01_components.py) implements a restricted schema-1 descriptor containing component/release/interface versions, maintainer/license/build/conformance references, typed ports, runnables, resources, lifecycle, dependencies, criticality, failure and state schema. It rejects duplicate IDs, dependency cycles, aggregate declared-budget excess, duplicate producers, incompatible exact port versions and unbound required inputs. Its output is `METADATA_COMPATIBLE_CANDIDATE_NOT_ADMITTED`.

The fixture accepts only benign components, `unavailable` failure, copied lifetimes, a small type set and exact-only versions. Its compiled host fixture reuses an unchanged consumer object with same-author source/replacement packages. This is useful metadata and host-build regression evidence, not independent supplier authorship, native Zephyr integration, approved wire ABI, resource measurement or SUP-018 acceptance. Nonempty provenance/conformance strings are not authenticated evidence.

`OBSERVED_IMPLEMENTATION`: [supplier_admission.py](../../tools/supplier_admission.py) validates explicitly declared supported/deprecated/compatible upgrade sets. It does not infer compatibility from a version string and accepts only `CANDIDATE`; it cannot authorize supported or qualified status. [WP01-COMPOSITION.md](WP01-COMPOSITION.md) records the same exact-only conservative replacement boundary.

### 4.2 Proposed I17 envelope and compatibility policy

`PROPOSED_DESIGN`: retain the useful descriptor fields and add an authenticated, versioned package envelope. The schema below is a design allocation, not an implemented alternate manifest. Canonical serialization, duplicate-key rejection and SHA-256 identity are mandatory; unknown fields are rejected or preserved in an explicit extension namespace with reviewed semantics.

| Schema group | Required content and validation |
|---|---|
| Envelope identity | `schema_id`, schema version, canonical package SHA-256, component ID, immutable release, release timestamp, publisher identity and authorized signature/reference where used. A digest identifies bytes; it does not authenticate the publisher by itself. |
| Artifact inventory | Relative safe paths, media/schema type, byte count, SHA-256, source/binary role and artifact role. No path escape, duplicate artifact identity or unreviewed executable content. |
| Provenance and build | Source revision and clean/dirty disposition, dependency lock, toolchain executable/version, build command/environment, generated-input identities, reproducibility result and documented exceptions. |
| Typed ports | Stable port ID, direction, value schema, unit, range, encoding, interaction, initial validity, ordering/coalescing, delivery/lifetime, producer/consumer epochs, expiry, backpressure, overflow/error mapping and version-evolution rule. Native struct layout is not a wire contract. |
| Runnables/resources | Trigger/timebase, period/minimum interarrival, deadline, priority/affinity, execution/blocking/jitter allocations, stack/RAM/flash/queue/CPU/energy limits, resource owner and miss disposition. Declarations are not measurements. |
| Lifecycle/dependencies | Required/optional dependency closure, startup order, lifecycle preconditions/bounds, criticality, failure/degradation, state schema, deployment-unit class, activation/replacement/recovery and fallback. |
| Native binding | Board/stepping/domain, ISA/ABI, DTS/Kconfig/sysbuild references, driver/provider dependencies and I11 ownership. Do not duplicate DTS/pinctrl as a second wiring authority. |
| Legal/support | License expressions and obligations, SBOM/provenance references, proprietary/customer visibility, maintainer, support window, deprecation/EOL, patch/backport route and customer-specific restrictions. |
| Conformance/evidence | Stable fixture IDs and I16 evidence references for unit, contract, integration, simulation, physical and independent scope. Claims are per exact release/configuration and cannot be promoted across classes. |
| Observation/export | Authorized object descriptors, measurement IDs/units, freshness/quality, I12 schema and visibility; protected or unavailable fields remain explicit. |

Compatibility is an approved semantic decision, not semantic-version inference. Current fixture behavior is exact-only. `PROPOSED_DESIGN`: a package owner may declare explicit compatible upgrade sets or a versioned adapter with conformance evidence; otherwise versions must match exactly. Release, interface, state-schema and security-epoch versions remain distinct. No implicit adapter, dynamic loader or universal hot update is introduced.

### 4.3 Independent replacement procedure

`PROPOSED_DESIGN`: an independent replacement is admitted only for the exact scope that completes all of the following:

1. Acquire the package through a lawful, access-controlled route; verify publisher authorization, artifact hashes, licenses and proprietary/customer isolation.
2. Validate the complete dependency closure, typed ports, native bindings, runnable/resource declarations, deployment/state policy and support/EOL. Unknown dependency, ABI, license or required conformance blocks admission.
3. Resolve the package with the actual native manifest and build it in a clean pinned environment using the published SDK, including offline inputs where licensing permits. Record exceptions and missing dependencies as failures, not silent fallbacks.
4. Run golden unit/port fixtures, positive/negative/boundary and malformed-input cases, lifecycle/failure cases and resource/timing checks. If byte-identical reuse of an unrelated consumer object is claimed, compare that object across compositions; do not infer it from matching source names.
5. Exercise supported upgrade, deprecation, state migration, rollback/fallback and old/new consumer cases where selected. Refuse unsupported transitions without changing the last accepted state.
6. Build two customer variants from common core without unrelated component or generic-core edits; demonstrate absence of cross-customer data and preserve controlled customer acceptance under SUP-017.
7. Have an independent integrator reproduce the selected deployment and conformance using public SDK material, without private core tools. Supplier source is not demanded beyond the agreed license, but build/interface/conformance metadata must be sufficient.
8. Record exact source/configuration/binary/fixture identity, raw evidence, uncertainty, reviewer identity/independence and verdict under I16; update only the applicable PL-010 capability record and generated public matrix.

This procedure does not establish supplier endorsement. A same-author fixture can test tooling, while independent authorship, customer integration and acceptance remain `OPEN_EXTERNAL`.

For SUP-011 and SUP-017, the [offline partner-package audit](../../tools/partner_package_evidence.py) validates a public baseline snapshot and two declared package snapshots against their SHA-256 identities. It requires a shared core revision and matching common file inventories, distinct customer scopes and disjoint private path allocations, declared license references, and a bounded clause inventory linking Z12 or separate product allocations to owners, acceptance references and confidentiality. It records missing clauses, evidence and quality-topic dispositions (IATF customer-specific requirements, APQP, PPAP, VDA 2, FMEA, 8D and field change) without accepting proposed exclusions. [Synthetic regression tests](../../tests/partner_package_evidence_test.py) cover mismatched common files, cross-scope paths, invalid allocations and missing evidence. The audit compares supplied declarations only; actual independent builds, content isolation, license rights, customer acceptance and contractual quality review remain OPEN. Do not supply confidential customer data to public CI.

### 4.4 SDK contents and exchange boundaries

`PROPOSED_DESIGN`: each supported profile SDK contains a pinned source/dependency manifest, native west/CMake/sysbuild workflow, package and service templates, target-admission checklist, interface/conformance fixtures, deterministic graph/manifest generator, evidence exporter, known limitations and support policy. The SDK must work without compulsory proprietary core tooling or ZARC-specific runtime royalties; selected vendor SDK and third-party restrictions are disclosed separately.

I12 is the controlled engineering-export boundary. Exports preserve stable requirement/configuration/test/evidence IDs, schema, units, provenance, scope, visibility and verdict. Selected DBC/LDF/authorized ARXML/diagnostic, ReqIF, FMI, ASAM or other formats require a pinned lawful version, supported-field list, independent consumer and explicit loss/unsupported-field report. Round-trip equality of identifiers/links is structural; semantic equivalence requires fixture comparison and review. Secrets, restricted standards and customer-private data never enter public exports.

The [candidate requirements exchange tool](../../tools/verification_categories.py) adds `export_requirement_links` and `audit_requirement_exchange` for SUP-014 preparation. The local `zarc-requirement-links-v1` JSON profile carries revision, exact input digests, requirement and parent IDs, design and verification references, method, canonical verdict, trace status, and candidate source/test links. It explicitly enumerates omitted baseline/trace fields, reports unsupported returned fields, and rejects changed or missing supported fields, duplicate identifiers and identity mismatches. [Synthetic regression tests](../../tests/verification_categories_test.py) cover JSON round-trip order independence, omissions, unexpected extensions and altered verdicts. The tool does not write the canonical registers, authorize publication, transfer protected data, or implement ReqIF. Independent consumer compatibility, lawful external format selection, semantic round-trip evidence and approval remain OPEN.

## 5. Engineering control of I04, I11, I12, I16, I17 and I18

The following consolidates the six scoped interface families without replacing their catalog definitions.

| Interface | Authority and proposed controlled artifact | Blocking rule |
|---|---|---|
| I04 Native runnable/budget allocation | C01 generates, C03 validates, C04/C13/C25 contribute. Versioned runnable/budget record plus measured inventory for trigger, timebase, period/interarrival, deadline, priority/affinity, execution/blocking/jitter, stack/RAM/flash/queue and miss disposition. P01–P03/P05 and R05 relationships are projections, not new budgets. | Missing/incompatible allocation blocks affected admission. A declaration, RTA result and measurement remain separate verdicts. |
| I11 Native hardware facts/HSI | C04 native integration, C20 bench, C26 assurance. Resolve board/stepping, device/clock/reset/power/memory/IRQ/DMA, DTS/Kconfig, electrical constraints and independent protection from authoritative sources. R06 is the proposed processor-domain compatibility record and remains `OPEN_REVIEW_AND_ALLOCATION`. | Conflict, unsupported port/protection or unknown required fact blocks target admission. Vendor name, ISA or simulator success is not hardware support. |
| I12 Engineering export | C08 authorized catalog, C21 adapter, C23 approved public status. Versioned local/host snapshot with identity, units, provenance, scope, visibility and evidence class. P07 is the proposed catalog export; P08/R03/R07 may carry identity/observation only within their own open contracts. | Unknown/unsupported fields and conversion loss are explicit. Missing authorization, protected data or unreviewed status blocks export/publication. |
| I16 Evidence/measurement record | C24 quality gate, C25 measurement, C23 publication, C20/C22 bench/model. Off-target immutable record joining Z12/verification IDs, five-stage identity, fixture, expected/actual, raw hashes, uncertainty, verdict and reviewer. | Missing, failed, mismatched or unsupported evidence remains open. No simulation-to-physical or vendor-to-independent promotion. |
| I17 Component/supplier package | C21 package owner, C01 resolver, C27 obligations. Build-time envelope and descriptor from section 4, with public portable contracts and separate proprietary implementation. | Unknown dependency, unsupported ABI/license/conformance or missing replacement evidence blocks affected admission. |
| I18 Responsibility/assurance allocation | C26 responsible integrator, C27 supplier governance, C24 review, C28 comparison. Controlled off-target record of need/requirement, exact scope, owner, standards/contract, assumptions, risk, approval and evidence. | Missing agreement, independence, applicability or regulatory evidence blocks the affected claim; it is never executed as an embedded process service. |

I11 has no second authoritative hardware database. DTS/pinctrl owns native binding, Kconfig/CMake/sysbuild owns build selection, reviewed schematic/HSI owns electrical and protection facts, and the engineering graph cites those sources with versions. Contradictions are diagnosed, not resolved by silently preferring a manifest value. Processor-domain records separately address reset/boot/clock/memory/IRQ/DMA ownership, cache coherency, initialization order and mixed-criticality interference.

## 6. Native manifest, resolver, selection and contradiction handling

### 6.1 Observed resolver primitives

`OBSERVED_IMPLEMENTATION`: [target_manifest.py](../../tools/target_manifest.py) validates schema/API 1 and `CANDIDATE` manifests, services, hard-coded profile feature sets, execution/memory descriptors and declared budgets. Its budget result explicitly says `budget_approval: NOT_ASSERTED`, `measurements: NOT_ASSERTED` and `supported_admission: false`; a no-change hardware lifecycle delta still says `hardware_acceptance: NOT_ASSERTED`. `reconcile_kconfig` checks a limited symbol set and does not authenticate a build.

`OBSERVED_IMPLEMENTATION`: [architecture_selection.py](../../tools/architecture_selection.py) evaluates the 101 Z09 expressions with true/false/unknown semantics, computes transitive blockers and requires source-backed candidate facts. It rejects unproven/non-boolean facts, attempts to set `approved_requirement_scope_assignment`, duplicate/missing canonical IDs and divergent expressions. Its report remains `NOT_ADMITTED`, with every acceptance `NOT RUN` and applicability approval `OPEN`.

`OBSERVED_IMPLEMENTATION`: [wp01_graph.py](../../tools/wp01_graph.py) rejects duplicate JSON keys and contradictory fixture dependencies/ownership/Kconfig, and `--check` rejects divergent projections. It is native-simulator-only; supplied Kconfig is explicitly unauthenticated, while configured/built/deployed/observed identity, DTS, typed ports, component descriptors and deployment units remain unresolved. These tools are primitives, not a complete native resolver.

### 6.2 Proposed resolution pipeline

`PROPOSED_DESIGN` WP06-U01 composes, rather than replaces, those primitives:

1. **Intake and identity.** Load Z12 and controlled catalogs by baseline identity; parse each JSON envelope with duplicate-key rejection, schema/version validation, canonical digest and source/provenance checks.
2. **Fact registration.** Register each required fact with key, true/false/unknown value, exact source artifact and field/path, source version/commit, owner, scope and review state. Unknown is not false. Product policy, hardware binding and build selection retain separate authorities.
3. **Dependency and graph resolution.** Close package/native dependencies, detect cycles and duplicate exclusive owners, bind required typed ports, allocate every runnable/resource and derive deployment units and physical ownership. Do not infer runtime reachability from archive membership.
4. **Applicability.** Evaluate the versioned Z09 rules over approved facts; emit applicable, reviewed not-applicable or unresolved-with-owner for every canonical ID. Do not accept independent per-requirement toggles. Keep portfolio obligations in a separate nonwaivable set.
5. **Target admission checks.** Reconcile intended selections with actual resolved Kconfig/DTS/CMake/sysbuild, memory map, native ports, hardware protection and declared budgets. Missing or incompatible mandatory facts block affected target admission.
6. **Projection.** Emit deterministic manifest/header, engineering graph, I12 export and evidence-scope plan from the same resolved record. Generated artifacts cite input digests; no projection can silently update its authority.
7. **Build reconciliation.** Compare configured projections with actual compile database, generated headers, map/ELF and same-run provenance. Record differences as blockers; do not relabel them as observed success.
8. **Deployment/observation reconciliation.** Compare built identity with authorized deployed and independently observed identity when available. Inaccessible facts remain unavailable, never assumed equal.

The resolver is an off-target deterministic tool, not a bounded MCU component. Input size/depth limits, schema evolution, error diagnostics, authorization and independent tool validation require review before operational use.

### 6.3 Contradiction taxonomy and disposition

| Contradiction | Detection and required disposition |
|---|---|
| Syntax/schema/provenance | Duplicate keys, unknown schema, unsafe path, digest/size mismatch or unverifiable source: reject the affected input and preserve diagnostics. |
| Authority conflict | Product manifest versus DTS/Kconfig, wiring versus native binding, public status versus PL-010 evidence: block admission; the accountable source owner resolves through controlled change. There is no silent precedence override. |
| Dependency/ownership | Missing mandatory dependency, cycle, duplicate producer, ambiguous exclusive resource or unbound input: reject composition before build/deployment. |
| Capacity/resource | Aggregate declared RAM/flash/stack/queue/CPU/energy exceeds allocation, or actual context has no allocation: block the affected configuration; arithmetic alone is not measurement. |
| Applicability | Unknown predicate, inconsistent alias, missing implied dependency or unresolved mandatory allocation: retain unresolved and block affected admission. Do not manufacture N/A. |
| Version/compatibility/legal | Unsupported ABI/port/state version, undeclared upgrade, unknown license/dependency or missing conformance: refuse the affected package or require an approved adapter/change. |
| Identity | Intended/configured/built/deployed/observed mismatch, dirty/unreproducible build or wrong target: refuse deployment/publication and investigate under SUP.9/SUP.10. |
| Evidence | Missing/failed raw data, wrong class/configuration, reviewer conflict or inadequate uncertainty: verdict `BLOCKED`/`FAIL` as appropriate; no promotion or inferred PASS. |
| External allocation | Missing supplier agreement, bench approval, licensed-standard review or independent assessment: `OPEN_EXTERNAL`; affected claim remains blocked while independent work may continue. |

Portfolio obligations survive every image-level contradiction or feature selection. No unrelated accepted evidence is invalidated merely because another configuration is blocked.

## 7. Reproducible build, five identity stages and maturity publication

### 7.1 Five-stage identity chain

`PROPOSED_DESIGN`: each admitted configuration has one identity graph with parent links and exact evidence. The stage names are fixed by the reference design; stage completion is scope-specific and never implies the next stage.

| Stage | Required identity and proof | Mismatch behavior / current limitation |
|---|---|---|
| `INTENDED` | Approved product/profile/scope, requirement/applicability decision, component/package releases, target class, workload, budgets, deployment units and source-authority references | Unapproved scope or unknown required fact stays unresolved. `OBSERVED_IMPLEMENTATION`: WP01 reports only `DECLARED_CANDIDATE`. |
| `CONFIGURED` | Resolved native manifest and graph, Kconfig/DTS/CMake/sysbuild inputs and outputs, toolchain pin, dependency lock, generated-input hashes and approved selection record | Contradictory native/product facts fail configuration. Supplied synthetic Kconfig is not authenticated configuration evidence. |
| `BUILT` | Exact source commit and dirty state, dependency revisions/licenses, toolchain executable/environment, build command, compiler flags, compile database, generated header, map/ELF and artifact SHA-256/byte count | Missing artifacts/provenance or reproducibility mismatch blocks release. `OBSERVED_IMPLEMENTATION`: WP01 leaves BUILT unresolved. |
| `DEPLOYED` | Authorized target serial/board/revision/domain, deployment-unit activation record, installed artifact identity, state/interface/security-epoch compatibility, time and recovery policy | Wrong image/target, absent controller or unauthorized activation is refused. Desired version is never substituted for installed identity. |
| `OBSERVED` | Bounded runtime/readback identity, actual active components/models/configuration, source/time/quality/scope, independent instrument correlation where allocated and reconciliation verdict | Stale, unavailable or contradictory observation remains explicit. Simulator self-report is not physical deployment proof. |

Reproducibility means a second clean authorized environment reconstructs the approved inputs and either byte-identical artifacts or explicitly reviewed exceptions. Source commit alone is insufficient: dependencies, generated inputs, toolchain, flags, environment and line-ending treatment matter. Build metadata must allow an independent verifier to reconstruct approved inputs under PL-008/VER-002/VER-003.

`OBSERVED_IMPLEMENTATION`: [build_evidence.py](../../tools/build_evidence.py) hashes tracked files and selected build artifacts and records HEAD, host, Python, source-clean status and provenance. Its newline handling tolerates CR-at-EOL differences while retaining actual byte hashes. It is not a complete dependency SBOM, license review, signature service or proof of reproducibility.

### 7.2 Capability maturity and truthful publication

`PROPOSED_DESIGN`: PL-010 maturity is recorded per exact board/revision/profile/transport/OS/toolchain **and capability**, not collapsed into a single highest label. Keep separately attributable states for candidate, software-implemented, simulated, physically validated and independently qualified, each with evidence reference, limitations and open gaps. An unavailable/failed gate cannot be represented as passed; evidence for one capability cannot promote another configuration.

`OBSERVED_IMPLEMENTATION`: [project_status.py](../../tools/project_status.py) generates only validated `CANDIDATE` simulator records, sets `production_supported: []`, reports missing JUnit results as `NOT RUN`, and refuses a support matrix containing non-candidate records. It does not implement the full future PL-010 maturity model.

`PROPOSED_DESIGN`: C23 publishes I12/public projections only from the authoritative maturity record. ASR-008 and SUP-002 statements reconcile exact scope, dependency limitations and evidence. Unknown, simulated, physical and independent verdicts remain visibly distinct. ADOPT-051 publishes trace, failed tests, missing evidence and supported-configuration status without confidential or unsupported claims. A documentation publication is not a software/product release.

## 8. Virtual ECU and co-simulation fidelity boundary

`OBSERVED_IMPLEMENTATION`: the current desktop loopback, native simulator provider and loopback fixtures exercise portable behavior. They do not establish a complete virtual ECU, FMI integration, physical correlation or production exclusion.

`PROPOSED_DESIGN`: virtual providers implement the same application-facing typed contracts as admitted native providers and mark simulated provenance at the boundary. Generic application/domain source is unchanged between physical-provider and virtual-provider configurations; provider configuration and evidence differ. Production images exclude unapproved virtual providers, proven by map/binary inspection rather than a runtime flag.

| Fidelity dimension | Required model record and limit |
|---|---|
| Application semantics | Same port IDs, schemas, units, range, initial validity, ordering, delivery/lifetime, error mapping and supported versions; golden semantic comparison. |
| Time/scheduling | Explicit simulated clock, time step, release order, scheduler assumptions, seed, event ordering, deadline treatment and replay procedure. Host wall-clock timing is not target timing. |
| Device/provider | Modeled ranges, latency, sampling, quantization, drift, faults, startup/reset and unavailable behavior; each simplification and omitted physical effect stated. |
| Plant/environment | Scenario inputs, initial state, disturbance/fault model, environmental assumptions and controlled boundary conditions. |
| Communication | Modeled peers, loss/delay/reordering/duplication, clock identity/uncertainty and session/epoch behavior; no inferred physical bus fidelity. |
| Measurement | Instrumentation model, sampling/aliasing, timestamp uncertainty, dropped/coalesced events and overhead; no inferred physical RAM, energy or peripheral behavior. |
| Correlation | Preapproved physical differential plan with matched workload, metrics, tolerances, fixtures, repetitions and anomaly disposition. |

PL-023/VER-005/VER-014/ADOPT-047 require deterministic scenario execution, controlled time, recorded seed, event replay and explicit model limitations. A selected FMI/equivalent interface publishes versioned inputs/outputs, time-step semantics and limitations and is exercised by an independent simulator within declared tolerance. Changed seeds/assumptions and injected benign faults are recorded, not hidden. Failed physical correlation is negative evidence; simulator agreement cannot close a physical criterion.

For VER-014, the [offline trace comparator](../../tools/cosimulation_evidence.py) provides a narrow `ZARC_BENIGN_SIM_TRACE_V1` fixture profile. It pins the scenario and two supplied result snapshots by digest, checks declared provider/configuration identity, seed, fixed timestep, unit and model limitations, and compares validity and fixed-unit outputs against an exact integer tolerance. Missing or misaligned samples, invalid state/value combinations and identity drift are rejected; mismatched validity, excessive differences and absence of comparable valid outputs remain findings. [Synthetic regression tests](../../tests/cosimulation_evidence_test.py) cover these cases. No simulation is executed by the tool; this profile is not FMI conformance, independent provider verification or physical validation. Actual simulator selection, lawful interface, execution and independent review remain OPEN.

## 9. Evidence schema, classes, raw identity and review adequacy

### 9.1 Proposed I16 record

`PROPOSED_DESIGN`: one immutable I16 record is created per requirement/configuration/test instance, with links rather than duplicated normative acceptance text.

| Field group | Required content |
|---|---|
| Identity | Evidence ID, schema version, stable Z12 and verification IDs, design/component/interface/port/test IDs, scope and applicability/rationale. |
| Configuration | Intended/configured/built/deployed/observed references, source and dependency identities, manifest/generated-input/artifact SHA-256 and byte counts. |
| Method | Canonical verification method, procedure/script identity, positive/negative/boundary/integration category, expected criterion and approved exclusions. |
| Environment | Evidence class, profile, board/serial/revision/domain, OS/Zephyr/toolchain, fixture/wiring/calibration, instrument/timebase, workload and conditions. |
| Result | Actual observations, units, sample scope, anomalies, deviations, derived metrics and `NOT RUN`/`PASS`/`FAIL`/`BLOCKED`/approved N/A verdict. |
| Measurement quality | Raw-data completeness, clock/measurement uncertainty, sampling limitations, repeatability, trace/instrument overhead and physical/model limitations. |
| Raw artifacts | Safe relative reference, media/schema version, SHA-256, byte count, acquisition identity/time, immutable-store reference and optional authorized signature. |
| Review | Accountable reviewer identity reference, role, required independence, conflict check, adequacy decision, approval reference/date and open findings. |
| Control | Visibility/access class, retention, confidentiality/customer scope, supersession/invalidation links and change/problem references. |

Raw observations and derived summaries are separate artifacts. A summary never replaces raw data; every derived result identifies its algorithm/tool version and input hashes. SHA-256 detects byte changes but does not prove acquisition authenticity, reviewer identity or adequacy. Access, retention and signatures/approvals are controlled under SUP.8 and product policy.

### 9.2 Evidence classes and non-promotion rule

| Class | What it can establish | What it cannot establish |
|---|---|---|
| Desktop | Host unit/contract/tool regression, deterministic fixture behavior and candidate packaging | Native scheduling, target memory/timing, physical I/O, supplier independence or product acceptance |
| Native simulation | Zephyr native-simulator build/configuration and simulated runtime behavior for the exact artifact | Physical MCU portability, actual electrical/peripheral behavior, physical energy, WCET or HIL acceptance |
| Vendor | Supplier-declared BSP/SDK/driver/conformance result for an exact release and scope | Independent reproduction, ZARC integration acceptance, physical support on another board or endorsement |
| Physical HIL | Behavior/measurement on identified hardware, fixture, calibration and conditions | Unrelated targets, production qualification, regulatory approval or independent assessment by itself |
| Independent review/assessment | Scope-specific review of linked evidence, assumptions, process or product by an authorized independent party | Automatic promotion of underlying evidence classes or blanket platform conformity/qualification |

A record may link several classes, but each retains its own provenance and verdict. Missing evidence is not a null result to average away; it remains `NOT RUN` or `BLOCKED` with owner and required exit.

### 9.3 Structural checks versus semantic proof

`OBSERVED_IMPLEMENTATION`: [verify_evidence.py](../../tools/verify_evidence.py) checks canonical/trace consistency, exact configuration/commit, manifest/raw SHA-256 and required strings/fields. Full mode requires one entry per requirement and passing applicable rows; mandatory ALL rows cannot be excluded. It cannot authenticate reviewers, judge adequacy or fully implement Z09 configuration/release/portfolio scope; the current structural tool treats ALL as mandatory. A nonempty reviewer or approval string is therefore not proof of review.

`PROPOSED_DESIGN`: WP06-U05 adds Z09-derived scope, evidence-class rules, identity-stage reconciliation, reviewer identity/conflict checks and an adequacy workflow. Structural gate success only permits semantic review; it cannot issue acceptance.

### 9.4 Reviewer independence and evidence adequacy

`PROPOSED_DESIGN`: the evidence record names an accountable person/organization through a controlled identity reference and declares the independence required by the exact assurance allocation. An author cannot independently review their own work; a supplier claim requires the allocated integrator/independent check; a single maintainer is not an independent assessor. The reviewer records competence/scope, conflicts, evidence examined, findings and disposition.

Adequacy review confirms:

- exact requirement, applicability, scope and full acceptance criterion, including all required test categories;
- correct source/configuration/binary/dependency/fixture identity and complete raw observations;
- appropriate method, calibrated equipment, sample scope, conditions and reproducible procedure;
- uncertainty, sampling/aliasing, instrumentation overhead and margin adequate for the criterion;
- expected/actual comparison, anomaly/deviation handling and negative/boundary cases;
- physical/model/vendor/independent limitations and no cross-class inference;
- trace completeness, reviewer independence, conflict resolution and approval authority.

Missing or conflicted review cannot satisfy the affected gate. This design does not perform independent review.



### 9.5 Provider/peer evidence intake for the remaining twenty gaps

The reference trace at `00be22ae6f7b9cd6883e5b2b6d09b1be61c19907` contains twenty unmapped PROVIDER_PEER_REQUIRED allocations. The [offline intake tool](../../tools/provider_evidence_intake.py) groups them by independent evidence scope, checks complete reference membership and canonical consistency, and retains missing selections, scope/edition, ownership, independent peer/review references and case records. Each submitted observation binds the exact declared provider, version, configuration and allocation snapshot; supplied evidence bytes are checked against declared digests. The [synthetic regression suite](../../tests/provider_evidence_intake_test.py) covers each work group and mismatched, missing and malformed inputs.

| Parallel work group | Z12 IDs (ZARC prefix omitted) | Count |
|---|---|---:|
| NETWORK AND SERVICE | `CON-019`, `CON-020`, `CON-021`, `CON-027`, `CON-029`, `NET-005`, `ADOPT-012`, `ADOPT-015` | 8 |
| ENGINEERING EXCHANGE | `SVC-014`, `ADOPT-017`, `ADOPT-020`, `CON-033` | 4 |
| HOST AND HARDWARE | `HOST-011`, `ASR-012`, `ASR-013` | 3 |
| SECURITY AND MODEL ASSURANCE | `NET-011`, `ASR-005`, `ASR-014`, `ASR-026`, `ADOPT-061` | 5 |

The categories in the tool are review prompts derived from the canonical acceptance criteria, not alternative test specifications or product allocations. The intake API accepts a group, baseline/trace snapshots, JSON allocation and observation snapshots, and a digest-to-bytes evidence dictionary. No selected provider, runtime integration, protocol operations, actual hardware, independent review or acceptance is supplied by the tool. A declared match is not a PASS; the canonical verdict stays NOT RUN. All twenty original candidate source/test gaps are retained until actual relevant implementation and test paths are reviewed. Keep restricted standards, credentials, confidential supplier/customer evidence and operational logs outside public CI. Only authorized nonconfidential snapshots or synthetic data are suitable here. Exact provider selection, scope review, independent execution and accountable disposition remain OPEN.

## 10. Bidirectional trace model

`PROPOSED_DESIGN`: maintain a typed graph, not a list of hyperlinks:

`stakeholder need/objective → Z12 → C → I/P/R → symbol/unit → test → evidence → commit/config → reviewer`

| Link | Forward meaning | Reverse query / integrity rule |
|---|---|---|
| Need/objective → Z12 | Why the stable requirement exists and its intended outcome | Every applicable ID has a documented need/rationale; no orphan requirement or invented objective. |
| Z12 → C | One primary accountable responsibility plus cross-component contributors | Every C allocation resolves to canonical owner, method, acceptance, gate and verification ID; derived fields match Z12. |
| C → I/P/R | Interface family and concrete proposed/approved port instance that realizes the relationship | Every selected edge has authority, participants, schema/version and failure semantics; unapproved P/R limits stay open. |
| I/P/R → symbol/unit | Exact source symbol/field, generated symbol, measurement channel or externally owned work product with unit/schema | Every claimed implementation/measurement has an exact source anchor or external owner; file presence alone is insufficient. |
| Symbol/unit → test | Positive, negative, boundary, integration and analysis measure derived from acceptance | Every test states the criterion and configuration it covers; unreachable/excluded scope has reviewed rationale. |
| Test → evidence | Executed result with raw artifacts, method, conditions, uncertainty and class | Every verdict resolves to immutable raw evidence and exact execution identity; missing/unrun tests cannot appear passed. |
| Evidence → commit/config | Source, dependency, manifest, toolchain, binary, fixture and five-stage identity | Every artifact identifies its producing configuration and invalidates when a material input changes. |
| Commit/config → reviewer | Accountable adequacy/independence decision for exact scope | Every acceptance has an authorized reviewer; reverse review finds all affected requirements/configurations and conflicts. |

Reverse queries support impact analysis, audit and correction: reviewer/evidence → tests → symbols/ports → components → requirements → stakeholder need; and changed commit/config → artifacts → evidence/tests → affected requirements and reviewers. Orphan nodes, missing links, ambiguous ownership and unsupported acceptance block closure. Externally owned requirements link to controlled I18/work-product references and accountable owners, not to a fabricated internal test.

**Illustrative open trace, not an acceptance record:** `ZARC-ADOPT-048` → C25 with C24/C23 contributors → I04/I16 and proposed P04/P05/P07/R03 observation relationships → allocated runnable/queue/RAM/flash/CPU/timing/energy symbol and unit IDs → `T-ADOPT-048` measurement procedure → future I16 raw trace/calibration/uncertainty record → exact five-stage configuration and artifact hashes → accountable reviewer with required independence. Every implementation/evidence/reviewer node after the requirement is currently open. Historical queue or stack symbols may be cited as observations but cannot fill the missing measurement or reviewer nodes.

## 11. Measurement architecture

### 11.1 Common measurement record

`PROPOSED_DESIGN`: every measurement carries metric ID, symbol/channel, unit, aggregation, sample window/count, timebase/epoch, source method, instrument/calibration, uncertainty, workload, configuration/binary identity, instrumentation state, raw hash and reviewer. Use SI prefixes explicitly; `us` means microseconds, `ms` milliseconds, `bytes` octets, `permille` thousandths and `mW`/`mJ` milliwatts/millijoules. No unitless or unlabeled resource value is admissible.

The procedure is planned before acquisition, with expected limits and uncertainty treatment. Report distributions, sample count, misses, anomalies and unavailable values; do not replace missing data with zero. Compare equivalent baselines on matched hardware/compiler/instrumentation or disclose justified differences under VER-017. The 1.1.0 candidate distinguishes native Zephyr integration and repeat-verification effort from the legally accessible AUTOSAR Classic workflow comparison. Both measurements remain open.

### 11.2 Required measures, methods and limitations

| Measure | Unit and method | Uncertainty, allocation and interpretation |
|---|---|---|
| Runnable/context inventory | Count and stable IDs; trigger/period/interarrival in `us`/`ms`; priority/affinity; execution/blocking/jitter in `us` | Reconcile manifest with compile/runtime inventory, including ISR, kernel/vendor threads, workqueue and callbacks. Missing context blocks RT-002/RT-019. Declared priority is not measured scheduling. |
| Queue capacity/occupancy | Slots/messages, bytes and occupancy `permille`; distinguish object, backing storage and runtime high-water; count drops/coalescing | Static size plus instrumented high-water under approved arrival/service/burst workload. State sampling resolution and overflow observability. Exactly-at-limit and one-over-limit tests; object size is not payload or occupancy. |
| RAM | `bytes` by static section, stack, pool/queue/buffer, native overhead, reserved region and headroom | Linker/map and runtime high-water with alignment and shared/static double-count rules. Simulator RAM is not physical MCU RAM. Record active/idle/sleep maxima separately. |
| Flash | `bytes` by mapped section/artifact, boot/update partitions and reserved regions | Exact map/ELF and deployed partition identity. Archive membership is not linked reachability. Physical flash/boot behavior is separate evidence. |
| Stack | `bytes` configured and high-water per context; nested/shared/ISR treatment | Native stack settings, watermark/guard/canary method and measurement disturbance. Report unavailable contexts; do not sum configured stacks as simultaneous usage without analysis. |
| CPU/load | `permille` per context/domain and aggregate over a declared window; active/idle/sleep residence | Independent timer/counter method, clock frequency/transition state, sampling/quantization and overhead. Avoid double-counting nested work; disclose wake/sleep measurability. |
| Boot/startup/latency/jitter/timing | `ms` boot; `us` release/start/completion, response, interarrival, jitter and deadline margin | External/native timestamps with clock identity, synchronization epoch, drift, resolution and capture uncertainty. Report sample count and misses. Observed maximum is not WCET. |
| Energy/power | `mJ` per scenario/task/state; `mW`/`uA` power; integrate `P x dt` with voltage/current and state residence | Calibrated shunt/analyzer, range/resolution, sampling/integration and supply-path uncertainty; include idle/sleep/wake and instrument overhead. Simulator estimates are not physical energy evidence. |

For G1-C-LAB only, the frozen allocation retains the provisional 10 ms benign deadline with zero observed misses over the 24 h independently timestamped physical workload, nominal UART acceptance/refusal limit, at least 20% RAM and flash headroom separately and strictly less than 80% nominal queue occupancy. These are not universal product budgets or WCET proof. Other profiles require approved workloads and limits.

### 11.3 Timing analysis and instrumentation overhead

`OBSERVED_IMPLEMENTATION`: [timing_analysis.py](../../tools/timing_analysis.py) performs constrained-deadline fixed-priority uniprocessor response-time analysis only when `uniprocessor`, `fully_preemptive` and `no_self_suspension` are all true. Inputs are allocated upper bounds, not measured maxima. It rejects unsupported assumptions, so the retained self-suspending provider path cannot be analyzed as if it met that model.

`PROPOSED_DESIGN`: analysis and measurement are complementary. Allocate ISR, DMA, cache, bus, flash, memory, clock/frequency transitions, blocking, release jitter and higher-priority interference. Multicore, non-preemptive or self-suspending behavior requires an appropriate approved analysis or design change, not relaxed flags. Deadline-miss disposition is traced and tested for every time-critical context.

RT-033 requires independently selectable profiling. Acquire matched trace-on/trace-off builds under the same workload and report timing, CPU, RAM, flash, collection bandwidth and energy overhead. Evidence from an incompatible instrumented image cannot prove the uninstrumented allocation. Trace collection is bounded, counts drops/coalescing and does not block critical execution.

`OBSERVED_IMPLEMENTATION`: [timing_evidence.py](../../tools/timing_evidence.py) evaluates cycle/transport/profile/timestamp records and hashes plan/raw trace. Profile metrics include boot, latency, jitter, RAM, flash, CPU and power, but verdict is only `RECORDED`; stack, queue, energy and explicit uncertainty/overhead fields are incomplete. Timestamp evaluation checks supplied values but does not authenticate acquisition. The profile evaluator therefore cannot serve as the complete WP06 measurement system.

### 11.4 Retained inventory facts that must not be over-interpreted

`OBSERVED_IMPLEMENTATION`: [WP02-EXECUTION-REVIEW.md](WP02-EXECUTION-REVIEW.md) reports 10,240 bytes of declared application stacks and 3,328 bytes of additional native stack settings. Four queue objects were reported as 72 bytes each. [SWE2-CLOSURE-REVIEW.md](SWE2-CLOSURE-REVIEW.md) records a corrected historical ELF review with 1,264 bytes of selected queue backing storage, separate from those objects; edge retained lab-queue backing despite disabled remote behavior, and representative IPC symbols were not a complete reachability proof. Stack high-water, queue high-water, complete runtime contexts, physical RAM/flash, energy and current admission remain unresolved.

## 12. Profile, physical portfolio and HIL verification strategy

`PROPOSED_DESIGN`: verification follows a scope-preserving ladder. A higher class adds evidence; it does not relabel lower-class data.

| Stage/profile scope | Required verification and evidence | Current disposition |
|---|---|---|
| Host/tool contracts | Deterministic schema/graph/selection/package/evidence negative fixtures, desktop CTest and independent tool review | Existing candidate regressions observed; no product admission. |
| E/C/Z/I native simulator | Exact pinned Zephyr/toolchain, resolved Kconfig/DTS/map/ELF, runnable/resource inventory, selected feature interactions, lifecycle and failure cases | Existing native-simulator workflow observed; complete graph/budgets and feature-off proof open. |
| Virtual/co-simulation | Same portable contracts, deterministic replay, independent simulator comparison and explicit physical differential plan | Proposed; current loopback/native fixtures are limited. |
| Physical reference/HIL | Approved low-voltage bench, exact serial/revision/wiring/firmware, independent feedback, calibrated timing/electrical/energy instruments, raw data and review | `OPEN_EXTERNAL`; no physical admission. |
| Two-vendor/target-class portfolio | Common benign source on at least two independent physical MCU vendors; automotive MCU, resource-constrained MCU and eligible heterogeneous SoC; exact per-target evidence | `OPEN_EXTERNAL`; simulation cannot satisfy PL-006/ADOPT-001. |
| Distributed/zonal interoperability | Separate conventional CAN, CAN FD and LIN physical peer fixtures plus hybrid/zonal reference with at least four participating physical controllers and approved independent failure domains | `OPEN_EXTERNAL`; three controllers or simulated endpoints cannot satisfy ADOPT-022. |
| Independent/product acceptance | Scope-specific independent integration, safety/security/process review and customer/system acceptance | `OPEN_EXTERNAL`; not performed. |

The [reference prototype](../architecture/22-Reference-Prototype.md) and [BOM](../architecture/24-Reference-Prototype-BOM.csv) contain planned candidates/allowances, not procured or admitted hardware. The initial three-controller demonstration is distinct from the mandatory four-controller portfolio acceptance. The planned second-vendor automotive target, LIN, automotive Ethernet and heterogeneous SoC remain separate admission scopes. Standard Ethernet is not automotive Ethernet evidence.

The [demonstration plan](../architecture/23-Reference-Demonstration-Plan.md) supplies D01–D23 scenario inputs, including clean build, link loss/restart, queue/latency, 24 h load, second vendor and identity reconciliation. ADOPT-045 additionally requires independent reproduction of at least 50 configured representative signal contracts, with physically exercised and simulated channels counted separately. ADOPT-052 requires repeatable versioned stimuli, target fixture/calibration and exact identity; a second admitted physical bench verifies fixture portability where selected.

For PL-006, ADOPT-001, ADOPT-022 and ADOPT-045, the [offline portfolio evidence audit](../../tools/portfolio_evidence.py) checks supplied snapshot identity, common application/core digests, declared source-difference scope, vendor/ISA/target-class inventory, standalone no-host references, distinct physical controller identities and failure-domain declarations, separate CAN/CAN FD/LIN peer references, kit reproduction references and distinct configured channel IDs. Simulated and declared physical channels are counted separately; missing, failed and unavailable evidence remains visible. [Synthetic regression tests](../../tests/portfolio_evidence_test.py) check these boundaries. The audit never acquires or authenticates measurements, verifies actual physical independence, or approves a target. All hardware and independent acceptance remain OPEN. No wiring or operating instructions are added.

HIL plans use current-limited low-voltage supplies, fused branches, guarded benign actuators and an independent physical output disable. Electrical evidence and timing evidence are separate. [hil_observations.py](../../tools/hil_observations.py) only evaluates a supplied disconnected-feedback JSON trace and hashes it; it neither operates hardware nor proves instrument independence, watchdog response, flash interruption or a complete scenario suite.

## 13. Safety, cybersecurity and regulatory allocation

`APPROVED_ALLOCATION`: Z08 and Z12 assign product/item safety, cybersecurity and regulatory accountability to the responsible integrator and vehicle/system approval holder. `OPEN_EXTERNAL`: the item definition, agreements, licensed standards, analyses, approvals and independent evidence do not yet exist for an admitted product configuration.

| Allocation | Responsible party and required work product | WP06 boundary |
|---|---|---|
| Item/system safety | OEM/system approval holder owns item definition, intended use, HARA/safety goals, FTTI, vehicle validation and residual-risk acceptance | C26/I18 records references, assumptions, owners and evidence; ZARC does not assign itself an ASIL/SIL or approve the item. |
| Integration safety | Tier 1/integrator allocates technical safety requirements, lifecycle hazard analysis, startup/reset/update/shutdown faults, safety communication fault model and independence | Link exact product/configuration to analyses, safety manual, semiconductor safety-manual assumptions and assurance argument. |
| Semiconductor/hardware | Silicon/hardware owner supplies errata, stepping, safety documentation, independent protection and electrical/HSI evidence | I11/R06 and PL-013/PL-019/RT-023 track facts; platform documentation cannot replace physical protection. |
| Cybersecurity | Responsible integrator owns TARA, goals/controls, credential/key lifecycle, debug/recovery conflict resolution, supply-chain provenance and residual risk | ASR-003/011 and VER-003 trace records; security policy is distinct from safety mechanisms. |
| Software update/regulatory | Vehicle approval holder assesses jurisdiction and applicable UN R155/R156, ISO 24089 and other obligations; supplier provides allocated configuration/update evidence | ADOPT-027/030 records applicability, owner, evidence and non-applicability rationale; no platform type approval. |
| Process/tool assurance | Accountable process/tool owner defines applicable work products, independence, tool-confidence/qualification needs and change impact | ADOPT-024–026/032–034 are tracked; no ISO conformity, SPICE assessment or tool qualification is asserted. |

The [candidate assurance work-product audit](../../tools/assurance_work_product.py) supports ADOPT-025/026 preparation using exact public baseline and declared before/after/evidence snapshots. It maps work products to canonical IDs, lifecycle stage, owner, acceptance reference and software/hardware/timing/independence inputs; changed or unknown declared inputs identify work products and requirements requiring re-verification. Missing, stale or self-reviewed evidence remains open. [Synthetic regression tests](../../tests/assurance_work_product_test.py) cover changed and unresolved inputs, missing records, independence conflicts and identity refusal. The audit never authorizes release, verifies actual artifact acquisition or establishes standards conformance. Product-specific work-product allocation, independent audit and responsible integrator review remain OPEN.

The assurance argument must include assumptions of use, hardware protection, FTTI, interference/common-cause faults, startup/reset/shutdown/update, communication residual error, debug versus recovery conflicts, supply-chain provenance and exact configuration changes. Safety communication fault models are not cybersecurity threat models. Unsupported external inputs stay open and block affected claims.

Automotive SPICE 4.1 and Automotive SPICE for Cybersecurity 2.0 are process references only. This document neither reproduces licensed guidance nor claims a capability level or assessment. ISO 26262, ISO/SAE 21434, ISO 24089, UN R155/R156, ISO 21448 and ISO/PAS 8800 are cited only as potentially applicable allocated references; edition, jurisdiction, sector and applicability require qualified review for the exact product.

## 14. Supplier governance and lifetime support

`PROPOSED_DESIGN`: supplier admission is a scoped state machine, not a version-string or metadata-complete verdict:

`CANDIDATE → METADATA_COMPLETE → TECHNICALLY_EVALUATED → CONTRACTED_SCOPE → SUPPORTED → DEPRECATED → END_OF_LIFE`

Each transition requires its own evidence and accountable approval. A structurally complete candidate does not become supported; a supported component on one configuration does not promote another. The current supplier tool intentionally stops at `CANDIDATE`.

| Governance area | Required controlled record and evidence |
|---|---|
| Onboarding/ownership | Supplier/maintainer identity, contribution checklist, interface/limitations/evidence, upstream maintenance and change-impact responsibility, license/IP boundaries and customer-specific allocation. |
| Quality/acceptance | Contracted quality obligations, review/independence, conformance fixtures, defect/change notification, accepted configuration and evidence access. Assess IATF customer-specific requirements, APQP/PPAP/VDA 2, FMEA, 8D and field processes only where contracted. |
| Support window | Supported/deprecated versions and exact configurations, support start/end, response/patch/backport policy, funding assumptions, migration route and archived reproducible build inputs. Longer commitments require agreement. |
| API/dependency lifecycle | Explicit compatible upgrades, deprecation notice/remediation, dependency EOL monitoring, upstream Zephyr/vendor changes and regression/requalification responsibility. |
| Security/incident | Vulnerability intake, affected-version assessment, disclosure/notification, remediation/disposition, accountable owner and drill evidence under ADOPT-031. |
| Governance/continuity | Decision authority, conflict-of-interest disclosure, escalation, ownership/succession, single-maintainer dependency and mitigation; quarterly public roadmap review and annual/pre-major-change capability/standards review under SUP-015. |
| Confidentiality/localization | Customer IP and cross-customer isolation, evidence-sharing limits, authorized storage and reviewed Chinese/Korean glossary/quickstart where selected. |
| External pilot | Partner-approved intended use, requirement/responsibility scope, baseline, benchmark conditions, IP/evidence-sharing constraints before integration; measured outcomes, defects and open dependencies at close. |

SUP-015 compares declared scope against a legally accessible AUTOSAR Classic release, relevant alternatives and published OEM/supplier/semiconductor roadmaps. Every comparison records source/date/version, equivalent/partial/not-applicable/open status, owner, Z12 trace, evidence, migration limits and disposition. Confidential roadmaps remain explicitly unavailable. Industry research is a design input, not procurement, partnership or endorsement.

SUP-003 requires an independently rebuildable admitted historical release and an exercised supported transition; neither exists merely because source is published. PL-025 requires an owner and replacement/activation/recovery policy for every releasable firmware, bootloader, provider, configuration, calibration and model artifact, including data-only and vendor-service replacement. No dynamic loading is presumed.

### 14.1 Staged migration planning (ADOPT-044)

`OBSERVED_IMPLEMENTATION` candidate: [supplier admission tool](../../tools/supplier_admission.py) validates a declared offline migration plan, and [release engineering tests](../../tests/release_engineering_test.py) check missing inputs, immutable deployment identities, stage order, peer contract consistency, stop conditions and exact fallback reference. The record distinguishes declared authorized DBC/LDF/ARXML inputs from missing inputs; a declared reference or digest is not proof of lawful access or content. The candidate and reference identify the same benign application and declared peer contract. All stages remain planned.

| Stage | Required independent evidence |
|---|---|
| Inventory and import review | Actual lawful input scope, pinned format and tool versions, mapping and unsupported-field decisions |
| Isolated build | Exact reference/candidate identity, common core, separate configuration and application inputs |
| Equivalence | Independent benign peer and local behavior, workload, limits, negative outcomes and measured effort |
| Fallback exercise | Approved stop conditions, original immutable deployment identity and restored local/peer behavior |
| Accountable review | Actual integrator, raw artifacts, limits, acceptance and open defects |

Stop on missing evidence, behavior mismatch, peer regression, unavailable fallback or scope change. This is planning-only validation; it does not perform import, deployment, fallback, physical integration or approval. No actual provider or peer is selected by this change; independent integration and all allocated ADOPT-044 evidence remain OPEN.

### 14.2 Public roadmap review — 2026-12-01 (SUP-015)

Owner role: Supplier/Program, current maintainer Drisya Chandrika Surendran. Review public directions quarterly, and review capability/standards equivalence annually and before major roadmap changes. Freeze exact scope, versions, authorized source and access date; compare matched functions and evidence, not architecture labels. Record OPEN, PARTIAL, NOT_APPLICABLE or independently justified EQUIVALENT, linked Z12 IDs, limitations, accountable disposition and migration cost. Confidential roadmaps remain unavailable. This initial public-source inventory is OPEN, not a normative review, endorsement or evidence of equivalent functionality.

| Source and version (accessed 2026-12-01) | Z12 focus | Status and disposition |
| --- | --- | --- |
| [AUTOSAR Classic November 2026 (release 26-11)](https://www.autosar.org/standards/classic-platform) | SUP-015, ADOPT-044 | OPEN: MCU application/RTE/BSW scope is a comparison input; obtain lawful exact specifications, mapping and independent compatibility evidence; no drop-in migration claim. |
| [Zephyr 4.5 release announcement](https://zephyrproject.org/zephyr-rtos-4-5-now-available-two-new-architectures-multimedia-pipelines-sboms-and-more/) | SUP-015, ADOPT-035 | OPEN: upstream direction includes architecture and software inventory changes; current v4.2.0 pin retained pending compatibility, support and exact build/evidence impact review. |
| [Eclipse S-CORE project scope](https://projects.eclipse.org/projects/automotive.score) (public project description, 2026-12-01) | SUP-015, HOST-011 | OPEN: high-performance ECU core-stack scope is a possible host-side comparison boundary; not an MCU RTOS replacement or proven interoperable peer. Pin actual release when available; independent evaluation required. |
| [Eclipse Foundation 2026 annual report](https://www.eclipse.org/org/foundation/annual-reports/2026/) | SUP-015, ADOPT-080 | OPEN: public ecosystem collaboration direction only; no individual OEM/supplier roadmap access, partnership or endorsement inferred. |

The [supplier admission tool](../../tools/supplier_admission.py) checks candidate review structure and [regressions](../../tests/release_engineering_test.py) reject missing categories, unsupported equivalence and inconsistent access dates. It does not retrieve sources, prove authorization, or substitute for actual review. Detailed equivalent-scope benchmarks, OEM/supplier/semiconductor source coverage, independent comparison, standards applicability and accountable disposition remain open.

### 14.3 Isolated domain reference packs (ADOPT-074)

The [SDK template](../../apps/sdk-template/README.md) defines separate body, sensor and thermal-supervision synthetic builds against the unchanged portable composition core. The [desktop SDK test](../../tests/sdk_template_test.py) compiles and executes each independently and rejects unknown pack identifiers. Only the fixture translation unit selects the variant. No physical I/O, control authority, production resource limits or accepted domain allocation is asserted. Actual independent reproduction and domain-specific requirements remain OPEN.

## 15. Equivalent-scope lifecycle economics and adoption validation

### 15.1 Comparison protocol

`PROPOSED_DESIGN`: freeze the comparison protocol before collecting favorable results. The unit of comparison is an equivalent deployed function and workload over the same production horizon, volume, operating conditions, reliability, safety/cybersecurity/regulatory assurance, support and acceptance scope. Record exact hardware, software, toolchain, instrumentation and complete architecture differences. A cheaper image with reduced assurance or omitted hardware is not an equivalent baseline.

For software-only metrics use matched hardware/compiler/instrumentation or disclose justified differences. For system/BOM metrics include complete allocated functionality, migration and qualification. The baseline must be legally accessible; unavailable baseline data remains missing and cannot be treated as zero cost or superiority.

`Net lifecycle cost = engineering/NRE + licenses/tooling + hardware/BOM + integration/migration + validation/assurance/qualification + manufacturing + maintenance/support + field/energy/downtime + end-of-life migration - residual value`

Use a declared currency/base year, horizon, volume and discount/sensitivity method. Avoid double-counting shared platform cost, per-variant cost, one-time qualification and recurring support. Report ranges and assumptions, not only point estimates. Report engineering hours separately from elapsed first-build time and from production cost.

| Cost/evidence category | Required baseline and ZARC observations |
|---|---|
| Function/workload | Same allocated behavior, performance, workload, interfaces, operating modes and quality; document exclusions. |
| Engineering | Staffing/roles/rates, architecture/integration/porting hours, first successful build, manual steps, training, rework and failed attempts. |
| Licensing/tooling | Core and dependency licenses, vendor SDK, commercial tools, support subscriptions, offline-cache and replacement constraints. |
| Hardware/energy | Complete BOM, target count, bench/manufacturing equipment, power/energy over the same duty cycle and field conditions. |
| Assurance/quality | Verification, safety/security/regulatory work products, independent review, qualification, customer-specific quality and re-verification after change. |
| Operations/lifetime | Manufacturing, deployment, maintenance/backport, vulnerability response, field failures/downtime, support funding, migration and EOL. |

### 15.2 Targets, negative results and missing evidence

`APPROVED_ALLOCATION`: ADOPT-042 requires evaluation of proposed **30% platform-effort** and **25% net lifecycle-cost** reduction targets; ADOPT-081 requires evaluation of a proposed **30-minute first-build** target. These are portfolio competitive hypotheses, not achieved savings, universal ECU thresholds or permission to relax assurance.

Every study publishes sample scope, participant independence, exact configurations, raw observations, uncertainty, sensitivity, failures, misses and unavailable baselines. Negative outcomes remain in the dataset; missing supplier/customer/baseline data remains `OPEN_EXTERNAL`, never imputed as success. Do not aggregate incomparable pilots into a commercial-savings claim.

### 15.3 Representative adoption evaluation

`PROPOSED_DESIGN`: before any market-preference or leadership statement, ADOPT-082 obtains objective evaluations from representative OEM, Tier 1, Tier 2, semiconductor and intelligent-embedded developer groups for both current distributed and future centralized/zonal scenarios. Record each missing group as OPEN. Trace topology demonstration, supplier reuse, interoperability, cost, hardware portability and required assurance to Z12.

ADOPT-080 requires partner-approved pilot scope and confidential-IP handling before integration. ADOPT-081 measures independent participant environment, staffing, elapsed time to first successful build, porting hours, manual steps, failures and exact configuration. Participation or a contribution is not endorsement; actual adoption and independent substantiation are required for any leadership claim.

The [candidate lifecycle evidence tool](../../tools/lifecycle_comparison.py) now provides offline `audit_pilot` and `audit_adoption_inventory` functions. These validate supplied pilot scope, trace, declared agreement and confidentiality references, participant identity and staffing, exact configuration, first-build seconds (1,800-second target), porting minutes, manual steps and failure records. Comparisons are suppressed when scope, baseline or successful measurements are missing; negative outcomes remain visible. The portfolio inventory enumerates five stakeholder groups across both topology categories and records missing evaluation and dimension references explicitly. [Synthetic regression tests](../../tests/lifecycle_comparison_test.py) check boundary values, missing baseline, duplicates, unsupported acceptance and missing groups. This is candidate evidence preparation, not verified participant independence, partner agreement, measured adoption or market leadership. Actual externally reviewed evidence remains OPEN.

## 16. Architecture review and SUP.10 change impact

### 16.1 Review before implementation or admission

`PROPOSED_DESIGN`: WP06 review follows [Z14](../architecture/14-Architecture-Review.md): necessity, atomicity, consistency, feasibility, applicability, measurement, evidence, ownership and mission impact. Review static/dynamic placement, alternatives, exact interfaces/schema, resource/timing feasibility, failure/lifecycle behavior, security/access, supplier obligations, verification adequacy and open external allocation. Documentation review cannot approve implementation, physical support or production scope.

Review participants include System/Platform/Embedded/Verification/Product/Assurance and affected lab/supplier/customer roles. Record named accountable reviewers, competence, conflicts and required independence. The current single maintainer cannot satisfy an independent-review requirement by self-review. F01–F05 in [Z15](../architecture/15-Review-Findings.csv) remain open: WP06 provides proposed controls/evidence plans, not closure.

### 16.2 Change classes and workflow

| Change class | Required control |
|---|---|
| Editorial subordinate-document correction | Review meaning/links and record that no requirement, architecture, configuration, interface or evidence semantics changed. |
| Configuration/package/dependency/tool change | SUP.10 impact on graph, applicability, identity, budgets, compatibility, licenses/support, tests and accepted evidence; re-verify affected scope before release. |
| Interface/schema/deployment-policy change | Version decision, old/new consumer and state compatibility, migration/fallback, independent conformance and affected evidence invalidation. |
| Normative requirement or controlled logical-design change | Explicit change request, full impact analysis, accountable approval and required independent review; synchronize controlled records and publish a new baseline version. Never edit frozen files merely to pass CI. |

The workflow is: log request/rationale → identify Z12/scope and upstream/downstream graph links → assess design/code/tests/configurations/dependencies/timing/resources/safety/security/supplier/cost impacts → invalidate affected evidence while preserving unchanged evidence identity → approve before normative change → implement and verify disposition → update controlled records/manifest → publish successor version and communicate affected releases.

`OBSERVED_IMPLEMENTATION`: [change_impact.py](../../tools/change_impact.py) expands an unmapped changed path to all requirement IDs, always reports compatibility `REVIEW_REQUIRED`, detects dependency metadata changes and structurally checks review coverage. It still sets `approval_asserted: false` and `release_authorized: false`. It is an impact aid, not semantic compatibility proof or release authorization.

Published requirements/logical baselines remain immutable by policy. SUP.8 controls identities and status; SUP.9 records defects/evidence gaps; SUP.10 controls changes; MAN.3/MAN.5 record scope/resources/risks. Any proposed new obligation follows requirements change control rather than being introduced in WP06.

## 17. Configured CI gates and explicit missing gates

The table describes workflow definitions inspected at the source-inspection commit, plus the successor detailed-architecture integration in `design.yml`. It does not claim a run passed, that branch protection requires these jobs, or that any job admits a product. Documentation-only changes do not trigger the path-filtered implementation workflows.

| Configured workflow | Actual configured checks and scope | Limitation |
|---|---|---|
| [design.yml](../../.github/workflows/design.yml) | Baseline/realization validators, detailed-architecture coverage validator and mutation regression, selection regression/generation, project-status tests, documentation/publication checks, generated support-matrix comparison and renderer fixtures; archives candidate selection | Structural/design/public-asset checks only; coverage and negative regressions do not prove semantic correctness, independent review or product admission. |
| [ci.yml](../../.github/workflows/ci.yml) | Windows/Ubuntu Debug/Release CMake build, CTest/JUnit and build-evidence artifact; baseline/documentation checks | Path-filtered. CTest includes tool/host contracts but not full Z12 evidence, sanitizer or coverage. |
| [zephyr.yml](../../.github/workflows/zephyr.yml) | Pinned Zephyr v4.2.0/frozen west manifest, simulator-only UART patch, native_sim/native/64 Twister, same-run build inventory/native reconciliation/build graph and archived hidden config/DTS/map/ELF/logs | Native simulation only; one simulator board, no physical MCU/HIL/two-vendor proof. |
| [wp01-design.yml](../../.github/workflows/wp01-design.yml) | Manifest/selection/graph/component/inventory regressions, four candidate graph projections, same-author replacement compositions and source-review inventory | Candidate engineering experiment; no independent supplier or native admission. |
| [swe2-evidence.yml](../../.github/workflows/swe2-evidence.yml) | Reconciles specified historical successful native runs/artifacts, source/configuration/ELF/link inventory and conditional feasibility | Historical evidence is not current admission and not a WP06 release gate. |
| [architecture-release.yml](../../.github/workflows/architecture-release.yml) | On logical-manifest change on the architecture branch, verifies 267 states/blob identities/A01–A07 and predecessor evidence; publishes an internal logical-design prerelease | Not a software/product release, WP06 evidence gate or independent assessment. |

| Missing gate | Current evidence and required future gate |
|---|---|
| Full evidence gate | `verify_evidence.py --evidence` exists but no configured workflow invokes it; current structural tool lacks complete Z09 scope and reviewer authenticity/adequacy. Require U05 schema/scope integration, raw hashes, exact identity, reviewer independence and fail-closed full evidence. |
| Physical HIL | No hardware runner, calibrated HIL acquisition or accepted physical record is configured. Require approved low-voltage bench, independent instruments, raw traces, electrical/timing/energy evidence and accountable review. |
| Two-vendor portability | Only `native_sim/native/64` is configured. Require common benign source and exact physical evidence on at least two independent MCU vendors plus the three target classes under PL-006/ADOPT-001. |
| Independent assessor/reviewer | No independent assessor is configured or claimed. Require scope-specific authorized independence, evidence access, conflict check and signed disposition for applicable G4/G5/portfolio claims. |
| Feature-off binary inspection | Selected symbol/map observations exist, but no complete exclusive-code/data reachability proof or approved feature-interaction matrix. Require feature-on/off map and binary inspection, unresolved-symbol treatment and regression. |
| Sanitizer | No sanitizer build/test lane is configured for the relevant C/C++ host/native scope. Require approved sanitizer configurations, exact artifact identity, failure triage and justified target exclusions. |
| Coverage | No structural-coverage gate is configured; representative tests are not coverage. Require allocated coverage level, build/test identity, positive/negative/boundary mapping, reviewed exclusions and independent report where VER-012 requires it. |

Additional open CI scope includes complete dependency/SBOM/license review, authenticated configured/built/deployed/observed reconciliation, independent SDK replacement, co-simulation, physical energy and portfolio stakeholder/economic evidence. Adding a workflow is not itself evidence that its acceptance criterion is satisfied.

## 18. A01–A07 exit ownership and preserved state

The states below are copied unchanged from the logical baseline. WP06 contributes plans and tooling; it cannot close a gate by documentation or historical CI.

| Gate | Preserved state | Required exit and accountable owner roles | WP06 contribution / remaining external need |
|---|---|---|---|
| A01 | `OPEN` | Maintainer plus affected Platform/Embedded/Verification and selected supplier/system roles approve exact configuration scope and record agreement/objection | U01 scope/identity record and U08 allocation; named people and affected-party agreement remain open. |
| A02 | `BLOCKED` | Platform/Embedded reconcile native features, components, typed ports, ownership, graph and selected/disabled code/data | U01/U02/U03 and map/build reconciliation; complete actual native graph and feature-off proof remain open. |
| A03 | `BLOCKED` | Platform/System approve source-backed selected facts, scope assignments and exclusion rationale without per-ID toggles; preserve portfolio obligations | U01 Z09 integration; approved facts and all canonical scenarios remain open. |
| A04 | `BLOCKED` | RT/Platform resolve self-suspension with admitted nonblocking behavior, allocate full runnable/IRQ/callback/interference envelope and perform valid analysis | U06 measurement/analysis plan; actual workload, timing evidence and supported analysis remain open. |
| A05 | `BLOCKED` | RT/Platform/Verification allocate and measure actual memory, stack, queue, CPU, startup and energy by workload with uncertainty | U06/U07; complete runtime/resource and physical energy evidence remain open. |
| A06 | `OPEN` | System/Embedded/Assurance approve exact lifecycle, authority, local independence, typed interfaces, fallback and data/access policy | U02/U04/U08 contracts and I18 records; product/HSI/trust/fallback decisions remain open. |
| A07 | `OPEN` | Verification/Quality approve scoped C-V01–C-V12 procedures, coverage, measurement method, provenance and required independence; preserve external cases | U05/U06 evidence and review workflow; actual reviewers, procedures and external evidence remain open. |

## 19. Canonical Z12 trace and verification scope

All IDs below retain their canonical owner, method, gate, acceptance and verification ID in Z12. `T-<suffix>` identifies the corresponding canonical verification record; this table does not restate or weaken acceptance. Every scoped record remains `BASELINED` / `NOT RUN` / trace `OPEN` / realization `OPEN_REVIEW_AND_EVIDENCE`.

### 19.1 Seventy-two primary C20–C28 allocations

| Component / placement | Primary Z12 IDs | WP06 interfaces and evidence focus |
|---|---|---|
| C20 Physical reference/portfolio hardware — external bench | `ZARC-PL-006`, `ZARC-ADOPT-001`, `ZARC-ADOPT-004`, `ZARC-ADOPT-022`, `ZARC-ADOPT-045`, `ZARC-ADOPT-050` | I11/I16/I18; exact HSI/electrical/protection records, two physical vendors, three target classes, four-controller hybrid/zonal topology, separate CAN/CAN FD/LIN peers, 50 signal contracts and benign fault HIL. Physical evidence `OPEN_EXTERNAL`. |
| C21 SDK/supplier exchange — engineering/build | `ZARC-SUP-006`, `ZARC-SUP-011`, `ZARC-SUP-014`, `ZARC-SUP-018`, `ZARC-ADOPT-035`, `ZARC-ADOPT-037`, `ZARC-ADOPT-038`, `ZARC-ADOPT-040`, `ZARC-ADOPT-044`, `ZARC-CON-033` | I12/I17/I18; lawful import, isolated customer variants, versioned round trip, offline pinned SDK, templates, explicit API upgrades, independent replacement and staged migration/coexistence/fallback. |
| C22 Virtual ECU/co-simulation — engineering/simulator | `ZARC-PL-023`, `ZARC-VER-005`, `ZARC-VER-014`, `ZARC-ADOPT-047` | I16/I17; same application contracts, simulation provenance, production exclusion, model limits, deterministic seed/time/replay, independent simulator and physical differential plan. |
| C23 Build identity/maturity/publication — engineering | `ZARC-PL-007`, `ZARC-PL-008`, `ZARC-PL-010`, `ZARC-ASR-008`, `ZARC-VER-002`, `ZARC-VER-003`, `ZARC-SUP-002`, `ZARC-SUP-016`, `ZARC-ADOPT-043`, `ZARC-ADOPT-051` | I12/I16/I17; exact five-stage identity, reproducibility, dependency/license/support provenance, separate capability verdicts and truthful generated status. |
| C24 Trace/quality/change control — engineering | `ZARC-VER-001`, `ZARC-VER-006`, `ZARC-VER-007`, `ZARC-VER-008`, `ZARC-VER-010`, `ZARC-VER-011`, `ZARC-VER-012`, `ZARC-VER-016`, `ZARC-VER-019`, `ZARC-VER-021`, `ZARC-VER-022`, `ZARC-ADOPT-032`, `ZARC-ADOPT-033`, `ZARC-ADOPT-034` | I12/I16/I18; bidirectional trace, fail-closed evidence, compatibility/change impact, coding/static analysis, test categories/coverage/CI, AI-artifact review, reviewer independence, process/tool/dependency controls. |
| C25 Measurement/verification orchestration — engineering/lab | `ZARC-VER-004`, `ZARC-VER-009`, `ZARC-VER-017`, `ZARC-ADOPT-048`, `ZARC-ADOPT-049`, `ZARC-ADOPT-052` | I04/I16/I18; exact fixture/configuration, raw observations, uncertainty, matched baselines, per-profile/component measures, endurance/stress and repeatable SIL/HIL orchestration. |
| C26 Safety/cybersecurity/regulatory allocation — external program assurance | `ZARC-ASR-001`, `ZARC-ASR-003`, `ZARC-ASR-009`, `ZARC-ASR-010`, `ZARC-ASR-011`, `ZARC-ADOPT-024`, `ZARC-ADOPT-025`, `ZARC-ADOPT-026`, `ZARC-ADOPT-027`, `ZARC-ADOPT-030`, `ZARC-ADOPT-031` | I11/I16/I18; item/risk/fault/lifecycle allocation, safety argument/manual, debug/recovery/supply-chain review, standards/regulatory applicability and disclosure/response. External approval/assessment remains open. |
| C27 Supplier governance/lifetime support — external program/engineering | `ZARC-SUP-001`, `ZARC-SUP-003`, `ZARC-SUP-004`, `ZARC-SUP-015`, `ZARC-SUP-017`, `ZARC-ADOPT-039`, `ZARC-ADOPT-041`, `ZARC-ADOPT-080` | I17/I18 plus I12; onboarding, support duration, patch/response/deprecation/EOL/migration, upstream maintenance, roadmap, customer clauses/confidentiality, governance/succession/localization and pilot agreement. |
| C28 Lifecycle economics/adoption validation — external portfolio | `ZARC-ADOPT-042`, `ZARC-ADOPT-081`, `ZARC-ADOPT-082` | I16/I18; equivalent-scope lifecycle model, independent first-build/porting measurement, representative stakeholder evaluations and negative/missing outcomes. No savings or leadership claim. |

### 19.2 Shared engineering requirements consumed by WP06

These are cross-component checks, not additional primary allocations or new acceptance records.

| Shared area | Relevant Z12 IDs and WP06 use |
|---|---|
| Native composition/configuration | `ZARC-SYS-010`, `ZARC-SYS-011`, `ZARC-SYS-012`, `ZARC-SYS-014`, `ZARC-SYS-017`, `ZARC-SYS-018`, `ZARC-PL-001`, `ZARC-PL-002`, `ZARC-PL-003`, `ZARC-PL-004`, `ZARC-PL-005`, `ZARC-PL-009`, `ZARC-PL-013`, `ZARC-PL-019`, `ZARC-PL-024`, `ZARC-PL-025`, `ZARC-ADOPT-036`, `ZARC-VER-023`, `ZARC-VER-024`; I04/I11/I17 graph, feature exclusion, native authority, identity, deployment and applicability. |
| Execution/measurement | `ZARC-RT-002`, `ZARC-RT-005`, `ZARC-RT-009`, `ZARC-RT-010`, `ZARC-RT-019`, `ZARC-RT-022`, `ZARC-RT-023`, `ZARC-RT-033`, `ZARC-RT-034`, `ZARC-VER-004`, `ZARC-VER-009`, `ZARC-SVC-008`, `ZARC-SVC-009`, `ZARC-SVC-028`, `ZARC-SVC-029`, `ZARC-CON-013`, `ZARC-CON-014`, `ZARC-CON-032`; runnable/queue/resource/timing/trace inventory and uncertainty. |
| I11/R06 processor-domain engineering | `ZARC-NET-002`, `ZARC-NET-003`, `ZARC-NET-006`, `ZARC-HOST-011`, `ZARC-ASR-002` in addition to PL-013/PL-019 and RT-022/RT-023; reset/clock/memory/DMA/IPC/isolation ownership and physical evidence remain separately scoped. |
| Deployment/identity/access | `ZARC-ASR-006`, `ZARC-ASR-007`, `ZARC-ASR-017`, `ZARC-ASR-019`, `ZARC-ASR-029`, `ZARC-ASR-030`; actual installed identity, update/state compatibility, recovery and authorized observation/export. |
| Evidence/change/process | `ZARC-VER-001`, `ZARC-VER-006`, `ZARC-VER-007`, `ZARC-VER-008`, `ZARC-VER-010`, `ZARC-VER-011`, `ZARC-VER-012`, `ZARC-VER-016`, `ZARC-VER-019`, `ZARC-VER-021`, `ZARC-VER-022`, `ZARC-VER-023`, `ZARC-VER-024`; I16 adequacy, reverse trace, test categories, CI/coverage, AI-artifact control and SUP.10. |
| Exchange/reuse/lifecycle | `ZARC-SVC-002`, `ZARC-SUP-006`, `ZARC-SUP-011`, `ZARC-SUP-014`, `ZARC-SUP-018`, `ZARC-ADOPT-035`, `ZARC-ADOPT-036`, `ZARC-ADOPT-037`, `ZARC-ADOPT-038`, `ZARC-ADOPT-040`, `ZARC-ADOPT-044`; I12/I17 deterministic exchange, dependency rejection, SDK and independent replacement/migration. |

The [reference design](../realization/reference-design.json) lists the exact requirement links for each proposed P/R instance. P01–P09 and R01–R09 remain proposed port identities with open bounds/approval; they are not accepted ABI, workload or physical limits.

## 20. Open deltas, mission gate and process scope

### 20.1 Open technical and external deltas

These package-local IDs use the `WP06-D` prefix. They are not the integrated completion record's D01–D15 identities.

| Delta | Observed gap / proposed closure evidence | Owner role / affected gate |
|---|---|---|
| WP06-D01 Integrated native resolver | WP01 fixture graph plus separate candidate validators do not resolve actual native components/ports/deployment units; close with U01 authoritative graph, two configurations and contradiction fixtures | Platform/System; A01–A03 |
| WP06-D02 Production I17 schema/ABI | Restricted benign exact-only host descriptor; close with reviewed schema, lawful package envelope, typed wire/local contracts and independent replacement | Product/Platform; A02/A06, F01 |
| WP06-D03 Authenticated five-stage identity | Configured/built/deployed/observed mostly unresolved; close with same-run provenance, clean rebuild, authorized deployment/readback and mismatch fixtures | Platform/Verification; A02/A05, F03 |
| WP06-D04 Dependency/license/reproducibility | Build inventory is not full SBOM/license/reproducibility proof; close with resolved dependency inventory, obligations and independent clean rebuild | Product/Verification; G2, SUP-016 |
| WP06-D05 Independent supplier/customer evidence | Same-author host replacement is not independent integration; close with public SDK, two customer variants and independent integrator records | Product/Supplier; G2, SUP-011/018 |
| WP06-D06 Full evidence/reviewer gate | Structural ALL-oriented checker lacks complete Z09 scope, authenticity and adequacy; close with U05 scope integration, raw store, independence and semantic review | Verification/Quality; A07 |
| WP06-D07 Complete measurement | Stack high-water, queue occupancy, energy, uncertainty and overhead incomplete; close with U06 approved procedures and reproducible raw records | RT/Verification/Lab; A04/A05 |
| WP06-D08 Timing feasibility | Self-suspending provider and incomplete interference envelope invalidate current simple RTA use; close with admitted nonblocking design, full inventory and supported analysis | RT/Platform; A04 |
| WP06-D09 Physical HIL/two-vendor/portfolio | No accepted physical hardware, calibrated HIL, second vendor, target classes or four-controller topology; close with U07 exact reports | Platform/Lab/Program; G2/G3, PL-006/ADOPT-001/022 |
| WP06-D10 Feature-off proof | Selected symbols and retained edge queue backing are incomplete; close with map/binary reachability and feature-interaction regressions | Platform/Verification; A02, SYS-010 |
| WP06-D11 Sanitizer/coverage | No configured lanes or allocated coverage report; close with approved configurations, exclusions and reviewed results | Verification; G2, VER-010/011/012 |
| WP06-D12 Virtual physical correlation | Loopback/native simulation lacks complete fidelity/correlation; close with U04 model manifest, independent simulator and physical differential evidence | Verification/Model owner; G2, PL-023/VER-005/014 |
| WP06-D13 Assurance/regulatory independence | Product/item scope, licensed review, analyses, assessor and approval-holder evidence absent; close with U08 approved I18 records and external decisions | Assurance/System approval holder; G4/G5 |
| WP06-D14 Supplier support/EOL/process | Candidate validation lacks contracts, support dates, roadmap/incident/succession and independent process evidence; close with U09 controlled records | Product/Supplier governance; G2/G4, SUP-003/015/039 |
| WP06-D15 Economics/adoption | No equivalent-scope measured baseline, representative stakeholder evaluations or independent pilots; close with U10 protocol, outcomes and missing/negative register | Program/Product; G5, ADOPT-042/081/082 |
| WP06-D16 Truthful publication integration | Candidate matrix does not yet implement full PL-010 per-capability maturity; close with authoritative maturity source and generated I12/public reconciliation | Product/Verification; ADOPT-043/051, F03 |

F01 maps chiefly to WP06-D01/WP06-D02/WP06-D05; F02 to deployment/state policy and WP06-D03/WP06-D09/WP06-D13; F03 to WP06-D03/WP06-D06/WP06-D07/WP06-D16; F04 to access/customer controls and WP06-D05/WP06-D13; F05 to WP06-D09/WP06-D13/WP06-D14/WP06-D15. No finding is closed by this document.

### 20.2 Mission drift gate

All ten mission dimensions remain `OPEN` for actual feasibility/evidence. The proposed design preserves their intent and defines the evidence needed; intent is not a PASS.

| Mission dimension | Design preservation and required evidence |
|---|---|
| Open/vendor-neutral | Public typed contracts, replaceable providers and native SDK; independent package replacement, lawful licenses and two-vendor physical evidence. |
| Deterministic/reliable | Explicit ownership, bounded queues/memory/CPU and miss disposition; complete runtime inventory, timing analysis, stress/endurance and fault evidence. |
| Safety/cybersecurity | External item/risk allocation, approved controls and independent evidence where required; no cost/schedule waiver or conformity inference. |
| Observable/accessible | Authorized local catalog, exact actual identity, quality/freshness and bounded collection; runtime reconciliation, access and overhead evidence. |
| Interoperable | Versioned typed adapters and pinned external formats; independent peers, round-trip semantics, legacy distributed and zonal evidence. |
| Evolvable | Separate release/interface/state/security identities and per-artifact deployment policy; supported migration, activation/recovery and lifetime evidence. |
| Architecture independence | Native Zephyr/devicetree/Kconfig/west/sysbuild and thin adapters; dependency-boundary and exact native graph evidence, no duplicate stack. |
| Intelligent embedded readiness | Optional bounded advisory AI/model/accelerator only; disabled-feature exclusion, resource/energy/fallback and assurance evidence where selected. |
| Lifecycle economics | Equivalent functionality/assurance/support/hardware/workload including migration, energy, tooling and field cost; measured negative/missing outcomes. |
| Scope fidelity | E/C/Z/I and selected capabilities traced to Z12; approved applicability, small reviewable increments and unchanged acceptance. |

### 20.3 Process and work-product scope

This is candidate SWE.2 supporting detailed design for engineering/evidence responsibilities with proposed SWE.3 evidence-unit semantics; it is not completed SWE.2 acceptance or admitted SWE.3–6 implementation. Applicable process scope includes SYS.2–SYS.5, SWE.1–SWE.6, VAL.1, SUP.1/SUP.8/SUP.9/SUP.10, MAN.3/MAN.5/MAN.6, ACQ.2/ACQ.4, REU.2 and SPL.2. HWE, MLE, cybersecurity and validation activities are activated by actual responsibility/selected capability and explicitly allocated otherwise.

For each release/program, maintain process ID, scope/rationale, owner, inputs, outputs, evidence location, review, dependencies and disposition. Work-product controls cover version, status, quality criteria, access, review and retention. Planned objectives, resources, risks, decisions and deviations remain MAN.3/MAN.5 records. Tool confidence, independence and process work products remain ADOPT-024–026/032–034 obligations. No capability rating, assessment or certification follows from this mapping.

For ADOPT-033, [candidate tool-validation audit](../../tools/structural_coverage.py) `audit_tool_validation` reconciles declared tool identity/version/digest, intended use, potential impact and detection rationales, owner, assessment reference and positive/negative/boundary cases. It checks supplied observations against planned expected results and exact configuration/tool identity; absent results, mismatches and unavailable assessments remain findings. [Synthetic regression tests](../../tests/structural_coverage_test.py) cover matching, missing, mismatched and malformed records. It assigns no tool-confidence class, verifies no evidence authenticity, and grants no qualification or approval. Actual safety assessment, selected tool validation evidence and independent review remain OPEN.

### 20.4 Additional supporting interface handoffs

Primary I12/I16/I18 contracts are defined in this package. The remaining supporting allocations connect engineering evidence to runtime-owned semantics without transferring runtime authority.

| Interface | WP06 supporting obligation |
|---|---|
| I01 | C21 SDK/package work supplies golden typed vectors and trace records for C02/C12 intent, admission, outcome and unknown-result semantics. Engineering fixtures do not authorize runtime effects. |
| I02 | C22 simulation and C25 measurement preserve sample/effect type, units, epoch, quality, token, deadline and independent feedback identity. Model or bench observations are not promoted to physical provider proof. |
| I03 | C23 publication and C25 evidence consume authorized C08 catalog snapshots with schema, provenance, scope and visibility. Unknown, stale, unavailable and protected states remain distinct. |
| I13 | C26 assurance, C27 supplier governance and C28 equivalent-scope economics review deployment identity, compatibility, recovery and support obligations. A published artifact record is not proof of installation or successful field recovery. |

## 21. Verified source references and authoring closeout

The following sources were inspected directly; the stated limitations are part of the evidence interpretation.

| Source / anchor | Verified use in WP06 |
|---|---|
| [AGENTS.md](../../AGENTS.md) sections 1–7 | Authority, ten mission dimensions, process map, evidence controls, G0–G5 and prohibited unsupported claims. |
| [BASELINE.md](../architecture/BASELINE.md), [BASELINE.json](../architecture/BASELINE.json), [Z12](../architecture/12-Requirements-Verification.csv) | 267 frozen requirements, `BASELINED` versus `NOT RUN`, controlled identities, sole normative authority and SUP.10. |
| [LOGICAL-BASELINE.md](../realization/LOGICAL-BASELINE.md), [LOGICAL-BASELINE.json](../realization/LOGICAL-BASELINE.json) | Internal logical snapshot, `NOT_ADMITTED`, exact A01–A07 states and controlled source identities. |
| [component-catalog.json](../realization/component-catalog.json) C20–C28 | Seventy-two primary allocations, placements, candidate paths and open requirement-specific reviews. |
| [interface-catalog.json](../realization/interface-catalog.json) I04/I11/I12/I16/I17/I18 | Authority, participants, data, execution/failure/verification and `design-v1` status. |
| [reference-design.json](../realization/reference-design.json) | Four profiles, P/R proposals, conditional timing non-admission, retained findings and five identity stages. |
| [SOFTWARE-ARCHITECTURE.md](../realization/SOFTWARE-ARCHITECTURE.md) | Engineering/runtime separation, one source of truth per fact, resource method, optional exclusion and WP06 sequencing. |
| [WP01-COMPOSITION.md](WP01-COMPOSITION.md), [WP02-EXECUTION-REVIEW.md](WP02-EXECUTION-REVIEW.md), [SWE2-CLOSURE-REVIEW.md](SWE2-CLOSURE-REVIEW.md) | Candidate graph/package limits, historical native stack/queue observations, corrected archive review and unchanged open gates. |
| [HIL-AND-EVIDENCE.md](../HIL-AND-EVIDENCE.md), [IMPLEMENTATION-STATUS.md](../IMPLEMENTATION-STATUS.md) | Structural versus semantic evidence, HIL evaluator limits and current 267 open/not-run status. |
| [Z04](../architecture/04-Product-Line-Hardware-Integration.md), [Z05](../architecture/05-Services-Lifecycle.md), [Z06](../architecture/06-Connectivity-Interfaces.md), [Z08](../architecture/08-Safety-Security-Assurance.md), [Z09](../architecture/09-Verification-Engineering.md), [Z10](../architecture/10-Supplier-Ecosystem-Roadmap.md), [Z14](../architecture/14-Architecture-Review.md) | Native target/deployment, observation/lifecycle, exchange, assurance, applicability, supplier and review allocations. |
| [Z19](../architecture/19-Platform-Capabilities-and-Partner-Adoption.md), [Z22](../architecture/22-Reference-Prototype.md), [Z23](../architecture/23-Reference-Demonstration-Plan.md), [BOM](../architecture/24-Reference-Prototype-BOM.csv) | Partner entry/evidence, planned low-voltage topology, three-versus-four-controller distinction, D01–D23 and planning-only procurement. |
| [target_manifest.py](../../tools/target_manifest.py) `validate_profile_budget_declarations`, `hardware_lifecycle_delta`, `validate`, `reconcile_kconfig`, `generate` | Candidate declaration checks and deterministic header; budgets/measurements/hardware acceptance not asserted. |
| [architecture_selection.py](../../tools/architecture_selection.py) `evaluate`, `blockers`, `report` | Tri-state candidate applicability, transitive blockers and fail-closed `NOT_ADMITTED` output. |
| [wp01_graph.py](../../tools/wp01_graph.py) `load_json`, `graph`, `verify_projection`; [wp01_components.py](../../tools/wp01_components.py) `descriptor`, `compose` | Duplicate/conflict rejection, unauthenticated supplied Kconfig, unresolved later identity stages and exact-only metadata compatibility. |
| [wp02_inventory.py](../../tools/wp02_inventory.py), [swe2_native_evidence.py](../../tools/swe2_native_evidence.py), [swe2_build_graph.py](../../tools/swe2_build_graph.py), [swe2_link_inventory.py](../../tools/swe2_link_inventory.py) | Historical/source/artifact hash reconciliation, compilation relationships and static queue/storage inventory; not complete runtime or physical proof. |
| [timing_analysis.py](../../tools/timing_analysis.py), [timing_evidence.py](../../tools/timing_evidence.py), [hil_observations.py](../../tools/hil_observations.py) | Restricted RTA assumptions, recorded-only measurement summaries, supplied timestamp limits and single-scenario trace hash evaluation. |
| [verify_evidence.py](../../tools/verify_evidence.py), [build_evidence.py](../../tools/build_evidence.py), [change_impact.py](../../tools/change_impact.py), [supplier_admission.py](../../tools/supplier_admission.py), [project_status.py](../../tools/project_status.py) | Structural evidence/identity/impact/lifecycle/status primitives and their explicit non-admission limits. |
| Relevant tests under [tests](../../tests/) | `target_manifest_test.py`, `architecture_selection_test.py`, `wp01_graph_test.py`, `wp01_components_test.py`, `wp02_inventory_test.py`, `swe2_native_evidence_test.py`, `swe2_build_graph_test.py`, `swe2_link_inventory_test.py`, `measurement_tools_test.py`, `evidence_gate_test.py`, `release_engineering_test.py`, `project_status_test.py` and `hil_observation_test.py` inspect positive/negative/boundary/tamper/missing-data behavior. Test success is not semantic acceptance. |
| Six workflows in section 17 | Configured structural/desktop/native/candidate/historical/logical-release checks and the explicit absent physical, independent, full-evidence, feature-off, sanitizer and coverage gates. |

**Concise closeout:** WP06 defines ten off-target engineering/external units for native resolution, SDK/package exchange, identity/publication, virtual ECU, evidence/trace, measurement, physical portfolio, assurance allocation, supplier lifetime and equivalent-scope adoption. It reuses observed structural primitives without treating them as admission, defines contradiction/evidence/identity/reviewer controls, and leaves physical, vendor, independent, regulatory, economic and current acceptance evidence explicitly open. WP06 contributes this subordinate design; integration separately records the package set and structural gates. All 267 acceptance states and all A01–A07 states are preserved.

Local authoring and integrated validation are recorded in [ARCHITECTURE-COMPLETION.md](ARCHITECTURE-COMPLETION.md); no push, merge, commit, hosted CI run or independent review is claimed by this document.

### Synthetic factory trace and data-policy fixtures

For ADOPT-009 the [offline admission tool](../../tools/supplier_admission.py) and [regression fixtures](../../tests/release_engineering_test.py) check declared nonsecret unit identity against exact product, firmware and configuration, uniqueness against a supplied prior-serial inventory, exact mandatory test revision and declared result references. Missing, failed or not-run tests prevent declared completeness. A retention deadline is computed from synthetic ticks. Actual manufacturing, credentials, authenticated result acquisition and independent acceptance remain OPEN.

For ADOPT-029 the same isolated export fixture limits permitted fields to fixed nonsecret synthetic observations. It declares an accountable owner, purpose, reader, bounded storage, freshness, retention and deletion behavior. Out-of-scope records never enter the fixture buffer, stale values are omitted, expired entries are removed and authorized fixture deletion clears the buffer. This is not a real sensitive-data collection or deletion system, an authenticated authorization mechanism, a jurisdictional assessment or a privacy-compliance claim. Actual product inventory, lawful processing basis, approved retention and independently verified enforcement remain OPEN.
