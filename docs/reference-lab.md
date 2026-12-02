# Reference laboratory

The laboratory provides comparable experiments around the same portable C thermal function. It uses existing execution environments instead of implementing another simulator. The shared fixture in [reference_scenario.h](../examples/thermal/reference_scenario.h) defines nominal, stale, invalid-quality and duplicate-sequence scenarios with logical timestamps.

## Host baseline

```sh
cmake -S . -B build
cmake --build build
ctest --test-dir build --output-on-failure
python tools/reference_lab.py build/zarc_record nominal build/record.json
python tools/recording_view.py build/record.json build/record.html
```

Use the actual executable path on Windows (for example build/Debug/zarc_record.exe). The viewer shows recorded raw values, quality, demand and fault without interpolation. Recorded binary and source identities do not by themselves prove build provenance.

## Native and virtual ECU execution

| Provider | Reference path | Scope |
|---|---|---|
| Host C | [recording tool](../tools/reference_lab.py) | Portable domain logic and oracle |
| Zephyr native_sim | [native replay workflow](../.github/workflows/native-replay.yml) | Zephyr 4.2.0, native_sim/native/64, common Ztest |
| QEMU | [QEMU workflow](../.github/workflows/qemu-reference.yml) | Zephyr v4.2.0, SDK 0.17.2, qemu_cortex_m3, executed Twister suite |
| Renode | [Renode reference](renode-reference.md) | STM32F4 Discovery virtual platform |
| SIL Kit | [coordinated reference](silkit-coordinated.md) | Separate virtual participants and explicit logical-time consumption |

Each execution retains its own identity and actual frames. Native and QEMU compare the common scenarios to host frames and the independent oracle; QEMU requires passing execution, project marker and complete logs. Compare only artifacts from the same checkout using the [provider inventory](provider-inventory.md). Physical timing and device fidelity remain unproven.

The [combined workflow](combined-provider.md) runs all four upstream virtual providers on one revision. Separate [host measurements](host-measurement.md) record repeated subprocess workloads and structural coverage; they are not MCU timing evidence.

## Deterministic scenario variation

The [seeded scenario candidate](seeded-epoch.md) varies host inputs with a versioned uint32 generator, checks the stimulus and fixed oracle, and retains seed identity. It is not yet a cross-provider seeded experiment. The same guide describes a separate local ordered-observation epoch contract.

## Observation and exchange

Use the [recorded 3D twin](twin-reference.md), [running reference](live-reference.md) or [finite SSE](recording-stream.md) depending on the observation mode. These are local read-only reference facilities.

Optional MDF 4.10 export uses a separate environment with asammdf 8.8.26, subject to dependency review.

```sh
python -m pip install asammdf==8.8.26
python tools/mdf_recording.py build/record.json build/record.mf4
python tests/test_mdf_recording.py build/zarc_record
```

The writer verifies its own round trip; [distinct-reader comparison](mdf-independent.md) is a separate scope. No formal MDF conformity, HIL, actual vehicle signals or accepted production configuration is claimed.
