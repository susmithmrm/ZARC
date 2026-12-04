<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Local observation-broker quota

HOST-003 candidate. A Linux observation broker accepts only a fixed-size
read-only snapshot token on declared private connected Unix datagram peers.
The fixture admits at most two pending requests per peer in a four-slot
shared pool. Bulk peers together may use three slots, leaving one available
for the declared core peer. Core requests may share currently unused slots,
but never bypass the per-peer or global limits. No pending state is allocated
for an invalid token or an explicit refusal. Completing a pending ticket makes
its slot reusable; completing the same ticket twice is refused.

Run `python3 tests/test_observation_broker_quota.py` on Linux. Tests send actual
datagrams from child processes over private socket pairs, with distinct
descriptor-to-peer associations and a scheduled admission sequence. They verify
quota, reserve and global saturation independently, then re-admission after
completion. This is shared admission capacity, not a physical or virtual
transport path, process-authenticated identity, fair scheduling guarantee
or agreed production load. Real guest policy, broker resource budgets,
selected link/identity trust, performance and independent approval remain open.
