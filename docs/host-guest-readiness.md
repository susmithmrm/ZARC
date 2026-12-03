<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Bounded host guest-readiness coordination

HOST-008 candidate. A Linux fixture associates each required guest name with an
individual child-process pipe, validates one epoch-tagged readiness line per
pipe, and aggregates under one absolute monotonic deadline. It waits concurrently
for bounded frames without extending the deadline per guest. A late/missing,
stale, invalid or closed response leaves the fixture in HOLD. Only all required
current-epoch responses return READY. The module takes no shutdown action.

Run `python3 tests/test_guest_readiness.py` on Linux. Tests use actual subprocesses
and kernel pipes, including split writes, two silent children in one interval,
process exit, stale epoch and oversized frames. The 500 ms interval in one case
is a test setting, not a measured platform allocation. The child processes are
local stand-ins, not VMs; there is no claimed hypervisor, trusted transport,
vehicle shutdown authority, or approved missing-guest disposition. Selection of
real guests, approved readiness epoch semantics, shutdown fallback, timing and
independent verification remain open.
