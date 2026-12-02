# Observed Public API Baseline

**Status:** `OBSERVED_IMPLEMENTATION_NOT_APPROVED_ABI`\
**Inspected HEAD:** `0fde5ffbd35000ed9e1688b465a5f30c4bfbbbfd`\
**Audit carry-forward:** `c626d6872cf9edd943d9773187aef43c2e960ac3`; all audited public headers, source units, candidate C tests and 38 API blobs are byte-identical\
**Inspection date:** `2026-11-29`\
**Requirements baseline:** `requirements-v1.0.0` (`f0ba658a7eab25bd46f705deddf9e4dcb538dbbd`)\
**Inventory:** 19 public headers, 19 corresponding source units, 112 public functions

This document and its machine-readable companion, [observed-api-baseline.json](observed-api-baseline.json), record what the portable C implementation does at the inspected HEAD. They do **not** approve an ABI, accept requirements, certify timing/resources, establish hardware behavior, or report test success.

## 1. Scope, authority, and evidence

The inventory boundary is every public function declaration in `include/zarc/*.h`. Types, macros, enums, structs, static helpers, and platform adapters are outside the symbol set, although their constants and contracts are recorded where they constrain a public function.

This is subordinate detailed-design evidence. Authority remains with the frozen [architecture baseline](../architecture/BASELINE.md), [requirements verification matrix](../architecture/12-Requirements-Verification.csv), and [software architecture](../realization/SOFTWARE-ARCHITECTURE.md). The [implementation status](../IMPLEMENTATION-STATUS.md) and [requirement trace](../REQUIREMENT-TRACE.csv) remain the acceptance records; source presence and candidate test paths do not close them.

Evidence classes used in the JSON are:

| Class | Meaning |
|---|---|
| `OBSERVED_SOURCE` | Behavior read from the inspected header and corresponding implementation. |
| `GIT_BLOB_IDENTITY` | Git blob object ID for the exact inspected file. |
| `CANDIDATE_TEST_REFERENCE` | Existing C test source that directly calls the symbol or reaches it indirectly; unexecuted and not accepted evidence. |
| `PROPOSED_DESIGN_CONTEXT` | Component/interface/requirement allocation from the proposed realization catalogs; not accepted implementation trace. |

Candidate allocations come from [component-catalog.json](../realization/component-catalog.json) and [interface-catalog.json](../realization/interface-catalog.json). Full candidate requirement-ID lists are in the JSON unit entries. They are context only.

No tests were executed for this baseline. Every test link below is a candidate source reference, not a pass verdict.

## 2. Source identity and blob verification

HEAD was verified with `git rev-parse HEAD`. Blob IDs were read with `git ls-tree`/`git rev-parse HEAD:<path>`, not inferred from filenames. Before authoring, `git diff --quiet HEAD -- include/zarc src` confirmed that both source trees matched HEAD. The exhaustive 112-symbol audit revalidated the inspected identity, the explicit carry-forward to `c626d68`, all 38 blob IDs, exact normalized declarations, behavior contracts, references and candidate-test sets. C content identity is not behavioral or test-execution proof.

The inspected Git tree and working tree contain **19** public headers and 19 corresponding source units. All 19 are included.

| Public header | Header blob | Source unit | Unit blob | Functions |
|---|---|---|---|---:|
| `include/zarc/advisory.h` | `d8ad0fff51e249fd2aa8c7370a1d9b458fb21f52` | `src/advisory.c` | `2882814114c55f75e221d4d7a0202fec0970631e` | 4 |
| `include/zarc/calibration.h` | `8440b2d8ac9e619ce107df4ad5e0a9435ef7662e` | `src/calibration.c` | `dd6521b5b9b5f5bf3fe38ce5d309bf60410b52b0` | 7 |
| `include/zarc/composition.h` | `d484f471655c3304948b0e97daa24d6986d466d4` | `src/composition.c` | `e6bf6f95f6dc4ddf72be28f8e77a1615aa49eb44` | 9 |
| `include/zarc/config_store.h` | `9efd72529a3e7598eedc307bbfb4e05ee942e418` | `src/config_store.c` | `3736c5c0b5d5ffb8e81f6cf4ced052bb187da671` | 5 |
| `include/zarc/connect.h` | `009c0d3135cfbf8898c1359cbfb974697e3fc43e` | `src/connect.c` | `f658a517c445df9ae0897b2e077a37aba4fd7c59` | 13 |
| `include/zarc/controller.h` | `d85fdc10513515bd30b819331263ff84ec1c8d8b` | `src/controller.c` | `66f4cd3cc05090537a231e3c9d088d46cd043cc5` | 12 |
| `include/zarc/diag_store.h` | `be0c2b2707192d4cab93d7d237cd7cf2edfa688a` | `src/diag_store.c` | `031d18a9541be44771ebf11f7c4e325f057d6736` | 2 |
| `include/zarc/diagnostics.h` | `bb91e043cc68b55de8fcce3447e14c1ae8135f17` | `src/diagnostics.c` | `28340a05ed9875b393a13a1a987c35a4f2016095` | 2 |
| `include/zarc/domain.h` | `dc17e38d9ba1113ce0a215bc3a757cd6fd2e12a3` | `src/domain.c` | `a81bda415c05255663c734b3ed14c6a57364f873` | 4 |
| `include/zarc/health.h` | `b94e95d55899e793da682c5125dc6945dd095d25` | `src/health.c` | `f0f3f6d226ba7b0b280b3b961ac46bc9c42e67c9` | 3 |
| `include/zarc/observations.h` | `29aebebfa5844293c44c3674a786e8d3ee003ee4` | `src/observations.c` | `bda7e0a12f2f6955172adbf71f9be836f3ac7719` | 4 |
| `include/zarc/power.h` | `35a8ed2eadd442cafee9ffeda014fdae4157b0da` | `src/power.c` | `7249f8c725e12e210f869ccc51fdb9cf15c60749` | 5 |
| `include/zarc/runtime.h` | `5c6b7c0a18a33c1a96977b59a385490903880f90` | `src/runtime.c` | `a305138e05e2ffffbca7fcc6f2d08edbd77827de` | 19 |
| `include/zarc/runtime_wire.h` | `802cea984eb2f879f4105ce496fa04c28a32012a` | `src/runtime_wire.c` | `19533e1f75bea4df6c918c1af6d4d3493be6c7d0` | 1 |
| `include/zarc/schedule.h` | `7f8cf80e53c4e3dad40f2727ba208160e96019a1` | `src/schedule.c` | `838afd7fb6acf9f56cb30fbfc3500767c1489b4e` | 3 |
| `include/zarc/sensor.h` | `d4ac8bea7fa3b1a695259ab51f6bd136a79cd671` | `src/sensor.c` | `5db53049024e43ecf3c150dc9d6fa3001fe639b5` | 4 |
| `include/zarc/traffic.h` | `0b306d2f24fdbc33c7bf45e4d786b64bb1a29956` | `src/traffic.c` | `c76de911545bd115f51c12ac613a86b02a17d0c1` | 2 |
| `include/zarc/update.h` | `5d8add1c74db1702d664d5cddef5bf310a1606d4` | `src/update.c` | `99c1a872e544965056df68284f473c57cc8d4568` | 10 |
| `include/zarc/update_journal.h` | `6896b6f18681b42d9ee82a9c9807380c483e54f9` | `src/update_journal.c` | `c273b6c3482b7266d49284aff231aba35f2a86f4` | 3 |
| **Total** |  |  |  | **112** |

## 3. Common observed contract

### 3.1 Ownership, serialization, and reentrancy

- The caller allocates portable objects and backing arrays. The inspected portable units use caller storage and fixed arrays; they do not dynamically allocate.
- Each stateful portable object has one serialized owner. There are no internal locks, atomics, or general thread-safety guarantees. Concurrent access to the same stateful object is unsupported.
- [composition.h](../../include/zarc/composition.h) explicitly requires a sole-owner, non-reentrant lifecycle. Callbacks execute synchronously in the caller's context. Descriptor structs are copied, but `context` pointers and callback targets are borrowed for the composition lifetime.
- [runtime.h](../../include/zarc/runtime.h) requires a zero-initialized, single-owner runtime. Extension descriptors are copied during init; the caller's extension array is not retained. Extension contexts remain borrowed.
- [traffic.h](../../include/zarc/traffic.h) is for a serialized C3 worker only. Native kernel queues remain the cross-thread API.
- Independent caller-owned instances are separate owner domains. That observation is not approval for concurrent use of one shared object.
- Pure functions proven by source to have no shared mutable state are reentrant: `zarc_calibration_validate`, `zarc_sensor_quantize_ratio`, and `zarc_update_state_valid`.
- The frame/calibration/diagnostic-store codecs have no mutable static state and are reentrant with stable inputs and disjoint outputs. This is an implementation observation, not an ABI-level concurrency guarantee.
- Read-only queries are safe only while their input object remains stable. Composition queries remain subject to the composition's non-reentrant lifecycle contract.
- Query-like names do not imply read-only behavior: `zarc_sensor_snapshot`, `zarc_health_check`, and `zarc_periodic_poll` mutate their objects on success.

### 3.2 Ownership and lifetime vocabulary

| Term | Observed meaning |
|---|---|
| Caller-owned | The caller supplies and retains the object or backing storage; the callee does not allocate or free it. |
| Borrowed | A pointer or callback context is used for the call, or for a longer lifetime explicitly stated by the API. It must remain valid and stable. |
| Copied | Input bytes, descriptors, records, frames, or images are copied into caller-owned object storage. |
| Retained | Request, event, diagnostic, or configuration identity is kept in a caller-owned bounded object until an explicit transition. |
| Effect-owned | An emitted controller effect remains outstanding until the synchronized owner proves completion/removal and calls `zarc_controller_effect_released`, or successfully proves removal through `zarc_controller_cancel` with `removed_before_execution=true`. |
| Output-on-success | Output objects/bytes are unchanged on failure unless the symbol explicitly records zeroing, a required-length write, or partial-state behavior. |

### 3.3 Error vocabulary

| Return family | Observed values and interpretation |
|---|---|
| `bool` | `false` is refusal/failure, not a uniform no-mutation guarantee. See each row and §3.4. |
| `zarc_status` | Domain `ACCEPTED`, `COMPLETED`, `DENIED`, `BUSY`, `CONFLICT`, `UNKNOWN_OUTCOME`, `INVALID`. |
| `zarc_conn_status` | `ACCEPTED`, `COMPLETED`, `DENIED`, `BUSY`, `CONFLICT`, `INVALID`, `EXPIRED`, `INCOMPATIBLE`, `UNAVAILABLE`, `UNKNOWN_OUTCOME`. |
| `zarc_config_status` | `OK`, `UNAVAILABLE`, `INVALID`, `CONFLICT`. |
| `zarc_composition_status` | `OK`, `DEGRADED`, `INVALID`, `DUPLICATE`, `MISSING_DEPENDENCY`, `CYCLE`, `ACTIVE`, `UNAVAILABLE`. |
| `zarc_update_status` | `OK`, `DENIED`, `INVALID`, `CONFLICT`; `DENIED` can accompany a phase change to `UNAVAILABLE` or `RECOVERY_REQUIRED`. |
| `zarc_diag_result` | `STORED`, `COALESCED`, `FULL`, `INVALID`. |
| `zarc_advisory_result` | `OK`, `INVALID`, `UNAVAILABLE`, `CAPACITY`. |
| `zarc_event_status` | `AVAILABLE`, `EMPTY`, `GAP`, `INVALID`. |
| `zarc_stream_status` | `MORE`, `FRAME`, `INVALID`; malformed input latches stream failure. |
| `zarc_cancel_status` | `DENIED`, `UNKNOWN`, `TERMINAL`, `IN_FLIGHT`, `REMOVED`. |

