<!--
Copyright (c) 2026 Susmith Manalil Radhakrishnan.
SPDX-License-Identifier: MIT
-->

# WP04 — Connectivity, Host Integration, and Data Policy Detailed Design

## 1. Authority, status, and source identity

| Item | Identity or disposition |
|---|---|
| Document | `docs/detailed-design/WP04-CONNECTIVITY-HOST.md` |
| Classification | Subordinate detailed design for C12, C13, C14, C16, C17, and C18 |
| Design state | `PROPOSED_DESIGN`; not implementation authority, configuration approval, or completed SWE.2 acceptance |
| Normative requirements authority | Z12 only: `docs/architecture/12-Requirements-Verification.csv` |
| Frozen requirements baseline | `requirements-v1.0.0`, commit `f0ba658a7eab25bd46f705deddf9e4dcb538dbbd` |
| Logical architecture baseline | `architecture-v1.0.0`, commit `0a43c27152f935461a81a45b8d492e35f2b7057c`; internal snapshot, not configuration approval |
| Inspected source worktree | Branch `fix/windows-checkout-eol-verification`; HEAD `0fde5ffbd35000ed9e1688b465a5f30c4bfbbbfd`; `architecture-v1.0.0-19-g0fde5ff` |
| Evidence method | Read-only source, catalog, requirements, test, and workflow inspection at the identity above |
| Execution evidence | No compiler, target execution, product timing measurement, or test run was performed for this document |
| Allocation state | A01 OPEN; A02–A05 BLOCKED; A06–A07 OPEN; all 267 baseline acceptance traces remain OPEN |

WP04 contributes this subordinate design to the integrated architecture package. No frozen file under `docs/architecture` or `docs/realization` was changed; source, test, workflow and validation integration is recorded separately in [ARCHITECTURE-COMPLETION.md](ARCHITECTURE-COMPLETION.md).

### 1.1 Evidence labels

- `OBSERVED_IMPLEMENTATION` — a fact directly established from the inspected source. It does not mean qualified, complete, safe, secure, or conformant on a product target.
- `PROPOSED_DESIGN` — a subordinate semantic, lifecycle, allocation, or verification proposal requiring review through the frozen authority process.
- `APPROVED_ALLOCATION` — an allocation already explicitly approved by the controlling baseline or a later authorized decision. This document does not create one.
- `OPEN_EXTERNAL` — a decision, configuration fact, external allocation, measurement, or qualification that is not established here. “Open” is not permission to infer a default.

The interface catalog labels every covered interface `design-v1` with its concrete ABI or schema pending configuration review. Therefore the field rules in Section 7 are `PROPOSED_DESIGN`, and their concrete identifiers, bounds, timing budgets, and target bindings are `OPEN_EXTERNAL`.

### 1.2 Scope and exclusions

In scope:

- C12 semantic contracts, typed admission, per-link sessions, retention, expiry, reconciliation, and outcome semantics.
- C13 native UART, TCP, CAN, and IPC candidate providers.
- C14 ZARC, SOME/IP/SDV, protobuf/gRPC, and AAOS candidate adaptations.
- C16 trusted host/guest integration and broker lifecycle.
- C17 identity, authorization, credential, and data-visibility policy.
- C18 scoped evidence/telemetry export and external fleet interaction.
- Interfaces I01, I03, I08, I09, I10, I12, and I14; reference patterns R01–R06 and R08.

Out of scope:

- Creating or changing requirements, frozen architecture, realization files, source code, build configuration, or protocol identifiers.
- Claiming automotive SPICE assessment, cybersecurity conformity, safety conformity, independent review, or commercial/product qualification.
- Selecting an OEM SOME/IP allocation, production TLS profile, physical network, fleet coordinator, credential-provisioning system, or product security architecture.
- Replacing SWE.4–SWE.6 and SYS.4–SYS.5 implementation and verification evidence.

## 2. Static component and trust-boundary view

### 2.1 Component allocation

| Component | WP04 responsibility | Observed realization | Design disposition |
|---|---|---|---|
| C12 | Versioned intent, per-link session, bounded admission/retention, expiry, duplicate/conflict handling, completion and unknown-outcome semantics | `connect`, `controller`, `runtime_wire`, `observations` | Partially observed; independent selected-link sessions remain open |
| C13 | Link capability, byte transport, readiness, ordering, failure, bounded buffers, lifecycle | Desktop loopback and Zephyr UART/TCP/CAN/IPC candidate adapters | Candidate bindings only; physical qualification open |
| C14 | ZARC wire codec and protocol/signal adaptation | ZARC frame codec; host SOME/IP mapping and SOME/IP lab bridge; protobuf service; AAOS mapping | Partial; MODE, persistent subscription, full diagnostics, and production stacks open |
| C16 | Broker-owned host link, guest admission, host lifecycle, SOME/IP/gRPC integration | mTLS broker, gateway, gRPC service, SOME/IP read-only fixture, AAOS mapping | Lab integration observed; production host/guest qualification open |
| C17 | Authenticated principal, scoped policy, credential lifecycle, data classification | Certificate-fingerprint policy and operation/object authorization in host code | Host-side policy observed; provisioning, revocation, key storage, and product policy open |
| C18 | Provenanced, bounded, authorized evidence and telemetry export | No fleet coordinator or production exporter | `PROPOSED_DESIGN` only; external coordinator and data policy open |

### 2.2 Trust-boundary static view

```mermaid
flowchart LR
    subgraph GUEST[Guest or engineering client]
      JSON[JSON guest]
      GRPC[gRPC guest]
      AAOS[AAOS property mapper]
    end
    subgraph HOST[Host trust domain]
      TLS[mTLS broker listener]
      GATEWAY[Serialized Gateway]
      POLICY[Certificate fingerprint policy]
      GRPCS[gRPC service]
      SOMEIP[SOME/IP read-only lab service]
    end
    subgraph DESKTOP[Desktop laboratory domain]
      LAB[LabBackend - private unauthenticated loopback]
      RUNTIME[Desktop controller runtime]
      DEVICE[Virtual effect device]
    end
    subgraph TARGET[Candidate target domain]
      CORE[Controller and observation owner]
      TRAFFIC[Core and bulk queues]
      UART[UART adapter]
      TCP[TCP adapter]
      CAN[CAN adapter]
      IPC[IPC adapter]
      PEER[External peer or processor]
    end

    JSON -->|mTLS; library-default TLS policy| TLS
    GRPC -->|mTLS; library-default TLS policy| GRPCS
    TLS --> GATEWAY
    GRPCS --> GATEWAY
    POLICY --> GATEWAY
    GATEWAY -->|IPv4 loopback TCP; no peer authentication| LAB
    LAB -->|ZARC little-endian frames| RUNTIME
    RUNTIME --> DEVICE
    SOMEIP -->|Loopback mTLS gRPC| GRPCS
    AAOS -. Not integrated to C11 or runtime wire .-> RUNTIME

    CORE --> TRAFFIC
    TRAFFIC --> UART
    TRAFFIC --> TCP
    TRAFFIC --> CAN
    TRAFFIC --> IPC
    UART --> PEER
    TCP --> PEER
    CAN --> PEER
    IPC --> PEER
```

### 2.3 Boundary rules

| Boundary | `OBSERVED_IMPLEMENTATION` | Required proposed rule | Open evidence |
|---|---|---|---|
| Guest to broker | TLS 1.3, server and client certificates, fingerprint lookup, object/operation scope | Authenticate peer before decoding principal scope; bind authorization to the presented certificate identity | Production trust roots, revocation, provisioning, cipher profile, hardware key storage |
| Broker to desktop controller | `LabBackend` uses private IPv4 loopback TCP without peer authentication | Keep lab-only; a product path must authenticate and integrity-protect the provider boundary | Physical network and broker-to-MCU security architecture |
| SOME/IP fixture to gRPC broker | Loopback gRPC with client certificate and policy identity | A SOME/IP consumer must not supply a stronger identity than the authenticated gRPC channel | SOME/IP discovery, transport, remote authentication, event subscription |
| Target runtime to native provider | UART/TCP/CAN/IPC have no ZARC-frame authentication or integrity check | Selected link must publish identity, failure, ordering, and security policy before remote writes | Physical peer, bus, reset, isolation, and qualification evidence |
| Runtime to fleet/export | No production exporter exists | Export only approved fields under authenticated scope, provenance, freshness, and bounded buffering | Fleet coordinator, schema, retention, privacy/security policy |
| Local control to host/link | Local API can operate without a remote session in principle | Local authority must not be revoked by host or link loss | Current observation-sync coupling described in Section 17 must be resolved |

## 3. Exact observed C ABI baseline

This section records source-level C interfaces. Native struct padding, alignment, `sizeof`, and `offsetof` are target/toolchain dependent and were not measured. Native structs are not an external binary wire ABI.

### 3.1 Connect types, constants, and numeric enums

