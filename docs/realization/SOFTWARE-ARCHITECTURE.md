# ZARC software architecture realization — SWE.2

Copyright (c) 2026 Susmith Manalil Radhakrishnan. SPDX-License-Identifier: MIT.

**Work package:** SWA-001 | **Status:** logical design frozen for internal reference on publication of architecture-v1.0.0; exact configuration admission and independent agreement OPEN. See [logical baseline decision](LOGICAL-BASELINE.md).
**Baseline:** [requirements-v1.0.0](https://github.com/susmithmrm/ZARC/releases/tag/requirements-v1.0.0). **Source inspection:** 6268a18f172c33de55d524de5bfb6a4590cb4989.
**Authority:** [Z12](../architecture/12-Requirements-Verification.csv), Z02–Z10 and [baseline policy](../architecture/BASELINE.md). This work product realizes, but does not extend, the frozen specification. The [development allocation](../architecture/realization/17-Development-Allocation.csv) is the single row-level planning trace. [Component catalog](component-catalog.json) and [interface catalog](interface-catalog.json) define proposed responsibility and contracts. Component IDs are architecture IDs, not new requirements. No application source change or acceptance is asserted. Exact interface schemas, product budgets and HSI approval remain work to complete before affected implementation/admission.

## 1. Stakeholder and process scope

Follow [AGENTS.md](../../AGENTS.md), Automotive SPICE 4.1 and its cybersecurity extension as allocated. This increment addresses SWE.1 allocation clarification, SWE.2 static/dynamic design and analysis, SYS.3 consistency, SUP.8 configuration, SUP.9 problem identification, SUP.10 change control, MAN.3 planning, MAN.5 risks, SUP.1 review and VER-019 AI-assisted artifact controls. The official [VDA publication](https://vda-qmc.de/en/automotive-spice/automotive-spice-veroeffentlichungen/) is the reference; licensed guidelines and independent process assessment are still open. SWE.3–6 and SYS.4–5 are subsequent implementation and verification, not closed here.

The mission is exactly the [project mission](../architecture/01-Executive-Strategy.md#mission). Optimize lifetime cost by reuse and replaceable providers, not through relaxed safety, cybersecurity, reliability, resource or timing constraints. Support current conventional ECUs and future zonal/centralized vehicles through the same portable contracts; sector/AI/host capabilities are selected, not mandatory.

## 2. Static architecture and placement

```mermaid
flowchart TD
  B["C01: native build composition and graph"] --> A["C02: local domain and authority"]
  B --> L["C05/C06: lifecycle and supervision"]
  B --> O["C08: authorized local observation"]
  A --> N["C04: native devices / owned resources"]
  L --> A
  A --> O
  L --> O
  N --> O
  T["C12/C13/C14: selected semantic links and protocol adapters"] --> A
  T --> O
  H["C16/C18: optional host and fleet"] --> T
  M["C15: selected deployment activation"] --> L
  D["C07/C09/C10/C11: selected domain services"] --> A
  AI["C19: optional bounded advisory"] --> A
  E["C21/C22/C23/C24/C25: engineering and evidence"] -. build and inspect .-> B
  X["C20/C26/C27/C28: physical and external responsibilities"] -. allocated facts and review .-> E
  R["C03: Zephyr native execution and budgets"] -. execution allocation .-> A
  P["C17: authorization and data policy"] -. scoped decisions .-> T
  P -. scoped visibility .-> O
```

Arrows are logical interactions, not mandatory dependencies. Actual dependency edges are resolved from selected typed ports and native bindings. Local authority, supervision and authorized visibility must not depend on communication, storage, AI or host services unless the approved allocation explicitly requires a particular local dependency. C01 is a build tool, never a mandatory embedded interpreter. C20–C28 include external/engineering responsibilities, not an instruction to add 28 runtime services.

| Profile | Default realization direction | Additional selected scope |
|---|---|---|
| E standalone | Static single-image native control and local authorized observation; no remote dependency | Conventional CAN/CAN FD/LIN, sensors, actuation, optional local advisory, only where allocated |
| C companion | Same domain logic with approved semantic link, separate link and controller epochs | UART or other admitted provider, host broker, bounded guest readiness |
| Z zone | Same local owner model per allocated endpoint, graph-derived topology and independent failure domains | Network traffic classes, power and wake, selected routing/legacy networks and redundant paths |
| I real-time island | Same portable contracts in independently allocated RT domain, native ownership and isolation | Selected IPC, shared memory, multi-image/guest allocation, accelerator; actual SoC ownership and HSI evidence |

Minimal image: native kernel and drivers needed for its function, selected portable domain behavior, ownership/readiness/progress, bounded observation descriptors and deployment identity. Include selected services by build dependency, not a global mandatory registry of all features. Whole-image static linking is the default; component versioning is independent of activation granularity. Optional exclusive code/data exclusion must be checked by linker/map and binary inspection, not a runtime flag.

## 3. Component boundaries and dependency rules

The catalog defines 28 primary responsibility areas and their candidate source paths and verification design. C01 resolves the build; C02 owns local behavior; C03 is the native execution allocation, not a scheduler. C04 owns device access; C05 owns service transitions; C06 owns progress supervision. C07–C11 are selected local services and observation. C12–C14 are optional communication boundaries; C15–C19 are selected lifecycle, host, authority and AI providers. C17 access policy applies to local observation even without network. C20–C28 are primarily engineering, evidence and accountable external program work.

Dependency direction: portable domain contracts do not import RTOS, native driver, host or supplier-private headers. Native integration calls portable behavior and owns device handles. Protocol codecs and adapters depend on typed contracts, never expose device handles or directly bypass local owner. Host/fleet use admitted interfaces; no embedded dependency on host implementation. Build and evidence tools consume public manifests and actual artifacts; they do not affect target scheduling. Observation copies owner state through bounded transfer; no observation-to-control synchronous wait. Maintenance changes lifecycle only via approved policy. No cyclic required startup dependency, hidden cross-component global state or implicit ownership. A graph edge declares required/optional, port version, interaction semantics, ownership and applicable resource allocation; failure to resolve blocks the affected build.

Generated tables and package metadata are projections from native resolved configuration and controlled product inputs. Maintain one source of truth per fact: DTS/pinctrl for hardware binding, Kconfig/CMake/sysbuild for resolved build choices, approved product policy for behavior/limits, package descriptor for interface/owner/version, evidence for observed/deployed identity. Cross-check contradictions; no secondary native hardware database. Keep tooling off the controller.

## 4. Interface control

The [18 interface families](interface-catalog.json) identify direction/authority, participants, data, timing/lifetime semantics, failure and verification. For each concrete selected port, freeze its version, direction, interaction type, value type/unit/range, initial quality, ownership, delivery/ordering, maximum encoded length, buffer lifetime, timebase and validity, timeout/error, caller eligibility, concurrency and compatibility before implementation. Use explicit serialization and golden vectors for external boundaries, never native struct layout on wire. Contract errors cannot create a physical effect. No claim that existing C structs are the final ABI.

Latest-value ports use explicit coalescing and generation; event ports count occurrences or report loss; request/result ports reserve bounded capacity, track admitted request identity and retain terminal results only for allocated scope. Local and remote placement use the same domain semantics; transport and timing evidence differ. Every graph object maps to authorized observation or explicit limitation. Data classified as protected or unavailable stays distinct from valid state. For selected external formats pin lawful version and independent peer fixtures; retain unsupported mappings explicitly.

## 5. Dynamic architecture

### Startup and recovery

```mermaid
sequenceDiagram
 participant B as Native boot
 participant L as C05 lifecycle
 participant D as C04 device owner
 participant A as C02 local authority
 participant O as C08 observation
 B->>L: Actual boot and resolved identity
 L->>D: Initialize allocated resources
 D-->>L: Readiness or failure
 alt Mandatory dependencies valid
 L->>A: Start with allocated initial state
 A-->>O: Actual feedback quality and readiness
 else Failure or timeout
 L->>D: Reverse release acquired resources
 L-->>O: Failed / unavailable and reason
 end
```

On restart invalidate stale link/session and producer assumptions; revalidate retained schema, actual feedback and dependencies before enabling affected service. Independent functions remain eligible under their own policy. Optional providers may start later or remain unavailable. Shutdown/quiesce refuses new non-exempt requests, resolves owned work, releases buffers only after completion/synchronized cancellation, then persists or powers down within allocated bounds. Resume checks dependencies and fresh feedback; stopped services initialize anew. State transitions include owner, preconditions, completion deadline and failed disposition; never infer healthy from ready.

### Typed request, observed completion and lost communication

```mermaid
sequenceDiagram
 participant H as Authorized client
 participant T as C12 selected session
 participant A as C02 local owner
 participant D as C04 physical provider
 participant O as C08 observation
 H->>T: Typed intent and validity
 T->>A: Scoped admission and reserved slot
 alt Eligible
 A-->>T: Accepted pending
 A->>D: Owned effect token
 D-->>A: Independent feedback or unavailable
 A-->>O: Observed quality, epoch and result
 O-->>T: Snapshot/event or explicit gap
 T-->>H: Observed outcome or unknown
 else Invalid, busy or denied
 A-->>T: Refusal, no new effect
 T-->>H: Refusal
 end
```

Local operation does not wait for host response. Independent link states, producer epoch, principal and request identity are separate. An expired or incompatible operation cannot be admitted. A timeout with no confirmation remains unknown, including after cancellation. Reconnect requires new eligible session and coherent snapshot/event barrier; never replay stale intent automatically. Independent paths require explicit delivery/duplicate policy. The selected local owner remains the sole arbiter.

### Deployment, state migration and advisory

```mermaid
stateDiagram-v2
 [*] --> Active
 Active --> Staged: admitted compatible candidate
 Staged --> Trial: eligible activation
 Trial --> Active: verified health and actual identity
 Trial --> Recovery: failure / incompatibility
 Recovery --> Active: approved compatible recovery observed
 Recovery --> Unavailable: no admitted recovery
 Staged --> Active: approved discard
```

The illustrative state flow distinguishes recovery from successful activation; per-artifact state/boot mechanism comes from approved native/provider contracts. Preserve schema, interface and release version independently of applicable security epoch. No universal dynamic loader; whole image, supported multi-image, isolated module, data-only and vendor replacement have different activation/recovery policies. Confirm actual running identity and state validity, never desired version. Multi-node coordinator is optional host responsibility and tracks offline/mixed-version nodes; local recovery remains independent.

AI uses an optional selected bounded job/advisory port. Model and preprocessing identity, quality, domain, age and uncertainty accompany advice; deterministic consumer owns all effects. Provider timeout, invalid input/output or overload follows approved fallback; no direct hardware authority or mandatory inference runtime. Independent AI evidence covers accuracy, resources, energy and model revision; no blanket safety claim.

## 6. Real-time execution and resource analysis

| Class | Native execution direction | Blocking and failure discipline |
|---|---|---|
| I0 acquisition | Native ISR/hardware trigger, minimal bounded data transfer | No storage, host wait or unbounded work; count occurrence or overflow |
| R1 local control | Allocated native thread or bounded owner dispatch | Only bounded local dependencies; missed deadline follows approved product policy |
| R2 supervision/policy | Native thread/work as allocated | Bounded progress checks; watchdog ownership; no global readiness shortcut |
| C3 communication | Native selected provider thread/IPC | Bounded queues, core reservations, backpressure and per-link lifecycle |
| O4 observation | Native bounded collection or local extraction | No critical-path wait; drop accounting, freshness and provenance |
| M5 maintenance | Native eligible-mode work | No uncontrolled flash/activation in critical path; bounded quiesce/recovery |
| AI | Selected isolated/budgeted native or host provider | Job/memory/energy/deadline bounds; advisory unavailable on failure |

For every selected context (including kernel and vendor callbacks), allocate trigger or minimum interarrival, priority, core, deadline, WCET estimate/assumption, blocking and jitter, stack/pool/queue and miss disposition; compare actual compiled and runtime inventory. No generic scheduler. For a preemptive fixed-priority allocation on a single core, use an appropriate response-time analysis with execution, bounded blocking, release jitter and higher-priority interference; separately account for ISR, DMA, cache/bus/flash/clock and frequency transitions. Multicore and non-preemptive allocations require their own justified analysis. Reject unbounded or unsupported assumptions. Observed maximum is not WCET.

Compute RAM from static sections, maximum allocated stacks, pools/queues, shared buffers, native overhead, reserved regions and headroom without double-counting; flash from actual mapped sections, boot/update partitions and reserved regions. Measure CPU/load, latency distributions, queue high-water and power/energy with instrumentation overhead and uncertainty; budget aggregate and individual isolation domain separately. For each queue use approved worst-case arrival/service and burst assumptions plus explicit overflow policy; no inferred lossless queue from work submission. Synchronize cancellation before reusing buffers, avoid remote or I/O waits under shared state locks, document lock order/priority-inversion treatment. Validate actual native observer context and event coalescing.

Only the G1-C-LAB companion reference inherits the frozen numerical thresholds: zero observed 10 ms deadline misses over the specified 24 h physical workload, 100 ms nominal UART acceptance/refusal, at least 20% RAM and flash headroom separately and strictly less than 80% nominal queue occupancy. Other product targets require approved workload and budgets. Existing simulator allocations are illustrative; no numerical product WCET, CPU, energy or memory fit is claimed. Missing target data and analysis block affected admission.

## 7. Architecture alternatives and reuse analysis

| Decision | Preferred direction | Rejected default and rationale | Evidence still needed |
|---|---|---|---|
| Execution | Native Zephyr plus portable domain logic | Parallel scheduler/HAL increases duplication, maintenance and interference | Actual dependency and runtime inventory, timing |
| Composition | Build-time typed ports and static selection | Universal dynamic plugin runtime consumes scarce resources and complicates assurance | Independent package swap, minimal binary exclusion |
| Visibility | Generated catalog and bounded owner snapshots | Mandatory cloud/dashboard or unrestricted memory access violates autonomy and access | Graph reconciliation, overhead and access review |
| Communication | Per-link native provider and typed semantic adapter | Monolithic mandatory protocol stack increases footprint and vendor coupling | Independent peers, selected physical networks |
| Update | Per-artifact deployment-unit policy | Universal hot update assumes unavailable isolation/loader and safe state transfer | Physical recovery, state compatibility and provider review |
| AI | Optional bounded advisory | Direct actuator control or compulsory inference violates local authority | Model/resource and fallback evidence |
| Variant management | Native inputs, deterministic resolver | Forked core or parallel hardware database undermines reuse | Two variants and target graph conflict tests |

Existing implementation suitability inspection (candidate only): `include/zarc/composition.h` exposes 16 services and eight dependencies with callbacks; it lacks full versioned typed ports, resource, state-schema and access descriptors. `include/zarc/controller.h` embeds one link and four endpoints; independent selected links and generated resource capacities must be realized and tested. `include/zarc/runtime.h` aggregates controller, diagnostics, update and observation state; `platform/zephyr/runtime/CMakeLists.txt` unconditionally adds several facilities, so optional exclusion needs binary proof and build refinement. `include/zarc/advisory.h` is bounded opaque storage, not a model or inference contract. `include/zarc/config_store.h` is a desktop storage model; native durability and interruption evidence remain open. `include/zarc/update.h` is an image decision model, not proof of arbitrary data/module activation or trust. `src/power.c` is readiness aggregation, not a rail sequencer. `tools/target_manifest.py` validates selected facts and budgets but full Z09 predicate/graph resolution and actual runtime inventory still need implementation. Host gateway currently offers scoped candidate behavior; independent adapter substitution and product security/guest scope remain unverified. Preserve useful native adapters and portable semantics; do not treat these observations as complete line-by-line implementation or acceptance audit.

## 8. Allocation, feasibility and open risks

Each component catalog entry now contains one requirement-specific realization review for every assigned ID, including design decisions and proposed scope. The [configuration analysis](CONFIGURATION-ANALYSIS.md) specifies a first benign interface slice, derived 101-expression selection model, conditional timing arithmetic and open admission gates. These refine the existing architecture, not the frozen requirements. The current owner/provider suspension invalidates the assumed timing model; no configuration is admitted on conditional arithmetic.

Each of 267 canonical IDs has exactly one primary responsibility in the catalog, including external duties, with original design reference, responsible role, acceptance and verification ID preserved in the development allocation. Cross-component obligations are checked through interfaces and configuration-specific integration. Structural coverage is not semantic proof. Use Z09 selection for each exact image/release/program/portfolio; no default applicability pass or invented N/A. Explicit portfolio obligations (PL-006, SUP-015/016/018, ADOPT-001/022/039/042/044/082) remain separate from image choices; all other scope decisions use canonical wording and reviewed product allocation. Missing hardware or stakeholder evidence never waives a requirement.

| Risk | Priority / responsible role | Control and open exit evidence |
|---|---|---|
| R01 composition/graph/predicate mismatch | High / System and Platform | Resolve native facts, conflicting fixture rejection, approved 101-expression semantics and independent component swap |
| R02 existing fixed capacities and shared ownership | High / RT and System | Per-config resource and per-link allocation; target timing and overload proof |
| R03 visibility affects critical execution | High / RT and Services | Bounded snapshots, explicit drops, trace on/off overhead and target timing |
| R04 activation and state compatibility | High / Assurance and Platform | Approved provider and recovery policy, physical interruption, actual identity |
| R05 optional protocol/AI code remains linked | High / Platform | Build selection and map proof; selected provider independent conformance |
| R06 target isolation, power and redundancy | High / Hardware and Assurance | Exact HSI, native protection and independent bench; no production claim |
| R07 product-specific timing/energy feasibility unknown | High / RT and Verification | Approved target workload, measured budgets and analysis |
| R08 unavailable external partner/standards evidence | High / Program | Accountable product/partner agreements, licensed review and independent assessment |
| R09 lifecycle economics unproven | Medium / Program | Equivalent scope comparison with negative/missing results and independent pilot |

These are current architecture risks, not historical reports. Residual acceptance, actual named assignees, estimated effort and dates require accountable project planning. No safety risk acceptance is inferred.

## 9. Integration and handoff plan

The [companion admission record](COMPANION-ADMISSION.md) evaluates the first candidate against A01–A07, retaining unresolved scope, resource and timing findings. No candidate is admitted on structural validation.

Follow the frozen Z00 sequence: companion-first benign non-safety reference, then independent smart-edge evaluation, then zonal and integrated RT. The edge minimum-core slice is a parallel analysis aid, not a change of implementation priority. All four profile design records, lifecycle transitions matching D09 and deployment class policies are in [reference design data](reference-design.json).

| Package | Dependency and entry | Exit and planned SWE.3–6 evidence |
|---|---|---|
| WP01 composition and applicability | Approved C01 contracts and native facts | Typed descriptors, resolver, graph, conflict fixtures; selected feature exclusion; C24 evidence schema |
| WP02 local execution and lifecycle | WP01 resolved minimum and approved benign resource budgets | C02–C06 core behavior, per-owner timing/queue invariants, independent service failure and native conformance |
| WP03 observability and local services | WP01 identities and WP02 owner/port contracts | C07–C11 catalogs, measurement, diagnostic and persistence contracts; bounded local extraction |
| WP04 selected link and host | WP02 local owner, WP03 observation and approved interface schema | C12–C14/C16–C18 typed peers, session isolation, host replacement, scoped admission |
| WP05 deployment and optional AI | WP01 deployment identities, WP02 lifecycle, WP03 state/visibility and approved providers | C15/C19 compatibility, activation and recovery, resource and advice evidence |
| WP06 engineering verification and portfolio | Begins with WP01; external access and physical approvals required for later cases | C20–C28 SDK, reproducible simulation/bench, evidence gate, external assurance/partner and cost proof |

WP03/WP04/WP05 can proceed in independently reviewable units once shared contracts are agreed; no independent implementation of duplicate core services. Work package estimates require actual team and target selection; do not invent them. Each unit follows AGENTS.md and SWE.3 detailed design, SWE.4 unit verification, SWE.5 component/integration and SWE.6 exact acceptance; system integration, validation and assurance remain separate. Record actual source/test allocation only after reviewing implementation and test behavior; keep existing acceptance trace OPEN.

## 10. SWE.2 review and mission gate

The [architecture consistency review](ARCHITECTURE-REVIEW.md) records cross-checks against the frozen documents and diagrams, corrected design inconsistencies and current implementation-phase risks. The reference design defines additional cross-profile contract instances and exact per-endpoint instantiation; no candidate wire limits are universal product limits.

| Practice | Current disposition |
|---|---|
| Static architecture (BP1) | Proposed component/placement and interface definitions; concrete resolved graphs and interface review open |
| Dynamic architecture (BP2) | Proposed modes, interactions, ownership, concurrency and failure behavior; configuration-specific runnable/transition analysis open |
| Technical analysis (BP3) | Alternatives and source suitability findings; quantitative feasibility, effort and physical analysis open |
| Consistency and trace (BP4) | Complete primary allocation; automated identity/link check; independent semantic consistency review open |
| Agreement and communication (BP5) | Submit work product for review; accountable and affected-party agreement not yet obtained |

Mission design check: openness/vendor neutrality through public contracts and native providers; determinism/reliability through owner and resource boundaries; safety/security through explicit external allocation and authorized paths; observability through local catalog and provenance; interoperability through selected typed adapters; evolution through deployment units and schema policies; architecture independence through native Zephyr; intelligent readiness through optional advice; cost through reuse and equivalent-scope comparison; scope fidelity through Z12 and selection. All ten are consistent in intended design, but feasibility/evidence and independent approval remain OPEN. No mission property is represented as verified from this proposal.

Exit for SWE.2: accountable review and agreement on static/dynamic design, detailed allocated interfaces, resource and timing analysis for first exact configuration, unresolved risk disposition, trace consistency and communication. Then admit only approved independent work packages into SWE.3. External portfolio obligations remain tracked, not hidden in an embedded build.
