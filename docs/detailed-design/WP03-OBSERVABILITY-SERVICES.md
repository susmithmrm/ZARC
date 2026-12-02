# WP03 — observability and local services detailed design

Copyright (c) 2026 Susmith Manalil Radhakrishnan. SPDX-License-Identifier: MIT.

**Status:** candidate SWE.2 supporting detailed design for C07–C11 with C06 supervision integration, including proposed SWE.3 unit semantics. It is not an admitted implementation change, configuration, replacement requirements baseline, verification report, or claim of product qualification.

## 1. Authority, evidence discipline and source identity

### 1.1 Evidence classes used throughout this document

| Evidence class | Meaning and permitted claim |
|---|---|
| **OBSERVED_IMPLEMENTATION** | Behavior, type, constant, dependency or test assertion read from the actual repository at the source identity below. This proves source presence and the stated source-level behavior only; it does not prove execution, timing, physical behavior, completeness, safety, security or requirement acceptance. |
| **PROPOSED_DESIGN** | A subordinate design intention, allocation, state/error rule, integration sequence or verification direction requiring review. It is not represented as current code or approved product behavior. |
| **APPROVED_ALLOCATION/OPEN_EXTERNAL** | Used with an explicit subdisposition. **APPROVED** identifies a frozen requirement or controlled logical-design statement. **OPEN_EXTERNAL** identifies an unapproved product bound, configuration fact, physical/provider result, authorization decision or independent evidence dependency. A proposed port with `approval: OPEN` remains OPEN_EXTERNAL. |

**OBSERVED_IMPLEMENTATION:** every quantitative capacity in Section 7 is a source constant or arithmetic derived from source constants. None is promoted to an approved product budget. **PROPOSED_DESIGN:** where this document defines a desired behavior that is absent from source, it is labeled as a delta rather than described as existing. **APPROVED_ALLOCATION/OPEN_EXTERNAL:** Z12 remains the sole normative requirements register; all implementation acceptance remains OPEN/NOT RUN.

### 1.2 Controlled and inspected identities

