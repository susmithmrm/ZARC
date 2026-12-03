<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Native reserved core queue capacity

RT-014 candidate. A Zephyr native_sim fixture allocates two static kernel
message queues: eight bulk slots and two core slots. A separate producer makes
256 no-wait bulk offers per phase. It reaches sustained bulk saturation before
the two core offers. A third core offer is explicitly refused. The remainder
of the bulk offers proceeds while both core requests remain queued. The test
checks both occupancies, drains independently, compares every retained value
in FIFO order, then repeats four times to prove capacity is restored each time.

Expected accounting: 1,024 bulk offers (32 admitted, 992 refused) and three core
offers per phase (eight admitted, four refused in total). Core entries never
displace accepted bulk data, and bulk entries never occupy core storage.
Existing references to reserved observation retention are distinct: this fixture
exercises the native kernel's separate message queues for synthetic request
admission, not retention policy.

Build `ports/zephyr/reserved_capacity` with `west build -b native_sim/native/64`
in the configured Zephyr 4.2 workspace. CI records actual build/run output,
provider and source identities, configuration, and binary digest. The barriers
are for deterministic test ordering, not product scheduling. There is no
approved time budget, physical measurement, concurrent-core-producer proof
or production admission resource allocation.
