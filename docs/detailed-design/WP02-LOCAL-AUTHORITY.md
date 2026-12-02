# WP02 — Local authority, native execution and lifecycle (C02–C06)

Copyright (c) 2026 Susmith Manalil Radhakrishnan. SPDX-License-Identifier: MIT.

## 1. Identity, authority, status and scope

| Item | Controlled value |
|---|---|
| Work product | SWA-001 candidate SWE.2 component/interface design with proposed SWE.3 unit state/error analysis for C02–C06; neither stage is admitted |
| Document status | **PROPOSED_DESIGN — not reviewed, agreed, implemented as a complete allocation, or admitted** |
| Requirements authority | Frozen `requirements-v1.0.0`, commit `f0ba658a7eab25bd46f705deddf9e4dcb538dbbd`; [Z12](../architecture/12-Requirements-Verification.csv) is the sole normative register |
| Baseline scope | 267 requirements; every canonical acceptance-evidence cell is `NOT RUN`; internal-development freeze is not external agreement or qualification |
| Detailed-design source inspection | Repository HEAD `0fde5ffbd35000ed9e1688b465a5f30c4bfbbbfd`, describe `architecture-v1.0.0-19-g0fde5ff` |
| Earlier realization source identity | [Component catalog](../realization/component-catalog.json) and [software architecture](../realization/SOFTWARE-ARCHITECTURE.md) identify inspection commit `6268a18f172c33de55d524de5bfb6a4590cb4989` |
| Earlier native inventory identity | [WP02 execution review](WP02-EXECUTION-REVIEW.md) reviews CI run `46228902595`, job `141240057899`, at `0a43c27152f935461a81a45b8d492e35f2b7057c`; it is not a fresh build in this work package |
| Candidate configuration | `native_sim/native/64`, Zephyr v4.2.0 declaration, host-native 64-bit simulator, one core; edge/companion/zonal/integrated candidate manifests |
| Included responsibilities | C02 local application/physical authority; C03 native execution/runnable budgets; C04 target integration/isolation; C05 lifecycle/dependency activation; C06 health/supervision |
| Excluded claims | No lifecycle-diagram D09 conformance, physical actuation, physical target conformance, safety qualification, scheduling feasibility, WCET proof, requirement acceptance, Automotive SPICE assessment/capability level, security approval or production support |

This document realizes, and does not extend, the frozen allocation. Exact requirement statements, applicability, acceptance methods and evidence remain in Z12. A source observation is not a requirement verdict. Product-specific limits, trusted identities, hardware reactions and reviewer approvals are not inferred from simulator behavior.

### 1.1 Evidence labels

- **OBSERVED_IMPLEMENTATION** — behavior directly inspected in the named portable/native source at the detailed-design source identity above. It remains candidate behavior, not accepted implementation.
- **PROPOSED_DESIGN** — subordinate design to be reviewed and allocated before implementation; it does not change frozen acceptance criteria.
- **APPROVED_ALLOCATION** — only a fact already fixed by the frozen baseline or an explicitly conditional allocation. The G1-C-LAB numerical criteria are conditional on that exact approved physical scope; the candidate manifests are not approved product budgets.
- **OPEN_EXTERNAL** — product, hardware, supplier, customer, safety/security or independent evidence outside this repository. **OPEN** product bounds likewise require accountable approval; they are not silently zero, unlimited or waived.

### 1.2 Companion work products and non-duplication

| Work product | Boundary used here |
|---|---|
| [WP01 — Composition](WP01-COMPOSITION.md) | C01 build-time graph, descriptor resolution, applicability and feature exclusion. This document consumes its resolved service/port facts; it does not redefine C01. |
| [WP02 — Execution review](WP02-EXECUTION-REVIEW.md) | Existing native CI inventory values and comparator limitations. This document specifies the required runnable/timing model without re-approving those values. |
| [WP03 — Observability and local services](WP03-OBSERVABILITY-SERVICES.md) | C07–C11 catalog, bounded collection, diagnostics, calibration and persistence. This document specifies only the owner snapshot/progress boundaries needed by C02–C06. |
| [WP04 — Connectivity and host](WP04-CONNECTIVITY-HOST.md) | C12–C14/C16–C18 codecs, sessions, peers, broker and host replacement. This document stops at typed local admission and retained result ownership. |
| [WP05 — Deployment and advisory](WP05-DEPLOYMENT-ADVISORY.md) | C15/C19 deployment activation, state migration and advisory fallback. This document stops at lifecycle eligibility and independent-function boundaries. |

WP03–WP05 are companion work products with bounded handoffs. Their proposed content is design context, not observed behavior or acceptance evidence for this document.

## 2. Static local-authority and native-execution views

### 2.1 Proposed authority view

**PROPOSED_DESIGN.** Arrows are permitted interactions, not mandatory runtime dependencies. The local control path must not acquire a synchronous dependency on transport, host, cloud, persistence, AI or observation collection unless an approved allocation expressly requires it.

```mermaid
flowchart LR
  P["C17 approved local policy"] -->|"scoped eligibility"| A["C02 single local owner"]
  R["C12/C14 selected typed remote adapter"] -->|"I01 typed intent"| A
  A -->|"I02 owned effect"| D["C04 native device executor"]
  D -->|"I02 independent measured sample"| A
  A -->|"I03 owner snapshot"| O["C08 bounded observation"]
  L["C05 lifecycle owner"] -->|"I05 eligibility/state"| A
  L --> D
  A -->|"I06 actual progress"| H["C06 supervision"]
  D -->|"I06 device/progress faults"| H
  H -->|"allocated reaction only"| W["C04 watchdog / external protection"]
  N["C03 native execution allocation"] -.->|"contexts and budgets"| A
  N -.-> D
  N -.-> H
```

C02 is the sole semantic arbiter for each allocated resource. C04 owns native device access and executes only admitted typed effects. Independent feedback is an observation, not an echo of the requested value. C05 owns service transitions; C06 evaluates progress and requests only the approved reaction. C03 allocates native execution; it is not a new scheduler or HAL.

### 2.2 Observed candidate aggregation

**OBSERVED_IMPLEMENTATION.** The current `zarc_runtime` aggregates composition, one link/controller, health, diagnostics, observation stream, periodic schedule, metrics and optional update status. The native `main` thread performs provider sampling, runtime control, observation pumping, maintenance, lab-wire dispatch and smoke transitions. There is no independent native host or observation thread in this candidate.

```text
native main (R1 plus currently mixed responsibilities)
  -> maintenance_open (NVS/flash; startup gate)
  -> runtime_init -> composition_start (core, health, selected extensions)
  -> provider worker (commands/replies; virtual device and virtual PM)
  -> provider_sample (blocking exchange, up to 4 ms)
  -> runtime_step_batch -> observation_stream_sync
  -> observer_pump -> zbus listener -> observation message queue
  -> optional local/remote intent -> provider_effect (blocking exchange, up to 4 ms)
  -> runtime_release -> health/observation update
  -> 1 ms sleep; this is polling, not proof of a 10 ms periodic release
```

The observed aggregation is useful for benign regression but does not establish the independence or timing properties of the proposed view.

### 2.3 Identity and authority separation

| Identity/fact | Scope and observed owner | Lifetime/ordering | Authority limitation |
|---|---|---|---|
| Controller `boot` epoch | `zarc_link.boot`; supplied to controller, link, health and observations | New nonzero epoch on restart; old samples/sessions invalid | Native maintenance increments simulator NVS state; not a secure monotonic hardware identity |
| Link `session` | One connected `zarc_link`; trusted adapter supplies it | Nonzero and strictly increasing on open/renew; successful renewal retires settled old entries | Session is not controller boot, request identity or principal authentication |
| `principal` | Link adapter/caller | Bound at open/renew; duplicate comparison uses stored principal | `bool allowed`/`bool authorized` are trusted caller assertions; fixed simulator principal 1 is not product authorization |
| Remote `request_id` | Key `(session, operation, request_id)` in retained ledger | Nonzero; retained through terminal result and settled-session retirement | The link does not impose universal request-ID monotonicity; domain-level ordering uses internal IDs |
| Endpoint `internal_id` / effect `token` | Per-endpoint controller counter | Nonzero, strictly increases for each new local or remote effect; exhaustion at `UINT64_MAX` refuses | Token identifies ownership; it is not an authentication capability |
| `zarc_intent.domain` | Resolved endpoint ID | Must identify one of 1–4 configured nonzero unique endpoints | No raw device operation is accepted by C02 |
| Desired state | Domain/effect field | `OFF` or `ON` for admission | Desired state is never evidence of observed or physical state |
| Observed value/quality | Device sample through controller snapshot | `UNKNOWN`, `VALID`, `STALE` or `FAULT`; generation changes with value | Sample validity and `ready` are separate from physical health |
| Source `sequence` | Per-endpoint sample producer | Nonzero, strictly increasing; equal sample timestamps allowed with higher sequence | Caller allocates it; no universal producer-wrap policy exists |
| Snapshot `generation` | Domain observed-value generation | Increments on observed-value change | Not a request or session identifier |
| `sample_tick`, `admitted_tick`, `last_tick`, `now` | Caller-supplied monotonic timestamps | Nonregressing within owner; sample cannot be in the future | No common timebase, synchronization uncertainty or wrap policy is implemented |
| `deadline` | Domain/effect/ledger/schedule, according to API | Exclusive: expiry/miss is `now >= deadline` | Deadline acceptance is not completion, actuation or physical proof |
| `ready` / aggregate readiness | Endpoint, service, runtime and composition predicates | Recomputed only where observed code does so | None is physical health, safety state or measured output quality |

## 3. Exact observed domain semantics

**OBSERVED_IMPLEMENTATION:** [domain.h](../../include/zarc/domain.h) and [domain.c](../../src/domain.c). The domain is a single-owner portable state machine. `zarc_init(NULL)` is a no-op; otherwise it zeroes all fields and sets `result=ZARC_UNKNOWN_OUTCOME`, leaving observed `ZARC_UNKNOWN`, `last_tick=0`, no retained request and no pending request.

| Operation/condition | Exact state/result behavior | Output/effect |
|---|---|---|
| `zarc_tick(NULL)` or `tick < last_tick` | `ZARC_INVALID`; no mutation | None |
| `zarc_tick` at or after `last_tick` | Sets `last_tick`; returns current `result` | None |
| Pending and `tick >= deadline` | Clears `pending`; result becomes `ZARC_UNKNOWN_OUTCOME`; observed becomes `ZARC_UNKNOWN`; generation increments only if observed was not already unknown | No proof of no future execution |
| `zarc_request` with null `effect` | `ZARC_INVALID` before any domain access | Output is not available to clear |
| Other request with null domain, regressing tick, or desired not `OFF`/`ON` | `ZARC_INVALID` | Clears `*effect` first |
| `allowed=false` | `ZARC_DENIED`; importantly, this occurs **before** `zarc_tick`, so pending expiry is not advanced by this denied call | Cleared effect |
| Allowed request | Calls `zarc_tick` first; an older pending request can expire before retry/busy/deadline checks | Cleared effect unless a new effect is emitted |
| Retained same ID, same desired | Returns current retained result; does not create work or change deadline | `emitted=false` |
| Retained same ID, different desired | `ZARC_CONFLICT` | `emitted=false` |
| Retained ID older than current retained ID | `ZARC_CONFLICT` | `emitted=false` |
| Any still-pending request after expiry/duplicate checks | `ZARC_BUSY` | `emitted=false` |
| `deadline <= tick` | `ZARC_INVALID` | `emitted=false` |
| Valid new request | Replaces the single retained record; stores ID, desired, deadline; `retained=true`, `pending=true`, `result=ZARC_ACCEPTED` | `emitted=true`, desired copied |
| `zarc_feedback` with null domain, regressing tick, or value not `OFF`/`ON`/`FAULT` | `ZARC_INVALID`; no mutation | None |
| Valid feedback | Calls `zarc_tick` first; changed observed value increments generation | None |
| Pending and feedback equals desired | Clears pending; result `ZARC_COMPLETED` | Observation only; no actuation proof |
| Pending and feedback `FAULT` | Clears pending; result `ZARC_UNKNOWN_OUTCOME` | Fault is not successful completion |
| Nonmatching `OFF`/`ON`, or feedback when not pending | Updates observation/generation but leaves `result` unchanged | Can update observation before any command |

The standalone domain accepts pre-command feedback; the controller adds causal filtering. Only the most recent request is retained. Domain IDs need not be nonzero in this unit, but C02 supplies increasing nonzero internal IDs. Request/feedback arithmetic assumes nonregressing `uint64_t` values and has no wrap/reinitialization policy. A retry returns the existing result and never extends the original deadline.

