<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# One thermal executable on two Ubuntu host configurations

HOST-012 and the host subset of OUT-002: the [two-runner workflow](../.github/workflows/host-distro-reconciliation.yml) builds one static x86-64 ELF and executes that exact artifact on the selected Ubuntu 22.04 and Ubuntu 24.04 userspace environments. Both runners verify their own reported OS version and architecture, exact source revision, and artifact SHA-256 before launching it. Each executes all four thermal scenarios once through each existing adapter described in [same-artifact host integration paths](portability-host-adapters.md).

The final job reads raw process output and live SSE from both runners. It checks the fixed semantic oracle, complete execution identities, and byte-identical executable provenance. Each runner must show both read-only adapter semantics and all 20 exact logical frames per path. Retained build evidence includes compiler identity and ELF program headers; each run records OS, kernel, Python and matching captures. No second compiler or target build substitutes for the transferred executable.

This covers two versions of one Linux distribution with one static x86-64 artifact. It does not show dynamic ABI portability, other CPU architectures, distinct operating systems, high-performance production integration, nonlocal service authority, timing/resource acceptance, or physical MCU behavior. OUT-002 still needs the two-vendor lab runs and a scoped independent decision.
