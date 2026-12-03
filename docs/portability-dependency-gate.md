<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Two-target generic dependency gate

PL-002 candidate: the existing [two-vendor Zephyr build](../.github/workflows/physical-build-matrix.yml) selects the actual compiler database entry for the portable thermal controller and observation codec on each board. For each object it queries the valid, compiler-populated Ninja dependency database. Both builds must retain the exact approved project source/header dependencies, and the same ordinary toolchain/Zephyr infrastructure. The pinned SDK’s generic Arm Picolibc include tree is recognized separately from board and vendor paths. A generated upstream configuration header is allowed separately and can differ by board. Board and vendor-HAL headers, private project files, unsupported generated files and dependencies outside the allowed roots refuse the gate.

Each board archive preserves the selected compiler arguments, exact dependency report, header hashes and source/provider identities; the original archive format and checksum coverage are unchanged. Reconciliation checks both board identities, shared source and closure hashes, and the raw dependency report checksums. The existing build is not repeated.

This tests resolved inputs for two translation units, not license clearance, every generic service, all conditional configurations, or independence from every build-time definition. Device provider substitution without a generic core edit, independent review and physical execution remain open. No provider or product is admitted by this check.