## 4. Exact observed controller and endpoint semantics

**OBSERVED_IMPLEMENTATION:** [controller.h](../../include/zarc/controller.h), [controller.c](../../src/controller.c), [connect.h](../../include/zarc/connect.h) and [connect.c](../../src/connect.c).

### 4.1 Initialization, time, session and query APIs

| API | Success and ordering | Refusal/error semantics |
|---|---|---|
| `zarc_controller_init` | Requires 1–4 endpoints, nonzero boot/max validity through link init, nonzero unique endpoint IDs and nonzero feedback ages; builds a temporary and commits only on success | Returns false without replacing the controller on validation failure |
| `zarc_controller_ready` | Requires initialized boot and known endpoint; directly sets endpoint `ready` | False for null/uninitialized controller or unknown endpoint; no health/physical check is performed here |
| `zarc_controller_tick` | Requires initialized boot and nonregressing time; ticks link then every domain; reconciles terminal correlated work; updates `last_tick` | False on null/uninitialized/regressing time or link tick failure |
| `zarc_controller_open` | Ticks first, then delegates to link open | Link errors: `INVALID`, `INCOMPATIBLE`, `CONFLICT`, `BUSY` |
| `zarc_controller_renew` | Requires connected matching session/principal; ticks; refuses any pending or effect-owned endpoint; opens `session+1` in a candidate link and commits only on `COMPLETED` | `UNAVAILABLE` for wrong identity or `UINT64_MAX`; `INVALID` for time; `BUSY` for unresolved work |
| `zarc_controller_disconnect` | Clears only `link.connected` | Does not clear local domains, observations, epochs or owned effects |
| `zarc_controller_snapshot` | Requires initialized controller, output and known endpoint; returns a value copy | False otherwise; does not recompute quality/readiness |

Link open additionally requires nonzero session/principal, exact version 1.0, `session > previous session`, no connected session and no retained `ACCEPTED` entry. A successful new session clears all retained entries. Link tick changes accepted entries to `UNKNOWN_OUTCOME` at `now >= deadline`. Result lookup for a retired older session returns `UNKNOWN_OUTCOME`; a disconnected current session is `UNAVAILABLE`; a missing key is `UNKNOWN_OUTCOME`.

### 4.2 Endpoint state and ownership matrix

| Field/predicate | Meaning in observed code | Set/cleared by | Important non-implication |
|---|---|---|---|
| `domain.retained` | Most recent internal request record exists | New domain request; cleared only by domain init | Not the 16-entry remote ledger |
| `domain.pending` | Semantic request awaits completion, fault or expiry | Request, feedback, tick, synchronized removal | Not provider execution state |
| `domain.result` | Accepted/completed/denied/busy/conflict/unknown/invalid unit result | Domain transitions and ledger reconciliation | Accepted is not completed |
| `effect_outstanding` | Controller still owns an emitted effect identity | New local/remote admission; release or synchronized removal | No protected reservation object exists |
| `correlated` | Endpoint work maps to a retained remote ledger key | Remote admission; reconcile when domain no longer pending | Local requests are deliberately uncorrelated |
| `request_id`, `session` | Remote correlation identities | Remote admission | Not used for local admission/cancellation |
| `admitted_tick` | Causal lower bound for feedback that may confirm current work | Local and remote admission | Pre-admission feedback cannot normally complete it |
| `observed` | At least one accepted sample exists | Accepted controller feedback; cleared on runtime suspend | Not freshness or validity by itself |
| `source_sequence`, `source_tick` | Last accepted sample identity/time | Accepted controller feedback | Not independent completion instrumentation |
| `ready` | Explicit endpoint admission flag | `zarc_controller_ready`, runtime health refresh, core release | Not physical health or sample quality |
| `internal_id` | Last allocated per-endpoint effect token | New admission | Shared by local and remote paths; not a session counter |

The four endpoint slots are independent for pending/effect/correlation state, but share one link, one controller `last_tick` and one caller execution context.

### 4.3 Remote admission ordering and errors

`zarc_controller_request` performs the following ordered checks. Candidate ledger/domain copies prevent a failed reservation from leaving accepted work behind.

| Order | Check/action | Result on failure |
|---:|---|---|
| 1 | Non-null effect; clear output | Null effect: `INVALID` |
| 2 | Non-null controller/intent; operation exactly `ZARC_OP_DOMAIN`; desired `OFF`/`ON`; controller tick valid | `INVALID` |
| 3 | Resolve endpoint | `INVALID` |
| 4 | Stage `zarc_link_admit` with caller authority/age metadata | Link status, potentially `UNAVAILABLE`, `DENIED`, `CONFLICT`, `EXPIRED`, `INVALID`, `BUSY` |
| 5 | Require `ACCEPTED` and `fresh=true` | Return retained status without a new effect; duplicate bypasses later readiness/reservation checks |
| 6 | Require endpoint `ready` | `UNAVAILABLE` |
| 7 | Require caller `reserved=true`, no domain pending and no outstanding effect | `BUSY` |
| 8 | Require `internal_id != UINT64_MAX` | `UNAVAILABLE` |
| 9 | Stage domain request with `internal_id+1` and ledger deadline; require accepted/emitted | `INVALID` |
| 10 | Commit candidate link/domain, increment token, set correlation and effect ownership, return effect | `ACCEPTED` |

**Critical limitation:** `effect_slot_reserved`/`reserved` is a caller-supplied `bool`, not an unforgeable token, protected capability or proof that storage has been reserved. The caller owns that invariant.

Link admission accepts only `DOMAIN` or `MODE` at ledger level; C02 accepts only `DOMAIN`. It requires nonzero request/domain/validity, connected matching session and policy allowance. A duplicate key must match stored principal/domain/desired/validity or returns `CONFLICT`. For a fresh request it enforces maximum validity, known transit age with `age < validity`, checked deadline addition and the 16-entry capacity. Deadline is `now + validity - age`; expiry is exclusive.

### 4.4 Local admission

`zarc_controller_local` clears the output, validates controller, desired enum, nonzero validity within link maximum, checked `now + validity`, and controller time; then resolves endpoint. Its error order is `INVALID`, `DENIED` (authority), `UNAVAILABLE` (not ready), `BUSY` (no reservation, pending or effect owned), `UNAVAILABLE` (token exhausted), then staged domain admission. It uses the per-endpoint internal token, sets `correlated=false` and `effect_outstanding=true`, and needs no link/session. There is no local cancellation API and no preemption of accepted work.

### 4.5 Feedback validity, causality and quality

| Condition | Observed disposition |
|---|---|
| Null controller, wrong boot, zero sequence, sample in future, regressing now, invalid value | Reject with false; no mutation |
| Unknown endpoint or `now - sample >= feedback_max_age` | Reject with false |
| Seen source with duplicate/regressing sequence or regressing sample timestamp | Reject with false; equal timestamp with higher sequence is allowed |
| Valid feedback | Tick first; apply causal rule; mark observed; store source identity/time; reconcile remote terminal result |
| Pending and `sample < admitted_tick`, non-fault | Update observed snapshot/generation but cannot complete current request |
| Pending and `sample < admitted_tick`, `FAULT` | Pass fault to domain; pending work becomes `UNKNOWN_OUTCOME` |
| Pending and `sample >= admitted_tick`, matching desired | Domain completes; correlated ledger becomes `COMPLETED` |
| Pending and `sample >= admitted_tick`, `FAULT` | Domain becomes unknown; correlated ledger becomes `UNKNOWN_OUTCOME` |
| Other non-fault feedback | Observation may change; request result remains unchanged |

Snapshot quality is `UNKNOWN` if never observed or value unknown; otherwise `FAULT` for fault, `STALE` when `last_tick - source_tick >= feedback_max_age`, else `VALID`. The returned `ready` field is copied separately. A `VALID` simulator sample is not physical measurement conformance.

### 4.6 Cancellation and immutable effect lifetime

| `zarc_controller_cancel` condition | Status | State/effect |
|---|---|---|
| Caller authorization false | `ZARC_CANCEL_DENIED` | No mutation |
| Null/unconnected controller, wrong session, zero request ID, invalid time | `ZARC_CANCEL_UNKNOWN` | No removal claimed |
| Unknown endpoint or no matching retained `(session, DOMAIN, request_id, endpoint)` | `ZARC_CANCEL_UNKNOWN` | No removal claimed |
| Matching ledger entry is no longer `ACCEPTED` | `ZARC_CANCEL_TERMINAL` | Existing terminal result retained |
| Accepted ledger entry but endpoint correlation/pending/request/session does not match | `ZARC_CANCEL_UNKNOWN` | Inconsistent ownership is not fabricated away |
| Matching accepted work and `removed=false` | `ZARC_CANCEL_IN_FLIGHT` | Ownership and pending state retained |
| Matching accepted work and synchronized owner supplies `removed=true` | `ZARC_CANCEL_REMOVED` | Clear effect ownership and pending, result unknown, reconcile ledger as unknown |

`removed` is trusted caller input. Cancellation alone is not proof of no future execution and does not reverse an observed physical effect.

`zarc_controller_effect_released` validates non-null/emitted effect, boot, nonzero token, nonregressing time, known endpoint, outstanding ownership, token equality, deadline equality and desired equality; it then clears `effect_outstanding`. It does **not** verify provider quiescence, require `domain.pending=false`, or itself reconcile a correlated ledger entry. The header's stronger invariant — immutable effect identity remains owned until synchronized proof of no future execution — is therefore an integration obligation, not an API-enforced fact. A later tick can reconcile a nonpending correlated request.

## 5. Exact observed composition and lifecycle semantics

**OBSERVED_IMPLEMENTATION:** [composition.h](../../include/zarc/composition.h) and [composition.c](../../src/composition.c). The object is zero-initialized, sole-owner and non-reentrant. Descriptors are copied; callback contexts are borrowed and must outlive the composition.

### 5.1 Observed vocabulary versus intended D09 view

| Intended [D09](../architecture/diagrams/D09.mmd) / reference-design state | Observed enum representation | Delta |
|---|---|---|
| `REGISTERED` | `ZARC_SERVICE_REGISTERED` after configure | No separate descriptor-registration phase |
| `INITIALIZED` | **Absent** | Init and start are combined in `zarc_composition_start` |
| `STARTING` | **Absent** | No asynchronous/pending startup state |
| `READY` | `ZARC_SERVICE_READY` | Callback success plus ready dependencies |
| `QUIESCING` | **Absent** | READY is changed directly to QUIESCED before callbacks |
| `SUSPENDED` | `ZARC_SERVICE_SUSPENDED` | Only after reverse suspend callbacks |
| `STOPPED` | `ZARC_SERVICE_STOPPED` | Release is void; stop cannot report release failure |
| `DEGRADED` | **Absent as a service state** | Degradation is an operation return value; failed/blocked services retain explicit states |
| `FAILED` | `ZARC_SERVICE_FAILED` | Recovery to registered is not implemented as a transition |
| Dependency unavailable | `ZARC_SERVICE_BLOCKED` | Additional observed state, not a D09 node |

Therefore the observed implementation cannot be called D09-conformant. `zarc_composition_admits` is exactly `state == READY`. `zarc_composition_required_ready` requires configured, active and every **required** service READY; optional failures do not change that boolean. Neither predicate is health or physical readiness.

### 5.2 Configure validation

| Condition | Status/behavior |
|---|---|
| Null composition/descriptors, zero count, count >16 | `ZARC_COMPOSITION_INVALID` |
| Active composition | `ZARC_COMPOSITION_ACTIVE` before replacement |
| Zero service ID, dependency count >8, or any of six callbacks missing | `ZARC_COMPOSITION_INVALID` |
| Duplicate service ID or repeated dependency ID | `ZARC_COMPOSITION_DUPLICATE` |
| Dependency ID not present | `ZARC_COMPOSITION_MISSING_DEPENDENCY` |
| Cycle | `ZARC_COMPOSITION_CYCLE` |
| Valid graph | Copies descriptors and computes stable topological order; among eligible nodes, descriptor order wins; commits only after full validation |

All services require non-null `init`, `start`, `quiesce`, `suspend`, `resume` and `release`, including services for which a product might consider a transition inapplicable. Self-dependency is rejected as a cycle.

### 5.3 Start (combined init/start) and partial failure

| Step/condition | Exact behavior |
|---|---|
| Null or unconfigured | `INVALID` |
| Already active | `ACTIVE` |
| Begin | Sets `active=true` **before** callbacks |
| Dependency not READY | Sets current service `BLOCKED`; continues independent services |
| `init` false | Sets `FAILED`; does not call release; callback contract requires init to clean its own partial resources |
| `init` true | Sets `acquired=true` |
| `start` false | Calls release for that acquired service, clears acquired, sets `FAILED`; continues |
| `start` true | Sets `READY` |
| Final return | `UNAVAILABLE` if any required service is not READY; otherwise `DEGRADED` if any blocked/failed; otherwise `OK` |

