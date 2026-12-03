<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Observed host-data interruption recovery

ASR-007 preparation. Run the existing SQLite v1→v2 migration in a child
process with a fresh disposable database for every case. The parent
terminates the child only after receiving a marker from the exact selected
SQLite statement. Reopen using the existing reader. Before commit the
expected schema and state are the prior version; after commit the version
and block both reflect the new schema, with migrated quality unavailable.

```sh
python tests/test_observation_interruption_recovery.py
python tools/observation_interruption_recovery.py
```

Four checkpoints: transaction begun before a write, new payload before schema
write, payload and schema staged before commit, and commit returned before
connection close. The report retains exit cause, actual reopened schema and
content, file digests, and whether a journal existed before reopen. It does
not interrupt inside SQLite's COMMIT implementation, infer crash durability
from rename, or exercise a power cut, boot chain, flash, firmware, network,
or deployed service. Policy for actual admitted devices and storage, approved
recovery disposition, coverage of their durable boundaries and independent
review remain open.
