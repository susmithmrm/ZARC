<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Native progress-owned software watchdog

RT-016 candidate: the actual Zephyr task watchdog supplies the kernel timer.
A separate supervising fixture thread owns one software channel. Its only
explicit feed path checks a new contiguous sequence paired with a completed
generation. A producer's direct feed attempt, stale generation and new
sequence with an incomplete generation are refused. Zephyr itself initially
arms the channel at registration; the fixture counts only subsequent feeds.

The worker emits two reports and exits. Further supervisor checks cannot
refresh the deadline. The final genuine feed extends beyond the earlier
feed's native deadline, then the actual timer callback runs once in interrupt
context with no worker execution. The only reaction is an atomic diagnostic
latch and semaphore notification; the latch refuses later successful-looking
progress. There is no reboot, actuator or hardware watchdog fallback.

Build `ports/zephyr/progress_watchdog` using `west build -b native_sim/native/64`
in the configured Zephyr 4.2 workspace. CI retains exact source and provider
identity, native config, binary digest and execution output. Fixture timeouts
are deterministic simulator checks and not an approved window or response
bound. The callback and monitored thread share the same simulated system.

Physical handoff remains open: identify and approve owners for each deployed
internal/external watchdog, per-channel progress conditions and feed windows,
independence and reset/degraded reactions; then verify the approved benign
target with an independently observed fault/timeout trace. No physical
behavior, reset scope, power-mode interaction or formal acceptance is inferred.
