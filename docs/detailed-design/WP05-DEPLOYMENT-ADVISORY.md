# WP05 — deployment units, update coordination and optional advisory lifecycle

Copyright (c) 2026 Susmith Manalil Radhakrishnan. SPDX-License-Identifier: MIT.

## 1. Document control, authority and status

| Field | Controlled value |
|---|---|
| Artifact | `docs/detailed-design/WP05-DEPLOYMENT-ADVISORY.md` |
| Work product | Candidate SWE.2 supporting detailed design with proposed SWE.3 unit/lifecycle semantics; architecture writing only |
| Scope | C15 deployment units/update coordinator; C19 optional advisory AI/model lifecycle |
| Interfaces | Primary I13/I15; supporting I07; R07 deployment-unit/actual-identity contract; R09 bounded advisory contract |
| Required integration | C05 lifecycle, C10 persistence/migration, C17 identity/authorization/data policy, C23 build identity/publication, C26 external assurance; C02 remains the deterministic advice consumer |
| Requirements authority | [requirements-v1.0.0](https://github.com/zarc-labs/ZARC/releases/tag/requirements-v1.0.0), commit `f0ba658a7eab25bd46f705deddf9e4dcb538dbbd`; Z12 in [12-Requirements-Verification.csv](../architecture/12-Requirements-Verification.csv) |
| Logical architecture authority | [architecture-v1.0.0](https://github.com/zarc-labs/ZARC/releases/tag/architecture-v1.0.0), commit `0a43c27152f935461a81a45b8d492e35f2b7057c`; [BASELINE.json](../architecture/BASELINE.json) |
| Reviewed tracked source | Branch `fix/windows-checkout-eol-verification`, HEAD `0fde5ffbd35000ed9e1688b465a5f30c4bfbbbfd`; no tag points at this HEAD |
| Historical source identity in the architecture | `6268a18f172c33de55d524de5bfb6a4590cb4989`, as recorded by [SOFTWARE-ARCHITECTURE.md](../realization/SOFTWARE-ARCHITECTURE.md); this is not the WP05 review HEAD |
| Design status | `PROPOSED_FOR_REVIEW`; not an admitted configuration, implementation baseline, release, or acceptance record |
| Configuration gates | A01 OPEN; A02–A05 BLOCKED; A06–A07 OPEN |
| Change scope | WP05 contributes candidate supporting design. The integrated package separately records structural gates and validation; no frozen architecture, `docs/realization`, source, trace or acceptance state is changed. Historical authoring record: a later integrated commit/push is recorded in the completion record, not asserted by this row. |

[AGENTS.md](../../AGENTS.md) was read before authoring. The frozen requirements and logical architecture remain authoritative. This document develops subordinate design detail; it does not create alternate requirements, waive Z12 acceptance, select a product configuration, or claim implementation completeness. Component-catalog entries are `PROPOSED_FOR_REVIEW`, their requirement-specific dispositions are `OPEN_REVIEW_AND_EVIDENCE`, and their verification references are `NOT RUN` even though the canonical requirement rows are `BASELINED`.

### 1.1 Evidence labels

| Label | Meaning in this document |
|---|---|
| `OBSERVED_IMPLEMENTATION` | Directly inspected behavior of tracked source at the review HEAD. Source presence is not requirement acceptance. |
| `PROPOSED_DESIGN` | Subordinate contract, allocation, state, sequence, or verification design requiring review before implementation. |
| `APPROVED_ALLOCATION` | A responsibility or boundary already allocated by the frozen baseline. It does not approve this document, a native ABI, a provider, a budget, or a configuration. |
| `OPEN_EXTERNAL` | A product, hardware, boot, storage, security, model, supplier, regulatory, budget, reviewer, or physical-evidence dependency that this repository does not close. |

### 1.2 Executive summary and explicit non-claims

`OBSERVED_IMPLEMENTATION:` the repository contains a portable single-image update decision model, an explicit 77-byte update-journal payload, a two-slot in-memory configuration-store model, a Zephyr NVS persistence adapter, a single-image MCUboot test/revert adapter, runtime publication of a limited update-status snapshot, and a bounded opaque advisory-byte store. These are useful candidate mechanisms, not a complete deployment system or AI runtime.

`PROPOSED_DESIGN:` C15 becomes a sole-owner, per-deployment-unit coordinator that keeps intended, configured, built, deployed, and observed identities distinct; applies class-specific compatibility, migration, activation, confirmation, and recovery policy; and publishes only reconciled, fresh I13 status. C19 becomes an optional, versioned, typed job/advice boundary with immutable model/provider/schema identity, input-quality and output-validity metadata, bounded ownership, deterministic fallback, and no physical authority.

`APPROVED_ALLOCATION:` C15 owns the Z12 deployment/update responsibilities listed in §14.1; C19 owns the optional advisory/model responsibilities listed in §14.2. C05/C10/C17/C23/C26 retain their separately allocated lifecycle, persistence, security, provenance, and assurance duties.

`OPEN_EXTERNAL:` this document does **not** imply or claim signature verification, a trusted bootloader, firmware/image flash writing, arbitrary hot loading, durable physical storage, online learning, an inference implementation, model accuracy, energy fit, functional-safety qualification, cybersecurity qualification, regulatory approval, or Automotive SPICE compliance. CRC detects corruption only. Provenance IDs and digests are not trusted signer proof. The `verified`, `eligible`, `healthy`, `compatible`, and `confirmed` arguments are supplied facts, not checks performed by the portable code. Model lifecycle admission and external approval remain open.

## 2. Source identity and review method

The review used targeted source inspection, exact symbol/line slices, catalog entries, tests, build files, tools, and workflows. It was not an exhaustive line-by-line acceptance audit. All cited tracked files are interpreted at HEAD `0fde5ffbd35000ed9e1688b465a5f30c4bfbbbfd`; the source register in §17 gives repository-relative links and the symbols or records used.

| Authority/input | Identity and use |
|---|---|
| [AGENTS.md](../../AGENTS.md) | Mission gate, authority order, process map, one-file scope, evidence and reporting rules. |
| [BASELINE.json](../architecture/BASELINE.json) and [BASELINE.md](../architecture/BASELINE.md) | Frozen controlled-file identities and change-control boundary. |
| [12-Requirements-Verification.csv](../architecture/12-Requirements-Verification.csv) | Canonical Z12 IDs, methods, gates, acceptance sources, and `BASELINED` status. |
| [03-Native-RTOS-Software-Design.md](../architecture/03-Native-RTOS-Software-Design.md) | M5 eligible mode/reserved budgets, optional isolated AI, bounded native work, and no critical-path storage/inference waits. |
| [07-Central-Compute-SDV.md](../architecture/07-Central-Compute-SDV.md) and [08-Safety-Security-Assurance.md](../architecture/08-Safety-Security-Assurance.md) | Actual-identity reporting, rollout pause, per-unit policy, separate version/security-epoch semantics, and external assurance boundaries. |
| [SOFTWARE-ARCHITECTURE.md](../realization/SOFTWARE-ARCHITECTURE.md) | Static C15→C05 and C19→C02 relationships, simplified update flow, M5 constraints, retained-source limitations, and WP05 entry dependencies. |
| [interface-catalog.json](../realization/interface-catalog.json) | I07, I13, I15 authority, data, failure, verification, and `design-v1` status. |
| [reference-design.json](../realization/reference-design.json) | `deployment_policy_model`, R07, R09, and retained-source finding A-SRC-04. |
| [component-catalog.json](../realization/component-catalog.json) | C05/C10/C15/C17/C19/C23/C26 responsibilities, candidate paths, interfaces, and open review dispositions. |

No frozen file was edited to make a check pass. No result from a simulator, desktop test, structural validator, or source review is promoted to physical, safety, security, model, or product acceptance.

## 3. Static deployment, update and advisory boundaries

### 3.1 Component and provider view

```mermaid
flowchart LR
  C23["C23 build identity and publication"] --> C15["C15 deployment-unit coordinator"]
  C17["C17 identity, authorization and data policy"] --> C15
  C17 --> C19["C19 optional advisory/model owner"]
  C10["C10 persistent data and migration"] <--> C15
  C05["C05 lifecycle and dependency activation"] <--> C15
  C15 --> I13["I13 reconciled update status"]
  C19 --> I15["I15 bounded typed advice"]
  I15 --> C02["C02 deterministic consumer"]
  C26["C26 external assurance allocation"] -.-> C15
  C26 -.-> C19
  BP["Approved boot/metadata provider — OPEN"] --> C15
  SP["Approved storage/activation provider — OPEN"] --> C15
  MP["Optional model/inference provider — OPEN"] --> C19
```

`PROPOSED_DESIGN:` the arrows are authority/data dependencies, not permission for C15 or C19 to own physical links, actuators, flash operations, boot trust, or inference hardware. C02 always owns deterministic effects. A selected host/fleet coordinator may request or pause rollout, but local eligibility, actual identity, recovery, and independent operation remain local responsibilities.

| Component/interface | Allocated authority | Boundary that must remain intact |
|---|---|---|
| C15 | Declare deployment units; evaluate approved compatibility/eligibility/recovery facts; coordinate stage, activation, confirmation, recovery, and I13 status. | No universal loader, image flasher, signer verifier, trusted-boot implementation, or desired-as-observed reporting. |
| C19 | Own optional provider/model/schema/preprocessing identity, admission state, job/advice validity, fallback, and model lifecycle records. | No direct controller/domain/transport/effect interface; no compulsory inference; no implicit model mutation. |
| C05 | Service/dependency lifecycle, readiness, quiesce, suspend, resume, release, and independent failure containment. | Aggregate readiness is not independent service admission; optional AI failure must not disable required local service. |
| C10 | Persistent schema/revision/integrity, staged-versus-committed data, explicit migration, retention and power-loss disposition. | Persisted commit is separate from authorization; no silent schema fallback or assumed physical atomicity. |
| C17 | Principals, authorization, credentials/key lifecycle, security epoch, privacy, decommissioning, and authorized inventory/history. | Status is not unrestricted control; provenance IDs are not signer proof; secrets do not enter journals or advice. |
| C23 | Immutable build/artifact identity, release provenance, maturity and publication records. | A build digest/provenance reference does not itself authenticate a signer or prove the deployed target. |
| C26 | Product assurance, safety/cybersecurity/regulatory allocation, supplier evidence, independence and residual-risk decisions. | No platform ASIL/SIL, conformity, type approval, or inherited upstream certification. |
| I07 / C10↔C15↔C05 | Schema, revision, integrity, approval provenance, staged/committed state, calibration/configuration activation. | The current byte store has no approval record and no physical atomicity proof. |
| I13 / C15→authorized consumers | Artifact/unit/target/release/interface/state/security epoch, actual identity, recovery, freshness and provenance. | The current 51-byte wire response is only a subset and does not establish trust or complete I13. |
| I15 / C19→C02 | Versioned provider/model/schema, input quality/units/age, output validity/uncertainty/timebase, job ownership token. | No physical handle, actuator address, raw memory, transport privilege, or mandatory AI dependency. |
| R07 | Immutable unit/artifact/target identity plus separate release/interface/state/security-epoch and actual-observation semantics. | The current `zarc_image` has only one `version` and no security epoch or deployment class. |
| R09 | Bounded optional advisory job/advice contract and allocated ownership. | Numeric bounds, provider selection, ABI, model evaluation, and approval remain OPEN. |

The current native runtime is not a realization of all arrows above. In particular, it does not load/reconcile the update journal at startup and does not include `boot_update.c`; §7.4 records the exact build/source evidence.

## 4. Identity stages and deployment classes

### 4.1 Five identity stages

`APPROVED_ALLOCATION:` PL-024 and R07 require distinct intended, configured, built, deployed, and observed identity. A later stage must not be inferred merely because an earlier stage exists.

| Stage | Authoritative meaning | Required record | Reconciliation rule |
|---|---|---|---|
| `INTENDED` | Approved desired release/unit set and rollout intent. | Request/token, affected parties, target scope, desired unit identities, dependency and recovery policy. | Intent is not installation or running state. |
| `CONFIGURED` | Exact selected variant, resolved graph, target, interfaces, state schemas, security epoch, providers and budgets. | Configuration identity, unit manifest, compatibility matrix, approval references. | Unknown or unapproved selection blocks activation. |
| `BUILT` | Immutable artifacts actually produced from a identified source/toolchain/configuration. | Artifact/unit IDs, separate versions, digests, build provenance and publication record. | A digest/provenance ID is not trusted signer proof. |
| `DEPLOYED` | Authorized artifact/unit revision durably selected for a target, including staged and committed distinctions. | Journal revision/schema, target/unit, activation provider state, approval reference. | A staged or committed record is not proof of the currently running image. |
| `OBSERVED` | Actual running/loaded identity and state obtained from approved boot/provider metadata at a known time. | Verified running identity, observation time/timebase, confirmation/health/compatibility facts, freshness. | If observation is missing, stale, unverified, or mismatched, report unknown/unavailable/recovery rather than desired identity. |

`PROPOSED_DESIGN:` every I13 snapshot carries an explicit reconciliation outcome such as `MATCH`, `MISMATCH`, or `UNKNOWN`, separately from the update phase. `DEPLOYED` candidate metadata and `OBSERVED` active identity are never collapsed. The detailed R07 record is in §8.1.

### 4.2 Five deployment classes

`APPROVED_ALLOCATION:` PL-025 requires a declared replacement, activation, and recovery policy for every releasable artifact. The frozen architecture does not presume one activation mechanism for every class.

| Deployment class | Proposed activation and compatibility policy | Recovery/rollback policy | Current source support and gap |
|---|---|---|---|
| `WHOLE_IMAGE` | One immutable image/unit identity; exact target/contract/config schema; approved security-epoch/anti-rollback policy; eligible-mode activation. | Approved boot provider test/revert or equivalent; preserve compatible state; reconcile actual boot identity. | Portable single-image state machine and MCUboot test/revert candidate exist. Signature/trust/physical flash and target policy are OPEN. |
| `MULTI_IMAGE` | Per-unit manifests plus a persisted group plan, dependency order, compatibility windows, readiness barriers, and offline/mixed-version disposition. | Per-unit and group recovery; no claim of cross-image atomicity; resume/pause only from reconciled observations. | Current journal holds one active and one candidate image. No group plan, multi-node transaction, or offline-node coordinator exists. |
| `ISOLATED_MODULE` | Only an approved isolation/loading/provider mechanism may activate a module; interface/state/resource compatibility is explicit. | Disable module, restore last accepted module, or recover containing image under approved policy. | Composition is build-time/static. No arbitrary hot loader, module ABI, isolation proof, or dynamic rollback exists. |
| `DATA_UNIT` | Data/calibration identity and schema are separate from firmware; exact source/target schema, revision, authorization, quiescence and bounded migration. | Previous committed data remains visible until commit; reviewed forward migration/recovery; no boot evidence inferred. | Two-slot store and migration ticket exist. No generic data-unit deployment coordinator, semantic rollback API, or physical interruption proof exists. |
| `VENDOR_SERVICE_REPLACEMENT` | Document supplier/service identity, compatible interfaces/state, replacement procedure, authorization, and observed post-service identity. | Approved service/rollback/replacement procedure; retain history and decommission old identity. | No vendor-service workflow exists. Replacement may be non-remote; inventory/provenance and external supplier evidence are OPEN. |

Until a class-specific provider and schema are approved, the class is not admitted merely because its name appears here. Whole-image static linking remains the default; there is no universal dynamic loader.

## 5. Exact observed portable update contract

### 5.1 Public data types and API

`OBSERVED_IMPLEMENTATION:` the following declarations are the exact public contract in [update.h](../../include/zarc/update.h). They describe an in-memory decision model, not an ABI approval or hardware operation.

```c
typedef struct {uint64_t image_id,version;uint32_t target,contract,config_schema;} zarc_image;
typedef struct {uint32_t target,contract,config_schema;uint64_t minimum_version;} zarc_update_policy;
typedef enum {ZARC_UPDATE_ACTIVE,ZARC_UPDATE_STAGED,ZARC_UPDATE_TRIAL_REQUESTED,
 ZARC_UPDATE_TRIAL,ZARC_UPDATE_RECOVERY_REQUIRED,ZARC_UPDATE_UNAVAILABLE,ZARC_UPDATE_CONFIRMING} zarc_update_phase;
typedef struct {zarc_update_policy policy;zarc_image active,candidate;zarc_update_phase phase;bool configured;} zarc_update;
typedef enum {ZARC_UPDATE_OK,ZARC_UPDATE_DENIED,ZARC_UPDATE_INVALID,ZARC_UPDATE_CONFLICT} zarc_update_status;

bool zarc_update_state_valid(const zarc_update *);
bool zarc_update_init(zarc_update *,const zarc_update_policy *,const zarc_image *,bool boot_verified);
zarc_update_status zarc_update_stage(zarc_update *,const zarc_image *,bool metadata_verified,bool eligible,bool recovery_verified);
zarc_update_status zarc_update_trial_request(zarc_update *,bool eligible);
zarc_update_status zarc_update_boot_report(zarc_update *,const zarc_image *,bool verified);
zarc_update_status zarc_update_confirm(zarc_update *,bool healthy,bool compatible,bool eligible);
zarc_update_status zarc_update_prepare_confirmation(zarc_update *,bool healthy,bool compatible,bool eligible);
zarc_update_status zarc_update_reconcile_confirmation(zarc_update *,const zarc_image *,bool verified,bool confirmed);
zarc_update_status zarc_update_recover_boot(zarc_update *,const zarc_image *,bool verified,bool confirmed);
void zarc_update_interrupt(zarc_update *);
```

The header explicitly requires the integrator to persist transitions atomically. No function in [update.c](../../src/update.c) writes storage, requests boot, flashes an image, verifies a signature, or performs health measurement.

### 5.2 State invariants

`OBSERVED_IMPLEMENTATION:` `zarc_update_state_valid()` requires all of the following:

- `u`, `configured`, and nonzero policy `target`, `contract`, and `config_schema`;
- an active image with nonzero `image_id`, `version >= minimum_version`, and exact policy target/contract/config-schema equality;
- a phase in the declared range `ACTIVE` through `CONFIRMING` (the source checks the unsigned value against the upper bound);
- an empty candidate represented by **all five** candidate fields being zero;
- `ACTIVE` with an empty candidate; an empty candidate otherwise only in `RECOVERY_REQUIRED` or `UNAVAILABLE`;
- a nonempty candidate that is policy-compatible, has a different image ID, and has a strictly greater `version` than active.

`compatible()` checks `image_id != 0`, minimum version, and exact target/contract/config schema. `same()` checks all five image fields. There is no separate release version, interface version, state-schema version, security epoch, deployment class, signer, digest, or hardware fingerprint. The single `version` is both the compatibility floor and the strictly-newer ordering field.

The individual operations do not all call `zarc_update_state_valid()` first. A coordinator must validate loaded/caller state rather than treating arbitrary memory as a valid state machine.

### 5.3 Operation, success, denial and mutation semantics

| Operation | Precondition/check | Success effect | Failure/denial effect |
|---|---|---|---|
| `zarc_update_state_valid` | Invariants in §5.2. | Returns true without mutation. | Returns false without mutation. |
| `zarc_update_init` | Nonnull arguments; nonzero policy fields; `boot_verified`; compatible image. | Replaces object with configured `ACTIVE`, copied policy/active image, empty candidate; returns true. | Returns false without mutation. |
| `zarc_update_stage` | Configured object and image; phase `ACTIVE`; verified metadata, eligibility and recovery; compatible candidate; newer version; different image ID. | Copies candidate, enters `STAGED`, returns `OK`. | Null/unconfigured/null image → `INVALID`; non-ACTIVE → `CONFLICT`; any fact/policy/order/ID failure → `DENIED`. These paths do not mutate. |
| `zarc_update_trial_request` | Configured object; phase `STAGED`. | Enters `TRIAL_REQUESTED`, returns `OK`. | Null/unconfigured → `INVALID`; other phase → `CONFLICT`; ineligible → `DENIED`; no mutation. |
| `zarc_update_boot_report` | Configured object and supplied image; verified and policy-compatible. | In `TRIAL_REQUESTED`, exact candidate → `TRIAL`; exact active image in any phase → clears candidate and `ACTIVE`. Both return `OK`. | Null/unconfigured/null image → `INVALID` with no mutation; unverified/incompatible → `UNAVAILABLE` + `DENIED`; any other verified compatible identity → `UNAVAILABLE` + `DENIED`. Active/candidate fields are retained on denial. |
| `zarc_update_confirm` | Configured object; phase `TRIAL`; healthy, compatible pair and eligible. | Promotes candidate directly to active, clears candidate, enters `ACTIVE`, returns `OK`. | Null/unconfigured → `INVALID`; other phase → `CONFLICT`; failed health/compatibility/eligibility → `RECOVERY_REQUIRED` + `DENIED`, candidate retained. |
| `zarc_update_prepare_confirmation` | Same as `confirm`. | Enters `CONFIRMING` without changing active/candidate, returns `OK`. | Same errors as `confirm`; failed checks enter `RECOVERY_REQUIRED` and retain candidate. |
| `zarc_update_reconcile_confirmation` | Configured object and running image; phase `CONFIRMING`; verified, confirmed, compatible and exactly equal to candidate. | Promotes running candidate to active, clears candidate, enters `ACTIVE`, returns `OK`. | Null/unconfigured/null running → `INVALID`; other phase → `CONFLICT`; any failed fact/identity check → `RECOVERY_REQUIRED` + `DENIED`, candidate retained. |
| `zarc_update_recover_boot` | Configured object and running image; verified and policy-compatible. | See the exact cases below. | Null/unconfigured/null running → `INVALID`; unverified/incompatible → `UNAVAILABLE` + `DENIED`; unexpected identity/confirmation combination → `RECOVERY_REQUIRED` + `DENIED`. |
| `zarc_update_interrupt` | Configured object. | No return value. | Null/unconfigured is a no-op. `ACTIVE`, `STAGED`, `TRIAL_REQUESTED`, or `TRIAL` becomes `RECOVERY_REQUIRED`; the other three phases are unchanged. |

The exact `zarc_update_recover_boot()` success cases are:

1. If phase is `CONFIRMING` and running identity exactly equals candidate, delegate to confirmation reconciliation using the already-verified fact and supplied `confirmed`.
2. If running identity exactly equals active and `confirmed` is true, return `OK`; clear candidate and enter `ACTIVE`, **except** in `STAGED`, where staged metadata is deliberately retained and the phase remains `STAGED`.
3. If phase is `TRIAL_REQUESTED`, running identity exactly equals candidate, and `confirmed` is false, enter `TRIAL` and return `OK`.
4. All other verified compatible cases enter `RECOVERY_REQUIRED` and return `DENIED`, including an unexpected confirmed candidate, a repeated unconfirmed trial, an unknown image, or an unconfirmed old active image.

Two observed behaviors need explicit coordinator treatment. First, `boot_report()` accepts a verified exact active image from any phase and clears the candidate; this permissive report must not bypass durable confirmation policy. Second, `confirm()` promotes directly in memory without observing bootloader confirmation; the native persist-before-confirm sequence uses `prepare_confirmation()` and `reconcile_confirmation()` instead.

### 5.4 Concrete phase and error table

| Phase | Candidate invariant | Normal next transition | Observed denial/recovery behavior |
|---|---|---|---|
| `ACTIVE` | Empty. | Eligible approved stage → `STAGED`. | `interrupt()` → `RECOVERY_REQUIRED`; verified exact-active boot report or confirmed-active recovery → `ACTIVE`. |
| `STAGED` | Nonempty, compatible, different ID, strictly newer. | Eligible trial request → `TRIAL_REQUESTED`. | Confirmed old active recovery returns `OK` but retains `STAGED`; exact-active `boot_report()` clears to `ACTIVE`; `interrupt()` → `RECOVERY_REQUIRED`. |
| `TRIAL_REQUESTED` | Nonempty candidate. | Verified exact-candidate boot report, or unconfirmed exact-candidate recovery → `TRIAL`. | Confirmed old active → `ACTIVE`; unexpected confirmed candidate → `RECOVERY_REQUIRED`; `interrupt()` → `RECOVERY_REQUIRED`. |
| `TRIAL` | Nonempty candidate. | Successful `confirm()` → `ACTIVE`; successful `prepare_confirmation()` → `CONFIRMING`. | Failed health/compatibility/eligibility → `RECOVERY_REQUIRED`; repeated unconfirmed candidate recovery → `RECOVERY_REQUIRED`; confirmed old active → `ACTIVE`; `interrupt()` → `RECOVERY_REQUIRED`. |
| `RECOVERY_REQUIRED` | Empty or valid retained candidate. | No normal stage/trial/confirm transition; approved provider recovery followed by observation. | Verified confirmed old active → `ACTIVE` and clear candidate; unverified/incompatible observation → `UNAVAILABLE`; other candidate/unknown cases remain `RECOVERY_REQUIRED`; `interrupt()` unchanged. |
| `UNAVAILABLE` | Empty or valid retained candidate. | No normal transition; recover only from approved observation. | Verified confirmed old active → `ACTIVE`; unverified/incompatible stays `UNAVAILABLE`; other cases → `RECOVERY_REQUIRED`; `interrupt()` unchanged. |
| `CONFIRMING` | Nonempty candidate. | Verified confirmed exact candidate reconciliation → `ACTIVE`. | Failed reconciliation or unconfirmed candidate → `RECOVERY_REQUIRED`; confirmed old active can return `ACTIVE`; `interrupt()` unchanged. |

`PROPOSED_DESIGN:` the coordinator exposes these seven phases without redefining them, but restricts which observed facts may drive each transition. It does not use the permissive active-image `boot_report()` path as a substitute for durable confirmation/recovery policy.

## 6. Exact observed journal and configuration-store semantics

### 6.1 Update-journal schema and 77-byte payload

`OBSERVED_IMPLEMENTATION:` [update_journal.h](../../include/zarc/update_journal.h) defines `ZARC_UPDATE_JOURNAL_SCHEMA` as `0x5a550001`. [update_journal.c](../../src/update_journal.c) defines `PAYLOAD_SIZE 77u` and serializes explicit little-endian fields, never native struct padding.

| Payload offset | Size | Encoded field |
|---:|---:|---|
| 0 | 1 | `phase` as `uint8_t` |
| 1 | 4 | `policy.target` |
| 5 | 4 | `policy.contract` |
| 9 | 4 | `policy.config_schema` |
| 13 | 8 | `policy.minimum_version` |
| 21 | 8 | `active.image_id` |
| 29 | 8 | `active.version` |
| 37 | 4 | `active.target` |
| 41 | 4 | `active.contract` |
| 45 | 4 | `active.config_schema` |
| 49 | 8 | `candidate.image_id` |
| 57 | 8 | `candidate.version` |
| 65 | 4 | `candidate.target` |
| 69 | 4 | `candidate.contract` |
| 73 | 4 | `candidate.config_schema` |

The source-verified size arithmetic is `1 + 4 + 4 + 4 + 8 + 28 + 28 = 77` bytes. Each image is `8 + 8 + 4 + 4 + 4 = 28` bytes. The enclosing configuration record supplies schema, revision, length, CRC, payload area, and commit marker; those bytes are outside the 77-byte payload.

The journal does not encode deployment class, separate release/interface/state versions, security epoch, signer identity, signature, artifact digest, hardware fingerprint, model identity, group plan, approval reference, or observation time. Revision and schema are integrity/freshness metadata, not authentication.

### 6.2 Configuration slot framing and CRC limits

`OBSERVED_IMPLEMENTATION:` [config_store.h](../../include/zarc/config_store.h) defines `ZARC_CONFIG_MAX 128u`, `ZARC_CONFIG_HEADER 20u`, and `ZARC_CONFIG_SLOT (20 + 128 + 1) = 149` bytes. `zarc_config_store` contains two byte slots, so its declared storage is 298 bytes.

| Slot offset | Size | Field and observed rule |
|---:|---:|---|
| 0–3 | 4 | Schema, little-endian `uint32_t`; zero is invalid. |
| 4–11 | 8 | Revision, little-endian `uint64_t`; zero is invalid. |
| 12–15 | 4 | Payload length, little-endian `uint32_t`; greater than 128 is invalid. |
| 16–19 | 4 | CRC-32, little-endian. |
| 20–(20+length−1) | length | Payload bytes. |
| Remaining bytes through 147 | variable | Zeroed when a record is staged; not validated as semantic data. |
| 148 | 1 | Commit marker; staged value is zero, committed value is `0xA5`. |

The reflected CRC-32 polynomial is `0xedb88320`. The source checksum covers header bytes 0–15 plus exactly the declared payload. It does **not** cover the CRC field itself, unused trailing bytes, or the commit marker. The marker is checked separately for exact `0xA5`. CRC detects accidental corruption only; it is not authentication, signer proof, replay protection, or a secure monotonic counter.

`latest()` scans valid committed slots and selects the highest revision regardless of schema. Equal highest valid committed revisions produce `CONFLICT`. A corrupt, uncommitted, zero-schema, zero-revision, oversized, or bad-CRC slot is ignored; if another valid committed slot exists, that older slot may be selected without a corruption status. A valid newer record with a different schema is not silently replaced by an older schema: loading the requested schema returns `UNAVAILABLE`.

### 6.3 Load, stage, commit and migration errors

| Operation/case | Observed return and mutation | Required coordinator disposition (`PROPOSED_DESIGN`) |
|---|---|---|
| Config load: null store/schema/output | `ZARC_CONFIG_INVALID`; no output. | Reject caller error; do not initialize from defaults. |
| Config load: no valid committed slot | `ZARC_CONFIG_UNAVAILABLE`. | Report unknown/unavailable; explicit approved initialization only. |
| Config load: equal highest committed revisions | `ZARC_CONFIG_CONFLICT`. | Stop activation, preserve bytes, record conflict, require maintenance disposition. |
| Config load: newest valid schema differs | `ZARC_CONFIG_UNAVAILABLE`; no old-schema fallback. | Require reviewed migration or recovery policy. |
| Config load: newest slot corrupt, older valid slot exists | Older valid slot may load with `OK`. | Compare revision/identity with approved deployment and observed facts; do not assume no loss occurred. |
| Config stage: null/invalid arguments, zero schema/revision, length >128, null data with nonzero length | `ZARC_CONFIG_INVALID`; no stage. | No provider side effect. |
| Config stage: latest conflict | `ZARC_CONFIG_CONFLICT`; no stage. | Quarantine conflict. |
| Config stage: revision ≤ current latest | `ZARC_CONFIG_CONFLICT`; no stage. | Do not overwrite or reuse revision; reconcile first. |
| Config stage: accepted | Writes the inactive slot, clears its marker first, then copies the first 148 bytes; selected committed record is unchanged. | Treat as uncommitted until commit and persistence succeed. |
| Config commit: invalid slot/schema/revision or staged decode mismatch | `ZARC_CONFIG_INVALID`; marker unchanged. | Do not report deployed. |
| Config commit: latest conflict | `ZARC_CONFIG_CONFLICT`; marker unchanged. | Stop and investigate. |
| Config commit: already active with same revision | `ZARC_CONFIG_OK`; idempotent. | Safe only for the same record, not as proof of physical persistence. |
| Config commit: current revision ≥ proposed | `ZARC_CONFIG_CONFLICT`; marker unchanged. | Reject stale commit. |
| Config commit: accepted | Sets `0xA5` last in the in-memory byte array. | Physical atomicity and completion remain provider responsibilities. |
| Migration prepare: bad arguments | `ZARC_CONFIG_INVALID`; if any argument guard fails, the supplied ticket is unchanged. After all argument guards pass, the ticket is zeroed before authorization, load, mapping, or staging checks. | Reject without store mutation; do not treat an early guard failure as ticket invalidation. |
| Migration prepare: unauthorized | `ZARC_CONFIG_UNAVAILABLE`; no store mutation. | Deny; authorization is external to the store. |
| Migration prepare: source load error or nonincreasing revision | Propagates load status or `ZARC_CONFIG_CONFLICT`. | No target stage; preserve source. |
| Migration prepare: mapper failure or oversize | `ZARC_CONFIG_INVALID`. | No semantic default or partial target. |
| Migration prepare: accepted | Maps bounded output, stages target schema/revision, returns a ticket; source remains visible. | Require quiescence, approval and durable commit. |
| Migration commit: malformed ticket, altered staged bytes/schema/revision/length | `ZARC_CONFIG_INVALID` or `ZARC_CONFIG_CONFLICT`. | Reject stale/tampered ticket. |
| Migration commit: current source schema/revision changed | `ZARC_CONFIG_CONFLICT`. | Re-plan migration; no stale overwrite. |
| Migration commit: already committed exact target | `ZARC_CONFIG_OK`; idempotent. | Retain ticket/evidence; no repeated side effect. |

There is no automatic semantic migration, defaulting, downgrade, or rollback API. The older slot is not exposed as a general load-by-revision rollback mechanism.

### 6.4 Update-journal load and stage errors

| Case | Observed result |
|---|---|
| Stage with invalid update state | `ZARC_CONFIG_INVALID` before config staging. |
| Stage accepted by update validation | Delegates to config stage with schema `0x5a550001`, supplied nonzero increasing revision, and exactly 77 bytes. |
| Commit | Delegates to config commit with the journal schema and supplied revision. |
| Load with null policy/output/revision | `ZARC_CONFIG_INVALID`. |
| Load config error | Propagates `OK`/`UNAVAILABLE`/`INVALID`/`CONFLICT` from config load; non-OK is returned. |
| Load payload length not 77 | `ZARC_CONFIG_UNAVAILABLE`. |
| Load policy target/contract/config-schema/minimum-version mismatch | `ZARC_CONFIG_UNAVAILABLE`. |
| Load reconstructed state invalid | `ZARC_CONFIG_INVALID`. |
| Load accepted | Sets `configured=true`, copies supplied policy, returns phase/active/candidate and committed revision with `ZARC_CONFIG_OK`. |

## 7. Observed native adapters, persistence and runtime integration

### 7.1 MCUboot test/revert adapter

`OBSERVED_IMPLEMENTATION:` [boot_update.c](../../platform/zephyr/adapters/boot_update.c) is a single-image candidate. Its `save()` calls the persistence callback before assigning the next in-memory state.

| Function | Exact observed ordering and errors |
|---|---|
| `zarc_native_request_trial` | Requires object/callback. Calls portable trial request; any non-OK becomes `-EPERM`. Persists `TRIAL_REQUESTED`; persistence failure returns its error and no boot request occurs. Calls `boot_request_upgrade(BOOT_UPGRADE_TEST)`, never permanent upgrade. On boot-request failure, applies `interrupt()` to the next state and best-effort persists `RECOVERY_REQUIRED`; returns the boot-request error. If that best-effort save fails, memory may remain `TRIAL_REQUESTED`. |
| `zarc_native_confirm_trial` | Requires configured `TRIAL`, callback, verified running identity exactly equal to candidate; otherwise `-EINVAL` or `-EPERM`. Calls prepare-confirmation. Failed health/compatibility/eligibility produces a persisted `RECOVERY_REQUIRED` denial and then `-EPERM` if persistence succeeds. Success persists `CONFIRMING` before boot confirmation. Skips `boot_write_img_confirmed()` if already confirmed; a write failure returns with `CONFIRMING` retained. Reconciles verified running identity and observed confirmation, then persists `ACTIVE`. Unexpected reconciliation failure returns `-EIO` without saving that local denial transition. |
| `zarc_native_recover_boot` | Requires configured object/running identity/callback. Calls portable recovery with verified running fact and `boot_is_img_confirmed()`. `INVALID` becomes `-EINVAL`. Persists when phase or active/candidate image IDs change; persistence failure is returned. Otherwise `OK` maps to 0 and denial to `-EPERM`. |

The adapter calls MCUboot status/request/confirmation APIs. It does not implement signature verification, a trusted boot chain, artifact/image flash writing, arbitrary module loading, or an explicit image-revert operation. Actual MCUboot behavior, trust configuration, flash layout, reset behavior, and physical recovery are `OPEN_EXTERNAL`.

### 7.2 NVS persistence adapter

`OBSERVED_IMPLEMENTATION:` [storage.c](../../platform/zephyr/adapters/storage.c) reads exactly `sizeof(zarc_config_store)` bytes and writes the whole 298-byte store, then reads it back and compares all bytes. A short/long read is `-EBADMSG`; a mismatched write/readback is `-EIO`.

`zarc_native_update_journal_persist()` performs this sequence on a copied store:

1. Reject missing context/filesystem, non-writable journal, or revision `UINT64_MAX` with `-EINVAL`.
2. Increment revision and stage the 77-byte journal record; any stage error is flattened to `-EINVAL`.
3. Write the whole store with the new record uncommitted and read it back.
4. Commit the marker in the copied in-memory store; failure disables further writes and returns `-EIO`.
5. Write the whole committed store and read it back.
6. Update the context store/revision only after both writes succeed; any write/commit failure disables further writes.

Thus one accepted persistence request makes two whole-store NVS write calls, each followed by a readback. This is not a claim of two physical flash transactions, bounded erase/program behavior, atomic power-loss commit, endurance, hold-up time, or NVS garbage-collection timing. A failure can leave the provider with the first uncommitted record or the committed record while the caller context still has the prior state; restart reconciliation is mandatory.

### 7.3 Maintenance fixture

`OBSERVED_IMPLEMENTATION:` [maintenance_fixture.c](../../platform/zephyr/runtime/src/maintenance_fixture.c) is native-simulator-only. It opens a dedicated NVS partition requiring at least two sectors, increments/readbacks a profile-derived boot epoch, loads/persists the diagnostic journal, and remounts at shutdown to compare serialized diagnostics. The source explicitly warns that the epoch is not a secure monotonic counter: cloning or losing simulator flash can reuse IDs.

The fixture does not load or reconcile `zarc_update_journal`, does not enable the MCUboot update adapter, and does not establish physical boot identity or rollback. `main.c` gates startup on maintenance open and checks maintenance close after runtime/device-worker shutdown. This is useful simulator persistence evidence, not a product update transaction.

### 7.4 Build and runtime composition facts

`OBSERVED_IMPLEMENTATION:`

- Root [CMakeLists.txt](../../CMakeLists.txt) builds `zarc_advisory` separately and includes update/journal code in `zarc_coordination`; runtime links coordination but performs no hardware update.
- [platform/zephyr/runtime/CMakeLists.txt](../../platform/zephyr/runtime/CMakeLists.txt) unconditionally includes maintenance/storage/config/diagnostic/journal/update sources, but does not include `boot_update.c`.
- [platform/zephyr/adapters/CMakeLists.txt](../../platform/zephyr/adapters/CMakeLists.txt) includes `storage.c` with `CONFIG_NVS` and `boot_update.c` with `CONFIG_MCUBOOT_IMG_MANAGER`.
- [runtime/prj.conf](../../platform/zephyr/runtime/prj.conf) enables NVS/flash-map/page-layout/Zbus/PM settings but does not enable the MCUboot image manager.
- The provider test defines an NVS configuration-remount and update-journal persist/load scenario in [provider-tests/src/main.c](../../platform/zephyr/provider-tests/src/main.c). The `zarc.native.mcuboot_compile` Twister scenario is `build_only: true`; it is not a trial/confirm/revert/power-loss behavior test.
- No current startup path loads the update journal, supplies verified running identity, calls `zarc_native_recover_boot()`, or persists update transitions before publishing I13.

### 7.5 Runtime update-status publication

`OBSERVED_IMPLEMENTATION:` [runtime.c](../../src/runtime.c) embeds one copied `zarc_update`, revision, tick and validity flag. `update_status_max_age == 0` disables the provider.

| Operation | Exact observed rule |
|---|---|
| Publish | Requires running, nonzero max age, not suspended, caller `verified`, valid update state, nonzero strictly increasing revision, and monotonic `now` not before controller/update ticks. Failure invalidates the published status. Success copies one snapshot; no queue, flash, boot, or verification side effect. |
| Read | Requires running, not suspended, valid status, nonnull outputs, `now >= update_tick`, and `now - update_tick < update_status_max_age`. Equality at max age is expired. Returns one copied snapshot. |
| Suspend | Requires `now < deadline`, no pending/owned controller effect, successful composition quiesce/suspend; then invalidates update status and releases core. |
| Resume | Requires monotonic safe time, health/schedule reset, composition resume and fresh ordered observations before admission. |
| Stop | Requires `now < deadline`, no pending/owned effect, successful quiesce if not already suspended, and composition stop. |

The current `UPDATE_STATUS` response payload in [runtime_wire.c](../../src/runtime_wire.c) is exactly 51 bytes:

| Payload offset | Size | Field |
|---:|---:|---|
| 0 | 1 | Connection/result status |
| 1 | 1 | Valid flag |
| 2 | 1 | Update phase |
| 3–10 | 8 | Revision |
| 11–18 | 8 | Active image ID |
| 19–26 | 8 | Active version |
| 27–34 | 8 | Candidate image ID |
| 35–42 | 8 | Candidate version |
| 43–50 | 8 | Sample tick |

The mandatory scope callback controls access, but the codec does not establish authentication, transit freshness, identity, or trust. This payload omits policy target/contract/config schema, deployment class, separate release/interface/state versions, security epoch, observation provenance, recovery detail, and model identity; it is not a complete I13 implementation.

## 8. Proposed C15 coordinator, compatibility, migration, rollback and reconciliation

### 8.1 Proposed R07 identity record

`PROPOSED_DESIGN:` a versioned R07 record is required per deployment unit. The logical fields below are not an approved C ABI, wire format, journal schema, or size allocation. Identifier/digest representations and numeric bounds remain A06/A01 decisions.

| Field group | Required logical fields | Rule |
|---|---|---|
| Unit/artifact identity | `unit_id`, `artifact_id`, `deployment_class`, immutable `target_id` | IDs identify records; they are not trusted signer proof. |
| Version separation | `release_version`, `interface_version`, `state_schema_version`, `security_epoch` | Never collapse into the current single `version`; compatibility rules name each field explicitly. |
| Build/publication | `build_id`, `artifact_digest`, source/toolchain/configuration references, publication/maturity reference | Digest/provenance supports trace, not authentication by itself. |
| Dependencies | Required/optional dependent unit IDs and exact compatible interface/state ranges | Multi-image plans must account for offline and mixed versions. |
| Activation/recovery | Approved activation provider/policy, eligibility prerequisites, recovery policy, rollback/anti-rollback policy | No default dynamic loading or inferred boot requirement for data-only units. |
| Persistence | Journal schema/revision, staged/committed state, migration ticket/approval reference | Persisted state is distinct from authorization and observed execution. |
| Observation | Actual running/loaded identity or explicit unknown, observation time/timebase, freshness, verifier/provider reference, confirmation/health/compatibility facts | Desired/deployed identity is never substituted for observed identity. |
| Accountability | Owner role, approval references, affected-party scope, review/evidence references | Unknown accountability blocks admission. |

### 8.2 Coordinator ownership and operations

`PROPOSED_DESIGN:` one sole-owner coordinator exists per controller or explicitly approved unit group. It serializes intents and uses copy-on-write state. It may reuse the observed portable functions for the whole-image path, but it must add unit metadata, durable-intent ordering, class providers, reconciliation, and complete I13 status.

| Coordinator operation | Required ordering and outcome |
|---|---|
| Receive intent | Validate typed request/token and affected scope; C17 authorizes principal/object/action; reject expired, replayed, out-of-scope, or unsupported class requests. |
| Establish eligibility | C05 proves required services ready, no pending/owned effects, bounded quiesce possible, and eligible maintenance mode; revalidate immediately before side effects. |
| Load and reconcile | C10 loads the newest committed journal/config; validate schema/revision/state/policy; obtain approved observed boot/provider identity; resolve `MATCH`, `MISMATCH`, or `UNKNOWN`. |
| Check compatibility | Evaluate separate release/interface/state/security-epoch policy, target, dependencies, migration plan and recovery eligibility. No implicit adapter or downgrade. |
| Stage | Build next state in a copy; persist staged/committed intent before any activation-provider side effect; failure leaves prior durable state authoritative and invalidates I13. |
| Activate | Invoke only the approved class provider in eligible mode. The observed MCUboot path requests test/revert only after durable `TRIAL_REQUESTED`. Other class providers are OPEN. |
| Observe trial | Obtain verified actual identity plus fresh health/compatibility/eligibility facts; do not infer success from the request or desired version. |
| Confirm | Persist `CONFIRMING` before provider confirmation; observe confirmation and exact candidate identity; persist `ACTIVE`; only then publish successful I13 status. |
| Recover | On denial, interruption, stale/mismatched identity, or I/O uncertainty, stop new activation, preserve evidence, invoke approved provider recovery, and reconcile from actual observation. |
| Publish status | Copy one reconciled snapshot with nonzero increasing revision and fresh tick; scope access through C17; failure/staleness yields unavailable, not fabricated state. |

### 8.3 Compatibility rules

`PROPOSED_DESIGN:`

1. Target, deployment class, unit identity, interface version, state schema, security epoch, dependencies, and recovery provider are explicit policy inputs.
2. Compatibility is exact or an explicitly approved range; there is no implicit adapter, wildcard, or best-effort match.
3. Firmware, configuration/calibration, model, boot, and interface compatibility are separate checks. A compatible firmware version does not admit an incompatible state schema or model.
4. The current strictly-newer/different-image rule is retained only for the observed whole-image path. Authorized downgrade, data-only change, module replacement, or vendor replacement requires a separate approved policy; it is not synthesized by changing `minimum_version`.
5. Security epoch and anti-rollback are distinct from release ordering. The current journal cannot enforce them because it does not encode them.
6. Multi-image activation requires a reviewed dependency plan, mixed/offline-node disposition, and per-unit observed readiness. Cross-image atomicity is not assumed.

### 8.4 State migration rules

`PROPOSED_DESIGN:`

- Migration is an explicit, authorized source-schema/revision to target-schema/revision transformation with a bounded mapper and ticket.
- Source data remains committed and visible while target data is staged. Quiescence prevents concurrent semantic change.
- Commit verifies staged bytes, schema, revision and length against the ticket and verifies that the current committed source is still exactly the ticketed source.
- A stale, altered, conflicting, unauthorized, failed, or oversize migration is rejected without silently selecting defaults or an older schema.
- Physical completion, interruption, retention, endurance, and recovery are provider duties. The in-memory marker order alone is insufficient.
- Configuration/calibration activation follows C07/C10/C05 approval and observed readiness; model migration follows §12 and does not inherit firmware approval.

### 8.5 Rollback and recovery rules

`PROPOSED_DESIGN:`

- The portable update API has no rollback function. `recover_boot()` reconciles observed state; it does not write or reset an image.
- Whole-image recovery uses the approved boot provider. The observed MCUboot candidate requests test/revert, but actual revert behavior and physical evidence are external.
- Failed trial health/compatibility/eligibility enters `RECOVERY_REQUIRED` with candidate retained. No new stage/trial is admitted until an approved observation and recovery disposition reconcile the unit.
- Confirmed active images are not downgraded through `zarc_update_stage()`, which requires a strictly newer different image. Authorized downgrade/recovery needs a separate reviewed policy and provider.
- The older configuration slot is not a public rollback API. A new reviewed migration/recovery record is required; revision monotonicity prevents simply restaging the old revision.
- Model rollback is limited to the last accepted model or `DISABLED`, with exact identity, validity/domain checks, and approval; unapproved or unevaluated artifacts are never fallback.
- Any unknown I/O outcome is reconciled from durable bytes plus observed provider facts before retry. Blind retry or duplicate activation is forbidden.

### 8.6 Actual-versus-desired reconciliation algorithm

`PROPOSED_DESIGN:`

1. Load the approved configured policy and newest committed journal/unit records; reject malformed, conflicting, stale, or unsupported schema/state.
2. Acquire a fresh observed identity from the approved boot/load provider. A remote desired-version claim is not an observation.
3. Compare observed unit/target/release/interface/state/security-epoch identity with configured, built and deployed records. Record each of the five identity stages separately.
4. If observation is unavailable/unverified, set reconciliation `UNKNOWN`, phase `UNAVAILABLE`, invalidate I13, and prohibit activation/confirmation.
5. If observation is verified but differs from the durable authorized state, preserve candidate/evidence, enter `RECOVERY_REQUIRED` as applicable, deny admission, and invoke the approved recovery policy.
6. If phase is `CONFIRMING`, only verified confirmed exact-candidate observation can promote to `ACTIVE`; otherwise recover.
7. If a trial is observed, require fresh health, compatibility and eligibility before confirmation. A successful request is not success.
8. For multi-image plans, reconcile every affected unit and the approved offline/mixed-version disposition before group readiness; local independent functions continue under their own allocation.
9. Publish I13 only after reconciliation, with revision, observation tick/timebase, freshness, provenance and explicit unknown/mismatch fields.

### 8.7 Persistence and provider failure disposition

| Failure | Observed mechanism | Proposed safe disposition |
|---|---|---|
| Journal load unavailable | No valid requested record/schema or policy mismatch. | No fabricated `ACTIVE`; report `UNAVAILABLE`; explicit approved initialization only. |
| Journal load invalid | Malformed arguments, length/state/policy data. | Quarantine bytes, preserve evidence, deny activation, require reviewed recovery. |
| Journal load/stage/commit conflict | Equal revisions, nonincreasing/stale revision, altered ticket. | Do not overwrite; stop new side effects; maintenance/conflict disposition. |
| Stage failure | Candidate not committed; prior selected record unchanged. | No activation request; retain prior phase; report failure without claiming deployed. |
| Commit failure before marker | New record remains uncommitted/invisible to `latest()`. | Do not report deployed; reconcile before any retry. |
| Persistence callback failure | Native `save()` does not assign next memory; writer may be disabled. | No boot request/confirmation; latch local I/O fault, invalidate status, reconcile durable bytes after restart. |
| First NVS write succeeds, second fails/unknown | Provider may contain committed record while caller context does not. | Treat outcome as unknown; never infer caller memory is durable truth; reload/reconcile before retry. |
| Boot trial request fails | Adapter best-effort persists `RECOVERY_REQUIRED`. | No confirmation; use approved recovery and observed identity. |
| Boot confirmation write fails | Persisted/in-memory `CONFIRMING` remains. | Do not claim `ACTIVE`; reconcile observed confirmation or recover. |
| Final reconciliation fails | Portable denial is `RECOVERY_REQUIRED`; adapter returns `-EIO` without saving that denial. | Treat persisted `CONFIRMING` as unresolved; no success publication; external/provider recovery. |
| Runtime publication rejected/expired | Status invalidated or read unavailable. | Consumers see unavailable/stale, never a desired version substituted as observed. |

## 9. Ownership, concurrency, lifetime and M5 constraints

### 9.1 Observed ownership and lifetime facts

| Object/path | Observed ownership/lifetime rule | Consequence for WP05 |
|---|---|---|
| `zarc_update` | Plain caller-owned memory; no lock or persistence. | Exactly one serialized maintenance owner; runtime receives copies only. |
| `zarc_config_store` | Caller-owned two-slot bytes; no lock, allocation, or provider semantics. | No concurrent stage/commit/load mutation; preserve bytes on conflict. |
| NVS update journal | Mounted partition belongs exclusively to the maintenance worker; writer disabled after failure. | No runtime/ISR/provider re-entry; reload/reconcile before re-enabling. |
| MCUboot adapter | Header requires sole maintenance-worker owner and approved metadata/boot trust. | No remote client directly supplies `verified` identity or confirmation. |
| `zarc_composition` | Sole-owner, non-reentrant, bounded callbacks; descriptors copied, contexts borrowed. | Contexts outlive descriptors; false init releases partial resources; false start releases; quiesce resolves accepted work. |
| Runtime | Single owner; suspend/stop require no pending/owned effect; status is one copied snapshot. | Quiesce before maintenance; invalidate stale status; resume requires fresh observations. |
| Advisory store | Caller zero-initializes and serializes every operation; storage is caller-owned and borrowed. | Storage outlives store; no internal allocation, generation, timeout, schema or concurrency protection. |

### 9.2 Proposed concurrency and lifetime contract

`PROPOSED_DESIGN:`

- One owner serializes authorize → quiesce → load/reconcile → persist intent → provider activation → observe → confirm/recover → publish. Provider callbacks must not re-enter the coordinator.
- Do not hold a shared-state lock across NVS, boot, network, or inference I/O. Copy immutable input and state, perform the side effect, then reconcile under the sole owner.
- An intent/job token is unique within an owner epoch, single-use for state transitions, and bound to target/unit/model/schema. It is not an authentication credential.
- Candidate/model/input buffers remain immutable and allocated until completion or cancellation acknowledgement. No reuse while a provider may still access them.
- Model change, suspend, reset, timeout, or retirement invalidates outstanding jobs and published advice. Late results are discarded.
- Queues, stacks, pools, cancellation latency, maximum pending jobs/updates, and retry counts require approved numeric bounds; none are inferred from source capacity constants.
- Optional C19 is `required=false` when independent deterministic operation must continue. Required-service readiness and per-service admission remain distinct.

### 9.3 M5 eligible-mode constraints

`APPROVED_ALLOCATION:` M5 maintenance uses eligible mode and reserved budgets. No uncontrolled flash/activation belongs in the critical path, and quiesce/recovery are bounded.

`PROPOSED_DESIGN:` activation is permitted only when all applicable conditions hold: approved maintenance authority; exact target/configuration; required services ready; no pending/owned effect; successful bounded quiesce; compatible state/migration/recovery plan; approved provider; fresh observed identity; and reserved resources available. Loss of eligibility before a side effect cancels the intent. Loss during an in-flight provider operation yields unknown outcome and reconciliation, not an assumed success or repeated request.

The observed composition requires `now < deadline`; runtime suspend/stop use the same strict relation. No numeric M5 deadline, stack, RAM, flash, queue, storage-time, hold-up, CPU, or energy budget is approved for C15/C19. Existing fixture periods, test stack settings, and whole-image manifest declarations are not M5 allocations.

## 10. Factual capacities, timing and resources versus approved budgets

### 10.1 Observed constants and timing semantics

| Fact | Observed value/rule | Source and limitation |
|---|---:|---|
| Update-journal payload | 77 bytes | `PAYLOAD_SIZE 77u`; excludes enclosing record header/CRC/marker. |
| Config payload maximum | 128 bytes | Per record; no variable-size record support. |
| Config header / slot / store | 20 / 149 / 298 bytes | Byte-array model; not NVS metadata, erase/program, or physical partition cost. |
| Config slots | 2 | Highest valid committed revision selected; corruption may expose older valid slot. |
| CRC coverage | Header bytes 0–15 plus declared payload | Not CRC field, unused tail, or marker; corruption detection only. |
| Update phase encoding | 1 byte | C enum order serialized; load rejects invalid reconstructed state. |
| Runtime update-status payload | 51 bytes | Limited I13 subset; frame payload maximum is 256 bytes, not an I13 budget. |
| Update-status freshness | `age < max_age`; zero max age disables | Numeric max age is configuration input, not an approved C15 budget. |
| Composition capacity | 16 services; 8 dependencies/service | Fixed source limits, not target resource approval. |
| Runtime extensions | At most 14 | Two required core/health services consume the remaining fixed capacity. |
| Composition/runtime quiesce | `now < deadline` | No measured WCET or deadline feasibility. |
| Accepted native journal persistence | Two whole-store NVS writes, each with readback | Physical transactions, timing, endurance and power-loss behavior unproven. |
| Maintenance fixture partition | At least two NVS sectors | Simulator fixture prerequisite, not product partition sizing. |
| Advisory capacity | Caller-supplied `capacity > 0` | No fixed maximum, allocation, timing or generation semantics. |
| Advisory operation | Serialized caller-owned `memmove` | No lock, timeout, schema, inference, or concurrency guarantee. |

### 10.2 Approved budgets and measured evidence

| Budget/evidence class | WP05 status |
|---|---|
| C15/C19 RAM, stack, pool, queue and flash budget | `OPEN_EXTERNAL`; no approved allocation. |
| M5 activation/recovery WCET, deadline, blocking, jitter and interference | `OPEN_EXTERNAL`; no approved workload or valid analysis. |
| NVS write/read/GC/endurance/hold-up and power-loss window | `OPEN_EXTERNAL`; no physical target evidence. |
| Advisory job latency, timeout, cancellation, memory, CPU and concurrency | `OPEN_EXTERNAL`; no provider or numeric bound. |
| Model accuracy, domain/shift, uncertainty quality and conversion equivalence | `OPEN_EXTERNAL`; no dataset or evaluation. |
| Update/AI energy and thermal fit | `OPEN_EXTERNAL`; no measurement or approved workload. |
| Candidate whole-image declarations | Native manifests declare illustrative 65536-byte RAM, 262144-byte flash, core queue 4 and bulk queue 2; these are not C15/C19 component budgets or measured fit. |
| Tool disposition | `tools/target_manifest.py` reports `budget_approval=NOT_ASSERTED`, `measurements=NOT_ASSERTED`, and `supported_admission=False` for declarations. |

Observed maxima, object sizes, simulator settings, and conditional arithmetic are not WCET, physical resource proof, energy evidence, or admission.

## 11. Proposed dynamic update sequences

The Mermaid sequences below are `PROPOSED_DESIGN` orchestration around observed portable/native calls. C17/C05/C10 startup wiring, class providers, and complete I13 publication are not currently integrated. No sequence includes ZARC firmware/image flash writing or signature verification.

### 11.1 Staging, compatible activation and trial

```mermaid
sequenceDiagram
  participant H as Authorized intent source
  participant M as Sole maintenance owner / C15
  participant A as C17 authorization
  participant L as C05 lifecycle
  participant S as C10 journal + NVS adapter
  participant B as Approved boot provider
  participant R as Runtime I13 publisher
  H->>M: Typed unit/class/target/release intent + token
  M->>A: Authorize principal, object and action
  A-->>M: Approved scoped decision
  M->>L: Establish eligible mode and bounded quiesce
  L-->>M: Ready, idle, quiesced
  M->>S: Load journal/config and reconcile observed identity
  S-->>M: Valid policy/revision/state + observed MATCH
  M->>M: Check separate compatibility, migration and recovery policy
  M->>S: Stage copied candidate state at next revision
  M->>S: NVS write uncommitted store + readback
  M->>S: Commit marker; NVS write committed store + readback
  S-->>M: Persisted STAGED intent
  M->>B: Request test/revert activation only when eligible
  B-->>M: Accepted or provider error
  M->>R: Publish reconciled fresh STAGED/TRIAL_REQUESTED status
  Note over B,M: Reset/actual boot is observed, never inferred
  B-->>M: Verified running identity + confirmation fact
  M->>M: TRIAL_REQUESTED + exact candidate becomes TRIAL
  M->>R: Publish fresh TRIAL status
```

If stage/persist fails, no boot request occurs. If eligibility or compatibility fails, no candidate is activated. If the boot provider reports an unexpected identity, the coordinator enters recovery/unavailable according to §8.6 rather than publishing the desired candidate.

### 11.2 Failed health and recovery

```mermaid
sequenceDiagram
  participant M as C15 maintenance owner
  participant H as Approved health/compatibility provider
  participant S as Journal + persistence
  participant B as Approved recovery/boot provider
  participant R as Runtime I13 publisher
  M->>H: Observe candidate health, compatibility and eligibility
  H-->>M: Fresh failed fact
  M->>M: prepare_confirmation on copied state
  M->>S: Persist RECOVERY_REQUIRED with candidate retained
  S-->>M: Persisted denial or persistence error
  M->>R: Invalidate/publish recovery status, never ACTIVE
  M->>B: Invoke approved class recovery procedure
  B-->>M: Recovery accepted or error
  Note over B,M: Actual recovery/revert behavior is provider/external evidence
  B-->>M: Verified old active identity + confirmed fact
  M->>M: recover_boot reconciliation
  M->>S: Persist reconciled ACTIVE or denial state
  M->>R: Publish only fresh reconciled outcome
```

The observed adapter does not explicitly write/revert an image. If recovery cannot be observed, status remains unavailable/recovery-required and new activation is denied.

### 11.3 Confirmation

```mermaid
sequenceDiagram
  participant M as C15 maintenance owner
  participant H as Health/compatibility/eligibility provider
  participant S as Journal + persistence
  participant B as Approved MCUboot provider
  participant R as Runtime I13 publisher
  M->>H: Request fresh trial decision
  H-->>M: Healthy, compatible, eligible
  M->>M: Verify running identity exactly equals candidate
  M->>S: Persist CONFIRMING before confirmation
  S-->>M: Persisted CONFIRMING
  M->>B: boot_write_img_confirmed if not already confirmed
  B-->>M: Success or error
  alt Confirmation write failed
    M->>R: Keep CONFIRMING/recovery status; do not claim ACTIVE
  else Confirmation observed
    B-->>M: Verified exact candidate + confirmed=true
    M->>M: reconcile_confirmation
    M->>S: Persist ACTIVE
    M->>R: Publish fresh reconciled ACTIVE status
  end
```

If confirmation is observed but final journal persistence fails, the outcome is unknown until reload/reconciliation. The adapter's `-EIO` reconciliation-denial path does not itself persist the local denial.

### 11.4 Power-interruption cut points

Actual power loss cannot rely on `zarc_update_interrupt()` having executed. After reset, the coordinator must load durable bytes and reconcile observed boot/provider state. The logical expectations below assume only the source ordering; every physical row is `OPEN_EXTERNAL`.

| Cut point | Logical last committed journal under the model | Required post-reset disposition | Evidence status |
|---|---|---|---|
| Before any journal write | Previous state. | Load previous state; do not assume candidate existed. | Physical atomicity OPEN. |
| After first NVS write of uncommitted record | Previous committed state because new marker is zero. | Ignore uncommitted candidate; compare observed identity with previous state. | NVS internal power behavior OPEN. |
| After in-memory commit but before second NVS write | Previous committed state in storage. | Same as above; caller memory is lost. | Physical write completion/hold-up OPEN. |
| After second committed NVS write | New staged/requested/confirming state. | Reconcile exact observed identity; do not infer provider side effect. | Readback is not power-loss proof. |
| After persisted `TRIAL_REQUESTED`, before boot request | `TRIAL_REQUESTED`. | Confirmed old active can reconcile to `ACTIVE`; no trial may have occurred. | Provider/reset ordering OPEN. |
| After test/revert request, before response/observation | `TRIAL_REQUESTED`. | Confirmed old active → `ACTIVE`; unconfirmed exact candidate → `TRIAL`; unexpected confirmed candidate → `RECOVERY_REQUIRED`. | Actual MCUboot behavior OPEN. |
| After failed health denial is persisted | `RECOVERY_REQUIRED`. | Invoke approved recovery; reconcile actual old/candidate/unknown identity. | Physical revert OPEN. |
| After persisted `CONFIRMING`, before boot confirmation | `CONFIRMING`. | Unconfirmed candidate reconciles to `RECOVERY_REQUIRED`. | Boot confirmation atomicity OPEN. |
| After boot confirmation, before `ACTIVE` journal | `CONFIRMING`. | Verified confirmed exact candidate promotes to `ACTIVE`. | Cross-domain commit ordering OPEN. |
| During final `ACTIVE` persistence | `CONFIRMING` or `ACTIVE`, subject to provider behavior. | Load actual record; confirmed exact candidate must reconcile before admission/publication. | Power-cut matrix required. |
| Newest slot corrupt/uncommitted, older valid slot remains | Older valid committed slot may load. | Detect lower/unknown revision against approved deployment/observation; never assume corruption is harmless. | Secure high-water/replay protection OPEN. |

## 12. Observed advisory boundary and proposed C19 lifecycle

### 12.1 Current advisory API is opaque storage only

`OBSERVED_IMPLEMENTATION:` [advisory.h](../../include/zarc/advisory.h) explicitly defines bounded caller-owned opaque bytes, no controller/domain/transport/effect interface, no dynamic allocation, and no analytics implementation.

```c
typedef enum {
 ZARC_ADVISORY_OK,
 ZARC_ADVISORY_INVALID,
 ZARC_ADVISORY_UNAVAILABLE,
 ZARC_ADVISORY_CAPACITY
} zarc_advisory_result;

typedef struct {
 uint8_t *storage;
 size_t capacity;
 size_t length;
 bool available;
} zarc_advisory_store;

bool zarc_advisory_init(zarc_advisory_store *,uint8_t *storage,size_t capacity);
zarc_advisory_result zarc_advisory_set_available(zarc_advisory_store *,bool available);
zarc_advisory_result zarc_advisory_publish(zarc_advisory_store *,const uint8_t *data,size_t length);
zarc_advisory_result zarc_advisory_read(const zarc_advisory_store *,uint8_t *out,size_t capacity,size_t *length);
```

| Operation | Exact observed behavior |
|---|---|
| Init | Requires nonnull store/storage and capacity >0; replaces store with borrowed storage/capacity, length zero, unavailable. Failure returns false. |
| Set available | Uninitialized/inconsistent store → `INVALID`; disable clears published length; enable leaves length zero; returns `OK` otherwise. |
| Publish | Uninitialized, null data or zero length → `INVALID`; unavailable → `UNAVAILABLE`; oversize → `CAPACITY` with no mutation; success uses `memmove`, supports overlap, replaces bytes/length. |
| Read | Uninitialized/null output/null length → `INVALID`; unavailable sets length zero and does not copy; insufficient capacity reports required length with `CAPACITY` and no copy; success uses `memmove` and returns length, including zero after re-enable. |

There is no schema, model/provider identity, generation, timestamp, validity, uncertainty, job token, inference, timeout, cancellation, expiry, concurrency protection, or model lifecycle. The advisory tests exercise storage boundaries, overlap, disable/re-enable, and independent deterministic runtime behavior only.

### 12.2 Proposed typed R09 job and advice schema

`PROPOSED_DESIGN:` the following is a logical in-memory contract, not implemented code, an approved ABI, a wire/persistence layout, or a numeric resource allocation. `wp05_*` names deliberately avoid colliding with the current API. Spans borrow immutable bytes for the call/job lifetime; they are never serialized as pointers. Identifier encodings, maximum lengths, ranks/dimensions, queue depths, deadlines and cancellation bounds remain OPEN.

```c
typedef struct { const uint8_t *bytes; size_t length; } wp05_span;

typedef struct {
 wp05_span provider_id;
 uint64_t provider_revision;
 wp05_span model_id;
 uint64_t model_revision;
 wp05_span artifact_digest;       /* provenance, not signer proof */
 wp05_span preprocessing_id;
 uint64_t preprocessing_revision;
 wp05_span runtime_id;
 uint64_t runtime_revision;
 wp05_span precision_id;
 wp05_span alignment_id;
 wp05_span resource_profile_id;
} wp05_model_identity;

typedef struct {
 uint32_t schema_revision;
 uint64_t job_token;
 uint64_t owner_epoch;
 wp05_model_identity requested_model;
 wp05_span schema_id;
 uint32_t schema_version;
 wp05_span input;
 uint32_t input_rank;
 wp05_span dimensions;            /* schema-defined encoding, bound OPEN */
 wp05_span units_id;
 wp05_span preprocessing_id;
 uint64_t preprocessing_revision;
 uint64_t sample_sequence;
 uint64_t sample_tick;
 uint32_t timebase_id;
 uint64_t submitted_tick;
 uint64_t deadline_tick;
 uint32_t input_quality_flags;
 wp05_span quality_details;
} wp05_advisory_job;

typedef enum {
 WP05_ADVICE_COMPLETED,
 WP05_ADVICE_INVALID,
 WP05_ADVICE_UNAVAILABLE,
 WP05_ADVICE_TIMEOUT,
 WP05_ADVICE_CANCELLED,
 WP05_ADVICE_CAPACITY,
 WP05_ADVICE_DENIED
} wp05_advice_result;

typedef struct {
 uint32_t schema_revision;
 wp05_advice_result result;
 uint64_t job_token;
 wp05_model_identity model;
 wp05_span schema_id;
 uint32_t schema_version;
 uint32_t advice_kind;
 wp05_span value;                 /* interpreted only by schema/advice_kind */
 uint32_t uncertainty_kind;
 wp05_span uncertainty;
 uint64_t input_sequence;
 uint64_t produced_tick;
 uint32_t timebase_id;
 uint64_t valid_from_tick;
 uint64_t valid_until_tick;
 uint32_t flags;                  /* includes ADVISORY_ONLY */
} wp05_advisory_advice;
```

No field is a physical handle, actuator/domain address, raw memory capability, transport privilege, boot/storage handle, or direct effect token. `job_token` correlates ownership and completion; it does not authenticate a principal. `artifact_digest` and IDs do not prove a trusted signer.

### 12.3 Proposed field validation and publication rules

| Field group | Required validation before acceptance/publication |
|---|---|
| Schema/model/provider | Exact admitted schema/provider/model/preprocessing/runtime revision; immutable identity matches approved record; no default model selection. |
| Input provenance | Known source, sequence/generation, timebase, sample age, units, shape and preprocessing revision; input bytes immutable for job lifetime. |
| Input quality | Required quality flags/details present; missing, faulted, stale, out-of-domain, or unsupported units/shape are rejected or explicitly marked unusable. |
| Resource/lifetime | Token unique in owner epoch; deadline/cancellation and memory reservations admitted; completion/cancel acknowledgement before buffer reuse. |
| Output identity | Result carries the same job token and exact provider/model/schema identity; late or mismatched results are discarded. |
| Output validity | Produced time/timebase, valid-from/until, input sequence, advice kind and uncertainty kind/value are present and internally consistent. |
| Uncertainty | Required by the selected advice schema; absent/ malformed uncertainty is not treated as certainty. No accuracy claim follows from a confidence value. |
| Atomic publication | Validate into a bounded staging buffer, then publish one complete advice snapshot; invalid/partial/expired output never replaces accepted advice. |
| Scope/privacy | C17 authorizes provider/model/data use; advice exposes no secrets, raw restricted input, unrestricted inventory, or physical control. |

### 12.4 Proposed model lifecycle

`PROPOSED_DESIGN:` model lifecycle is controlled separately from firmware update. It is not implemented by `advisory.c`, and no transition below is currently approved.

| State | Meaning | Permitted transition and required evidence |
|---|---|---|
| `DISABLED` | Default; no model selected and no inference dependency. | To `STAGED` only for an authorized immutable artifact with provider/schema/preprocessing/resource metadata. |
| `STAGED` | Artifact metadata recorded; not admitted and cannot serve jobs. | To `ADMITTED` only after exact-target authenticity/provider admission, schema/resource review and representative evaluation references; rejection returns to `DISABLED`. |
| `ADMITTED` | Exact revision evaluated and approved for the allocated configuration, but not yet serving. | To `ACTIVE` only after C15 deployment-class policy, C17 authorization, C05 readiness, fallback and observed activation checks. |
| `ACTIVE` | Selected provider may serve bounded advisory jobs. | To `FALLBACK_ONLY` on expiry, provider failure, invalid output, resource loss, or approved pause; to `RETIRED` only after jobs drain/cancel and replacement/rollback is approved. |
| `FALLBACK_ONLY` | No new inference; only last accepted advice may be consumed if still valid and in domain, otherwise no advice. | To `ADMITTED`/`ACTIVE` only through reviewed admission; to `DISABLED` when no valid accepted fallback remains. |
| `RETIRED` | Artifact is not selectable; immutable history/evidence retained. | No direct reactivation; a new reviewed admission/configuration record is required. |

Every model change invalidates outstanding jobs and stale published advice. Online learning, implicit dataset/model mutation, and unapproved revision substitution are disabled by contract. Model rollback selects only the last accepted model or `DISABLED`; it never selects an unevaluated artifact.

### 12.5 Deterministic fallback and isolation sequence

```mermaid
sequenceDiagram
  participant C as C02 deterministic consumer
  participant O as C19 optional advisory owner
  participant P as Bounded optional provider
  C->>O: Submit typed immutable job + token
  O->>O: Authorize, validate schema/input quality/domain, reserve bounded resources
  alt Admission denied, unavailable or full
    O-->>C: Explicit unavailable/denied/capacity; no advice
    C->>C: Continue deterministic function
  else Job admitted
    O->>P: Bounded job with deadline and cancellation ownership
    alt Valid completion before deadline
      P-->>O: Typed result + exact identity + uncertainty + validity
      O->>O: Validate token/schema/identity/time/uncertainty atomically
      O-->>C: Fresh advisory-only advice
    else Timeout, cancellation, invalid or late result
      O->>O: Discard partial/late result; acknowledge cancellation before reuse
      O-->>C: No new advice; retain only still-valid accepted fallback
    end
  end
  C->>C: Deterministic effect policy; AI is never physical authority
```

| Failure/isolation case | Required fallback |
|---|---|
| Provider absent/disabled | No advice; deterministic function continues. |
| Queue/capacity full | Bounded rejection/drop accounting; no unbounded queue or blocking local path. |
| Input invalid/stale/out-of-domain | Reject job; do not guess units, preprocessing or quality. |
| Timeout/cancellation | Discard partial output; release buffers only after cancellation acknowledgement. |
| Output invalid/expired/uncertainty missing | Do not publish or replace accepted advice. |
| Active model/provider failure | Use last accepted advice only if exact identity, approval, domain and validity still hold; otherwise `FALLBACK_ONLY`/`DISABLED`. |
| Optional service init/start/quiesce failure | C19 is non-required; required local service remains independently admissible. |
| Suspend/reset/model change | Invalidate jobs/advice; require fresh input and observations before new admission. |

Isolation may use a separate native worker, memory domain, process, host, or accelerator only when selected and evidenced. Job/memory/CPU/deadline/energy bounds and interference remain OPEN. There is no inference implementation in this design.

## 13. Update and AI security/safety boundaries

| Boundary | Required rule | Current gap / external owner |
|---|---|---|
| Artifact authenticity | Approved trust chain verifies artifact/signature/target before activation. | Portable flags do not verify signatures; C17/C23/C26 and boot/provider evidence OPEN. |
| Integrity | CRC detects corruption; schema/revision/state validation rejects malformed records. | CRC is not authentication, replay protection, or signer proof. |
| Replay/rollback | Separate security epoch and approved anti-rollback/recovery policy. | Current single version/minimum-version model and nonsecure simulator epoch are insufficient. |
| Boot trust | Running identity/confirmation comes from approved boot metadata/trust. | MCUboot adapter consumes supplied facts; trusted boot/physical proof OPEN. |
| Authorization | Scoped principal/object/action, eligible mode, factory/service identity, credentials and key lifecycle. | Runtime wire scope callback is mandatory but not a complete security provider. |
| Least authority | Status/advice expose semantic data only; no arbitrary memory, flash, boot, transport or actuator handle. | Complete typed I13/I15 and access policy OPEN. |
| Privacy/data policy | Input/output provenance, retention, access, decommission and supplier data rights are explicit. | C17/SUP.11/provider agreements OPEN. |
| Model authenticity/admission | Model/runtime/schema/preprocessing/precision/resource identity approved separately from firmware. | Proposed lifecycle only; no provider or evaluation. |
| Model behavior | Representative held-out data, domain/shift, uncertainty, conversion/quantization and resource/energy evidence. | No accuracy, latency, memory, energy or safety claim. |
| Deterministic independence | Unavailable/expired/failed AI cannot prevent allocated deterministic function. | Existing opaque-store test supports only a narrow independence case; typed provider stress evidence missing. |
| No online learning | Only evaluated/approved immutable revisions; monitoring does not mutate model. | No training or mutation path is implemented or authorized. |
| Safety/assurance | Product safety goals, FTTI, independence, safe state and residual risk belong to accountable approval holder. | No ASIL/SIL, ISO 26262/21434/24089/21448/8800, UN R155/R156, or qualification claim. |
| External approval | C26 coordinates supplier, regulatory, independent review and evidence allocation. | All external acceptance remains OPEN. |

For ADOPT-027/030, [candidate market applicability audit](../../tools/market_applicability.py) reconciles supplied product/configuration/revision and public baseline snapshots, explicit jurisdiction and sector scopes, topic coverage, edition and canonical requirement references, responsibility allocation, applicability proposals, and declared evidence digests. Selected vehicle-update allocations retain ADOPT-027 trace and report missing intended/configured/built/deployed/observed references. Proposed exclusions, missing topics and missing review references remain visible. [Synthetic regression tests](../../tests/market_applicability_test.py) check these boundaries. Topic labels are ZARC review prompts, not legal requirements or a complete regulatory checklist; the tool validates declarations only and never verifies legal applicability, actual configuration identity, reviewer qualifications, standards conformity or type approval. Qualified product and market review remains OPEN.

Safety and cybersecurity analyses are distinct. Cost, schedule, AI, or performance trade-offs cannot waive an allocated requirement.

## 14. Verification mapping and evidence gaps

### 14.1 C15 canonical verification mapping

All rows retain canonical `Status=BASELINED`; the associated component-catalog verification reference is `NOT RUN`. This document closes none of them.

| Z12 ID | Canonical method / gate | WP05 design contribution and missing evidence |
|---|---|---|
| ZARC-PL-025 | Review/Build / G2 | Five-class unit policy and artifact mapping proposed; actual releasable-artifact mapping and class-provider build evidence missing. |
| ZARC-ASR-006 | HIL / G4 | Pre-activation authenticity/target/dependency ordering proposed; current booleans are supplied facts and no signer/trust-chain HIL exists. |
| ZARC-ASR-007 | HIL / G2 | Per-class recovery and interruption matrix proposed; physical flash/boot/storage recovery evidence missing. |
| ZARC-ASR-017 | SIL/HIL / G4 | Separate release/interface/state/security-epoch and rollback policy proposed; current journal cannot encode/enforce it. |
| ZARC-ASR-019 | Audit/Integration / G4 | Five-stage actual-versus-desired reconciliation proposed; startup journal load/observed identity/I13 integration missing. |
| ZARC-ASR-026 | Review/HIL / G4 | Approved boot-trust boundary identified; adapter assumes verified facts and cannot close trusted-boot evidence. |
| ZARC-ASR-030 | SIL/HIL / G4 | Exact config-schema checks and reviewed migration tickets observed; cross-unit activation-boundary schema evidence missing. |
| ZARC-ADOPT-028 | SIL/HIL/Review / G4 | Multi-image dependency/mixed/offline policy proposed; no group journal, coordinator, or multi-controller test exists. |

### 14.2 C19 canonical verification mapping

| Z12 ID | Canonical method / gate | WP05 design contribution and missing evidence |
|---|---|---|
| ZARC-SYS-009 | Review/Test / G3 | Advisory-only authority and unavailable semantics proposed; no accelerator/provider implementation or test. |
| ZARC-RT-029 | Stress/HIL / G1 | Token/buffer/completion/cancellation lifetime proposed; numeric bounds, stress and HIL evidence missing. |
| ZARC-PL-018 | Contract/HIL / G2 | Provider precision/alignment/memory/timeout metadata proposed; concrete capabilities and HIL missing. |
| ZARC-ADOPT-054 | SIL/HIL/Review / G2 | Deterministic fallback/isolation proposed; only opaque optional-store independence is implemented/tested. |
| ZARC-ADOPT-056 | Contract/Test / G2 | Immutable model/schema/preprocessing/precision/runtime identity proposed; no concrete contract or test. |
| ZARC-ADOPT-057 | Measure/HIL / G2 | Exact-target resource declaration required; no memory/storage/deadline/energy/concurrency evidence. |
| ZARC-ADOPT-058 | Unit/SIL / G2 | Input provenance/quality/units/age/preprocessing fields proposed; no validator/provider test. |
| ZARC-ADOPT-059 | Contract / G2 | Output provider/model/time/validity/uncertainty/advisory fields proposed; concrete ABI/wire contract OPEN. |
| ZARC-ADOPT-061 | SIL/HIL / G4 | Model admission separated from firmware in proposed lifecycle; no authenticity/runtime/schema/resource admission evidence. |
| ZARC-ADOPT-062 | SIL/HIL / G4 | Last-accepted-or-disabled rollback proposed; no model rollback implementation/test. |
| ZARC-ADOPT-063 | Test/Review / G2 | Representative held-out evaluation required; no dataset, rights, split, result or review. |
| ZARC-ADOPT-064 | Test/Review / G2 | Operating-domain/shift/uncertainty evaluation required; no evidence. |
| ZARC-ADOPT-065 | Test/Measure / G2 | Conversion/quantization equivalence required; no evidence. |
| ZARC-ADOPT-067 | SIL/Review / G2 | Bounded monitoring without implicit mutation proposed; no model monitoring implementation. |
| ZARC-ADOPT-068 | Audit/Test / G4 | Approved immutable revisions and no online learning proposed; no audit/test evidence. |
| ZARC-ADOPT-069 | Independent review / G4 | Independent safety-related AI assurance explicitly external; no qualification claim. |
| ZARC-ADOPT-070 | Measure/Review / G2 | Pinned accuracy/latency/memory/energy evidence required; none exists and no energy-fit claim is made. |

### 14.3 Integration verification mapping

| Z12 IDs | Primary owner(s) | Canonical methods / gates | WP05 integration contribution and gap |
|---|---|---|---|
| ZARC-PL-024 | C08 | Integration/Audit / G2 | Five identity stages and mismatch/unknown outcomes proposed; product integration evidence missing. |
| ZARC-SVC-003, SVC-004, SVC-005, SVC-006, SVC-007, SVC-011, SVC-013 | C05 | SIL; Unit/SIL; Contract; HIL; SIL; Review/Unit; SIL/HIL/Analysis / G1 | Quiesce/readiness/rollback/resume/reset/independent-failure integration proposed; exact update lifecycle tests missing. |
| ZARC-SVC-010, SVC-027 | C10 | Review/SIL/HIL / G1; HIL/Analysis / G3 | Slot/migration/interruption design mapped; physical consistency, hold-up and power-loss evidence missing. |
| ZARC-ASR-005, ASR-014, ASR-027, ASR-029; ADOPT-009, ADOPT-029, ADOPT-077 | C17 | ASR rows: Review/Integration, Contract/Review/Measure, Review/Integration, Review/Contract / G4; ADOPT-009 and ADOPT-077: Integration/Test/Review and Interop/Review / G2; ADOPT-029: Review/Test / G4 | Authorization, crypto agility, decommission, privacy, factory identity and service history boundaries mapped; concrete security/provider evidence missing. |
| ZARC-ASR-004 | C12 | Contract / G4 | Credential/trust-provider interface boundary noted; concrete authenticated update/advice contract missing. |
| ZARC-ADOPT-005 | C07 | Test/Review/HIL / G2 | Calibration/data activation identified as a separate class; exact calibration activation evidence missing. |
| ZARC-PL-008, VER-002, VER-003 | C23 | Audit; Audit; Audit/Test / G2 | Exact source/build/provenance identity required; publication/signing and deployed-artifact reconciliation missing. |
| ZARC-VER-004, VER-005 | C25, C22 | Audit / G2; Review / G2 | Reproducible evidence and review boundaries mapped; raw physical/model evidence missing. |
| ZARC-ASR-001, ASR-003, ASR-009, ASR-011; ADOPT-024, ADOPT-025, ADOPT-026, ADOPT-027, ADOPT-030, ADOPT-031 | C26 | ASR rows: Review / G4; ADOPT-024: Independent review / G4; ADOPT-025: Review/Audit / G4; ADOPT-026 and ADOPT-027: Review / G4; ADOPT-030: Review / G4; ADOPT-031: Audit/Test / G4 | External assurance/regulatory allocation recorded; no independent assessment or approval. |
| ZARC-HOST-015 | C18 | Integration/Review / G3 | Optional fleet rollout pause mapped to intent, not local physical authority; host/fleet integration evidence missing. |

### 14.4 Existing source/test coverage and its limits

The following scenarios are present in tracked test/build sources. They were source-inspected for this document; task-level desktop regression results are recorded in [ARCHITECTURE-COMPLETION.md](ARCHITECTURE-COMPLETION.md), and no Twister, physical or requirement-acceptance result is asserted here.

| Existing evidence source | What it exercises | What it does not establish |
|---|---|---|
| [update_journal_tests.c](../../tests/update_journal_tests.c) | Stage/commit/load, uncommitted revision invisibility, wrong policy, confirmation denial, staged retention, trial recovery, confirmed promotion, repeated unconfirmed trial and unverified identity. | Every API/state/error combination, physical persistence, boot behavior, security epoch, deployment classes, or acceptance. |
| [supervision_tests.c](../../tests/supervision_tests.c) | Config load/stage/commit visibility, revision conflict, schema change and fallback to older valid slot after newest payload corruption. | CRC attack resistance, physical atomicity, endurance, power loss, or semantic rollback. |
| [config_migration_tests.c](../../tests/config_migration_tests.c) | Unauthorized/no-mutation, mapper failure, source visibility, altered staged ticket conflict, successful/idempotent commit and no old-schema fallback. A source-changed stale ticket is not directly exercised. | Physical migration interruption, real schema semantics, approval, or rollback. |
| [advisory_tests.c](../../tests/advisory_tests.c) | Init, capacity, atomic oversize rejection, overlap, disable/re-enable and narrow optional-store/runtime independence. | Model lifecycle, inference, job admission, uncertainty, expiry, timeout, cancellation, accuracy, resources or energy. |
| [composition_tests.c](../../tests/composition_tests.c), [runtime_tests.c](../../tests/runtime_tests.c), [runtime_extension_tests.c](../../tests/runtime_extension_tests.c), [independent_service_test.c](../../tests/independent_service_test.c) | Dependency order, lifecycle restrictions, optional-service independence, extension admission and local behavior. | C15/C19 integration, M5 budgets, physical activation/recovery or model provider isolation. |
| [runtime_wire_tests.c](../../tests/runtime_wire_tests.c) | Scoped status, unavailable status, publication, duplicate-revision invalidation and expiry at max age. | Authentication, full I13 fields, transit freshness, update side effects or physical identity. |
| [provider-tests/src/main.c](../../platform/zephyr/provider-tests/src/main.c) | Native-simulator NVS configuration remount, staged/committed visibility, update-journal persist/load and diagnostic remount. | Power cut, real flash/NVS endurance/GC/hold-up, bootloader trial/confirm/revert or physical hardware. |
| `zarc.native.mcuboot_compile` in [provider-tests/testcase.yaml](../../platform/zephyr/provider-tests/testcase.yaml) | Build-only MCUboot-related compile scenario. | Runtime activation, signature/trust, confirmation, revert or interruption behavior. |
| [tools/build_evidence.py](../../tools/build_evidence.py), [tools/verify_evidence.py](../../tools/verify_evidence.py), [tools/target_manifest.py](../../tools/target_manifest.py) | Exact artifact/source hashes, fail-closed evidence structure and declaration validation. | Engineering acceptance, approved budgets, measured resources, physical evidence or independent review. |
| [ci.yml](../../.github/workflows/ci.yml), [zephyr.yml](../../.github/workflows/zephyr.yml), [design.yml](../../.github/workflows/design.yml) | Defined desktop/native/documentation workflows and pinned Zephyr v4.2.0 native simulator evidence collection. | A result not actually run/reviewed; physical hardware, model evaluation or qualification. |

### 14.5 Required additional verification cases

| Missing case class | Required evidence before affected admission |
|---|---|
| Portable state/error exhaustiveness | Every phase × API × null/unconfigured/invalid/false fact/incompatible/equal/lower/same-ID/unexpected identity case; mutation and no-mutation assertions; byte-level enum/state boundary tests. |
| Journal byte schema | Golden 77-byte vectors, every offset/width, wrong length, bad CRC, corrupt newest/older slot, equal revision, schema/policy mismatch and invalid reconstructed phase. |
| Persistence failure injection | Failure before/after each stage, marker, first write, readback, second write and context update; unknown-outcome reload/reconcile; no duplicate provider side effect. |
| Physical power loss | Calibrated cut points across NVS writes, boot request, trial, confirmation and final commit on exact target flash; hold-up/endurance/GC/retention evidence. |
| Boot/provider trust | Approved signature/trust-chain verification, wrong target, rollback/security epoch, cloned/lost storage, unexpected confirmed candidate and actual MCUboot revert behavior. |
| Deployment classes | Whole image, multi-image mixed/offline, approved isolated-module mechanism, data-only migration and vendor replacement procedures with observed identity. |
| M5 timing/resources | Exact runnable/callback inventory, blocking/interference analysis, stack/RAM/flash/queue measurements, reserved-budget comparison and overload behavior. |
| Advisory contract | Golden job/advice vectors, schema/model/token mismatch, invalid quality/units/age, missing uncertainty, expiry, late result, cancellation and buffer-lifetime stress. |
| Model evaluation | Rights/provenance and held-out split, domain/shift/uncertainty, conversion/quantization equivalence, pinned accuracy/latency/memory/energy and independent review where allocated. |
| Security/privacy | Scoped authorization, replay, key lifecycle, credential compromise, data retention/decommission, supplier trust and authorized defensive tests. |
| Independence/assurance | Required reviewer competence/independence, exact configuration and raw evidence hashes, external supplier/regulatory acceptance and residual-risk disposition. |

Native simulator success is not physical flash, NVS, bootloader, power-loss, energy, model, safety, or qualification evidence.


For PL-018, [candidate accelerator comparison](../../tools/accelerator_comparison.py) validates declared versioned fixed-int32 provider capabilities, operation coverage, exact input/result identities, output units and tolerance, alignment and supplied memory/timeout observations. It distinguishes missing, unsupported and failed cases, and compares common-operation outputs using integer differences. [Synthetic regression tests](../../tests/accelerator_comparison_test.py) cover exact boundaries and invalid or incomplete results. This is off-target evidence preparation; actual provider execution, precision selection, approved tolerances, resource measurement, independent comparison and physical conformance remain OPEN. No accelerator, model execution or control authority is introduced.

## 15. Open deltas and A01–A07 impact

### 15.1 Open design/implementation deltas

These package-local IDs use the `WP05-D` prefix. They are not the integrated completion record's D01–D15 identities. The authoring-only license-allocation delta was resolved by the integration change: [REUSE.toml](../../REUSE.toml) now includes this document.

| Delta | Status and required closure |
|---|---|
| WP05-D01 — R07 identity richness | `OPEN`: current image has one version and no class/security epoch/separate versions/observation provenance. Approve versioned schema and migration. |
| WP05-D02 — Deployment-class providers | `OPEN`: only whole-image decision/adapter candidates exist. Approve multi-image, isolated-module, data-unit and vendor-service procedures or explicitly exclude them by scope. |
| WP05-D03 — Native startup reconciliation | `OPEN`: runtime does not load/reconcile the update journal or call boot recovery. Implement only after provider/ownership approval. |
| WP05-D04 — Physical persistence/activation | `OPEN_EXTERNAL`: NVS/MCUboot atomicity, flash/boot trust, hold-up, endurance and power-cut behavior unproven. |
| WP05-D05 — Complete I13 | `OPEN`: current 51-byte status omits required identity/security/recovery/provenance fields. Approve typed local/wire contract and access policy. |
| WP05-D06 — M5 budgets | `OPEN_EXTERNAL`: no approved timing/resource/energy allocation or exact runnable inventory. |
| WP05-D07 — R09/advisory implementation | `OPEN`: current API is opaque storage; typed job/advice/provider/cancellation contract not implemented. |
| WP05-D08 — Model lifecycle/evaluation | `OPEN_EXTERNAL`: authenticity, provider admission, datasets, accuracy/domain/uncertainty/conversion/resource/energy evidence and approval absent. |
| WP05-D09 — Optional feature exclusion | `OPEN`: runtime links several facilities unconditionally and does not include boot adapter; selected/minimal binary and map proof missing. |
| WP05-D10 — Rollback semantics | `OPEN`: no portable rollback, data rollback, module rollback or model rollback implementation; approved policies required. |
| WP05-D11 — Test/evidence coverage | `OPEN`: exhaustive state/error, failure-injection, physical and model cases listed in §14.5 are absent. |
| WP05-D12 — Review/independence | `OPEN_EXTERNAL`: accountable designer/reviewer, security/safety/model reviewers and required independence are not assigned. |

### 15.2 Configuration-admission gates

| Gate | Current state | WP05 impact and exit evidence |
|---|---|---|
| A01 | OPEN | Approve exact configuration/program scope, affected parties, deployment classes, optional AI selection, unit ownership and interface authority. |
| A02 | BLOCKED | Resolve native graph, C15/C19 owners/workers, boot/storage/provider bindings, selected/disabled code/data and actual binary/map inclusion. |
| A03 | BLOCKED | Approve applicability/product facts and exclusions for update, coordinated update, AI, safety-related AI, host/fleet and physical targets. |
| A04 | BLOCKED | Complete runnable/interrupt/callback inventory, workload, blocking/cancellation and valid timing/interference analysis for M5 and advisory jobs. |
| A05 | BLOCKED | Approve and measure startup, CPU, RAM, flash, queues, stack, storage and energy budgets; declarations alone do not exit the gate. |
| A06 | OPEN | Approve concrete I07/I13/I15 and R07/R09 schemas, lifecycle bounds, tokens, fallback, authority, data/access/privacy and provider contracts. |
| A07 | OPEN | Approve exact verification procedures, physical/model/security cases, evidence allocation, reviewers and independence. |

Any unresolved applicable gate blocks affected WP05 implementation/admission. Unrelated admitted work may continue; no gate is closed by this document or by structural validation alone.

## 16. Mission, process scope and lifecycle trade-offs

### 16.1 Ten-dimension mission drift gate

| Mission dimension | WP05 disposition | Evidence/rationale and remaining gap |
|---|---|---|
| Open and vendor-neutral | PASS at design stage | Public portable contracts and replaceable native boot/storage/model providers; no new proprietary dependency. Concrete supplier evidence remains OPEN. |
| Deterministic and reliable | OPEN | Sole ownership, bounded fallback and explicit failure states designed; timing, queues, cancellation, physical recovery and reliability unproven. |
| Safety and cybersecurity | OPEN | Least-authority/advisory boundaries preserved; trust chain, authorization, TARA/safety allocation and independent evidence external. |
| Observable and accessible | OPEN | Five identity stages, freshness and scoped status designed; complete I13/I15, access policy and observed integration missing. |
| Interoperable | OPEN | Separate typed versioned contracts proposed; exact ABI/wire, independent peers and compatibility evidence missing. |
| Evolvable | OPEN | Per-class deployment/migration/recovery and model lifecycle designed; implementation, rollback and long-term support evidence missing. |
| Architecture independence | PASS at design stage | Reuses Zephyr/NVS/MCUboot candidates and portable logic; no duplicate scheduler, loader, persistence, update or inference stack is introduced. |
| Intelligent embedded readiness | OPEN | Optional advisory-only typed boundary and deterministic fallback proposed; no provider, evaluation, resource/energy evidence or qualification. |
| Lifecycle economics | OPEN | Trade-offs recorded below; no measured cost, energy, support or field-saving evidence. |
| Scope fidelity | OPEN | C15/C19 and named integrations preserved without changing acceptance; A01–A03 scope/applicability unresolved. |

Overall mission impact is not an admission pass. The applicable OPEN dimensions block affected implementation/release gates.

### 16.2 Process scope

| Process area | WP05 work-product contribution | Status |
|---|---|---|
| SYS.2–SYS.5 | Static/dynamic boundaries, identity/deployment classes, integration and verification allocation. | Subordinate design only; system integration/validation not performed. |
| SWE.1–SWE.3 | Requirement/interface analysis, component/state/error/lifetime/resource detailed design. | This document; review/approval OPEN. |
| SWE.4–SWE.6 | Unit/component/software verification mapping and missing cases. | Plan/source review only; C tests and acceptance not run. |
| SUP.8 / SUP.9 / SUP.10 | Exact baseline/source identity, open deltas and no normative change. | Baseline unchanged; findings require project tracking/approval. |
| MAN.3 / MAN.5 | Scope, gates, dependencies, risks and trade-offs. | Accountable assignees, estimates, dates and residual-risk acceptance OPEN. |
| MLE.1–MLE.4 / SUP.11 | Conditional advisory intended behavior, model/provider allocation, data/evaluation/lifecycle boundaries. | Apply only if ML is selected/responsible; no training, evaluation or approval performed. |
| SEC.1–SEC.4 | Conditional security goals, least authority, verification and validation allocation. | Concrete risk treatments and authorized evidence OPEN. |
| C26 external assurance | Supplier/regulatory/independent review and product approval allocation. | `OPEN_EXTERNAL`; no conformity or capability-level claim. |

### 16.3 Lifecycle cost and architecture trade-offs

| Alternative | Potential lifecycle benefit | Cost/risk and WP05 decision |
|---|---|---|
| Whole image vs multi-image | Whole image simplifies identity/recovery; multi-image can reduce replacement scope. | Multi-image adds dependency plans, mixed-version handling, storage and coordination assurance. Keep whole image default; admit multi-image only with evidence. |
| Bundled firmware/config vs data-only migration | Bundling can reduce compatibility combinations; data-only change can isolate calibration/configuration evolution. | Data-only requires explicit schema/migration/approval and does not imply boot evidence. Separate data units with reviewed tickets. |
| Isolated module vs whole-image replacement | Module replacement may reduce field scope. | Loader/isolation/state-transfer/security evidence can dominate cost; no arbitrary hot loading. Use only an approved isolated mechanism. |
| Remote update vs vendor service replacement | Remote update can reduce service visits; vendor replacement may support non-updatable equipment. | Remote trust/recovery and supplier/service provenance both cost assurance. Select per unit; retain replacement history. |
| Two-write NVS journal vs unproven simpler scheme | Staged-then-committed ordering preserves prior selection in the logical model. | Extra writes/readback, wear/GC/timing and physical interruption remain unmeasured. Do not claim cheaper or durable until target evidence. |
| Separate release/interface/state/security epochs vs one version | Separate fields reduce unsafe compatibility conflation and support long-term evolution. | Larger records, migration and policy complexity. Required by R07/ASR-017; current 77-byte schema is insufficient. |
| Optional AI vs compulsory inference | Optional AI preserves deterministic edge operation and supplier choice. | Model evaluation, monitoring, privacy, resource/energy and fallback assurance add lifecycle cost. Keep optional and disabled by default. |
| Last accepted advice fallback vs immediate disable | Valid fallback may preserve advisory availability. | Stale/out-of-domain advice can mislead; exact identity/domain/validity checks and deterministic authority are mandatory. Otherwise disable. |
| Test/revert vs permanent upgrade | Test/revert preserves a recovery path after failed trial. | Additional trial/observation/confirmation states and reboot behavior require evidence. Current adapter never requests permanent upgrade directly. |

No monetary saving, energy reduction, reliability improvement, accuracy, or qualification is asserted. Equivalent-scope measurements, negative results, supplier/support costs, field recovery, migration effort, tooling, licensing, privacy and assurance costs remain required for lifecycle economics.

### 16.4 Additional supporting interface handoffs

Primary I13/I15 contracts are defined in this package. The following supporting allocations preserve deployment and advisory boundaries.

| Interface | WP05 supporting obligation |
|---|---|
| I03 | C15/C19 publish update and advisory state as read-only observations with artifact/model identity, epoch, quality and validity. Protected data and unsupported claims are never fabricated as healthy observations. |
| I05 | C15 coordinates activation, trial and recovery eligibility with C05 and C10. Deadlines, failed transitions and rollback receipts are explicit; journal presence alone does not prove actual running identity. |
| I11 | Update, boot, storage and advisory placement require exact flash, power, reset, memory and approved security-epoch facts. Unknown required HSI facts block deployment admission. |
| I14 | C15 update authorization and C17 policy consume authenticated approval references and decision provenance. A caller-provided approval string, CRC or journal marker is not authentication, signing or anti-rollback proof. |
| I16 | Update, recovery and model-evaluation records carry exact artifact/configuration/binary identity, raw hashes, uncertainty, verdict and reviewer. Simulation or portable decision-model results are not physical recovery evidence. |
| I18 | C15/C19 safety, cybersecurity, regulatory, supplier and lifecycle assumptions are allocated to C26/C24 review records. Missing agreement, independence or qualification evidence remains OPEN and blocks the affected claim. |

## 17. Verified source register and authoring checks

### 17.1 Source register

| Reference | Verified source and symbols/records used |
|---|---|
| S01 | [update.h](../../include/zarc/update.h), lines 5–27; [update.c](../../src/update.c), `compatible`, `same`, `zarc_update_state_valid`, init/stage/trial/boot/confirm/prepare/reconcile/recover/interrupt. |
| S02 | [update_journal.h](../../include/zarc/update_journal.h), schema/API; [update_journal.c](../../src/update_journal.c), `PAYLOAD_SIZE`, `put_image`, stage/commit/load and exact offsets. |
| S03 | [config_store.h](../../include/zarc/config_store.h), constants/status/migration types; [config_store.c](../../src/config_store.c), `crc`, `checksum`, `decode`, `latest`, load/stage/commit and migration ticket checks. |
| S04 | [boot_update.h](../../platform/zephyr/adapters/boot_update.h), ownership/persistence contract; [boot_update.c](../../platform/zephyr/adapters/boot_update.c), `save`, trial request, confirmation and recovery ordering. |
| S05 | [storage.h](../../platform/zephyr/adapters/storage.h), journal context/ownership; [storage.c](../../platform/zephyr/adapters/storage.c), exact-size NVS read/write/readback and two-write journal persistence. |
| S06 | [maintenance_fixture.h](../../platform/zephyr/runtime/src/maintenance_fixture.h), simulator-only boundary; [maintenance_fixture.c](../../platform/zephyr/runtime/src/maintenance_fixture.c), boot epoch, diagnostic load/persist/remount and nonsecure-counter warning. |
| S07 | [advisory.h](../../include/zarc/advisory.h), result/store/API and opaque-storage warning; [advisory.c](../../src/advisory.c), init/availability/publish/read semantics. |
| S08 | [composition.h](../../include/zarc/composition.h), 16/8 limits, states, callbacks and borrowed contexts; [composition.c](../../src/composition.c), configure/start/quiesce/suspend/resume/stop/admission. |
| S09 | [runtime.h](../../include/zarc/runtime.h), embedded status/config/lifecycle; [runtime.c](../../src/runtime.c), init extension bound, publish/read/invalidate/suspend/resume/stop; [runtime_wire.h](../../include/zarc/runtime_wire.h), scope boundary; [runtime_wire.c](../../src/runtime_wire.c), 51-byte `UPDATE_STATUS`. |
| S10 | [update_journal_tests.c](../../tests/update_journal_tests.c), [supervision_tests.c](../../tests/supervision_tests.c), [config_migration_tests.c](../../tests/config_migration_tests.c), [advisory_tests.c](../../tests/advisory_tests.c), [composition_tests.c](../../tests/composition_tests.c), [runtime_tests.c](../../tests/runtime_tests.c), [runtime_wire_tests.c](../../tests/runtime_wire_tests.c), [runtime_extension_tests.c](../../tests/runtime_extension_tests.c), [independent_service_test.c](../../tests/independent_service_test.c). |
| S11 | [provider-tests/src/main.c](../../platform/zephyr/provider-tests/src/main.c), `test_nvs_configuration_remount`; [provider-tests/testcase.yaml](../../platform/zephyr/provider-tests/testcase.yaml), build-only MCUboot scenario. |
| S12 | [root CMakeLists.txt](../../CMakeLists.txt), [runtime CMakeLists.txt](../../platform/zephyr/runtime/CMakeLists.txt), [adapters CMakeLists.txt](../../platform/zephyr/adapters/CMakeLists.txt), [runtime prj.conf](../../platform/zephyr/runtime/prj.conf), [runtime main.c](../../platform/zephyr/runtime/src/main.c), maintenance startup/shutdown gates. |
| S13 | [interface-catalog.json](../realization/interface-catalog.json), I07/I13/I15; [reference-design.json](../realization/reference-design.json), deployment policy model/R07/R09/A-SRC-04; [component-catalog.json](../realization/component-catalog.json), C05/C10/C15/C17/C19/C23/C26. |
| S14 | [SOFTWARE-ARCHITECTURE.md](../realization/SOFTWARE-ARCHITECTURE.md), static/dynamic update and AI boundaries, M5 table, retained-source assessment and WP05 handoff. |
| S15 | [tools/build_evidence.py](../../tools/build_evidence.py), [tools/verify_evidence.py](../../tools/verify_evidence.py), [tools/target_manifest.py](../../tools/target_manifest.py), [native companion manifest](../../config/targets/native-sim-companion.json). |
| S16 | [ci.yml](../../.github/workflows/ci.yml), [zephyr.yml](../../.github/workflows/zephyr.yml), [design.yml](../../.github/workflows/design.yml), [verify_baseline.py](../verify_baseline.py), [verify_documentation.py](../verify_documentation.py), [verify_realization.py](../verify_realization.py). |

### 17.2 Authoring validation record

| Check | Command/scope | Result |
|---|---|---|
| Frozen baseline and derived records | `python -B docs/verify_baseline.py` | PASS — 267 requirements, 5 findings, 101 applicability expressions; controlled identities and derived records synchronized. |
| Markdown tables, local links and diagram synchronization | WP05-scoped structural check; repository-wide validation recorded in the integrated completion record | WP05-scoped check PASS — 39 tables, 98 repository links. Final repository-wide documentation/publication verdicts are reported only after the observed-API artifacts and all package documents are present. |
| Realization/catalog structural allocation | `python -B docs/verify_realization.py` | PASS — 267 primary allocations, 28 responsibility areas, 18 interface families; structural/negative checks passed, not semantic approval. |
| Desktop C/CTest and Zephyr/Twister | Integrated task-level execution, not WP05 acceptance | This package changes no C/configuration behavior. Local desktop regression results are recorded in the integrated completion record; no Zephyr/Twister, physical or model evidence is claimed here. |
| Repository status | `git status --short` and tracked diff review | Historical authoring record: WP05 changed documentation only. The integrated package was subsequently committed and pushed in `c626d68`; current review-fix state is recorded in the integrated completion record. |

A validator PASS checks only its stated structure. It does not close A01–A07, any Z12 verification, model evaluation, physical power-loss/NVS/flash/bootloader evidence, external approval, safety/cybersecurity qualification, or lifecycle-cost claims.

### Isolated advisory contract verification increment — ADOPT-056, ADOPT-058, ADOPT-059, ADOPT-068

The [supplier admission tool](../../tools/supplier_admission.py) now includes executable offline candidate contract checks and the [release engineering regression](../../tests/release_engineering_test.py) exercises positive and negative cases. These checks do not modify the existing opaque advisory store or add model loading, inference, network access or any physical authority. They implement a deliberately narrow synthetic reference contract, not the general proposed ABI above.

| Contract | Candidate allocation and checks |
| --- | --- |
| Artifact identity | Exact declared provider/model revision, artifact digest, schema, preprocessing, runtime, precision, source, unit and timebase; fixed two-element signed integer shape, read-only advisory operation, supplied fixture bytes limited to 4096. The actual byte digest is checked; no signer authenticity inferred. |
| Input | Serialized fixture with explicit epoch/job/sequence and monotonic sample tick; exact source/unit/preprocessing/timebase, valid quality, two bounded integer values, declared maximum age. Missing, future, stale, fault or mismatched inputs cannot yield usable advice. |
| Output | Exact contract identity, same epoch/job/input sequence, ordered produced/validity ticks, declared maximum validity and confidence threshold. Confidence is represented in integer permille; it is not evidence of accuracy. Expired, future-validity, mismatched or low-confidence advice yields no value. All outcomes explicitly deny physical state confirmation and authority. |
| Change audit | Increasing model revision and changed digest; evaluation and review declarations must identify that exact revision. Review references the canonical evaluation-record digest; unevaluated, altered or mismatched records are rejected. No deployment or online-learning authorization follows. |

Fixture numeric bounds and identities are synthetic only and do not allocate production resources or behavior. The caller supplies the current epoch and clock; actual monotonic-time acquisition, replay prevention across jobs, concurrent handoff, selected provider operation, privacy, approved resource budgets, independent evaluation, interoperability and admission remain OPEN. The tests do not establish product acceptance.

### Offline cohort and model recovery decision fixtures

The [candidate contract tool](../../tools/supplier_admission.py) implements an offline, bounded cohort evaluator for ADOPT-028. Nodes declare original and target versions and exact compatible version pairs for each acyclic dependency. Complete observations identify actual reported state/version and health; unknown installed versions remain unknown. A staged node is eligible only for review after prerequisites are observed installed and its hypothetical target version is compatible with every adjacent node's observed version. Unavailable, failed, interrupted or recovered observations or incompatible/unknown version pairs pause all eligibility. No activation is performed and no actual compatibility is inferred from version labels.

For ADOPT-062 an isolated recovery fixture selects only the declared exact last-accepted model digest if the current firmware is in its explicit compatibility set; otherwise the proposed advisory state is disabled. The observed digest remains separate from the proposed digest, and a match does not establish completed recovery or approval. [Regression fixtures](../../tests/release_engineering_test.py) cover mixed versions, interruption, dependency cycles, offline nodes, health failure, recovery and unsupported rollback. Actual authenticated artifact provenance, independent deployment evidence, native recovery and admission remain OPEN.

### Isolated advisory resource and monitoring replay

The [resource arithmetic tool](../../tools/resource_headroom.py) adds a synthetic declaration for SYS-009, RT-029 and ADOPT-057: target/owner, advisory-only authority, unavailable/no-effect fallback, active and queued slot bounds, maximum job validity and explicit resource budgets. Conservative accounting reserves local resources, fixed advisory allocations and each per-job quantity for all outstanding slots. It rejects queue replay when any declared budget is exceeded. Execution and energy quantities must describe the same declared accounting window; no unit conversion, energy or execution measurement is inferred. Numeric examples are test fixtures rather than target budgets.

The offline replay records candidate queue/running/declared completion, capacity, timeout, provider unavailable and reset outcomes; epoch and token ordering reject stale events, queued starts follow oldest-token order, and new submissions cannot bypass waiting work. Deadline expiry precedes completion at the same tick. The replay does not execute, cancel or synchronize jobs or establish actual buffer ownership. Independent local-function scheduling, target resource measurement, cancellation and reset acknowledgement, native provider integration and acceptance remain OPEN.

For ADOPT-067, a bounded fixed-window category-count monitor uses exact integer threshold comparison, discards partial windows at sequence gaps, reports late windows and retains only the configured number of summaries. It never trains, updates or activates a model. [Regression fixtures](../../tests/resource_headroom_test.py) cover exact resource boundaries, overbudget rejection, authority refusal, queue and expiry outcomes, synthetic distribution deviation and summary retention. Actual model, data policy, processing delay, timebase and independent evaluation remain OPEN.

### Pinned advisory evaluation preparation

The [offline arithmetic and evidence tool](../../tools/resource_headroom.py) also supports `--evaluation-plan PLAN --dataset DATASET --evaluation-results RESULTS` as a separate input mode. It is an executable preparation step for ADOPT-063, ADOPT-064, ADOPT-065 and ADOPT-070, not an actual model evaluation or a product acceptance test. The plan identifies a declared workload, target, timebase, units, provenance and rights references, two or three exact model-artifact identities including a reference, repetitions, integer output-error and reference-difference tolerances, and SHA-256 digests of the dataset and supplied results.

The dataset inventory identifies development and held-out samples by unique ID, source group, input digest, condition and fixed-unit truth. A source group or identical declared input digest cannot cross the split. Held-out conditions must cover nominal, degraded, outside-domain and unknown observations. In this narrow candidate contract the nominal and degraded cases require advice within declared tolerance; outside-domain and unknown cases require fallback or unavailability without a value. Exact result membership covers every held-out sample, variant and repetition; unknown, duplicate or mismatched artifact records are rejected. Numerical errors, variant differences, fallback counts and missing measurement rows are reported per variant and condition. Supplied latency, peak memory and energy observations retain declared units, with exact rational mean and sample variance; missing measurements remain missing. A nonpassing numerical criterion or incomplete measurement inventory produces a nonzero process exit. Structural/digest errors are rejected separately.

[Regression tests](../../tests/resource_headroom_test.py) cover exact thresholds, split leakage, identity mismatch, missing rows, fallback violations, supplied-value statistics and CLI failure. Digest identity and declared provenance/rights are not authenticity or rights verification. No inference, accelerator execution, physical measurement, independent reproduction, benchmark submission or approval is asserted. Actual lawful representative data, group assignment quality, operating-domain/scenario approval, independently generated model results, selected hardware/provider and method review remain OPEN. Keep the four canonical trace dispositions open until the required evidence exists.

### D12 optional synthetic advisory inference experiment

The [dependency-free integer linear fixture](../../tools/lab/virtual_advice.py) executes actual bounded arithmetic on at most eight artificial dimensionless features. Model identity is derived from the exact declared coefficient and domain tuple. Inputs have a fixed synthetic profile and quality, bounded integer domain, explicit sample/evaluation ticks and expiry. Unsupported, invalid, expired or out-of-domain observations never yield a score. The typed advisory result carries model/provider identity and no authority; confidence and uncertainty are not estimated. [Regression tests](../../tests/virtual_advice_test.py) check deterministic arithmetic, model identity, expiry and domain rejection. This is an optional isolated experiment, not a trained or qualified automotive model, accepted model admission, a runtime scheduler or a physical interface. ADOPT-054/059 and D12 remain OPEN for review, resource measurement, actual integration and applicable independent evidence.
