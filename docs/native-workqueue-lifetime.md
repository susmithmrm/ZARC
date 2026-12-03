<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Native workqueue occurrence and buffer lifetime

RT-017/020 candidate: a private Zephyr work queue is deliberately held up by a
gated fixture handler while seven identical notifications target one work item.
Five occurrences are accounted for in the fixture's retained count; two are
accounted for in its explicit overflow count. The six coalesced submissions
must not affect those counts. The item actually executes once for the burst.

The fixture uses one immutable generation-tagged buffer with a single lease owner.
It refuses reuse while the item is queued and while it actually runs. The owner
releases only after `k_work_flush` synchronizes completion or after
`k_work_cancel_sync` synchronizes cancellation of deterministically queued work.
After cancellation, the next generation must execute with the new contents
and the canceled generation must not execute. The queue is drained before the
final assertion.

Run the fixture with `west build -b native_sim/native/64 ports/zephyr/workqueue_lifetime`
in the configured Zephyr 4.2 workspace, then run `build/zephyr/zephyr.exe`
with a process time limit. CI retains the exact ZARC/Zephyr identities, frozen
manifest, native configuration, binary digest and output, checking both the
assertion marker and Zephyr test status.

This is a serialized-producer, simulated-runtime fixture. The occurrence count
and overflow policy do not preserve individually identified events or implement
a general intake path. Selected physical contexts, concurrent producers,
cancellation while already running, and independent allocation review remain open.
The semaphore bounds only prevent a stalled test, and are not timing evidence.
