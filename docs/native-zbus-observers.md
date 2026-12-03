<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Native zbus notification and observer budget

RT-018 candidate. This fixture uses one actual Zephyr zbus channel with a
four-byte latest value, one inline listener, and one subscriber with a
single queued channel pointer. The listener executes in the publishing
thread and only reads the channel's protected latest value and updates a
bounded diagnostic sample. Its work is included in publish cost. The
subscriber consumes notifications in a separate thread with a declared
2 KiB stack request. This is not a copy-per-notification message subscriber.

The first publication writes 11 and fills the notification queue. The
fixture prevents the subscriber from running during the second publication.
The second writes 22 and calls the listener, but times out trying to enqueue
another channel pointer. Publication failure is therefore not a rollback.
The subscriber receives the first notification and reads the latest value,
22; a second read of the notification queue times out. Both full publisher
and empty consumer use 15 ms timeout requests, with a separate 500 ms
fixture stop bound. Initial publish and actual channel read use no-wait.

The executable verifies observer contexts, resource counts, last value and
timeout dispositions. It retains native ticks for immediate publish, maximum
of two inline listener samples and both timeout paths. Samples can be zero
where the simulated timer does not advance. The fixture records no physical
WCET, admission budget, configured product channel inventory, ISR path,
concurrent publisher contention, or general delivery guarantee.
