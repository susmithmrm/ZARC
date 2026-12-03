<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Native lock order and contention

RT-007 candidate. The native_sim fixture takes rank 1 (outer) before rank 2
(inner) and releases in reverse. The checked wrappers refuse reverse or
duplicate acquisition before calling into Zephyr; they also refuse out-of-order
release. Higher rank alone is allowed. Only these two synthetic mutex paths are
examined.

Separate actual low- and high-priority Zephyr threads then contend for the
outer mutex only. The test verifies a low owner moves from priority 7 to 3
while the waiter blocks and returns to 7 after release. It records both
native-tick intervals, from successful acquisition to just before release and
from attempted acquisition to successful return. A deterministic local
semaphore gate stretches the observed interval beyond zero; the fixture
checks both measurements against its five-second stop bound, not an approved
product allocation. The tested critical section has no network or I/O wait.
Priority inheritance under multiple simultaneously held mutexes is not claimed.

Build `ports/zephyr/lock_contention` using `west build -b native_sim/native/64`
in the configured Zephyr 4.2 workspace. CI records actual configuration,
binary digest, build/run output and exact source/provider identity. Native
tick measurements and this lock-order check do not prove physical timing,
system-wide lock path coverage, or allocation compliance.
