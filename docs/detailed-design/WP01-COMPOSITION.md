# WP01 — build-time composition detailed design and engineering experiment

Copyright (c) 2026 Susmith Manalil Radhakrishnan. SPDX-License-Identifier: MIT.

Scope: C01, I04/I11/I17; companion-first benign native simulator, with candidate regression projections for E/Z/I. Authority: [requirements-v1.0.0](https://github.com/zarc-labs/ZARC/releases/tag/requirements-v1.0.0) and [architecture-v1.0.0](https://github.com/zarc-labs/ZARC/releases/tag/architecture-v1.0.0). Both tags and controlled work products remain unchanged. This is candidate SWE.2 supporting detailed design and a proposed SWE.3 engineering experiment, not an admitted product work package; configuration A01–A07 remain OPEN/BLOCKED. No requirement or implementation acceptance is asserted.

## Evidence and authority discipline

- **OBSERVED_IMPLEMENTATION** — source, tool or fixture behavior directly inspected at the recorded repository identity; not accepted behavior, an approved product ABI or measured physical evidence.
- **PROPOSED_DESIGN** — subordinate schema, graph, descriptor or integration design requiring accountable review before implementation or admission.
- **APPROVED_ALLOCATION** — only a decision already fixed by the frozen baseline or a later authorized configuration decision; this document creates none.
- **OPEN_EXTERNAL** — exact native inputs, target/provider facts, independent package evidence, physical measurements or approvals that repository authoring cannot establish.

## Retained source assessment

| Source | Reuse decision / gap |
|---|---|
| `tools/target_manifest.py` | Reuse validate, generate and reconcile_kconfig; existing fixture-specific limits, hard-coded profile service sets, no full typed component/port graph. |
| `include/zarc/composition.h`, `src/composition.c` | Existing static dependency order and per-service admission are useful. Fixed 16/8 capacities, callback-only descriptor, incomplete reference-design D09 state vocabulary and approval of concrete bounds remain gaps. Do not rewrite in this experiment. |
| `platform/zephyr/runtime/CMakeLists.txt`, `Kconfig` | Existing native generator hook; manifest generation does not yet reconcile resolved Kconfig/DTS in that hook. Several optional facilities are linked unconditionally. No feature-off proof. |
| `config/targets/native-sim-companion.json` | All four fixture services marked required; aggregate fixture readiness is not independent local authority. Preserve as declared, not target design. |
| `tools/architecture_selection.py` | Reuse the existing candidate-only applicability logic; do not duplicate its rules or allow per-requirement toggles. |
| `docs/realization/companion-admission.json` | Existing source-bound evidence and timing/queue gaps remain authoritative for this candidate review. |

This is targeted source inspection, not exhaustive implementation-line acceptance. The entire 28-area candidate path inventory remains in the frozen catalog; later work packages require actual behavior review, not an inferred pass.

## Detailed unit design

Unit WP01-U01: `tools/wp01_graph.py`. Off-target only; no embedded RAM, flash, scheduler, HAL or native API changes. Input is existing schema/API 1 candidate manifest, optionally a supplied Kconfig file. Output is a deterministic UTF-8 JSON graph, or nonzero failure with diagnostic. Input JSON duplicate keys rejected; known fixture capabilities required, existing validator owns dependency/capacity checks. Project service nodes, startup dependency edges and phase ownership without changing their meaning; check supported run owner and retain required-service set. Include canonical input fingerprint and existing generated header SHA256. Optional Kconfig must match profile and the existing feature reconciliation; supplied file is not authenticated build evidence. DTS, configured/built/deployed/observed identities, typed component/port contracts and deployment units explicitly unresolved. No second wiring database; do not infer physical authority or package approval. `--check` compares exact canonical projection and rejects divergent edges/ownership; no implicit updates.

Execution: parse -> validate -> native consistency if supplied -> project -> serialize/compare -> exit. No network, hardware or runtime side effects; only explicitly requested output file. Offline Python standard library plus existing validator. Complexity inherits existing small fixture DAG; this is engineering tool, not a bounded MCU execution path. Unknown required facts stay unresolved. Production tool validation, input scale limits, exact schema/ABI, independent package substitution, approved graph scope and evidence are subsequent review items.

### WP01-U01 observed graph contract

**OBSERVED_IMPLEMENTATION:** [wp01_graph.py](../../tools/wp01_graph.py#L36-L113) implements the following schema-1 candidate projection. It is an observed laboratory contract, not an approved product graph or external ABI.

| Field | Exact candidate meaning |
|---|---|
| `schema`, `status` | Integer `1`; fixed `CANDIDATE_GRAPH_NOT_ADMITTED`. |
| `requirements_baseline`, `architecture_baseline` | Fixed `requirements-v1.0.0` and `architecture-v1.0.0` identities. |
| `target`, `profile` | Copied manifest target and one of the four candidate profiles. |
| `manifest_fingerprint` | SHA-256 of canonical manifest JSON: sorted keys, compact separators, ASCII escaping, no nonfinite numbers, one final LF. |
| `generated_header_sha256` | SHA-256 of the UTF-8 header text returned by the existing generator; it does not identify a compiled artifact. |
| `native` | `status`, raw-file `kconfig_sha256`, `dts`, `build_identity`; absent Kconfig leaves status `UNRESOLVED` and hash null. Supplied matching Kconfig yields `SUPPLIED_KCONFIG_FEATURES_MATCH_NOT_ADMITTED`, never build admission. |
| `services` | Sorted nodes `service:<id>` with `kind=declared_service`, name, required/supported flags, unresolved component descriptor/interface contracts and manifest source path. |
| `startup_edges` | Sorted dependent/prerequisite node pairs with `kind=declared_startup_dependency`; edges preserve manifest meaning and are not inferred from port data flow. |
| `startup_order`, `required_services` | Deterministic validator topological order and its required subset, represented as node IDs. |
| `resources` | Name-sorted records with copied phase owners, `service:<id>` runtime owner, unresolved native binding and manifest source path. |
| `features` | Sorted copy of the nine declared Boolean fixture capabilities. |
| `declared_tasks`, `declared_budgets` | Detached copies of manifest declarations; neither is measured usage or an approved allocation. |
| `identity_stages` | INTENDED is `DECLARED_CANDIDATE`; CONFIGURED, BUILT, DEPLOYED and OBSERVED remain `UNRESOLVED`. |
| `deployment_units`, `blockers` | Deployment units remain unresolved; blockers explicitly retain scope, descriptor/port, native artifact and authority/budget gaps. |

Canonical comparison is exact after parsing: key order and whitespace in a supplied projection do not matter, but any changed value, edge, owner, hash or unresolved marker does. `--check` rejects divergence and never rewrites the candidate; `--check` and `--out` are mutually exclusive. Stdout emits the same canonical bytes as `--out`.

| Condition | Observed disposition |
|---|---|
| Duplicate JSON key, non-object manifest, wrong board/schema/API/maturity, missing/unknown fixture feature | Reject with nonzero diagnostic; no projection is emitted. |
| Duplicate service/resource identity, missing/unsupported dependency, cycle, unsupported run owner, invalid task/stack/budget declaration | Existing manifest validator rejects before projection. |
| Optional Kconfig has duplicate settings, wrong reference profile or feature contradiction | Reject; supplied-file hash alone is not authentication. |
| Candidate differs from recomputed projection | `--check` exits nonzero with divergence diagnostic; no implicit update. |
| Output read/write failure | Nonzero `Rejected:` diagnostic. The current direct write is not atomic publication. |
| Unknown DTS, descriptor, port, deployment, build or observed identity | Preserve explicit unresolved state; do not invent a binding or admission verdict. |

**PROPOSED_DESIGN:** the production successor shall preserve this fail-closed projection boundary, add an approved versioned schema and authenticated native-input binding, and publish output atomically only after complete serialization. It shall not turn a supplied Kconfig file, generated header digest or aggregate fixture readiness into configured/built/deployed/observed proof.

### WP01-U01 ownership, capacity and execution limits

**OBSERVED_IMPLEMENTATION:** the caller owns input/output paths and retains the parsed manifest. Projection creates detached node/resource/task/budget data; regression coverage verifies that editing projected fields cannot mutate the input. The process has no network, device, scheduler or runtime side effects. Its only file side effect is an explicitly requested output write.

The inherited validator accepts 1–16 services, at most eight unique dependencies per service, Boolean readiness, complete phase ownership and positive declared task/stack/queue/RAM/flash values; the four simulator fixtures impose narrower exact service/resource sets. These are fixture/tool limits, not product capacities. Python memory, execution time, output size and path safety are not bounded as an embedded real-time contract. Startup ordering is a small deterministic DAG computation, not a WCET or native scheduling guarantee.

**OPEN_EXTERNAL:** approved production input limits, schema evolution, output atomicity/retention, independent tool qualification, actual DTS/Kconfig/sysbuild reconciliation and artifact identity remain review items. A structural projection PASS cannot close A02–A05 or any Z12 acceptance record.

Next unit design: versioned reusable descriptor (I17), with stable identity/release, typed ports/directions/interaction/initial validity/delivery/lifetime/version, native runnable trigger and budgets, lifecycle and dependencies, criticality/failure disposition, state schema, accountable owner, license and deployment policy. Allocate concrete types and numeric bounds with accountable review before altering portable/runtime ABI. Reuse existing composition logic where it meets exact criteria. No universal loader or compulsory optional feature.

## Canonical requirement trace and verification scope

| Z12 ID | Canonical verification | WP01 experiment contribution / gap |
|---|---|---|
| ZARC-SYS-010 | T-SYS-010 / Build/Measure | Feature declarations projected; actual feature-off map/binary inspection open. |
| ZARC-SYS-011 | T-SYS-011 / Build/Review | Candidate metadata schema and replacement regression implemented below; approved native descriptor and independent package exchange remain OPEN. |
| ZARC-SYS-012 | T-SYS-012 / Build/SIL/HIL | Three placements and actual semantic/timing equivalence remain open. |
| ZARC-SYS-014 | T-SYS-014 / Build/HIL | Resource phase ownership projected; physical I/O/power/wake/routes and bench wiring remain open. |
| ZARC-SYS-017 | T-SYS-017 / Contract/SIL | Logical I17 port families exist; exact per-port version/delivery/lifetime schema and local/remote fixtures open. |
| ZARC-PL-001 | T-PL-001 / Review | Manifest fingerprint, service and resource projection; actual native inputs, memory map and component identity open. |
| ZARC-PL-003 | T-PL-003 / Build | Existing validator reused; contradictory candidate dependency/ownership/feature fixture tests. |
| ZARC-PL-004 | T-PL-004 / Review | DTS and reviewed schematic not supplied; no pinmux or wiring duplication. |
| ZARC-PL-005 | T-PL-005 / Build | Existing manifest policy separation reviewed; independent variant demonstration open. |
| ZARC-PL-009 | T-PL-009 / Build | Supplied Kconfig feature/profile conflicts rejected; actual resolved DTS/native build reconciliation open. |
| ZARC-VER-023 | T-VER-023 / Gate test/Audit | Existing candidate selection executable retained; complete approved facts and all canonical scenarios remain open. |
| ZARC-ADOPT-036 | T-ADOPT-036 / Build/Test | Deterministic graph and existing generated header digest; independent actual product variants and calibration/policy inputs open. |
| ZARC-SYS-018 | T-SYS-018 / Build/Audit | Candidate graph generated and conflict-tested; complete typed ports, deployment units and actual native binding open. |
| ZARC-VER-024 | T-VER-024 / Audit/Test | Exact projection checked; admitted visualization and documentation generation/checks remain open. |

All 14 C01 requirements remain open. The test suite covers deterministic projection of four candidate profiles, invalid dependencies, duplicate service/resource identities, unknown features, memory allocation boundary, Kconfig contradictions and tampered graphs. Synthetic Kconfig is not a native build. Exact Z12 acceptance is unchanged.

## Entry, risks and review

MAN.3: WP01-U01 isolated engineering experiment only, owner role Platform/Verification; staffing and accountable approval OPEN. SWE.3 design and SWE.4 regression measures, SUP.8 baseline integrity, SUP.9 gap tracking, SUP.10 no normative changes. Before admitted implementation: approve C01 scope and reviewer (A01/A07), resolve exact native graph and typed ports (A02), approved selection facts (A03), allocate timing/resources and lifecycle/authority (A04–A06) for affected product scope. Test results cannot close gates alone.

Mission review: openness/vendor neutrality, native independence and scope fidelity supported by reuse of public existing tooling and unchanged runtime. Determinism of projection testable; actual local timing/reliability OPEN. Visibility improved for declared facts; actual identities/authorization OPEN. Interoperability/evolution require concrete ports and deployment evidence; OPEN. Safety/security/product assurance OPEN. Optional AI unchanged, no runtime dependency. Lifecycle savings unmeasured; OPEN. No independent assessment.

No accepted code/test trace change; report actual CI separately in PR. Do not merge into the architecture review branch before applicable approval.

## Repository-wide review inventory

The [source inventory generator](../../tools/wp01_source_inventory.py) enumerates every tracked engineering path under src/include/host/platform/interfaces/apps/tools/tests/config and root build inputs where present, from exact HEAD blob identities. It links each path to its existing candidate catalog references, and explicitly leaves behavioral review OPEN for every path. This records omissions for follow-up without inventing new primary requirements or treating a file name as an implementation trace. CI archives the inventory alongside the graph projections. The graph API returns detached data so later consumers cannot mutate the input manifest by editing a projected field; regression test verifies that behavior.

## WP01-U02 — I17 typed component metadata

[Validator](../../tools/wp01_components.py) and [benign fixtures](../../tests/fixtures/wp01/) exercise placement-independent descriptor metadata separately from host fixture allocation. Required fields include component/release and interface versions, typed ports with interaction, initial validity, delivery and lifetime, runnable trigger and timing/stack declarations, resource budgets, lifecycle, dependencies, criticality/failure/state schema, maintainer and package build/license/conformance references. The restricted schema accepts copied uint16/bool samples or counted events, periodic runnables and the explicit benign/unavailable disposition only. Exact matching port and dependency versions are conservative: no implicit compatibility or automatic adapter. All required inputs bind once; cycles in startup dependencies fail, while data-flow edges are distinguished. Declared aggregate RAM/flash/queue budgets and stack sums are checked without calling arithmetic measurement. Result is deterministic metadata compatibility only. This is an isolated schema experiment, not an alternative product manifest, executable component build, independent author exchange, runtime port semantics or native admission. No product descriptor acceptance inferred from nonempty provenance strings. Frozen Z12 SYS-011, SYS-017, SVC-002, PL-003 and SUP-018 remain open. Integrate with the existing native manifest authority only after allocation/schema/ownership review.

### I17 candidate descriptor schema

**OBSERVED_IMPLEMENTATION:** [descriptor validation](../../tools/wp01_components.py#L61-L110) requires exactly the following schema-1 fields. Unknown or missing fields fail closed; this strictness is an experiment policy, not a claim that future product schemas must forbid extensions.

| Record | Required fields |
|---|---|
| Component | `schema`, `id`, `release`, `interface_release`, `maintainer`, `license`, `build_ref`, `conformance_ref`, `ports`, `runnables`, `resources`, `lifecycle`, `dependencies`, `criticality`, `failure`, `state_schema`. |
| Port | `id`, `direction`, `type`, `unit`, `version`, `version_evolution`, `interaction`, `initial_validity`, `delivery`, `lifetime`, `required`. |
| Runnable | `id`, `trigger`, `period_us`, `deadline_us`, `execution_us`, `blocking_us`, `jitter_us`, `stack_bytes`, `priority`, `miss`. |
| Resources | `ram_bytes`, `flash_bytes`, `queue_slots`. |
| Dependency | `id`, `interface_release`. |
| Allocation | `schema`, `placement`, `budgets`, `bindings`. |
| Binding | `producer`, `output`, `consumer`, `input`. |

| Constraint | Exact candidate rule |
|---|---|
| Identity/version/text | Identity is lowercase `[a-z][a-z0-9_]{0,63}`; versions are three nonnegative decimal components with at most nine digits each and no leading zero except zero; required provenance text is 1–256 characters after trim. |
| Collections | At most 64 components, ports, runnables or dependencies per named collection; 1–64 packages; at most 4,096 bindings; duplicate IDs fail. |
| Component disposition | `criticality=benign_fixture`, `failure=unavailable`, lifecycle exactly `initialize`, `start`, `quiesce`, `stop`. |
| Port domain | Direction `in`/`out`; type `uint16`/`bool`; unit `count`/`boolean`; interaction `sample`/`event`; initial validity `unknown`; delivery `latest`/`counted`; lifetime `copied`; evolution `exact_only`. Only inputs may be required. |
| Runnable domain | Trigger `periodic`; miss disposition `unavailable`; positive period/deadline/execution/stack; nonnegative blocking/jitter/priority; priority at most 255; deadline no greater than period; execution + blocking + jitter no greater than deadline. |
| Numeric domain | Declared allocations are true integers, not Booleans, in `0..2^32-1`; required timing/stack values are positive while blocking, jitter, priority and resource totals may be zero. |
| Resource arithmetic | Sum of runnable stacks cannot exceed component RAM; each aggregate RAM/flash/queue sum cannot exceed allocation budget. This checks declarations only. |
| Startup dependencies | Every dependency resolves to a package with exactly matching `interface_release`; self-dependency and cycles fail; deterministic ready-set ordering is used. |
| Port binding | Producer output and consumer input must resolve with matching direction and exact type, unit, version, evolution, interaction, initial validity, delivery and lifetime; each input has at most one producer; every required input is bound. |

### I17 composition result and failure semantics

**OBSERVED_IMPLEMENTATION:** [composition](../../tools/wp01_components.py#L113-L168) returns schema `1`, status `METADATA_COMPATIBLE_CANDIDATE_NOT_ADMITTED`, the logical baseline, per-component canonical SHA-256 fingerprints, deterministic startup order, sorted bindings, declared RAM/flash/queue totals, allocation fingerprint and four unresolved categories: actual provenance/conformance, native placement/HSI, actual timing/memory/isolation/lifecycle behavior, and accountable approval.

Execution is validate descriptors -> validate allocation and aggregate declarations -> resolve/order startup dependencies -> resolve exact typed bindings -> require all mandatory inputs -> serialize deterministic result. Data-flow bindings do not become startup prerequisites. A duplicate identity, missing or incompatible dependency, cycle, implicit version compatibility, direction/type/unit/delivery mismatch, unbound or multiply bound input, unsupported placement/lifecycle/trigger, missing provenance field, Boolean-as-integer allocation or exceeded declared budget rejects the whole composition with nonzero diagnostic; there is no partial compatible subset.

**PROPOSED_DESIGN:** an approved I17 contract may add explicitly governed schema evolution and reviewed adapters, but only through a successor version with compatibility evidence. The candidate's exact-only policy remains the safe default until such authority exists. Nonempty maintainer, license, build or conformance strings are declarations, not authenticated supplier identity, signed provenance, accepted conformance or permission to deploy.

**OPEN_EXTERNAL:** product criticality classes, failure containment, state-schema contents, placement/HSI rules, execution and stack budgets, queue semantics, independent package provenance, native lifecycle binding and accountable ownership require configuration review. The fixture's 64-component/4,096-binding limits and benign types are not approved product limits.

### Compiled package-exchange fixture

The candidate schema additionally records explicit units and an exact-only version evolution rule. The public laboratory header and separate source/view/replacement C17 translation units exercise the same benign scalar sample contract. Unit verification compiles the unchanged consumer and both source alternatives into separate objects, builds standalone and two-component executables, and runs every uint16 input including saturation, unknown initial validity and refused null destination. The consumer object is reused byte-identically in both compositions. This is actual host compilation and execution of same-author test packages, not independent supplier authorship, a native Zephyr integration, an approved wire/ABI or full SYS-011/SYS-017/SUP-018 acceptance. The experiment has no physical device, runtime service or actuation.

### Isolated zone topology declaration (SYS-014)

The [graph tool](../../tools/wp01_graph.py) supports an independent schema-1 native-simulator topology record via `--topology`. The [regression fixtures](../../tests/wp01_graph_test.py) check bounded declared controller identities, endpoint and exclusive-resource ownership, power-domain dependency order, mandatory endpoint membership, read-only route consistency and wake-source allocation. Unknown controllers/domains/routes, duplicate resources, cycles and incomplete wake-state coverage are rejected. The result hashes the declared record and explicitly does not assert admission or actual wiring verification. This is a separate engineering fixture, not a second hardware configuration authority. The actual approved target wiring, native resource bindings, complete mandatory endpoint inventory, concurrent behavior and physical evidence remain OPEN.

### Isolated ownership, processor and perception traffic declarations

The [graph contract fixtures](../../tools/wp01_graph.py) and [boundary tests](../../tests/wp01_graph_test.py) cover SYS-015, NET-003 and ADOPT-023. Two declared peers must provide fresh, valid, synchronized observations with matching boot epochs, common generation and the same observed owner; ambiguity, restart, partition or unavailable observations return non-actuating unknown. This does not arbitrate, lease or transfer actual ownership.

The processor fixture checks exact declared boot-image identities, dependency order, disjoint private/DMA regions, owner initialization declarations and separate observed initialized/image state. Missing or incompatible observations remain unresolved. The traffic fixture excludes raw perception from constrained controllers and reserves local capacity before bounded supervision traffic in one declared accounting window. Neither fixture reads hardware, performs DMA initialization or measures execution/interference. Actual provider/SoC facts, authority and allocation review, independent interoperability, physical behavior and admission remain OPEN.