There is no transition deadline, cancellation, asynchronous pending result, rollback of earlier acquired independent services on later failure, or `INITIALIZED`/`STARTING` publication.

### 5.4 Quiesce, suspend, resume, stop and partial failure

| Operation | Preconditions/order | Success | Failure/partial state |
|---|---|---|---|
| `quiesce(now, deadline)` | Non-null, active, `now < deadline`; changes every READY service to QUIESCED before any callback, closing service admission globally; reverse topological callbacks | `OK`; READY services remain QUIESCED/acquired | Null/inactive/expired: `INVALID`, no callback. False callback: that service and every earlier/unprocessed still-QUIESCED service become FAILED; returns `DEGRADED`. Acquired flags remain; no owner-side timeout beyond the callback argument |
| `suspend()` | Non-null/active; every acquired service must already be QUIESCED; reverse order, skip unacquired | `OK`; acquired services become SUSPENDED | Precondition failure: `INVALID`. False callback: current service FAILED, returns `DEGRADED`; earlier processed services may be SUSPENDED and later ones remain QUIESCED. No automatic rollback |
| `resume()` | Non-null/active; every acquired service must be SUSPENDED; forward order, skip unacquired | `OK`; acquired services become READY | Precondition failure: `INVALID`. Dependency not READY: BLOCKED. False callback: FAILED. Continues independent services. Required-not-ready: `UNAVAILABLE`; otherwise degraded/OK. No deadline or dependency/feedback revalidation callback |
| `stop()` | Non-null/configured; rejects if any acquired service remains READY; reverse release, then marks every service STOPPED and `active=false` | `OK` | `INVALID` for null/unconfigured or acquired READY. `release` is void, so resource-release failure cannot be reported. FAILED/QUIESCED/SUSPENDED/BLOCKED acquired states may be released; unresolved physical ownership must remain explicit externally |
| `state(id, out)` | Configured, non-null output, known ID | Returns state copy | False otherwise |
| Restart after stop | `start` permitted because active false | Re-runs init/start for eligible services | No separate reinitialize operation or retained-state validity check |

A false quiesce/resume/suspend must, by header contract, leave a releasable state; the implementation does not prove that provider contract. In particular, a partial suspend can leave a mixture of SUSPENDED, FAILED and QUIESCED acquired services that satisfies neither a subsequent suspend nor resume precondition. Stop can still release acquired non-READY services, but physical disposition is outside the void callback result.

## 6. Exact observed runtime admission and lifecycle semantics

**OBSERVED_IMPLEMENTATION:** [runtime.h](../../include/zarc/runtime.h) and [runtime.c](../../src/runtime.c).

### 6.1 Initialization and aggregate state

`zarc_runtime_init` rejects null arguments, reinitialization while running, zero period/deadline, deadline > period, `health_limit <= period`, endpoint count >4, extension count >14, missing extension array with nonzero count, and a configured remote service without remote enablement. Every endpoint feedback age must be greater than the period. It then zeroes/replaces the runtime and initializes controller, health, periodic schedule and observation stream; failures at this stage can leave a partially initialized object, so a failed object is not an admitted runtime.

Built-in service 1 (`core`) and service 2 (`health`, dependent on 1) are required. Extension IDs must form a valid graph with them; a nonzero `remote_service` must exist among extensions. The borrowed extension array is not retained after composition configure. Crucially, the return from `zarc_composition_start` is ignored: runtime init succeeds when core and health individually admit, even if a required or optional extension failed or blocked. `running=true` is therefore not aggregate readiness.

`core_init` checks nonzero boot; `health_init` checks configured health; `core_start` checks observation-stream validity; `health_start` checks periodic configuration. `core_quiesce` requires idle endpoints and `last_tick < deadline`; `health_quiesce` checks its last tick. Logical suspend/resume callbacks merely check non-null context. `core_release` marks endpoints not ready and disconnects the link; `health_release` clears runtime `healthy`.

### 6.2 Runtime state/error table

| API/predicate | Exact observed behavior | Errors/limitations |
|---|---|---|
| `update_health(now)` | Checks health; computes common eligibility from not suspended plus core/health READY; computes aggregate health from required composition readiness; each endpoint also needs no health failure bit and VALID sample; writes endpoint readiness and diagnostics; syncs observation stream | Returns observation sync result. Any sync failure can invalidate the stream and fail the whole call |
| `zarc_runtime_refresh` | Requires running/not suspended; ticks controller then updates health | False on state/time/health/snapshot/observation failure |
| `zarc_runtime_step` | Legacy single-endpoint wrapper; absent sample becomes zero-length batch | False unless exactly one endpoint |
| `zarc_runtime_step_batch` | Requires running/not suspended, nonregressing time, `n <= endpoints`, non-null samples if n; validates all IDs and duplicates before mutation; ticks; polls schedule; on due release applies fresh valid samples, completes release, increments health sequence, reports health, updates metrics and health/observation | False on invalid identity, time, schedule, health sequence exhaustion, report or sync failure. A fault sample can be accepted by controller while `valid=false` for progress |
| `zarc_runtime_local_at` | Clears effect; requires running/not suspended, valid tick and successful health/observation update; then controller local admission | Preliminary failure returns `UNAVAILABLE`; controller errors otherwise |
| `zarc_runtime_local` | Single-endpoint wrapper | Null/multi-endpoint: `INVALID` |
| `zarc_runtime_remote_ready` | Running, not suspended, remote enabled, core/health READY and configured remote service READY if selected | Does not check endpoint health, observation freshness or physical condition |
| `zarc_runtime_open` | Requires remote-ready; ticks and updates health/observation; then controller open | `UNAVAILABLE` or `INVALID`, otherwise link status |
| `zarc_runtime_remote` | Clears effect; requires remote-ready and successful tick/health/observation update; then controller request | Preliminary failure `UNAVAILABLE` or `INVALID`; controller/link status otherwise |
| `zarc_runtime_release` | Requires running/not suspended; validates/clears controller effect ownership; then updates health/observation | False if release or later update fails; ownership may already be cleared when update fails |
| `zarc_runtime_health_read` | Returns failure bits, `ready=e->ready && !suspended`, pending, effect-owned, last sample identity | Before first health report, all three failure bits are set; view is not physical diagnosis |
| `zarc_runtime_metrics_read` | Returns observed work counts/high-water values | Not WCET, independent timestamps, memory use or physical measurement |
| `zarc_runtime_suspend` | Requires running/not suspended, future deadline, valid tick and no pending/effect-owned work; requires composition quiesce and suspend both `OK`; then sets suspended, invalidates update, disconnects link, clears observed flags and updates health | False on any precondition/partial transition/update. Earlier composition mutations are not rolled back |
| `zarc_runtime_resume` | Requires running/suspended, nonregressing time and checked deadline addition; ticks, resets health epoch, reinitializes periodic phase at now, requires composition resume `OK`; clears suspended, sets `sample_not_before=now`, updates health | False on any failure. `DEGRADED` optional-service resume is rejected; health/schedule may already be reset. Fresh feedback is required before endpoint admission |
| `zarc_runtime_stop` | Requires running, future deadline, valid tick and idle; quiesces if not suspended; requires composition stop `OK`; clears running/suspended | False on busy/expired/partial transition; no physical shutdown proof |
| `publish_update` | Optional reconciled metadata only; requires running, configured max age, not suspended, verified state, increasing revision and nonregressing times | Failure invalidates update validity; no flash, authenticity, boot or activation operation |
| `read_update` | Requires valid update and `now - update_tick < max_age` | False when unavailable/stale/suspended/not running |
| `invalidate_update` | Clears `update_valid` | No state transition or physical action |

`healthy` is an aggregate of required composition readiness and all endpoint health/sample predicates. It is not physical health. Local admission is gated by core/health plus endpoint readiness through `update_health`, but not by aggregate required readiness; thus a failed required remote extension can leave `healthy=false` while independent local admission continues. Observation sync failure, however, can deny local/remote admission, open, refresh and release. Native `main` also exits on provider or observer failure. **Observation independence is not established by the observed implementation.**

### 6.3 Periodic release/completion semantics

**OBSERVED_IMPLEMENTATION:** [schedule.h](../../include/zarc/schedule.h) and [schedule.c](../../src/schedule.c).

| Condition | Exact behavior |
|---|---|
| Init | Requires nonzero period/deadline, `deadline <= period`, and checked `first + deadline`; otherwise false |
| Poll null/unconfigured/regressing time/output | False; no mutation |
| Pending job at `now >= current_deadline` | One saturating miss; clears pending |
| Before next release | Returns true with `due=false` |
| One or more releases elapsed | Computes `skipped=(now-next_release)/period`; releases the most recent phase-aligned release not later than now; never burst-replays |
| Release deadline already past | Counts one miss; no due job |
| Release/deadline addition overflow | Sets exhausted; counts miss where applicable; does not issue an overflowing job |
| Due release | Sets current release/deadline and pending; returns release identity |
| Complete wrong/no pending release or regressing time | False; stale completion cannot close a later job |
| Complete matching release | Clears pending; on-time only if `now < current_deadline`; increments completed or missed with saturation |

Runtime `completed`, `missed` and `skipped` are deltas from schedule counters with saturating addition. `max_release_to_completion` is computed from caller-supplied `now - release`; it is not independently measured completion timing. There is no universal timebase-wrap policy; schedule exhaustion behavior does not supply one for the other components.

## 7. Exact observed health and supervision semantics

**OBSERVED_IMPLEMENTATION:** [health.h](../../include/zarc/health.h), [health.c](../../src/health.c), [watchdog.c](../../platform/zephyr/adapters/watchdog.c) and [watchdog.h](../../platform/zephyr/adapters/watchdog.h).

| API/condition | Exact behavior |
|---|---|
| Health init | Requires 1–16 policies, nonzero epoch, nonzero unique IDs, nonzero alive/deadline limits and at least one required entry; commits a temporary only on success |
| Report null/unconfigured/wrong epoch/regressing now/zero sequence | False; no mutation |
| Report unknown ID or seen duplicate/regressing sequence | False; no mutation |
| Valid report | Sets seen, sequence, last report and logical flag; updates last completion only when `completed=true`; advances global last tick |
| Check null/unconfigured/null output/regressing now | False; no mutation |
| Alive failure | Unseen or `now - last_report >= alive_limit` |
| Deadline failure | Never completed or `now - last_completion >= deadline_limit` |
| Logical failure | Unseen or logical false |
| Snapshot bit | Bit `i` corresponds to entry index `i`, not service ID |
| Aggregate `required_healthy` | False if any required entry has any failure; optional failure bits remain visible but do not change aggregate |
| Watchdog arm | Requires valid device/state/nonzero timeout and not armed; installs reset-SOC timeout then sets up; setup failure is returned without cleanup |
| Watchdog supervise | Requires armed state and successful health check with `required_healthy`; otherwise `-EAGAIN`; feeds only the owned channel on success |

A report with `completed=false` does not erase a previous completion time. Alive/logical can therefore be current while deadline health still derives from an earlier completion. Runtime reports use one caller timestamp for completion and health; no independent deadline instrument is present. No wrap policy exists. Watchdog timeout/reset behavior, feed period, hardware independence and detection-to-response time are **OPEN_EXTERNAL**; provider tests use a spy and do not prove physical reset timing.

## 8. Ownership, concurrency and lifetime matrix

