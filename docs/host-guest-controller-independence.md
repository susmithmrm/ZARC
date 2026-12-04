<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Independent guest restart with the host thermal reference

HOST-007 candidate. A persistent Linux fixture process runs the existing
`zarc_thermal_step` code; a separate guest process uses the observation-only
host session adapter. The test parent drives synthetic inputs over a private
pipe and sends copies of resulting observations to the guest. The guest has
no controller pipe or update operation.

The test compares an uninterrupted guest with a scenario that abruptly kills
the guest, advances the still-running C reference while no guest exists,
then starts a guest with an unavailable snapshot and a fresh session. The
middle stimulus sits inside the hysteresis band: if the controller state were
reset, simulated demand would differ. The exact numerical traces and faults
are compared against each other and against fixed expected outputs.

CI compiles the existing C reference with a small process harness, executes
the test, and retains exact source, compiler, binary digest and trace.
This is a local process reliability fixture involving synthetic values, not
a physical-state or hypervisor test. Approved target authority, host/guest
allocation, restart behavior under actual deployment and review remain open.
