# WP01 — build-time composition detailed design and engineering experiment

Copyright (c) 2026 Susmith Manalil Radhakrishnan. SPDX-License-Identifier: MIT.

Scope: C01, I04/I11/I17; companion-first benign native simulator, with candidate regression projections for E/Z/I. Authority: [requirements-v1.0.0](https://github.com/susmithmrm/ZARC/releases/tag/requirements-v1.0.0) and [architecture-v1.0.0](https://github.com/susmithmrm/ZARC/releases/tag/architecture-v1.0.0). Both tags and controlled work products remain unchanged. This subordinate SWE.3 design/engineering experiment is not an admitted product work package; configuration A01–A07 remain OPEN/BLOCKED. No requirement or implementation acceptance is asserted.

## Retained source assessment

| Source | Reuse decision / gap |
|---|---|
| `tools/target_manifest.py` | Reuse validate, generate and reconcile_kconfig; existing fixture-specific limits, hard-coded profile service sets, no full typed component/port graph. |
| `include/zarc/composition.h`, `src/composition.c` | Existing static dependency order and per-service admission are useful. Fixed 16/8 capacities, callback-only descriptor, incomplete D09 state vocabulary and approval of concrete bounds remain gaps. Do not rewrite in this experiment. |
| `platform/zephyr/runtime/CMakeLists.txt`, `Kconfig` | Existing native generator hook; manifest generation does not yet reconcile resolved Kconfig/DTS in that hook. Several optional facilities are linked unconditionally. No feature-off proof. |
| `config/targets/native-sim-companion.json` | All four fixture services marked required; aggregate fixture readiness is not independent local authority. Preserve as declared, not target design. |
| `tools/architecture_selection.py` | Reuse the existing candidate-only applicability logic; do not duplicate its rules or allow per-requirement toggles. |
| `docs/realization/companion-admission.json` | Existing source-bound evidence and timing/queue gaps remain authoritative for this candidate review. |

This is targeted source inspection, not exhaustive implementation-line acceptance. The entire 28-area candidate path inventory remains in the frozen catalog; later work packages require actual behavior review, not an inferred pass.

## Detailed unit design

Unit WP01-U01: `tools/wp01_graph.py`. Off-target only; no embedded RAM, flash, scheduler, HAL or native API changes. Input is existing schema/API 1 candidate manifest, optionally a supplied Kconfig file. Output is a deterministic UTF-8 JSON graph, or nonzero failure with diagnostic. Input JSON duplicate keys rejected; known fixture capabilities required, existing validator owns dependency/capacity checks. Project service nodes, startup dependency edges and phase ownership without changing their meaning; check supported run owner and retain required-service set. Include canonical input fingerprint and existing generated header SHA256. Optional Kconfig must match profile and the existing feature reconciliation; supplied file is not authenticated build evidence. DTS, configured/built/deployed/observed identities, typed component/port contracts and deployment units explicitly unresolved. No second wiring database; do not infer physical authority or package approval. `--check` compares exact canonical projection and rejects divergent edges/ownership; no implicit updates.

Execution: parse -> validate -> native consistency if supplied -> project -> serialize/compare -> exit. No network, hardware or runtime side effects; only explicitly requested output file. Offline Python standard library plus existing validator. Complexity inherits existing small fixture DAG; this is engineering tool, not a bounded MCU execution path. Unknown required facts stay unresolved. Production tool validation, input scale limits, exact schema/ABI, independent package substitution, approved graph scope and evidence are subsequent review items.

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

### Compiled package-exchange fixture

The candidate schema additionally records explicit units and an exact-only version evolution rule. The public laboratory header and separate source/view/replacement C17 translation units exercise the same benign scalar sample contract. Unit verification compiles the unchanged consumer and both source alternatives into separate objects, builds standalone and two-component executables, and runs every uint16 input including saturation, unknown initial validity and refused null destination. The consumer object is reused byte-identically in both compositions. This is actual host compilation and execution of same-author test packages, not independent supplier authorship, a native Zephyr integration, an approved wire/ABI or full SYS-011/SYS-017/SUP-018 acceptance. The experiment has no physical device, runtime service or actuation.