`UNKNOWN_OUTCOME` is deliberately not `COMPLETED` and does not prove that an effect did not execute. Retained request identity supports retry/result handling until the documented session transition.

### 3.4 Failure-output and partial-state rules

The following exceptions are load-bearing and must not be flattened into “false means unchanged”:

- `zarc_advisory_read` preserves output bytes on `UNAVAILABLE`/`CAPACITY`, but writes `length=0` or the required length respectively.
- `zarc_link_admit` sets `*fresh=false` before validation when the pointer is valid; only a newly inserted accepted request sets it true.
- `zarc_stream_feed` sets `*consumed=0` before validation; malformed input can consume a prefix and latch `failed=true`.
- `zarc_request`, `zarc_controller_request`, `zarc_controller_local`, `zarc_runtime_local`, `zarc_runtime_local_at`, and `zarc_runtime_remote` zero a valid effect output before validation. `zarc_runtime_dispatch` does so only after its initial argument guard.
- `zarc_config_prepare_migration` leaves the ticket unchanged on basic argument failure; after basic validation it zeroes a valid ticket before authorization/semantic checks, so later failures leave it zero.
- `zarc_runtime_publish_update` invalidates a previously valid update on validation/revision/time failure after its initial running/enabled/nonsuspended guard; stored metadata remains.
- `zarc_runtime_release` can clear controller effect ownership and then return false because health refresh failed.
- `zarc_runtime_init`, late `zarc_runtime_step_batch` failures, runtime suspend/resume/stop, observation sync, and selected controller/post-guard power tick-before-refusal paths can leave partial state. There is no universal rollback.
- Codec/apply/read APIs that use temporary objects preserve their outputs on failure as stated in their rows.

### 3.5 Time, capacity, and serialization

`uint64_t` timestamps have **no universal timebase or wrap contract**. Monotonicity and expiry checks are local to each implementation. Deadline boundaries differ by API: request/periodic completion/freshness checks are often exclusive, while expiry at `tick >= deadline` or `age >= limit` is inclusive. A deadline argument does not interrupt a callback or guarantee WCET.

Observed constants are implementation facts, not approved budgets:

| Area | Observed constant |
|---|---|
| Composition | 16 services; 8 dependencies per service |
| Configuration | 2 slots; 20-byte header; 128-byte payload; 149-byte slot; `0xa5` commit marker |
| Connection | 16 retained requests; 32-byte frame header; 256-byte payload; 288-byte stream buffer |
| Controller/runtime | 4 endpoints; 14 runtime extensions plus 2 core services |
| Diagnostics | 16 faults; 28-byte header; 72-byte record; 1180-byte store |
| Health | 16 entries |
| Observations | 4 current endpoints; 8 retained events |
| Power | Guest bits 0..31 |
| Traffic | Core ring 4; bulk ring 2 |
| Calibration | Version/schema 1; 53-byte encoding |
| Update journal | Schema `0x5a550001`; 77-byte payload |

Serialization is explicit and little-endian:

- Configuration slot: schema `u32` at 0, revision `u64` at 4, payload length `u32` at 12, CRC32 at 16, payload at 20, commit marker at 148. CRC uses reflected polynomial `0xedb88320`; the marker is written last.
- Frame: `Z`, `R`, major, minor, operation, reserved zero, `u16` length, `u64` boot/session/request ID, then payload.
- Calibration: offsets 0 version, 4 sensor, 8 unit, 12 calibration ID, 16 scale, 17/21 raw bounds, 25/29 engineering bounds, 33/37 gain numerator/denominator, 41 offset, 45 provenance.
- Diagnostic store: `ZDJ` version 1, revision, count, rejected count, critical flag, reserved zero bytes, CRC at offset 24 (zeroed during calculation), then fixed records and zero padding.
- Update journal: phase 1 byte, policy 20 bytes, active image 28 bytes, candidate image 28 bytes. No native struct padding is serialized.
- Runtime-wire response lengths are operation-specific; domain requests are 9 bytes, snapshot 11, subscribe/event 40, health 28, update status 51, and capabilities `2 + 5 * authorized_endpoint_count`.

CRC is corruption detection, **not authentication**, provenance, rollback protection, or approval.

## 4. Candidate design allocation context

These mappings are copied from the proposed catalogs only. They are not accepted component trace or requirement closure.

| Unit | Candidate component(s) | Candidate interface(s) |
|---|---|---|
| `src/advisory.c` | C19 | I15, I13, I03, I04, I11, I16, I18 |
| `src/calibration.c` | C07 | I02, I07, I01, I10, I14, I17 |
| `src/composition.c` | C01, C05 | I17, I11, I04, I05, I03, I07, I13 |
| `src/config_store.c` | C10 | I07, I13, I05, I11 |
| `src/connect.c` | C12, C14 | I01, I10, I14, I03, I04, I08, I02, I12 |
| `src/controller.c` | C02 | I01, I02, I03, I15, I05, I09, I11, I14 |
| `src/diag_store.c` | C09, C10 | I08, I03, I01, I07, I14, I13, I05, I11 |
| `src/diagnostics.c` | C09 | I08, I03, I01, I07, I14 |
| `src/domain.c` | C02 | I01, I02, I03, I15, I05, I09, I11, I14 |
| `src/health.c` | C06 | I06, I03, I11, I18 |
| `src/observations.c` | C08 | I03, I12, I10, I14, I17 |
| `src/power.c` | C11 | I05, I09, I11, I03, I07, I10 |
| `src/runtime.c` | C05, C06, C08 | I05, I03, I07, I11, I13, I06, I18, I12, I10, I14, I17 |
| `src/runtime_wire.c` | C12, C17 | I01, I10, I14, I03, I04, I08, I13, I12, I17, I18 |
| `src/schedule.c` | C03 | I04, I06, I03, I10, I15 |
| `src/sensor.c` | C02, C07, C14 | I01, I02, I03, I04, I15, I05, I09, I11, I14, I07, I10, I17, I08, I12 |
| `src/traffic.c` | C13 | I10, I04, I11, I03, I09, I14 |
| `src/update.c` | C15 | I13, I07, I03, I05, I11, I14 |
| `src/update_journal.c` | C15 | I13, I07, I03, I05, I11, I14 |

## 5. Complete public API tables

Symbol names link to their exact header declarations. The JSON contains exact one-line normalized declarations plus detailed outputs, reentrancy, ownership, capacity/time, evidence, and source fields. “Indirect” means no direct standalone test call was found; the listed candidate path reaches the symbol through another API. No listed test was executed.

### 5.1 `include/zarc/advisory.h` — 4 functions

