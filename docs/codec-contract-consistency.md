<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Observation codec fixture contract and consistency evidence

This is a candidate review packet for action A01 in the [Automotive SPICE preparation record](aspice-observation-codec-preparation.md). It does not close that action. The scope is a five-byte synthetic host codec with valid, nonoverlapping caller buffers; device mapping, framing, transport, timer behavior, and wire interoperability are excluded. The initial comparison inspected [main `285ceb0e8a103c1c52a9978055b73a0662c28b4b`](https://github.com/zarc-labs/ZARC/commit/285ceb0e8a103c1c52a9978055b73a0662c28b4b). The runner records the actual test checkout separately.

| Design obligation | Requirement link and boundary | Implementation anchor | Executable case |
| --- | --- | --- | --- |
| OCF-01: exactly five octets. Octets 0–3 carry a two's-complement signed 32-bit millidegree value, least significant octet first. Octet 4 carries quality. No host struct memory is serialized. | CON-031, synthetic layout only. No conventional frame, frame ID, multiplexing, scaling or independent peer selected. | [Header](../include/zarc/observation_codec.h) fixed size; [C unit](../src/observation_codec.c) `zarc_temperature_encode` byte loop and `zarc_temperature_decode` assembly/sign logic. | OCF-01: known positive and negative octets in each direction and adjacent write guards. |
| OCF-02: only exact size is accepted; a wrong length changes neither the caller's encode buffer nor the decode result. | CON-023, only exact byte extent/no mutation. Collection length, nesting, unknown mandatory fields and allocated resource behavior not tested. Also supports CON-031 fixture-length check. | Both entry points check size before output mutation. | OCF-02: lengths 0–4 and 6 refused with exact sentinels. OCF-01 supplies a length-five success case. |
| OCF-03: quality codes 0 and 1 map to invalid and valid; every other one-byte code is refused without output mutation. | CON-031, synthetic quality field only. Code 0 is an explicit reported quality, not an encoding failure. | C unit `valid` and encode refusal; decode octet check before assignment. | OCF-03: golden 0/1 and all 254 additional values refused independently in both directions. |
| OCF-04: only values −40000 through 125000 inclusive are accepted, with no clamping and unchanged output on refusal. | CON-031 bounded numeric behavior only; this is not physical plausibility, scaling approval, or a sensor calibration. | C unit `valid` bounds and decode signed range check before assignment. | OCF-04: exact endpoint octets and both adjacent failures in each direction. |

```sh
python tools/codec_contract_trace.py
```

The runner compiles the actual [implementation](../src/observation_codec.c) and [fixture](../tests/codec_contract_trace.c) with a C17 compiler and requires the compiled case roster to match the trace declarations exactly. It records both link directions, canonical verification IDs and requirement/acceptance hashes, exercised case IDs, and exact source and executable hashes. Case hashes or passing results are not independent review evidence. Any changed requirement text, source, executable, or checkout should be reviewed against the recorded identity.

The existing [host unit](../tests/observation_codec_test.c) and [native replay design](native-observation-codec.md) provide additional context; they are not silently included in this sample's pass. For A01 closure, the responsible requirement and design owners still need a dated review at an exact revision, including exclusion rationale and whether the fixture evidence is consistent with the allocated requirements. The broader CON-023/031, ADOPT-032 assessment, and formal acceptance remain open.
