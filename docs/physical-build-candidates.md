<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Physical target preparation

ZARC-PL-006 nominates two benign MCU portability candidates, not approved production allocations:

| Board | Vendor | Architecture |
|---|---|---|
| nucleo_f446re | STMicroelectronics | Arm Cortex-M4 |
| frdm_k64f | NXP | Arm Cortex-M4 |

The [build matrix](../.github/workflows/physical-build-matrix.yml) uses Zephyr 4.2.0 and SDK 0.17.2 with the same portable C function and logical replay fixture, no ZARC-specific scheduler or board driver. Successful builds retain west manifest, board identity, exact source and common-source blobs, ELF/configuration, compiler, map, devicetree and hashes. CI does not flash hardware.

Review the exact boards ([ST](https://docs.zephyrproject.org/latest/boards/st/nucleo_f446re/doc/index.html), [NXP](https://docs.zephyrproject.org/latest/boards/nxp/frdm_k64f/doc/index.html)), safe fixture, benign loads, instruments and calibration under a responsible lab owner before execution. Both use the same ISA; additional ISA coverage is separate.

No measured timing, power, interface behavior, two-vendor physical conformance or product admission follows from compilation. Follow [review readiness](review-readiness.md). No vehicle actuator connection. Hardware execution and independent acceptance remain NOT RUN/OPEN.