| Object/resource | Observed owner/context | Concurrency rule | Lifetime/release rule | Proposed tightening |
|---|---|---|---|---|
| `zarc_domain` | C02 sole owner | No locking; non-reentrant caller | Single retained request; pending until feedback/expiry/removal | Keep portable and serialized; document clock/ID exhaustion |
| `zarc_controller` and four endpoints | C02 sole owner | One link and one time domain shared across endpoints | Effect identity remains owned until synchronized no-future-execution proof | Protected reservation object; provider acknowledgement bound to immutable token |
| Remote ledger | Trusted C12 adapter calling controller/link | Serialized with C02 | 16 retained entries; new session only after no accepted work; settled entries retired | Per-link allocation and authenticated principal reference |
| Composition/callback contexts | C05 sole owner; providers supply callbacks | Non-reentrant; callbacks must not call back into composition | Acquired resources released in reverse; init self-cleanup on false | Explicit transition states, deadlines, rollback receipts and revalidation |
| Runtime aggregate | C05/C02/C06 shared object under one owner | All public mutators serialized by caller | Running/suspended flags; idle required for suspend/stop | Atomic transition result plus explicit failed-state recovery |
| Observation stream | Same owner as controller in portable code | Sync mutates current/history; reads are snapshots | Eight-event ring; overwrite becomes gap; stream invalid on identity/generation/sequence failure | O4 copy path must not synchronously gate R1 |
| Native main | Zephyr main thread, priority 1, 8192-byte configured stack | Mixes sampling, control, observation, wire and smoke | Infinite loop; 1 ms sleep; returns on fixture failure | Separate bounded provider handoff; observation failure contained |
| Provider worker | Zephyr worker, priority 5, 2048-byte configured stack | Two command/two reply message slots; config immutable after start | Infinite command loop; STOP releases PM and returns; abort fallback after failed join | Allocate period/deadline/blocking; join/abort race analysis |
| Lab queue | Native main loopback | Two encoded-frame slots; nonblocking put/get | Purged by broker release | Not an independent C3/host context; replace with selected provider |
| zbus observation listener | `copy_observation`, caller context not established | Nonblocking queue put; atomic sticky overflow | Queue reset/barrier; overflow persists until reset | Declare listener context, notification bounds and drop accounting |
| Sensor adapter | Sole device owner in thread context | Serialized driver calls; no ISR use | Caller owns sequence/time; fault sample published | Allocate driver WCET/blocking/IRQ and calibration/units schema |
| Device PM | Exclusive serialized maintenance/device owner | Calls may sleep; not ISR or under shared locks | Usage exactly 0 before acquire, exactly 1 while held; sticky fault | Physical rail/clock ownership and wake/deadline evidence |
| Watchdog | Sole supervisor owner | No concurrent feed policy shown | Armed until external reset/cleanup not implemented here | Approved timeout, independent protection and reaction evidence |
| NVS maintenance | Native main at startup/shutdown | Blocking flash operations in current candidate | Epoch persisted before runtime; diagnostics persisted/verified at close | Separate M5 context and approved durability/independence policy |

Portable code does not establish lock ordering, priority-inversion control, stack isolation, MPU/MMU protection, DMA protection or CPU isolation. Those are C03/C04 allocation and evidence obligations, not inferred from single-owner source structure.

## 9. Capacities, candidate allocations and approved budgets

### 9.1 Factual static capacities

| Capacity | Observed value/source | Exact exhaustion behavior | Approval status |
|---|---|---|---|
| Controller endpoints | 4, `ZARC_CONTROLLER_DOMAINS` | Init refuses zero or >4; runtime rejects >4 | Compile-time fact, **not** an approved per-product endpoint budget |
| Composition services | 16, `ZARC_SERVICE_LIMIT` | Configure refuses >16; runtime reserves two built-ins and allows at most 14 extensions | Compile-time fact; graph/descriptor completeness OPEN |
| Dependencies/service | 8, `ZARC_DEPENDENCY_LIMIT` | Configure refuses >8 | Compile-time fact; per-service allocation OPEN |
| Health entries | 16, `ZARC_HEALTH_LIMIT` | Init refuses zero or >16; runtime uses one required entry per endpoint (at most four) | Compile-time fact; general C06 registry budget OPEN |
| Retained remote requests | 16, `ZARC_REQUEST_LIMIT` | Fresh admission `BUSY`; duplicates still resolve before capacity check | Compile-time fact, not per-link product retention approval |
| Outstanding semantic work/effect | One pending and one effect-owned state per endpoint | New work `BUSY` without a caller reservation | Observed state-machine bound; provider slot capacity must be proven separately |
| Portable observation history | 8 events, `ZARC_EVENT_LIMIT` | Ring overwrite; subsequent cursor read reports `GAP` | Explicit bounded retention; O4 allocation OPEN |
| Native observation queue | 4 event slots | Nonblocking put failure sets sticky overflow | Observed simulator configuration, not high-water evidence |
| Provider command/reply queues | 2 command slots, 2 reply slots | Nonblocking put or failed/timed-out/mismatched reply latches provider fault | Observed simulator configuration |
| Lab framed queue | 2 encoded entries | Nonblocking failure | Lab-local fixture only |
| Frame | 32-byte header, maximum 256-byte payload | Oversize/malformed rejected; stream failure sticky | Connect design-v1 candidate, not approved external ABI |

Candidate manifests instantiate 1/1/3/2 endpoints and 2/4/3/3 services for edge/companion/zonal/integrated respectively. Maximum capacities must not be multiplied implicitly into RAM, queue, service or isolation budgets.

### 9.2 Numerical allocations: conditional versus unapproved

| Metric | Frozen/candidate value | Correct interpretation |
|---|---|---|
| G1-C-LAB local task deadline | 10 ms provisional criterion | **APPROVED_ALLOCATION** only for the exact G1-C-LAB physical workload: independently timestamped 24 h run, zero observed misses, separate response-time analysis; not WCET proof |
| G1-C-LAB nominal UART acceptance/refusal | 100 ms | **APPROVED_ALLOCATION** only after nominal request/rate/concurrency/time boundaries are frozen; not physical completion |
| G1-C-LAB RAM and flash headroom | At least 20% separately | **APPROVED_ALLOCATION** criterion; no current measurement |
| G1-C-LAB nominal queue occupancy | Strictly below 80% | **APPROVED_ALLOCATION** criterion per queue; saturation tested separately |
| Candidate runtime period/deadline | 10 ms / 8 ms in manifests | Candidate declarations; not approved product budget or evidence of release discipline |
| Candidate health/feedback/validity | 40 ms / 50 ms / 100 ms | Candidate declarations; `health_limit > period` and feedback age > period are init constraints |
| Candidate RAM/flash | 65,536 / 262,144 bytes | Candidate declarations; no measured fit or approved headroom |
| Candidate core/bulk queues | 4 / 2 | Not reconciled to ten unlike native queue slots, element sizes, classes or simultaneous occupancy |
| Candidate owner | Period 10,000 µs; deadline 8,000 µs; execution 1,000 µs; blocking 4,000 µs; jitter 100 µs; priority 1; stack 8,192 bytes | Unproven assumptions; current self-suspension invalidates the no-self-suspension model |
| Candidate provider | Period 10,000 µs; deadline 8,000 µs; execution 500 µs; blocking 0; jitter 100 µs; priority 5; stack 2,048 bytes | Unproven assumptions; actual blocking/wait/inventory incomplete |
| Earlier CI stacks | Main 8,192; worker 2,048; system workqueue 1,024; ISR 2,048; idle 256 bytes | Configuration values from the earlier reviewed build, not current physical RAM or stack high-water |
| Earlier queue symbols | 72-byte object symbols reported | Object size only; not payload capacity, high-water or total queue memory |

The earlier conditional arithmetic (5,100 µs owner and 1,600 µs provider response) is not reused as feasibility evidence. All four [reference-design](../realization/reference-design.json) configurations remain `BLOCKED_UNPROVEN_ASSUMPTIONS`. See [WP02 execution review](WP02-EXECUTION-REVIEW.md) for the actual inventory review and its limits.

## 10. Concrete local semantic contracts I01–I06

All six families remain `design-v1` in the [interface catalog](../realization/interface-catalog.json). The contracts below specify local semantics and observed mappings; concrete ABI, serialization, units/ranges and product bounds require review. No native C struct is approved as a wire ABI.

### 10.1 I01 — Typed intent and outcome

**PROPOSED_DESIGN fields/order:** schema/version, operation, endpoint/resource ID, typed value and unit/range, verified principal reference, link identity, session, request ID, validity duration, age-known flag and transit age. Ordering is adapter validation → scope/eligibility → owned effect reservation → local admission → retained result. Transport completion is never awaited in R1.

**OBSERVED_IMPLEMENTATION mapping:** `zarc_intent` contains `session, request_id, domain, desired, operation, validity`; principal/age/authority arrive separately from the trusted adapter. Lab `DOMAIN` payload is little-endian endpoint (4 bytes), desired (1), validity (4); validity is encoded as 32 bits although the local field is `uint64_t`. Only `OFF`/`ON` is admitted. Remote deadline is `now + validity - age`, with known `age < validity`; local deadline is `now + validity`.

**Reference pattern P02 — PROPOSED_DESIGN:** trusted local policy to C02 carries endpoint `uint32` ID 1, nonzero scoped request `uint64`, desired `OFF`/`ON`, `validity_ms` `uint32` 1–100 with exclusive expiry, and verified local authority rather than arbitrary caller identity. Candidate max pending is one; overflow is `BUSY` with no additional effect; initial state refuses; the 100 ms value is a candidate deadline/validity bound, not measured latency or approved allocation. Required vectors include valid/invalid enum, zero/over-max validity, pending conflict, expiry boundary, denial and ACCEPTED distinct from observation.

| Result | Required meaning |
|---|---|
| `ACCEPTED` | New owned effect or consistent retained accepted retry; not completion |
| `COMPLETED` | Retained semantic confirmation from independent feedback; not physical certification |
| `DENIED` | Caller policy/authority refused; no new effect |
| `BUSY` | Pending/effect ownership/reservation or retained-capacity exhaustion; no new effect |
| `CONFLICT` | Duplicate key with different bound fields or domain ID-order conflict |
| `INVALID` | Malformed identity/value/time/validity/version/operation or unsupported raw operation |
| `EXPIRED` | Unknown/excessive transit age or expired request |
| `INCOMPATIBLE` | Link protocol version mismatch |
| `UNAVAILABLE` | Disconnected/wrong session, unready endpoint/service, token exhaustion or unavailable runtime |
| `UNKNOWN_OUTCOME` | Timeout, fault, synchronized removal or retired result; requires authorized observation |

**OPEN:** operation/schema catalog, product principal and authorization provider, request-ID scope, units/ranges, per-principal/per-link quotas, maximum validity, acceptance latency, retention duration and compatibility policy. Existing booleans do not close these bounds.

### 10.2 I02 — Sample and effect boundary

**PROPOSED_DESIGN sample fields/order:** source/endpoint, producer boot epoch, strictly increasing sequence, sample timestamp and timebase/uncertainty, typed value, units/scale/calibration identity, quality, generation and readiness. Initial quality is UNKNOWN; missing/stale/fault is explicit. Samples are latest-value/coalesced unless an allocated event port declares occurrence accounting.

**OBSERVED_IMPLEMENTATION sample:** runtime batch supplies `id, sequence, tick, value`; controller snapshot adds `value, quality, boot, generation, sample_tick, source_sequence, ready`. Sensor adapter publishes a typed portable sample but does not make driver timing physical evidence.

**PROPOSED_DESIGN effect fields/order:** endpoint/resource, producer boot, immutable nonzero token, typed operation/value, exclusive deadline and reservation/ownership reference. The receiver validates identity/expiry before execution. A provider completion/removal acknowledgement is distinct from a later independent measured sample.

**OBSERVED_IMPLEMENTATION effect:** `id, desired, emitted, boot, token, deadline`; provider requires known endpoint, emitted, matching boot, nonzero increasing token and OFF/ON. An expired effect is discarded with `applied=false`; readback occurs in a later SAMPLE exchange. The simulator's `applied` flag is not physical feedback.

**OPEN:** exact schema/ABI, transfer mechanism, one-slot versus bounded queue capacity, provider WCET/blocking, timeout/removal acknowledgement, wrap/exhaustion, calibration/tolerance, physical feedback independence and fallback. Immutable effect identity must persist until synchronized proof of no future execution.

### 10.3 I03 — Read-only observation and reconciliation

**PROPOSED_DESIGN fields/order:** object ID, schema, source and controller/build/config/unit identity, boot epoch, sequence/generation, timestamp/timebase/uncertainty, quality, observed value/unit, desired state as a separate field, readiness, visibility and drop/gap count. Ordering is owner coherent snapshot → bounded copy/event → gap detection/barrier → authorized read.

**OBSERVED_IMPLEMENTATION:** `zarc_observation` contains `id, value, quality, boot, generation, sample_tick, source_sequence, ready`; it has no desired field, schema/unit, build/config identity or drop count. Stream sync records changed observations in an eight-event ring and invalidates on wrong boot/count, generation regression or sequence exhaustion. `zarc_observation_next` returns AVAILABLE, EMPTY, GAP or INVALID. History overwrite is an explicit gap.

**Errors/ordering:** unknown/stale/fault/protected/unavailable must remain distinct; producer restart invalidates prior cache; a consumer must not advance across an unauthorized or missing event. No raw memory/device read is permitted.

**OPEN:** catalog coverage, exact snapshot/event schemas, retention, coalescing/occurrence policy, drop reconciliation, extraction time/bytes, access classification and independence from R1. Current `update_health` synchronously returns stream-sync success, so the observed local control path is not independent of this boundary.

