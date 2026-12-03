<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Native lifecycle ownership matrix

SYS-005 candidate. The fixture executes four dedicated owner threads in Zephyr
native_sim. Transition authority is determined by the executing thread object,
not by an asserted role in a request. Each domain has an independent legal state
pair. No transition changes another domain.

| Domain | Assigned owner | Allowed fixture states |
| --- | --- | --- |
| Vehicle model | Vehicle owner thread | PARKED, READY |
| Physical resource model | Resource owner thread | FREE, RESERVED |
| VM model | VM owner thread | STOPPED, RUNNING |
| Service | Service owner thread | DISABLED, AVAILABLE |

The test exercises all 16 owner/domain assignments. Four owner transitions are
admitted, twelve cross-owner transitions are refused. A foreign state and a
duplicate request fail without changing any domain. The VM model then cycles
STOPPED to RUNNING without changing the other three states. The fixture
serializes requests through kernel semaphores. This is not a racing-request
arbiter or an externally authenticated identity boundary.

Build `ports/zephyr/lifecycle_authority` with `west build -b native_sim/native/64`
in the configured Zephyr 4.2 workspace. CI retains exact provider/source identity,
configuration, digest and actual execution. This model never drives a vehicle,
claims a real resource, or starts a real VM. Product modes, owner assignment,
transition authority review, real host/vehicle integration and physical
acceptance remain open.
