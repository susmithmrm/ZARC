<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Native observation-profile arbitration

SYS-008 candidate. Three local Zephyr threads submit intents through a
three-slot static message queue. They propose changing only a synthetic
diagnostic display profile. Fixture producers derive their identifiers from
the current thread; this is not authenticated external tenancy or isolation.
The arbiter applies a whole bounded batch once; the most recent request has
no special privilege.

| Fixture requester | Precedence |
| --- | --- |
| Display supervisor | 2 |
| Observer A | 1 |
| Observer B | 1 |

If the highest-precedence proposals agree, their value becomes current.
Conflicting ties leave current profile unchanged. Stale batches and duplicate
requesters cannot commit, including when a valid higher-precedence intent was
already queued. The fixture controls batch assembly with kernel semaphores;
it does not define the product policy for clocks, arrival cutoffs, fairness
or concurrent submissions.

The executable checks all six arrival orders with a dominating supervisor,
both orders of an equal-rank conflict, equal-rank agreement, stale and
duplicate requests, and queue reconciliation. Build
`ports/zephyr/observation_arbitration` with `west build -b native_sim/native/64`
in the configured Zephyr 4.2 workspace. CI records source/provider identity,
configuration, digest and actual execution output. Physical resources,
actuator authority, selected integration and approved conflict policy remain open.
