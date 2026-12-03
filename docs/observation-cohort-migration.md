<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Two-store host rollout fixture

ADOPT-028 preparation. Two real local SQLite observation stores stand in
for a dependency-ordered data cohort. Use the existing SQLite migration and
observe both actual databases after each action. The declared local order
requires the gateway role to reach schema 2 before the edge role; mixed 2/1
is allowed for this fixture. A missing edge database is explicitly
unavailable with no inferred image identity. A staged edge update which
cannot satisfy a stricter measurement-quality condition keeps its observed
prior store intact. The healthy fixture case selects the observed
migrated store and verifies both final schemas and retained data.

```sh
python tests/test_observation_cohort_migration.py
python tools/observation_cohort_migration.py
```

This does not coordinate real ECUs or an external rollout service. The
allowed windows and health rule are only test declarations. The experiment
does not interrupt activation, test network outages, certify mixed software
versions, or cover hardware. The accountable deployment policy owner must
approve the actual participant/dependency inventory, compatibility windows,
readiness, outage/older-version handling and recovery policy. Independent
SIL/HIL of that admitted configuration remains open.
