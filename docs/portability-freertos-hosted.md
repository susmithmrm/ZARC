<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Hosted FreeRTOS alternate provider trial

TEC-010 preparation: run the unchanged thermal C object using the pinned FreeRTOS upstream GCC POSIX kernel and compare it with the direct C reference on Linux. The [workflow](../.github/workflows/freertos-hosted-evidence.yml) builds the actual scheduler and POSIX port from FreeRTOS-Kernel V11.1.0 at commit `dbf70559b27d39c1fdb68dfb9a32140b6a6777a0`. It retains the upstream license, selected source file hashes and exact build commands.

One task owns the thermal state and has no physical I/O. It takes the same four synthetic inputs, yields through the upstream scheduler at each step, and must return from scheduler shutdown after all 20 exact logical frames match the fixed oracle and the direct C run. Task storage is allocated statically through the kernel API; the upstream hosted POSIX port itself uses pthread/event resources, so this is not a no-allocation or resource-bound claim. Task stack words and task control-block bytes are declared/compiled allocation facts, not measured high-water or execution timing.

    python tools/freertos_hosted_evidence.py FREERTOS_KERNEL_CHECKOUT NEW_OUTPUT_DIR

This is a selected hosted comparison, not an admitted FreeRTOS provider, supported target port, new OS, or independent assessment. Contract breadth, hardware and authority allocation, fault containment, time/space bounds, dependency maintenance, and independent admission remain open. No real device, vehicle or actuator is connected.
