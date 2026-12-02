<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Host workload measurement and structural coverage

This laboratory separates exploratory host measurements from instrumented structural coverage. Candidate trace: ZARC-ADOPT-048, ZARC-ADOPT-049 and ZARC-VER-012.

## 1 · Repeated workload

Use Linux with a clean checkout and a locally built release executable.

```sh
cmake -S . -B build/measure -DCMAKE_BUILD_TYPE=Release
cmake --build build/measure --parallel
python tests/test_host_measurement.py build/measure/zarc_record
python tools/host_measurement.py build/measure/zarc_record --repetitions 100 --budget-ms 1000
```

The workload includes subprocess startup, Git/source checks, controller output parsing and oracle verification. Scenarios rotate through the four fixed fixtures. The report retains individual nanosecond samples, minimum, conventional median, nearest-rank p95, maximum observed value, range, exploratory budget misses, elapsed time, child CPU time, process high-water RSS and binary/source identity. The even-sized sample median is the mean of the two middle ordered values.

The budget is exploratory and the measurements are host process observations, not MCU execution time, WCET, power, flash/RAM footprint, boot or sleep/wake evidence.

## 2 · Instrumented coverage

The [measurement workflow](../.github/workflows/host-measurement.yml) creates a separate GCC coverage build with --coverage, -O0 and debug information, runs CTest, and retains gcov line/branch JSON, exact executable digest, compiler information and build configuration. Inspect raw results in the host-workload-and-coverage artifact.

Coverage counts are not MC/DC evidence, approved structural coverage objectives, or justified exclusions. Physical instrumentation, representative workload, uncertainty assessment and independent acceptance remain open. See [quality and verification](quality.md).