### 10.4 I04 — Native runnable and budget allocation

**PROPOSED_DESIGN fields/order:** context identity and execution class; trigger/minimum interarrival; timebase; period; deadline and miss disposition; priority/affinity; execution/blocking/jitter bounds; stack, static RAM, heap/pool, queue and flash allocations; IRQ/DMA/cache/bus/clock/frequency interference; instrumentation mode/overhead; owner, workload, measurement method, units and approval identity.

**OBSERVED_IMPLEMENTATION mapping:** target manifests declare only controller owner and virtual device. Native source reveals additional main-thread responsibilities, provider worker, zbus listener, kernel/system/ISR/idle contexts and optional IPC/maintenance paths; most have no approved allocation. The earlier CI comparator records mismatch rather than inventing values.

**Errors:** missing/incompatible context or allocation blocks affected admission. Budget arithmetic without a resolved inventory is not scheduling evidence. An observed maximum is not WCET.

**OPEN:** complete resolved kernel/vendor/runtime inventory, all timing/resource values, arrival/service/queue bounds, lock order, interference model, energy/startup, physical timing method and approved per-profile budgets.

### 10.5 I05 — Lifecycle transition

**PROPOSED_DESIGN fields/order:** service and lifecycle identity, schema/version, source/target state, explicit dependency identities, eligibility/principal, epoch, exclusive deadline, result (`READY`, `REFUSED`, `PENDING`, `FAILED`, `UNAVAILABLE`) and reason/resource disposition. One serialized owner accepts a transition; competing transitions are refused/busy. Publish no readiness until mandatory hardware, dependency and fresh-feedback checks pass.

**OBSERVED_IMPLEMENTATION mapping:** service descriptors identify ID/required flag/dependencies/callbacks but omit version, ports, resource/access/state schema and maintainer. Configure/start/quiesce/suspend/resume/stop return composition statuses. Only quiesce receives now/deadline; runtime suspend/resume/stop have different outer preconditions. There is no epoch, pending transition, explicit init/start split or resume dependency/feedback revalidation API.

**Reference pattern P06 — PROPOSED_DESIGN:** C05 to C02/C04/C06 carries stable `service_id` `uint32`, nonzero boot `epoch` `uint64`, transition `initialize/start/quiesce/suspend/resume/stop`, exclusive monotonic `deadline_ms` `uint64`, and result `ready/refused/pending/failed/unavailable`. Candidate max pending is one; competing transition is `BUSY`/refused with failure disposition; initial state is not ready. No numeric deadline is approved: each transition requires an allocated bound. Vectors include missing dependency, failed/delayed init, reverse rollback, competing transition, resume revalidation and stop/start.

**Errors:** invalid/active/duplicate/missing dependency/cycle are configuration refusals; unavailable/degraded indicate required/optional readiness outcomes; failed callback states remain explicit. Failed init relies on callback self-cleanup; failed start releases that service; release is void.

**OPEN:** per-transition bounds, asynchronous/delayed initialization, rollback completion and timeout action, failed-state recovery, quiesce exemptions, reset/retained-state policy, resume revalidation and owner/role approval. D09 states in the reference design are intent, not observed conformance.

### 10.6 I06 — Progress and supervision

**PROPOSED_DESIGN fields/order:** runnable ID, epoch, ordered sequence, progress type, completion timestamp/timebase, deadline outcome (`MET`, `MISSED`, `UNKNOWN`), logical state (`READY`, `DEGRADED`, `FAILED`, `UNKNOWN`), overflow/missed count and source identity. Reports are bounded; only the approved supervisor feeds a watchdog after required alive/deadline/logical checks.

**OBSERVED_IMPLEMENTATION mapping:** report inputs are `id, epoch, sequence, now, completed, logical`; deadline outcome is inferred from schedule on-time and current time, not supplied by an independent instrument. Snapshot has separate alive/deadline/logical bitmasks and `required_healthy`. Runtime increments one health sequence for a due release and reports each endpoint. The watchdog adapter feeds only on required health.

**Errors:** missing/late/invalid/regressing/wrong-epoch progress produces the defined failed bits; malformed watchdog state returns `-EINVAL`, failed health `-EAGAIN`, driver errors propagate. No inference of progress from work submission is permitted.

**OPEN:** runnable-to-health mapping, report period/bounds, counter-wrap policy, independent completion timestamps, watchdog ownership/timeout, escalation/FTTI, hardware independence and physical reaction evidence.

### 10.7 Additional supporting interface handoffs

Primary I05/I06 contracts are defined above. The following supporting allocations are explicit consumer/producer boundaries; they do not transfer C02 local eligibility or C05 lifecycle authority.

| Interface | WP02 supporting obligation |
|---|---|
| I11 | C04/C05/C06 consume exact board, clock, reset, power, memory, IRQ/DMA and protection facts from native/HSI owners. Unknown or contradictory required facts block target admission; portable code does not infer physical capability. |
| I14 | C12/C17 supply authenticated principal references, scope and decision provenance. C02 still performs local eligibility independently; caller-supplied `reserved` or `removed` Booleans are not protected capabilities or proof of non-execution. |
| I15 | C02 remains the deterministic advice consumer and C03 owns any allocated execution budget. Advice carries identity, validity and uncertainty but no physical-resource handle; expired, unavailable or invalid advice cannot create an effect. |
| I18 | C02–C06 scope, assumptions, hazards, risks and evidence references feed C26/C24 off-target assurance and review records. No process obligation executes as an embedded service. |

## 11. Dynamic sequences

The sequences below distinguish current mechanics from proposed corrections. They are design traces, not executed acceptance evidence.

### 11.1 Cold start

**OBSERVED_IMPLEMENTATION**

1. Native `main` calls maintenance open before runtime init; missing/corrupt NVS or epoch exhaustion prevents startup.
2. It verifies generated manifest service count/order and calls `zarc_runtime_init` with boot and `k_uptime_get()` time.
3. Runtime initializes controller/link, endpoint domains, health, schedule and observation stream, configures core/health/extensions, then combines init/start.
4. Runtime ignores aggregate composition status and requires only core/health READY; native `main` separately refuses startup unless **all required services** are ready.
5. Provider worker starts; native main establishes an observation barrier. No fresh endpoint sample is required for `running=true`, so initial endpoint readiness is false until health/sample refresh.
6. First provider sample exchange may block up to 4 ms; runtime batch polls the absolute schedule, applies feedback and reports progress. Until valid fresh feedback and health pass, local admission is unavailable.

**PROPOSED_DESIGN:** publish REGISTERED → INITIALIZED → STARTING separately, with bounded transitions and reverse rollback receipts; invalidate old epoch/session; resolve configuration admission; require mandatory native/provider/dependency checks and fresh allocated feedback before readiness. Optional services may remain unavailable without disabling independent local functions. Observation collection failure invalidates observation, not unrelated control.

### 11.2 Local request without link

1. Owner confirms running/not suspended and invokes `zarc_runtime_local_at`; no link open is required.
2. Runtime ticks and updates health/observation; observation-sync failure currently refuses the call.
3. Controller validates endpoint, OFF/ON, authority, validity, readiness, caller reservation, idle ownership and token capacity.
4. It stages domain acceptance, allocates immutable token/deadline and returns `ACCEPTED` plus effect.
5. Native owner sends effect to provider; provider acceptance/`applied` is separate from readback.
6. Later independent sample with post-admission timestamp and matching value completes semantic work. A provider release acknowledgement clears effect ownership only under the caller's synchronized-proof obligation.
7. Link loss does not alter local domain/sample/time state. Physical no-host operation remains unverified.

### 11.3 Remote admission with independent feedback

1. Authenticated transport adapter supplies principal/session/age metadata; C02 does not derive trust from wire bytes.
2. Runtime checks remote service readiness and health/observation, then controller stages ledger admission and checks fresh request, endpoint readiness, reservation and ownership.
3. Only after all checks does it commit ledger/domain/token/correlation and return ACCEPTED. A duplicate returns retained status and no new effect.
4. The selected C3 provider delivers the effect without R1 waiting for remote completion. The current lab path is same-thread loopback, not independent-host evidence.
5. Independent device feedback, not transport acknowledgement, completes the domain and retained result. Link disconnect preserves pending ownership; reconnection/renewal cannot erase accepted work.
6. A result query returns accepted/completed/unknown according to retained state; old-session retirement yields unknown.

### 11.4 Cancellation and unknown effect

1. Authorized cancellation names endpoint/session/request and ticks time.
2. If terminal, return TERMINAL; if identity/correlation is inconsistent or missing, return UNKNOWN.
3. If accepted work is still in flight and synchronized removal is not proven, return IN_FLIGHT and retain ownership/pending state.
4. Only the synchronized effect owner may assert `removed=true`; controller then clears ownership/pending, records unknown outcome and reconciles the ledger as unknown.
5. A late provider execution or later physical observation can still occur or become visible; cancellation must not fabricate reversal/completion. Buffers/effect identity are not reused before proof of no future execution.

### 11.5 Deadline miss

1. At `now >= request deadline`, domain/link tick clears semantic pending/accepted status and records UNKNOWN_OUTCOME; observed value becomes UNKNOWN in the domain if necessary.
2. The provider may already have executed or may execute late unless synchronized removal is proven; immutable effect ownership is not automatically cleared by semantic expiry.
3. Periodic release at/past its deadline increments missed and is not emitted; a matching late completion is a miss; stale completion cannot close a newer release.
4. Runtime records observed counts/caller-time response; the approved product reaction and detection-to-response bound remain OPEN. Health deadline failure is a separate supervision fact.

### 11.6 Optional-service failure

1. Composition start continues independent services after optional init/start failure; required-ready can remain true and operation returns DEGRADED.
2. Runtime can run with core/health READY and `healthy=false`; local admission depends on core/health and endpoint freshness, not the failed optional service.
3. If the failed optional service is the selected remote service, `remote_ready` is false while independent local admission may continue.
4. If a **required** service fails, aggregate required readiness is false; native `main` refuses startup. Current profile extensions are marked required, so they are not evidence of optional-service omission.
5. Proposed degradation is dependency-specific: preserve independent function within its allocation or report the approved degradation. No hardware isolation claim follows from the portable result.

### 11.7 Quiesce, resume and restart

1. Runtime suspend first requires idle endpoints and a future deadline; composition changes all READY services to QUIESCED before reverse callbacks, closing admission globally.
2. A false quiesce marks the current and unprocessed services FAILED and returns DEGRADED; runtime does not claim suspended or roll back. Stop can release acquired non-READY services, but physical disposition remains explicit.
3. Successful quiesce is followed by reverse suspend. Partial suspend failure leaves mixed states; no automatic retry/resume path is implemented.
4. Runtime suspend then invalidates update, disconnects link and clears observed flags. Provider suspend is a separate native operation in the smoke sequence.
5. Resume resets health epoch, reinitializes absolute schedule phase at now, resumes composition and sets `sample_not_before=now`. Fresh ordered feedback is required; immediate health is not restored by the resume call.
6. Observed composition resume does not revalidate dependencies/feedback beyond READY state of dependencies and callback success. Proposed resume must do so and define bounded rollback on failure.
7. Stop requires idle, quiesces if necessary and reverse-releases. Restart after stop re-runs combined init/start; a hardware reset instead requires a new boot epoch, reset-cause/retained-state assessment and stale-session invalidation.

## 12. Native runnable, IRQ and callback inventory

**OBSERVED_IMPLEMENTATION** unless identified as earlier CI evidence. `OPEN` means no approved allocation was found; it does not mean zero cost.

