<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Virtual thermal reference kit inventory

ADOPT-045 preparation. Reproduce the software-only thermal experiment on a
host with a C compiler, CMake, Python and GNU size. From a clean source checkout:

```sh
mkdir -p build
python tools/virtual_kit_inventory.py build/virtual-kit
```

The [workflow](../.github/workflows/virtual-kit-inventory.yml) additionally
builds and runs the existing Zephyr native_sim reference, with actual recordings
at the exact same checkout. The collector compares all four scenarios and
retains separate provider identities. Temperature, quality, demand, fault,
sequence, measured time, generation and logical time are **eight** distinct
logical channel contracts, not 32 contracts for four cases or 16 contracts
for two providers. Temperature and quality are synthetic inputs; demand is an
experiment value, not actuator position or measured feedback.

The generated kit inventory includes the software BOM, linked host binary
file size and GNU size text/data/bss values, elapsed configure/build and replay
wall time, source and binary identities, scenario coverage, and zero physical
parts or wiring for this virtual fixture. These timings are one runner's
automated elapsed time, not human integration effort, MCU memory headroom,
physical consumption or deterministic latency. The artifact includes the raw
recordings so the mapping can be independently rerun.

This is not a low-voltage hardware kit, zonal bench, physical calibration plan
or approved instrument/wiring BOM. The 50-signal criterion is not met; even
if all eight current virtual contracts qualified as representative, 42 more
would be needed. Approved physical allocations, real instruments and wiring,
physical measurements, human integration effort and independent reproduction
remain open. Consult [physical target preparation](physical-build-candidates.md)
for distinct two-board build-only work.