| Item | Identity / disposition | Evidence |
|---|---|---|
| Governing instructions | [AGENTS.md](../../AGENTS.md), including mission drift, evidence, change-control and truthfulness controls | **APPROVED_ALLOCATION/OPEN_EXTERNAL — APPROVED process policy** |
| Requirements authority | `requirements-v1.0.0` at `f0ba658a7eab25bd46f705deddf9e4dcb538dbbd`; [Z12](../architecture/12-Requirements-Verification.csv) is canonical | **APPROVED_ALLOCATION/OPEN_EXTERNAL — APPROVED baseline; 267 acceptance records NOT RUN** |
| Logical architecture authority | `architecture-v1.0.0` at `0a43c27152f935461a81a45b8d492e35f2b7057c`; [software architecture](../realization/SOFTWARE-ARCHITECTURE.md), [component catalog](../realization/component-catalog.json), [interface catalog](../realization/interface-catalog.json), [reference design](../realization/reference-design.json) | **APPROVED_ALLOCATION/OPEN_EXTERNAL — APPROVED logical snapshot; concrete configuration admission OPEN** |
| Source inspection identity | Branch `fix/windows-checkout-eol-verification`, HEAD `0fde5ffbd35000ed9e1688b465a5f30c4bfbbbfd`, commit date 2026-11-29; source content is checked independently of documentation-only worktree changes | **OBSERVED_IMPLEMENTATION** |
| Logical-baseline source inspection | The software architecture records source inspection at `6268a18f172c33de55d524de5bfb6a4590cb4989`; this document instead cites the actual HEAD above | **OBSERVED_IMPLEMENTATION** |
| Current admission | A01 OPEN; A02–A05 BLOCKED; A06–A07 OPEN in [logical baseline](../realization/LOGICAL-BASELINE.md#mandatory-outstanding-gates) | **APPROVED_ALLOCATION/OPEN_EXTERNAL — OPEN_EXTERNAL** |
| Scope of this file | C07 typed sensing/calibration; C08 observation/catalog/correlation; C09 diagnostics; C10 persistence/migration; C11 vehicle/network/power policy; C06 supervision integration | **PROPOSED_DESIGN** |
| Explicit non-scope | No source, test, build, frozen `docs/architecture`, or `docs/realization` modification; no physical actuator, rail sequencing, external diagnostic client, host, cloud or AI admission | **PROPOSED_DESIGN** |

### 1.3 Source set and limits of review

**OBSERVED_IMPLEMENTATION:** the reviewed portable sources are [sensor.c](../../src/sensor.c), [calibration.c](../../src/calibration.c), [observations.c](../../src/observations.c), [diagnostics.c](../../src/diagnostics.c), [health.c](../../src/health.c), [config_store.c](../../src/config_store.c), [diag_store.c](../../src/diag_store.c), [power.c](../../src/power.c), [schedule.c](../../src/schedule.c), [traffic.c](../../src/traffic.c), [runtime.c](../../src/runtime.c), [controller.c](../../src/controller.c), [domain.c](../../src/domain.c), [connect.c](../../src/connect.c) and [composition.c](../../src/composition.c), together with their public headers. Native adapters reviewed are [sensor_sample.c](../../platform/zephyr/adapters/sensor_sample.c), [observation_bus.c](../../platform/zephyr/adapters/observation_bus.c), [storage.c](../../platform/zephyr/adapters/storage.c), [device_pm.c](../../platform/zephyr/adapters/device_pm.c) and [watchdog.c](../../platform/zephyr/adapters/watchdog.c).

**OBSERVED_IMPLEMENTATION:** candidate tests reviewed are [sensor_tests.c](../../tests/sensor_tests.c), [calibration_tests.c](../../tests/calibration_tests.c), [observation_tests.c](../../tests/observation_tests.c), [supervision_tests.c](../../tests/supervision_tests.c), [config_migration_tests.c](../../tests/config_migration_tests.c), [diag_store_tests.c](../../tests/diag_store_tests.c), [runtime_tests.c](../../tests/runtime_tests.c), [coordination_tests.c](../../tests/coordination_tests.c), [autonomy_tests.c](../../tests/autonomy_tests.c) and the relevant native cases in [provider-tests/src/main.c](../../platform/zephyr/provider-tests/src/main.c).

**PROPOSED_DESIGN:** this is a targeted detailed design, not an exhaustive line-by-line audit of all repository functionality. **APPROVED_ALLOCATION/OPEN_EXTERNAL:** test-source presence, historical CI statements and the documentation checks run for this authoring task are not Z12 acceptance, independent review, physical qualification or proof of native durability.

## 2. Static component and dependency view

### 2.1 Observed portable and native dependency view

| Component / unit | Actual source-level dependency and boundary | Evidence |
|---|---|---|
| C07 sensor | `zarc_sensor` is a standalone single-owner value/state object; it imports no RTOS, driver, storage or scheduler API | **OBSERVED_IMPLEMENTATION** — [sensor.h:6-44](../../include/zarc/sensor.h#L6-L44) |
| C07 calibration | `calibration.c` uses `sensor.c` quantizer and `config_store.c`; host CMake publicly links `zarc_calibration` to `zarc_sensor` and `zarc_supervision` | **OBSERVED_IMPLEMENTATION** — [calibration.c:28-35](../../src/calibration.c#L28-L35), [CMakeLists.txt:29-32](../../CMakeLists.txt#L29-L32) |
| C08 observation stream | `observations.c` copies `zarc_controller_snapshot`; host CMake builds controller and observations together, linked to domain/connect | **OBSERVED_IMPLEMENTATION** — [observations.c:6-26](../../src/observations.c#L6-L26), [CMakeLists.txt:36-39](../../CMakeLists.txt#L36-L39) |
| C09 diagnostics | `diagnostics.c` is portable bounded storage/coalescing; `diag_store.c` depends on it and adds a fixed little-endian snapshot codec | **OBSERVED_IMPLEMENTATION** — [diagnostics.c:7-25](../../src/diagnostics.c#L7-L25), [diag_store.c:32-56](../../src/diag_store.c#L32-L56) |
| C10 config store | `config_store.c` is an in-memory two-slot byte model; native `storage.c` maps whole byte records to Zephyr NVS | **OBSERVED_IMPLEMENTATION** — [config_store.h:6-20](../../include/zarc/config_store.h#L6-L20), [storage.c:4-19](../../platform/zephyr/adapters/storage.c#L4-L19) |
| C11 readiness / periodic / traffic | `power.c`, `schedule.c` and `traffic.c` are separate portable units; none is a rail sequencer or native network manager | **OBSERVED_IMPLEMENTATION** — [power.h:8-14](../../include/zarc/power.h#L8-L14), [schedule.h:11-16](../../include/zarc/schedule.h#L11-L16), [traffic.h:11-14](../../include/zarc/traffic.h#L11-L14) |
| C06 integration | `health.c` supplies supervision state; `watchdog.c` feeds only after a successful required-healthy check; `runtime.c` creates one health policy per controller endpoint | **OBSERVED_IMPLEMENTATION** — [health.c:25-38](../../src/health.c#L25-L38), [watchdog.c:13-17](../../platform/zephyr/adapters/watchdog.c#L13-L17), [runtime.c:31-36](../../src/runtime.c#L31-L36) |
| Runtime aggregation | `zarc_runtime` embeds composition, controller, health, diagnostics, observations, periodic cycle, metrics and update status; it does not embed sensor, calibration, config store, diagnostic journal, power or traffic | **OBSERVED_IMPLEMENTATION** — [runtime.h:30-46](../../include/zarc/runtime.h#L30-L46) |
| Native reference build | Runtime CMake adds observation, storage and device-PM adapters directly; it includes runtime/controller/health/diagnostics/config/diag/power/schedule/observations but not sensor, calibration or traffic | **OBSERVED_IMPLEMENTATION** — [runtime/CMakeLists.txt:20-31](../../platform/zephyr/runtime/CMakeLists.txt#L20-L31) |
| Native adapter selection | Adapter CMake conditionally selects NVS, zbus, runtime PM and sensor sources; the runtime application's direct adapter list is not itself conditional | **OBSERVED_IMPLEMENTATION** — [adapters/CMakeLists.txt:3-32](../../platform/zephyr/adapters/CMakeLists.txt#L3-L32) |

### 2.2 Proposed responsibility and interface view

| Producer / owner | Consumer / dependency | Interface and intended direction | Evidence |
|---|---|---|---|
| C04 native device owner; C07 semantic owner | C02 local owner; C08 authorized view | I02 typed sample; source, value, unit/scale, boot, sequence, timestamp, quality and calibration identity; bounded copy or explicit transfer | **PROPOSED_DESIGN** — [I02](../realization/interface-catalog.json#L25-L42) |
| C07 calibration owner | C10 storage; C15 activation coordinator | I07 versioned calibration record, range/provenance, staged versus active state, authorized activation and completion semantics | **PROPOSED_DESIGN** — [I07](../realization/interface-catalog.json#L128-L143) |
| C02/C06/C09/C11 object owners; C08 coordinator | Authorized local reader; optional selected peer | I03 read-only owner snapshot or bounded copied event, separate producer epoch and link session, gap/drop accounting | **PROPOSED_DESIGN** — [I03](../realization/interface-catalog.json#L44-L71) |
| C09 diagnostic policy | C14 selected protocol adapter; C17 authorization | I08 event mapping, measured quality, qualification, enable/storage, counters/aging, freeze-frame and scoped operations | **PROPOSED_DESIGN** — [I08](../realization/interface-catalog.json#L146-L160) |
| C10 record/storage owner | C07/C09/C11/C15 | I07 block identity, schema/revision/length, integrity, staged/active state and durable completion distinct from authorization | **PROPOSED_DESIGN** — [I07](../realization/interface-catalog.json#L128-L143) |
| C11 product mode/power policy | C16 guest coordinator; C02/C13 | I09 independent mode domain, requested state, readiness set, deadline, wake reason and fallback | **PROPOSED_DESIGN** — [I09](../realization/interface-catalog.json#L163-L176) |
| C08 authorized catalog | C17 local view; C21 selected exporter; C23 approved status | I12 stable object/schema/unit/provenance/scope/visibility and evidence verdict; optional host, bounded conversion | **PROPOSED_DESIGN** — [I12](../realization/interface-catalog.json#L226-L241) |
| C03/runnable owners | C06 supervisor; C04 watchdog owner | I06 alive, deadline and logical progress are distinct; only approved owner services watchdog | **PROPOSED_DESIGN** — [I06](../realization/interface-catalog.json#L114-L125) |

**PROPOSED_DESIGN:** required startup edges shall be acyclic and function-specific. Observation export is not a synchronous prerequisite for unrelated local control; persistence is not a prerequisite for an independent local function unless the approved allocation says so; host and guest readiness do not confer controller or physical authority. **APPROVED_ALLOCATION/OPEN_EXTERNAL:** the concrete graph, required/optional flags and per-function independence remain OPEN under A02/A06.

### 2.3 Relevant proposed port instances

| Port | Proposed contract from reference design | Current realization / approval | Evidence |
|---|---|---|---|
| P01 / I02 | `endpoint:uint32`, `epoch:uint64`, `sequence:uint64`, `sample_ms:uint64`, `value:enum`, `quality:enum`; one latest value, coalescing and sequence-gap count | Logical schema only; `approval: OPEN`; not the C07 sensor ABI | **PROPOSED_DESIGN; APPROVED_ALLOCATION/OPEN_EXTERNAL — OPEN_EXTERNAL** — [P01](../realization/reference-design.json#L265-L309) |
| P04 / I03 | Coherent read-only snapshot with endpoint, epoch, generation, sample time, quality, observed, separate desired, ready and drop count | Current `zarc_observation` lacks desired, unit/scale, drop count, timebase and uncertainty | **PROPOSED_DESIGN; OBSERVED_IMPLEMENTATION delta** — [P04](../realization/reference-design.json#L393-L451), [controller.h:22-24](../../include/zarc/controller.h#L22-L24) |
| P05 / I06 | Stable runnable, epoch, ordered sequence, completion time, deadline result and logical state; latest progress plus miss/overflow count | `zarc_health` has per-entry sequence and time but no runnable descriptor, deadline-result enum or overflow counter | **PROPOSED_DESIGN; OBSERVED_IMPLEMENTATION delta** — [P05](../realization/reference-design.json#L454-L497), [health.h:6-17](../../include/zarc/health.h#L6-L17) |
| P07 / I12 | Versioned local catalog read with object ID, schema, access, state and build/config provenance | No runtime catalog API exists in the reviewed observation stream | **PROPOSED_DESIGN; APPROVED_ALLOCATION/OPEN_EXTERNAL — OPEN_EXTERNAL** — [P07](../realization/reference-design.json#L541-L579) |

### 2.4 Material independence correction

**OBSERVED_IMPLEMENTATION:** observation independence from local control is **not established**. `core_start` returns `observations.valid`; `update_health` ends with `zarc_observation_stream_sync`; `zarc_runtime_refresh`, local admission and remote admission return failure when that sync fails ([runtime.c:17-18](../../src/runtime.c#L17-L18), [runtime.c:68-95](../../src/runtime.c#L68-L95), [runtime.c:132-137](../../src/runtime.c#L132-L137), [runtime.c:183-195](../../src/runtime.c#L183-L195)). Sequence exhaustion, controller boot/count mismatch, snapshot failure or generation regression can therefore gate startup/local admission or make the view invalid while affecting control.

**OBSERVED_IMPLEMENTATION:** the native fixture also exits when observer pumping fails ([main.c:121-126](../../platform/zephyr/runtime/src/main.c#L121-L126)); maintenance opens NVS and loads diagnostics before runtime initialization ([main.c:110-118](../../platform/zephyr/runtime/src/main.c#L110-L118)). These are candidate smoke-test dependencies, not proof of approved local autonomy.

**PROPOSED_DESIGN:** split “control eligibility” from “observation availability.” A failed observation transfer shall invalidate/reconcile only the affected view, count loss, and preserve independent allocated local functions. A failed optional store shall produce explicit unavailable persistence, not fabricated readiness or mandatory termination. The exact dependency and fallback require A02/A06 approval.

## 3. Observed public data contracts

### 3.1 Representation rules

**OBSERVED_IMPLEMENTATION:** fixed-width integers use the exact `stdint.h` widths below. `bool` is C `bool`; `size_t` is implementation-selected; enum numeric values are established by the declarations, but enum object size/alignment is not fixed by these headers. Native structs are not approved wire ABIs. Only explicit encoders define the calibration, configuration-record, diagnostic-journal and framed byte layouts described below.

**OBSERVED_IMPLEMENTATION:** all timestamp-like fields and API tick arguments are `uint64_t`, but the APIs do not encode a universal unit, clock identity, synchronization epoch, uncertainty or wrap policy. **PROPOSED_DESIGN:** each selected port must declare those facts separately; a value named `tick`, `timestamp` or `deadline` is not evidence of a common timebase.

### 3.2 C07 typed sensing and calibration types

| Type | Exact public fields / constants | Evidence |
|---|---|---|
| `zarc_sample_quality` | `ZARC_SAMPLE_UNKNOWN=0`, `ZARC_SAMPLE_VALID=1`, `ZARC_SAMPLE_STALE=2`, `ZARC_SAMPLE_FAULT=3` | **OBSERVED_IMPLEMENTATION** — [sensor.h:9-11](../../include/zarc/sensor.h#L9-L11) |
| `zarc_sensor_config` | `uint32_t id, unit_id, calibration_id; int8_t scale10; int32_t minimum, maximum; uint64_t max_age` | **OBSERVED_IMPLEMENTATION** — [sensor.h:12-17](../../include/zarc/sensor.h#L12-L17) |
| `zarc_sensor_sample` | `uint32_t id, unit_id, calibration_id; int8_t scale10; int32_t value; uint64_t boot, sequence, sample_tick; zarc_sample_quality quality` | **OBSERVED_IMPLEMENTATION** — [sensor.h:18-24](../../include/zarc/sensor.h#L18-L24) |
| `zarc_sensor` | `zarc_sensor_config config; zarc_sensor_sample latest; uint64_t last_tick; bool initialized` | **OBSERVED_IMPLEMENTATION** — [sensor.h:25-30](../../include/zarc/sensor.h#L25-L30) |
| Calibration constants | `ZARC_CALIBRATION_VERSION=1u`, `ZARC_CALIBRATION_SCHEMA=1u`, `ZARC_CALIBRATION_WIRE_SIZE=53u` | **OBSERVED_IMPLEMENTATION** — [calibration.h:10-12](../../include/zarc/calibration.h#L10-L12) |
| `zarc_calibration_record` | `uint32_t version; uint32_t sensor_id, unit_id, calibration_id; int8_t scale10; int32_t raw_min, raw_max; int32_t minimum, maximum; int32_t gain_num; uint32_t gain_den; int32_t offset; uint64_t provenance_id` | **OBSERVED_IMPLEMENTATION** — [calibration.h:14-24](../../include/zarc/calibration.h#L14-L24) |

**OBSERVED_IMPLEMENTATION:** engineering values use `value * 10^scale10`; no unit-name registry or physical-unit enumeration is present. `provenance_id` is an allocated engineering record ID, not signer or approval proof ([sensor.h:6-8](../../include/zarc/sensor.h#L6-L8), [calibration.h:8-9](../../include/zarc/calibration.h#L8-L9)).

### 3.3 C08 observation and C06 supervision types

| Type | Exact public fields / constants | Evidence |
|---|---|---|
| `zarc_value` | `ZARC_UNKNOWN=0`, `ZARC_OFF=1`, `ZARC_ON=2`, `ZARC_FAULT=3` | **OBSERVED_IMPLEMENTATION** — [domain.h:5](../../include/zarc/domain.h#L5) |
| `zarc_quality` | `ZARC_QUALITY_UNKNOWN=0`, `ZARC_QUALITY_VALID=1`, `ZARC_QUALITY_STALE=2`, `ZARC_QUALITY_FAULT=3` | **OBSERVED_IMPLEMENTATION** — [controller.h:22](../../include/zarc/controller.h#L22) |
| `zarc_observation` | `uint32_t id; zarc_value value; zarc_quality quality; uint64_t boot, generation, sample_tick, source_sequence; bool ready` | **OBSERVED_IMPLEMENTATION** — [controller.h:23](../../include/zarc/controller.h#L23) |
| `zarc_observation_event` | `uint64_t sequence; zarc_observation observation` | **OBSERVED_IMPLEMENTATION** — [observations.h:5](../../include/zarc/observations.h#L5) |
| `zarc_observation_stream` | `uint64_t boot, sequence; zarc_observation current[4]; size_t count, retained, head; zarc_observation_event history[8]; bool valid` | **OBSERVED_IMPLEMENTATION** — [observations.h:4-12](../../include/zarc/observations.h#L4-L12) |
| `zarc_event_status` | `ZARC_EVENT_AVAILABLE=0`, `ZARC_EVENT_EMPTY=1`, `ZARC_EVENT_GAP=2`, `ZARC_EVENT_INVALID=3` | **OBSERVED_IMPLEMENTATION** — [observations.h:13](../../include/zarc/observations.h#L13) |
| `zarc_health_policy` | `uint32_t id; uint64_t alive_limit, deadline_limit; bool required` | **OBSERVED_IMPLEMENTATION** — [health.h:8](../../include/zarc/health.h#L8) |
| `zarc_health_entry` | `zarc_health_policy policy; uint64_t sequence, last_report, last_completion; bool seen, completed, logical` | **OBSERVED_IMPLEMENTATION** — [health.h:9-12](../../include/zarc/health.h#L9-L12) |
| `zarc_health` | `zarc_health_entry entries[16]; size_t count; uint64_t epoch, last_tick; bool configured` | **OBSERVED_IMPLEMENTATION** — [health.h:6-16](../../include/zarc/health.h#L6-L16) |
| `zarc_health_snapshot` | `uint32_t alive_failed, deadline_failed, logical_failed; bool required_healthy` | **OBSERVED_IMPLEMENTATION** — [health.h:17](../../include/zarc/health.h#L17) |
| Health flags | `ZARC_HEALTH_ALIVE=1u`, `ZARC_HEALTH_DEADLINE=2u`, `ZARC_HEALTH_LOGICAL=4u`; runtime view ORs these flags | **OBSERVED_IMPLEMENTATION** — [health.h:7](../../include/zarc/health.h#L7), [runtime.c:148-155](../../src/runtime.c#L148-L155) |

**OBSERVED_IMPLEMENTATION:** `zarc_observation` contains observed value only. It has no desired state, unit, scale, calibration identity, drop/coalescing counter, schema version, timebase, synchronization uncertainty, visibility classification, configuration/build identity or correlation ID. `zarc_observation_stream` has no loss counter; history overwrite is inferred from a cursor gap.

### 3.4 C09 diagnostics and C10 persistence types

| Type | Exact public fields / constants | Evidence |
|---|---|---|
| `zarc_diag_quality` | `ZARC_DIAG_UNKNOWN=0`, `ZARC_DIAG_GOOD=1`, `ZARC_DIAG_STALE=2`, `ZARC_DIAG_FAULT=3` | **OBSERVED_IMPLEMENTATION** — [diagnostics.h:8](../../include/zarc/diagnostics.h#L8) |
| `zarc_diag_severity` | `ZARC_DIAG_INFO=0`, `ZARC_DIAG_WARNING=1`, `ZARC_DIAG_ERROR=2`, `ZARC_DIAG_CRITICAL=3` | **OBSERVED_IMPLEMENTATION** — [diagnostics.h:9](../../include/zarc/diagnostics.h#L9) |
| `zarc_fault` | `uint32_t version, code, service, occurrences; uint64_t epoch, generation, timestamp, correlation, config_digest, build_digest; zarc_diag_quality quality; zarc_diag_severity severity` | **OBSERVED_IMPLEMENTATION** — [diagnostics.h:10-14](../../include/zarc/diagnostics.h#L10-L14) |
| `zarc_diagnostics` | `zarc_fault records[16]; size_t count; uint32_t rejected; bool critical_overflow`; `ZARC_FAULT_LIMIT=16u`, `ZARC_DIAG_VERSION=1u` | **OBSERVED_IMPLEMENTATION** — [diagnostics.h:6-15](../../include/zarc/diagnostics.h#L6-L15) |
| `zarc_diag_result` | `ZARC_DIAG_STORED=0`, `ZARC_DIAG_COALESCED=1`, `ZARC_DIAG_FULL=2`, `ZARC_DIAG_INVALID=3` | **OBSERVED_IMPLEMENTATION** — [diagnostics.h:16](../../include/zarc/diagnostics.h#L16) |
| Config constants | `ZARC_CONFIG_MAX=128u`, `ZARC_CONFIG_HEADER=20u`, `ZARC_CONFIG_SLOT=149u` | **OBSERVED_IMPLEMENTATION** — [config_store.h:6-9](../../include/zarc/config_store.h#L6-L9) |
| `zarc_config_store` | `uint8_t slots[2][149]` | **OBSERVED_IMPLEMENTATION** — [config_store.h:9](../../include/zarc/config_store.h#L9) |
| `zarc_config` | `uint32_t schema; uint64_t revision; size_t length; uint8_t bytes[128]` | **OBSERVED_IMPLEMENTATION** — [config_store.h:10](../../include/zarc/config_store.h#L10) |
| `zarc_config_status` | `ZARC_CONFIG_OK=0`, `ZARC_CONFIG_UNAVAILABLE=1`, `ZARC_CONFIG_INVALID=2`, `ZARC_CONFIG_CONFLICT=3` | **OBSERVED_IMPLEMENTATION** — [config_store.h:11](../../include/zarc/config_store.h#L11) |
| `zarc_config_migration_fn` | `bool (*)(void *, const zarc_config *, uint8_t *, size_t, size_t *)` | **OBSERVED_IMPLEMENTATION** — [config_store.h:20](../../include/zarc/config_store.h#L20) |
| `zarc_config_migration` | `uint32_t source_schema, target_schema; uint64_t source_revision, target_revision; size_t slot, length; uint8_t bytes[128]; bool prepared` | **OBSERVED_IMPLEMENTATION** — [config_store.h:21-27](../../include/zarc/config_store.h#L21-L27) |
| Journal constants | `ZARC_DIAG_STORE_HEADER=28u`, `ZARC_DIAG_STORE_RECORD=72u`, `ZARC_DIAG_STORE_SIZE=1180u` | **OBSERVED_IMPLEMENTATION** — [diag_store.h:4-6](../../include/zarc/diag_store.h#L4-L6) |

**OBSERVED_IMPLEMENTATION:** both CRCs detect accidental corruption only. They are not authentication, authorization, freshness, trusted monotonic counters or anti-rollback mechanisms ([config_store.h:12-14](../../include/zarc/config_store.h#L12-L14), [diag_store.h:7-8](../../include/zarc/diag_store.h#L7-L8)). A caller can supply `authorized`, `verified`, digest and provenance values; the reviewed code does not establish their trust.

### 3.5 C11, schedule, traffic and runtime types

| Type | Exact public fields / constants | Evidence |
|---|---|---|
| `zarc_power_phase` | `ZARC_POWER_IDLE=0`, `ZARC_POWER_WAITING=1`, `ZARC_POWER_READY=2`, `ZARC_POWER_FALLBACK=3`, `ZARC_POWER_CANCELLED=4` | **OBSERVED_IMPLEMENTATION** — [power.h:5](../../include/zarc/power.h#L5) |
| `zarc_power` | `uint32_t required_mask, ready_mask; uint64_t epoch, request_id, deadline, last_tick; zarc_power_phase phase; bool configured` | **OBSERVED_IMPLEMENTATION** — [power.h:6-7](../../include/zarc/power.h#L6-L7) |
| `zarc_periodic` | `uint64_t period, deadline, next_release, last_tick, current_release, current_deadline; uint64_t skipped, missed, completed; bool configured, pending, exhausted` | **OBSERVED_IMPLEMENTATION** — [schedule.h:5-9](../../include/zarc/schedule.h#L5-L9) |
| `zarc_release` | `uint64_t release, deadline, skipped; bool due` | **OBSERVED_IMPLEMENTATION** — [schedule.h:10](../../include/zarc/schedule.h#L10) |
| `zarc_frame` | `uint8_t operation; uint16_t length; uint64_t boot, session, request_id; uint8_t payload[256]` | **OBSERVED_IMPLEMENTATION** — [connect.h:36](../../include/zarc/connect.h#L36) |
| `zarc_traffic` | `zarc_frame core[4], bulk[2]; size_t core_head, core_count, bulk_head, bulk_count, core_peak, bulk_peak; uint32_t core_rejected, bulk_rejected` | **OBSERVED_IMPLEMENTATION** — [traffic.h:4-10](../../include/zarc/traffic.h#L4-L10) |
| `zarc_runtime_config` | Legacy `zarc_endpoint_config endpoint`; `uint64_t period, deadline, health_limit, max_validity, config_digest, build_digest, update_status_max_age`; `size_t count`; `zarc_endpoint_config endpoints[4]`; `bool remote_enabled`; `uint32_t remote_service`; borrowed `const zarc_service_descriptor *extensions` and `size_t extension_count` | **OBSERVED_IMPLEMENTATION** — [runtime.h:10-19](../../include/zarc/runtime.h#L10-L19) |
| `zarc_runtime_sample` | `uint32_t id; uint64_t sequence, tick; zarc_value value` | **OBSERVED_IMPLEMENTATION** — [runtime.h:20](../../include/zarc/runtime.h#L20) |
| `zarc_runtime_metrics` | `uint64_t completed, missed, skipped, max_release_to_completion; uint32_t retained_highwater, effect_highwater, diagnostic_highwater` | **OBSERVED_IMPLEMENTATION** — [runtime.h:21-24](../../include/zarc/runtime.h#L21-L24) |
| `zarc_runtime_health_view` | `uint32_t id, failures; bool ready, pending, effect_owned; uint64_t sample_tick, source_sequence` | **OBSERVED_IMPLEMENTATION** — [runtime.h:25-29](../../include/zarc/runtime.h#L25-L29) |
| `zarc_runtime` | Embedded config, composition, controller, health, diagnostics, observation stream, periodic cycle, metrics, update status/revision/tick/valid, health snapshot/sequence, `sample_not_before`, running/healthy/suspended and per-endpoint health arrays | **OBSERVED_IMPLEMENTATION** — [runtime.h:30-46](../../include/zarc/runtime.h#L30-L46) |

**OBSERVED_IMPLEMENTATION:** additional enum values relevant to integration are established by their declaration order as follows. **PROPOSED_DESIGN:** these numeric values are source facts for this ABI only; any external schema must version and serialize them explicitly.

| Enum | Exact numeric mapping | Evidence |
|---|---|---|
| `zarc_status` | `ZARC_ACCEPTED=0`, `ZARC_COMPLETED=1`, `ZARC_DENIED=2`, `ZARC_BUSY=3`, `ZARC_CONFLICT=4`, `ZARC_UNKNOWN_OUTCOME=5`, `ZARC_INVALID=6` | **OBSERVED_IMPLEMENTATION** — [domain.h:6](../../include/zarc/domain.h#L6) |
| `zarc_conn_status` | `ZARC_CONN_ACCEPTED=0`, `ZARC_CONN_COMPLETED=1`, `ZARC_CONN_DENIED=2`, `ZARC_CONN_BUSY=3`, `ZARC_CONN_CONFLICT=4`, `ZARC_CONN_INVALID=5`, `ZARC_CONN_EXPIRED=6`, `ZARC_CONN_INCOMPATIBLE=7`, `ZARC_CONN_UNAVAILABLE=8`, `ZARC_CONN_UNKNOWN_OUTCOME=9` | **OBSERVED_IMPLEMENTATION** — [connect.h:11-13](../../include/zarc/connect.h#L11-L13) |
| `zarc_operation` | `ZARC_OP_HELLO=1`, `ZARC_OP_CAPABILITIES=2`, `ZARC_OP_SNAPSHOT=3`, `ZARC_OP_DOMAIN=4`, `ZARC_OP_MODE=5`, `ZARC_OP_REQUEST_STATUS=6`, `ZARC_OP_SUBSCRIBE=7`, `ZARC_OP_HEALTH=8`, `ZARC_OP_UPDATE_STATUS=9`, `ZARC_OP_RESULT=10`, `ZARC_OP_EVENT=11` | **OBSERVED_IMPLEMENTATION** — [connect.h:14-16](../../include/zarc/connect.h#L14-L16) |
| `zarc_cancel_status` | `ZARC_CANCEL_DENIED=0`, `ZARC_CANCEL_UNKNOWN=1`, `ZARC_CANCEL_TERMINAL=2`, `ZARC_CANCEL_IN_FLIGHT=3`, `ZARC_CANCEL_REMOVED=4` | **OBSERVED_IMPLEMENTATION** — [controller.h:44](../../include/zarc/controller.h#L44) |
| `zarc_service_state` | `ZARC_SERVICE_REGISTERED=0`, `ZARC_SERVICE_READY=1`, `ZARC_SERVICE_QUIESCED=2`, `ZARC_SERVICE_SUSPENDED=3`, `ZARC_SERVICE_STOPPED=4`, `ZARC_SERVICE_FAILED=5`, `ZARC_SERVICE_BLOCKED=6` | **OBSERVED_IMPLEMENTATION** — [composition.h:8-10](../../include/zarc/composition.h#L8-L10) |
| `zarc_composition_status` | `ZARC_COMPOSITION_OK=0`, `ZARC_COMPOSITION_DEGRADED=1`, `ZARC_COMPOSITION_INVALID=2`, `ZARC_COMPOSITION_DUPLICATE=3`, `ZARC_COMPOSITION_MISSING_DEPENDENCY=4`, `ZARC_COMPOSITION_CYCLE=5`, `ZARC_COMPOSITION_ACTIVE=6`, `ZARC_COMPOSITION_UNAVAILABLE=7` | **OBSERVED_IMPLEMENTATION** — [composition.h:11-14](../../include/zarc/composition.h#L11-L14) |
| `zarc_stream_status` | `ZARC_STREAM_MORE=0`, `ZARC_STREAM_FRAME=1`, `ZARC_STREAM_INVALID=2` | **OBSERVED_IMPLEMENTATION** — [connect.h:40](../../include/zarc/connect.h#L40) |

## 4. Observed APIs, validity and return semantics

### 4.1 C07 sensor and calibration APIs

| API | Observed validity and return semantics | Evidence |
|---|---|---|
| `bool zarc_sensor_init(zarc_sensor *, const zarc_sensor_config *, uint64_t boot, uint64_t now)` | Requires nonnull objects, nonzero IDs/boot/max_age, scale in `[-9,9]`, ordered min/max. On false leaves destination unchanged; on success replaces state with UNKNOWN sample and `last_tick=now` | **OBSERVED_IMPLEMENTATION** — [sensor.c:3-20](../../src/sensor.c#L3-L20) |
| `bool zarc_sensor_publish(zarc_sensor *, uint64_t boot, uint64_t sequence, uint64_t sample_tick, uint64_t now, int32_t value, zarc_sample_quality quality)` | Requires initialized matching nonzero epoch, nondecreasing `now`, `sample_tick<=now`, nondecreasing sample tick, strictly increasing sequence, and VALID or FAULT quality. VALID also requires inclusive range and age strictly below `max_age`. Rejection leaves state unchanged. FAULT stores value zero | **OBSERVED_IMPLEMENTATION** — [sensor.c:22-39](../../src/sensor.c#L22-L39) |
| `bool zarc_sensor_snapshot(zarc_sensor *, uint64_t now, zarc_sensor_sample *)` | Requires initialized state, output and nondecreasing time. Success advances `last_tick`, copies latest, marks VALID stale at age `>=max_age`, and zeros non-VALID output value. It does not rewrite stored latest quality/value | **OBSERVED_IMPLEMENTATION** — [sensor.c:41-50](../../src/sensor.c#L41-L50) |
| `bool zarc_sensor_quantize_ratio(int64_t numerator, int64_t denominator, int32_t *out)` | Integer-only nearest rounding, ties away from zero. False for null output, zero denominator, `INT64_MIN/-1`, or rounded value outside int32; output unchanged on false | **OBSERVED_IMPLEMENTATION** — [sensor.c:53-82](../../src/sensor.c#L53-L82) |
| `bool zarc_calibration_validate(const zarc_calibration_record *)` | Requires version 1, nonzero IDs/provenance, scale `[-9,9]`, ordered raw/engineering ranges, nonzero gain numerator/denominator, and both converted endpoints inside engineering range | **OBSERVED_IMPLEMENTATION** — [calibration.c:38-47](../../src/calibration.c#L38-L47) |
| `bool zarc_calibration_encode(const zarc_calibration_record *, uint8_t *, size_t)` | Requires output, capacity at least 53 and valid record; writes explicit little-endian 53-byte form through a temporary; false does not write output | **OBSERVED_IMPLEMENTATION** — [calibration.c:50-67](../../src/calibration.c#L50-L67) |
| `bool zarc_calibration_decode(const uint8_t *, size_t, zarc_calibration_record *)` | Requires exact length 53 and valid decoded fields; false leaves output unchanged | **OBSERVED_IMPLEMENTATION** — [calibration.c:70-85](../../src/calibration.c#L70-L85) |
| `bool zarc_calibration_apply(const zarc_calibration_record *, uint32_t sensor_id, int32_t raw_value, int32_t *engineering_value)` | Computes `round(raw*gain_num/gain_den)+offset`; requires valid record, matching sensor, raw in range, representable conversion and output in engineering range. False leaves output unchanged | **OBSERVED_IMPLEMENTATION** — [calibration.c:28-35](../../src/calibration.c#L28-L35), [calibration.c:88-96](../../src/calibration.c#L88-L96) |
| `zarc_config_status zarc_calibration_load(const zarc_config_store *, uint32_t sensor_id, zarc_calibration_record *, uint64_t *revision)` | Loads schema 1 latest committed record, decodes 53 bytes and matches sensor; wrong sensor is UNAVAILABLE, malformed record INVALID; revision output is optional | **OBSERVED_IMPLEMENTATION** — [calibration.c:99-110](../../src/calibration.c#L99-L110) |
| `zarc_config_status zarc_calibration_stage(zarc_config_store *, const zarc_calibration_record *, uint64_t revision, bool authorized, size_t *slot)` | Requires nonzero revision, slot output and authorization; unauthorized is UNAVAILABLE. Encodes then delegates to config staging; staging does not activate | **OBSERVED_IMPLEMENTATION** — [calibration.c:113-121](../../src/calibration.c#L113-L121) |
| `zarc_config_status zarc_calibration_commit(zarc_config_store *, size_t slot, uint64_t revision, bool authorized)` | Requires slot `<2`, nonzero revision and authorization; commits schema 1/revision through config store. No lifecycle-boundary or trusted-signature check is performed | **OBSERVED_IMPLEMENTATION** — [calibration.c:124-128](../../src/calibration.c#L124-L128) |

**OBSERVED_IMPLEMENTATION:** the calibration wrapper uses the globally selected schema-1 configuration record. The reviewed model therefore has one active calibration record with one sensor identity, not a map of simultaneously active calibrations; requesting another sensor returns UNAVAILABLE ([calibration.c:99-110](../../src/calibration.c#L99-L110), [config_store.c:19-35](../../src/config_store.c#L19-L35)). **PROPOSED_DESIGN:** multiple calibration identities require an approved schema, selection/activation policy and storage budget rather than silently overloading the single record.

**OBSERVED_IMPLEMENTATION:** the 53-byte calibration layout is little-endian: version at 0, sensor at 4, unit at 8, calibration at 12, signed scale byte at 16, raw min/max at 17/21, engineering min/max at 25/29, gain numerator/denominator at 33/37, offset at 41 and provenance at 45 ([calibration.c:53-65](../../src/calibration.c#L53-L65)). Signed 32-bit fields use two's-complement bit encoding. **PROPOSED_DESIGN:** version the external mapping independently of native struct padding and define negative-gain/range policy before accepting new calibration classes.

### 4.2 C08 observation APIs

| API | Observed validity and return semantics | Evidence |
|---|---|---|
| `bool zarc_controller_snapshot(const zarc_controller *, uint32_t id, zarc_observation *)` | Copies ID, observed value, quality, boot, generation, sample tick, source sequence and ready. Quality is UNKNOWN without observed non-UNKNOWN feedback, FAULT for observed fault, STALE when `last_tick-source_tick>=feedback_max_age`, otherwise VALID; the controller tick supplies `last_tick` | **OBSERVED_IMPLEMENTATION** — [controller.c:85-97](../../src/controller.c#L85-L97) |
| `bool zarc_controller_feedback(zarc_controller *, uint32_t id, uint64_t boot, uint64_t seq, uint64_t sample, uint64_t now, zarc_value)` | Requires matching boot, nonzero sequence, sample not in future, ordered source sequence/tick, feedback age strictly below the endpoint limit and accepted OFF/ON/FAULT. A delayed pre-admission non-fault observation can update value/generation but cannot confirm pending work; FAULT can fail it | **OBSERVED_IMPLEMENTATION** — [controller.c:71-83](../../src/controller.c#L71-L83) |
| `zarc_conn_status zarc_controller_local(zarc_controller *, uint32_t id, zarc_value desired, bool allowed, uint64_t now, uint64_t validity, bool reserved, zarc_controller_effect *effect)` | Trusted local path requires no connected remote session, but requires endpoint ready, authority, reserved slot, no pending/outstanding work and representable validity/ID. Returns zeroed effect first; refusal creates no new effect | **OBSERVED_IMPLEMENTATION** — [controller.c:100-112](../../src/controller.c#L100-L112), [controller.h:42-43](../../include/zarc/controller.h#L42-L43) |
| `bool zarc_observation_stream_init(zarc_observation_stream *, const zarc_controller *)` | Requires nonnull stream/controller, nonzero controller boot, count in 1..4; builds temporary current snapshots and only then assigns sequence zero/valid stream | **OBSERVED_IMPLEMENTATION** — [observations.c:6-11](../../src/observations.c#L6-L11) |
| `bool zarc_observation_stream_sync(zarc_observation_stream *, const zarc_controller *)` | Requires valid stream, matching boot/count and current IDs. Rejects snapshot failure or generation regression by setting `valid=false`. Appends at most one event per changed observation object, in current-array order; up to four events per call | **OBSERVED_IMPLEMENTATION** — [observations.c:13-26](../../src/observations.c#L13-L26) |
| `bool zarc_observation_barrier(const zarc_observation_stream *, uint32_t id, zarc_observation *, uint64_t *sequence)` | Requires valid stream and both outputs; returns copied current object plus global stream sequence; unknown ID false | **OBSERVED_IMPLEMENTATION** — [observations.c:28-33](../../src/observations.c#L28-L33) |
| `zarc_event_status zarc_observation_next(const zarc_observation_stream *, uint64_t boot, uint64_t cursor, zarc_observation_event *)` | INVALID for null/invalid stream; GAP for wrong boot or cursor beyond current sequence; EMPTY at current sequence; GAP if requested cursor predates retained window; otherwise AVAILABLE and copied event | **OBSERVED_IMPLEMENTATION** — [observations.c:35-42](../../src/observations.c#L35-L42) |

**OBSERVED_IMPLEMENTATION:** equality includes ID, value, quality, boot, generation, sample tick, source sequence and ready; desired state is not present. Sync is not transactional across endpoints: earlier changes can be appended before a later snapshot failure invalidates the stream. There is no source-level synchronization primitive; correctness relies on the same sole owner and quiescent readers.

### 4.3 C09 diagnostics APIs

| API | Observed validity and return semantics | Evidence |
|---|---|---|
| `zarc_diag_result zarc_diag_record(zarc_diagnostics *, const zarc_fault *)` | INVALID for null, count above 16, version not 1, zero code/service/epoch, or enum above maximum. Matching identity coalesces; regressed timestamp or generation is INVALID. New record STORED; new record at capacity FULL with rejected increment and critical latch | **OBSERVED_IMPLEMENTATION** — [diagnostics.c:7-21](../../src/diagnostics.c#L7-L21) |
| `bool zarc_diag_read(const zarc_diagnostics *, size_t index, zarc_fault *)` | Requires valid count and in-range index; copies record. No aging, clearing or authorization operation exists | **OBSERVED_IMPLEMENTATION** — [diagnostics.c:23-25](../../src/diagnostics.c#L23-L25) |
| `bool zarc_diag_store_encode(const zarc_diagnostics *, uint64_t revision, uint8_t *, size_t)` | Requires nonnull state/output, nonzero revision, exact capacity 1180, count at most 16 and every populated record valid; writes zeroed full snapshot and CRC | **OBSERVED_IMPLEMENTATION** — [diag_store.c:32-38](../../src/diag_store.c#L32-L38) |
| `bool zarc_diag_store_decode(const uint8_t *, size_t, zarc_diagnostics *, uint64_t *)` | Requires exact size, `ZDJ`/version 1, valid reserved bytes/CRC/count/revision/records, distinct coalescing identities and zero unused bytes; builds temporary state, leaving outputs unchanged on false | **OBSERVED_IMPLEMENTATION** — [diag_store.c:40-56](../../src/diag_store.c#L40-L56) |

**OBSERVED_IMPLEMENTATION:** coalescing identity is code, service, epoch, severity, quality, correlation, configuration digest and build digest. Version is fixed by validation; timestamp, generation and occurrences are not identity fields. Occurrences saturate at `UINT32_MAX`; `rejected` saturates at `UINT32_MAX`. Timestamp and generation are independently nondecreasing, so crossed ordering is not rejected.

### 4.4 C10 config store and migration APIs

| API | Observed validity and return semantics | Evidence |
|---|---|---|
| `zarc_config_status zarc_config_load(const zarc_config_store *, uint32_t schema, zarc_config *)` | Selects highest valid committed revision across both slots regardless of schema. Equal valid committed revisions are CONFLICT. Requested schema mismatch is UNAVAILABLE, never silent older-schema fallback | **OBSERVED_IMPLEMENTATION** — [config_store.c:19-35](../../src/config_store.c#L19-L35) |
| `zarc_config_status zarc_config_stage(zarc_config_store *, uint32_t schema, uint64_t revision, const uint8_t *, size_t, size_t *slot)` | Requires nonzero schema/revision, length at most 128 and valid buffer. Writes inactive slot with commit marker cleared, then body/header/CRC; returns slot. Never changes selected committed record in the model | **OBSERVED_IMPLEMENTATION** — [config_store.c:37-46](../../src/config_store.c#L37-L46) |
| `zarc_config_status zarc_config_commit(zarc_config_store *, size_t slot, uint32_t schema, uint64_t revision)` | Validates staged body/schema/revision and current highest revision. Same active record is idempotent OK; stale/conflicting revision is CONFLICT; otherwise writes marker `0xa5` last | **OBSERVED_IMPLEMENTATION** — [config_store.c:48-58](../../src/config_store.c#L48-L58) |
| `zarc_config_status zarc_config_prepare_migration(zarc_config_store *, uint32_t source, uint32_t target, uint64_t revision, bool authorized, zarc_config_migration_fn, void *, zarc_config_migration *)` | Requires distinct nonzero schemas, newer nonzero revision, mapper and ticket. Zeroes ticket before authorization check. Loads exact source, calls trusted mapper, stages target and returns prepared ticket; callback cost/side effects are not bounded by this API | **OBSERVED_IMPLEMENTATION** — [config_store.c:61-74](../../src/config_store.c#L61-L74) |
| `zarc_config_status zarc_config_commit_migration(zarc_config_store *, const zarc_config_migration *)` | Revalidates prepared ticket, staged bytes, latest source schema/revision and slot. Already committed target is idempotent OK; changed source/ticket is CONFLICT. No implicit migration/default | **OBSERVED_IMPLEMENTATION** — [config_store.c:76-87](../../src/config_store.c#L76-L87) |

**OBSERVED_IMPLEMENTATION:** a config slot is 20-byte header plus at most 128 payload bytes plus one commit marker. Header fields are schema `uint32` at 0, revision `uint64` at 4, length `uint32` at 12 and CRC32 at 16. CRC covers the first 16 header bytes and exactly `length` payload bytes, not padding or marker ([config_store.c:5-17](../../src/config_store.c#L5-L17), [config_store.c:43-46](../../src/config_store.c#L43-L46)).

### 4.5 C11 readiness, periodic schedule and traffic APIs

| API | Observed validity and return semantics | Evidence |
|---|---|---|
| `bool zarc_power_init(zarc_power *, uint32_t required_mask, uint64_t epoch, uint64_t now)` | Requires nonzero mask/epoch; replaces state configured, IDLE by zero initialization, `last_tick=now` | **OBSERVED_IMPLEMENTATION** — [power.c:2-4](../../src/power.c#L2-L4) |
| `bool zarc_power_request(zarc_power *, uint64_t id, uint64_t now, uint64_t deadline, bool authorized)` | Requires configured/authorized/nonzero strictly increasing ID, deadline greater than now and valid tick; refuses while WAITING/READY. Starts WAITING with empty ready mask | **OBSERVED_IMPLEMENTATION** — [power.c:14-17](../../src/power.c#L14-L17) |
| `bool zarc_power_report(zarc_power *, uint64_t epoch, uint64_t id, unsigned guest, bool ready, uint64_t now)` | Requires matching epoch/request, guest below 32 and required bit; ticks first, so reports at/after deadline fail after FALLBACK. Sets/clears bit; READY only when ready mask equals required mask | **OBSERVED_IMPLEMENTATION** — [power.c:19-26](../../src/power.c#L19-L26) |
| `bool zarc_power_tick(zarc_power *, uint64_t now)` | Rejects backward time. At `now>=deadline`, WAITING or READY becomes FALLBACK and ready mask clears | **OBSERVED_IMPLEMENTATION** — [power.c:6-12](../../src/power.c#L6-L12) |
| `bool zarc_power_cancel(zarc_power *, uint64_t id, uint64_t now, bool authorized)` | Requires matching authorized request; ticks first; only WAITING/READY can become CANCELLED with ready mask cleared | **OBSERVED_IMPLEMENTATION** — [power.c:28-31](../../src/power.c#L28-L31) |
| `bool zarc_periodic_init(zarc_periodic *, uint64_t first, uint64_t period, uint64_t deadline)` | Requires nonzero period/deadline, deadline at most period, and `first+deadline` representable; configures absolute phase | **OBSERVED_IMPLEMENTATION** — [schedule.c:3-6](../../src/schedule.c#L3-L6) |
| `bool zarc_periodic_poll(zarc_periodic *, uint64_t now, zarc_release *)` | Rejects backward time. Expires pending deadline, coalesces skipped releases without burst replay, emits at most one due release, and saturates cumulative counters. Exhaustion is sticky | **OBSERVED_IMPLEMENTATION** — [schedule.c:8-22](../../src/schedule.c#L8-L22) |
| `bool zarc_periodic_complete(zarc_periodic *, uint64_t release, uint64_t now, bool *on_time)` | Requires pending matching release and nondecreasing time; stale completion false. `now<deadline` is on time; otherwise late and missed increments | **OBSERVED_IMPLEMENTATION** — [schedule.c:24-28](../../src/schedule.c#L24-L28) |
| `bool zarc_traffic_push(zarc_traffic *, const zarc_frame *, bool core)` | Rejects null or length above 256; full selected class increments saturating rejection counter and returns false; copies whole frame and updates peak | **OBSERVED_IMPLEMENTATION** — [traffic.c:2-12](../../src/traffic.c#L2-L12) |
| `bool zarc_traffic_pop(zarc_traffic *, zarc_frame *, bool *core)` | False if empty/invalid. Always selects core while any core frame exists, then bulk; no fairness/deadline policy | **OBSERVED_IMPLEMENTATION** — [traffic.c:14-21](../../src/traffic.c#L14-L21) |


### 4.6 C06 health, runtime and native adapter APIs

| API | Observed validity and return semantics | Evidence |
|---|---|---|
| `bool zarc_health_init(zarc_health *, const zarc_health_policy *, size_t, uint64_t epoch, uint64_t now)` | Requires 1..16 policies, unique nonzero IDs, nonzero limits, nonzero epoch and at least one required entry; temporary construction prevents partial init on validation failure | **OBSERVED_IMPLEMENTATION** — [health.c:2-12](../../src/health.c#L2-L12) |
| `bool zarc_health_report(zarc_health *, uint32_t id, uint64_t epoch, uint64_t sequence, uint64_t now, bool completed, bool logical)` | Requires configured matching epoch, nondecreasing global time, nonzero sequence and known ID; per-ID sequence strictly increases. Sets seen/report/logical; completion latches last successful completion | **OBSERVED_IMPLEMENTATION** — [health.c:14-22](../../src/health.c#L14-L22) |
| `bool zarc_health_check(zarc_health *, uint64_t now, zarc_health_snapshot *)` | Requires configured state/output/nondecreasing time; age `>=limit` fails; unseen alive/logical and incomplete deadline fail. Optional-entry failures set masks but do not clear `required_healthy` | **OBSERVED_IMPLEMENTATION** — [health.c:25-38](../../src/health.c#L25-L38) |
| `bool zarc_runtime_init(zarc_runtime *, const zarc_runtime_config *, uint64_t boot, uint64_t now)` | Requires zero/non-running destination semantics, period/deadline/health constraints, 0..4 endpoints with feedback age greater than period, and extension bounds; initializes controller/health/cycle/observations, configures core and health services, then sets running only if both admit | **OBSERVED_IMPLEMENTATION** — [runtime.c:38-66](../../src/runtime.c#L38-L66) |
| `bool zarc_runtime_refresh(zarc_runtime *, uint64_t now)` | Running, not suspended, controller tick and full `update_health` including observation sync must all succeed | **OBSERVED_IMPLEMENTATION** — [runtime.c:91-92](../../src/runtime.c#L91-L92) |
| `bool zarc_runtime_step_batch(zarc_runtime *, uint64_t now, const zarc_runtime_sample *, size_t)` | Validates batch IDs/duplicates before mutation; ticks, polls one release, applies valid samples, completes cycle, reports per-endpoint progress, updates metrics and health/observation. Later failures can leave earlier mutations applied | **OBSERVED_IMPLEMENTATION** — [runtime.c:94-125](../../src/runtime.c#L94-L125) |
| `bool zarc_runtime_step(zarc_runtime *, uint64_t now, bool present, uint64_t sequence, uint64_t tick, zarc_value value)` | Single-endpoint convenience path; false unless count is one, then delegates with zero or one sample | **OBSERVED_IMPLEMENTATION** — [runtime.c:127-130](../../src/runtime.c#L127-L130) |
| `bool zarc_runtime_health_read(const zarc_runtime *, uint32_t id, zarc_runtime_health_view *)` | Requires running runtime and known ID; copies alive/deadline/logical failure flags, readiness, pending/effect ownership and source identity. Before first health report all three flags are set | **OBSERVED_IMPLEMENTATION** — [runtime.c:143-158](../../src/runtime.c#L143-L158) |
| `bool zarc_runtime_metrics_read(const zarc_runtime *, zarc_runtime_metrics *)` | Requires valid boot and output; copies observed completed/missed/skipped/maximum response and retained/effect/diagnostic high-water counts | **OBSERVED_IMPLEMENTATION** — [runtime.c:160-163](../../src/runtime.c#L160-L163) |
| `bool zarc_runtime_release(zarc_runtime *, const zarc_controller_effect *, uint64_t now)` | Requires running/not suspended, synchronized effect release and successful health/observation refresh | **OBSERVED_IMPLEMENTATION** — [runtime.c:197-198](../../src/runtime.c#L197-L198) |
| `bool zarc_runtime_suspend(zarc_runtime *, uint64_t now, uint64_t deadline)` | Requires future deadline, running/not suspended, ordered controller tick and no pending/outstanding work; quiesces and suspends composition, invalidates update, disconnects/clears readiness, clears observed feedback and refreshes health | **OBSERVED_IMPLEMENTATION** — [runtime.c:200-206](../../src/runtime.c#L200-L206) |
| `bool zarc_runtime_resume(zarc_runtime *, uint64_t now)` | Requires suspended state and ordered/representable time; ticks, reinitializes health and periodic phase, resumes composition, resets sample threshold and refreshes health. New ordered observations are required before admission becomes ready | **OBSERVED_IMPLEMENTATION** — [runtime.c:208-213](../../src/runtime.c#L208-L213), [runtime.h:70-73](../../include/zarc/runtime.h#L70-L73) |
| `bool zarc_runtime_stop(zarc_runtime *, uint64_t now, uint64_t deadline)` | Requires future deadline, running state, ordered tick and no pending/outstanding work; quiesces if not suspended, stops composition and clears running/suspended flags | **OBSERVED_IMPLEMENTATION** — [runtime.c:215-219](../../src/runtime.c#L215-L219) |
| `zarc_conn_status zarc_runtime_local_at(zarc_runtime *, uint32_t id, zarc_value value, bool authorized, uint64_t now, uint64_t validity, bool reserved, zarc_controller_effect *effect)` | Refreshes health/observation before controller admission; unavailable/invalid refresh prevents new effect. Effect output is zeroed first | **OBSERVED_IMPLEMENTATION** — [runtime.c:132-137](../../src/runtime.c#L132-L137) |
| `zarc_conn_status zarc_runtime_remote(zarc_runtime *, const zarc_intent *intent, bool authorized, bool age_known, uint64_t age, uint64_t now, bool reserved, zarc_controller_effect *effect)` | Requires remote service admission, then refreshes health/observation before controller admission; unavailable/invalid refresh prevents new effect. Effect output is zeroed first | **OBSERVED_IMPLEMENTATION** — [runtime.c:189-195](../../src/runtime.c#L189-L195) |
| `bool zarc_native_sensor_convert(const struct sensor_value *, int8_t, int32_t *)` | Converts Zephyr whole/micro representation to decimal scale in `[-9,9]`; truncates toward zero; rejects invalid fractional range, intermediate overflow or int32 overflow; no clamping | **OBSERVED_IMPLEMENTATION** — [sensor_sample.c:4-21](../../platform/zephyr/adapters/sensor_sample.c#L4-L21) |
| `int zarc_native_sensor_poll(zarc_sensor *, const struct device *, enum sensor_channel, uint64_t boot, uint64_t sequence, uint64_t tick)` | Thread-context sole-device-owner call. Driver/conversion/range failure publishes FAULT with zero value and returns driver/range error; prevalidation failure returns `-EINVAL` without publish. Returns zero after successful VALID publish | **OBSERVED_IMPLEMENTATION** — [sensor_sample.c:23-41](../../platform/zephyr/adapters/sensor_sample.c#L23-L41) |
| `int zarc_native_observation_publish(const zarc_observation_event *)` / `int zarc_native_observation_read(zarc_observation_event *)` | Nonzero sequence/boot/ID required. Four-entry Zephyr message queue; any overflow latches until reset and subsequent publish/read returns `-EOVERFLOW`. Reset purges queue and clears latch without an internal concurrency guard | **OBSERVED_IMPLEMENTATION** — [observation_bus.c:6-29](../../platform/zephyr/adapters/observation_bus.c#L6-L29) |
| `int zarc_native_config_read(struct nvs_fs *, uint16_t key, zarc_config_store *out)` / `int zarc_native_config_write(struct nvs_fs *, uint16_t key, const zarc_config_store *store)` | NVS byte record must be exactly 298 bytes. Write accepts zero or exact returned length, reads back and compares; output changes only on successful read | **OBSERVED_IMPLEMENTATION** — [storage.c:4-19](../../platform/zephyr/adapters/storage.c#L4-L19) |
| `int zarc_native_diag_load(struct zarc_native_diag_store *, zarc_diagnostics *)` / `int zarc_native_diag_persist(struct zarc_native_diag_store *, const zarc_diagnostics *)` | Load requires exact 1180-byte valid journal and enables writer only on success. Persist increments revision, writes/reads/compares full snapshot; I/O/compare failure latches writer unwritable without advancing local revision | **OBSERVED_IMPLEMENTATION** — [storage.c:36-54](../../platform/zephyr/adapters/storage.c#L36-L54) |
| `int zarc_native_pm_open(struct zarc_native_pm *, const struct device *)`; `int zarc_native_pm_acquire(struct zarc_native_pm *)`; `int zarc_native_pm_release(struct zarc_native_pm *)` | Exclusive serialized owner; enables runtime PM, requires usage zero, acquires/releases one reference and verifies usage. Faults latch; some fault paths do not automatically undo a successful native get/put | **OBSERVED_IMPLEMENTATION** — [device_pm.c:4-29](../../platform/zephyr/adapters/device_pm.c#L4-L29) |
| `int zarc_native_watchdog_arm(struct zarc_native_watchdog *, const struct device *, uint32_t max_ms)` / `int zarc_native_watchdog_supervise(struct zarc_native_watchdog *, zarc_health *, uint64_t now)` | Arm installs reset-SOC timeout. Supervise returns `-EAGAIN` without feed on failed/stale required health; otherwise calls native feed. Approved timeout/reset policy remains external | **OBSERVED_IMPLEMENTATION** — [watchdog.c:4-17](../../platform/zephyr/adapters/watchdog.c#L4-L17) |

## 5. State and error tables

### 5.1 Sensor and calibration state/error model

| State / event | Observed transition or error | Required disposition | Evidence |
|---|---|---|---|
| Sensor UNINITIALIZED | Init false leaves object unchanged; snapshot/publish false | Explicit unavailable; no healthy default | **OBSERVED_IMPLEMENTATION** — [sensor.c:3-20](../../src/sensor.c#L3-L20) |
| Sensor UNKNOWN | Successful init creates UNKNOWN with zero value and configured identity | Publish only VALID/FAULT with ordered epoch/sequence/time | **OBSERVED_IMPLEMENTATION** — [sensor.c:9-19](../../src/sensor.c#L9-L19), [sensor.c:26-30](../../src/sensor.c#L26-L30) |
| Sensor VALID | Fresh inclusive-range sample accepted; age must be below max age | Snapshot remains VALID only while age is below max age | **OBSERVED_IMPLEMENTATION** — [sensor.c:31-39](../../src/sensor.c#L31-L39), [sensor.c:46-49](../../src/sensor.c#L46-L49) |
| Sensor STALE view | Snapshot at age `>=max_age` returns STALE and zero value; stored latest is not overwritten | Never expose old numeric value as current valid data | **OBSERVED_IMPLEMENTATION** — [sensor.c:41-50](../../src/sensor.c#L41-L50) |
| Sensor FAULT | Ordered FAULT publish accepted with stored/output value zero; subsequent VALID may recover | Physical failure is explicit, not clamped | **OBSERVED_IMPLEMENTATION** — [sensor.c:34-39](../../src/sensor.c#L34-L39) |
| Sensor invalid publish | Wrong boot, backward/equal sequence, future/backward tick, unsupported quality, range/age failure | False, no state mutation | **OBSERVED_IMPLEMENTATION** — [sensor.c:26-33](../../src/sensor.c#L26-L33) |
| Calibration DRAFT | Source has no lifecycle enum; validate accepts only version/range/gain/provenance constraints | Proposed: unvalidated record cannot be encoded/staged | **OBSERVED_IMPLEMENTATION; PROPOSED_DESIGN state name** — [calibration.c:38-47](../../src/calibration.c#L38-L47) |
| Calibration STAGED | Authorized stage writes schema 1 inactive slot; load still returns old committed record | Proposed: activation only at approved lifecycle boundary | **OBSERVED_IMPLEMENTATION; PROPOSED_DESIGN gate** — [calibration.c:113-121](../../src/calibration.c#L113-L121), [config_store.c:37-46](../../src/config_store.c#L37-L46) |
| Calibration COMMITTED | Authorized commit writes marker last in the in-memory model | Preserve last accepted record on pre-commit interruption; physical guarantee OPEN | **OBSERVED_IMPLEMENTATION; APPROVED_ALLOCATION/OPEN_EXTERNAL — physical durability OPEN** — [config_store.c:48-58](../../src/config_store.c#L48-L58) |
| Calibration incompatible/corrupt | Decode/validate failure INVALID; latest schema/sensor mismatch UNAVAILABLE | No silent default, older-schema fallback or fabricated calibration identity | **OBSERVED_IMPLEMENTATION** — [calibration.c:99-110](../../src/calibration.c#L99-L110), [config_store.c:30-35](../../src/config_store.c#L30-L35) |
| Calibration authority/provenance | Caller-supplied `authorized` and nonzero `provenance_id` only | Proposed: trusted local policy/signature and audit identity required before product activation | **OBSERVED_IMPLEMENTATION delta; PROPOSED_DESIGN** — [calibration.h:8-9](../../include/zarc/calibration.h#L8-L9), [calibration.c:113-128](../../src/calibration.c#L113-L128) |

### 5.2 Observation sync, barrier and history state/error model

| State / event | Observed transition or error | Required disposition | Evidence |
|---|---|---|---|
| INIT | Valid stream, boot/count copied, current snapshots, sequence zero, no retained events | Barrier may return UNKNOWN current state with sequence zero | **OBSERVED_IMPLEMENTATION** — [observations.c:6-11](../../src/observations.c#L6-L11) |
| SYNC unchanged | All compared fields equal | No event; current barrier remains at existing sequence | **OBSERVED_IMPLEMENTATION** — [observations.c:2-4](../../src/observations.c#L2-L4), [observations.c:18](../../src/observations.c#L18) |
| SYNC changed | Changed object appended with next global sequence; current updated | Up to four events per sync, ordered by endpoint array | **OBSERVED_IMPLEMENTATION** — [observations.c:19-24](../../src/observations.c#L19-L24) |
| HISTORY not full | `retained<8`, append at `(head+retained)%8` | Retained window is contiguous | **OBSERVED_IMPLEMENTATION** — [observations.c:20-23](../../src/observations.c#L20-L23) |
| HISTORY full | Overwrite at head, advance head, keep retained eight | Oldest event is lost; old cursor must report GAP, not silent skip | **OBSERVED_IMPLEMENTATION** — [observations.c:20-23](../../src/observations.c#L20-L23), [observations.c:39-41](../../src/observations.c#L39-L41) |
| Sequence exhausted | Sync detects `sequence==UINT64_MAX`, sets invalid and false | Proposed: new producer epoch and fresh barrier; never wrap silently | **OBSERVED_IMPLEMENTATION; PROPOSED_DESIGN recovery** — [observations.c:19](../../src/observations.c#L19) |
| Barrier | Valid stream and known ID required; returns current plus global sequence | Proposed: authorized read-only view; no command authority | **OBSERVED_IMPLEMENTATION; PROPOSED_DESIGN access** — [observations.c:28-33](../../src/observations.c#L28-L33) |
| NEXT EMPTY | Cursor equals current sequence | No event available | **OBSERVED_IMPLEMENTATION** — [observations.c:38](../../src/observations.c#L38) |
| NEXT GAP | Wrong boot, future cursor, or cursor older than retained window | Invalidate affected consumer and reconcile with fresh barrier | **OBSERVED_IMPLEMENTATION; PROPOSED_DESIGN recovery** — [observations.c:37-41](../../src/observations.c#L37-L41) |
| NEXT INVALID | Null argument or invalid stream | No event copied | **OBSERVED_IMPLEMENTATION** — [observations.c:35-36](../../src/observations.c#L35-L36) |
| Native transfer overflow | Four-entry queue fills; overflow flag latches; publish/read return `-EOVERFLOW` | Proposed: fresh barrier after both owners quiescent; count transfer loss separately from history loss | **OBSERVED_IMPLEMENTATION; PROPOSED_DESIGN accounting** — [observation_bus.c:6-29](../../platform/zephyr/adapters/observation_bus.c#L6-L29) |

### 5.3 Diagnostics retention and coalescing state/error model

| Condition | Observed result and mutation | Required disposition | Evidence |
|---|---|---|---|
| Invalid input/state | `ZARC_DIAG_INVALID`; no record mutation | Refuse malformed or inconsistent input | **OBSERVED_IMPLEMENTATION** — [diagnostics.c:8-9](../../src/diagnostics.c#L8-L9) |
| New identity, space available | `ZARC_DIAG_STORED`; copy record, force occurrences to one, increment count | Bounded insertion order; no priority scheduling exists | **OBSERVED_IMPLEMENTATION** — [diagnostics.c:21](../../src/diagnostics.c#L21) |
| Existing identity | `ZARC_DIAG_COALESCED`; increment occurrences unless saturated; update timestamp/generation | Timestamp and generation must each be nondecreasing | **OBSERVED_IMPLEMENTATION** — [diagnostics.c:10-14](../../src/diagnostics.c#L10-L14) |
| Existing identity, regressed time/generation | `ZARC_DIAG_INVALID`; unchanged | Crossed timestamp/generation ordering is currently accepted and needs a policy decision | **OBSERVED_IMPLEMENTATION delta** — [diagnostics.c:12](../../src/diagnostics.c#L12) |
| Full, new identity | `ZARC_DIAG_FULL`; no eviction; rejected increments unless saturated | Explicit loss; critical severity latches `critical_overflow` | **OBSERVED_IMPLEMENTATION** — [diagnostics.c:16-20](../../src/diagnostics.c#L16-L20) |
| Full, existing identity | Still coalesces; does not increment rejected | Occurrence is retained without adding a record | **OBSERVED_IMPLEMENTATION** — [diagnostics.c:10-14](../../src/diagnostics.c#L10-L14) |
| Critical overflow latch | Set on new critical record at capacity; no clear API | Proposed: only authorized maintenance replacement/reset with retained audit disposition | **OBSERVED_IMPLEMENTATION; PROPOSED_DESIGN** — [diagnostics.h:17-18](../../include/zarc/diagnostics.h#L17-L18) |
| Journal encode/decode | Full fixed 1180-byte image; CRC and structural validation; duplicate coalescing identities rejected | Corruption yields explicit false/unavailable; no rollback protection | **OBSERVED_IMPLEMENTATION** — [diag_store.c:32-56](../../src/diag_store.c#L32-L56) |
| Event manager features | No debounce, qualification threshold, aging, freeze-frame, enable/storage condition or inhibit-policy API | Proposed under C09; not inferred from coalescing | **OBSERVED_IMPLEMENTATION delta; PROPOSED_DESIGN** — [diagnostics.h:10-20](../../include/zarc/diagnostics.h#L10-L20) |

### 5.4 Health progress state/error model

| Condition | Alive | Deadline | Logical | Observed meaning | Evidence |
|---|---|---|---|---|---|
| Never seen | Fail | Fail | Fail | No progress evidence | **OBSERVED_IMPLEMENTATION** — [health.c:30-35](../../src/health.c#L30-L35) |
| Seen, completed and logical, ages fresh | Pass | Pass | Pass | Report and completion within limits | **OBSERVED_IMPLEMENTATION** — [health.c:30-36](../../src/health.c#L30-L36) |
| Report fresh, completion old | Pass | Fail | Last reported logical | Heartbeat is distinct from completion | **OBSERVED_IMPLEMENTATION** — [health.c:19-20](../../src/health.c#L19-L20), [health.c:30-35](../../src/health.c#L30-L35) |
| Report stale | Fail if age `>=alive_limit` | Independently evaluated | Last reported logical until a newer report | No implicit logical invalidation on alive timeout | **OBSERVED_IMPLEMENTATION** — [health.c:30-35](../../src/health.c#L30-L35) |
| `completed=false` report | Report refreshes alive | Prior completion remains deadline evidence | Supplied logical value stored | False does not erase an earlier completion | **OBSERVED_IMPLEMENTATION** — [health.c:19-20](../../src/health.c#L19-L20) |
| Optional entry fails | Only if Alive fails | Only if Deadline fails | Only if Logical fails | Each failed dimension sets only its corresponding mask bit; does not clear `required_healthy` | **OBSERVED_IMPLEMENTATION** — [health.c:30-36](../../src/health.c#L30-L36) |
| Required entry fails | Only if Alive fails | Only if Deadline fails | Only if Logical fails | Each failed dimension sets only its corresponding mask bit; any failed dimension clears `required_healthy` | **OBSERVED_IMPLEMENTATION** — [health.c:30-36](../../src/health.c#L30-L36) |
| Duplicate/out-of-order report | Report false | Unchanged | Unchanged | Per-ID sequence must strictly increase; gaps are not rejected | **OBSERVED_IMPLEMENTATION** — [health.c:18](../../src/health.c#L18) |
| Runtime missing/invalid sample | Runtime still reports each cycle with `completed=false, logical=false` | Deadline evidence not refreshed | Fails | Alive means runtime reporting, not independent physical liveness | **OBSERVED_IMPLEMENTATION** — [runtime.c:114-120](../../src/runtime.c#L114-L120) |
| Watchdog check failed/stale | No feed; `-EAGAIN` | External reset policy OPEN | Last reported logical | Independent hardware evidence OPEN | **OBSERVED_IMPLEMENTATION; APPROVED_ALLOCATION/OPEN_EXTERNAL — OPEN_EXTERNAL** — [watchdog.c:13-17](../../platform/zephyr/adapters/watchdog.c#L13-L17) |

### 5.5 Two-slot configuration store state/error model

| Slot / condition | Marker/body state | Selection and error behavior | Evidence |
|---|---|---|---|
| Empty/corrupt | Marker absent or invalid header/CRC | Ignored; if neither slot valid, UNAVAILABLE | **OBSERVED_IMPLEMENTATION** — [config_store.c:13-28](../../src/config_store.c#L13-L28) |
| Active committed | Marker `0xa5`, valid schema/revision/length/CRC | Highest valid committed revision selected | **OBSERVED_IMPLEMENTATION** — [config_store.c:21-28](../../src/config_store.c#L21-L28) |
| Inactive staged | Marker zero, valid body/header/CRC | Not loadable; retained for matching commit | **OBSERVED_IMPLEMENTATION** — [config_store.c:37-46](../../src/config_store.c#L37-L46) |
| Stage | Inactive marker cleared before body copy | Existing active record remains selected in the in-memory model | **OBSERVED_IMPLEMENTATION** — [config_store.c:42-46](../../src/config_store.c#L42-L46) |
| Commit | Marker written after staged validation | Becomes selected only if newer; same active commit idempotent | **OBSERVED_IMPLEMENTATION** — [config_store.c:48-58](../../src/config_store.c#L48-L58) |
| Equal committed revisions | Both valid | CONFLICT, even if schemas differ | **OBSERVED_IMPLEMENTATION** — [config_store.c:25](../../src/config_store.c#L25) |
| Newer incompatible schema | Newer committed record selected before schema check | Requested old schema UNAVAILABLE; no silent fallback | **OBSERVED_IMPLEMENTATION** — [config_store.c:19-35](../../src/config_store.c#L19-L35) |
| Stale stage/commit | Revision not newer than current | CONFLICT; no overwrite/activation | **OBSERVED_IMPLEMENTATION** — [config_store.c:41](../../src/config_store.c#L41), [config_store.c:54-57](../../src/config_store.c#L54-L57) |
| Migration prepared | Exact source active; target staged; ticket copies bytes | Old source remains active | **OBSERVED_IMPLEMENTATION** — [config_store.c:61-74](../../src/config_store.c#L61-L74) |
| Migration stale ticket | Staged bytes/source/revision/slot no longer match | CONFLICT; no silent re-map | **OBSERVED_IMPLEMENTATION** — [config_store.c:76-87](../../src/config_store.c#L76-L87) |
| Native persistence | Whole 298-byte store written/read back; update journal writes staged store then committed store | Per-byte marker atomicity, NVS interruption semantics and endurance are not established | **OBSERVED_IMPLEMENTATION; APPROVED_ALLOCATION/OPEN_EXTERNAL — OPEN_EXTERNAL** — [storage.c:12-33](../../platform/zephyr/adapters/storage.c#L12-L33) |

### 5.6 Diagnostic journal state/error model

| Region / condition | Exact observed encoding / behavior | Evidence |
|---|---|---|
| Header bytes 0..3 | ASCII `Z`, `D`, `J`, version byte 1 | **OBSERVED_IMPLEMENTATION** — [diag_store.c:35](../../src/diag_store.c#L35) |
| Revision bytes 4..11 | Little-endian nonzero `uint64`; native persist increments, but decode does not compare with trusted current revision | **OBSERVED_IMPLEMENTATION** — [diag_store.c:36](../../src/diag_store.c#L36), [diag_store.c:43-44](../../src/diag_store.c#L43-L44) |
| Count/rejected bytes 12..19 | Little-endian count `uint32` at 12, rejected `uint32` at 16 | **OBSERVED_IMPLEMENTATION** — [diag_store.c:36](../../src/diag_store.c#L36) |
| Latch/reserved bytes 20..23 | Critical-overflow byte at 20 must be 0/1; bytes 21..23 must be zero | **OBSERVED_IMPLEMENTATION** — [diag_store.c:36](../../src/diag_store.c#L36), [diag_store.c:41-42](../../src/diag_store.c#L41-L42) |
| CRC bytes 24..27 | CRC32 over all 1180 bytes with CRC field treated as zero; stored little-endian | **OBSERVED_IMPLEMENTATION** — [diag_store.c:5-11](../../src/diag_store.c#L5-L11), [diag_store.c:38](../../src/diag_store.c#L38) |
| Generation model | One fixed latest snapshot is encoded and written; this is not an append-only multi-generation durable log | **OBSERVED_IMPLEMENTATION** — [diag_store.c:32-38](../../src/diag_store.c#L32-L38), [storage.c:45-54](../../platform/zephyr/adapters/storage.c#L45-L54) |
| Record bytes 28..1159 | Up to 16 records, each exactly 72 bytes; fields match `zarc_fault`, with quality/severity as 32-bit values | **OBSERVED_IMPLEMENTATION** — [diag_store.c:17-21](../../src/diag_store.c#L17-L21), [diag_store.c:37](../../src/diag_store.c#L37) |
| Unused record area | Must be all zero after `count` records | **OBSERVED_IMPLEMENTATION** — [diag_store.c:55](../../src/diag_store.c#L55) |
| Invalid journal | Decode false and outputs unchanged; native load marks writer unwritable. Explicit unavailable; no erase/reinitialize/default | **OBSERVED_IMPLEMENTATION** — [diag_store.c:40-56](../../src/diag_store.c#L40-L56), [storage.c:36-43](../../platform/zephyr/adapters/storage.c#L36-L43) |
| Security/rollback | CRC only; no signature, key, trusted counter or rollback check. Authentication and anti-rollback remain OPEN_EXTERNAL | **OBSERVED_IMPLEMENTATION; APPROVED_ALLOCATION/OPEN_EXTERNAL — OPEN_EXTERNAL** — [diag_store.h:7-8](../../include/zarc/diag_store.h#L7-L8) |

### 5.7 Power readiness state/error model

| Phase | Entry / update | Exit / failure | Evidence |
|---|---|---|---|
| IDLE (0) | Successful init; no request | Authorized newer request with future deadline enters WAITING | **OBSERVED_IMPLEMENTATION** — [power.c:2-4](../../src/power.c#L2-L4), [power.c:14-17](../../src/power.c#L14-L17) |
| WAITING (1) | Request resets ready mask | All required bits ready enters READY; deadline or missing bit at deadline enters FALLBACK | **OBSERVED_IMPLEMENTATION** — [power.c:19-26](../../src/power.c#L19-L26) |
| READY (2) | Ready mask equals required mask | Any required false returns WAITING or FALLBACK; tick at deadline enters FALLBACK | **OBSERVED_IMPLEMENTATION** — [power.c:9-10](../../src/power.c#L9-L10), [power.c:23-25](../../src/power.c#L23-L25) |
| FALLBACK (3) | Deadline expiry; ready mask cleared | Signals product owner; newer request may start a new WAITING cycle | **OBSERVED_IMPLEMENTATION; PROPOSED_DESIGN external action** — [power.c:9-10](../../src/power.c#L9-L10), [power.h:8-9](../../include/zarc/power.h#L8-L9) |
| CANCELLED (4) | Authorized matching cancel while WAITING/READY; ready mask cleared | Newer request may start WAITING | **OBSERVED_IMPLEMENTATION** — [power.c:28-31](../../src/power.c#L28-L31) |
| Invalid report/cancel | Wrong epoch/request/guest/bit, unauthorized, backward time, or terminal phase | False; a valid tick may already have changed phase to FALLBACK | **OBSERVED_IMPLEMENTATION** — [power.c:19-30](../../src/power.c#L19-L30) |
| Physical authority | No GPIO, regulator, reset, voltage, current, inrush or temperature API | Rail/reset sequencing and independent protection are OPEN_EXTERNAL | **OBSERVED_IMPLEMENTATION; APPROVED_ALLOCATION/OPEN_EXTERNAL — OPEN_EXTERNAL** — [power.h:8-9](../../include/zarc/power.h#L8-L9) |

### 5.8 Periodic schedule state/error model

| State / event | Observed transition / counter | Evidence |
|---|---|---|
| UNCONFIGURED | Init false leaves state unchanged; poll/complete false | **OBSERVED_IMPLEMENTATION** — [schedule.c:4-9](../../src/schedule.c#L4-L9), [schedule.c:24-25](../../src/schedule.c#L24-L25) |
| Configured idle | `next_release=first`, no pending job | **OBSERVED_IMPLEMENTATION** — [schedule.c:6](../../src/schedule.c#L6) |
| Before next release | Poll true with `due=false`; output zeroed | **OBSERVED_IMPLEMENTATION** — [schedule.c:10-12](../../src/schedule.c#L10-L12) |
| Due | One phase-preserving release/deadline emitted; `pending=true` | **OBSERVED_IMPLEMENTATION** — [schedule.c:13-22](../../src/schedule.c#L13-L22) |
| Pending deadline expires | Poll increments missed and clears pending; no burst replay | **OBSERVED_IMPLEMENTATION** — [schedule.c:11-12](../../src/schedule.c#L11-L12) |
| Missed cycles | `skipped=(now-next_release)/period`; skipped counter saturates; one latest due release at most | **OBSERVED_IMPLEMENTATION** — [schedule.c:13-17](../../src/schedule.c#L13-L17) |
| Late due release | If computed deadline already passed, missed increments and no job emitted | **OBSERVED_IMPLEMENTATION** — [schedule.c:18-20](../../src/schedule.c#L18-L20) |
| Complete current on time | Matching release and `now<current_deadline`; completed increments | **OBSERVED_IMPLEMENTATION** — [schedule.c:24-27](../../src/schedule.c#L24-L27) |
| Complete current late | Matching pending release at/after deadline; missed increments | **OBSERVED_IMPLEMENTATION** — [schedule.c:24-27](../../src/schedule.c#L24-L27) |
| Stale completion | Wrong release/no pending/backward time false; `on_time` output not written on validation false | **OBSERVED_IMPLEMENTATION** — [schedule.c:24-25](../../src/schedule.c#L24-L25) |
| Exhaustion | Next release/deadline overflow sets sticky `exhausted`; no wrap/rebase | **OBSERVED_IMPLEMENTATION** — [schedule.c:16-18](../../src/schedule.c#L16-L18) |
| Timebase/wrap | Tick arguments share caller monotonic clock by comment; no unit/clock ID/wrap policy in API. Universal timebase/wrap policy remains OPEN_EXTERNAL | **OBSERVED_IMPLEMENTATION; APPROVED_ALLOCATION/OPEN_EXTERNAL — OPEN_EXTERNAL** — [schedule.h:11-12](../../include/zarc/schedule.h#L11-L12) |

## 6. Ownership, concurrency and lifetime matrix

| Object / resource | Observed owner and permitted context | Lifetime / copy rule | Concurrency control and gap | Evidence |
|---|---|---|---|---|
| `zarc_sensor` | Single owner; native poll explicitly thread-context device owner | Init replaces state; publish mutates latest; snapshot copies out but mutates `last_tick` | No lock/atomic; caller must serialize | **OBSERVED_IMPLEMENTATION** — [sensor.h:6](../../include/zarc/sensor.h#L6), [sensor_sample.h:9-11](../../platform/zephyr/adapters/sensor_sample.h#L9-L11) |
| Calibration record buffer | Caller owns input/output; encode uses local 53-byte temporary | Outputs unchanged on validation failure | Not thread-safe by itself; immutable record copy proposed during apply | **OBSERVED_IMPLEMENTATION; PROPOSED_DESIGN** — [calibration.c:50-85](../../src/calibration.c#L50-L85) |
| Config store | Caller/serialized maintenance owner | Two inline slots; stage returns index; migration ticket owns copied bytes, mapper context borrowed only during call | No lock; native NVS partition exclusive to maintenance worker | **OBSERVED_IMPLEMENTATION** — [config_store.h:20](../../include/zarc/config_store.h#L20), [storage.h:7-8](../../platform/zephyr/adapters/storage.h#L7-L8) |
| Observation stream | Same sole owner as controller | Current/history inline; barrier/next copy out; sync mutates stream | No lock; concurrent controller mutation or reader race not supported | **OBSERVED_IMPLEMENTATION** — [observations.h:14-15](../../include/zarc/observations.h#L14-L15) |
| Native observation queue | Intended one publisher and one consumer | Message copied into four-entry queue; overflow latched; reset purges | Zbus listener copies synchronously; exact callback context/priority and reset race need native evidence | **OBSERVED_IMPLEMENTATION; APPROVED_ALLOCATION/OPEN_EXTERNAL — context OPEN** — [observation_bus.h:4-6](../../platform/zephyr/adapters/observation_bus.h#L4-L6), [observation_bus.c:8-14](../../platform/zephyr/adapters/observation_bus.c#L8-L14) |
| Diagnostics | Serialized policy owner proposed; source itself has no owner field | Records inline; read copies; no eviction/clear API | No lock; count/records must not race | **OBSERVED_IMPLEMENTATION; PROPOSED_DESIGN owner** — [diagnostics.h:15-20](../../include/zarc/diagnostics.h#L15-L20) |
| Diagnostic journal | Designated serialized maintenance worker | 1180-byte stack buffers in native persist; writer state/revision in adapter object | NVS calls may block; never under shared state lock or ISR | **OBSERVED_IMPLEMENTATION** — [storage.h:27-29](../../platform/zephyr/adapters/storage.h#L27-L29), [storage.c:45-54](../../platform/zephyr/adapters/storage.c#L45-L54) |
| Health | Sole owner supplies monotonic ticks/new epoch on restart | Entries inline; check/report mutate; snapshot copies out | No lock; global `last_tick` serializes time order | **OBSERVED_IMPLEMENTATION** — [health.h:18-19](../../include/zarc/health.h#L18-L19) |
| Watchdog | Sole supervisor owner | Device/channel borrowed until owner policy ends; no close/disarm API in reviewed adapter | Approved timeout/reset owner and physical reaction OPEN | **OBSERVED_IMPLEMENTATION; APPROVED_ALLOCATION/OPEN_EXTERNAL — OPEN_EXTERNAL** — [watchdog.h:5-13](../../platform/zephyr/adapters/watchdog.h#L5-L13) |
| Runtime | Single owner; zero initialize before init | Aggregates inline; extension descriptors copied, descriptor contexts borrowed; config extension pointer cleared after configure | Non-reentrant; native main owns calls, provider worker owns separate queues | **OBSERVED_IMPLEMENTATION** — [runtime.h:47-49](../../include/zarc/runtime.h#L47-L49), [runtime.c:50-64](../../src/runtime.c#L50-L64), [composition.h:38](../../include/zarc/composition.h#L38) |
| Runtime sample/effect buffers | Provider/runtime boundary | Batch sample array borrowed only for call; provider copies replies; effect token retained by controller until synchronized release | Queue copies; effect completion/removal must precede reuse/release | **OBSERVED_IMPLEMENTATION** — [provider_fixture.c:18-25](../../platform/zephyr/runtime/src/provider_fixture.c#L18-L25), [provider_fixture.c:86-95](../../platform/zephyr/runtime/src/provider_fixture.c#L86-L95), [controller.h:37-39](../../include/zarc/controller.h#L37-L39) |
| Power readiness | Product policy owner; native fixture updates from main | Inline masks/request state; no owned hardware handle | No lock; reports must be serialized with tick/request/cancel | **OBSERVED_IMPLEMENTATION** — [power.h:5-14](../../include/zarc/power.h#L5-L14) |
| Native device PM | Exclusive serialized maintenance/device owner; calls can sleep | Borrowed device; held/fault state inline; no close API | Must not run under shared locks or in ISR; external owner must resolve latched fault | **OBSERVED_IMPLEMENTATION** — [device_pm.h:5-10](../../platform/zephyr/adapters/device_pm.h#L5-L10) |
| Periodic schedule | Serialized runnable owner | One pending release inline; completion identifies exact release | No lock; stale completion cannot close later job | **OBSERVED_IMPLEMENTATION** — [schedule.h:11-16](../../include/zarc/schedule.h#L11-L16) |
| Traffic queues | Serialized C3 worker only | Whole frames copied; independent core/bulk rings; peaks/rejections inline | Native kernel queues remain cross-thread API; portable object is not a cross-thread queue | **OBSERVED_IMPLEMENTATION** — [traffic.h:11-14](../../include/zarc/traffic.h#L11-L14) |

**PROPOSED_DESIGN:** lock-free or ISR-safe claims are not made for any reviewed object. Any native integration shall document context, priority, blocking, cancellation, buffer ownership and lock order before concurrency acceptance.

## 7. Factual capacities versus approved budgets

### 7.1 Source-established capacities and byte arithmetic

| Capacity / size | Factual value and derivation | Evidence |
|---|---|---|
| Current observations | 4 (`ZARC_CONTROLLER_DOMAINS=4u`) | **OBSERVED_IMPLEMENTATION** — [controller.h:5](../../include/zarc/controller.h#L5), [observations.h:8](../../include/zarc/observations.h#L8) |
| Retained observation events | 8 (`ZARC_EVENT_LIMIT=8u`); overwrite is explicit history gap | **OBSERVED_IMPLEMENTATION** — [observations.h:4](../../include/zarc/observations.h#L4), [observations.h:10](../../include/zarc/observations.h#L10) |
| Native observation transfer queue | 4 messages, alignment 8; not the same as 8 retained history events | **OBSERVED_IMPLEMENTATION** — [observation_bus.c:6](../../platform/zephyr/adapters/observation_bus.c#L6) |
| Health entries | 16; failure masks are `uint32_t` | **OBSERVED_IMPLEMENTATION** — [health.h:6-17](../../include/zarc/health.h#L6-L17) |
| Fault entries | 16; rejected counter `uint32_t`; critical latch `bool` | **OBSERVED_IMPLEMENTATION** — [diagnostics.h:6-15](../../include/zarc/diagnostics.h#L6-L15) |
| Config slot | `20 + 128 + 1 = 149` bytes | **OBSERVED_IMPLEMENTATION** — [config_store.h:6-9](../../include/zarc/config_store.h#L6-L9) |
| Config store | `2 * 149 = 298` bytes; native NVS record is exactly this size | **OBSERVED_IMPLEMENTATION** — [config_store.h:9](../../include/zarc/config_store.h#L9), [storage.c:7-9](../../platform/zephyr/adapters/storage.c#L7-L9) |
| Diagnostic journal | `28 + 16 * 72 = 1180` bytes | **OBSERVED_IMPLEMENTATION** — [diag_store.h:4-6](../../include/zarc/diag_store.h#L4-L6) |
| Calibration wire record | 53 bytes; native in-memory struct size is not asserted | **OBSERVED_IMPLEMENTATION** — [calibration.h:12](../../include/zarc/calibration.h#L12) |
| Periodic jobs | One pending release; three saturating `uint64_t` counters | **OBSERVED_IMPLEMENTATION** — [schedule.h:5-9](../../include/zarc/schedule.h#L5-L9) |
| Traffic classes | 4 core and 2 bulk frames; each frame payload at most 256 bytes; frame wire header 32 bytes, maximum encoded frame 288 bytes | **OBSERVED_IMPLEMENTATION** — [traffic.h:4-10](../../include/zarc/traffic.h#L4-L10), [connect.h:9-10](../../include/zarc/connect.h#L9-L10), [connect.h:36](../../include/zarc/connect.h#L36) |
| Power readiness | 32-bit required mask; guest index 0..31; one request identity | **OBSERVED_IMPLEMENTATION** — [power.c:19-22](../../src/power.c#L19-L22) |
| Runtime endpoint limit | 4; runtime health uses at most four of the 16 available health entries | **OBSERVED_IMPLEMENTATION** — [runtime.h:15](../../include/zarc/runtime.h#L15), [runtime.c:32-36](../../src/runtime.c#L32-L36) |
| Request retention context | 16 request entries in the single embedded link; separate from observation/fault capacities | **OBSERVED_IMPLEMENTATION** — [connect.h:8](../../include/zarc/connect.h#L8), [connect.h:20-23](../../include/zarc/connect.h#L20-L23) |

**OBSERVED_IMPLEMENTATION:** byte totals above are encoded/declared array sizes, not measured linker RAM/flash. Native struct padding, alignment, stack use, Zephyr message-queue control overhead, NVS metadata, wear, partition reserve and simultaneous high-water are not established by these sums.

### 7.2 Budget status — deliberately separate

| Budget / bound | Status for WP03 | Evidence |
|---|---|---|
| Product observation count/history/retention | OPEN; source constants are candidate capacities only | **APPROVED_ALLOCATION/OPEN_EXTERNAL — OPEN_EXTERNAL** |
| Product health/fault counts and diagnostic retention duration | OPEN; no approved time/priority/sampling allocation | **APPROVED_ALLOCATION/OPEN_EXTERNAL — OPEN_EXTERNAL** |
| Product config/journal/calibration storage and endurance | OPEN; no approved physical medium, hold-up, write-rate or endurance budget | **APPROVED_ALLOCATION/OPEN_EXTERNAL — OPEN_EXTERNAL** |
| Product sample age, health limit, period/deadline, request validity, readiness deadline | OPEN; P01/P04/P05/P07 have `approval: OPEN`; native-manifest numbers are illustrative | **PROPOSED_DESIGN; APPROVED_ALLOCATION/OPEN_EXTERNAL — OPEN_EXTERNAL** — [reference-design.json:302-308](../realization/reference-design.json#L302-L308), [native-sim-companion.json:98-118](../../config/targets/native-sim-companion.json#L98-L118) |
| RAM/flash/stack/CPU/queue/startup/energy/headroom | OPEN/BLOCKED under A04/A05; 64 KiB RAM and 256 KiB flash are candidate declarations, not approved fit | **APPROVED_ALLOCATION/OPEN_EXTERNAL — OPEN_EXTERNAL** — [CONFIGURATION-ANALYSIS.md:54-62](../realization/CONFIGURATION-ANALYSIS.md#5-admission-criteria-and-architecture-decisions) |
| Frozen G1-C-LAB thresholds | Zero observed 10 ms deadline misses over 24 h physical workload, 100 ms nominal UART acceptance/refusal, at least 20% RAM and flash headroom separately, and strictly below 80% nominal queue occupancy apply only to that exact approved physical reference | **APPROVED_ALLOCATION/OPEN_EXTERNAL — APPROVED conditional allocation; not a WP03/universal bound** — [SOFTWARE-ARCHITECTURE.md:150](../realization/SOFTWARE-ARCHITECTURE.md#6-real-time-execution-and-resource-analysis) |
| Physical durability, power loss, wake/current/latency and safety response | OPEN_EXTERNAL; requires exact target/provider/bench and independent evidence where allocated | **APPROVED_ALLOCATION/OPEN_EXTERNAL — OPEN_EXTERNAL** |

## 8. Dynamic sequences

### 8.1 Startup and recovery

| Step | Actor | Behavior | Evidence |
|---|---|---|---|
| 1 | Native maintenance fixture | Opens dedicated simulator NVS, reads/increments boot epoch, loads diagnostic journal before runtime init; corrupt/unexpected retained state fails startup | **OBSERVED_IMPLEMENTATION** — [maintenance_fixture.c:33-49](../../platform/zephyr/runtime/src/maintenance_fixture.c#L33-L49), [main.c:110-114](../../platform/zephyr/runtime/src/main.c#L110-L114) |
| 2 | Runtime | Validates config; initializes controller, health, periodic cycle and observation stream; configures core service 1 and dependent health service 2 plus selected extensions | **OBSERVED_IMPLEMENTATION** — [runtime.c:38-61](../../src/runtime.c#L38-L61) |
| 3 | Composition | Runs init/start in dependency order; false start releases acquired service; runtime requires core/health admission before `running=true` | **OBSERVED_IMPLEMENTATION** — [composition.c:44-57](../../src/composition.c#L44-L57), [runtime.c:64-66](../../src/runtime.c#L64-L66) |
| 4 | Native main | Requires aggregate required readiness, starts provider, then establishes observer barrier; failure terminates candidate smoke run | **OBSERVED_IMPLEMENTATION** — [main.c:114-118](../../platform/zephyr/runtime/src/main.c#L114-L118) |
| 5 | Proposed lifecycle owner | Resolve required versus optional storage/observation dependencies per function; publish explicit unavailable reasons; release acquired resources in reverse order on mandatory failure | **PROPOSED_DESIGN** |
| 6 | Proposed restart owner | New producer epoch, invalidate old session/view, validate retained schema/reset cause, require fresh feedback before readiness | **PROPOSED_DESIGN; APPROVED_ALLOCATION/OPEN_EXTERNAL — acceptance OPEN** |

### 8.2 Sample-to-observation

| Step | Actor | Behavior | Evidence |
|---|---|---|---|
| 1 | C04/provider | Supplies `id`, sequence, sample tick and typed value; candidate provider copies samples through bounded command/reply queues | **OBSERVED_IMPLEMENTATION** — [runtime.h:20](../../include/zarc/runtime.h#L20), [provider_fixture.c:86-89](../../platform/zephyr/runtime/src/provider_fixture.c#L86-L89) |
| 2 | Runtime batch | Validates IDs/duplicates, ticks controller, polls one periodic release, applies accepted feedback and completes the release | **OBSERVED_IMPLEMENTATION** — [runtime.c:94-115](../../src/runtime.c#L94-L115) |
| 3 | C06 health | Reports ordered progress for every endpoint; invalid/missing sample yields completed/logical false | **OBSERVED_IMPLEMENTATION** — [runtime.c:117-120](../../src/runtime.c#L117-L120) |
| 4 | Runtime/C09 | Checks health, computes endpoint readiness, records transition-to-fault diagnostics, updates high-water marks | **OBSERVED_IMPLEMENTATION** — [runtime.c:68-88](../../src/runtime.c#L68-L88) |
| 5 | C08 stream | Syncs changed controller snapshots into current state and retained event history | **OBSERVED_IMPLEMENTATION** — [runtime.c:89](../../src/runtime.c#L89), [observations.c:13-26](../../src/observations.c#L13-L26) |
| 6 | Native observer fixture | Reads next event, publishes to zbus, reads copied queue event, validates identity/generation and updates consumer cache | **OBSERVED_IMPLEMENTATION** — [observation_fixture.c:16-32](../../platform/zephyr/runtime/src/observation_fixture.c#L16-L32) |
| 7 | Proposed C07 integration | A selected C04 sensor adapter polls/fetches, converts and publishes a typed C07 sample; authorized calibration apply produces engineering value before C07 publish. This path is not wired into the current runtime | **PROPOSED_DESIGN; OBSERVED_IMPLEMENTATION integration gap** — [sensor_sample.c:23-41](../../platform/zephyr/adapters/sensor_sample.c#L23-L41), [runtime/CMakeLists.txt:20-26](../../platform/zephyr/runtime/CMakeLists.txt#L20-L26) |
| 8 | Proposed I03 export | Add schema, unit/scale/calibration, desired, drop counts, timebase/uncertainty, build/config identity, correlation and visibility before claiming full I03 | **PROPOSED_DESIGN** |

### 8.3 Observation overload or gap

| Step | Behavior | Evidence |
|---|---|---|
| History reaches eight and another change arrives | Oldest retained event overwritten; sequence continues; consumer cursor before window returns GAP | **OBSERVED_IMPLEMENTATION** — [observations.c:20-23](../../src/observations.c#L20-L23), [observations.c:39-41](../../src/observations.c#L39-L41) |
| Native four-entry queue fills | Overflow flag latches; later publish/read fail until reset; queued data is not silently declared complete | **OBSERVED_IMPLEMENTATION** — [observation_bus.c:8-26](../../platform/zephyr/adapters/observation_bus.c#L8-L26) |
| Fixture pump encounters gap/invalid/overflow | Observer cache invalidated; pump false; native main exits | **OBSERVED_IMPLEMENTATION** — [observation_fixture.c:16-32](../../platform/zephyr/runtime/src/observation_fixture.c#L16-L32), [main.c:125-126](../../platform/zephyr/runtime/src/main.c#L125-L126) |
| Proposed containment | Mark affected view unavailable/gap, increment explicit transfer/history loss counters, keep independent local control eligible, quiesce publisher/consumer, capture fresh barrier, then resume events from its sequence | **PROPOSED_DESIGN** |
| Proposed accounting | Reconcile produced, coalesced, dropped, transferred and retained counts without treating queue overflow as history overwrite or source-sample loss | **PROPOSED_DESIGN** |

### 8.4 Diagnostic overflow

| Step | Behavior | Evidence |
|---|---|---|
| Duplicate identity arrives | Coalesce occurrence, update latest timestamp/generation; no new slot | **OBSERVED_IMPLEMENTATION** — [diagnostics.c:10-14](../../src/diagnostics.c#L10-L14) |
| Sixteenth distinct identity arrives | Store record with occurrence one | **OBSERVED_IMPLEMENTATION** — [diagnostics.c:16-21](../../src/diagnostics.c#L16-L21) |
| Seventeenth distinct identity arrives | Return FULL, increment rejected, do not evict | **OBSERVED_IMPLEMENTATION** — [diagnostics.c:16-20](../../src/diagnostics.c#L16-L20) |
| Full record is CRITICAL | Latch critical overflow | **OBSERVED_IMPLEMENTATION** — [diagnostics.c:18](../../src/diagnostics.c#L18) |
| Counters saturate | Occurrences/rejected stop at `UINT32_MAX`; saturation is not an overflow event counter | **OBSERVED_IMPLEMENTATION** — [diagnostics.c:13](../../src/diagnostics.c#L13), [diagnostics.c:17](../../src/diagnostics.c#L17) |
| Proposed maintenance | Authorized policy selects export/replacement/reset, preserves required evidence and records disposition; no silent eviction or fabricated healthy state | **PROPOSED_DESIGN** |

### 8.5 Persistent commit, interruption and migration

| Step | Behavior | Evidence |
|---|---|---|
| Config stage | Clear inactive marker, write header/payload/CRC, return slot; old committed record remains selected in model | **OBSERVED_IMPLEMENTATION** — [config_store.c:37-46](../../src/config_store.c#L37-L46) |
| Simulated interruption after stage | Load still returns old revision; candidate calibration test asserts this | **OBSERVED_IMPLEMENTATION test assertion, not execution in this task** — [calibration_tests.c:99-102](../../tests/calibration_tests.c#L99-L102) |
| Config commit | Validate staged record and newer revision, write marker last | **OBSERVED_IMPLEMENTATION** — [config_store.c:48-58](../../src/config_store.c#L48-L58) |
| Native config persistence | Write/read back whole 298-byte store; update journal writes staged image, commits in memory, writes committed image | **OBSERVED_IMPLEMENTATION** — [storage.c:12-33](../../platform/zephyr/adapters/storage.c#L12-L33) |
| Native diagnostic persistence | Encode revision plus one into 1180-byte image, write/read/compare; writer disables on failure | **OBSERVED_IMPLEMENTATION** — [storage.c:45-54](../../platform/zephyr/adapters/storage.c#L45-L54) |
| Migration prepare | Load exact source, call reviewed mapper, stage target, copy ticket; source remains active | **OBSERVED_IMPLEMENTATION** — [config_store.c:61-74](../../src/config_store.c#L61-L74) |
| Migration commit | Require unchanged staged bytes/source/revision, then commit target; repeat is idempotent | **OBSERVED_IMPLEMENTATION** — [config_store.c:76-87](../../src/config_store.c#L76-L87) |
| Proposed physical fault injection | Interrupt before/during/after every native write and marker transition; remount/recover; verify last accepted or explicit unavailable, no unapproved default, and bounded hold-up behavior | **PROPOSED_DESIGN; APPROVED_ALLOCATION/OPEN_EXTERNAL — physical evidence OPEN** |
| Proposed security policy | Add approved authentication/freshness/anti-rollback where required; CRC alone is insufficient | **PROPOSED_DESIGN; APPROVED_ALLOCATION/OPEN_EXTERNAL — OPEN_EXTERNAL** |

### 8.6 Mode, power and periodic readiness

| Step | Behavior | Evidence |
|---|---|---|
| Authorized request | Strictly newer ID and future deadline start WAITING; competing request refused | **OBSERVED_IMPLEMENTATION** — [power.c:14-17](../../src/power.c#L14-L17) |
| Guest reports | Matching epoch/request/required bit sets or clears readiness; all bits produces READY | **OBSERVED_IMPLEMENTATION** — [power.c:19-25](../../src/power.c#L19-L25) |
| Readiness lost | Required false moves READY back to WAITING or FALLBACK | **OBSERVED_IMPLEMENTATION** — [power.c:23-25](../../src/power.c#L23-L25) |
| Deadline | Tick/report/cancel at deadline first expires WAITING/READY to FALLBACK; late report cannot restore READY | **OBSERVED_IMPLEMENTATION** — [power.c:6-10](../../src/power.c#L6-L10), [power.c:19-25](../../src/power.c#L19-L25) |
| Cancel | Authorized matching cancel clears mask and enters CANCELLED only before expiry | **OBSERVED_IMPLEMENTATION** — [power.c:28-31](../../src/power.c#L28-L31) |
| Runtime logical lifecycle | Suspend requires no pending/effect work and successful quiesce; resume resets health/cycle and requires new ordered observations before admission | **OBSERVED_IMPLEMENTATION** — [runtime.c:200-213](../../src/runtime.c#L200-L213), [runtime.h:70-73](../../include/zarc/runtime.h#L70-L73) |
| Native device PM | Provider separately acquires/releases runtime PM on start/suspend/resume/stop; fixture touches no physical rail | **OBSERVED_IMPLEMENTATION** — [provider_fixture.c:39-48](../../platform/zephyr/runtime/src/provider_fixture.c#L39-L48) |
| Periodic owner | Poll emits at most one phase-preserving release, counts skipped/missed, never burst replays; completion must identify current release | **OBSERVED_IMPLEMENTATION** — [schedule.c:8-28](../../src/schedule.c#L8-L28) |
| Proposed product policy | Map vehicle/network/guest states and wake reasons under approved authority; physical power sequence, feedback validity, inrush and independent protection remain external | **PROPOSED_DESIGN; APPROVED_ALLOCATION/OPEN_EXTERNAL — OPEN_EXTERNAL** |

## 9. Failure and fallback matrix

| Failure / trigger | Observed behavior | Proposed bounded fallback | Evidence |
|---|---|---|---|
| Invalid/stale/out-of-range sensor sample | Publish false, prior state unchanged; snapshot can mark stale and zero value | Affected channel unavailable/stale; no clamp or healthy default | **OBSERVED_IMPLEMENTATION; PROPOSED_DESIGN disposition** — [sensor.c:26-49](../../src/sensor.c#L26-L49) |
| Sensor driver unavailable/conversion/range error | Native poll publishes FAULT and returns error | C07 consumer sees FAULT; independent channels continue if allocated | **OBSERVED_IMPLEMENTATION; PROPOSED_DESIGN isolation** — [sensor_sample.c:30-41](../../platform/zephyr/adapters/sensor_sample.c#L30-L41) |
| Calibration invalid/unauthorized/stale | INVALID/UNAVAILABLE/CONFLICT; no activation | Preserve last accepted or explicit unavailable; authorized recovery only | **OBSERVED_IMPLEMENTATION; PROPOSED_DESIGN recovery** — [calibration.c:99-128](../../src/calibration.c#L99-L128) |
| Observation history overwrite | GAP for old cursor | Invalidate consumer and re-barrier; keep local control independent | **OBSERVED_IMPLEMENTATION; PROPOSED_DESIGN** — [observations.c:39-41](../../src/observations.c#L39-L41) |
| Native observation queue overflow | Latched `-EOVERFLOW` until reset | Count transfer loss, quiesce/reset/re-barrier; no silent continuation | **OBSERVED_IMPLEMENTATION; PROPOSED_DESIGN** — [observation_bus.c:15-29](../../platform/zephyr/adapters/observation_bus.c#L15-L29) |
| Observation sync failure in runtime | Refresh/local/remote path fails; native main exits on pump failure | Separate view failure from control eligibility; preserve allocated independent local function | **OBSERVED_IMPLEMENTATION gap; PROPOSED_DESIGN** — [runtime.c:89-95](../../src/runtime.c#L89-L95), [main.c:125-126](../../platform/zephyr/runtime/src/main.c#L125-L126) |
| Diagnostic table full | Reject new identity, count rejection, latch critical overflow | Authorized export/replacement policy; no eviction | **OBSERVED_IMPLEMENTATION; PROPOSED_DESIGN** — [diagnostics.c:16-20](../../src/diagnostics.c#L16-L20) |
| Health progress missing/late/invalid | Failure masks and required-health false; watchdog not fed | Approved degraded/reaction policy; physical FTTI OPEN | **OBSERVED_IMPLEMENTATION; APPROVED_ALLOCATION/OPEN_EXTERNAL — OPEN_EXTERNAL** — [health.c:30-36](../../src/health.c#L30-L36), [watchdog.c:16](../../platform/zephyr/adapters/watchdog.c#L16) |
| Config corrupt/full/interrupted | Invalid slot ignored; no valid record UNAVAILABLE; stale revision CONFLICT | Recover approved state or explicit unavailable; physical proof OPEN | **OBSERVED_IMPLEMENTATION; APPROVED_ALLOCATION/OPEN_EXTERNAL — OPEN_EXTERNAL** — [config_store.c:13-58](../../src/config_store.c#L13-L58) |
| Migration incompatible/stale ticket | INVALID/CONFLICT/UNAVAILABLE; source remains active | Refuse unsupported transition; controlled recovery, never silent default | **OBSERVED_IMPLEMENTATION; PROPOSED_DESIGN** — [config_store.c:61-87](../../src/config_store.c#L61-L87) |
| Diagnostic journal corrupt | Decode false; native writer disabled; startup candidate fails on unexpected load | Explicit unavailable and authorized recovery; no reinitialize on corruption | **OBSERVED_IMPLEMENTATION; PROPOSED_DESIGN** — [storage.c:36-43](../../platform/zephyr/adapters/storage.c#L36-L43), [maintenance_fixture.c:41-44](../../platform/zephyr/runtime/src/maintenance_fixture.c#L41-L44) |
| CRC-valid replay/clone | Accepted structurally; revision not compared to trusted state | Approved authentication/freshness/anti-rollback required if selected | **OBSERVED_IMPLEMENTATION gap; PROPOSED_DESIGN** — [diag_store.h:7-8](../../include/zarc/diag_store.h#L7-L8) |
| NVS write/read mismatch | Writer unwritable; local revision not advanced | Stop further persistence, reload/reconcile under maintenance policy | **OBSERVED_IMPLEMENTATION; PROPOSED_DESIGN** — [storage.c:45-54](../../platform/zephyr/adapters/storage.c#L45-L54) |
| Power readiness timeout/loss | FALLBACK, mask cleared; no physical action | Product owner executes approved fallback; no rail/reset inference | **OBSERVED_IMPLEMENTATION; PROPOSED_DESIGN** — [power.c:6-10](../../src/power.c#L6-L10) |
| Device PM ownership/failure | Error and latched fault; possible held-state inconsistency | Quiesce device owner and external recovery; no automatic safe-rail claim | **OBSERVED_IMPLEMENTATION; PROPOSED_DESIGN** — [device_pm.c:13-29](../../platform/zephyr/adapters/device_pm.c#L13-L29) |
| Periodic overload | Skips/misses counted, at most one release, no replay | Approved degraded/overrun policy; preserve phase or explicitly reinitialize | **OBSERVED_IMPLEMENTATION; PROPOSED_DESIGN** — [schedule.c:11-22](../../src/schedule.c#L11-L22) |
| Traffic class full | Reject and increment class counter; core pop priority can starve bulk | Approved per-class reservation/fairness and drop policy | **OBSERVED_IMPLEMENTATION delta; PROPOSED_DESIGN** — [traffic.c:10-20](../../src/traffic.c#L10-L20) |
| Clock/schedule exhaustion | Backward time rejected; schedule becomes exhausted near `UINT64_MAX` | New approved epoch/timebase and fresh schedule; no universal wrap assumption | **OBSERVED_IMPLEMENTATION; PROPOSED_DESIGN** — [schedule.c:5-18](../../src/schedule.c#L5-L18) |

## 10. Bounded timing, resource and overhead model

### 10.1 Source-level bounded work

| Operation | Source-level bound / cost driver | What is not established | Evidence |
|---|---|---|---|
| Sensor init/publish/snapshot | Constant work; fixed-width comparisons/copy | Driver acquisition time, cache/FPU/interrupt interference | **OBSERVED_IMPLEMENTATION** — [sensor.c:3-50](../../src/sensor.c#L3-L50) |
| Ratio quantization/calibration apply | Constant number of integer operations; no floating point; calibration apply validates endpoints then converts input | Target WCET; negative-gain policy beyond endpoint validation | **OBSERVED_IMPLEMENTATION** — [sensor.c:59-82](../../src/sensor.c#L59-L82), [calibration.c:28-47](../../src/calibration.c#L28-L47) |
| Calibration encode/decode | Exactly 53 bytes; validate performs two endpoint conversions | External authorization/signature cost | **OBSERVED_IMPLEMENTATION** — [calibration.c:38-85](../../src/calibration.c#L38-L85) |
| Native sensor conversion | Scale `[-9,9]` bounds loop to at most 15 divide-side iterations or 3 multiply-side iterations | `sensor_sample_fetch`/`sensor_channel_get` driver timing | **OBSERVED_IMPLEMENTATION** — [sensor_sample.c:4-21](../../platform/zephyr/adapters/sensor_sample.c#L4-L21), [sensor_sample.c:33-37](../../platform/zephyr/adapters/sensor_sample.c#L33-L37) |
| Observation init/sync/barrier | At most four snapshots/changes per sync; next is constant-time ring lookup | Atomicity under unsynchronized mutation; consumer/export cost | **OBSERVED_IMPLEMENTATION** — [observations.c:6-42](../../src/observations.c#L6-L42) |
| Native observation publish/read | One zbus publication/listener copy and one message-queue operation; capacity four | Zbus listener context, priority, scheduling and native queue overhead | **OBSERVED_IMPLEMENTATION; APPROVED_ALLOCATION/OPEN_EXTERNAL — OPEN_EXTERNAL** — [observation_bus.c:6-26](../../platform/zephyr/adapters/observation_bus.c#L6-L26) |
| Health init | `O(n^2)` duplicate-ID checks, `n<=16` | Native call/report interference | **OBSERVED_IMPLEMENTATION** — [health.c:6-9](../../src/health.c#L6-L9) |
| Health report/check | `O(n)`, `n<=16` | Independent physical heartbeat and FTTI | **OBSERVED_IMPLEMENTATION** — [health.c:14-38](../../src/health.c#L14-L38) |
| Diagnostic record/read | `O(16)` identity scan; bounded inline copy | Event arrival rate, priority/debounce/aging cost | **OBSERVED_IMPLEMENTATION** — [diagnostics.c:7-25](../../src/diagnostics.c#L7-L25) |
| Diagnostic journal encode/decode | Fixed 1180 bytes; decode replays insertion checks, at most 16 records with pairwise duplicate scan | Storage write time/endurance and malicious-input analysis beyond CRC | **OBSERVED_IMPLEMENTATION** — [diag_store.c:32-56](../../src/diag_store.c#L32-L56) |
| Config load/stage/commit | At most two slot decodes/CRCs; one staged record up to 149 bytes | Native NVS latency/atomicity/wear | **OBSERVED_IMPLEMENTATION** — [config_store.c:13-58](../../src/config_store.c#L13-L58) |
| Migration | Bounded record sizes but mapper callback is arbitrary trusted code | Mapper WCET, stack, side effects and authorization cost | **OBSERVED_IMPLEMENTATION; APPROVED_ALLOCATION/OPEN_EXTERNAL — OPEN_EXTERNAL** — [config_store.c:61-74](../../src/config_store.c#L61-L74) |
| Power report/tick/cancel | Constant mask/time operations | Network/guest arrival bounds and physical response | **OBSERVED_IMPLEMENTATION** — [power.c:6-31](../../src/power.c#L6-L31) |
| Periodic poll/complete | Constant saturating arithmetic; at most one due release | Actual release jitter, CPU interference and full execution boundary | **OBSERVED_IMPLEMENTATION** — [schedule.c:8-28](../../src/schedule.c#L8-L28) |
| Traffic push/pop | One whole-frame copy, fixed rings, constant index work | `sizeof(zarc_frame)` target size, native queue overhead, starvation/deadlines | **OBSERVED_IMPLEMENTATION** — [traffic.c:2-21](../../src/traffic.c#L2-L21) |
| Runtime step/update | Batch validation `O(n^2)`, `n<=4`; health `O(n)`; up to `n` diagnostic inserts each `O(16)`; observation sync `O(n)` | Provider wait, full native call chain, scheduler/ISR/worker interference | **OBSERVED_IMPLEMENTATION** — [runtime.c:94-125](../../src/runtime.c#L94-L125), [runtime.c:68-89](../../src/runtime.c#L68-L89) |
| Native storage/device PM/watchdog | Provider calls may block/sleep; not bounded by portable code | Native WCET, hold-up, current, reset latency and physical durability | **OBSERVED_IMPLEMENTATION; APPROVED_ALLOCATION/OPEN_EXTERNAL — OPEN_EXTERNAL** — [device_pm.h:6-7](../../platform/zephyr/adapters/device_pm.h#L6-L7), [storage.h:7-8](../../platform/zephyr/adapters/storage.h#L7-L8) |

### 10.2 Proposed overhead accounting

**PROPOSED_DESIGN:** for each selected configuration, account separately for:

1. Source object arrays and encoded buffers in Section 7, without treating them as total RAM/flash.
2. Native alignment/padding, Zephyr queue/listener control blocks, NVS metadata, stack high-water, ISR/kernel/worker contexts and linker-reserved regions.
3. Per-sample and per-event CPU cost, diagnostic insertion/journal encoding cost, observation trace-on versus trace-off cost, and instrumentation overhead/uncertainty.
4. Worst-case arrivals, bursts, service/blocking, jitter, higher-priority interference, flash/device waits and queue occupancy by class.
5. Diagnostic/config/journal write rate, endurance, power hold-up, shutdown completion and recovery time.
6. Counter saturation/exhaustion and memory/queue high-water across the declared workload.

**OBSERVED_IMPLEMENTATION:** runtime `max_release_to_completion` uses the caller-supplied `now` at batch completion, not an independent measurement of the full native execution boundary; main performs observer work afterward ([runtime.c:115-116](../../src/runtime.c#L115-L116), [main.c:125-126](../../platform/zephyr/runtime/src/main.c#L125-L126)). **PROPOSED_DESIGN:** measure the declared release-to-completion boundary independently and report observed maxima as observations, never WCET.

**APPROVED_ALLOCATION/OPEN_EXTERNAL:** A04/A05 remain BLOCKED. No numeric WCET, CPU load, RAM/flash fit, energy, startup, wake, storage endurance or queue headroom is claimed here.

## 11. Verification mapping and missing cases

### 11.1 Existing candidate tests — source mapping only

| Existing test / registration | Candidate coverage visible in source | Important non-coverage | Evidence |
|---|---|---|---|
| `sensor_contract` | Init/boot/sequence/time/range/quality rejection, stale boundary, FAULT zeroing, signed ratio rounding/overflow | Physical sensors, all scales/fraction boundaries, concurrency, independent conversion agreement | **OBSERVED_IMPLEMENTATION test source; NOT RUN in this task** — [sensor_tests.c:5-49](../../tests/sensor_tests.c#L5-L49), [CMakeLists.txt:70-73](../../CMakeLists.txt#L70-L73) |
| `calibration_contract` | Golden 53-byte encoding, malformed version/length, apply/range/overflow, authorized stage/commit, simulated pre-commit interruption | Trusted authority, lifecycle activation, multiple sensors, physical interruption, anti-rollback | **OBSERVED_IMPLEMENTATION test source; NOT RUN in this task** — [calibration_tests.c:26-107](../../tests/calibration_tests.c#L26-L107) |
| `observation_contract` | Initial UNKNOWN barrier, event delivery, stale change, eight-event overwrite gap, boot mismatch | Four-current boundary, sequence exhaustion, atomic snapshot/event race, drop counters, catalog/visibility, independent local control | **OBSERVED_IMPLEMENTATION test source; NOT RUN in this task** — [observation_tests.c:4-30](../../tests/observation_tests.c#L4-L30) |
| `supervision_contract` | Alive/deadline/logical distinction, epoch/order rejection, coalescing, full/critical overflow, two-slot commit and corrupt-newer-slot fallback | Sixteen-entry boundary, saturation/exhaustion, debounce/aging/freeze-frame/enable/inhibit, physical watchdog reaction | **OBSERVED_IMPLEMENTATION test source; NOT RUN in this task** — [supervision_tests.c:6-43](../../tests/supervision_tests.c#L6-L43) |
| `config_migration_contract` | Unauthorized/no-context refusal, explicit map, stale-ticket conflict, idempotent commit, old-schema unavailable | Physical cut power, capacity/endurance, unsupported/default policy, malicious CRC-valid replay | **OBSERVED_IMPLEMENTATION test source; NOT RUN in this task** — [config_migration_tests.c:5-28](../../tests/config_migration_tests.c#L5-L28) |
| `diag_store_contract` | Full journal round trip, size/CRC corruption, retention/latch/rejected/occurrence preservation | Revision rollback/clone, malformed duplicate/count fuzz, physical persistence interruption | **OBSERVED_IMPLEMENTATION test source; NOT RUN in this task** — [diag_store_tests.c:5-22](../../tests/diag_store_tests.c#L5-L22) |
| `runtime_contract` | Startup/local gating, feedback completion, release, unhealthy diagnostic, skipped/missed metrics, stop | Observation-failure independence, storage-failure independence, actual timing, full resource measurement | **OBSERVED_IMPLEMENTATION test source; NOT RUN in this task** — [runtime_tests.c:4-31](../../tests/runtime_tests.c#L4-L31) |
| `coordination_contract` | Power authorization, epoch mismatch, timeout boundary, readiness loss, cancel and newer request | Vehicle/network mode matrix, wake reasons, rails/reset, electrical feedback, host independence | **OBSERVED_IMPLEMENTATION test source; NOT RUN in this task** — [coordination_tests.c:30-50](../../tests/coordination_tests.c#L30-L50) |
| `autonomy_contract` | Periodic phase/skip/miss/stale completion and core/bulk queue capacity/rejection | Schedule exhaustion/wrap, core starvation, cross-thread native behavior, timing budgets | **OBSERVED_IMPLEMENTATION test source; NOT RUN in this task** — [autonomy_tests.c:36-53](../../tests/autonomy_tests.c#L36-L53) |
| Native `test_zbus_observation_overflow` | Four queue entries, fifth overflow latch, reset recovery | Callback context/priority, simultaneous reset, high-water/timing, local control independence | **OBSERVED_IMPLEMENTATION test source; NOT RUN in this task** — [provider-tests/src/main.c:402-413](../../platform/zephyr/provider-tests/src/main.c#L402-L413) |
| Native `test_nvs_configuration_remount` | 298-byte staged/committed store remount and 1180-byte diagnostic remount | Physical interruption/endurance, NVS atomicity, power loss, rollback/authentication | **OBSERVED_IMPLEMENTATION test source; NOT RUN in this task** — [provider-tests/src/main.c:226-281](../../platform/zephyr/provider-tests/src/main.c#L226-L281) |
| Native `test_runtime_pm_balance` | Runtime PM usage balance and latched resume fault | Physical rails/reset/inrush/current/wake latency and fault recovery | **OBSERVED_IMPLEMENTATION test source; NOT RUN in this task** — [provider-tests/src/main.c:429-444](../../platform/zephyr/provider-tests/src/main.c#L429-L444) |
| Native `test_sensor_conversion_and_unavailable` | Signed conversion, overflow/fraction rejection, unavailable device publishes FAULT | Physical sensor classes, disconnected fixtures, driver timing, independent vectors | **OBSERVED_IMPLEMENTATION test source; NOT RUN in this task** — [provider-tests/src/main.c:448-467](../../platform/zephyr/provider-tests/src/main.c#L448-L467) |
| Native `test_watchdog_gated_feed` | No feed before health or at stale limit; feed after healthy report | Approved timeout/reset ownership, physical FTTI and independent reaction | **OBSERVED_IMPLEMENTATION test source; NOT RUN in this task** — [provider-tests/src/main.c:388-400](../../platform/zephyr/provider-tests/src/main.c#L388-L400) |

**APPROVED_ALLOCATION/OPEN_EXTERNAL:** existing candidate tests are not requirement acceptance. No host build, CTest, Twister, HIL or independent peer test was executed for this architecture-writing task. The canonical Z12 rows remain NOT RUN.

### 11.2 Explicit missing verification cases

| Area | Missing cases to specify and execute after admission | Evidence |
|---|---|---|
| C07 sensors | Physical analog/digital/encoder/environmental and disconnected fixtures; every supported scale; fractional normalization boundaries; saturation/rounding golden vectors agreed by independent consumer; driver timing and invalid-quality provenance | **PROPOSED_DESIGN; APPROVED_ALLOCATION/OPEN_EXTERNAL — physical/independent evidence OPEN** |
| C07 calibration | Negative gain and non-monotonic range policy; offset/product overflow; wire fuzz; wrong sensor/schema/revision; trusted authorization/provenance; multiple calibration identities; interrupted activation and recovery at actual lifecycle boundary | **PROPOSED_DESIGN** |
| C08 observations | All four current objects; eight-event exact boundary and multi-change sync; `UINT64_MAX` sequence; wrong boot/count; snapshot/event interleaving; catalog completeness and protected/unavailable views; desired/unit/timebase/uncertainty/build/config/correlation/drop fields | **PROPOSED_DESIGN** |
| C08 independence/overload | Observation sync, queue overflow, export failure and restart while local function runs; reconcile produced/coalesced/dropped/retained/transferred counts; measure control timing and observer overhead under approved workload | **PROPOSED_DESIGN** |
| C09 diagnostics | Code mapping, qualification/debounce, aging, freeze-frame, enable/storage transitions, inhibit combinations, occurrence/rejected saturation, crossed timestamp/generation, critical-latch reset, multi-service correlation and protected-data exclusion | **PROPOSED_DESIGN** |
| C10 persistence | Corrupt/full/equal-revision/unsupported-schema/default cases; interrupt every config/diag/update write phase; remount recovery; NVS atomicity/endurance/write-rate; missing power-loss notification; CRC-valid replay/clone and approved anti-rollback treatment | **PROPOSED_DESIGN; APPROVED_ALLOCATION/OPEN_EXTERNAL — physical/security evidence OPEN** |
| C06 supervision | Sixteen-entry boundary and duplicate IDs; optional/required combinations; completion-latch semantics; sequence gap/exhaustion; alive versus physical liveness; watchdog ownership/feed/reset and allocated FTTI | **PROPOSED_DESIGN; APPROVED_ALLOCATION/OPEN_EXTERNAL — physical timing OPEN** |
| C11 power/mode/network | Vehicle/network/guest state matrix; independent host restart; repeated/simultaneous wake reasons and network loss; request-ID exhaustion; bit 31/deadline boundaries; rail/reset sequencing, feedback loss, inrush, voltage/current/temperature and independent protection | **PROPOSED_DESIGN; APPROVED_ALLOCATION/OPEN_EXTERNAL — product/physical allocation OPEN** |
| Schedule/traffic | Near-`UINT64_MAX` init/release/deadline; counter saturation; no burst replay; sustained core traffic starving bulk; native cross-thread handoff, queue high-water and deadline/class policy | **PROPOSED_DESIGN** |
| Cross-component | Exact optional-enabled/minimal builds and linker exclusion; migration plus observation plus supervision during restart; resource/timing interference; actual intended/configured/built/deployed/observed identity reconciliation | **PROPOSED_DESIGN; APPROVED_ALLOCATION/OPEN_EXTERNAL — A02–A07 OPEN** |

### 11.3 Z12 IDs allocated to these components

| Component | Catalog-assigned Z12 IDs and canonical verification IDs | Current disposition | Evidence |
|---|---|---|---|
| C06 Health and supervision | `ZARC-RT-015/T-RT-015`; `ZARC-RT-016/T-RT-016`; `ZARC-ASR-028/T-ASR-028` | Requirements BASELINED; component realization OPEN; acceptance NOT RUN | **APPROVED_ALLOCATION/OPEN_EXTERNAL — Z12 APPROVED; realization OPEN** — [C06 catalog](../realization/component-catalog.json#L1369-L1441) |
| C07 Typed sensing and calibration | `ZARC-ADOPT-002/T-ADOPT-002`; `ZARC-ADOPT-005/T-ADOPT-005`; `ZARC-SVC-014/T-SVC-014`; `ZARC-SVC-021/T-SVC-021` | Requirements BASELINED; component realization OPEN; acceptance NOT RUN | **APPROVED_ALLOCATION/OPEN_EXTERNAL — Z12 APPROVED; realization OPEN** — [C07 catalog](../realization/component-catalog.json#L1444-L1536) |
| C08 Observation, catalog and correlation | `ZARC-SVC-008/T-SVC-008`; `ZARC-SVC-009/T-SVC-009`; `ZARC-SVC-028/T-SVC-028`; `ZARC-SVC-029/T-SVC-029`; `ZARC-CON-009/T-CON-009`; `ZARC-CON-015/T-CON-015`; `ZARC-CON-032/T-CON-032`; `ZARC-PL-024/T-PL-024`; `ZARC-ADOPT-046/T-ADOPT-046` | Requirements BASELINED; component realization OPEN; acceptance NOT RUN | **APPROVED_ALLOCATION/OPEN_EXTERNAL — Z12 APPROVED; realization OPEN** — [C08 catalog](../realization/component-catalog.json#L1539-L1715) |
| C09 Diagnostics | `ZARC-SVC-015/T-SVC-015`; `ZARC-SVC-016/T-SVC-016`; `ZARC-SVC-025/T-SVC-025`; `ZARC-SVC-026/T-SVC-026`; `ZARC-ADOPT-017/T-ADOPT-017`; `ZARC-ADOPT-018/T-ADOPT-018` | Requirements BASELINED; component realization OPEN; acceptance NOT RUN | **APPROVED_ALLOCATION/OPEN_EXTERNAL — Z12 APPROVED; realization OPEN** — [C09 catalog](../realization/component-catalog.json#L1718-L1842) |
| C10 Persistent data and migration | `ZARC-SVC-010/T-SVC-010`; `ZARC-SVC-027/T-SVC-027` | Requirements BASELINED; component realization OPEN; acceptance NOT RUN | **APPROVED_ALLOCATION/OPEN_EXTERNAL — Z12 APPROVED; realization OPEN** — [C10 catalog](../realization/component-catalog.json#L1845-L1900) |
| C11 Vehicle, network and power policy | `ZARC-SVC-018/T-SVC-018`; `ZARC-SVC-019/T-SVC-019`; `ZARC-SVC-023/T-SVC-023`; `ZARC-ADOPT-007/T-ADOPT-007`; `ZARC-ADOPT-008/T-ADOPT-008` | Requirements BASELINED; component realization OPEN; acceptance NOT RUN | **APPROVED_ALLOCATION/OPEN_EXTERNAL — Z12 APPROVED; realization OPEN** — [C11 catalog](../realization/component-catalog.json#L1903-L2010) |

**OBSERVED_IMPLEMENTATION:** the catalog assigns each ID one primary component while cross-component obligations remain interface/integration responsibilities. This table preserves those IDs; it creates no new requirement and closes no verification record.

## 12. Open implementation deltas and A01–A07 impact

### 12.1 Open implementation deltas

| Delta | Current observed fact | Proposed closure direction | Evidence |
|---|---|---|---|
| D03-01 Observation completeness | No desired, drop counters, config/build identity, unit/scale/calibration, timebase, uncertainty or visibility in `zarc_observation` | Versioned I03/P04 schema plus authorized catalog; preserve unknown/protected/unavailable distinctly | **OBSERVED_IMPLEMENTATION; PROPOSED_DESIGN** — [controller.h:23](../../include/zarc/controller.h#L23), [P04](../realization/reference-design.json#L393-L451) |
| D03-02 Observation/control coupling | Runtime startup/refresh/local/remote admission depend on observation sync | Function-specific dependency graph; isolate observation failure and prove independent local behavior | **OBSERVED_IMPLEMENTATION; PROPOSED_DESIGN** — [runtime.c:17-18](../../src/runtime.c#L17-L18), [runtime.c:89-95](../../src/runtime.c#L89-L95) |
| D03-03 Observation loss accounting | History gap and native overflow latch exist; no unified counters/reasons | Separate source/coalescing/history/transfer/export counters with saturation policy | **OBSERVED_IMPLEMENTATION; PROPOSED_DESIGN** — [observations.c:20-23](../../src/observations.c#L20-L23), [observation_bus.c:7-20](../../platform/zephyr/adapters/observation_bus.c#L7-L20) |
| D03-04 C07 runtime integration | Sensor/calibration APIs and native sensor adapter exist but are not in native runtime sources | Approved typed C04-to-C07-to-C02/C08 integration and lifecycle-owned calibration activation | **OBSERVED_IMPLEMENTATION; PROPOSED_DESIGN** — [runtime/CMakeLists.txt:20-26](../../platform/zephyr/runtime/CMakeLists.txt#L20-L26) |
| D03-05 Diagnostic event manager | Diagnostics provides bounded records/coalescing only | Add approved mapping, qualification/debounce, aging, freeze-frame, enable/storage and inhibit policy under C09 | **OBSERVED_IMPLEMENTATION; PROPOSED_DESIGN** — [diagnostics.h:10-20](../../include/zarc/diagnostics.h#L10-L20) |
| D03-06 Persistence trust/durability | CRC, byte snapshots and NVS readback; no authentication/anti-rollback or physical proof | Approved security/ freshness policy and target-specific interruption/endurance/hold-up evidence | **OBSERVED_IMPLEMENTATION; PROPOSED_DESIGN; OPEN_EXTERNAL** — [config_store.h:12-14](../../include/zarc/config_store.h#L12-L14), [diag_store.h:7-8](../../include/zarc/diag_store.h#L7-L8) |
| D03-07 Journal size truth | Actual formula is `28 + 16*72 = 1180`, not a native struct-size assumption | Preserve explicit codec and exact capacity; account provider overhead separately | **OBSERVED_IMPLEMENTATION** — [diag_store.h:4-6](../../include/zarc/diag_store.h#L4-L6) |
| D03-08 Power scope | Readiness aggregation and device runtime PM only | Product-owned vehicle/network/power policy plus external rail/reset/feedback/protection design | **OBSERVED_IMPLEMENTATION; PROPOSED_DESIGN; OPEN_EXTERNAL** — [power.h:8-9](../../include/zarc/power.h#L8-L9) |
| D03-09 Schedule timebase | Absolute `uint64_t` releases with sticky exhaustion; no universal API timebase/wrap policy | Declare clock/unit/synchronization/uncertainty and approved exhaustion/reinitialization policy per port | **OBSERVED_IMPLEMENTATION; PROPOSED_DESIGN** — [schedule.h:11-16](../../include/zarc/schedule.h#L11-L16) |
| D03-10 Optional-feature independence | Native runtime directly links observation/storage/device-PM facilities; maintenance precedes init | Resolve selected/disabled graph and prove minimal build plus independent local function | **OBSERVED_IMPLEMENTATION; PROPOSED_DESIGN** — [runtime/CMakeLists.txt:20-26](../../platform/zephyr/runtime/CMakeLists.txt#L20-L26), [main.c:110-118](../../platform/zephyr/runtime/src/main.c#L110-L118) |
| D03-11 Progress semantics | Runtime reports every cycle even when sample invalid; completion time uses supplied `now` | Define independent liveness/completion evidence and measure actual declared execution boundary | **OBSERVED_IMPLEMENTATION; PROPOSED_DESIGN** — [runtime.c:114-120](../../src/runtime.c#L114-L120), [runtime.c:115-116](../../src/runtime.c#L115-L116) |
| D03-12 Catalog/correlation/export | No runtime catalog or multi-endpoint correlation implementation in reviewed stream | Implement authorized local catalog, stable schema/provenance and selected bounded export/correlation | **OBSERVED_IMPLEMENTATION; PROPOSED_DESIGN** — [observations.h:16-19](../../include/zarc/observations.h#L16-L19), [I12](../realization/interface-catalog.json#L226-L241) |

### 12.2 A01–A07 impact

| Gate | Current status | WP03 impact / exit evidence | Evidence |
|---|---|---|---|
| A01 Agreement | OPEN | Accountable C07–C11 scope, affected-party interface agreement, named roles and independent reviewer where allocated | **APPROVED_ALLOCATION/OPEN_EXTERNAL — OPEN_EXTERNAL** — [LOGICAL-BASELINE.md:28](../realization/LOGICAL-BASELINE.md#mandatory-outstanding-gates) |
| A02 Native graph | BLOCKED | Resolve C07 adapter integration, optional storage/observation/PM dependencies, port compatibility, ownership and feature-off exclusion | **APPROVED_ALLOCATION/OPEN_EXTERNAL — OPEN_EXTERNAL** — [LOGICAL-BASELINE.md:29](../realization/LOGICAL-BASELINE.md#mandatory-outstanding-gates) |
| A03 Applicability | BLOCKED | Approve exact sensor/calibration/diagnostic/persistence/power/network selections and reviewed exclusions; candidate fixture facts are not product facts | **APPROVED_ALLOCATION/OPEN_EXTERNAL — OPEN_EXTERNAL** — [LOGICAL-BASELINE.md:30](../realization/LOGICAL-BASELINE.md#mandatory-outstanding-gates) |
| A04 Timing | BLOCKED | Inventory native runnables/callbacks/ISRs, remove or justify observation/provider blocking, approve workload and supported timing method including diagnostic/storage interference | **APPROVED_ALLOCATION/OPEN_EXTERNAL — OPEN_EXTERNAL** — [LOGICAL-BASELINE.md:31](../realization/LOGICAL-BASELINE.md#mandatory-outstanding-gates) |
| A05 Resources | BLOCKED | Approve and measure RAM/flash/stack/CPU/queue/startup/energy/endurance/headroom; reconcile fixed capacities with exact configuration | **APPROVED_ALLOCATION/OPEN_EXTERNAL — OPEN_EXTERNAL** — [LOGICAL-BASELINE.md:32](../realization/LOGICAL-BASELINE.md#mandatory-outstanding-gates) |
| A06 Lifecycle/authority/data | OPEN | Approve transition/fallback bounds, calibration activation authority, observation/access catalog, diagnostic retention/reset, persistence/shutdown and power/network policy | **APPROVED_ALLOCATION/OPEN_EXTERNAL — OPEN_EXTERNAL** — [LOGICAL-BASELINE.md:33](../realization/LOGICAL-BASELINE.md#mandatory-outstanding-gates) |
| A07 Verification | OPEN | Approve exact procedures, fixtures, expected results, evidence identity and reviewer independence for Section 11; candidate tests alone cannot close | **APPROVED_ALLOCATION/OPEN_EXTERNAL — OPEN_EXTERNAL** — [LOGICAL-BASELINE.md:34](../realization/LOGICAL-BASELINE.md#mandatory-outstanding-gates) |

### 12.3 Additional supporting interface handoffs

Primary I02/I03/I07 contracts are defined in this package. The remaining supporting allocations are bounded as follows.

| Interface | WP03 supporting obligation |
|---|---|
| I01 | C07 sensing/calibration and C09 diagnostics contribute typed values, quality and events to the C12/C02 intent/outcome path. They do not admit requests or directly create physical effects. |
| I05 | C10 persistence and C11 mode/power policy provide explicit eligibility, readiness and failure facts to C05. Transition deadlines and rollback receipts remain lifecycle-owner decisions; host or guest readiness does not confer controller authority. |
| I10 | C07/C08/C11 information may cross a selected C12–C14 provider with explicit buffer token, readiness, completion and backpressure. Transport health neither proves observation freshness nor removes observation/control coupling. |
| I11 | C07 calibration and C10/C11 storage, mode and power behavior require exact board, flash, clock, reset and power facts. Missing required HSI facts block the affected target allocation. |
| I14 | C08 visibility, C09 diagnostic operations and C10 maintenance access consume authenticated scope and decision provenance from C12/C17. Denied, expired or unknown identity yields no protected view, operation or data mutation. |
| I17 | C07–C11 publish typed ports, state schema, dependencies, runnable/resource declarations and provenance for C01/C21 package resolution. These declarations are not an approved ABI or authenticated supplier evidence. |

## 13. Mission, process and product scope

### 13.1 Mission drift gate for this design increment

| Mission dimension | Design-stage disposition | Evidence / remaining work |
|---|---|---|
| Open and vendor-neutral | PASS for design direction | **PROPOSED_DESIGN:** public portable C contracts and replaceable native providers; no proprietary dependency introduced. Independent package/peer evidence remains OPEN. |
| Deterministic and reliable | OPEN | **OBSERVED_IMPLEMENTATION:** bounded arrays/counters and explicit errors exist. **OPEN_EXTERNAL:** workload, WCET, interference, storage and power evidence absent. |
| Safety and cybersecurity | OPEN | **OBSERVED_IMPLEMENTATION:** CRC is not authentication/anti-rollback; power is not protection. **OPEN_EXTERNAL:** approved risk treatment, authority and independent evidence required. |
| Observable and accessible | OPEN | **OBSERVED_IMPLEMENTATION:** bounded snapshots/events/faults exist. **PROPOSED_DESIGN:** complete provenance, loss accounting, catalog and visibility; approval/verification OPEN. |
| Interoperable | OPEN | **PROPOSED_DESIGN:** versioned typed I02/I03/I07/I08/I09/I12 and explicit codecs. **OPEN_EXTERNAL:** selected independent peers and pinned formats absent. |
| Evolvable | OPEN | **OBSERVED_IMPLEMENTATION:** calibration/config/diag schemas and explicit migration exist. **OPEN_EXTERNAL:** supported transition matrix, activation/recovery and physical migration proof absent. |
| Architecture independence | OPEN | **PROPOSED_DESIGN:** native Zephyr providers and portable domain logic preserved. **OBSERVED_IMPLEMENTATION:** optional-feature separation incomplete; A02 BLOCKED. |
| Intelligent embedded readiness | PASS for scope fidelity | **PROPOSED_DESIGN:** no AI runtime, host, Ethernet or cloud dependency added; no direct physical authority. |
| Lifecycle economics | OPEN | **PROPOSED_DESIGN:** reuse of existing bounded units. **OPEN_EXTERNAL:** equivalent-scope cost, energy, maintenance and field evidence unmeasured. |
| Scope fidelity | PASS for this subordinate document | **PROPOSED_DESIGN:** C07–C11/C06 only; frozen requirements/architecture/realization unchanged; no new acceptance criteria. |

**PROPOSED_DESIGN:** overall mission gate for affected implementation/admission remains **OPEN**; unresolved applicable dimensions block admission. No safety, cybersecurity, reliability, qualification or cost waiver is inferred.

### 13.2 Process scope and review status

| Process / control | Application to this work package | Evidence |
|---|---|---|
| SWE.1 / SYS.3 | Preserve Z12 IDs and logical component/interface allocation; identify deltas without rewriting requirements | **PROPOSED_DESIGN** |
| SWE.2 / SWE.3 | Static/dynamic view, contracts, state/error behavior, ownership, timing/resource model and failure disposition | **PROPOSED_DESIGN** |
| SWE.4 / SWE.5 / SWE.6 / SYS.4 / SYS.5 | Map candidate tests and missing cases; execution and exact acceptance are subsequent and remain NOT RUN | **PROPOSED_DESIGN; APPROVED_ALLOCATION/OPEN_EXTERNAL — OPEN_EXTERNAL** |
| SUP.8 | Preserve baseline identities; WP03 authoring is limited to this subordinate file, with integrated gates recorded separately | **OBSERVED_IMPLEMENTATION; PROPOSED_DESIGN** |
| SUP.9 / SUP.10 | Record implementation deltas and gate impacts; no normative change or silent baseline override | **PROPOSED_DESIGN** |
| MAN.3 / MAN.5 | Identify dependencies, owners, open gates and risks; estimates/named assignees require accountable planning | **PROPOSED_DESIGN; OPEN_EXTERNAL** |
| SUP.1 / independent review | Review of this detailed design and required independence are not yet obtained | **APPROVED_ALLOCATION/OPEN_EXTERNAL — OPEN_EXTERNAL** |

### 13.3 Product/profile scope

**PROPOSED_DESIGN:** C07–C11 are selected local capabilities, not 28 mandatory runtime services. A standalone E configuration needs no host for authorized local observation; a C companion keeps producer epoch separate from link/session and host readiness; a Z configuration instantiates per-endpoint ownership and network/power policy without duplicating shared budgets implicitly; an I configuration separates RT-domain/guest readiness and physical authority. Every additional endpoint, link, guest or storage domain requires its own approved allocation.

**OBSERVED_IMPLEMENTATION:** the inspected companion fixture is `native_sim/native/64`, one virtual indicator, lab-local framed queue, virtual PM, zbus and NVS, with no physical UART/CAN/IPC selected in its manifest ([native-sim-companion.json:13-73](../../config/targets/native-sim-companion.json#L13-L73), [main.c:20-25](../../platform/zephyr/runtime/src/main.c#L20-L25), [provider_fixture.c:10-24](../../platform/zephyr/runtime/src/provider_fixture.c#L10-L24)). **APPROVED_ALLOCATION/OPEN_EXTERNAL:** it is not a physical target class, admitted product configuration, independent host, safety scope or proof of G1-C-LAB acceptance.

### 13.4 Architecture checks and next actionable work

**OBSERVED_IMPLEMENTATION:** `python -B docs/verify_baseline.py` passed 267 requirements, 5 findings, 101 applicability expressions and controlled identities. Repository-wide document, link and diagram counts change as the integrated detailed-design artifacts are added; final counts and verdicts belong to [ARCHITECTURE-COMPLETION.md](ARCHITECTURE-COMPLETION.md), not to pre-authoring snapshots. These checks do not execute product tests.

**PROPOSED_DESIGN:** next work is to resolve A01–A03 for an exact C07–C11 configuration, approve the missing I03/P04 and diagnostic/persistence/power contracts, remove or justify observation/control coupling, then execute A04–A07 timing, resource, fault-injection and independent integration evidence. No implementation or merge is authorized by this document alone.

### Isolated power and wake allocation declarations (SVC-023, ADOPT-008)

The [candidate topology checker](../../tools/wp01_graph.py) and [boundary tests](../../tests/wp01_graph_test.py) define declared simulator power prerequisites, deterministic dependency order and explicit valid-feedback/unavailable-no-effect policy. Each declared non-run sleep state must have at least one wake observation allocated to the same controller. Wake source identities and supported states are checked; unknown or invalid quality cannot be declared usable. Contradictions and missing coverage are rejected. No hardware configuration, power transition, physical actuation, electrical protection or network mode management is performed. Product-native state policy, real repeated/simultaneous wake events, current, latency, wiring, interrupted sequences and independent evidence remain OPEN. The topology record is not an admitted configuration or qualified power controller.

### Isolated diagnostic and network observation policy fixtures

The [SDK candidate contract](../../apps/sdk-template/README.md) includes synthetic event qualification and availability observation for SVC-025 and SVC-026. Two consecutive admitted valid fault observations qualify an event; disabled qualification or unusable quality resets qualification to unknown. Optional recording is independent of observed quality and event qualification. Required evidence counts valid faults regardless of enable/storage toggles and remains in memory through epoch restart; no persistent diagnostic storage is asserted. A fixed two-event mask reports inhibited on a fresh qualified selected event, unknown for unavailable/stale/pending selected observations, and available only for fresh enabled clear selected observations. Unselected events do not affect the result. Availability is an observation, not command or execution authorization.

For SVC-019 the same isolated fixture records reported per-network mode, ordered epoch/sequence and two synthetic wake-reason bits. Distinct repeated/simultaneous reasons are counted; duplicate and old reports are rejected; loss clears current reasons. A separate network context remains unchanged. The [shared selftest](../../apps/sdk-template/selftest.c) exercises these boundaries on host and native simulator builds. No network mode transition, persistent storage, diagnostic authority or physical effect occurs. Production policy, actual peer interoperability, function allocation and applicable independent evidence remain OPEN.

### Isolated storage shutdown disposition (SVC-027)

The [offline contract](../../tools/supplier_admission.py) and [regressions](../../tests/release_engineering_test.py) use a synthetic declared minimum hold-up interval, reserved time, maximum write duration and byte limit. A missing or future notification, elapsed time or exceeded allocation yields recovery-only. The last verified digest is a declared reference, not evidence that recovery succeeded; its absence remains unknown. Even an in-budget result only identifies bounded work for review. No storage operation, shutdown signal, rail feedback, electrical protection or measured hold-up is performed. Real timing, recovery under missing notification, physical power-loss and independent evidence remain OPEN.

### RF09 candidate diagnostic ordering policy

Retain the existing exact coalescing identity as the ordering scope. Within one identity, timestamp and generation must each be nondecreasing; either regression is refused without modifying the record or capacity-overflow counters. Equal timestamp with greater generation and equal generation with greater timestamp are allowed. A distinct identity, including a changed source or epoch, may have a lower timestamp; the journal is not a globally ordered event stream. A coalesced record retains latest coordinates rather than every occurrence. Imposing global timestamp order would conflate unrelated clocks and could reject a valid delayed report or a serialized journal ordered by insertion identity. No total ordering, cross-clock comparison or distinct-occurrence proof is inferred.

The [direct diagnostic journal regression](../../tests/diag_store_tests.c) covers separate identities, each coordinate regression, equal-coordinate progression, a new epoch, restored watermarks after encoding/decoding, and occurrence saturation. The source and serialization ABI are unchanged. This candidate policy is limited to the bounded journal; actual timebase provenance, distributed correlation, persistent durability and independent review remain OPEN.

### RF13 candidate observation reconciliation and history accounting

The [stream implementation](../../src/observations.c) preflights every current endpoint snapshot and the required sequence capacity before publishing any changes under its existing sole-owner contract. An unavailable endpoint, regressed generation or exhausted sequence invalidates the affected stream without committing a partial batch. Bounds on current count, retained count and head are checked before indexing. A fresh stream initialization resets its history and sequence; it is a new local barrier, not permission to silently reuse a consumer cursor. No thread-safety, physical action or timing guarantee is added.

For one uninterrupted stream initialization the cumulative number of overwritten history events is the published sequence minus retained event count. This is derived from existing fields, not a new public ABI or wire counter. It does not count producer coalescing, rejected samples, native transfer losses or per-consumer missed events. Readers behind the retained window receive a gap and must reconcile with a fresh barrier. [Direct regressions](../../tests/observation_tests.c) cover failed batch preflight, sequence exhaustion, malformed bounds, overwrite arithmetic and oldest retained cursor. Actual authorized counter export, separately measured transfer/source loss, stack and timing allocations, and independent verification remain OPEN.

### D11 simulated configuration interruption regression

The [configuration migration test successor](../../tests/config_migration_tests.c) executes the existing byte-array store with each possible incomplete write prefix to an initially uncommitted inactive slot. The previously committed benign record remains selected until the new commit succeeds. The test also checks the new payload and explicit refusal of a superseded schema. This strengthens the portable SVC-010 interruption and migration verification; it changes no storage implementation, security policy, update path or boot behavior. No physical flash ordering, endurance, timing, authentication or anti-rollback result is inferred. The architecture validator retains both historical test identities and pins the exact successor. D11 and physical/provider acceptance remain OPEN.