`OBSERVED_IMPLEMENTATION`: [include/zarc/connect.h](../../include/zarc/connect.h#L6-L47).

```c
#define ZARC_CONNECT_MAJOR 1u
#define ZARC_CONNECT_MINOR 0u
#define ZARC_REQUEST_LIMIT 16u
#define ZARC_FRAME_HEADER 32u
#define ZARC_PAYLOAD_MAX 256u

typedef enum {
 ZARC_CONN_ACCEPTED,        /* 0 */
 ZARC_CONN_COMPLETED,       /* 1 */
 ZARC_CONN_DENIED,          /* 2 */
 ZARC_CONN_BUSY,            /* 3 */
 ZARC_CONN_CONFLICT,        /* 4 */
 ZARC_CONN_INVALID,         /* 5 */
 ZARC_CONN_EXPIRED,         /* 6 */
 ZARC_CONN_INCOMPATIBLE,    /* 7 */
 ZARC_CONN_UNAVAILABLE,     /* 8 */
 ZARC_CONN_UNKNOWN_OUTCOME  /* 9 */
} zarc_conn_status;

typedef enum {
 ZARC_OP_HELLO=1,
 ZARC_OP_CAPABILITIES,       /* 2 */
 ZARC_OP_SNAPSHOT,           /* 3 */
 ZARC_OP_DOMAIN,             /* 4 */
 ZARC_OP_MODE,               /* 5 */
 ZARC_OP_REQUEST_STATUS,     /* 6 */
 ZARC_OP_SUBSCRIBE,          /* 7 */
 ZARC_OP_HEALTH,            /* 8 */
 ZARC_OP_UPDATE_STATUS,      /* 9 */
 ZARC_OP_RESULT,            /* 10 */
 ZARC_OP_EVENT              /* 11 */
} zarc_operation;

typedef struct {
 uint64_t session, request_id;
 uint32_t domain, desired;
 uint8_t operation;
 uint64_t validity;
} zarc_intent;

typedef struct {
 zarc_intent intent;
 uint64_t principal, deadline;
 zarc_conn_status status;
} zarc_request_entry;

typedef struct {
 uint64_t boot, session, principal, last_tick, max_validity;
 size_t count;
 bool connected;
 zarc_request_entry entries[ZARC_REQUEST_LIMIT];
} zarc_link;

typedef struct {
 uint8_t operation;
 uint16_t length;
 uint64_t boot, session, request_id;
 uint8_t payload[ZARC_PAYLOAD_MAX];
} zarc_frame;

typedef struct {
 uint8_t bytes[ZARC_FRAME_HEADER+ZARC_PAYLOAD_MAX];
 size_t used;
 bool failed;
} zarc_stream;

typedef enum {
 ZARC_STREAM_MORE,   /* 0 */
 ZARC_STREAM_FRAME,  /* 1 */
 ZARC_STREAM_INVALID /* 2 */
} zarc_stream_status;

typedef struct {
 uint64_t boot, session, generation, sequence;
 uint32_t value;
 bool valid;
} zarc_snapshot_cache;
```

The requested `include/zarc/connect_stream.h` and `src/connect_stream.c` files do not exist at HEAD. The stream types and implementation are consolidated in `connect.h` and `connect.c`; this is an observed path delta, not a reason to create replacement files.

### 3.2 Connect function ABI

```c
bool zarc_link_init(zarc_link *, uint64_t boot, uint64_t max_validity, uint64_t now);
zarc_conn_status zarc_link_open(zarc_link *, uint64_t session, uint64_t verified_principal,
                               uint8_t major, uint8_t minor, uint64_t now);
void zarc_link_disconnect(zarc_link *);
zarc_conn_status zarc_link_admit(zarc_link *, const zarc_intent *, bool policy_allowed,
                                bool age_known, uint64_t transit_age, uint64_t now, bool *fresh);
zarc_conn_status zarc_link_result(zarc_link *, uint64_t session, uint8_t operation,
                                 uint64_t id, uint64_t now);
zarc_conn_status zarc_link_finish(zarc_link *, uint64_t session, uint8_t operation,
                                 uint64_t id, uint64_t now, bool feedback_confirmed);
bool zarc_link_tick(zarc_link *, uint64_t now);

bool zarc_frame_encode(const zarc_frame *, uint8_t *, size_t capacity, size_t *length);
bool zarc_frame_decode(const uint8_t *, size_t length, zarc_frame *);

zarc_stream_status zarc_stream_feed(zarc_stream *, const uint8_t *, size_t,
                                   size_t *consumed, zarc_frame *);

bool zarc_cache_snapshot(zarc_snapshot_cache *, uint64_t boot, uint64_t session,
                         uint64_t generation, uint64_t sequence, uint32_t value);
bool zarc_cache_event(zarc_snapshot_cache *, uint64_t boot, uint64_t session,
                      uint64_t generation, uint64_t sequence, uint32_t value);
void zarc_cache_invalidate(zarc_snapshot_cache *);
```

`zarc_link` is single-owner state. There are no internal locks and no cross-thread guarantee.

### 3.3 Exact 32-byte ZARC frame header

`OBSERVED_IMPLEMENTATION`: [src/connect.c](../../src/connect.c#L67-L102).

Every multi-byte integer is encoded and decoded little-endian. The 64-bit helpers repeatedly shift by `0, 8, 16, ... 56`; the 16-bit payload length uses bytes 6 and 7 in the same order.

| Offset | Width | Encoding and rule |
|---:|---:|---|
| 0 | 1 | ASCII `Z`, value `0x5A` |
| 1 | 1 | ASCII `R`, value `0x52` |
| 2 | 1 | Major version; decoder requires `1` |
| 3 | 1 | Minor version; decoder requires `0` |
| 4 | 1 | Operation; decoder requires numeric value 1 through 11 |
| 5 | 1 | Reserved; decoder requires `0` |
| 6 | 2 | Unsigned payload length, little-endian; 0 through 256 |
| 8 | 8 | Unsigned boot epoch, little-endian |
| 16 | 8 | Unsigned session identifier, little-endian |
| 24 | 8 | Unsigned request identifier, little-endian |
| 32 | `length` | Payload bytes |

Encoded frame size is exactly `32 + length`; the maximum is 288 bytes. The stream byte buffer is exactly `ZARC_FRAME_HEADER + ZARC_PAYLOAD_MAX = 288` source-defined bytes, before any native alignment or enclosing-structure overhead is considered.

The header contains no checksum, authentication tag, cryptographic integrity, link identifier, flags, or per-operation schema identifier. `boot`, `session`, and `request_id` are identity/correlation fields, not proof of authenticity. A product adaptation must provide trust outside this codec or evolve the external contract through controlled review.

### 3.4 Strict parsing and stream remainder behavior

| Case | Observed result |
|---|---|
| Encode with null frame/output/length, length greater than 256, or insufficient output capacity | `false`; no valid encoded frame |
| Decode with null input/output or fewer than 32 input bytes | `false` |
| Decode with bad magic, version, reserved byte, operation, or payload length | `false` |
| Decode with input length not exactly `32 + payload_length` | `false`; concatenated frames cannot be decoded in one call |
| Successful decode | A zero-initialized temporary is populated and copied to output only after all checks; bytes after the declared payload are not accepted |
| Partial frame fed to a zero-initialized stream | Bytes are buffered; `ZARC_STREAM_MORE`; `consumed` covers accepted bytes |
| One complete valid frame | `ZARC_STREAM_FRAME`; one frame returned; `used` resets; only bytes through that frame are consumed |
| Input containing one or more complete frames plus a remainder | Caller must preserve and feed the unconsumed remainder; later frames are not returned by the same call |
| Invalid header, declared total larger than the 288-byte buffer, inconsistent buffered length, or full buffer without a valid frame | Sticky `failed=true`; `ZARC_STREAM_INVALID` |
| Feed after sticky failure | Invalid; there is no resynchronization or automatic recovery |

Required caller pattern:

```c
size_t offset = 0;
while (offset < input_length) {
    size_t consumed = 0;
    zarc_frame frame;
    zarc_stream_status state = zarc_stream_feed(&stream, input + offset,
                                                input_length - offset,
                                                &consumed, &frame);
    if (consumed == 0 && state == ZARC_STREAM_MORE) break;
    offset += consumed;
    if (state == ZARC_STREAM_FRAME) {
        /* Dispatch exactly one frame. */
    } else if (state == ZARC_STREAM_INVALID) {
        /* Close/reset the stream; never attempt resynchronization. */
        break;
    }
}
```

The transport owner must retain partial-frame state across reads. A malformed stream must be closed and reinitialized under a new session/barrier policy.

### 3.5 Controller types and numeric enums

`OBSERVED_IMPLEMENTATION`: [include/zarc/controller.h](../../include/zarc/controller.h#L5-L46) and [include/zarc/domain.h](../../include/zarc/domain.h).

```c
#define ZARC_CONTROLLER_DOMAINS 4u

typedef enum {
 ZARC_QUALITY_UNKNOWN, /* 0 */
 ZARC_QUALITY_VALID,   /* 1 */
 ZARC_QUALITY_STALE,   /* 2 */
 ZARC_QUALITY_FAULT    /* 3 */
} zarc_quality;

typedef enum {
 ZARC_CANCEL_DENIED,    /* 0 */
 ZARC_CANCEL_UNKNOWN,   /* 1 */
 ZARC_CANCEL_TERMINAL,  /* 2 */
 ZARC_CANCEL_IN_FLIGHT, /* 3 */
 ZARC_CANCEL_REMOVED    /* 4 */
} zarc_cancel_status;

typedef struct {
 uint32_t id;
 uint64_t feedback_max_age;
} zarc_endpoint_config;

typedef struct {
 zarc_endpoint_config config;
 zarc_domain domain;
 uint64_t internal_id, source_sequence, source_tick,
          admitted_tick, request_id, session;
 bool observed, ready, correlated, effect_outstanding;
} zarc_endpoint;

typedef struct {
 zarc_link link;
 zarc_endpoint endpoints[ZARC_CONTROLLER_DOMAINS];
 size_t count;
 uint64_t last_tick;
} zarc_controller;

typedef struct {
 uint32_t id;
 zarc_value value;
 zarc_quality quality;
 uint64_t boot, generation, sample_tick, source_sequence;
 bool ready;
} zarc_observation;

typedef struct {
 uint32_t id;
 zarc_value desired;
 bool emitted;
 uint64_t boot, token, deadline;
} zarc_controller_effect;
```

Domain values are `ZARC_UNKNOWN=0`, `ZARC_OFF=1`, `ZARC_ON=2`, and `ZARC_FAULT=3`. Domain status values are not numerically interchangeable with connection status:

| Symbolic meaning | `zarc_conn_status` | `zarc_status` |
|---|---:|---:|
| Accepted | 0 | 0 |
| Completed | 1 | 1 |
| Denied | 2 | 2 |
| Busy | 3 | 3 |
| Conflict | 4 | 4 |
| Invalid | 5 | 6 |
| Unknown outcome | 9 | 5 |

All adaptation must map symbolically. Casting a domain status directly to a connection, SOME/IP, JSON, or protobuf status is a compatibility defect.

### 3.6 Controller function ABI

```c
bool zarc_controller_init(zarc_controller *, const zarc_endpoint_config *, size_t,
                          uint64_t boot, uint64_t max_validity, uint64_t now);
bool zarc_controller_ready(zarc_controller *, uint32_t id, bool ready);
bool zarc_controller_tick(zarc_controller *, uint64_t now);
zarc_conn_status zarc_controller_open(zarc_controller *, uint64_t session,
                                     uint64_t verified_principal,
                                     uint8_t major, uint8_t minor, uint64_t now);
zarc_conn_status zarc_controller_renew(zarc_controller *, uint64_t current_session,
                                      uint64_t principal, uint64_t now);
void zarc_controller_disconnect(zarc_controller *);
zarc_conn_status zarc_controller_request(zarc_controller *, const zarc_intent *,
                                        bool allowed, bool age_known, uint64_t age,
                                        uint64_t now, bool effect_slot_reserved,
                                        zarc_controller_effect *);
bool zarc_controller_effect_released(zarc_controller *,
                                    const zarc_controller_effect *, uint64_t now);
bool zarc_controller_feedback(zarc_controller *, uint32_t id, uint64_t boot,
                             uint64_t sequence, uint64_t sample_tick,
                             uint64_t now, zarc_value);
bool zarc_controller_snapshot(const zarc_controller *, uint32_t id,
                             zarc_observation *);
zarc_conn_status zarc_controller_local(zarc_controller *, uint32_t, zarc_value,
                                      bool, uint64_t, uint64_t, bool,
                                      zarc_controller_effect *);
zarc_cancel_status zarc_controller_cancel(zarc_controller *, uint32_t, uint64_t,
                                         uint64_t, bool, bool, uint64_t);
```

The controller embeds one `zarc_link` and at most four endpoints. Independent selected physical-link sessions required by `ZARC-CON-002` are not realized by this object layout. All controller state is single-owner; callers must serialize mutation, feedback, cancellation, and observation access.

### 3.7 Runtime-wire ABI and trust limitation

`OBSERVED_IMPLEMENTATION`: [include/zarc/runtime_wire.h](../../include/zarc/runtime_wire.h#L10-L16).

```c
typedef struct {
 uint64_t principal, age;
 bool age_known;
 void *context;
 bool (*allow)(void *, uint64_t principal, uint8_t operation, uint32_t endpoint);
} zarc_wire_peer;

bool zarc_runtime_dispatch(zarc_runtime *, const zarc_wire_peer *,
                          const zarc_frame *, uint64_t now, bool reserved,
                          zarc_frame *result, zarc_controller_effect *effect);
```

The codec does not authenticate a peer, establish `principal`, calculate `age`, establish a clock, or prove authorization scope. `principal`, `age_known`, `age`, and `allow` are trusted out-of-band C inputs. A caller that supplies a fabricated principal or falsely known age defeats the intended semantic boundary. The lab application hardcodes principal `1` and known age and is explicitly not a security reference.

`reserved` is also a trusted caller assertion that an effect slot has been reserved. Dispatch requires non-null runtime/peer/frame/result/effect, nonzero principal and callback, nonzero request ID, and payload length no greater than 256. It initializes `effect` to zero and `result` to a one-byte `ZARC_OP_RESULT` envelope. A `false` return provides no dispatchable response contract; transport must fail closed.

## 4. Observed dispatch and payload semantics

### 4.1 Common response envelope

Every successful dispatch returns a frame with:

- operation `ZARC_OP_RESULT` = 10;
- current controller boot and session;
- the request header's request ID echoed unchanged;
- payload byte 0 containing the numeric `zarc_conn_status`;
- additional payload fields only where specified below.

A decoded request must be authenticated and authorized by a trusted adapter before its frame is treated as intent. The wire frame itself carries no principal or age.

### 4.2 Operation and payload table

All listed payload integers are unsigned little-endian.

| Operation | Request rule | Completed response payload after status byte | Observed gap or qualification |
|---|---|---|---|
| HELLO, new session | Length 0; boot 0; session 0; nonzero request ID; allow HELLO with endpoint 0 | Status only, length 1 | Historical observation: version arguments hardcoded to 1.0; no client version or capability negotiation |
| HELLO, renewal | Length 0; current boot; nonzero current session; same principal; allow HELLO with endpoint 0 | Status only, length 1 | Requires no pending or outstanding effect; increments session through controller renewal |
| CAPABILITIES | Length 0; allow CAPABILITIES with endpoint 0 | `[status][count]`, then `count` records of `u32 capability + u8 ready`; length `2 + 5*count` | Per-endpoint inclusion tests `allow(SNAPSHOT, id)`, not a capability-specific scope |
| SNAPSHOT | `u32 capability`; allow SNAPSHOT for that ID | `value:u8, quality:u8, generation:u64`; length 11 | Barrier read; no sequence, sample tick, session payload, timebase, or uncertainty |
| DOMAIN | `u32 capability + u8 desired + u32 validity`; allow DOMAIN for that ID | Status only, length 1; effect is a separate C output | Remote command path only; reserved slot and provider owner are caller obligations |
| MODE | No handler | Invalid status only | `ZARC_OP_MODE` is declared but `runtime_wire` has no MODE handler or effect owner |
| REQUEST_STATUS, current session | `u64 request_id`; current boot/session/principal; allow for retained entry's domain | Status only, length 1 | Only DOMAIN entries are searched |
| REQUEST_STATUS, retired session | Length 8; current boot; nonzero older session; same current principal; nonzero ID; monotonic time; operation-wide allow | `UNKNOWN_OUTCOME` only, or `DENIED` | No retired capability/result disclosure |
| SUBSCRIBE | `u32 capability`; allow SUBSCRIBE for that ID | `sequence:u64, capability:u32, value:u8, quality:u8, ready:u8, generation:u64, sample_tick:u64, source_sequence:u64`; length 40 | Snapshot-style one-time barrier response; no subscription record or persistent push |
| HEALTH | `u32 capability`; allow HEALTH for that ID | `version:u8=1, id:u32, failures:u32, ready:u8, ownership:u8, sample_tick:u64, source_sequence:u64`; length 28 | Ownership bit 0 means pending, bit 1 means effect owned; health completion is not heartbeat |
| UPDATE_STATUS | Length 0; allow UPDATE_STATUS with endpoint 0 | `valid:u8=1, phase:u8, revision:u64, active_image:u64, active_version:u64, candidate_image:u64, candidate_version:u64, sample_tick:u64`; length 51 | Read-only decision status; no signature verifier, flash writer, or durable boot proof |
| EVENT | `u64 cursor`; current boot/session; allow EVENT with endpoint 0, then allow EVENT for event object | Same 40-byte observation layout as SUBSCRIBE | Cursor polling of observation events; no diagnostic-store transport and no server push |

`ZARC_OP_RESULT` = 10 is a response operation, not a client command. `ZARC_OP_EVENT` = 11 is a cursor query in the current dispatcher.

### 4.3 Runtime readiness and refresh

`zarc_runtime_remote_ready` is checked before HELLO and all other operations. It requires a running, non-suspended runtime with remote enabled, core/health composition admission, and optional remote-service admission. For connected operations the dispatcher checks exact boot, current session, and current principal, then calls `zarc_runtime_refresh` before exposing snapshots, events, or commands.

If refresh fails, dispatch returns `false`; the initialized output frame must not be sent as a successful result. This couples observation synchronization to remote command availability and is an explicit independence delta in Section 17.

### 4.4 Session, boot, capability, and admission semantics

- A new HELLO opens `current_session + 1` with the caller-supplied trusted principal and historically hardcoded version `(1,0)`. `UINT64_MAX` is unavailable and is never wrapped.
- Renewal is explicit HELLO with the current boot/session. It checks the current principal and all endpoint effect/pending state before replacing the link through a temporary object. A failed renewal leaves the existing link unchanged.
- Boot epoch is a producer-reset identity; session is a link-admission identity; principal is an authenticated identity reference; request ID is an intent identity. None substitutes for another.
- Capabilities enumerate only configured endpoints and only those passing the observed snapshot authorization filter. Enumeration does not prove physical readiness.
- Remote admission is permitted only for `ZARC_OP_DOMAIN`, with desired OFF or ON, a known age, an unexpired validity window, a free ledger slot, and a reserved effect slot. The endpoint must be ready and have no pending domain work or outstanding effect.
- Admission returns `ACCEPTED` and an emitted effect token. It does not wait for provider execution and does not mean the physical effect occurred.
- Duplicate retained intent returns its retained status without emitting another effect. The duplicate path does not require a newly reserved slot.

### 4.5 Observation, subscription, event, health, and update semantics

- `SUBSCRIBE` and `SNAPSHOT` use the same observation barrier. There is no persistent subscription object, event-group registration, delivery queue, or unsubscribe lifecycle.
- `EVENT` is cursor-based polling. The observation store retains eight globally sequenced changes. Full-ring overwrite causes an old cursor to report `GAP`, mapped to `UNKNOWN_OUTCOME`; `EMPTY` maps to `BUSY`.
- An unauthorized event is denied in place. It is not skipped and the cursor is not advanced.
- Observation quality is UNKNOWN until observed, FAULT for observed fault, STALE at `last_tick - sample_tick >= feedback_max_age`, otherwise VALID. Staleness is receiver-time based and is not a synchronized-clock claim.
- Health reports endpoint readiness, pending/effect ownership, and source freshness. The runtime health view ORs alive, deadline, and logical flags.
- Update status exposes a decision-model phase and image/revision identifiers. A trusted maintenance owner must supply the runtime publication `verified` Boolean; the wire service does not verify an image signature.
- Update freshness expires when age is greater than or equal to the configured maximum age.

## 5. Session, request, error, and effect state tables

### 5.1 Session and reconnect states

| State or event | Observed transition/result | Effect-ownership rule | Disposition |
|---|---|---|---|
| Initialized, disconnected | `zarc_link_init` requires nonzero boot and max validity; time reversal rejected | No remote authority | `OBSERVED_IMPLEMENTATION` |
| New session while disconnected | Nonzero boot/session/principal, exact 1.0, session greater than prior session | Accepted retained entries block open; other retained results are cleared on successful open | `OBSERVED_IMPLEMENTATION` |
| New session while connected | `CONFLICT`; existing session unchanged | No ledger loss | `OBSERVED_IMPLEMENTATION` |
| Disconnect | Clears `connected` only | Session and retained ledger remain; remote queries unavailable while disconnected | `OBSERVED_IMPLEMENTATION` |
| Explicit renewal | Same current principal, no pending/outstanding work, non-max session; temporary link then commit | Success discards old retention; old-session query becomes unknown | `OBSERVED_IMPLEMENTATION` |
| Ordinary reconnect after expiry | May clear retained unknown entries if no entry remains ACCEPTED | Source does not check unresolved provider effect ownership here | `OPEN_EXTERNAL` design delta; controller renewal is safer |
| Principal change without controlled renewal | Existing session is not implicitly rebound | Principal identity mismatch rejects dispatch | `PROPOSED_DESIGN`: require new authenticated session/barrier |
| Boot change | New producer epoch; old observations and request identity invalid | Old effect cannot be inferred from new boot | `PROPOSED_DESIGN`: invalidate link and require fresh snapshot |

### 5.2 Duplicate and conflicting intent

| Condition | Result | Freshness | Side effect |
|---|---|---|---|
| Same session, operation, and request ID with identical principal/domain/desired/validity | Retained status | `fresh=false` | No new effect emission |
| Same key with changed principal, domain, desired, or validity | `CONFLICT` | Not a fresh admission | Existing immutable intent unchanged |
| Same request ID in a different operation | Different ledger key | Not treated as the same request | `PROPOSED_DESIGN`: request IDs should be unique within a principal/session namespace |
| Duplicate after policy denial | `DENIED` before duplicate lookup | Not a fresh admission | No disclosure or state change |
| Duplicate after original expiry | Retained `UNKNOWN_OUTCOME`; age is not rechecked | Not a fresh admission | No replay and no new effect |
| Request ID zero, domain zero, validity zero, non-command operation, null input, or time reversal | `INVALID` | Not applicable | No state change |

The retained principal is compared with the link's current principal. Changed request-ID reuse is refused; identical reuse is idempotent only while retention survives.

### 5.3 Validity, expiry, and retention

| Boundary or event | Exact observed behavior | Required interpretation |
|---|---|---|
| Unknown age | `EXPIRED` for a new request | Caller must establish age; unknown mandatory freshness is not admissible |
| `age >= validity` | `EXPIRED` | Deadline window is bounded and exclusive at its end |
| `age = validity - 1` | One tick remains if `now + 1` does not overflow | Positive remaining validity only |
| `validity > max_validity` | `INVALID` | Configuration limit is not a product-approved bound |
| `now + remaining` overflow | `INVALID` | Unsigned arithmetic must not wrap |
| Time reversal | Invalid | Timebase must be monotonic for the owning context |
| Tick reaches `now >= deadline` | Accepted entry becomes `UNKNOWN_OUTCOME`; controller expiry clears pending and invalidates known state | Timeout never proves non-execution |
| Ledger count already 16 | `BUSY` | No eviction is performed by admission |
| Successful renewal/new session | Old retained results are retired | A retention capacity decision, not an outcome observation |
| Observation ring full | Oldest event overwritten; subsequent old cursor yields gap | No explicit overwrite counter exists |

### 5.4 Unknown outcome and reconnect

| Source of uncertainty | Observed mapping | Reconnect action | Prohibited inference |
|---|---|---|---|
| Deadline expires without confirmed feedback | `UNKNOWN_OUTCOME` | Keep effect ownership unresolved; use explicit renewal only after owner reconciliation | Do not report cancelled or not executed |
| Provider/link loss after acceptance | Backend invalidation and/or unavailable state; request/status paths return unknown where an effect may have occurred | Fresh session and fresh snapshot barrier | Do not automatically replay the old desired state |
| Accepted backend response lacks valid boot/session/request identity | Backend invalidated; owners and snapshot readiness cleared | Re-establish epoch and barrier | Do not disclose backend state or retain untraceable ownership |
| Broker process restart | Owner map is lost; old result is unknown; writes first require a fresh snapshot | Re-authenticate, HELLO/snapshot, establish new owner map | Do not infer that old work was cancelled |
| Retired session query | `UNKNOWN_OUTCOME` for same principal if authorized | Start a new request with fresh intent and validity | Do not reuse the retired request identity |
| Observation gap | `UNKNOWN_OUTCOME` on EVENT | Reconcile from a fresh authorized snapshot/barrier | Do not fabricate missing events |

### 5.5 Cancellation and effect ownership

| Condition | Observed result | State effect | Meaning |
|---|---|---|---|
| Not authorized | `ZARC_CANCEL_DENIED` | No change | Cancellation is scoped like control |
| Disconnected, wrong session, zero ID, invalid time, unknown endpoint, missing or mismatched entry | `ZARC_CANCEL_UNKNOWN` | No safe ownership claim | Caller cannot establish the target intent |
| Retained entry is not ACCEPTED | `ZARC_CANCEL_TERMINAL` | No change | No cancellable admission remains |
| ACCEPTED but correlation/pending identity is missing | `ZARC_CANCEL_UNKNOWN` | No change | Ownership is inconsistent |
| Effect already in flight and not proven removed | `ZARC_CANCEL_IN_FLIGHT` | Outstanding ownership remains | Cancellation request is not physical non-execution |
| Synchronized effect owner proves `removed_before_execution=true` | `ZARC_CANCEL_REMOVED` | Clears effect/pending ownership and sets ledger result unknown | Proves queue removal, not universal physical non-effect |
| Effect release with matching emitted boot/token/deadline/desired and monotonic time | `true`; ownership cleared | Second release fails | Release acknowledges ownership handback, not physical confirmation |
| Independent feedback matches desired state | Ledger becomes `COMPLETED` through reconciliation | Effect may then be released by its owner | Completion requires observation, not admission |

There is no remote cancellation operation in `runtime_wire`, protobuf, JSON broker, or SOME/IP fixtures. The C cancellation API is therefore an internal semantic primitive, not an end-to-end guest capability.

### 5.6 Feedback and completion

Feedback rejects wrong boot, zero or nonmonotonic source sequence, future sample tick, stale sample, invalid value, or time reversal. Feedback can update an observation but cannot confirm a command admitted after that sample. Fault feedback can fail pending work. Late feedback after expiry may improve observation state but cannot retroactively prove timely completion.

## 6. Host broker, TLS, and laboratory integration

### 6.1 Strict host JSON gateway

`OBSERVED_IMPLEMENTATION`: [host/zarc_host/broker.py](../../host/zarc_host/broker.py#L14-L176).

| Rule | Observed value or behavior |
|---|---|
| Maximum request bytes | 512, excluding the terminating newline |
| Maximum response bytes | 512; an oversized response becomes `{"status":"UNAVAILABLE"}` |
| Maximum retained owners | 16 |
| JSON policy | Nonempty; duplicate keys rejected; exact field sets; strict integer types; Boolean is not accepted as an integer |
| Supported commands | `snapshot`, `health`, `request`, `request_status`, `update_status` |
| Request desired values | 1 or 2 |
| Host request validity | 1 through 1000 |
| Downstream owner | One serialized gateway/backend owner; no automatic write retry |
| Snapshot barrier | A fresh successful authorized snapshot is required before writes |
| Owner key | `(boot, session, request_id)` mapped to `(principal.name, capability)` |
| Cross-principal result query | `UNKNOWN_OUTCOME` without backend disclosure |
| Transport exception on request/status | Backend invalidated and state cleared; `UNKNOWN_OUTCOME` |
| Transport exception on other commands | Backend invalidated; `UNAVAILABLE` |
| Owner conflict or seventeenth retained owner | Backend invalidated and state cleared because an effect may already have occurred |
| Restart | Owners and snapshot readiness lost; requests are never replayed; in-memory rate state resets |

The host's 1–1000 validity range is a strict lab/gateway rule, not the universal I01 validity allocation. The desktop controller's separate configured maximum is 5000. These values must not be silently merged into a product contract.

### 6.2 Certificate and authorization policy

`OBSERVED_IMPLEMENTATION`: [host/zarc_host/security.py](../../host/zarc_host/security.py#L13-L88).

- `Principal` is frozen and contains name, read/write capability sets, integer rate 1–100, and an update-read flag.
- Capability identifiers are exact integers 1 through `0xFFFFFFFF`.
- The policy accepts at most 64 lowercase SHA256 fingerprint entries.
- Rotated certificates may map to one name only when their principal policies are equal.
- Authorization uses registered object identity; dataclass equality with an unregistered forged principal is insufficient.
- Snapshot and health require read scope; request and request status require write scope; update status requires capability 0 plus `update_read`.
- Rate usage is shared by principal name across reconnects and certificate rotation, but is in memory and resets on process restart.

This is an observed host policy implementation, not an approved credential lifecycle or product data-classification scheme. Revocation, renewal, offline policy migration, secure provisioning, and hardware-backed key storage remain `OPEN_EXTERNAL`.

### 6.3 TLS behavior

- Server requires TLS 1.3 and a client certificate and loads a server chain/key plus CA trust store.
- Session tickets are disabled.
- Client performs normal server-hostname verification, requires TLS 1.3 minimum, and presents a client certificate.
- The JSON listener binds only to loopback and handles one guest at a time.
- Socket/request deadlines are two seconds; input is read bytewise through newline.
- Exactly one request is served per TLS session; the connection then closes.
- gRPC uses a single worker with at most one concurrent RPC, maximum send/receive message size 512, and a loopback secure bind.
- The gRPC service must replace, not run concurrently with, the JSON listener over the same backend.
- Multiple sequential gRPC RPCs may reuse one authenticated TLS channel, unlike the one-request JSON behavior.

TLS authenticates guest to broker and broker to guest. It does not authenticate the broker to the MCU, and the lab `LabBackend` path remains unauthenticated loopback. Library TLS settings are not an approved automotive cipher, certificate, or provisioning profile.

### 6.4 Lab backend and desktop loopback constraints

`OBSERVED_IMPLEMENTATION`: [host/zarc_host/lab_backend.py](../../host/zarc_host/lab_backend.py#L5-L176).

- `HEADER = struct.Struct("<2sBBBBHQQQ")`; the header is little-endian.
- Connection is private IPv4 `127.0.0.1` with a one-second connect timeout.
- The backend sends HELLO, discovers capabilities, requires RESULT responses, and validates request IDs and strict payload lengths/ranges.
- Request payload is `<IBI`; subscription is one 40-byte observation; event is cursor polling.
- `invalidate()` closes the socket and clears boot/session/request/capability state.
- No peer authentication, physical device, network qualification, or production recovery is claimed.

Desktop loopback binds and connects only to loopback over IPv4 TCP, uses a 200 ms send timeout, reads at most 4096 bytes, and uses monotonic milliseconds. The controller lab hardcodes principal 1 and known age, runs one runtime and one virtual device, delays effect completion by 200 ms, preserves stream remainders, and closes/disconnects on malformed frames or read failure. These are deterministic laboratory behaviors, not product security or timing evidence.

### 6.5 Candidate big-endian SOME/IP and SDV mappings

`OBSERVED_IMPLEMENTATION` mapping, `PROPOSED_DESIGN` allocation: [host/zarc_host/services.py](../../host/zarc_host/services.py#L10-L69), [host/someip/contract.hpp](../../host/someip/contract.hpp#L4-L10), [host/someip/service.cpp](../../host/someip/service.cpp), [host/someip/peer.cpp](../../host/someip/peer.cpp).

| Item | Observed mapping |
|---|---|
| Lab service/instance | Service `0x1234`; instance 1; explicitly not OEM allocations |
| Lab methods | Snapshot 1; health 3; major 1; minor 0 |
| Byte order | Big-endian for SOME/IP payload integers |
| Snapshot request | `>I` capability, 4 bytes |
| Snapshot completion | `>BBBQQ`: status, value, quality, boot, generation; 19 bytes |
| Request | `>IBI`: capability, desired, validity; 9 bytes |
| Python request completion | One status byte; admission identity is not exposed |
| C++ lab health completion | 43 bytes: status, id, failures, ready, ownership, sample tick, source sequence, boot, session |
| Availability | Service availability and observation quality are separate; only exact quality 1 can indicate physical availability |
| Local fixture | Unicast loopback endpoint 30501; routing manager is the service; service discovery disabled |

The C++ fixture is a read-only vsomeip-to-mTLS-gRPC bridge. It uses a try-lock, returns BUSY on concurrent ownership, applies a 900 ms gRPC deadline, and holds its owner mutex during the remote call. The Python `Service` explicitly states that it is not a SOME/IP transport or service-discovery stack. Event binding exists, but persistent event transport is not implemented. SOME/IP IDs, version, discovery, subscription, security, Ethernet behavior, and interoperability remain `OPEN_EXTERNAL`.

### 6.6 Candidate protobuf/gRPC mapping

`OBSERVED_IMPLEMENTATION`: [interfaces/zarc_service.proto](../../interfaces/zarc_service.proto#L2-L94) and [host/zarc_host/grpc_service.py](../../host/zarc_host/grpc_service.py#L14-L102).

| Contract element | Observed mapping |
|---|---|
| Package | `zarc.reference.v1` |
| Status | 0–9 in connection-status order |
| Indicator | 0–3: unknown, off, on, fault |
| Quality | 0–3: unknown, valid, stale, fault |
| Snapshot request | `uint32 capability = 1` |
| Intent | capability 1, Indicator desired 2, `uint32 validity_ms` 3 |
| Admission | optional status 1, request ID 2, boot 3, session 4 |
| Request status query | capability 1, request ID 2, boot 3, session 4 |
| Observation | status, value, quality, boot, generation |
| Health | status, capability, failures, ready, pending, effect-owned, sample tick, source sequence, boot, session |
| Update phase | 0–6 matching the C update model |
| Update status | phase, revision, active/candidate image and version, sample tick, boot, session |
| RPCs | GetUpdateStatus, GetRequestStatus, GetHealth, GetSnapshot, RequestState |

The service identifies the principal from exactly one presented X.509 PEM certificate converted to DER and looked up in policy. A guest cannot select a delegated identity. The schema has no persistent event stream, subscription, cancellation, HELLO/version negotiation, MODE/readiness, export, explicit timebase, synchronization epoch, or uncertainty fields. Unknown-field behavior, enum compatibility, cancellation/deadline behavior, and mixed-version policy are not golden-vector qualified.

### 6.7 AAOS candidate signal mapping

`OBSERVED_IMPLEMENTATION`: [host/zarc_host/aaos.py](../../host/zarc_host/aaos.py#L9-L52).

- Request property `0x11410A00`; report property `0x11410A01`.
- Request enum: ON 0, SHUTDOWN_PREPARE 1, CANCEL_SHUTDOWN 2, FINISHED 3.
- Report enum 1–10; terminal reports are DEEP_SLEEP_ENTRY, SHUTDOWN_START, and HIBERNATION_ENTRY.
- SHUTDOWN_POSTPONE parameter is bounded to 5000; nonterminal report parameters must be zero.
- A request/last-report transition matrix is enforced.
- SHUTDOWN_PREPARE requires an approved parameter in 1–7.

This is an Android 16 release-property mapping, not electrical control, C11 mode authority, guest readiness coordination, or a runtime-wire MODE implementation.

## 7. Native network and IPC provider contracts

`OBSERVED_IMPLEMENTATION` candidate bindings: [platform/zephyr/adapters/transport.h](../../platform/zephyr/adapters/transport.h#L1-L66), [uart.c](../../platform/zephyr/adapters/uart.c), [tcp.c](../../platform/zephyr/adapters/tcp.c), [can.c](../../platform/zephyr/adapters/can.c), [ipc.c](../../platform/zephyr/adapters/ipc.c), and [TRANSPORT.md](../../platform/zephyr/adapters/TRANSPORT.md).

There are no separate `uart.h`, `tcp.h`, `can.h`, or `ipc.h` files at HEAD; all declarations are consolidated in `transport.h`.

```c
#define ZARC_NATIVE_FRAME_MAX (ZARC_FRAME_HEADER + ZARC_PAYLOAD_MAX) /* 288 */
struct zarc_native_bytes {
 size_t len;
 uint8_t data[ZARC_NATIVE_FRAME_MAX];
};
```

| Provider | Observed contract and constraints | Unestablished product property |
|---|---|---|
| UART | Two 288-byte RX buffers, one 288-byte TX buffer; atomic TX/fault/RX/stop/ownership state; bounded callback copies to caller queue; overflow/fault latches; fixed 100000 µs send timeout; stop may return `-EINPROGRESS` until quiescence; state/buffers outlive registration/callbacks | Exclusive non-console async UART, framing CRC/escape/authentication, electrical timing, physical peer |
| TCP | Single-owner caller-polled IPv4 socket; positive finite timeout up to 2147483647 ms; nonblocking socket with poll; send one complete encoded frame; receive arbitrary bytes up to 288; ordinary timeout leaves socket/partial frame alive; transport error closes | TLS, authentication, PHY/interface selection, congestion/recovery policy, physical network |
| CAN | Native `can_frame` API, not the ZARC 32-byte codec; nonblocking send and asynchronous completion; RX queue overflow latches fault | Approved IDs/signal mapping, CAN FD/XL, safety communication, bus qualification |
| IPC | Accepts 32–288 bytes; copies into `zarc_native_bytes` queue; bound endpoint/no-fault requirement; local 288-byte send buffer and copying API; endpoint name/context live until deregistration and callback quiescence | Shared-memory coherency, reset isolation, target inter-core ownership, cache/DMA/IRQ record |

Provider tests use UART emulation at 115200 with loopback, native CAN loopback ID `0x123` and DLC 2, IPv4 TCP loopback, and an explicitly simulated backend through the real Zephyr IPC service frontend. Test queue depths are UART 8, CAN 4, and IPC 2; IPC's third receive latches fault. These are fixture capacities, not approved target budgets.

The Zephyr platform CMake selects connect/controller/observations/traffic but does not include `runtime_wire.c` in the retained native lab source list. A selected target integration must explicitly account for dispatch, transport ownership, and build inclusion.

## 8. Proposed semantic contracts and field rules

All contracts in this section are `PROPOSED_DESIGN`. Concrete identifiers, units, ranges, versions, capacities, and timing allocations are `OPEN_EXTERNAL` until approved configuration review.

### 8.1 Common field rules

1. Every externally meaningful value carries schema and contract version, object/resource identity, source identity, and validity/freshness semantics.
2. Boot epoch, physical-link ID, session ID, authenticated principal reference, request ID, and provider identity are distinct typed fields.
3. Unknown mandatory values are refused; an absent optional value is not silently converted to zero, OFF, valid, or authorized.
4. Type, unit, range, collection length, nesting depth, and maximum encoded size are checked before allocation or admission.
5. Admission, effect ownership, observed completion, cancellation, and unknown outcome are separate states.
6. A timeout or link loss never proves non-execution and never authorizes stale-intent replay.
7. Local eligibility/effect ownership remains independent of remote session and host availability.
8. External encodings use explicit byte order and fixed-width integer rules; native C structs are never the wire ABI.
9. Buffer ownership is explicit through completion or synchronized cancellation.
10. Authorization decisions carry verified identity provenance and policy version; a caller Boolean alone is not a product trust root.

### 8.2 I01 — versioned typed remote intent and outcome

| Field | Proposed type/rule |
|---|---|
| `schema_id`, `contract_major`, `contract_minor` | Stable semantic schema identity; incompatible major blocks writes; supported minor policy explicit |
| `link_id`, `provider_id`, `provider_version` | Physical route identity; not inferred from socket or process |
| `boot_epoch`, `session_id`, `request_id` | Separate nonzero identities; request ID immutable for retained intent |
| `principal_ref`, `authorization_ref` | Verified identity reference and scoped decision provenance; no guest-selected principal |
| `resource_id`, `operation` | Versioned object/operation pair; object eligibility remains locally owned |
| `value_type`, `value`, `unit`, `minimum`, `maximum` | Typed value and approved range; unknown mandatory fields refused |
| `validity_duration`, `timebase_id`, `transit_age`, `age_known`, `uncertainty` | Bounded receiver-relative validity with explicit clock provenance |
| `admission_status`, `admission_identity` | Accepted/refused/unknown plus boot/session/request/effect token as applicable |
| `outcome_status`, `observed_sequence`, `observed_time` | Admission is distinct from feedback-confirmed completion |
| `effect_token`, `effect_owner_ref` | Reserved before acceptance; ownership retained until release or synchronized cancellation |

Rules: reserve the effect slot before acceptance; do not wait for remote completion in R1; identical duplicate returns consistent retained outcome; changed reuse conflicts; expiry and loss produce unknown when execution is uncertain; never replay stale intent automatically.

### 8.3 I03 — read-only observation and reconciliation

| Field | Proposed type/rule |
|---|---|
| `object_id`, `schema_id`, `source_id` | Stable object, semantic schema, and producer identity |
| `build_id`, `configuration_id`, `unit_id` | Actual producing build/configuration/unit identity |
| `boot_epoch`, `generation`, `sequence` | Separate reset and observation ordering identities |
| `link_id`, `session_ref` | Delivery context, never a substitute for producer identity |
| `timebase_id`, `sync_epoch`, `sample_tick`, `receive_tick`, `transit_age`, `uncertainty` | Producer/receiver clock distinction and freshness provenance |
| `quality`, `state`, `value`, `unit` | Explicit quality and typed value; availability is not inferred from transport readiness alone |
| `visibility_ref`, `correlation_ref` | Scoped visibility and trace correlation without implying synchronized clocks |
| `drop_count`, `gap_marker`, `barrier_sequence` | Detectable loss and reconciliation barrier |

Rules: snapshot/event handover detects gaps; generation regression or boot/session change invalidates old observations; unauthorized objects are not silently skipped; a fresh snapshot is required after restart or gap; stale, fault, and unknown remain distinguishable.

### 8.4 I08 — scoped diagnostic event and evidence

| Field | Proposed type/rule |
|---|---|
| `diagnostic_schema`, `event_code`, `source_id`, `boot_epoch` | Versioned diagnostic identity independent of observation events |
| `sequence`, `sample_tick`, `receive_tick`, `timebase_id`, `uncertainty` | Ordering and freshness |
| `quality`, `severity`, `qualification_state`, `measurement_ref` | Diagnostic meaning and evidence quality |
| `enable_ref`, `storage_ref`, `retention_class`, `age` | Explicit enable/storage and aging policy |
| `counter_ids`, `freeze_frame_ref` | Bounded counters and protected contextual data |
| `principal_ref`, `scope_ref`, `session_id`, `request_id` | Scoped diagnostic request identity |
| `capacity`, `response_bound`, `cursor`, `gap_count` | Bounded response and detectable history loss |

Rules: current EVENT exposes only observation events, not the diagnostic store. A full I08 transport requires separately approved enable, storage, retention, freeze-frame, scope, and export rules. Diagnostic writes are effects and require their own authorization and ownership.

### 8.5 I09 — mode and guest readiness

| Field | Proposed type/rule |
|---|---|
| `mode_domain`, `requested_state`, `observed_state` | Separate mode request and observed authority |
| `required_guest_set`, `readiness_mask`, `readiness_evidence` | Guest requirements and evidence per domain |
| `request_id`, `boot_epoch`, `session_ref`, `principal_ref` | Correlation and authority |
| `deadline`, `timebase_id`, `wake_reason` | Bounded transition deadline and reason |
| `disposition`, `fallback_state`, `local_authority_ref` | Result and safe local fallback |

Rules: guest, controller, vehicle, and physical authority remain separate. A requested mode is not an observed mode. Current `ZARC_OP_MODE` has no dispatcher/effect owner; AAOS properties are not integrated mode authority. Positive MODE/readiness vectors are blocked until this contract and C11 interaction are approved.

### 8.6 I10 — provider/link capability and buffer ownership

| Field | Proposed type/rule |
|---|---|
| `link_id`, `provider_id`, `provider_version` | Physical and software provider identity |
| `ordering`, `delivery_semantics`, `maximum_bytes`, `maximum_frame_bytes` | Published capability, not inferred from a successful lab exchange |
| `readiness`, `lifecycle_state`, `failure_code` | Explicit provider state and failure mapping |
| `buffer_token`, `length`, `class`, `sequence`, `quality` | Buffer identity and core/bulk traffic metadata |
| `reservation_ref`, `queue_bound`, `deadline`, `timebase_id` | Reserved capacity and timing provenance |
| `completion_token`, `completion_status`, `cancellation_sync` | Ownership through completion or synchronized cancellation |

Rules: provider exposes bounded send/receive and lifecycle; queue rejection is explicit; buffers remain owned until completion or synchronized cancellation; maximum encoded size and collection bounds are checked before copy/allocation. Native adapters only partially realize completion-token and reservation semantics.

### 8.7 I12 — verification/measurement identity and export

| Field | Proposed type/rule |
|---|---|
| `object_id`, `requirement_id`, `measurement_id`, `schema_id` | Stable evidence identity |
| `unit_id`, `build_id`, `configuration_id`, `tool_version` | Actual measured artifact identity |
| `value`, `unit`, `method`, `uncertainty` | Typed measurement and method provenance |
| `scope_ref`, `visibility_ref`, `classification` | Product/customer/secret boundary |
| `sample_tick`, `freshness`, `retention` | Evidence freshness and retention policy |
| `verdict`, `reviewer_ref`, `evidence_ref` | Review result and traceable evidence |
| `export_batch_id`, `buffer_bound`, `drop_count` | Bounded, detectable export |

Rules: export only approved fields under authenticated scope; preserve provenance and freshness; bound buffering; do not treat a NOT RUN or OPEN cell as a pass. No production fleet exporter exists.

### 8.8 I14 — scoped authorization decision

| Field | Proposed type/rule |
|---|---|
| `principal_ref`, `identity_provider_ref`, `credential_ref` | Verified identity and credential provenance |
| `role_ref`, `object_id`, `operation` | Exact role/object/operation decision scope |
| `decision` | Allow, deny, or unresolved; unresolved never defaults to allow for writes |
| `policy_id`, `policy_version`, `decision_provenance` | Reviewable policy identity |
| `valid_from`, `valid_until`, `timebase_id` | Decision validity |
| `delegation_ref`, `delegation_scope` | Reviewed delegation only; no self-asserted principal |
| `rate_state_ref`, `audit_ref` | Rate accounting and decision audit |

Rules: deny outside allocation; C02 local eligibility remains independent; update read is a separate privilege; identity migration must not silently weaken policy; product credential lifecycle and hardware-backed storage remain open.

### 8.9 Reference patterns R01–R06 and R08

| Pattern | Proposed realization in WP04 | Concrete open allocation |
|---|---|---|
| R01 link capability/lifecycle | I10 provider identity, order/delivery, maximum bytes, reservations, readiness, completion token | Link IDs, provider versions, bounds, failure codes |
| R02 typed remote intent | I01 separate link/session, verified principal, schema, typed value/unit/range, validity/age | Supported operations, ranges, clock/timebase, compatibility policy |
| R03 snapshot/event stream | I03 object, boot, generation/sequence, link/session, timebase/sync/uncertainty, quality, correlation | Persistent subscription lifecycle, gap/drop policy, buffer bounds |
| R04 mode/readiness | I09 mode domain, requested/observed state, guest set, request/epoch, deadline, disposition | Mode authority, guest set, fallback, wake policy |
| R05 endpoint/traffic allocation | I10 plus I03 route/schema/class/sequence/quality/bandwidth/queue/deadline | Core/bulk budgets, fairness, deadline scheduling, arrival/service bounds |
| R06 processor-domain compatibility | Explicit domains, reset/boot/clock/memory/IRQ/DMA ownership, native backend, compatibility set, isolation | Target graph, ownership records, reset/isolation evidence |
| R08 scoped authorization | I14 verified principal/provider, role/object/operation, validity, policy version, allow/deny/unresolved | Production policy, provisioning, revocation, delegation, audit retention |

## 9. Ownership, concurrency, and buffer-lifetime matrix

| Object or buffer | Owner | Concurrent access rule | Lifetime and release rule | Observed limitation |
|---|---|---|---|---|
| `zarc_link` ledger | Controller/link owner | Serialize open, admit, tick, result, finish, disconnect | Runtime lifetime; retirement only under explicit session policy | Ordinary open does not check provider effect ownership |
| `zarc_controller` and endpoints | Single controller owner | No internal lock; serialize feedback, command, cancel, snapshot | Runtime lifetime | One embedded link, not independent selected links |
| `zarc_controller_effect` | Reserved provider/effect slot | One emitted owner; token matched on release | Until observed release or synchronized removed-before-execution handback | Release is not completion proof |
| `zarc_frame` request/result | Dispatch owner, then transport copy | No shared mutation during encode/decode/dispatch | Call duration; wire bytes copied into transport/provider buffer | Native struct ABI not qualified |
| `zarc_stream` partial bytes | One stream/session owner | One feeder/parser at a time | Until complete frame, invalid close, or session reset | Sticky failure; no resynchronization |
| `zarc_observation_stream` | Same single owner as controller | Synchronize under controller ownership | Runtime lifetime; boot/session invalidation | Eight-event ring; no overwrite counter |
| `zarc_traffic` core/bulk frames | Serialized C3 worker | Push/pop from one worker | Until pop/provider handback | Not a cross-thread queue API |
| UART RX/TX buffers | Registered UART adapter/ISR context | Atomic ownership flags; caller receives queue copies | Outlive registration and all callbacks; stop waits for quiescence | Stop may be asynchronous |
| TCP socket and receive bytes | Single caller-polled owner | No concurrent socket operations | Connect to close; partial frame survives ordinary timeout | No TLS or authentication |
| CAN frame/RX queue | CAN adapter and queue owner | Asynchronous completion; caller serializes | Frame until completion; queue overflow latches fault | Signal semantics not defined |
| IPC endpoint/context/name | Registered IPC adapter | Bound endpoint; callback-safe ownership | Until deregistration and callback quiescence | Target coherency/isolation unqualified |
| Broker owner map and rate state | Serialized Gateway | One downstream operation at a time | Process/epoch lifetime; cleared on invalidation/restart | Restart loses history and never replays |
| SOME/IP service owner | C++ fixture | Try-lock; concurrent request BUSY | Across one remote call | Mutex held during 900 ms remote call; lab only |
| gRPC channel identity | gRPC service worker | One worker, at most one concurrent RPC | Channel lifetime; sequential RPC reuse allowed | Not a production concurrency/timing allocation |
| Export buffer | Proposed export owner | Scoped producer/consumer handoff | Until sent, expired, or explicitly dropped with counter | No implementation or approved bound |

## 10. Observed capacities versus approved budgets

`OBSERVED_IMPLEMENTATION` values below are not `APPROVED_ALLOCATION` values.

| Capacity or bound | Observed source value | Approved product budget |
|---|---|---|
| ZARC payload | 256 bytes | `OPEN_EXTERNAL` |
| ZARC encoded frame | 32 + 256 = 288 bytes maximum | `OPEN_EXTERNAL`; target ABI overhead unmeasured |
| Stream byte buffer | 288 bytes plus native struct overhead | `OPEN_EXTERNAL` |
| Retained requests | 16 | `OPEN_EXTERNAL` |
| Controller endpoints | 4 | `OPEN_EXTERNAL` |
| Observation event ring | 8 | `OPEN_EXTERNAL` |
| Traffic queues | 4 core and 2 bulk frames | `OPEN_EXTERNAL` |
| Health entries | 16 | `OPEN_EXTERNAL` |
| Diagnostic records | 16 | `OPEN_EXTERNAL` |
| Host certificate entries | 64 | `OPEN_EXTERNAL` |
| Host JSON/gRPC maximum | 512 bytes | `OPEN_EXTERNAL` |
| Broker retained owners | 16 | `OPEN_EXTERNAL` |
| Host request validity | 1–1000 | `OPEN_EXTERNAL` |
| Lab controller max validity | 5000 | `OPEN_EXTERNAL` |
| UART buffers | Two RX and one TX, each 288 bytes | `OPEN_EXTERNAL` |
| UART send timeout | 100000 µs | `OPEN_EXTERNAL` |
| Provider-test queue depths | UART 8, CAN 4, IPC 2 | Test configuration only |
| SOME/IP deadline | 900 ms gRPC call | Lab fixture only |
| Desktop loopback | 200 ms send timeout, 4096-byte read maximum | Lab fixture only |

Only the G1-C-LAB profile inherits numerical reference thresholds: zero observed 10 ms deadline misses over its specified 24-hour physical workload, 100 ms nominal UART acceptance/refusal, at least 20 percent RAM and flash headroom separately, and strictly less than 80 percent nominal queue occupancy. These are reference thresholds, not current measurements and not universal bounds. No current target RAM, flash, stack, CPU, queue, energy, or timing budget is established by this document.

## 11. Dynamic sequences

### 11.1 Startup and barrier — observed lab path

1. Controller runtime initializes one boot epoch, controller, observation stream, health/diagnostics/update state, and loopback provider.
2. Authenticated guest establishes TLS to the broker; certificate identity resolves to policy.
3. Broker/lab backend establishes or reuses an unauthenticated loopback downstream session.
4. Client sends HELLO with zero boot/session; runtime opens `current_session + 1` only while remote-ready and authorized.
5. Client enumerates authorized capabilities and obtains a fresh snapshot.
6. Broker records its downstream epoch and snapshot readiness. Writes remain unavailable until this barrier succeeds.
7. Provider and observation readiness remain separate from service availability.

A target startup additionally requires approved boot/reset/clock/provider ownership and independent per-link session initialization; that target sequence is `OPEN_EXTERNAL`.

### 11.2 Scoped request and admission — observed lab path

1. Guest presents an authenticated certificate and a strict JSON or protobuf request.
2. Host policy checks principal identity, operation, object scope, rate, and update privilege as applicable.
3. Broker requires a fresh snapshot barrier and serializes the sole downstream owner.
4. Backend encodes a little-endian DOMAIN frame with capability, desired state, and validity.
5. Runtime dispatcher validates remote readiness, exact boot/session/principal, payload length, object authorization, age, validity, ledger capacity, endpoint readiness, and reserved effect slot.
6. Controller stages state, admits the immutable intent, emits an effect token, and commits only after all checks succeed.
7. Broker records `(boot, session, request_id)` ownership and returns admission identity/status.
8. No participant waits for physical completion before returning admission.

If any post-admission identity or transport step is uncertain, the result is unknown rather than an automatic retry.

### 11.3 Observed completion — observed lab path

1. The effect owner/provider applies the desired state asynchronously.
2. Independent feedback supplies endpoint ID, boot, source sequence, sample tick, and observed value.
3. Controller rejects invalid/stale/pre-admission feedback and updates observation quality.
4. Observation synchronization appends a changed observation to the bounded global event sequence.
5. Reconciliation marks correlated admitted work COMPLETED only when feedback confirms the desired state.
6. Effect ownership is released exactly once through token-matched handback.
7. Authorized snapshot/event polling observes completion. The current broker does not push a persistent completion subscription.

Admission, provider send, and heartbeat are not substitutes for step 5.

### 11.4 Loss and unknown outcome — observed lab path

1. Request is accepted and an effect may be in flight.
2. Link/backend response is lost, transport fails, deadline expires, or accepted identity is malformed.
3. Broker invalidates the backend and clears owners/snapshot readiness; request/status uncertainty maps to UNKNOWN_OUTCOME.
4. Controller may still apply and independently observe the effect. That later observation does not repair a lost broker ownership record.
5. Reconnect requires a new authenticated session and fresh snapshot barrier.
6. The old request is never replayed. A new desired-state request requires new intent, validity, authorization, and effect ownership.

### 11.5 Restart and barrier — observed and proposed

1. Broker restart creates an empty owner map and rate state. Old request identity returns UNKNOWN_OUTCOME.
2. Controller restart changes boot epoch and invalidates old observation/session assumptions.
3. Client reauthenticates, performs HELLO, enumerates capabilities, and obtains a fresh snapshot.
4. Writes are enabled only after the new epoch and snapshot barrier are established.
5. Proposed product recovery must additionally reconcile unresolved effect ownership and persistent local state before admitting remote intent.

No restart sequence may infer cancellation or completion from missing process memory.

### 11.6 Authorized diagnostics and export — proposed

1. Authenticated principal requests a scoped diagnostic object or evidence/export batch.
2. Policy evaluates principal, role, object, operation, classification, policy version, and validity.
3. Producer checks diagnostic enable/storage/retention and freshness; export producer checks I12 provenance and approved field set.
4. Bounded response/export buffer is reserved; protected fields and unauthorized objects are excluded without disclosing their existence.
5. Cursor/gap/drop counters make loss visible; stale or mixed-version evidence is labeled or refused.
6. Buffer ownership is released after delivery, expiry, or explicit drop.
7. External fleet coordinator may request approved pause/recovery; no embedded cloud dependency is introduced.

Current EVENT is observation polling only. Current code has no production diagnostic wire service or fleet exporter; this sequence is not observed end to end.

### 11.7 Guest readiness — proposed

1. Vehicle/mode authority declares a mode domain, desired state, required guest set, deadline, and fallback.
2. Each guest supplies readiness evidence through an approved adapter; AAOS property mapping alone is insufficient.
3. Coordinator evaluates readiness mask and local controller eligibility without granting guest physical authority.
4. Deadline expiry or missing evidence produces an explicit disposition and approved fallback.
5. Controller observes mode/effect state independently; requested and observed states remain separate.
6. Wake reason, epoch, and decision provenance are retained for scoped diagnostics.

No MODE dispatcher, guest readiness coordinator, or C11 integration is present. This sequence is blocked pending I09/R04 allocation.

## 12. Traffic, backpressure, and timing model

### 12.1 Observed traffic behavior

`zarc_traffic` contains four core and two bulk native frame slots. Push copies a complete frame and rejects immediately when the selected queue is full, incrementing a saturating rejection counter. Pop always selects core when any core frame exists; bulk can starve. The caller supplies the core Boolean; `traffic.c` does not classify operations. There is no blocking, deadline scheduling, buffer borrowing, provider completion token, or cross-class reservation policy.

### 12.2 Proposed backpressure rules

- Reserve core capacity independently; bulk must not consume core slots.
- Classify operations by approved deadline/importance rather than caller convenience alone.
- Admission performs bounded decode, authorization, validation, slot reservation, and nonblocking enqueue only.
- Full queue yields explicit BUSY/rejection with counter increment; no silent overwrite of admitted work.
- Observation/event overflow yields a detectable gap and requires snapshot reconciliation.
- Bulk requires an approved fairness/aging policy so sustained core load cannot starve it indefinitely.
- A provider buffer remains owned until completion or synchronized cancellation.
- Response-time analysis includes higher-priority interference, blocking, jitter, ISR/DMA/bus/cache/flash effects where applicable.

### 12.3 Timing equations and required inputs

For an R1 admission:

`T_admission <= T_decode + T_authorize + T_validate + T_reserve + T_enqueue`

Remote completion is excluded from `T_admission`. For observed completion:

`T_completion_observed = T_sample_queue + T_effect_owner + T_provider_execute + T_feedback_queue + T_observation_sync + T_authorized_delivery`

Each term requires an approved workload, timebase, interference model, and measured or analytically bounded value. None is numerically allocated here.

For queue sizing, the approved analysis must state arrival rate, burst length, service distribution, deadline, and interference. A candidate utilization check is `rho = lambda / (mu * slots)`; a deterministic burst bound may be expressed as `required_slots >= lambda * burst_duration + max(0, lambda - mu) * recovery_duration`. These are analysis templates, not approved formulas or budgets. Core and bulk require separate calculations and explicit reserved capacity.

The companion admission notes that a synchronous 4 ms sample exchange plus 4 ms effect exchange can consume an entire candidate 8 ms deadline. That demonstrates why blocking remote exchange cannot be hidden inside control admission. It does not establish target timing capability.

## 13. Security, failure, and fallback matrix

| Threat or failure | Observed behavior | Proposed fallback/containment | Evidence status |
|---|---|---|---|
| Unauthenticated guest | TLS/client-certificate and policy rejection | Fail closed; no principal scope | Lab mTLS tests exist; production trust open |
| Forged equal principal | Registered-object identity lookup rejects it | Never authorize by value equality alone | Host policy test exists |
| Wrong object/operation | DENIED without backend disclosure | Local eligibility remains authoritative | C and host tests exist |
| Unknown or stale age | New intent EXPIRED | Require trusted timebase and uncertainty | Codec trusts caller; target integration open |
| Malformed/oversized frame or JSON | Strict rejection; stream sticky failure or JSON parse error | Close/reset session; fresh barrier | Boundary vectors incomplete |
| Certificate rotation | Same name allowed only with equal policy | Preserve policy/rate identity; audit rotation | Unit behavior observed; lifecycle open |
| Revocation/compromised key | No production revocation implementation | Approved revocation and emergency deny policy required | `OPEN_EXTERNAL` |
| Broker-to-MCU interception | Lab path unauthenticated loopback | Do not expose lab backend; product link needs authentication/integrity | `OPEN_EXTERNAL` |
| Lost response after possible effect | UNKNOWN_OUTCOME and backend invalidation | No replay; reconcile through fresh observation/session | Loopback/restart tests exist |
| Broker restart | Owners/rate state lost; no replay | Fresh authentication, HELLO, snapshot barrier | Host test exists |
| Controller restart/boot change | Old identities invalid | New boot/session and fresh snapshot | Partial unit coverage; target restart open |
| Observation gap/overwrite | EVENT unknown; snapshot reconciliation | Drop/gap counter and scoped barrier | Eight-entry gap test exists |
| Provider queue overflow | UART/CAN/IPC fault latch; traffic rejection counter | Fail closed; explicit readiness/failure; no silent loss | Emulator/native tests partial |
| Core starvation of bulk | Strict core priority can starve bulk | Approved aging/fairness with core reservation | Current gap; no fairness test |
| Stale update status | Runtime update freshness expiry | Report unavailable; require trusted maintenance verification | Unit test exists; durable security open |
| Unauthorized diagnostics/export | No production service | Scope/classification/provenance checks before export | Proposed only |
| Cross-customer/secret export | No production exporter | Deny by policy and field classification; bounded audit | `OPEN_EXTERNAL` |
| SOME/IP identity escalation | Fixture uses read-only gRPC principal | Bind SOME/IP client to authenticated delegated scope | Production delegation open |
| Local control during host loss | Local API exists but observation-sync coupling remains | Decouple observation failure from local eligibility/effect path | Design delta open |

## 14. Existing tests and missing verification vectors

### 14.1 Existing inspected tests

| Test source | Observed coverage |
|---|---|
| [tests/connect_tests.c](../../tests/connect_tests.c) | Version mismatch, denial, unknown age, duplicate/conflict, independent link objects, busy reconnect, old-session unknown, 16-entry exhaustion, exact decode/truncation, stream remainder, malformed length, cache gap, repeated retention saturation |
| [tests/controller_tests.c](../../tests/controller_tests.c) | Denial/busy no state change, invalid domains, reservation, duplicate no re-emission, per-endpoint concurrency, local feedback after disconnect, release idempotence, reconnect, stale pre-admission feedback, stale quality |
| [tests/runtime_wire_tests.c](../../tests/runtime_wire_tests.c) | HELLO, capability filtering, denied/expired/wrong-principal commands, accepted effect, busy renewal, release, observed completion, status query, snapshot/health/update scopes, update freshness, renewal, old-session unknown, time reversal, disconnect |
| [tests/autonomy_tests.c](../../tests/autonomy_tests.c) | Local operation without link, cancellation states, removed-before-execution unknown, schedule boundaries, core priority, bulk capacity/rejection |
| [tests/observation_tests.c](../../tests/observation_tests.c) | Barrier, stale transition, eight-entry overwrite gap, boot mismatch |
| [tests/contract_tests.c](../../tests/contract_tests.c) | Domain duplicate/conflict/busy, expiry, late feedback, fault |
| [tests/runtime_multi_tests.c](../../tests/runtime_multi_tests.c) | Multi-endpoint isolation, suspend refusal with outstanding work, fresh samples after resume, lifecycle |
| [tests/runtime_extension_tests.c](../../tests/runtime_extension_tests.c) | Optional remote-service lifecycle gating while local operation remains available |
| [tests/loopback_test.py](../../tests/loopback_test.py) | Independent desktop processes; broker exit after acceptance; controller completion independent of broker; deterministic repeated scenario |
| [tests/host/policy_test.py](../../tests/host/policy_test.py) | Strict immutable policy, forged equal principal, certificate capacity, rate limits, retained ownership, malformed accepted identity, restart barrier, strict JSON |
| [tests/host/tls_integration_test.py](../../tests/host/tls_integration_test.py) | Real ephemeral mTLS, read/write denial, independent observation, unknown/no-client-certificate rejection |
| [tests/host/grpc_integration_test.py](../../tests/host/grpc_integration_test.py) | Generated gRPC client, mTLS, scope, health/snapshot, admission/status, observed completion, unknown changed session, unauthorized channels |
| [tests/host/session_renewal_test.py](../../tests/host/session_renewal_test.py) | Real loopback 16-request saturation, busy renewal, completed retention, explicit retirement, old result unknown, snapshot-style subscribe |
| [tests/host/mapping_test.py](../../tests/host/mapping_test.py) | AAOS transitions, SDV/SOME-IP big-endian mapping, invalid arguments, availability/quality separation |
| [tests/host/someip_integration_test.py](../../tests/host/someip_integration_test.py) | COVESA local routing, generated gRPC, broker/controller integration; no Ethernet, remote-auth, or SD multicast claim |
| [platform/zephyr/provider-tests/src/main.c](../../platform/zephyr/provider-tests/src/main.c) | TCP fragmentation/timeouts/reset, UART emulation/stop, CAN loopback, IPC frontend/overflow/rebind, plus selected storage/watchdog/zbus/PM/sensor fixtures |

CMake registers the principal C and host tests. `.github/workflows/grpc.yml` generates protobuf code and runs gRPC integration; `.github/workflows/someip.yml` builds COVESA vsomeip 3.5.11 and runs the SOME/IP fixture. Test presence is not execution evidence for this document.

### 14.2 Missing positive, negative, authorization, boundary, and compatibility vectors

| Category | Required vector set |
|---|---|
| Golden wire | Exact 32-byte header bytes; every operation payload; zero, 255, 256, and 257-byte payload boundaries; maximum 288-byte frame; one-byte-over-limit rejection |
| Parser | Every invalid magic/version/opcode/reserved/length field; truncation at every header boundary; concatenated frames; arbitrary chunking; remainder retention; sticky failure; no resynchronization |
| Enum compatibility | Symbolic mapping across connection, domain, protobuf, JSON, and SOME/IP; reject raw numeric conflation; unknown enum handling |
| Time boundaries | `UINT64_MAX` session/deadline/tick overflow; exact `age=validity-1`, `age=validity`, `now=deadline`; time reversal; unknown age; max validity |
| Retention | Sixteenth versus seventeenth request; duplicate after expiry; changed duplicate intent; cross-principal query; owner conflict; terminal immutability |
| Reconnect/effect | Ordinary reconnect after expiry with unresolved effect ownership; independent physical-link sessions; explicit renewal atomicity; boot change with old effect |
| MODE/readiness | Current absent-handler refusal; future positive/negative mode, readiness mask, deadline, wake, and fallback vectors only after approval |
| Subscription | Current SUBSCRIBE snapshot semantics; no future event without polling; persistent subscription lifecycle only if later implemented |
| Cancellation | Unauthorized, unknown, terminal, in-flight, synchronized removal, physical-effect uncertainty, double release; remote cancellation only after an approved wire contract |
| Broker lifecycle | Restart owner loss, no replay, fresh snapshot barrier, lost accepted response, malformed accepted identity, response-size boundary, rate-window reset/boundary |
| TLS/policy | TLS 1.3 negative cases, certificate rotation equality, revocation, policy migration, duplicate identity, unknown certificate, one-request-per-TLS-session behavior, gRPC channel reuse |
| SOME/IP | Service/instance/method/version mismatch, big-endian golden vectors, availability withdrawal/restart, event behavior; discovery/subscription only when implemented |
| gRPC | Unknown fields/enums, message limits, cancellation/deadline, mixed versions, authenticated channel reuse, optional status presence |
| Providers | Physical peer, buffer lifetime, callback quiescence, overload, reset/restart, UART stop, TCP partial timeout/reset, CAN completion/overflow, IPC coherency/isolation |
| Traffic | Sustained core/bulk load, bulk starvation, saturation counter wrap/saturation, reserved capacity, deadline interference |
| Diagnostics/export | Authorized/denied scope, protected fields, stale reports, buffer pressure, gap/drop accounting, mixed-version fleet state |
| Target ABI | Target/toolchain `sizeof`, alignment, `offsetof`, padding, endianness, and external golden vectors; no inference from field sums |

Golden vectors and target bounds remain `OPEN_EXTERNAL` where absent. No missing vector is marked passed by this design.

## 15. Z12 traceability

This table identifies the exact **69** primary Z12 IDs allocated to C12/C13/C14/C16/C17/C18 in the component catalog. It does not assert acceptance. Z12 remains the sole normative register, and every cited acceptance record remains `BASELINED` / `OPEN_REVIEW_AND_EVIDENCE` / `NOT RUN` at the frozen baseline.

### 15.1 Primary component allocation

| Component | Exact catalog-owned Z12 IDs | WP04 design coverage |
|---|---|---|
| C12 Semantic connectivity | `ZARC-SVC-012`; `ZARC-CON-001`; `ZARC-CON-002`; `ZARC-CON-003`; `ZARC-CON-004`; `ZARC-CON-005`; `ZARC-CON-006`; `ZARC-CON-007`; `ZARC-CON-008`; `ZARC-CON-010`; `ZARC-CON-012`; `ZARC-CON-014`; `ZARC-CON-016`; `ZARC-CON-018`; `ZARC-CON-023`; `ZARC-ASR-004` | Typed contracts, independent identities, compatibility, bounded validity, duplicate/conflict, admission versus completion, unknown outcome, expiry, gap reconciliation, retention and provider lifecycle |
| C13 Native providers | `ZARC-CON-011`; `ZARC-CON-013`; `ZARC-CON-017`; `ZARC-NET-001`; `ZARC-NET-002`; `ZARC-NET-003`; `ZARC-NET-004`; `ZARC-NET-005`; `ZARC-NET-006`; `ZARC-NET-007`; `ZARC-NET-010`; `ZARC-NET-011`; `ZARC-ADOPT-011`; `ZARC-ADOPT-012`; `ZARC-ADOPT-013`; `ZARC-ADOPT-014`; `ZARC-ADOPT-015`; `ZARC-ADOPT-016`; `ZARC-ADOPT-023` | UART/TCP/CAN/IPC candidates, lifecycle/readiness/failure, exclusive ownership, transport budget and reset/domain record |
| C14 Protocol/signal adaptation | `ZARC-CON-019`; `ZARC-CON-020`; `ZARC-CON-021`; `ZARC-CON-022`; `ZARC-CON-027`; `ZARC-CON-028`; `ZARC-CON-029`; `ZARC-CON-030`; `ZARC-CON-031`; `ZARC-ADOPT-019`; `ZARC-ADOPT-021` | ZARC codec, SOME/IP/gRPC/AAOS mappings, observation correlation and engineering export boundary |
| C16 Host/guest integration | `ZARC-HOST-001`; `ZARC-HOST-002`; `ZARC-HOST-003`; `ZARC-HOST-004`; `ZARC-HOST-005`; `ZARC-HOST-006`; `ZARC-HOST-007`; `ZARC-HOST-008`; `ZARC-HOST-009`; `ZARC-HOST-010`; `ZARC-HOST-011`; `ZARC-HOST-012`; `ZARC-HOST-013`; `ZARC-ADOPT-020` | Broker sole ownership, quotas, restart barrier, selected SOME/IP IDs/version, delegation and gRPC/TLS integration |
| C17 Identity/security/data | `ZARC-ASR-005`; `ZARC-ASR-014`; `ZARC-ASR-027`; `ZARC-ASR-029`; `ZARC-ADOPT-009`; `ZARC-ADOPT-029`; `ZARC-ADOPT-077` | Credential identity, provider migration, per-object/operation scope and cross-customer/secret protection |
| C18 Fleet/export | `ZARC-HOST-014`; `ZARC-HOST-015` | Approved scoped export, provenance/freshness/bounded buffering, external pause/recovery and no mandatory cloud |

### 15.2 Cross-component interface and integration trace

These obligations are allocated primarily to other components and are traced here because WP04 consumes or co-owns their interface behavior. They are not additional WP04 primary requirements.

| Interface/pattern | Relevant exact Z12 IDs | WP04 contribution |
|---|---|---|
| R03 observations | `ZARC-SVC-008`; `ZARC-SVC-009`; `ZARC-SVC-028`; `ZARC-SVC-029`; `ZARC-CON-009`; `ZARC-CON-015`; `ZARC-CON-032`; `ZARC-PL-024`; `ZARC-HOST-002` | Snapshot/event identity, freshness, gaps, trace correlation and restart invalidation |
| R05 traffic | `ZARC-SYS-014`; `ZARC-SYS-015`; `ZARC-CON-022`; `ZARC-CON-028`; `ZARC-CON-030`; `ZARC-CON-031`; `ZARC-NET-004`; `ZARC-NET-007`; `ZARC-NET-010` | Endpoint/traffic allocation, backpressure, bounds and timing |
| R06 processor domains | `ZARC-PL-013`; `ZARC-PL-019`; `ZARC-RT-022`; `ZARC-RT-023`; `ZARC-NET-002`; `ZARC-NET-003`; `ZARC-NET-006`; `ZARC-HOST-011`; `ZARC-ASR-002` | Reset/boot/clock/memory/IRQ/DMA ownership, IPC restart, compatibility and isolation |
| R08 authorization | `ZARC-ASR-004`; `ZARC-ASR-005`; `ZARC-ASR-014`; `ZARC-ASR-027`; `ZARC-ASR-029`; `ZARC-HOST-010`; `ZARC-ADOPT-029` | Verified principal, reviewed delegation, role/object/operation scope and policy validity/provenance |

## 16. A01–A07 impact

| Gate | Frozen status | WP04 impact and required closure evidence |
|---|---|---|
| A01 configuration admission and accountable agreement | OPEN | Approve interface versions, selected links/providers, principal/delegation policy, affected parties, and independent review; WP04 cannot supply agreement |
| A02 resolved native graph/ownership/dependencies | BLOCKED | Resolve one-link controller versus independent selected links; assign runtime-wire, provider, broker, observation, and effect owners; reconcile selected/disabled source/data |
| A03 applicability and product facts | BLOCKED | Declare actual guest/host/MCU/fleet topology, SOME/IP allocation, physical networks, data classes, and product security facts |
| A04 runnable/interrupt/callback and timing method | BLOCKED | Inventory callbacks/ISRs/workers; prove nonblocking owners; define workload, interference, deadline, and measurement method |
| A05 startup/CPU/stack/RAM/flash/queue/energy/headroom | BLOCKED | Measure approved target/configuration; replace observed constants with approved budgets and evidence |
| A06 interface/lifecycle/fallback/local authority/data policy | OPEN | Approve I01/I03/I08/I09/I10/I12/I14 and R01–R06/R08 field rules, bounds, failure mapping, local independence, and export policy |
| A07 verification procedures/evidence/reviewer independence | OPEN | Allocate positive/negative/auth/boundary/compatibility vectors, golden data, target execution, reviewer, and independence evidence |

No gate is closed by authoring this document.

### 16.1 Additional supporting interface handoffs

Primary I01/I08/I09/I10/I14 contracts are defined in this package. The remaining supporting allocations are explicit integration boundaries.

| Interface | WP04 supporting obligation |
|---|---|
| I11 | C13 native providers and C16 host/guest placement consume exact board, link, power, reset, memory and IRQ facts from C04/HSI owners. Unknown physical binding blocks provider admission; a loopback or laboratory peer is not target evidence. |
| I17 | C12–C18 expose versioned typed contracts, resource declarations, state policy and provenance to C01/C21 package resolution. Native C structs remain implementation details and are not promoted to external wire ABIs. |
| I18 | C16 delegated trust, C17 policy and C18 fleet/export claims require approved scope, owner, assumptions, supplier evidence and review independence from C26/C24. These are off-target controlled records, not broker runtime authority. |

## 17. Mission and process scope

Primary process contribution is candidate SWE.2 architecture/interface traceability with proposed SWE.3 detailed-design input, not admitted SWE.3 work. Related references are SWE.1 requirements analysis, SYS.3 interface/domain allocation, SUP.8 configuration management, SUP.9 problem resolution, SUP.10 change review, MAN.3/MAN.5 engineering-process support, and SUP.1 process support as applicable.

Automotive SPICE 4.1 and its cybersecurity extension are process references only. This document is not an assessment, certification, safety case, security case, or statement of achieved capability/compliance. It does not decide vehicle mission applicability or authorize a product configuration. SWE.4–SWE.6 and SYS.4–SYS.5 remain future implementation/verification evidence work. The document supports review of connectivity/host architecture only; product mission, configuration, and external qualification remain governed by Z12 and the open admission gates.

## 18. Explicit open deltas and non-conformance gaps

1. `ZARC_OP_MODE` is declared, but `runtime_wire` has no MODE handler, mode effect owner, readiness coordinator, or C11 integration.
2. `SUBSCRIBE` returns a snapshot; it is not a persistent subscription. `EVENT` is cursor polling, not push delivery.
3. Historical HELLO used literal version 1.0. The candidate successor uses the canonical connect version constants; client contract/capability negotiation and compatibility approval remain OPEN.
4. The codec trusts caller-supplied principal, age, age-known state, authorization callback, and reservation assertion; it does not authenticate.
5. `LabBackend` is private unauthenticated loopback. Desktop lab applications hardcode principal and known age.
6. Broker restart clears owners and never replays. Lost ownership after a possible effect is unknown, not cancelled.
7. TLS authenticates guest-to-broker and broker-to-guest; it does not authenticate broker-to-MCU.
8. SOME/IP/SDV service mapping is not a transport/discovery/subscription stack. The C++ fixture is read-only and local.
9. No production UART, physical network, fleet coordinator, or product security qualification is established.
10. No production diagnostic wire service or I12 fleet/evidence exporter is implemented.
11. The controller embeds one link; independent selected physical-link sessions required by `ZARC-CON-002` remain unrealized.
12. Ordinary `zarc_link_open` can clear expired-unknown retention without checking unresolved controller/provider effect ownership; explicit controller renewal is stricter.
13. Observation synchronization can fail runtime refresh and gate remote admission; full independence of local control from observation availability is not established.
14. Strict core priority can starve bulk; no approved fairness/aging or cross-class reservation policy exists.
15. The eight-event ring has no explicit overwrite/drop counter; EVENT gap detection relies on retained sequence/cursor behavior.
16. There is no remote cancellation operation; C cancellation is an internal primitive and does not itself prove physical non-execution.
17. Requested `connect_stream.h/.c` and separate UART/TCP/CAN/IPC headers are absent; implementations are consolidated elsewhere.
18. Native struct `sizeof`, alignment, padding, and `offsetof` are not measured for a target/toolchain.
19. Fixed capacities and lab timing values are observed constants, not approved product budgets.
20. Golden protocol vectors and target bounds remain OPEN where absent. No test was run for this document, and no acceptance trace is closed.

## 19. Verified source references

| Evidence area | Verified source |
|---|---|
| Authority and process | [AGENTS.md](../../AGENTS.md), [docs/architecture/BASELINE.md](../architecture/BASELINE.md), [docs/realization/LOGICAL-BASELINE.md](../realization/LOGICAL-BASELINE.md), [docs/realization/SOFTWARE-ARCHITECTURE.md](../realization/SOFTWARE-ARCHITECTURE.md), [docs/realization/COMPANION-ADMISSION.md](../realization/COMPANION-ADMISSION.md) |
| Requirements | [docs/architecture/12-Requirements-Verification.csv](../architecture/12-Requirements-Verification.csv) |
| Component allocation | [docs/realization/component-catalog.json](../realization/component-catalog.json), C12/C13/C14/C16/C17/C18 slices |
| Interface/reference allocation | [docs/realization/interface-catalog.json](../realization/interface-catalog.json), I01/I03/I08/I09/I10/I12/I14; [docs/realization/reference-design.json](../realization/reference-design.json), R01–R06/R08 |
| Connect and wire | [include/zarc/connect.h](../../include/zarc/connect.h), [src/connect.c](../../src/connect.c); absent `connect_stream.h/.c` verified by tree inspection |
| Controller and domain | [include/zarc/controller.h](../../include/zarc/controller.h), [src/controller.c](../../src/controller.c), [include/zarc/domain.h](../../include/zarc/domain.h), [src/domain.c](../../src/domain.c) |
| Runtime wire | [include/zarc/runtime_wire.h](../../include/zarc/runtime_wire.h), [src/runtime_wire.c](../../src/runtime_wire.c), [include/zarc/runtime.h](../../include/zarc/runtime.h), [src/runtime.c](../../src/runtime.c) |
| Observations/traffic/health/update | [include/zarc/observations.h](../../include/zarc/observations.h), [src/observations.c](../../src/observations.c), [include/zarc/traffic.h](../../include/zarc/traffic.h), [src/traffic.c](../../src/traffic.c), [include/zarc/health.h](../../include/zarc/health.h), [include/zarc/update.h](../../include/zarc/update.h) |
| Host broker/security | [host/zarc_host/broker.py](../../host/zarc_host/broker.py), [host/zarc_host/security.py](../../host/zarc_host/security.py) |
| Host mappings | [host/zarc_host/services.py](../../host/zarc_host/services.py), [host/zarc_host/lab_backend.py](../../host/zarc_host/lab_backend.py), [host/zarc_host/grpc_service.py](../../host/zarc_host/grpc_service.py), [host/zarc_host/aaos.py](../../host/zarc_host/aaos.py) |
| SOME/IP | [host/someip/contract.hpp](../../host/someip/contract.hpp), [host/someip/service.cpp](../../host/someip/service.cpp), [host/someip/peer.cpp](../../host/someip/peer.cpp), [host/someip/local-fixture.json](../../host/someip/local-fixture.json) |
| gRPC schema | [interfaces/zarc_service.proto](../../interfaces/zarc_service.proto) |
| Native providers | [platform/zephyr/adapters/transport.h](../../platform/zephyr/adapters/transport.h), [uart.c](../../platform/zephyr/adapters/uart.c), [tcp.c](../../platform/zephyr/adapters/tcp.c), [can.c](../../platform/zephyr/adapters/can.c), [ipc.c](../../platform/zephyr/adapters/ipc.c), [TRANSPORT.md](../../platform/zephyr/adapters/TRANSPORT.md) |
| Provider tests/build | [platform/zephyr/provider-tests/src/main.c](../../platform/zephyr/provider-tests/src/main.c), [prj.conf](../../platform/zephyr/provider-tests/prj.conf), [app.overlay](../../platform/zephyr/provider-tests/app.overlay), adapter [CMakeLists.txt](../../platform/zephyr/adapters/CMakeLists.txt), platform [CMakeLists.txt](../../platform/zephyr/CMakeLists.txt) |
| Desktop applications | [apps/controller_lab_pc.c](../../apps/controller_lab_pc.c), [apps/broker_lab_pc.c](../../apps/broker_lab_pc.c), [platform/desktop/loopback.c](../../platform/desktop/loopback.c), [platform/desktop/loopback.h](../../platform/desktop/loopback.h) |
| C tests | [tests/connect_tests.c](../../tests/connect_tests.c), [tests/controller_tests.c](../../tests/controller_tests.c), [tests/runtime_wire_tests.c](../../tests/runtime_wire_tests.c), [tests/autonomy_tests.c](../../tests/autonomy_tests.c), [tests/observation_tests.c](../../tests/observation_tests.c), [tests/contract_tests.c](../../tests/contract_tests.c), [tests/runtime_multi_tests.c](../../tests/runtime_multi_tests.c), [tests/runtime_extension_tests.c](../../tests/runtime_extension_tests.c) |
| Host/protocol tests | [tests/loopback_test.py](../../tests/loopback_test.py), [tests/host/policy_test.py](../../tests/host/policy_test.py), [tests/host/tls_integration_test.py](../../tests/host/tls_integration_test.py), [tests/host/grpc_integration_test.py](../../tests/host/grpc_integration_test.py), [tests/host/session_renewal_test.py](../../tests/host/session_renewal_test.py), [tests/host/mapping_test.py](../../tests/host/mapping_test.py), [tests/host/someip_integration_test.py](../../tests/host/someip_integration_test.py) |
| Build/workflow registration | [CMakeLists.txt](../../CMakeLists.txt), [.github/workflows/grpc.yml](../../.github/workflows/grpc.yml), [.github/workflows/someip.yml](../../.github/workflows/someip.yml) |
| Documentation checks | [docs/verify_documentation.py](../verify_documentation.py), [docs/verify_baseline.py](../verify_baseline.py), [docs/verify_publication.py](../verify_publication.py) |

### D05 candidate successor source correction

The initial HELLO session-open call in [runtime wire dispatch](../../src/runtime_wire.c) uses `ZARC_CONNECT_MAJOR` and `ZARC_CONNECT_MINOR` instead of literal `1,0`. The existing version constants remain 1.0. This preserves current wire format, session rules, authorization and function signatures; it does not introduce version negotiation. The architecture regression checks the exact single replacement against the historical source and rejects any unreviewed blob change. Existing wire runtime tests remain applicable. Compatibility policy, mixed-version peer evidence and configuration admission remain OPEN.

### CON-028 — candidate coherent group contract

The isolated [SDK service example](../../apps/sdk-template/README.md) contains a bounded two-member collector. One serialized owner admits known member indices for a single explicit epoch and generation. A newer generation invalidates previous partial or complete data; an old generation or foreign epoch is refused. A duplicate invalidates the affected generation. Non-valid quality does not produce a usable value. The read operation returns a complete same-generation group or clears output and returns unavailable. No implicit wrap, dynamic allocation, actuation or synchronization primitive is introduced.

The [fixture](../../apps/sdk-template/selftest.c) exercises interleaved arrivals, missing members, stale and invalid observations, conflicting duplicate, epoch restart and maximum generation. The [host test](../../tests/sdk_template_test.py) compiles the same fixture as the isolated native SDK Ztest. Serialized interleaving is not actual concurrent execution. Product membership, source authentication, owner handoff, concurrent producer scheduling, timing and freshness allocations remain OPEN. The experiment is not included in the retained runtime and does not change an approved ABI or acceptance verdict.

### Isolated synchronization quality observation (ADOPT-014)

The [SDK candidate contract](../../apps/sdk-template/README.md) separates local monotonic age from reported remote timestamp, source epoch/sequence, synchronization state and uncertainty. The read operation returns the recorded remote observation only within the caller's declared age and uncertainty, not an extrapolated current clock. Explicit loss, invalidity or restart returns no usable timestamp; a newer epoch clears retained state. [Boundary fixtures](../../apps/sdk-template/selftest.c) exercise excessive age/uncertainty, backward local tick, loss and epoch restart. This is serialized synthetic observation validation, not a synchronization provider, clock adjustment, timebase calibration or independent accuracy measurement. Source identity, timing and native integration remain OPEN.

### Offline cohort pause and review eligibility (HOST-015)

The [candidate rollout evaluator](../../tools/supplier_admission.py) reports explicit planned, staged, installed, unavailable, failed, interrupted and recovered observations for a bounded synthetic cohort. It computes a dependency order and only identifies candidates for human review, never authorizing an update. A reported failure, unavailable node, interrupted activation, recovered state or unknown/incompatible version pair pauses further review eligibility. [Regressions](../../tests/release_engineering_test.py) exercise progression and fail-closed pause decisions. There is no mandatory embedded fleet service, actual activation, independent external host integration or product admission; those evidence obligations remain OPEN.

### Isolated signal mapping, cyclic quality and redundant observation replay

For CON-022, CON-030, CON-031 and NET-010, the [graph contract tool](../../tools/wp01_graph.py) and [regressions](../../tests/wp01_graph_test.py) use an explicitly synthetic read-only frame schema, not a lawful product network database. The schema fixes frame identity, length, revision, byte order, signedness, bit offset/width, invalid encodings, optional nonoverlapping multiplexer and exact rational scaling. Bit offsets are LSB0 in the integer formed using the declared byte order; this is not DBC Motorola bit numbering or an importer. Missing/invalid mapping observations yield no value. Timing checks conservative sample age including uncertainty and missed receive periods using declared fixture ticks, not a real cyclic transmit scheduler.

Two path identities have independent restart epochs, separate from the logical source epoch and sequence. A bounded drop-new queue rejects old identities, deduplicates matching latest-sequence observations, invalidates conflicting latest-sequence observations and clears retained observations on total path loss or source reset. Expired samples are removed before delivery. Only synthetic observation values are delivered; no encoding, sending, command path or physical authority exists. Actual mapping authorization, native provider integration, real concurrent paths, timing allocations, independent golden vectors and peer measurements remain OPEN.

### Normalized semantic mapping preparation

For SUP-006, ADOPT-019 and ADOPT-021, the [offline normalized catalog audit](../../tools/semantic_mapping_evidence.py) validates pinned versioned source and target snapshots, explicit one-to-one identifier mappings, signal/event/diagnostic kinds, INT32/BOOL type, unit, exact rational scale/offset, direction, explicit validity, observation-only authority and initial/invalid encodings. Ambiguous identities, unallocated authority and malformed fields are rejected; missing, unsupported and incompatible mappings are reported separately and never admitted. [Synthetic regression tests](../../tests/semantic_mapping_evidence_test.py) check equivalent rational encodings, changed semantics and unsupported fields. This is an off-target metadata fixture, not a DBC/LDF/ARXML parser, COVESA VSS implementation, native configuration generator or protocol gateway. Lawful selected format/provider, approved mapping, independent peer and physical interoperability evidence remain OPEN.

### Synthetic scoped export (HOST-014)

The [offline export replay](../../tools/supplier_admission.py) and [regressions](../../tests/release_engineering_test.py) bind declared reader/purpose to a fixed nonsecret controller/field scope, reject delayed or duplicate identities, separate reported installed/configuration identities from unknown, bound queue capacity, remove expired entries and omit stale values. This fixture has no actual host transport, identity authentication or external interoperability; data approval, evidence and acceptance remain OPEN. Privacy disposition follows ADOPT-029.

### Read-only maintenance and diagnostic evidence preparation

For ADOPT-018 and ADOPT-077, [candidate maintenance observation comparison](../../tools/maintenance_observation.py) binds supplied pre/post snapshots to a declared revision, configuration, client profile, catalog version and benign event. It reconciles allocated discovery records, units, availability and value provenance; detects missing or changed history, backdated records and missing event provenance. [Synthetic regression tests](../../tests/maintenance_observation_test.py) cover missing, inconsistent and malformed records. It never connects to services or executes maintenance; actual authorized client integration, selected SOVD version, supported mapping, provenance and independent review remain OPEN.

### RF08 candidate cache reconciliation correction

The [cache implementation](../../src/connect.c) retains generation, sequence and value watermarks across invalidation. A snapshot of the same boot/session must not regress either counter or change a value without advancing its generation. Rejection leaves retained fields and validity unchanged. Matching or newer observations can reconcile a gap; a distinct nonzero boot/session permits new counters under the existing trusted-caller contract. The [connect regression](../../tests/connect_tests.c) covers invalidation, rejected regression and conflict, matching snapshot, newer snapshot, missed event and distinct identity. No wire layout, command authority, transport authentication or physical behavior changes. Authentic identity selection, independent peer evidence and acceptance remain OPEN.

### RF02 successor request-status authorization consistency

The historical observations above remain evidence of the inspected source. The [candidate runtime dispatch](../../src/runtime_wire.c) applies endpoint scope to a retained result, operation-wide scope to an unknown result, and refuses zero request identity. The [direct regression](../../tests/runtime_wire_tests.c) checks permitted and refused outcomes under the existing scope callback. No new transport, authentication mechanism, wire format, command permission or physical behavior is introduced. Trusted principal provenance, independent authorization review and acceptance remain OPEN. Mutation-before-refusal policy remains a separate unresolved finding.

### D04 virtual-lab persistent consumer experiment

The [subscription consumer](../../tools/lab/virtual_subscription.py) keeps a bounded local cursor over the existing pre-authorized virtual barrier/event source. It explicitly requires a new barrier after gap, producer epoch change, denial, invalid input or source failure. It does not open a socket, issue commands, change wire SUBSCRIBE semantics or skip a denied event. Typed immutable observations retain original quality, generation, source sequence and tick; desired state and clock uncertainty are explicitly unavailable. Caller logical receive ticks cannot regress. Per-consumer counters measure deliveries, empty polls, gaps, refusals and returned batch high-water; CPU, RAM, flash and energy are not measured. [Synthetic tests](../../tests/virtual_subscription_test.py) cover bounded polling, fresh barriers, refusal, malformed records and logical time. This is a read-only virtual experiment, not a production subscription ABI, independent provider integration or an approved resource/timebase allocation. D04/D06/D07/D09/D14 remain OPEN.
