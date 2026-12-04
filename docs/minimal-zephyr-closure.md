<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Minimal native Zephyr dependency and link evidence

RT-001 candidate, scoped to the basic `ports/zephyr` thermal application on
`native_sim/native/64`. The existing pinned Zephyr replay job builds the basic
application separately in the same resolved toolchain/workspace. It does not
change or replace the replay, autonomy, or seeded fixtures.

The audit checks that the actual CMake compile database includes only the two
expected ZARC translation units, upstream Zephyr sources, and generated build
sources. It hashes each observed source, retains the actual compile database,
effective configuration, Ninja target inputs, link map, symbols from the
Zephyr ELF and final native executable, frozen manifest, compiler and binary
identities. It requires positive application and Zephyr sleep/kernel evidence.
Any compiled hosted FreeRTOS source, active FreeRTOS configuration, or detected
FreeRTOS map/symbol occurrence refuses this scoped build. A provider present
only in a downloaded manifest is not thereby an execution dependency. The
optional [hosted FreeRTOS experiment](portability-freertos-hosted.md) remains
a separate executable/workflow, not a Zephyr build input.

This is not a full supply-chain SBOM or a review of every generated path,
inlined implementation, provider module, feature configuration or board.
It does not approve any exception or establish whether all runtime, host,
tooling and integration work packages avoid redundant systems. Capability
gap, rejected alternatives, legal access, maintenance ownership, approved
exceptions and independent review remain open under the [WP-01 review
packet](differentiation-review.md). No physical execution is claimed.
