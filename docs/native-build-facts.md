<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Native build fact extraction

PL-012 / SYS-018 / ENG-001: derive selected board, resolved Kconfig, ELF architecture and generated devicetree facts from actual two-vendor Zephyr build artifacts. Use the existing upstream dtc/fdtget tools rather than a second devicetree implementation. Facts carry their exact originating artifact SHA-256; the matrix reconciliation requires both nominated boards, equal ZARC/Zephyr revisions and common source/manifest identities, and distinct board binaries. Synthetic negative fixtures test mismatched source and board config. The raw native source remains authoritative. This does not infer actual console operation, wiring, electrical ownership, runtime timing or physical correlation. Both boards remain BUILD_ONLY / NOT RUN for physical execution.