| Context/path | Class and trigger | Priority/stack | Blocking/resource facts | Deadline/budget status |
|---|---|---|---|---|
| Native `main` | R1 plus mixed O4/C3/M5/smoke; infinite poll loop, 1 ms sleep | Priority 1; 8,192-byte configured stack | Provider sample exchange waits up to 4 ms; smoke effect exchange can wait another 4 ms; observer and NVS work share context | Candidate 10 ms period/8 ms deadline; release/timing feasibility not established |
| Provider `run` worker | R2 virtual device/PM; infinite `K_FOREVER` command receive | Priority 5; 2,048-byte configured stack | Two command/two reply slots; virtual PM calls; no measured execution/blocking/jitter | Candidate 10 ms/8 ms declarations unproven |
| Lab wire loopback | C3-shaped but executes in native main | Same main context | Two encoded-frame slots; nonblocking queue operations; same-thread peer | Not an independent host/transport allocation |
| zbus `copy_observation` listener | O4 notification callback | Caller context/stack **OPEN** | Nonblocking four-slot message-queue put; atomic sticky overflow | Observer context, notification/wait/copy bounds OPEN |
| System workqueue | Kernel context | Earlier CI priority -1; 1,024-byte configured stack | Actual jobs/callbacks not reconciled | Earlier evidence only; current allocation OPEN |
| ISR stack/interrupts | I0/kernel/driver | Earlier CI 2,048-byte ISR stack | Actual IRQ sources, priorities, nesting, DMA and handlers absent from inventory | Bounds and interference OPEN |
| Idle | Kernel idle | Earlier CI 256-byte stack | Actual idle work/PM interactions not allocated | Earlier evidence only |
| Sensor poll/driver | I0/R2 provider path; caller-driven thread poll | Context/priority/stack OPEN | `sensor_sample_fetch`/`sensor_channel_get` may use native driver paths; no timing bound | Driver/ISR WCET and blocking OPEN |
| Device runtime PM | M5/device action | Calls may sleep; no ISR/shared-lock use | Exclusive usage count; virtual fixture only | Wake/clock/rail/deadline effects OPEN |
| Watchdog service | R2/C06 caller-driven | Context/period/stack OPEN | Reset-SOC timeout installation/feed; no unconditional feed | Timeout, reaction and FTTI OPEN |
| Maintenance/NVS | M5 currently in main at boot/shutdown | Same main context | Flash mount/read/write/persist/remount; startup gate | Blocking, endurance, interruption and separation OPEN |
| IPC backend when `CONFIG_IPC_SERVICE` | Selected C3 provider | Actual context/priority/stack OPEN | Simulated backend; conditional source inclusion | Not physical inter-core evidence |
| Kernel timers, console, swap/scheduling and vendor callbacks | Kernel/vendor | **OPEN** | Must be obtained from resolved build/runtime inventory | A04 remains blocked |

Sources: [main.c](../../platform/zephyr/runtime/src/main.c), [provider_fixture.c](../../platform/zephyr/runtime/src/provider_fixture.c), [observation_bus.c](../../platform/zephyr/adapters/observation_bus.c), [runtime CMakeLists](../../platform/zephyr/runtime/CMakeLists.txt) and [prj.conf](../../platform/zephyr/runtime/prj.conf). The runtime CMake file unconditionally adds many portable facilities and fixtures; feature-off exclusion is not proven. IPC alone is conditional on `CONFIG_IPC_SERVICE`.

### 12.1 Timing model and invalidated assumptions

**Critical finding:** provider `exchange` performs a blocking reply wait:

```c
k_msgq_put(&commands, q, K_NO_WAIT)
k_msgq_get(&replies, r, K_MSEC(4))
```

A sample exchange and a same-iteration effect exchange can each suspend main for up to 4 ms. **Provider self-suspension of up to two 4 ms waits invalidates no-self-suspension assumptions.** Those waits alone can consume the candidate 8 ms deadline before owner execution, 100 µs declared jitter, observation, health, diagnostics, maintenance or higher-priority interference. The earlier 4,000 µs blocking declaration is therefore not a validated bound, and conditional response-time arithmetic cannot admit the candidate.

**PROPOSED_DESIGN:** use a bounded nonblocking owner-to-provider handoff with explicit queue/mailbox ownership, arrival/service assumptions and completion correlation; keep independent feedback separate. The isolated [native handoff probe](../../platform/zephyr/architecture-probe/src/main.c) is an experiment, not the retained application or proof of feasibility. Before selecting fixed-priority response-time analysis or another method, verify scheduling mode, release mechanism, bounded blocking and all higher-priority/ISR/DMA/cache/bus/flash/clock/frequency interference. Multicore, non-preemptive or self-suspending paths require their own justified method.

**Time model:** portable APIs accept caller timestamps; native main/provider use `k_uptime_get()`. No universal wrap, wall-clock adjustment, synchronization uncertainty or counter-exhaustion policy exists. `uint64_t` nonregression checks are not a wrap strategy. Request/feedback/schedule/health/observation identities must have explicit epoch and exhaustion behavior before product admission.

**Resource model:** account separately for static sections, maximum allocated stacks, pools, queue objects **and payloads**, shared buffers, native overhead, reserved regions, flash partitions, instrumentation and headroom. Do not add unlike queue-slot counts as bytes. Obtain actual linker maps, runtime high-water, CPU/load, latency distributions, queue occupancy, startup, energy and trace-on/off overhead under an approved workload. No approved WCET/resource budget exists for this candidate.

## 13. Fault, fallback and isolation matrix

| Fault/condition | OBSERVED_IMPLEMENTATION disposition | PROPOSED_DESIGN fallback/owner | Isolation/evidence status |
|---|---|---|---|
| Host/link loss | Disconnect affects link only; local controller time/domain remain | C12 owns link recovery; C02 preserves allocated local function | Logical path exists; physical no-host behavior OPEN |
| Invalid/raw/unauthorized intent | Invalid/denied; no new effect | C17 policy and typed catalog refuse; audit reason without protected disclosure | Fixed principal/booleans are not product authorization |
| Endpoint unready/stale/missing sample | Runtime local/remote unavailable; endpoint ready false | Keep only affected endpoint unavailable; independent endpoints retain allocation | Portable multi-endpoint tests exist; physical independence OPEN |
| Pending work/reservation absent | BUSY; no new effect | Protected reservation and explicit backpressure | Caller bool does not enforce reservation |
| Retained ledger full | Fresh request BUSY; duplicate still resolves | Per-link quota/retirement policy and overload reporting | 16-entry unit behavior observed; product quota OPEN |
| Token/sequence exhaustion | Controller refuses new effect; some streams/reports invalidate/refuse | Epoch restart/reinitialization with explicit identity reconciliation | No universal wrap policy |
| Request deadline | Domain/link unknown; effect ownership may remain | Unknown outcome; authorized snapshot; synchronized removal before reuse | No proof of no future execution from timeout |
| Late/pre-admission feedback | Non-fault cannot complete; fault fails pending | Causal filtering plus age/sequence/quality policy | Unit behavior observed; physical delay fixture OPEN |
| FAULT sample | Domain pending becomes unknown; endpoint not ready | Affected endpoint fallback; independent function continues | Physical fallback/tolerance OPEN |
| Observation sync/overflow/gap | Sync can fail admission/release; stream invalid; native main may exit | O4 invalidates view and reports gap; must not synchronously stop unrelated R1 | **Independence not established** |
| Optional init/start failure | DEGRADED possible; core/local path can continue | C05 dependency-specific degradation | Portable tests only; physical isolation OPEN |
| Required init/start failure | Required-ready false; runtime init may still return true, native main refuses | No readiness; reverse rollback and explicit failed state | Runtime/native aggregate discrepancy requires resolution |
| Init false partial resources | No composition release call | Callback self-cleanup now; proposed rollback receipt/order | Actual cleanup contract untested |
| Quiesce callback failure/timeout | Current and unprocessed services FAILED; admission closed | Retain unresolved ownership; approved reaction/rollback | No owner-enforced timeout |
| Partial suspend/resume failure | Mixed service states; runtime flag may not match composition | Explicit failed transition and bounded recovery; revalidate before retry | No automatic recovery; stale readiness possible until refresh |
| Provider exchange failure/timeout | Sticky provider fault; native main returns | Affected provider unavailable; independent local policy/fallback | Simulator containment only |
| Watchdog health failure | No feed; `-EAGAIN` | Allocated reset/degraded reaction by approved owner | Physical reaction/FTTI OPEN |
| PM imbalance/error | Sticky PM fault | Exclusive owner recovery; no false rail-ready | Virtual PM only |
| Sensor acquisition/conversion/range fault | Publishes FAULT and returns driver error | Invalid quality, never clamped/fabricated reading | Driver timing/physical accuracy OPEN |
| Maintenance corruption/epoch exhaustion | Startup or close fails | Approved reset/retained-state/recovery policy | Simulator NVS not secure/durable product evidence |
| Memory/CPU/queue overload | Fixed capacities refuse; no corruption intended | Per-domain budgets, overload accounting, independent critical capacity | Enforcement and physical interference OPEN |
| Reset/restart | New boot from maintenance; old session/sample invalid by identity checks | Assess reset cause and retained state; revalidate dependencies/feedback | Actual hardware reset modes OPEN |
| DMA/shared memory/MPU/MMU/SMP | No candidate proof | C04 exact protection/coherency/affinity allocation or exclude configuration | **OPEN_EXTERNAL**; no isolation claim |

## 14. Existing tests and missing verification

### 14.1 Existing relevant tests

These sources were inspected. Their presence is not a pass; the execution record in §17 reports only checks actually run for this document.

| Test/source | Existing coverage relevant to this design |
|---|---|
| [contract_tests.c](../../tests/contract_tests.c) | Domain retry, conflict, busy, deadline, feedback, fault and invalid inputs |
| [controller_tests.c](../../tests/controller_tests.c) | Endpoint validation, denied/busy, duplicate retry, endpoint independence, disconnect feedback, stale sample, release and readiness |
| [autonomy_tests.c](../../tests/autonomy_tests.c) | Local operation without link, cancellation states, periodic coalescing/miss/stale completion, core/bulk separation |
| [composition_tests.c](../../tests/composition_tests.c) | Configure validation/order, start failure, reverse release, quiesce failure, suspend/resume, optional failure and stop/start |
| [independent_service_test.c](../../tests/independent_service_test.c) | Optional-service coexistence and independent extension through public composition contract |
| [supervision_tests.c](../../tests/supervision_tests.c) | Missing/invalid progress, epoch, sequence, limits and optional health bits |
| [runtime_tests.c](../../tests/runtime_tests.c) | Local admission, feedback, missing sample, health, release, metrics and stop |
| [runtime_extension_tests.c](../../tests/runtime_extension_tests.c) | Failed required remote extension while local admission continues; reinit and suspend/resume |
| [runtime_multi_tests.c](../../tests/runtime_multi_tests.c) | Multi-endpoint isolation, partial samples, outstanding work blocking suspend and stale replay after resume |
| [runtime_wire_tests.c](../../tests/runtime_wire_tests.c) | Scope denial, transit-age refusal, renewal, retained result and old-session behavior |
| [connect_tests.c](../../tests/connect_tests.c) | Retention capacity 16, overflow, duplicate conflict, retirement, framing and cache gaps |
| [observation_tests.c](../../tests/observation_tests.c) | Barrier, stale quality, history overwrite gap and wrong epoch |
| [sensor_tests.c](../../tests/sensor_tests.c) | Portable numeric boundaries and stale/fault/range behavior |
| [session_renewal_test.py](../../tests/host/session_renewal_test.py) | Real host loopback retention saturation and explicit retirement |
| [provider-tests](../../platform/zephyr/provider-tests/src/main.c) | Watchdog spy gating, PM balance/failure, sensor unavailable/conversion, observation overflow, simulated IPC, UART/CAN/TCP loopback |
| [native runtime testcase](../../platform/zephyr/runtime/testcase.yaml) | Edge/companion/zonal/integrated native smoke configurations |
| [architecture probe](../../platform/zephyr/architecture-probe/src/main.c) | One-slot nonblocking handoff, delayed provider, independent feedback, stale completion and exhaustion |
| [lifecycle probe](../../platform/zephyr/architecture-lifecycle-probe/src/main.c) | Periodic progress/quiescence, retained ownership on timeout and completion versus readback |
| [inventory test](../../tests/wp02_inventory_test.py), [native evidence test](../../tests/swe2_native_evidence_test.py) | Inventory mismatch/missing contexts and evidence identity/status discipline |

### 14.2 Missing or incomplete cases

