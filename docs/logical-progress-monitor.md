<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Logical progress supervision candidate

RT-015 / RT-034: a host-side observer holds one expected activation plan with release,
latest-start and latest-completion ticks, independent of the supervised fixture.
The input clock is observer receipt time, not an asserted producer timestamp.
Reports distinguish liveness observed, timing classification and valid logical
progress. Admission at an inclusive boundary is permitted. A clock sample needs
no producer callback; missing activation and deadline miss latch separately from
invalid logical event sequences. The observer retains only the first timing miss;
it cannot be erased by late receipts. A degraded observation is the only modeled
response. It does not feed a watchdog or control an actuator.

Run `python3 tests/test_logical_progress_monitor.py`. Fixtures cover no producer
execution, recovery arrivals that cannot erase an earlier miss, running overrun,
out-of-order and duplicate reports, rollback, and inclusive equality.

OPEN: admitted context inventory and individual allocations (RT-002 / RT-019),
integration with independent native execution, bounded report/response timing,
watchdog ownership and physical reactions. This models one activation with a
logical fixture, not a physical 10 ms claim, a recurring scheduler or WCET.