| Symbol | Source | Return/error and outputs | Preconditions and state effects | Context, ownership, lifetime, reentrancy | Candidate tests / gap |
|---|---|---|---|---|---|
| [`zarc_advisory_init`](../../include/zarc/advisory.h#L26) — initialize bounded storage | [src/advisory.c:L8](../../src/advisory.c#L8) | `bool`; true installs storage/capacity, length 0, unavailable. False leaves store unchanged. | Non-null store/storage; capacity>0. Replaces complete object on success. | Serialized owner; store/storage caller-owned; no allocation. | [tests/advisory_tests.c](../../tests/advisory_tests.c) |
| [`zarc_advisory_set_available`](../../include/zarc/advisory.h#L27) — enable/disable publication | [src/advisory.c:L14](../../src/advisory.c#L14) | `zarc_advisory_result`; OK or INVALID. | Initialized store. Disabling sets available=false and length=0 without erasing bytes. | Serialized owner; caller-owned storage. | [tests/advisory_tests.c](../../tests/advisory_tests.c) |
| [`zarc_advisory_publish`](../../include/zarc/advisory.h#L28) — publish opaque bytes | [src/advisory.c:L21](../../src/advisory.c#L21) | OK, INVALID, UNAVAILABLE, CAPACITY. Failures preserve bytes/length. | Initialized enabled store; non-null nonempty data; length<=capacity. `memmove` permits overlap. | Data borrowed for call; storage not retained beyond copied bytes. | [tests/advisory_tests.c](../../tests/advisory_tests.c) |
| [`zarc_advisory_read`](../../include/zarc/advisory.h#L29) — copy published bytes | [src/advisory.c:L31](../../src/advisory.c#L31) | OK/INVALID/UNAVAILABLE/CAPACITY. UNAVAILABLE writes length 0; CAPACITY writes required length; bytes unchanged on both. | Valid pointers. Read-only; success copies bytes and length. | Stable-store read with disjoint output; caller owns output. | [tests/advisory_tests.c](../../tests/advisory_tests.c) |

### 5.2 `include/zarc/calibration.h` — 7 functions

| Symbol | Source | Return/error and outputs | Preconditions and state effects | Context, ownership, lifetime, reentrancy | Candidate tests / gap |
|---|---|---|---|---|---|
| [`zarc_calibration_validate`](../../include/zarc/calibration.h#L26) — validate record invariants | [src/calibration.c:L38](../../src/calibration.c#L38) | `bool`; false on any invariant/conversion failure. | Version 1, nonzero IDs/provenance, scale [-9,9], ordered ranges, nonzero gain, converted endpoints in range. Read-only. | Pure/reentrant over stable borrowed record. | [tests/calibration_tests.c](../../tests/calibration_tests.c) |
| [`zarc_calibration_encode`](../../include/zarc/calibration.h#L27) — encode 53-byte record | [src/calibration.c:L50](../../src/calibration.c#L50) | `bool`; output unchanged on false. | Output capacity>=53; valid record. Explicit little-endian temporary then copy. | Reentrant with stable input/disjoint output; no allocation. | [tests/calibration_tests.c](../../tests/calibration_tests.c) |
| [`zarc_calibration_decode`](../../include/zarc/calibration.h#L28) — decode exact record | [src/calibration.c:L70](../../src/calibration.c#L70) | `bool`; output unchanged on false. | Exact 53 bytes; decoded record must validate. Read-only input. | Reentrant with stable input/disjoint output. | [tests/calibration_tests.c](../../tests/calibration_tests.c) |
| [`zarc_calibration_apply`](../../include/zarc/calibration.h#L32) — convert raw value | [src/calibration.c:L88](../../src/calibration.c#L88) | `bool`; engineering output unchanged on false. | Valid record, matching sensor/raw range, int32-safe conversion and engineering range. Integer ties-away-from-zero. | Pure/reentrant with disjoint output. | [tests/calibration_tests.c](../../tests/calibration_tests.c) |
| [`zarc_calibration_load`](../../include/zarc/calibration.h#L36) — load/decode schema 1 | [src/calibration.c:L99](../../src/calibration.c#L99) | `zarc_config_status`; record/revision only on OK. Decode failure INVALID; sensor mismatch UNAVAILABLE. | Non-null store/output, nonzero sensor. Read-only store. | Stable store/disjoint outputs; optional revision pointer. | [tests/calibration_tests.c](../../tests/calibration_tests.c) |
| [`zarc_calibration_stage`](../../include/zarc/calibration.h#L38) — authorize/validate/stage | [src/calibration.c:L113](../../src/calibration.c#L113) | OK/INVALID/UNAVAILABLE/CONFLICT; slot only on success. | Nonzero increasing revision; authorization external. Prepares inactive slot without selecting it. | Serialized store owner; record borrowed during encode. | [tests/calibration_tests.c](../../tests/calibration_tests.c) |
| [`zarc_calibration_commit`](../../include/zarc/calibration.h#L41) — commit staged calibration | [src/calibration.c:L124](../../src/calibration.c#L124) | OK/INVALID/UNAVAILABLE/CONFLICT. | Valid slot/revision/schema and authorization. Marker written last; active match idempotent. | Serialized store owner; durable policy caller-owned. | [tests/calibration_tests.c](../../tests/calibration_tests.c) |

### 5.3 `include/zarc/composition.h` — 9 functions

| Symbol | Source | Return/error and outputs | Preconditions and state effects | Context, ownership, lifetime, reentrancy | Candidate tests / gap |
|---|---|---|---|---|---|
| [`zarc_composition_configure`](../../include/zarc/composition.h#L39) — validate/copy/order services | [src/composition.c:L13](../../src/composition.c#L13) | `zarc_composition_status`: OK, INVALID, ACTIVE, DUPLICATE, MISSING_DEPENDENCY, CYCLE. | Zero-initialize before first configure; later configure requires an inactive composition. 1..16 services, <=8 dependencies, all callbacks. Failure leaves caller object unchanged. | Non-reentrant sole owner; descriptors copied, contexts/callback targets borrowed for composition lifetime. | [tests/composition_tests.c](../../tests/composition_tests.c); [tests/independent_service_test.c](../../tests/independent_service_test.c) |
| [`zarc_composition_start`](../../include/zarc/composition.h#L40) — dependency-ordered start | [src/composition.c:L44](../../src/composition.c#L44) | OK/DEGRADED/UNAVAILABLE/INVALID/ACTIVE. | Configured inactive. Sets active before callbacks; init/start failures mark failed, failed start calls release; partial startup remains. | Non-reentrant synchronous callbacks with borrowed contexts. | [tests/composition_tests.c](../../tests/composition_tests.c); [tests/independent_service_test.c](../../tests/independent_service_test.c) |
| [`zarc_composition_quiesce`](../../include/zarc/composition.h#L41) — close admission and drain | [src/composition.c:L61](../../src/composition.c#L61) | OK/DEGRADED/INVALID. | Active and now<deadline. Marks all READY services QUIESCED first; callback failure marks it and every earlier topological service still QUIESCED FAILED, including independent services. | Non-reentrant; deadline passed to callbacks, not an interruption guarantee. | [tests/composition_tests.c](../../tests/composition_tests.c); [tests/independent_service_test.c](../../tests/independent_service_test.c) |
| [`zarc_composition_suspend`](../../include/zarc/composition.h#L42) — reverse-order suspend | [src/composition.c:L85](../../src/composition.c#L85) | OK/DEGRADED/INVALID. | Active; all acquired services QUIESCED. Callback failure marks service FAILED and stops; partial state remains. | Non-reentrant synchronous callbacks. | [tests/composition_tests.c](../../tests/composition_tests.c); [tests/independent_service_test.c](../../tests/independent_service_test.c) |
| [`zarc_composition_resume`](../../include/zarc/composition.h#L43) — dependency-ordered resume | [src/composition.c:L95](../../src/composition.c#L95) | OK/DEGRADED/UNAVAILABLE/INVALID. | Active; acquired services SUSPENDED. Blocks/fails services as observed; recomputes required readiness. | Non-reentrant synchronous callbacks. | [tests/composition_tests.c](../../tests/composition_tests.c); [tests/independent_service_test.c](../../tests/independent_service_test.c) |
| [`zarc_composition_stop`](../../include/zarc/composition.h#L44) — reverse release/deactivate | [src/composition.c:L108](../../src/composition.c#L108) | OK/INVALID. | Configured and no acquired READY service. Calls void release, clears acquired, marks STOPPED, active=false. | Non-reentrant; release cannot report failure through this API. | [tests/composition_tests.c](../../tests/composition_tests.c); [tests/independent_service_test.c](../../tests/independent_service_test.c) |
| [`zarc_composition_state`](../../include/zarc/composition.h#L45) — read one service state | [src/composition.c:L114](../../src/composition.c#L114) | `bool`; output unchanged on false. | Configured/known ID/non-null output. Read-only. | Stable composition observer; lifecycle remains non-reentrant. | [tests/independent_service_test.c](../../tests/independent_service_test.c) |
| [`zarc_composition_required_ready`](../../include/zarc/composition.h#L47) — aggregate required readiness | [src/composition.c:L123](../../src/composition.c#L123) | `bool`; true only active and every required service READY. | Read-only. | Stable composition observer. | [tests/composition_tests.c](../../tests/composition_tests.c); [tests/independent_service_test.c](../../tests/independent_service_test.c) |
| [`zarc_composition_admits`](../../include/zarc/composition.h#L48) — independent admission | [src/composition.c:L118](../../src/composition.c#L118) | `bool`; exactly service state READY. | Read-only; unknown/unconfigured false. | Stable composition observer. | [tests/composition_tests.c](../../tests/composition_tests.c); [tests/independent_service_test.c](../../tests/independent_service_test.c) |

### 5.4 `include/zarc/config_store.h` — 5 functions

| Symbol | Source | Return/error and outputs | Preconditions and state effects | Context, ownership, lifetime, reentrancy | Candidate tests / gap |
|---|---|---|---|---|---|
| [`zarc_config_load`](../../include/zarc/config_store.h#L15) — select highest valid revision | [src/config_store.c:L30](../../src/config_store.c#L30) | OK/UNAVAILABLE/INVALID/CONFLICT; output only on OK. | Non-null store/output, nonzero schema. Highest valid revision wins across schemas; mismatch is UNAVAILABLE, never older-schema fallback. | Stable caller-owned byte store; disjoint output. | [tests/config_migration_tests.c](../../tests/config_migration_tests.c); [tests/supervision_tests.c](../../tests/supervision_tests.c) |
| [`zarc_config_stage`](../../include/zarc/config_store.h#L16) — prepare inactive slot | [src/config_store.c:L37](../../src/config_store.c#L37) | OK/INVALID/CONFLICT; slot only on OK. | Valid schema/revision, payload<=128, increasing revision. Clears target marker before record copy; selection unchanged. | Serialized store owner; bytes borrowed during call. | [tests/config_migration_tests.c](../../tests/config_migration_tests.c); [tests/supervision_tests.c](../../tests/supervision_tests.c) |
| [`zarc_config_commit`](../../include/zarc/config_store.h#L17) — marker-last commit | [src/config_store.c:L48](../../src/config_store.c#L48) | OK/INVALID/CONFLICT. | Matching staged schema/revision; global revision ordering. Writes `0xa5` last; active match idempotent. | Serialized owner; atomic durable storage caller-owned. | [tests/config_migration_tests.c](../../tests/config_migration_tests.c); [tests/supervision_tests.c](../../tests/supervision_tests.c) |
| [`zarc_config_prepare_migration`](../../include/zarc/config_store.h#L28) — synchronous reviewed mapping | [src/config_store.c:L61](../../src/config_store.c#L61) | OK/UNAVAILABLE/INVALID/CONFLICT; basic argument failure preserves the ticket, later failure leaves it zero, and only OK returns prepared=true. | Distinct nonzero schemas, increasing revision, authorization, selected source. Callback output<=128; target slot changes only on successful stage. | Serialized owner; callback context borrowed and callback synchronous; no re-entry. | [tests/config_migration_tests.c](../../tests/config_migration_tests.c) |
| [`zarc_config_commit_migration`](../../include/zarc/config_store.h#L30) — verify exact ticket then commit | [src/config_store.c:L76](../../src/config_store.c#L76) | OK/UNAVAILABLE/INVALID/CONFLICT. | Prepared ticket must match staged bytes and current source exactly; target-active idempotent. | Serialized owner; ticket borrowed/unmodified. | [tests/config_migration_tests.c](../../tests/config_migration_tests.c) |

### 5.5 `include/zarc/connect.h` — 13 functions

| Symbol | Source | Return/error and outputs | Preconditions and state effects | Context, ownership, lifetime, reentrancy | Candidate tests / gap |
|---|---|---|---|---|---|
| [`zarc_link_init`](../../include/zarc/connect.h#L29) — reset link identity | [src/connect.c:L10](../../src/connect.c#L10) | `bool`; false leaves link unchanged. | Non-null link, nonzero boot/max_validity. Success zeroes and installs last_tick=now. | Trusted transport/policy owner; caller-owned link. | [tests/connect_tests.c](../../tests/connect_tests.c) |
| [`zarc_link_open`](../../include/zarc/connect.h#L30) — open newer session | [src/connect.c:L22](../../src/connect.c#L22) | COMPLETED/INVALID/INCOMPATIBLE/CONFLICT/BUSY. | Nonzero increasing session/principal, version 1.0, monotonic now, no ACCEPTED entries. Argument/version/connected/session guards return without ticking; expiry is ticked after those guards and before the ACCEPTED-work BUSY check. Success clears settled ledger. | Verified principal supplied externally; serialized owner. | [tests/connect_tests.c](../../tests/connect_tests.c) |
| [`zarc_link_disconnect`](../../include/zarc/connect.h#L31) — clear connected only | [src/connect.c:L31](../../src/connect.c#L31) | `void`; null no-op. | Sets connected=false only; ledger/session remain. | Serialized owner. | [tests/connect_tests.c](../../tests/connect_tests.c) |
| [`zarc_link_admit`](../../include/zarc/connect.h#L32) — admit/retry DOMAIN or MODE | [src/connect.c:L32](../../src/connect.c#L32) | ACCEPTED/DENIED/BUSY/CONFLICT/INVALID/EXPIRED/UNAVAILABLE. Sets fresh=false first; true only for fresh insertion. | Connected matching session, valid command/age/policy, 16-entry bound, fresh validity<=max, overflow-safe deadline. Matching retries return retained status before age/max-validity checks. | Intent copied on admission; principal retained by value; trusted policy owner. | [tests/connect_tests.c](../../tests/connect_tests.c) |
| [`zarc_link_result`](../../include/zarc/connect.h#L33) — query retained result | [src/connect.c:L53](../../src/connect.c#L53) | Retained status; retired/missing UNKNOWN_OUTCOME; disconnected/wrong session UNAVAILABLE; invalid args INVALID. | Nonzero session/id, DOMAIN/MODE, monotonic now. Ticks and may expire accepted work. | Serialized owner. | [tests/autonomy_tests.c](../../tests/autonomy_tests.c); [tests/connect_tests.c](../../tests/connect_tests.c); [tests/controller_tests.c](../../tests/controller_tests.c) |
| [`zarc_link_finish`](../../include/zarc/connect.h#L34) — settle accepted entry | [src/connect.c:L60](../../src/connect.c#L60) | COMPLETED with confirmed feedback, otherwise UNKNOWN_OUTCOME; missing UNKNOWN_OUTCOME; malformed INVALID. | Ticks first; terminal entries unchanged; late finish after expiry cannot complete. | Confirmation is external fact; serialized owner. | [tests/connect_tests.c](../../tests/connect_tests.c) |
| [`zarc_link_tick`](../../include/zarc/connect.h#L35) — advance/expire link | [src/connect.c:L14](../../src/connect.c#L14) | `bool`; false for null/uninitialized/backwards time, no mutation. | Updates last_tick; ACCEPTED becomes UNKNOWN_OUTCOME at now>=deadline. | Serialized owner. | Indirect: [tests/connect_tests.c](../../tests/connect_tests.c), [tests/controller_tests.c](../../tests/controller_tests.c), [tests/runtime_tests.c](../../tests/runtime_tests.c); no direct standalone call. |
| [`zarc_frame_encode`](../../include/zarc/connect.h#L37) — encode ZR 1.0 frame | [src/connect.c:L74](../../src/connect.c#L74) | `bool`; bytes/length unchanged on false. | Valid operation 1..11, payload<=256, capacity>=32+length. Explicit little-endian. | Reentrant with stable frame/disjoint output. | [tests/connect_tests.c](../../tests/connect_tests.c) |
| [`zarc_frame_decode`](../../include/zarc/connect.h#L38) — decode one exact frame | [src/connect.c:L80](../../src/connect.c#L80) | `bool`; output unchanged on false. | Exact total length, valid magic/version/op/reserved, payload<=256. Temporary frame before assignment. | Reentrant with stable input/disjoint output. | [tests/connect_tests.c](../../tests/connect_tests.c) |
| [`zarc_stream_feed`](../../include/zarc/connect.h#L43) — incremental one-frame feed | [src/connect.c:L86](../../src/connect.c#L86) | MORE/FRAME/INVALID; consumed=0 before validation; INVALID may consume prefix. | Zero-initialized stream, 288-byte buffer. Malformed input latches failed; caller retains remainder and resets after failure. | Serialized owner; input borrowed, bytes copied. | [tests/connect_tests.c](../../tests/connect_tests.c) |
| [`zarc_cache_snapshot`](../../include/zarc/connect.h#L45) — replace snapshot cache | [src/connect.c:L104](../../src/connect.c#L104) | `bool`; false leaves cache unchanged. | Nonzero boot/session. While currently valid, the same identity cannot regress generation/sequence; an invalid cache accepts regression. Complete replacement on success. | Serialized cache owner; values copied. | [tests/connect_tests.c](../../tests/connect_tests.c) |
| [`zarc_cache_event`](../../include/zarc/connect.h#L46) — advance one event | [src/connect.c:L109](../../src/connect.c#L109) | `bool`; mismatch returns false **and invalidates** cache. | Valid matching cache, exact next sequence, nondecreasing generation, unchanged value at equal generation. | Serialized cache owner; values copied. | [tests/connect_tests.c](../../tests/connect_tests.c) |
| [`zarc_cache_invalidate`](../../include/zarc/connect.h#L47) — invalidate without erasure | [src/connect.c:L117](../../src/connect.c#L117) | `void`; null no-op. | Sets valid=false only. | Serialized cache owner. | **None found.** Explicit verification gap: no candidate test call; behavior unverified by existing tests and no test was run. |

### 5.6 `include/zarc/controller.h` — 12 functions

| Symbol | Source | Return/error and outputs | Preconditions and state effects | Context, ownership, lifetime, reentrancy | Candidate tests / gap |
|---|---|---|---|---|---|
| [`zarc_controller_init`](../../include/zarc/controller.h#L28) — initialize <=4 endpoints | [src/controller.c:L6](../../src/controller.c#L6) | `bool`; false leaves controller unchanged. | Unique nonzero IDs, nonzero feedback age/boot/max validity, count 1..4. Local next object then assignment. | Single owner; configs copied; benign reference, not actuator policy. | [tests/autonomy_tests.c](../../tests/autonomy_tests.c); [tests/controller_tests.c](../../tests/controller_tests.c); [tests/observation_tests.c](../../tests/observation_tests.c); [tests/runtime_tests.c](../../tests/runtime_tests.c) |
| [`zarc_controller_ready`](../../include/zarc/controller.h#L29) — set endpoint readiness | [src/controller.c:L17](../../src/controller.c#L17) | `bool`; false unchanged. | Initialized controller/known ID. Sets ready on success. | Single owner; readiness is external fact. | [tests/autonomy_tests.c](../../tests/autonomy_tests.c); [tests/controller_tests.c](../../tests/controller_tests.c); [tests/observation_tests.c](../../tests/observation_tests.c); [tests/runtime_tests.c](../../tests/runtime_tests.c) |
| [`zarc_controller_tick`](../../include/zarc/controller.h#L30) — tick/expire/reconcile | [src/controller.c:L28](../../src/controller.c#L28) | `bool`; false for null/uninitialized/backwards time, no mutation. | Updates link/domain/controller time; inclusive expiry; settles correlated outcomes. | Single owner; 4 endpoints/16 ledger entries. | [tests/controller_tests.c](../../tests/controller_tests.c); [tests/observation_tests.c](../../tests/observation_tests.c); [tests/runtime_tests.c](../../tests/runtime_tests.c) |
| [`zarc_controller_open`](../../include/zarc/controller.h#L31) — tick then open session | [src/controller.c:L36](../../src/controller.c#L36) | INVALID or link statuses INCOMPATIBLE/CONFLICT/BUSY/COMPLETED. | Verified nonzero principal/session, 1.0, monotonic, no accepted work. Tick can mutate before refusal. | Single owner; verified identity external. | [tests/autonomy_tests.c](../../tests/autonomy_tests.c); [tests/controller_tests.c](../../tests/controller_tests.c); [tests/runtime_wire_tests.c](../../tests/runtime_wire_tests.c) |
| [`zarc_controller_renew`](../../include/zarc/controller.h#L34) — renew session+1 | [src/controller.c:L40](../../src/controller.c#L40) | UNAVAILABLE/INVALID/BUSY or link-open status. | Connected matching identity, no effect outstanding/pending, session!=UINT64_MAX. Null/connectivity/identity refusals precede ticking; tick failure, exhausted session, and unresolved-work refusals follow ticking. Opens copy; commits only on COMPLETED. | Authenticated principal external; old settled ledger retired. | Indirect: [tests/runtime_wire_tests.c](../../tests/runtime_wire_tests.c); no direct controller-unit call. |
| [`zarc_controller_disconnect`](../../include/zarc/controller.h#L35) — disconnect link only | [src/controller.c:L51](../../src/controller.c#L51) | `void`; null no-op. | Local feedback/domains/effect ownership remain. | Single owner. | [tests/controller_tests.c](../../tests/controller_tests.c) |
| [`zarc_controller_request`](../../include/zarc/controller.h#L36) — admit remote DOMAIN work | [src/controller.c:L52](../../src/controller.c#L52) | ACCEPTED/DENIED/BUSY/CONFLICT/INVALID/EXPIRED/UNAVAILABLE; effect zeroed first. | DOMAIN/OFF/ON. Fresh work requires accepted admission, readiness, reservation, and no pending/outstanding work; a retained accepted retry returns ACCEPTED with zero effect. Link/domain staged on copies; tick may mutate before refusal. | Single owner; reservation boolean is caller assertion, **not unforgeable**; effect retained until release. | [tests/controller_tests.c](../../tests/controller_tests.c); [tests/autonomy_tests.c](../../tests/autonomy_tests.c); [tests/runtime_wire_tests.c](../../tests/runtime_wire_tests.c) |
| [`zarc_controller_effect_released`](../../include/zarc/controller.h#L39) — prove effect release | [src/controller.c:L129](../../src/controller.c#L129) | `bool`; false for identity/state/time mismatch. | Exact boot/token/deadline/desired and outstanding flag. Ticks after prechecks; success clears effect_outstanding only, not domain completion. | Synchronized owner supplies no-future-execution proof; effect value caller-owned. | [tests/controller_tests.c](../../tests/controller_tests.c); [tests/autonomy_tests.c](../../tests/autonomy_tests.c); [tests/runtime_tests.c](../../tests/runtime_tests.c) |
| [`zarc_controller_feedback`](../../include/zarc/controller.h#L40) — ordered fresh feedback | [src/controller.c:L71](../../src/controller.c#L71) | `bool`; malformed/stale/out-of-order false before tick; otherwise true even when outcome is fault/unknown. | Matching boot/ID, increasing sequence, sample<=now, age<feedback_max_age, OFF/ON/FAULT. Delayed pre-admission feedback cannot confirm new work. | Single owner; observation values copied; freshness external. | [tests/autonomy_tests.c](../../tests/autonomy_tests.c); [tests/controller_tests.c](../../tests/controller_tests.c); [tests/observation_tests.c](../../tests/observation_tests.c); [tests/runtime_tests.c](../../tests/runtime_tests.c) |
| [`zarc_controller_snapshot`](../../include/zarc/controller.h#L41) — copy observation/quality | [src/controller.c:L85](../../src/controller.c#L85) | `bool`; output unchanged on false. | Initialized/known ID. Read-only; quality UNKNOWN/VALID/STALE/FAULT; STALE at age>=max. | Stable controller observer; disjoint output. | [tests/advisory_tests.c](../../tests/advisory_tests.c); [tests/autonomy_tests.c](../../tests/autonomy_tests.c); [tests/controller_tests.c](../../tests/controller_tests.c); [tests/observation_tests.c](../../tests/observation_tests.c); [tests/runtime_multi_tests.c](../../tests/runtime_multi_tests.c); [tests/runtime_tests.c](../../tests/runtime_tests.c) |
| [`zarc_controller_local`](../../include/zarc/controller.h#L43) — trusted local command | [src/controller.c:L100](../../src/controller.c#L100) | ACCEPTED/DENIED/BUSY/INVALID/UNAVAILABLE; effect zeroed first. | OFF/ON, valid endpoint/validity, overflow-safe deadline, authorized/ready/reserved/no pending. No link ledger entry; tick can mutate before refusal. | Trusted local owner; reservation boolean not unforgeable; effect retained until release. | [tests/autonomy_tests.c](../../tests/autonomy_tests.c) |
| [`zarc_controller_cancel`](../../include/zarc/controller.h#L46) — remove correlated accepted work | [src/controller.c:L114](../../src/controller.c#L114) | DENIED/UNKNOWN/TERMINAL/IN_FLIGHT/REMOVED. | Authorization first; matching connected correlated pending work. REMOVED clears ownership/pending, result UNKNOWN_OUTCOME, ledger reconciled; no fabricated reversed/completed observation. | Synchronized removal proof external; no hardware guarantee. | [tests/autonomy_tests.c](../../tests/autonomy_tests.c) |

### 5.7 `include/zarc/diag_store.h` — 2 functions

| Symbol | Source | Return/error and outputs | Preconditions and state effects | Context, ownership, lifetime, reentrancy | Candidate tests / gap |
|---|---|---|---|---|---|
| [`zarc_diag_store_encode`](../../include/zarc/diag_store.h#L9) — encode fixed ZDJ1 snapshot | [src/diag_store.c:L32](../../src/diag_store.c#L32) | `bool`; output unchanged on false. | Exact 1180 bytes, nonzero revision, <=16 valid records. Validates before zero/write; CRC offset 24 zeroed for calculation. | Reentrant with stable journal/disjoint output; atomic storage caller-owned. | [tests/diag_store_tests.c](../../tests/diag_store_tests.c) |
| [`zarc_diag_store_decode`](../../include/zarc/diag_store.h#L10) — validate/decode snapshot | [src/diag_store.c:L40](../../src/diag_store.c#L40) | `bool`; diagnostics/revision unchanged on false. | Exact size, magic/version/reserved/CRC/count/records/no duplicate identities/zero padding. Temporary journal before assignment. | Reentrant with stable input/disjoint outputs; CRC not authentication. | [tests/diag_store_tests.c](../../tests/diag_store_tests.c) |

### 5.8 `include/zarc/diagnostics.h` — 2 functions

| Symbol | Source | Return/error and outputs | Preconditions and state effects | Context, ownership, lifetime, reentrancy | Candidate tests / gap |
|---|---|---|---|---|---|
| [`zarc_diag_record`](../../include/zarc/diagnostics.h#L19) — store/coalesce bounded fault | [src/diagnostics.c:L7](../../src/diagnostics.c#L7) | STORED/COALESCED/FULL/INVALID. Older timestamp/generation is rejected only for a matching coalescing identity; a new identity in a full journal returns FULL regardless of age. | Version/IDs/epoch/enums valid; <=16. Coalesces identity excluding timestamp/generation/occurrences; counters saturate; full never evicts and critical overflow latches. | Single journal owner; fault copied; maintenance owns reset. | [tests/diag_store_tests.c](../../tests/diag_store_tests.c); [tests/supervision_tests.c](../../tests/supervision_tests.c) |
| [`zarc_diag_read`](../../include/zarc/diagnostics.h#L20) — copy fault by index | [src/diagnostics.c:L23](../../src/diagnostics.c#L23) | `bool`; output unchanged on false. | Non-null pointers, count<=16, index<count. Read-only. | Stable journal observer; disjoint output. | [tests/supervision_tests.c](../../tests/supervision_tests.c) |

### 5.9 `include/zarc/domain.h` — 4 functions

| Symbol | Source | Return/error and outputs | Preconditions and state effects | Context, ownership, lifetime, reentrancy | Candidate tests / gap |
|---|---|---|---|---|---|
| [`zarc_init`](../../include/zarc/domain.h#L17) — reset simulated domain | [src/domain.c:L4](../../src/domain.c#L4) | `void`; null no-op. | Zeroes object and sets result UNKNOWN_OUTCOME. | Single-owner simulated domain. | [tests/contract_tests.c](../../tests/contract_tests.c) |
| [`zarc_request`](../../include/zarc/domain.h#L18) — admit/retry one request | [src/domain.c:L19](../../src/domain.c#L19) | ACCEPTED/COMPLETED/DENIED/BUSY/CONFLICT/INVALID; effect zeroed first and emitted only for fresh ACCEPTED. | Monotonic tick, OFF/ON, authority. Same ID+desired returns retained result/original deadline; changed/older ID CONFLICT; pending new work BUSY; these checks precede deadline>tick validation for new work. | Single owner; request identity retained by value; no second effect on retry. | [tests/contract_tests.c](../../tests/contract_tests.c) |
| [`zarc_feedback`](../../include/zarc/domain.h#L19) — apply observed value | [src/domain.c:L42](../../src/domain.c#L42) | Current status; INVALID for null/backwards/bad value without mutation. | Ticks first; changed observation increments generation; matching desired completes; FAULT yields UNKNOWN_OUTCOME. | Single owner; feedback external. | [tests/contract_tests.c](../../tests/contract_tests.c) |
| [`zarc_tick`](../../include/zarc/domain.h#L20) — advance/expire domain | [src/domain.c:L8](../../src/domain.c#L8) | Current status; INVALID for null/backwards without mutation. | Updates last_tick; at tick>=deadline clears pending, UNKNOWN_OUTCOME, observed UNKNOWN with generation increment if known. | Single owner; inclusive expiry, no universal timebase. | [tests/contract_tests.c](../../tests/contract_tests.c) |

### 5.10 `include/zarc/health.h` — 3 functions

| Symbol | Source | Return/error and outputs | Preconditions and state effects | Context, ownership, lifetime, reentrancy | Candidate tests / gap |
|---|---|---|---|---|---|
| [`zarc_health_init`](../../include/zarc/health.h#L20) — initialize <=16 policies | [src/health.c:L2](../../src/health.c#L2) | `bool`; false leaves object unchanged. | Nonzero epoch/IDs/limits, unique IDs, at least one required. Copies policies into local object then assigns. | Sole owner; new epoch on restart; no allocation. | [tests/supervision_tests.c](../../tests/supervision_tests.c); [tests/runtime_tests.c](../../tests/runtime_tests.c) |
| [`zarc_health_report`](../../include/zarc/health.h#L21) — ordered heartbeat/completion | [src/health.c:L14](../../src/health.c#L14) | `bool`; false for epoch/time/ID/sequence errors with no entry mutation. | Matching epoch, known ID, nonzero strictly increasing per-entry sequence, monotonic now. Completion sticky; logical state separate; last_tick advances on success. | Sole owner; facts supplied externally. | [tests/supervision_tests.c](../../tests/supervision_tests.c); [tests/runtime_tests.c](../../tests/runtime_tests.c) |
| [`zarc_health_check`](../../include/zarc/health.h#L22) — compute failure masks | [src/health.c:L25](../../src/health.c#L25) | `bool`; output unchanged and last_tick unchanged on false. | Configured, non-null output, monotonic now. Success advances last_tick; unseen or age>=limit fails; required health only from required entries. | Sole owner; output caller-owned. | [tests/supervision_tests.c](../../tests/supervision_tests.c); [tests/runtime_tests.c](../../tests/runtime_tests.c) |

### 5.11 `include/zarc/observations.h` — 4 functions

| Symbol | Source | Return/error and outputs | Preconditions and state effects | Context, ownership, lifetime, reentrancy | Candidate tests / gap |
|---|---|---|---|---|---|
| [`zarc_observation_stream_init`](../../include/zarc/observations.h#L16) — snapshot current state | [src/observations.c:L6](../../src/observations.c#L6) | `bool`; false leaves stream unchanged. | Initialized controller, count 1..4, same sole owner. Copies current snapshots at sequence zero via local object. | Controller borrowed for call; snapshots copied. | [tests/observation_tests.c](../../tests/observation_tests.c); [tests/runtime_tests.c](../../tests/runtime_tests.c) |
| [`zarc_observation_stream_sync`](../../include/zarc/observations.h#L17) — append changed snapshots | [src/observations.c:L13](../../src/observations.c#L13) | `bool`; false for mismatch/snapshot/generation/sequence exhaustion. **Not transactional** after earlier endpoint updates. | Matching boot/count/valid stream; same owner. Ring holds 8; when full, head advances while retained stays 8 and overwritten events become gaps; failure invalidates stream. | Controller borrowed during sync; observations copied. | [tests/observation_tests.c](../../tests/observation_tests.c); [tests/runtime_tests.c](../../tests/runtime_tests.c) |
| [`zarc_observation_barrier`](../../include/zarc/observations.h#L18) — current observation + sequence | [src/observations.c:L28](../../src/observations.c#L28) | `bool`; both outputs unchanged on false. | Valid stream/known ID/non-null outputs. Read-only. | Stable observer; disjoint caller-owned outputs. | [tests/observation_tests.c](../../tests/observation_tests.c) |
| [`zarc_observation_next`](../../include/zarc/observations.h#L19) — read next retained event | [src/observations.c:L35](../../src/observations.c#L35) | AVAILABLE/EMPTY/GAP/INVALID; output only on AVAILABLE. | Matching boot, cursor not future/overwritten. Wrong boot/future/overwritten GAP; current sequence EMPTY. Read-only; caller owns cursor. | Stable observer; event copied. | [tests/observation_tests.c](../../tests/observation_tests.c) |

### 5.12 `include/zarc/power.h` — 5 functions

| Symbol | Source | Return/error and outputs | Preconditions and state effects | Context, ownership, lifetime, reentrancy | Candidate tests / gap |
|---|---|---|---|---|---|
| [`zarc_power_init`](../../include/zarc/power.h#L10) — initialize readiness aggregation | [src/power.c:L2](../../src/power.c#L2) | `bool`; false leaves object unchanged. | Nonzero required mask/epoch. Replaces with configured IDLE state and last_tick=now. | Single owner; no rail/reset/electrical command. | [tests/coordination_tests.c](../../tests/coordination_tests.c) |
| [`zarc_power_request`](../../include/zarc/power.h#L11) — start readiness request | [src/power.c:L14](../../src/power.c#L14) | `bool`; false for bad args/authority/busy phase. | Authorized, nonzero increasing ID, deadline>now, monotonic. Ticks before busy check; success sets WAITING and clears mask. | Single owner; authorization external; fallback policy product-owned. | [tests/coordination_tests.c](../../tests/coordination_tests.c) |
| [`zarc_power_report`](../../include/zarc/power.h#L12) — aggregate one guest | [src/power.c:L19](../../src/power.c#L19) | `bool`; malformed/mismatch/guest>=32 false before tick; later required-bit/phase refusal may follow tick mutation. | Matching epoch/request, guest<32 and required, WAITING/READY after tick. Sets/clears bit; READY when complete, FALLBACK at deadline. | Single owner; guest readiness is observation, not electrical proof. | [tests/coordination_tests.c](../../tests/coordination_tests.c) |
| [`zarc_power_tick`](../../include/zarc/power.h#L13) — advance/expire readiness | [src/power.c:L6](../../src/power.c#L6) | `bool`; false for null/unconfigured/backwards time, no mutation. | Updates last_tick; WAITING/READY at now>=deadline becomes FALLBACK and mask=0. | Single owner; inclusive expiry. | [tests/coordination_tests.c](../../tests/coordination_tests.c) |
| [`zarc_power_cancel`](../../include/zarc/power.h#L14) — cancel current request | [src/power.c:L28](../../src/power.c#L28) | `bool`; false for authority/ID/tick/terminal phase, possibly after tick mutation. | Matching authorized request, WAITING/READY after tick. Success sets CANCELLED and mask=0. | Single owner; no physical cancellation. | [tests/coordination_tests.c](../../tests/coordination_tests.c) |

### 5.13 `include/zarc/runtime.h` — 19 functions

| Symbol | Source | Return/error and outputs | Preconditions and state effects | Context, ownership, lifetime, reentrancy | Candidate tests / gap |
|---|---|---|---|---|---|
| [`zarc_runtime_init`](../../include/zarc/runtime.h#L50) — build/start runtime | [src/runtime.c:L38](../../src/runtime.c#L38) | `bool`; initial guard failure unchanged; subordinate failure can leave partially initialized object. | Zero-initialized; valid period/deadline/health, <=4 endpoints, <=14 extensions, feedback age>period, remote service present. Copies config, starts two core services, clears extension array pointer/count. | Single owner; extension array not retained, contexts borrowed; physical policy/reservation/identity external. | [tests/advisory_tests.c](../../tests/advisory_tests.c); [tests/runtime_extension_tests.c](../../tests/runtime_extension_tests.c); [tests/runtime_multi_tests.c](../../tests/runtime_multi_tests.c); [tests/runtime_tests.c](../../tests/runtime_tests.c); [tests/runtime_wire_tests.c](../../tests/runtime_wire_tests.c) |
| [`zarc_runtime_step`](../../include/zarc/runtime.h#L51) — single-endpoint batch wrapper | [src/runtime.c:L130](../../src/runtime.c#L130) | `bool`; inherits batch semantics, so true can accompany a rejected/stale/malformed/FAULT sample with invalid per-sample health. | Exactly one endpoint; delegates zero/one sample to batch. Late API-path failure may be partial. | Single owner; temporary sample copied. | [tests/advisory_tests.c](../../tests/advisory_tests.c); [tests/runtime_extension_tests.c](../../tests/runtime_extension_tests.c); [tests/runtime_tests.c](../../tests/runtime_tests.c) |
| [`zarc_runtime_health_read`](../../include/zarc/runtime.h#L54) — copy endpoint health view | [src/runtime.c:L146](../../src/runtime.c#L146) | `bool`; output unchanged on false. | Running/known ID/non-null output. Read-only; unreported maps to all failure bits. | Stable runtime observer; disjoint output. | [tests/runtime_tests.c](../../tests/runtime_tests.c); [tests/runtime_wire_tests.c](../../tests/runtime_wire_tests.c) |
| [`zarc_runtime_metrics_read`](../../include/zarc/runtime.h#L55) — copy observed metrics | [src/runtime.c:L163](../../src/runtime.c#L163) | `bool`; output unchanged on false. | Initialized nonzero boot, non-null output. Read-only; counters saturate; high-water marks observed only. | Stable observer; not WCET/resource proof. | [tests/runtime_tests.c](../../tests/runtime_tests.c) |
| [`zarc_runtime_publish_update`](../../include/zarc/runtime.h#L58) — publish reconciled metadata | [src/runtime.c:L168](../../src/runtime.c#L168) | `bool`; semantic failure clears update_valid but retains stored fields; initial guard failure does not invalidate. | Running/nonsuspended/enabled; verified valid update; increasing revision; nondecreasing time. No flash/boot/signature operation. | Trusted serialized maintenance owner; update copied. | [tests/runtime_wire_tests.c](../../tests/runtime_wire_tests.c) |
| [`zarc_runtime_invalidate_update`](../../include/zarc/runtime.h#L59) — clear update validity | [src/runtime.c:L167](../../src/runtime.c#L167) | `void`; null no-op. | Sets update_valid=false only; metadata/revision/tick retained. | Serialized owner. | Indirect: [tests/runtime_extension_tests.c](../../tests/runtime_extension_tests.c); no direct standalone call. |
| [`zarc_runtime_read_update`](../../include/zarc/runtime.h#L60) — copy fresh update status | [src/runtime.c:L176](../../src/runtime.c#L176) | `bool`; all outputs unchanged on false. | Running/nonsuspended/valid, non-null outputs, now>=tick, age<max_age (exclusive freshness). Read-only. | Stable observer; disjoint outputs. | [tests/runtime_wire_tests.c](../../tests/runtime_wire_tests.c) |
| [`zarc_runtime_remote_ready`](../../include/zarc/runtime.h#L61) — remote admission predicate | [src/runtime.c:L181](../../src/runtime.c#L181) | `bool`; true only running, nonsuspended, remote-enabled, core/health/optional service admitted. | Read-only; no freshness check in predicate itself. | Stable runtime observer. | [tests/runtime_extension_tests.c](../../tests/runtime_extension_tests.c); [tests/runtime_wire_tests.c](../../tests/runtime_wire_tests.c) |
| [`zarc_runtime_refresh`](../../include/zarc/runtime.h#L62) — tick/health/diagnostics/observation sync | [src/runtime.c:L94](../../src/runtime.c#L94) | `bool`; later failure may leave ticks/readiness/diagnostics/history mutated. | Running/nonsuspended/monotonic. Records bounded health fault transitions and synchronizes observations. | Single owner; no universal rollback. | Indirect: [tests/runtime_wire_tests.c](../../tests/runtime_wire_tests.c); no direct standalone call. |
| [`zarc_runtime_step_batch`](../../include/zarc/runtime.h#L63) — batch sample/schedule/health | [src/runtime.c:L97](../../src/runtime.c#L97) | `bool`; only API-path failures return false. Rejected/stale/malformed/FAULT samples can accompany true and clear per-sample validity/health. | <=4 unique known samples, monotonic now. Without a due release, sample tick/sequence/value are ignored. On a due release, accepted feedback may mutate domain state; sample rejection does not itself fail the batch. Later failures can be partial. | Single owner; sample array borrowed, values copied; metrics observed only. | [tests/runtime_extension_tests.c](../../tests/runtime_extension_tests.c); [tests/runtime_multi_tests.c](../../tests/runtime_multi_tests.c); [tests/runtime_tests.c](../../tests/runtime_tests.c); [tests/runtime_wire_tests.c](../../tests/runtime_wire_tests.c) |
| [`zarc_runtime_local`](../../include/zarc/runtime.h#L64) — sole-endpoint local command | [src/runtime.c:L142](../../src/runtime.c#L142) | INVALID for null/non-single endpoint; otherwise local_at statuses. Effect zeroed on those refusals. | Exactly one endpoint; delegates after local_at refresh/admission. | Single owner; authority/reservation external. | [tests/advisory_tests.c](../../tests/advisory_tests.c); [tests/runtime_extension_tests.c](../../tests/runtime_extension_tests.c); [tests/runtime_tests.c](../../tests/runtime_tests.c) |
| [`zarc_runtime_local_at`](../../include/zarc/runtime.h#L65) — selected-endpoint local command | [src/runtime.c:L135](../../src/runtime.c#L135) | INVALID for null effect; UNAVAILABLE for runtime/tick/refresh failure; controller statuses otherwise. Effect zeroed first. | Running/nonsuspended/monotonic; valid endpoint/value/validity; authority/reservation. Tick/health may mutate before refusal. | Single owner; effect retained by controller until release. | [tests/runtime_multi_tests.c](../../tests/runtime_multi_tests.c) |
| [`zarc_runtime_open`](../../include/zarc/runtime.h#L66) — remote-ready session open | [src/runtime.c:L186](../../src/runtime.c#L186) | UNAVAILABLE when not remote-ready; INVALID for tick/refresh; link statuses otherwise. | Verified session/principal, 1.0, monotonic, no accepted work. Refresh can mutate before refusal. | Single owner; identity external. | [tests/runtime_extension_tests.c](../../tests/runtime_extension_tests.c); [tests/runtime_multi_tests.c](../../tests/runtime_multi_tests.c); [tests/runtime_wire_tests.c](../../tests/runtime_wire_tests.c) |
| [`zarc_runtime_disconnect`](../../include/zarc/runtime.h#L67) — disconnect link only | [src/runtime.c:L192](../../src/runtime.c#L192) | `void`; null no-op. | Only connected flag changes; local lifecycle/domains remain. | Single owner. | [tests/runtime_multi_tests.c](../../tests/runtime_multi_tests.c); [tests/runtime_wire_tests.c](../../tests/runtime_wire_tests.c) |
| [`zarc_runtime_remote`](../../include/zarc/runtime.h#L68) — remote intent admission | [src/runtime.c:L193](../../src/runtime.c#L193) | INVALID for null effect/tick/refresh; UNAVAILABLE when not remote-ready; controller statuses otherwise. Effect zeroed first. | Remote-ready/nonsuspended/monotonic; authority/age/reservation external. Refresh and metrics can mutate before refusal. | Single owner; intent copied on fresh admission; effect retained until release. | [tests/runtime_multi_tests.c](../../tests/runtime_multi_tests.c); [tests/runtime_wire_tests.c](../../tests/runtime_wire_tests.c) |
| [`zarc_runtime_release`](../../include/zarc/runtime.h#L69) — release effect then refresh | [src/runtime.c:L202](../../src/runtime.c#L202) | `bool`; can clear effect then return false on health refresh. | Running/nonsuspended; exact outstanding effect identity; monotonic. No rollback after ownership clear. | Single owner supplies no-future-execution proof. | [tests/runtime_extension_tests.c](../../tests/runtime_extension_tests.c); [tests/runtime_multi_tests.c](../../tests/runtime_multi_tests.c); [tests/runtime_tests.c](../../tests/runtime_tests.c); [tests/runtime_wire_tests.c](../../tests/runtime_wire_tests.c) |
| [`zarc_runtime_suspend`](../../include/zarc/runtime.h#L72) — quiesce/suspend logical runtime | [src/runtime.c:L205](../../src/runtime.c#L205) | `bool`; guard/idle/tick/lifecycle/refresh failure may leave partial state. | Running/nonsuspended, now<deadline, no pending/outstanding. Success invalidates update, releases core readiness, clears observed flags, refreshes health. | Single owner; provider quiescent; native power separate. | [tests/runtime_extension_tests.c](../../tests/runtime_extension_tests.c); [tests/runtime_multi_tests.c](../../tests/runtime_multi_tests.c) |
| [`zarc_runtime_resume`](../../include/zarc/runtime.h#L73) — reset health/schedule and resume | [src/runtime.c:L213](../../src/runtime.c#L213) | `bool`; later failure may leave partial state. | Running/suspended/monotonic; now<=UINT64_MAX-deadline. Resets health/schedule, resumes composition, sets sample_not_before=now before refresh. | Single owner; new ordered samples required before admission. | [tests/runtime_extension_tests.c](../../tests/runtime_extension_tests.c); [tests/runtime_multi_tests.c](../../tests/runtime_multi_tests.c) |
| [`zarc_runtime_stop`](../../include/zarc/runtime.h#L74) — idle quiesce/stop | [src/runtime.c:L220](../../src/runtime.c#L220) | `bool`; guard/idle/tick/quiesce/stop failure can leave partial composition state. | Running, now<deadline, monotonic, idle; quiesce unless suspended. Successful composition stop immediately sets running=false/suspended=false; no later refusal exists. | Single owner; provider quiescent; release callbacks synchronous. | [tests/runtime_extension_tests.c](../../tests/runtime_extension_tests.c); [tests/runtime_multi_tests.c](../../tests/runtime_multi_tests.c); [tests/runtime_tests.c](../../tests/runtime_tests.c) |

### 5.14 `include/zarc/runtime_wire.h` — 1 function

| Symbol | Source | Return/error and outputs | Preconditions and state effects | Context, ownership, lifetime, reentrancy | Candidate tests / gap |
|---|---|---|---|---|---|
| [`zarc_runtime_dispatch`](../../include/zarc/runtime_wire.h#L16) — scoped serialized frame dispatch | [src/runtime_wire.c:L11](../../src/runtime_wire.c#L11) | `bool`; initial malformed args return false before outputs; otherwise RESULT payload[0] carries `zarc_conn_status`. Full-refresh failure can return false after output initialization only in the final data-operation branch. | Trusted peer/principal/allow callback, nonzero request ID, payload<=256. Initial/renewal HELLO and same-principal stale-session REQUEST_STATUS precede full refresh. Only the final connected, matching-session data-operation branch refreshes before operation recognition, length validation and authorization, so its unsupported/malformed/unauthorized operations can mutate expiry/health/diagnostics/observations. Missing current-session REQUEST_STATUS returns UNKNOWN_OUTCOME without allow(), contradicting the header's mandatory-callback wording and remaining OPEN. | Serialized transport owner; peer/context/frame borrowed; result/effect caller-owned; admitted effect retained until release. MODE has no branch; SUBSCRIBE only returns a barrier and does not register durable delivery. | [tests/runtime_wire_tests.c](../../tests/runtime_wire_tests.c) |

### 5.15 `include/zarc/schedule.h` — 3 functions

| Symbol | Source | Return/error and outputs | Preconditions and state effects | Context, ownership, lifetime, reentrancy | Candidate tests / gap |
|---|---|---|---|---|---|
| [`zarc_periodic_init`](../../include/zarc/schedule.h#L13) — initialize absolute schedule | [src/schedule.c:L4](../../src/schedule.c#L4) | `bool`; false leaves object unchanged. | Nonzero period/deadline, deadline<=period, first+deadline no overflow. Replaces object on success. | Single owner; monotonic clock external; no wrap guarantee. | [tests/autonomy_tests.c](../../tests/autonomy_tests.c); [tests/runtime_tests.c](../../tests/runtime_tests.c) |
| [`zarc_periodic_poll`](../../include/zarc/schedule.h#L14) — coalesce/poll due work | [src/schedule.c:L8](../../src/schedule.c#L8) | `bool`; output zeroed after validation; true even for no work/exhausted/missed. | Configured/non-null output/monotonic. Expires pending deadline, coalesces missed cycles without burst replay, counters saturate; next-release overflow only exhausts, while deadline overflow/expiry records a miss. | Single owner; output caller-owned. | [tests/autonomy_tests.c](../../tests/autonomy_tests.c); [tests/runtime_tests.c](../../tests/runtime_tests.c) |
| [`zarc_periodic_complete`](../../include/zarc/schedule.h#L16) — complete current release | [src/schedule.c:L24](../../src/schedule.c#L24) | `bool`; false leaves outputs/state unchanged. | Pending work, exact current release, non-null on_time, monotonic. Success clears pending; on_time is now<deadline; counters saturate. | Single owner; stale completion never closes later work. | [tests/autonomy_tests.c](../../tests/autonomy_tests.c); [tests/runtime_tests.c](../../tests/runtime_tests.c) |

### 5.16 `include/zarc/sensor.h` — 4 functions

| Symbol | Source | Return/error and outputs | Preconditions and state effects | Context, ownership, lifetime, reentrancy | Candidate tests / gap |
|---|---|---|---|---|---|
| [`zarc_sensor_init`](../../include/zarc/sensor.h#L31) — initialize numeric contract | [src/sensor.c:L3](../../src/sensor.c#L3) | `bool`; false leaves object unchanged. | Nonzero IDs/max_age/boot, scale [-9,9], ordered range. Copies config and creates UNKNOWN sample via local object. | Single owner; benign reference, not safety-qualified. | [tests/sensor_tests.c](../../tests/sensor_tests.c); [tests/calibration_tests.c](../../tests/calibration_tests.c) |
| [`zarc_sensor_publish`](../../include/zarc/sensor.h#L34) — accept VALID/FAULT sample | [src/sensor.c:L22](../../src/sensor.c#L22) | `bool`; rejected sample leaves state unchanged. | Matching boot, increasing sequence, nondecreasing sample/now, sample<=now, VALID range and exclusive freshness. FAULT stores value zero. | Single owner; invalid physical data explicit, not clamped. | [tests/sensor_tests.c](../../tests/sensor_tests.c); [tests/calibration_tests.c](../../tests/calibration_tests.c) |
| [`zarc_sensor_snapshot`](../../include/zarc/sensor.h#L37) — copy/age sample | [src/sensor.c:L41](../../src/sensor.c#L41) | `bool`; false leaves output/last_tick unchanged. | Initialized/non-null output/monotonic. Success advances last_tick; VALID ages to STALE at age>=max_age; non-VALID output value zero. | Single owner; stored latest not modified. | [tests/sensor_tests.c](../../tests/sensor_tests.c); [tests/calibration_tests.c](../../tests/calibration_tests.c) |
| [`zarc_sensor_quantize_ratio`](../../include/zarc/sensor.h#L43) — integer ratio conversion | [src/sensor.c:L59](../../src/sensor.c#L59) | `bool`; output unchanged on false. | Non-null output, nonzero denominator, not INT64_MIN/-1, rounded result fits int32. Ties away from zero; no FPU. | Pure/reentrant with disjoint output. | [tests/sensor_tests.c](../../tests/sensor_tests.c); [tests/calibration_tests.c](../../tests/calibration_tests.c) |

### 5.17 `include/zarc/traffic.h` — 2 functions

| Symbol | Source | Return/error and outputs | Preconditions and state effects | Context, ownership, lifetime, reentrancy | Candidate tests / gap |
|---|---|---|---|---|---|
| [`zarc_traffic_push`](../../include/zarc/traffic.h#L13) — enqueue core/bulk frame | [src/traffic.c:L2](../../src/traffic.c#L2) | `bool`; full selected ring increments saturating rejected count and returns false without queue mutation. | Non-null queue/frame, payload<=256, ring space. Copies frame, increments count/peak. | Serialized C3 worker only; core 4/bulk 2 independent; frame copied. | [tests/autonomy_tests.c](../../tests/autonomy_tests.c) |
| [`zarc_traffic_pop`](../../include/zarc/traffic.h#L14) — dequeue with core priority | [src/traffic.c:L14](../../src/traffic.c#L14) | `bool`; null/empty leaves outputs unchanged. | Non-null output/core and nonempty ring. Writes frame/core and advances selected ring. | Serialized C3 worker only; output caller-owned. | [tests/autonomy_tests.c](../../tests/autonomy_tests.c) |

### 5.18 `include/zarc/update.h` — 10 functions

| Symbol | Source | Return/error and outputs | Preconditions and state effects | Context, ownership, lifetime, reentrancy | Candidate tests / gap |
|---|---|---|---|---|---|
| [`zarc_update_state_valid`](../../include/zarc/update.h#L14) — validate decision state | [src/update.c:L9](../../src/update.c#L9) | `bool`; false for invalid configured/policy/active/phase/candidate state. | Read-only; phase-dependent candidate compatibility/distinct/newer rules. | Pure/reentrant over stable update. | Indirect: [tests/runtime_wire_tests.c](../../tests/runtime_wire_tests.c), [tests/update_journal_tests.c](../../tests/update_journal_tests.c); no direct standalone call. |
| [`zarc_update_init`](../../include/zarc/update.h#L15) — initialize verified active image | [src/update.c:L18](../../src/update.c#L18) | `bool`; false leaves object unchanged. | Valid policy/image, boot_verified, compatibility. Copies policy/active, ACTIVE phase. | Caller supplies approved verification; no signature/flash operation. | [tests/coordination_tests.c](../../tests/coordination_tests.c); [tests/runtime_wire_tests.c](../../tests/runtime_wire_tests.c); [tests/update_journal_tests.c](../../tests/update_journal_tests.c) |
| [`zarc_update_stage`](../../include/zarc/update.h#L16) — stage eligible candidate | [src/update.c:L22](../../src/update.c#L22) | OK/DENIED/INVALID/CONFLICT; failures unchanged. | ACTIVE phase; verified/eligible/recovery facts; compatible newer distinct image. Success copies candidate/STAGED. | Portable decision owner; supplied facts not signature proof. | [tests/coordination_tests.c](../../tests/coordination_tests.c); [tests/update_journal_tests.c](../../tests/update_journal_tests.c) |
| [`zarc_update_trial_request`](../../include/zarc/update.h#L17) — request trial phase | [src/update.c:L28](../../src/update.c#L28) | OK/DENIED/INVALID/CONFLICT; failures unchanged. | STAGED and eligible. Success phase TRIAL_REQUESTED only; no boot request. | Portable decision owner. | [tests/coordination_tests.c](../../tests/coordination_tests.c); [tests/update_journal_tests.c](../../tests/update_journal_tests.c) |
| [`zarc_update_boot_report`](../../include/zarc/update.h#L18) — reconcile boot image | [src/update.c:L34](../../src/update.c#L34) | OK/DENIED/INVALID; DENIED can set UNAVAILABLE. | Verified running image. Requested candidate→TRIAL; active→ACTIVE/clear candidate; bad/unexpected→UNAVAILABLE. | Verified boot metadata external; no reset/boot request. | [tests/coordination_tests.c](../../tests/coordination_tests.c); [tests/update_journal_tests.c](../../tests/update_journal_tests.c) |
| [`zarc_update_confirm`](../../include/zarc/update.h#L19) — confirm trial | [src/update.c:L45](../../src/update.c#L45) | OK/DENIED/INVALID/CONFLICT; failed facts return DENIED and set RECOVERY_REQUIRED. | TRIAL phase; healthy/compatible/eligible. Success promotes candidate, clears it, ACTIVE. | Integrator owns atomic persistence; no hardware action. | [tests/coordination_tests.c](../../tests/coordination_tests.c) |
| [`zarc_update_prepare_confirmation`](../../include/zarc/update.h#L22) — persist confirmation intent | [src/update.c:L51](../../src/update.c#L51) | OK/DENIED/INVALID/CONFLICT; failed facts return DENIED and set RECOVERY_REQUIRED. | TRIAL phase; healthy/compatible/eligible. Success CONFIRMING without image change. | Caller must persist before bootloader confirmation; function does not persist. | [tests/update_journal_tests.c](../../tests/update_journal_tests.c) |
| [`zarc_update_reconcile_confirmation`](../../include/zarc/update.h#L23) — reconcile confirmed candidate | [src/update.c:L57](../../src/update.c#L57) | OK/DENIED/INVALID/CONFLICT; failed facts/identity return DENIED and set RECOVERY_REQUIRED. | CONFIRMING; verified/confirmed exact compatible candidate. Success promotes/clears/ACTIVE. | No bootloader write/request; running image borrowed/copied on success. | [tests/update_journal_tests.c](../../tests/update_journal_tests.c) |
| [`zarc_update_recover_boot`](../../include/zarc/update.h#L26) — recover durable boot state | [src/update.c:L65](../../src/update.c#L65) | OK/DENIED/INVALID; DENIED can set UNAVAILABLE or RECOVERY_REQUIRED. | Verified running image/confirmation. Confirming candidate reconciles; confirmed active retains STAGED metadata otherwise ACTIVE; unconfirmed requested candidate→TRIAL; unexpected→RECOVERY_REQUIRED. | No reset/flash/confirmation write; durable state supplied externally. | [tests/update_journal_tests.c](../../tests/update_journal_tests.c) |
| [`zarc_update_interrupt`](../../include/zarc/update.h#L27) — interrupt active update work | [src/update.c:L83](../../src/update.c#L83) | `void`; null/unconfigured no-op. | ACTIVE/STAGED/TRIAL_REQUESTED/TRIAL→RECOVERY_REQUIRED; other phases unchanged. | Portable decision owner; no persistence/hardware action. | [tests/coordination_tests.c](../../tests/coordination_tests.c) |

### 5.19 `include/zarc/update_journal.h` — 3 functions

| Symbol | Source | Return/error and outputs | Preconditions and state effects | Context, ownership, lifetime, reentrancy | Candidate tests / gap |
|---|---|---|---|---|---|
| [`zarc_update_journal_stage`](../../include/zarc/update_journal.h#L8) — stage 77-byte update payload | [src/update_journal.c:L12](../../src/update_journal.c#L12) | `zarc_config_status`; invalid update INVALID; config-stage status otherwise; slot only on OK. | Valid update and increasing revision. Explicit phase/policy/active/candidate bytes; inactive slot prepared, selection unchanged. | Serialized store owner; update borrowed/encoded; verified identity external. | [tests/update_journal_tests.c](../../tests/update_journal_tests.c) |
| [`zarc_update_journal_commit`](../../include/zarc/update_journal.h#L9) — commit update journal | [src/update_journal.c:L21](../../src/update_journal.c#L21) | Underlying config OK/INVALID/CONFLICT. | Matching schema `0x5a550001`/revision. Marker last; active match idempotent. | Serialized owner; durable atomic commit caller-owned. | [tests/update_journal_tests.c](../../tests/update_journal_tests.c) |
| [`zarc_update_journal_load`](../../include/zarc/update_journal.h#L10) — load/validate update journal | [src/update_journal.c:L24](../../src/update_journal.c#L24) | OK/INVALID/UNAVAILABLE/CONFLICT; outputs only on OK. | Exact 77-byte payload, exact policy match, valid reconstructed state. Wrong length/policy UNAVAILABLE; invalid state INVALID. | Stable store/policy; disjoint outputs; CRC not authentication. | [tests/update_journal_tests.c](../../tests/update_journal_tests.c) |

## 6. Known limitations and non-support boundaries

1. **Composition contexts are borrowed.** Copying a descriptor does not copy or extend the lifetime of its `context` or callback target.
2. **The controller reservation boolean is not unforgeable.** `reserved`/`effect_slot_reserved` records a caller assertion; it is not a capability, lock, or proof of physical exclusivity.
3. **Portable objects are not generally thread-safe.** Single-owner serialization is the default. Pure/read-only reentrancy observations do not approve concurrent mutation or lock-free use.
4. **`uint64_t` timestamps have no universal timebase or wrap contract.** Callers must provide consistent monotonic ticks, epochs, and boot/session identity. Local overflow checks are not a global time architecture.
5. **C structs are not an external wire ABI.** Only the explicit byte layouts described above are serialized; native padding, endianness, pointer size, and enum representation are not wire contracts.
6. **CRC is not authentication.** It detects corruption only and does not establish signer identity, provenance, authorization, freshness, or rollback resistance.
7. **MODE, subscription, and lifecycle mismatches belong to WP04.** The frame codec and low-level link ledger recognize `ZARC_OP_MODE`, but `zarc_runtime_dispatch` has no MODE branch. `ZARC_OP_SUBSCRIBE` returns a current barrier and does not register durable delivery. These are **not** represented as supported runtime semantics. Related lifecycle/transport mismatches remain WP04 work, consistent with [WP01-COMPOSITION.md](WP01-COMPOSITION.md), [WP02-EXECUTION-REVIEW.md](WP02-EXECUTION-REVIEW.md), and [SWE2-CLOSURE-REVIEW.md](SWE2-CLOSURE-REVIEW.md).
8. **No physical or safety qualification is implied.** Sensor, power, controller, transport, and update APIs are portable reference behavior. Verified/eligible/authorized flags are supplied facts, not hardware or cryptographic proof. Platform notes in [Zephyr README](../../platform/zephyr/README.md), [adapter README](../../platform/zephyr/adapters/README.md), and [transport contracts](../../platform/zephyr/adapters/TRANSPORT.md) remain applicable.
9. **No timing/resource budget is approved.** Fixed capacities, counters, and observed high-water marks are implementation constants/measurements, not WCET, memory, stack, or hardware guarantees.
10. **Runtime sample and wire-dispatch failure boundaries need review.** Batch success does not imply every sample was accepted or healthy. Full wire refresh precedes operation/length/scope rejection only in the final connected, matching-session data-operation branch; a missing current-session status query bypasses `allow()` despite the header wording. These are recorded implementation facts and OPEN review findings, not approved semantics.

## 7. Inventory completeness check

The repository validator [verify_architecture_completion.py](../verify_architecture_completion.py) enforces the complete inventory with strict duplicate-key/nonfinite-JSON rejection, exact schema and type checks, repository-contained path resolution, Git-attribute-aware historical/current blob identity, C tokenization that removes comments and preprocessor directives without losing line boundaries, declaration and definition signature comparison, exact header/source references, and JSON/Markdown/source/test consistency. It also constructs the full static/internal/cross-unit call graph and requires every listed candidate test to reach its symbol and every unit test to reach at least one symbol in that unit.

The verified inventory has:

- 19 JSON header paths exactly equal to the 19 public headers;
- 19 corresponding source units and all 38 recorded blob IDs equal to the reviewed source identity;
- 112 unique JSON symbols exactly equal to the tokenized public declarations and source definitions;
- exact per-unit component, interface, requirement, source, header, and candidate-test mappings;
- an explicit `verification_gap` for each symbol without a direct listed test call, including the empty `tests` list for `zarc_cache_invalidate`;
- exact API Markdown status, commits, date, counts, evidence classes, blob/allocation rows, ordered symbol sections, references, test links, and completeness result.

Result: **PASS — 19 headers, 19 units, 112 symbols, exact tokenized declaration/definition equality and call-graph consistency.** This is structural inventory evidence only, not a test verdict, approved ABI, requirements acceptance, or SWE.3 admission.

## 8. Package references

- [Root README](../../README.md)
- [Architecture baseline](../architecture/BASELINE.md)
- [Requirements verification CSV](../architecture/12-Requirements-Verification.csv)
- [Software architecture](../realization/SOFTWARE-ARCHITECTURE.md)
- [Component catalog](../realization/component-catalog.json)
- [Interface catalog](../realization/interface-catalog.json)
- [Implementation status](../IMPLEMENTATION-STATUS.md)
- [Requirement trace](../REQUIREMENT-TRACE.csv)
- [WP01 composition](WP01-COMPOSITION.md)
- [WP02 execution review](WP02-EXECUTION-REVIEW.md)
- [SWE2 closure review](SWE2-CLOSURE-REVIEW.md)
- [Zephyr platform README](../../platform/zephyr/README.md)
- [Zephyr adapters README](../../platform/zephyr/adapters/README.md)
- [Zephyr transport contracts](../../platform/zephyr/adapters/TRANSPORT.md)

### Successor source identity note

The historical source identity in this record is retained. The candidate D05 correction in `src/runtime_wire.c` changes only initial HELLO version arguments to the existing connect constants; the public declaration, definition line and ABI remain unchanged. The architecture gate separately checks the exact historical and current blobs. See [WP04](WP04-CONNECTIVITY-HOST.md) for the residual compatibility work.

### Successor direct cache invalidation verification

The historical inspected-source record above is unchanged. The current [connect contract test](../../tests/connect_tests.c) adds a direct regression for the previously unreferenced cache invalidation API: clearing validity without erasing retained identity/value, rejecting event admission while invalid, repeated invalidation, null no-op and reacquisition through a distinct observation epoch. The architecture validator retains both exact historical and successor test blobs and verifies the successor direct call. Historical missing-test metadata remains historical; the live candidate test-reference inventory has no unmapped public symbol when this check passes. This is not a closure of the separate cache reconciliation policy or proof of product acceptance. Execution results come from applicable CI for the exact successor revision.

### RF08 successor source correction

The historical snapshot-cache behavior recorded above is preserved as an observation of the inspected source. The current [connect implementation](../../src/connect.c) rejects same-identity generation/sequence regression and same-generation value disagreement even when validity has been cleared. The current source and regression are pinned independently of the historical identities. No public signature or definition line changes; external identity provenance and acceptance remain open.

### RF06 successor startup source and test identity

The historical API inventory remains unchanged. The current [runtime implementation](../../src/runtime.c) checks aggregate composition startup, rejects required failure and invokes the existing quiesce/stop cleanup contract. The [runtime extension regression](../../tests/runtime_extension_tests.c) checks required versus optional startup behavior and retry. Exact successor source and test identities are checked separately from historical blobs. Public declarations and definition line numbers remain unchanged. This is a candidate correction, not proof of actual callback timing or general rollback across all lifecycle failures.

### RF02 successor authorization consistency

The historical dispatch observation remains unchanged. The current [dispatch implementation](../../src/runtime_wire.c) consistently checks request-status scope for retained and unknown results; the [wire regression](../../tests/runtime_wire_tests.c) verifies the candidate policy. Exact original, intermediate version-constant correction and current source identities are checked separately, with the original and successor test blobs pinned. This is not a trusted transport or product acceptance claim.
