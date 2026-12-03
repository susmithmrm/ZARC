<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Seeded Renode candidate

Execute the existing seeded Zephyr app on the nominated STM32F4 model in Renode 1.16.0. Two runs of the same ELF must match all twelve seed/scenario combinations and sixty logical frames against the host C and independent Python oracle. Retain source revision, ELF, host binary, frozen manifest and UART identities. No new emulator, timing or physical correlation claim. The combined fixed-scenario provider run is unchanged; seeded SIL Kit remains open.
