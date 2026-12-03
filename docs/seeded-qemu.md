<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Seeded QEMU candidate

Run the existing shared seeded Zephyr app through upstream Twister and QEMU twice on the selected Cortex-M3 target. Each executed suite/test case must pass, the raw log must have the successful project marker and exactly twelve complete seed/scenario records. Compare both runs against each other and the exact host C generator/independent Python oracle. Retain the source revision, separate ELF/report/log identities and frozen Zephyr manifest. This does not claim that separately compiled ELF files must be byte-identical. Native_sim and QEMU share the app and generator; the fixed four-provider suite remains unchanged. No physical MCU timing, calibrated correlation, random coverage or formal acceptance.