| Required gap | Minimum new verification |
|---|---|
| Deadline boundaries across all components | Exact `deadline-1`, `deadline`, `deadline+1`; expired retry; late feedback; late completion; request/health/schedule interaction |
| Universal timebase/counter wrap | Approved wrap policy and fixtures for tick, validity addition, ages, sequence, generation, token, health bit/counter and schedule exhaustion; wall-clock adjustment where applicable |
| Delayed asynchronous initialization/start | PENDING publication, deadline expiry, dependent blocking, reverse rollback and partial-resource cleanup |
| Cancellation versus late execution race | IN_FLIGHT cancellation followed by provider execution; synchronized removal proof; buffer/effect non-reuse until proof; no fabricated reversal |
| Resume revalidation | Dependency loss, changed boot/epoch, stale/regressing feedback, failed resume callback, partial resume and bounded rollback/retry |
| Native conformance/inventory | Resolved kernel/vendor/runtime contexts, IRQ priorities/nesting, zbus caller context, workqueue, IPC, DMA/cache/bus/flash/clock interference and unallocated-context refusal |
| Observation independence | Actual native main continues allocated local function through observer pump/sync/overflow failure while view becomes invalid |
| Reservation/effect authority | Forged/stale reservation attempts, duplicate/stale/wrong-boot token, release while domain pending, release after timeout and caller-proof enforcement |
| Causal feedback | Delayed pre-admission matching sample cannot complete; fault can fail pending; equal timestamp/higher sequence and regressing sequence boundaries |
| Exact and one-over capacities | 4/5 endpoints; 16/17 services; 8/9 dependencies; 16/17 health; 16/17 retained requests; queue saturation/high-water and state integrity |
| Partial lifecycle failure | Mid-suspend/mid-resume/mid-stop failure, stale readiness invalidation, failed-state recovery and independent-service preservation |
| Runtime aggregate disagreement | Core/health READY with failed required extension; native startup refusal versus runtime success; local/remote eligibility and health report consistency |
| Physical timing/resources | Approved workload, independent release/completion timestamps, 24 h G1-C-LAB criterion where applicable, RTA, RAM/flash/stack/queue/CPU/energy/startup and instrumentation overhead |
| Physical watchdog/FTTI and isolation | Actual reset/degraded reaction, independent protection, MPU/MMU/DMA/coherency, mixed-criticality interference and exact target evidence |
| Physical feedback/actuation fallback | Independently measured requested/actual disagreement, delay, unavailable sensor and approved benign fallback; simulated provenance kept separate |
| Feature-off/minimal image | Linker/map/binary proof that disabled exclusive code/data is absent, including AI and currently unconditional fixtures |

No existing test closes these gaps by implication. Native smoke success, host loopback or a watchdog spy cannot be promoted to physical conformance or requirement acceptance.

## 15. Z12 allocation trace (C02–C06)

The following are all **61** primary Z12 IDs allocated to C02–C06 in the component catalog: C02=12, C03=25, C04=11, C05=10, C06=3. Every row retains catalog disposition `OPEN_REVIEW_AND_EVIDENCE` and canonical evidence `NOT RUN`. Exact statements, applicability and acceptance remain in [Z12](../architecture/12-Requirements-Verification.csv); section references show this document's design coverage, not closure.

| Component | Z12 ID | Verification ID | Method | Gate | Canonical owner | Design coverage | Disposition/evidence |
|---|---|---|---|---|---|---|---|
| C02 | ZARC-SYS-001 | T-SYS-001 | HIL | G1 | System | 2, 4, 6, 11, 13 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C02 | ZARC-SYS-002 | T-SYS-002 | Review | G1 | System | 2, 8, 12, 13 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C02 | ZARC-SYS-003 | T-SYS-003 | Contract | G1 | System | 2, 4, 10.1 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C02 | ZARC-SYS-004 | T-SYS-004 | SIL/HIL | G1 | System | 4.5, 10.2, 11 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C02 | ZARC-SYS-005 | T-SYS-005 | Review | G1 | System | 2, 8, 11.7 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C02 | ZARC-SYS-007 | T-SYS-007 | Review | G0 | System | 2, 8, 12 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C02 | ZARC-SYS-008 | T-SYS-008 | Review/Contract | G0 | OEM | 4, 10.1, 13 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C02 | ZARC-SYS-015 | T-SYS-015 | Analysis/HIL | G4 | System | 2, 4.6, 13 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C02 | ZARC-RT-006 | T-RT-006 | Review/SIL | G1 | Embedded | 2, 4.2, 8 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C02 | ZARC-RT-025 | T-RT-025 | Test/Review | G2 | Embedded | 10.2, 14 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C02 | ZARC-ADOPT-003 | T-ADOPT-003 | Review | G2 | Platform | 4.6, 10.2, 13 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C02 | ZARC-ADOPT-074 | T-ADOPT-074 | Build/SIL | G2 | Platform | 2, 10, 16 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C03 | ZARC-RT-001 | T-RT-001 | Review/Build | G1 | Embedded | 2, 12 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C03 | ZARC-RT-002 | T-RT-002 | Review | G1 | Embedded | 10.4, 12 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C03 | ZARC-RT-003 | T-RT-003 | Review/HIL | G1 | Embedded | 12, 13 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C03 | ZARC-RT-004 | T-RT-004 | HIL | G1 | Embedded | 2, 11.2, 12.1 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C03 | ZARC-RT-005 | T-RT-005 | Review/Stress | G1 | Embedded | 9, 14.2 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C03 | ZARC-RT-007 | T-RT-007 | Review/Measure | G1 | Embedded | 8, 12.1 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C03 | ZARC-RT-008 | T-RT-008 | Test | G1 | Embedded | 6.3, 12.1, 14.2 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C03 | ZARC-RT-009 | T-RT-009 | Analysis | G1 | Embedded | 12, 12.1 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C03 | ZARC-RT-010 | T-RT-010 | HIL | G1 | Embedded | 9.2, 12.1, 14.2 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C03 | ZARC-RT-011 | T-RT-011 | HIL | G1 | Embedded | 9.2, 10.1, 14.2 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C03 | ZARC-RT-012 | T-RT-012 | Measure | G1 | Embedded | 9, 12.1 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C03 | ZARC-RT-013 | T-RT-013 | Measure | G1 | Embedded | 9, 12.1, 14.2 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C03 | ZARC-RT-014 | T-RT-014 | Stress | G1 | Embedded | 2, 9, 13 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C03 | ZARC-RT-017 | T-RT-017 | Review/Test | G1 | Embedded | 10.2, 10.3, 12 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C03 | ZARC-RT-018 | T-RT-018 | Review/Measure | G1 | Embedded | 10.3, 12 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C03 | ZARC-RT-019 | T-RT-019 | Review | G1 | Embedded | 10.4, 12 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C03 | ZARC-RT-020 | T-RT-020 | Review/Test | G1 | Embedded | 4.6, 8, 11.4 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C03 | ZARC-RT-021 | T-RT-021 | HIL/Analysis | G2 | Platform | 8, 12, 13 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C03 | ZARC-RT-022 | T-RT-022 | Analysis/HIL | G3 | SoC | 12, 12.1, 13 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C03 | ZARC-RT-023 | T-RT-023 | Review/HIL | G2 | Embedded | 8, 12, 13 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C03 | ZARC-RT-024 | T-RT-024 | Measure/HIL | G2 | Embedded | 10.2, 12, 14.2 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C03 | ZARC-RT-026 | T-RT-026 | Analysis/HIL | G1 | Embedded | 8, 9, 12.1, 13 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C03 | ZARC-RT-033 | T-RT-033 | Measure | G1 | Embedded | 10.4, 12.1, 14.2 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C03 | ZARC-RT-034 | T-RT-034 | Analysis/SIL/HIL | G2 | Embedded | 6.3, 10.4, 11.5 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C03 | ZARC-ADOPT-053 | T-ADOPT-053 | Build/HIL/Review | G2 | Verification | 9, 12.1, 16 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C04 | ZARC-PL-002 | T-PL-002 | Build/Review | G2 | Platform | 2, 8, 12 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C04 | ZARC-PL-011 | T-PL-011 | Review/Build/Contract | G2 | Platform | 10, 16 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C04 | ZARC-PL-012 | T-PL-012 | Review/Build | G2 | Platform | 1, 12, 16 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C04 | ZARC-PL-013 | T-PL-013 | Analysis/Review/HIL | G2 | Platform | 9, 12.1, 13 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C04 | ZARC-PL-014 | T-PL-014 | Review/HIL | G2 | Platform | 12, 13 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C04 | ZARC-PL-019 | T-PL-019 | Analysis/HIL | G2 | Platform | 8, 12, 13 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C04 | ZARC-ADOPT-006 | T-ADOPT-006 | HIL/Review | G2 | Platform | 10.2, 12, 14.2 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C04 | ZARC-ADOPT-010 | T-ADOPT-010 | Review | G2 | Platform | 1, 12, 16 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C04 | ZARC-ASR-002 | T-ASR-002 | Analysis | G4 | Assurance | 8, 12.1, 13 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C04 | ZARC-ASR-012 | T-ASR-012 | Review/HIL | G4 | Assurance | 7, 12, 13 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C04 | ZARC-ASR-013 | T-ASR-013 | Review/HIL | G4 | Assurance | 7, 12, 13 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C05 | ZARC-SYS-006 | T-SYS-006 | SIL | G1 | System | 5, 6.1, 11.1 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C05 | ZARC-SVC-001 | T-SVC-001 | Review | G1 | Core | 5, 10.5 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C05 | ZARC-SVC-002 | T-SVC-002 | Unit | G1 | Core | 5.2 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C05 | ZARC-SVC-003 | T-SVC-003 | SIL | G1 | Core | 5.3, 11.1, 14.2 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C05 | ZARC-SVC-004 | T-SVC-004 | Unit/SIL | G1 | Core | 5.3, 5.4, 14.2 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C05 | ZARC-SVC-005 | T-SVC-005 | Contract | G1 | Core | 5.4, 11.7 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C05 | ZARC-SVC-006 | T-SVC-006 | HIL | G1 | Core | 5.4, 6.2, 11.7 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C05 | ZARC-SVC-007 | T-SVC-007 | SIL | G1 | Core | 2.3, 11.1, 11.7 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C05 | ZARC-SVC-011 | T-SVC-011 | Review/Unit | G1 | Core | 5, 6.2, 10.5 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C05 | ZARC-SVC-013 | T-SVC-013 | SIL/HIL/Analysis | G1 | Core | 5.3, 6.1, 11.6, 13 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C06 | ZARC-RT-015 | T-RT-015 | Review/Test | G1 | Embedded | 7, 10.6 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C06 | ZARC-RT-016 | T-RT-016 | Review/HIL | G1 | Embedded | 7, 12, 13 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |
| C06 | ZARC-ASR-028 | T-ASR-028 | Analysis/HIL | G4 | Safety | 7, 11.5, 12.1, 13 | OPEN_REVIEW_AND_EVIDENCE / NOT RUN |

## 16. Open deltas, A01–A07 impact and review disposition

### 16.1 Design deltas requiring disposition

| Delta | Observed gap | Proposed resolution and evidence required | Accountable area |
|---|---|---|---|
| LA-01 Lifecycle vocabulary | No INITIALIZED/STARTING/QUIESCING/DEGRADED service states; init/start combined | Reviewed transition model matching allocated intent; delayed-init/pending/rollback tests | C05/Core |
| LA-02 Observation coupling | Startup, refresh, local/remote admission and release can depend on stream sync; native main exits on observer failure | Bounded O4 copy/error containment; observation failure must not disable unrelated R1 | C02/C03/C08 |
| LA-03 Reservation authority | Caller boolean is not a protected reservation | Owner-issued reservation identity/capability or enforced single-owner slot protocol; forged/stale tests | C02/C12 |
| LA-04 Effect lifetime | Release API checks identity but not provider quiescence or nonpending domain | Synchronized no-future-execution proof tied to token; late-execution/cancellation tests | C02/C04/C12 |
| LA-05 Readiness meaning | READY/required-ready/runtime healthy/sample quality/provider applied are distinct but easily conflated | Explicit state/quality predicates and physical provenance; no health default from readiness | C02/C05/C06/C08 |
| LA-06 Native self-suspension | Two 4 ms provider waits can consume 8 ms candidate deadline | Approved bounded handoff experiment, complete inventory and valid timing analysis | C03/C04 |
| LA-07 Budget approval | Candidate memory/timing/queue values and conditional arithmetic unapproved | Workload-specific approved budget manifest plus actual map/high-water/timing/energy evidence | C03/C25 |
| LA-08 Time/identity wrap | Caller timestamps and independent counters lack universal wrap/exhaustion policy | Approved monotonic timebase, epoch, wrap/reinitialization and boundary tests | C03/C02/C06 |
| LA-09 Partial lifecycle failure | Mixed states and runtime/composition flag divergence; no automatic recovery | Atomic transition result, readiness invalidation, failed-state recovery and rollback evidence | C05/C06 |
| LA-10 Resume validation | No dependency/feedback revalidation callback or transition deadline | Revalidation contract, fresh-feedback barrier and failed-resume fixtures | C05/C04 |
| LA-11 Authorization | Trusted booleans/fixed principal are fixture assumptions | C17 approved role/object policy and authenticated principal references | C17/Assurance |
| LA-12 Native graph/features | Manifests are not complete graph; unconditional facilities linked | C01 resolved graph and feature-off map/binary proof | C01/C04 |
| LA-13 Target isolation | No MPU/MMU/DMA/coherency/mixed-criticality physical evidence | Exact target protection and interference evidence or configuration exclusion | C04/Assurance |
| LA-14 Physical supervision | Watchdog adapter and spy do not prove reaction/FTTI | Approved hardware owner, detection/reaction measurement and independent protection | C04/C06/Safety |
| LA-15 Capacity semantics | Fixed capacities lack per-product/per-link budget and complete one-over evidence | Configuration-specific allocation and exact/one-over stress tests | C03/C05/C12 |

