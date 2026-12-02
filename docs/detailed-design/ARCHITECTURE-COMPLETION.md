# ZARC detailed architecture completion record

Copyright (c) 2026 Susmith Manalil Radhakrishnan. SPDX-License-Identifier: MIT.

**Status:** detailed architecture complete for review; configuration admission, implementation acceptance and independent agreement remain OPEN. **Inspection:** 29 November 2026, source commit `0fde5ffbd35000ed9e1688b465a5f30c4bfbbbfd`. **Authority:** [requirements-v1.0.0](https://github.com/zarc-labs/ZARC/releases/tag/requirements-v1.0.0), [architecture-v1.0.0](https://github.com/zarc-labs/ZARC/releases/tag/architecture-v1.0.0), [Z12](../architecture/12-Requirements-Verification.csv), [baseline policy](../architecture/BASELINE.md) and [AGENTS.md](../../AGENTS.md).

This record and its package documents are candidate SWE.2 supporting detailed-design analyses, with proposed SWE.3 unit/lifecycle semantics where explicitly labeled. They are not admitted SWE.3 work products. They do not replace Z12, move a released tag, close any of the 267 requirement records, admit a target, establish an approved ABI, or claim physical, safety, cybersecurity, regulatory, supplier or Automotive SPICE conformity.

## Maintainer sign-off and phase handoff

On 29 November 2026, Susmith Manalil Radhakrishnan, project maintainer, reviewed and accepted the logical architecture in `architecture-v1.0.0` (`0a43c27152f935461a81a45b8d492e35f2b7057c`) for internal development. The maintainer directed the project to proceed to detailed design, unit construction and verification planning under the frozen Z12 allocations.

Configuration admission remains open. A01–A07 retain the dispositions in this record, including evidence and independent review obligations. Proposed detailed design and exact configuration acceptance remain subject to their applicable gates.

## 1. Completion meaning and evidence classes

| Class | Meaning in this record | Admission effect |
|---|---|---|
| `OBSERVED_IMPLEMENTATION` | Fact read from pinned public headers/source and, where stated, an existing candidate test. | None; source presence and tests are not acceptance. |
| `PROPOSED_DESIGN` | Concrete semantic, state, ownership, resource or verification design submitted for review. | Requires A01–A07 disposition for affected scope. |
| `APPROVED_ALLOCATION` | Decision by the accountable product/configuration authority. | None is created here. |
| `OPEN_EXTERNAL` | OEM, vendor, physical target, independent review, qualification or measured evidence dependency. | Blocks the affected claim or gate. |

“Complete” means every frozen responsibility area and interface family has a substantive detailed-design home, every current public C function has an observed contract record, and static/dynamic behavior, ownership, errors, capacities, timing/resource treatment, trace and verification hooks are explicit. It does not mean the proposed design matches every current implementation detail; section 8 preserves those mismatches as OPEN deltas.

The machine-readable [completion model](architecture-completion.json) is a coverage and consistency record, not a second requirements register. The [validator](../verify_architecture_completion.py) derives requirement allocation from the frozen component catalog and checks exact primary/supporting package-document coverage, Git-attribute-aware source content identity, API inventory/schema/Markdown consistency, known references and unchanged acceptance state. These automated checks establish structural consistency only; semantic adequacy, behavioral coverage and independent review remain separate. The source observation pins the isolated test-only `platform/zephyr/architecture-probe/src/main.c` overlay and each explicitly reviewed successor to retained source files. For every successor, the historical blob must match both audited source revisions and the exact current blob is pinned; these successors remain candidate evidence and do not alter requirement acceptance. The validator rejects unlisted changes and overlaps with catalog allocations or the retained runtime build. The subsequent ADOPT-037 SDK example uses a separate exact eight-file candidate addition record: every added source-root path and blob is explicitly pinned, historical membership and identities remain unchanged, unlisted additions are rejected, and the sample is excluded from retained runtime and historical catalog/API allocations. The historical reviewed-file count is unchanged; the sample is not newly admitted product source.

**Editorial successor — 2026-12-01:** PR #77 introduced the canonical name Zephyr Automotive Real-Time Control (ZARC) in the live governance policy. Relative to `820c90c569817187224f26038ebf64f5e4f44a4f`, the only `AGENTS.md` content change is the added naming paragraph; prior blob `bb359154eff25850470a0fed762a84ca24bf0a14`, successor `4f422635a0c03dd149cd554b5540ac2e755ee4a8`. The architecture validator pins the exact successor and the regression checks the single insertion and refusal of an unexpected blob. Historical source and target identities, all other candidate pins, acceptance and admission are unchanged. This corrects the governance identity mismatch observed in PR #76 CI, not a new product or assurance decision.

## 2. Package map and requirement coverage

| Package | Responsibility areas | Z12 count | Detailed design |
|---|---|---:|---|
| WP01 | C01 configuration/composition | 14 | [WP01 composition](WP01-COMPOSITION.md) |
| WP02 | C02–C06 authority, execution, integration, lifecycle, supervision | 61 | [WP02 local authority](WP02-LOCAL-AUTHORITY.md), [execution evidence review](WP02-EXECUTION-REVIEW.md) |
| WP03 | C07–C11 sensing, observation, diagnostics, persistence, mode/power | 26 | [WP03 observability/services](WP03-OBSERVABILITY-SERVICES.md) |
| WP04 | C12–C14 and C16–C18 sessions, providers, adaptation, host, authority, fleet | 69 | [WP04 connectivity/host](WP04-CONNECTIVITY-HOST.md) |
| WP05 | C15 and C19 deployment/update and advisory AI | 25 | [WP05 deployment/advisory](WP05-DEPLOYMENT-ADVISORY.md) |
| WP06 | C20–C28 physical, SDK, simulation, publication, trace, measurement, assurance, suppliers, economics | 72 | [WP06 assurance/adoption](WP06-ASSURANCE-ADOPTION.md) |
| **Total** | **C01–C28, each assigned once** | **267** | All acceptance remains `NOT RUN` / `OPEN`. |

The package split follows dependency order, not a claim that 28 runtime services exist. C20–C28 are primarily engineering and accountable external responsibilities. WP01/WP02 own the native/local foundation; WP03–WP05 refine selected services and boundaries; WP06 controls evidence and portfolio claims.

## 3. Integrated static architecture

```mermaid
flowchart TD
  N["Native Zephyr / DTS / Kconfig / providers"] --> C01["C01 resolved composition"]
  C01 --> C02["C02 local authority"]
  C01 --> C05["C05 lifecycle"]
  C03["C03 execution and budgets"] --> C02
  C04["C04 device and isolation owner"] --> C02
  C06["C06 supervision"] --> C05
  C07["C07 sensing/calibration"] --> C02
  C08["C08 observation/catalog"] --> C17["C17 visibility policy"]
  C09["C09 diagnostics"] --> C08
  C10["C10 persistence/migration"] --> C05
  C11["C11 mode/power policy"] --> C05
  C12["C12 semantic sessions"] --> C02
  C13["C13 native link/IPC providers"] --> C12
  C14["C14 protocol/signal adaptation"] --> C12
  C16["C16 trusted host/guest"] --> C14
  C17 --> C12
  C18["C18 fleet/export"] --> C16
  C15["C15 deployment/update"] --> C05
  C15 --> C10
  C19["C19 optional advisory"] --> C02
  C23["C23 build/deployed identity"] --> C08
  C21["C21 SDK/package"] -. public contracts .-> C01
  C22["C22 simulation"] -. benign stimuli .-> C02
  C22 -. compared evidence .-> C25
  C24["C24 trace/change gate"] -. controls .-> C01
  C25["C25 measurement"] -. observes .-> C03
  C20["C20 physical reference"] -. facts .-> C04
  C26["C26 assurance allocation"] -. constraints .-> C02
  C27["C27 supplier governance"] -. packages .-> C01
  C28["C28 adoption economics"] -. equivalent scope .-> C24
```

Arrows show logical ownership or information flow, not unconditional startup dependencies. Required edges, typed versions, capacities and placement come from the approved resolved graph. Portable domain logic never imports host, RTOS or supplier-private headers. Local authority does not require host, cloud, storage, AI or observation export unless an approved allocation explicitly says so. Current runtime observation coupling is recorded as D01 rather than drawn away.

## 4. Interface ownership and contract layers

Every I01–I18 family has a primary package and supporting packages in the completion model. The contract is deliberately layered:

1. **Observed C ABI:** exact current declarations, types, return/error behavior, caller context and lifetime in [OBSERVED-API-BASELINE.md](OBSERVED-API-BASELINE.md) and [observed-api-baseline.json](observed-api-baseline.json).
2. **Observed wire/provider encoding:** only where current source establishes it, such as the 32-byte little-endian ZARC frame, calibration record and journals. Native struct layout is never promoted to an external wire ABI.
3. **Proposed semantic contract:** P01–P09/R01–R09 and package-level field, ordering, validity, duplicate, overflow, cancellation and compatibility rules.
4. **Approved allocation:** exact versions, numeric product limits, timing, security epoch and target/provider binding; currently OPEN unless a frozen approved source states otherwise.

| Interface group | Primary design home | Required contract treatment |
|---|---|---|
| I01–I03 | WP04 / WP03 / WP03 | Typed intent, sample/effect and read-only observation remain distinct; accepted is not completed. |
| I04–I06 | WP01 / WP02 / WP02 | Native runnable/budget, lifecycle and progress records carry units, epoch, ownership and failure disposition. |
| I07–I09 | WP03 / WP03 / WP04 | Persistence/calibration, diagnostics and mode/readiness require explicit authorization, durability and fallback boundaries. |
| I10–I12 | WP04 / WP01 / WP06 | Provider transfer, native hardware facts and engineering export require bounded ownership, provenance and visibility. |
| I13–I15 | WP05 / WP04 / WP05 | Deployment identity/recovery and advisory jobs require actual identity, compatibility and deterministic fallback. |
| I16–I18 | WP06 / WP01 / WP06 | Evidence, supplier package and assurance records are off-target controlled work products, not embedded services. |

For every selected port, implementation must bind schema/version, direction, interaction, typed value/unit/range, initial quality, ordering, maximum encoded length, buffer lifetime, timebase/validity, timeout/error, caller eligibility, concurrency and compatibility before admission. Unsupported mandatory values, unknown identity, stale data and unavailable/protected state remain distinct. Golden vectors are required at serialization boundaries.

## 5. Integrated dynamic behavior

### 5.1 Startup, readiness and recovery

```mermaid
sequenceDiagram
  participant B as Native boot
  participant C as C01/C05 composition/lifecycle
  participant D as C04 native providers
  participant A as C02 local authority
  participant O as C08 observation
  B->>C: Boot epoch and resolved configuration identity
  C->>D: Initialize acquired resources in dependency order
  D-->>C: Ready, degraded or failed
  C->>A: Start only with mandatory dependencies valid
  A->>D: Bounded owned effect if eligible
  D-->>A: Independent sample/feedback
  A-->>O: Actual state, quality, generation and readiness
  C-->>O: Lifecycle and deployment identity
  Note over C,O: Reset creates a new producer epoch; stale sessions and readiness are revoked.
```

**PROPOSED_DESIGN:** failed initialization releases only acquired resources in reverse order. The inspected composition implementation cleans only the affected service on init/start failure; full cross-service rollback remains proposed. Optional-service failure does not automatically remove independent local authority. READY requires mandatory dependencies and fresh feedback; registration, heartbeat or service-process availability alone is insufficient. Quiesce closes non-exempt admission, resolves or synchronously cancels owned work, and only then releases storage. Resume revalidates dependencies, epoch and fresh ordered feedback.

### 5.2 Request, outcome and communication loss

```mermaid
sequenceDiagram
  participant H as Authorized client/broker
  participant S as C12 session and C17 policy
  participant A as C02 local owner
  participant P as C04/C13 provider
  participant O as C08 observation
  H->>S: Typed intent, principal reference, age and validity
  S->>A: Scoped admission with reserved effect identity
  alt Eligible
    A-->>S: ACCEPTED, pending
    A->>P: Owned effect token and exclusive deadline
    P-->>A: Completion/removal proof and independent feedback
    A-->>O: Observed result or explicit unavailable/unknown
    O-->>S: Snapshot/event barrier
    S-->>H: COMPLETED only after observed confirmation
  else Refused
    S-->>H: DENIED/BUSY/CONFLICT/INVALID/EXPIRED/INCOMPATIBLE
  else Lost confirmation
    S-->>H: UNKNOWN_OUTCOME; no automatic replay
  end
```

Boot identity, link/session identity, principal, request ID and effect token are separate. An accepted request retains its identity until the synchronized provider proves no future execution. Reconnect or session renewal retires old retention only under explicit policy and requires a fresh coherent snapshot/event barrier. Link loss invalidates affected remote assumptions, not independent local time progression or feedback.

### 5.3 Observation, diagnostics and persistence

Owner snapshots are bounded and read-only. Latest-value paths coalesce explicitly and count loss; event paths expose sequence gaps and overwrite. A gap invalidates the affected cache until reconciliation. Diagnostic saturation is explicit, with no silent eviction; critical overflow remains latched until owning maintenance policy resets or replaces the journal.

Persistence separates staging from committed selection. Commit markers and update confirmation have defined ordering, but CRC detects corruption only. Authorization, trusted signing, anti-rollback, atomic physical media, endurance and power-loss recovery require approved providers and exact-target evidence. Migration is an explicit reviewed mapping, never an implicit default.

### 5.4 Deployment and optional advice

Deployment policy is per artifact: whole image, multi-image, isolated module, data unit or vendor service replacement. INTENDED, CONFIGURED, BUILT, DEPLOYED and OBSERVED identities never collapse into one “installed version.” Trial and recovery use actual verified running identity and compatible state. No universal loader or hot-update assumption exists.

Advisory AI is optional, bounded and non-authoritative. Current implementation is opaque byte storage only. A selected provider must expose model/provider/schema identity, input quality/age, job token, output timestamp/uncertainty/validity and resource bounds; invalid, expired, unavailable or low-confidence advice cannot directly create a physical effect.

## 6. Ownership, concurrency and lifetime rules

| Object class | Owner and caller context | Lifetime rule |
|---|---|---|
| Portable domain/controller/runtime | One serialized owner; public APIs are not generally thread-safe or reentrant. | Caller retains object storage; no hidden dynamic allocation. |
| Composition descriptors | C01/C05 sole owner; descriptor copied, context borrowed. | Context remains valid through release; observed init/start cleans only the affected service, while full cross-service reverse rollback is proposed. |
| Samples and effects | C04 provider to C02/C07 owner; effect token owned by controller. | Copy or explicitly transfer; never reuse before synchronized completion/removal proof. |
| Link/session requests | Trusted transport/policy adapter and C12 owner. | Admitted entries retained under bounded policy; renewal cannot erase unresolved work. |
| Observations/diagnostics | Same owner as controller or explicitly serialized collector. | Bounded history/journal; overwrite, coalescing and saturation are visible. |
| Config/update journals | C10/C15 maintenance owner in eligible mode. | Stage and commit are separate; caller owns authorization and durable provider. |
| Advisory storage/jobs | C19 selected provider and deterministic consumer. | Caller-owned bounded storage; output validity and job completion explicit. |
| Host/fleet/evidence | Trusted host or off-target engineering process. | No embedded dependency; secrets and protected data remain in authorized storage. |

Native locks, ISR/DMA context, MPU/MMU isolation, priority inheritance, shared-memory coherency and cross-core lifetime are configuration-dependent. They must be allocated and verified; they are not inferred from portable single-owner types.

## 7. Capacity, timing and resource treatment

Observed constants are implementation facts, not approved budgets: four controller endpoints; 16 composition services and eight dependencies per service; 16 retained link requests; 32-byte frame header, 256-byte payload and 288-byte stream buffer; four core/two bulk traffic frames; four current observations and eight retained events; 16 health entries and 16 diagnostic records; two 149-byte config slots; 1,180-byte diagnostic journal; 53-byte calibration record; and 77-byte update-journal payload.

Do not sum unlike queues or infer target RAM/flash fit from object constants. Each selected native context, including ISR, kernel, worker and vendor callback, requires trigger/minimum interarrival, priority/affinity, deadline, execution/blocking/jitter bounds, stack/pool/queue allocation and miss disposition. Response-time analysis must match actual suspension, interference and execution assumptions. The provider fixture's possible two 4 ms waits invalidate the current no-self-suspension model.

Measurement records require exact workload, timebase, units, fixture, raw evidence, uncertainty and trace-on/off overhead. Observed maxima are not WCET. Startup, CPU, stack high-water, static RAM, flash, queue occupancy, energy and headroom remain A05 evidence on the exact target.

## 8. Open implementation/design deltas

The completion model contains the authoritative 15-item register. The highest-impact items are:

| Delta | Observed condition | Required disposition |
|---|---|---|
| D01 | Runtime observation synchronization can gate startup/admission/release. | Prove failure containment without weakening mandatory readiness. |
| D02 | Composition state enum and combined init/start do not realize the proposed lifecycle state model. | Approve state/transition mapping and deadlines. |
| D03–D05 | MODE lacks dispatch; SUBSCRIBE is one snapshot; historical HELLO hardcoded 1.0. | D05 candidate uses existing connect constants; compatibility policy and mode/subscription contracts remain OPEN. |
| D06–D07 | Observation metadata and runtime resource metrics are incomplete. | Approve versioned catalog/visibility and measurement schema. |
| D08–D09 | Descriptor metadata and universal time/wrap rules are incomplete. | Review native descriptor and per-contract clock contracts. |
| D10 | Native fixture self-suspends. | Bound/replace handoff and repeat timing analysis. |
| D11–D12 | Journals are not authenticated physical durability; advisory is not inference. | Approve storage/security/update and ML provider contracts. |
| D13–D15 | Fixed capacities, unproven physical/fleet scope and incomplete resolved identity graph. | Resolve exact configuration, artifacts, targets and independent evidence. |

No delta is silently converted into a feature claim. A source or public-header change invalidates the pinned observation and requires re-review of affected contracts.

### 8.1 Consolidated deep-review findings

The [completion model](architecture-completion.json) carries the authoritative RF01–RF14 register. `CORRECTED_IN_RECORD` means only that the architecture/API record was wrong and has been corrected; it is not source acceptance. Every `OPEN` source item remains an admission blocker for the affected gates.

| ID | Severity / state | Verified finding | Required disposition |
|---|---|---|---|
| RF01 | HIGH / OPEN | Batch success does not imply sample acceptance, freshness or health; rejected/FAULT samples can accompany `true`. | Define failure/validity policy and vectors before admission. |
| RF02 | HIGH / OPEN | Historical request-status scope inconsistency. | Candidate successor enforces the scope callback consistently; independent authorization review and admission remain OPEN. |
| RF03 | HIGH / OPEN | In the final connected, matching-session data-operation branch, wire dispatch refreshes/mutates runtime before operation, length and scope rejection; HELLO and same-principal stale-session status paths bypass full refresh. | Approve branch-specific ordering or validate/authorize before mutating refresh. |
| RF04 | HIGH / OPEN | Later desired-valued feedback can complete pending work without immutable effect-token causality. | Specify and verify token-correlated completion/removal. |
| RF05 | HIGH / OPEN | Session renewal can retire expired/unknown ledger entries without provider-ownership reconciliation. | Prove no future execution before retention is erased. |
| RF06 | HIGH / OPEN | Historical runtime ignored aggregate composition-start failure. | Candidate successor rejects required startup failure and releases acquired services; optional independence is retained. Callback timing, provider conformance and admission remain open. |
| RF07 | MEDIUM / OPEN | Runtime release clears effect ownership before a later health refresh can fail. | Define atomic ownership/failure disposition and rollback boundary. |
| RF08 | MEDIUM / OPEN | An invalid snapshot cache accepts regressing generation/sequence/value. | Approve cache reset/reconciliation semantics. |
| RF09 | MEDIUM / OPEN | Diagnostic stale-time rejection applies only to a matching coalescing identity. | Candidate policy explicitly retains identity-scoped ordering, verified by direct regression; clock provenance and independent review remain OPEN. |
| RF10 | HIGH / OPEN | Zephyr PM validation failure, UART RX-enable retry state and CAN TX completion ownership are incomplete. | Repair adapter lifecycle/ownership with driver-specific evidence. |
| RF11 | HIGH / OPEN | Update storage/boot ordering and startup recovery do not prove atomic durability or journal reconciliation. | Supply exact-target power-loss, endurance and recovery evidence. |
| RF12 | MEDIUM / OPEN | Laboratory loopback is unauthenticated and host services drop sample/session timing. | Keep non-production; specify authenticated/timed provider contracts. |
| RF13 | MEDIUM / OPEN | Historical observation ring exposes overwrite by cursor gap. | Candidate successor makes updates atomic and verifies locally derived history overwrite count; external visibility and independent evidence remain OPEN. |
| RF14 | LOW / CORRECTED_IN_RECORD | API layout width, deadline wording, reconfiguration precondition, cancellation vocabulary, symbol typo, test mapping, sensor I04 allocation and carry-forward metadata were inaccurate. | Retain strict JSON/Markdown/schema cross-checks; no source acceptance implied. |

## 9. Trace and verification architecture

The trace chain is:

`Z12 → Cxx → Ixx/Pxx/Rxx → public symbol or engineering unit → candidate test/procedure → raw evidence and hash → exact commit/configuration/binary → reviewer and verdict`.

The frozen catalog supplies the 267 primary Cxx allocations. Package documents supply interface/unit/test design and gaps, including explicit P01–P09/R01–R09 reference-pattern trace. The observed API inventory supplies exact current symbols and candidate test links. The completion validator proves structural coverage and unchanged `BASELINED / NOT RUN` and `OPEN` records. It does not prove semantic adequacy, test execution or reviewer independence.

Existing checks include baseline/realization/documentation/publication validators, composition/connect/runtime/observation/storage/update tests, manifest/graph/component experiments, native simulator reconciliation, and host SOME/IP/gRPC fixtures. They cover useful benign behavior but do not close physical HIL, two-vendor portability, complete feature-off inspection, sanitizer/coverage, full evidence admission, independent assessment, power-loss/endurance or product safety/security obligations. WP06 defines the evidence classes and gate ownership for those gaps.

Run the structural completion gate with:

```bash
python docs/verify_architecture_completion.py
python tests/architecture_completion_test.py
```

These commands validate this work product only. They are not Z12 acceptance procedures and do not admit any configuration.

## 10. Admission gates and review exit

| Gate | State | Closure owner/evidence |
|---|---|---|
| A01 | OPEN | Program/System: exact scope and affected-party agreement. |
| A02 | BLOCKED | Platform/Native Integration: resolved graph, HSI, selected/disabled code/data and artifacts. |
| A03 | BLOCKED | System/Program: approved applicability, exclusions and portfolio obligations. |
| A04 | BLOCKED | Real-Time/Verification: complete runnable inventory, workload, bounded handoff and valid timing analysis. |
| A05 | BLOCKED | Real-Time/Hardware/Verification: approved and measured resources/energy/headroom. |
| A06 | OPEN | System/Security/Safety: approved contracts, lifecycle, fallback, authority, data and recovery policy. |
| A07 | OPEN | Verification/Quality: exact procedures, raw evidence, reviewer and independence. |

Review exit requires accountable semantic review of every package, disposition of D01–D15 and RF01–RF14, consistency with the exact selected configuration, requirement/interface/unit trace review, mission-drift review and recorded affected-party agreement. Only then may independently authorized SWE.3–6 implementation and verification proceed for the approved scope. External physical, partner, licensed-standard and qualification dependencies remain separate.

## 11. Mission and process disposition

The design advances openness through public typed contracts and replaceable native providers; determinism through bounded ownership and explicit failure; safety/security through separated authority and OPEN assurance allocation; observability through provenance and gap accounting; interoperability through versioned semantic adapters; evolution through deployment/state policy; native independence through Zephyr-first placement; intelligent readiness through optional non-authoritative advice; lifecycle economics through equivalent-scope evidence; and scope fidelity through Z12/Z09.

Process scope includes SYS.3, SWE.2/SWE.3, SWE.4–6 planning, SYS.4–5 planning, SUP.1/8/9/10, MAN.3/5/6, VAL.1 and allocated cybersecurity/ML processes. No capability level, assessment, certification, conformity, cost saving or partner endorsement is claimed. All quantitative feasibility, physical behavior and independent approval remain evidence-dependent.

## 12. Local validation record — 2026-11-29

Validation used the Windows x64 host, MSVC v18.11.3 and the Debug CMake configuration. Results apply to the inspected worktree at source-observation commit `0fde5ffbd35000ed9e1688b465a5f30c4bfbbbfd`, with Git text-newline canonicalization where required.

- Source/API review: 112 reviewed source files, 93 catalog candidate paths, 19 public headers, 19 source units and 112 public symbols. Exact declarations, Git blob identities, behavior contracts, header/source references and candidate-test sets agree between JSON and Markdown; all direct `tests/*.c` callers are listed. The historical cache-invalidation verification gap remains explicit in the inspected record; the successor direct regression in [connect contract tests](../../tests/connect_tests.c) covers validity clearing, retained fields, null/idempotent behavior and event refusal while invalid. The validator reports current unmapped public-symbol test references separately.
- Structural completion gate: PASS for 6 packages, 28 components, 18 interfaces, 267 documented requirements, 37 supporting-interface package references, 18 reference patterns and 15 open deltas. The mutation regression suite passes 24 of 24 tests and is also registered as `architecture_completion_contract` in CTest.
- Frozen trace gates: baseline validation PASS for 267 requirements, 5 findings and 101 applicability expressions; realization validation PASS for 267 primary allocations, 28 responsibility areas and 18 interface families. Controlled identities, acceptance `NOT RUN`, trace `OPEN`, admission `NOT_ADMITTED` and A01–A07 states remain unchanged.
- Documentation gate: PASS for 56 documents, 251 tables, 1,546 local links and 26 synchronized diagrams.
- Publication gate: PASS for 3 pages, SVG/link/anchor checks, 4 candidate records and 338 license allocations. Because the new design files are not committed, this check used a temporary `GIT_INDEX_FILE`; the real index was not modified.
- Build/test gate: Windows Debug rebuild PASS; full CTest PASS with 42 of 42 tests and zero failures in 52.79 seconds.
- Additional regressions: architecture selection 3/3, project status 7/7, SWE.2 checks 18/18, WP01 graph 6/6, WP02 source inventory 2/2, coding audit 8/8, dependency boundaries 5/5 and all three renderer checks PASS. WP01 component tests pass 3/3 structural checks; the host `cc` fixture launcher is unavailable, so equivalent standalone and two-component replacement fixtures were compiled with MSVC `/std:c17 /W4 /WX /permissive-` and all four executables passed.
- Repository hygiene: `git diff --check` PASS; REUSE contains 338 unique path allocations; no frozen controlled file or inspected implementation tree changed; no commit, push or real staging operation was performed.

This record proves local structural/documentation consistency only. It does not constitute configuration admission, requirement acceptance, approved ABI, physical-target or Zephyr execution evidence, measured WCET/resource fit, HIL qualification, safety/security conformity, certification, supplier endorsement or independent review approval.

### Controlled successor correction (D05)

The retained runtime wire unit has a narrowly scoped candidate correction to use canonical connection version constants for initial session establishment. The historical observed API and source blob records remain unchanged; the validator checks the exact successor blob independently and the regression checks the single replacement. This is not a new approved ABI or closure of compatibility/acceptance obligations.
