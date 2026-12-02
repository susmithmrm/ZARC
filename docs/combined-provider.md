<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Combined virtual provider run

The combined workflow calls the existing native_sim, QEMU, Renode and coordinated SIL Kit workflows concurrently on the exact caller checkout. Each called workflow retains its own original evidence plus a separate comparison directory for this workflow. The reconciliation job requires successful execution of all four, downloads only the named same-run artifacts, checks all logical scenario frames and source identity, and fails if any provider is missing. This is a common-source virtual execution fixture, not device fidelity, physical validation, coupled FMI/Chrono execution, authenticated supplier evidence or formal acceptance. The workflow is available for manual dispatch and on relevant workflow changes. No CI result is asserted until it actually finishes.