### 16.2 A01–A07 impact

| Gate | Current status | Impact of this detailed design |
|---|---|---|
| A01 agreement/scope/review | OPEN | Defines C02–C06 boundaries and open contracts; requires accountable maintainer, affected-party agreement, roles, exact reference scope and review |
| A02 native composition | BLOCKED | LA-01/LA-09/LA-12 require resolved graph, optional-feature separation and lifecycle consistency; candidate manifest is insufficient |
| A03 applicability | BLOCKED | Selected physical, host, isolation, numeric and safety scopes remain unresolved; no N/A is inferred |
| A04 timing feasibility | BLOCKED | LA-06/LA-08 plus incomplete runnable/interference inventory prohibit admission; self-suspension invalidates current model |
| A05 resources | BLOCKED | LA-07 requires actual RAM/flash/CPU/stack/queue/energy/startup allocation and measurements; candidate declarations do not close it |
| A06 lifecycle/authority | OPEN | LA-01/LA-03/LA-04/LA-05/LA-09/LA-10/LA-11 require approved transition bounds, fallback, reservation/effect proof and role/object policy |
| A07 verification/reviewer independence | OPEN | §14 defines missing cases; exact configuration, expected/actual evidence, uncertainty and independent reviewers remain required |

No gate is promoted by this document. The [companion admission record](../realization/COMPANION-ADMISSION.md) and its JSON record remain authoritative for current gate status.

### 16.3 Mission and process scope

The design preserves the intended mission dimensions: open typed contracts and replaceable native providers; deterministic bounded ownership; authorized local authority; explicit safety/security external allocations; bounded observable state; interoperable local/remote semantics; deployment-unit separation; native Zephyr without a duplicate scheduler/HAL; optional advisory-only AI; and lifecycle-cost reuse. These are **design-intent alignments**, not verified mission outcomes. Feasibility, independent evidence and acceptance remain OPEN.

Process scope: SWE.1 allocation clarification, SWE.2 static/dynamic/interface/resource design, SWE.3 detailed state/error design, SYS.3 consistency, SUP.8 configuration identity, SUP.9 problem/gap recording, SUP.10 change-impact discipline, MAN.3 work-package boundaries, MAN.5 open risks and SUP.1 review planning, with AI-assisted artifact control under VER-019. SWE.4–6, SYS.4–5, VAL.1, HWE, assurance and independent assessment require subsequent exact-scope evidence. No Automotive SPICE compliance or capability level is claimed.

| Review item | Disposition |
|---|---|
| Canonical IDs and source identity | Recorded in §1 and §15; automated cross-check reported in §17 |
| Static/dynamic design consistency | Proposed; accountable C02–C06 review OPEN |
| Interface/ABI/product bounds | OPEN configuration and affected-party review |
| Timing/resource feasibility | OPEN/BLOCKED; no scheduling conclusion |
| Safety/security/physical claims | Excluded; external allocation OPEN |
| Independent reviewer and approval | Not assigned; no acceptance signature inferred |

## 17. Verification execution record

This section records document/portable regression checks performed for this work package. It does not alter Z12 evidence or close a requirement. Native Zephyr/Twister, physical HIL, independent timing/resource measurements and external assurance were not executed by this documentation change; their absence is reported rather than represented as passed.

| Check | Command/scope | Verdict and limitation |
|---|---|---|
| Baseline identity | `python docs/verify_baseline.py` | **PASS:** 267 requirements, 5 findings and 101 applicability expressions; controlled identities and derived records synchronized |
| Documentation links/identity | WP02-only table/link check; repository-wide validation recorded in the integrated completion record | **WP02 scoped check passed:** 30 tables and 114 local links. Final repository-wide documentation/publication verdicts are reported only after the observed-API artifacts and all package documents are present. |
| Portable C02–C06 regressions | Out-of-tree Windows CMake/CTest Debug build (temporary machine path omitted); Visual Studio 18 2026 x64, MSVC 19.51; 13 selected tests | **PASS:** 13/13 domain, controller, connect, composition, independent-extension, supervision, autonomy, observation, runtime, runtime-multi, runtime-wire, runtime-extension and sensor contracts; desktop semantics only |
| Source/catalog ID consistency | Read-only comparison of component-catalog C02–C06 IDs with Z12 verification fields | **PASS:** 61 unique allocated IDs; canonical verification ID, method, gate and owner text present; header, evidence labels and I01–I06 present |
| Working-tree scope | `git rev-parse HEAD`, `git describe`, restricted `git diff --quiet` and `git status --short` | **WP02 authoring scope preserved:** frozen `docs/architecture`, `docs/realization` and inspected `include`, `src`, `platform`, `config` had no diff. Historical authoring record: the integrated task later committed/pushed the package separately; this row is not a current repository-state claim. |

## 18. Verified source-reference index

All paths are relative to the repository root at the source identities in §1. Line ranges identify the inspected evidence; they are not permanent API guarantees.

| Source | Relevant evidence |
|---|---|
| [AGENTS.md](../../AGENTS.md) | Mission, authority order, frozen baseline, process/evidence/review obligations |
| [BASELINE.md](../architecture/BASELINE.md), [BASELINE.json](../architecture/BASELINE.json) | Baseline identity, 267 requirements, NOT RUN evidence and internal-only freeze |
| [Z02](../architecture/02-System-Architecture.md), [Z03](../architecture/03-Native-RTOS-Software-Design.md), [Z04](../architecture/04-Product-Line-Hardware-Integration.md) | Authority/ownership, native execution, target/deployment allocation |
| [Z05](../architecture/05-Services-Lifecycle.md), [Z06](../architecture/06-Connectivity-Interfaces.md), [Z07](../architecture/07-Central-Compute-SDV.md), [Z08](../architecture/08-Safety-Security-Assurance.md) | Lifecycle, typed semantics, host independence and external assurance |
| [Z09](../architecture/09-Verification-Engineering.md), [Z12](../architecture/12-Requirements-Verification.csv), [Z14](../architecture/14-Architecture-Review.md) | Applicability, conditional G1-C-LAB criteria, canonical IDs and admission limits |
| [D09](../architecture/diagrams/D09.mmd), [Z22](../architecture/22-Reference-Prototype.md) | Intended lifecycle diagram and benign physical-reference scope |
| [Component catalog](../realization/component-catalog.json) | C02 lines 274–506; C03 508–959; C04 961–1172; C05 1174–1367; C06 1369–1442; 61 primary allocations |
| [Interface catalog](../realization/interface-catalog.json) | I01 lines 6–23; I02 25–42; I03 44–72; I04 74–94; I05 96–112; I06 114–126 |
| [Reference design](../realization/reference-design.json) | Candidate manifests/timing/resources, P01–P09 local contracts, intended D09 model and open approvals |
| [Software architecture](../realization/SOFTWARE-ARCHITECTURE.md) | Proposed static/dynamic boundaries, execution classes, alternatives and A01–A07 context |
| [Companion admission](../realization/COMPANION-ADMISSION.md), [admission JSON](../realization/companion-admission.json) | Actual contexts/queues, unproven timing and A01–A07 status |
| [domain.h](../../include/zarc/domain.h), [domain.c](../../src/domain.c) | Domain types and exact request/retry/deadline/feedback transitions |
| [controller.h](../../include/zarc/controller.h), [controller.c](../../src/controller.c) | Endpoint state, admission ordering, causal feedback, cancellation and effect release |
| [connect.h](../../include/zarc/connect.h), [connect.c](../../src/connect.c) | Session/principal/request ledger, expiry, retention and framing |
| [composition.h](../../include/zarc/composition.h), [composition.c](../../src/composition.c) | Observed enum, graph validation, lifecycle callbacks and partial failure |
| [runtime.h](../../include/zarc/runtime.h), [runtime.c](../../src/runtime.c) | Aggregate state, admission gates, health/observation coupling and lifecycle |
| [health.h](../../include/zarc/health.h), [health.c](../../src/health.c) | Alive/deadline/logical progress and aggregate health |
| [schedule.h](../../include/zarc/schedule.h), [schedule.c](../../src/schedule.c) | Absolute releases, coalescing, misses and completion identity |
| [observations.h](../../include/zarc/observations.h), [observations.c](../../src/observations.c) | Coherent snapshots, eight-event retention, gaps and invalidation |
| [runtime_wire.h](../../include/zarc/runtime_wire.h), [runtime_wire.c](../../src/runtime_wire.c) | Trusted adapter metadata and lab semantic dispatch |
| [native main.c](../../platform/zephyr/runtime/src/main.c) | Startup gates, mixed main loop, local/remote smoke, provider waits and lifecycle |
| [provider_fixture.c](../../platform/zephyr/runtime/src/provider_fixture.c) | Worker/queues, virtual PM, effect validation/expiry and 4 ms waits |
| [observation_bus.c](../../platform/zephyr/adapters/observation_bus.c), [observation_fixture.c](../../platform/zephyr/runtime/src/observation_fixture.c) | zbus callback, sticky overflow, barrier/pump behavior |
| [maintenance_fixture.c](../../platform/zephyr/runtime/src/maintenance_fixture.c) | Simulator NVS epoch/diagnostic startup and shutdown gates |
| [watchdog.c](../../platform/zephyr/adapters/watchdog.c), [watchdog.h](../../platform/zephyr/adapters/watchdog.h) | Reset-SOC timeout and progress-gated feed |
| [sensor_sample.c](../../platform/zephyr/adapters/sensor_sample.c), [sensor_sample.h](../../platform/zephyr/adapters/sensor_sample.h) | Decimal conversion, range/fault publication and caller-owned time/sequence |
| [device_pm.c](../../platform/zephyr/adapters/device_pm.c), [device_pm.h](../../platform/zephyr/adapters/device_pm.h) | Exclusive serialized PM ownership and sticky fault |
| [runtime CMakeLists](../../platform/zephyr/runtime/CMakeLists.txt), [prj.conf](../../platform/zephyr/runtime/prj.conf), [testcase.yaml](../../platform/zephyr/runtime/testcase.yaml) | Actual candidate source selection, stack/priority/features and native smoke profiles |
| [Target manifests](../../config/targets/native-sim-edge.json), [companion](../../config/targets/native-sim-companion.json), [zonal](../../config/targets/native-sim-zonal.json), [integrated](../../config/targets/native-sim-integrated.json) | Candidate profile services, endpoints, timing/resource declarations and execution identity |
| Tests listed in §14.1 | Existing portable/native/host regression scope and known missing cases |

### RF06 controlled successor startup correction

The preceding observed implementation and failure analysis describe the historical inspected source. The candidate [runtime successor](../../src/runtime.c) now accepts composition startup only when its aggregate status is OK or DEGRADED (all required services ready). A failed required service prevents publication of runtime readiness. The candidate calls existing reverse-order quiesce and stop/release before returning false. The caller-supplied startup tick plus the already checked periodic deadline defines the synthetic cleanup deadline; this does not establish a measured cleanup time. The existing callback contract requires failed init to release its own partial resources and failed quiesce to leave a releasable state. No new physical action or lifecycle API is introduced.

The [runtime extension regression](../../tests/runtime_extension_tests.c) distinguishes required init/start failures from optional failure, checks release of acquired independent extensions, failed-quiesce disposition under the existing releasable-state contract, closed runtime admission, retry with a new boot identity, and successful startup/stop. The optional service test retains independent local operation and remote unavailability without incorrectly classifying the failed optional service as required. Aggregate health continues to depend on required readiness and endpoint observations. The change does not establish actual provider callback conformance, bounded cleanup timing, physical safety or product acceptance. Independent review, D02 and applicable A04/A06/A07 evidence remain OPEN.

### D02 candidate quiesce idempotence correction

Scope: internal benign desktop/native simulation, SVC-005 (T-SVC-005), C05/I05, SWE.3/4/5 and SUP.8/9/10. The [composition successor](../../src/composition.c) records only the READY services transitioning during the current quiesce invocation in a fixed-size local pending array. Admission still closes before callbacks; reverse dependency order is retained. Already quiesced services do not receive repeated drain callbacks and are not incorrectly classified as unprocessed in a later invocation. No public type, ABI, callback signature, deadline interpretation or hardware policy changes. The [direct regression](../../tests/composition_tests.c) checks callback counts, repeated successful quiesce, rejection at the existing deadline boundary, and a fresh quiesce after resume. The historical source observation is retained, and the validator pins both exact successors. Partial-failure retry, recovery and release semantics still require controlled review; this increment does not approve the full lifecycle state machine or establish measured timing. D02 and all applicable gates remain OPEN.
