<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Demonstration: from control logic to evidence

This walkthrough is a local, benign software experiment. It does not control a vehicle, validate physical timing or establish production readiness.

## 1. Build and verify

From a clean full checkout, use CMake 3.20+, a C17 compiler and Python 3.10+.

```sh
cmake -S . -B build
cmake --build build --config Debug
ctest --test-dir build -C Debug --output-on-failure
python tools/check_requirements.py
python tools/compose.py examples/thermal/composition.json
```

## 2. Record an experiment

On a single-config Unix-like build:

```sh
python tools/reference_lab.py build/zarc_record nominal build/record.json
python tools/recording_view.py build/record.json build/record.html
```

On Windows use the actual executable location, for example build/Debug/zarc_record.exe. Repeat with stale, invalid and duplicate scenarios, selecting distinct output filenames. Open the generated HTML locally. Explain the raw sample, logical time, quality, demand and fault; the demand is simulated.

For reproducible seeded stimulus variation, follow the [seeded scenario guide](seeded-epoch.md). The seeded host fixture is separate from the fixed cross-provider comparison.

## 3. Observe in 3D or stream

Follow [recorded 3D observation](twin-reference.md) for the local browser lab, [running reference](live-reference.md) for paced actual C execution on Linux, and [finite SSE replay](recording-stream.md) for immutable recorded frames. Replay completion and live execution completion are different events. The geometry is illustrative, not calibrated; no control route exists.

## 4. Compare providers

Follow the [native replay and QEMU](reference-lab.md), [Renode](renode-reference.md) and [coordinated SIL Kit](silkit-coordinated.md) guides. Use the [combined provider workflow](combined-provider.md) for a same-run inventory, or obtain genuine artifacts from the same commit and use the [provider inventory](provider-inventory.md). Do not fill missing provider results with synthetic substitutes.

## 5. Capture the evidence

Retain the source revision, clean build configuration, resolved dependencies, executable hashes, raw recordings, provider reports and logs, expected results and deviations. Optional [MDF export and independent reader](mdf-independent.md) and [plant and VSS](vss-plant.md) experiments are separate claims.

For additional evidence, see [host measurement](host-measurement.md), [incident and coordination](incident-coordination.md) and [scoped evidence](scoped-evidence.md).

Finish by showing [current requirement mapping and open gates](remaining-work.md). No hardware flashing or real actuator connection is part of this demonstration.
