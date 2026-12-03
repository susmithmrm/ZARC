<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Combined seeded provider evidence

The existing combined-provider workflow optionally enables seeded execution in all four reusable provider jobs. The final reconciliation requires the exact workflow checkout, two actual repetitions from each provider, all twelve seed/scenario combinations and sixty logical frames per repetition, validated against the independent seeded oracle. It rechecks native, QEMU, Renode and coordinated SIL Kit raw logs, source and report identities, and Zephyr frozen-manifest digests. Separate host builds retain their own binary hashes. No downloaded binaries execute in reconciliation. Other reusable callers (including Pages) retain the previous fixed-scenario scope by default. This is a trusted CI evidence comparison, not authentication, coupled multi-provider feedback, calibrated physical timing or qualification.
