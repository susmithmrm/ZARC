<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Offline observation state-schema activation

ASR-030 preparation. Use the existing SQLite observation writer and v1-to-v2
migration on actual data files. Run an offline fixture with two explicit
slots. Verify the selected file digest, its stored schema and generation,
retained temperature, and migrated unavailable quality. Probe a separate
unrelated local store and compare its content before and after the switch.

```sh
python tests/test_observation_data_activation.py
python tools/observation_data_activation.py
```

The deliberately stricter failed-health case requires measurement quality
which retained data cannot provide. Its local selector returns to the intact
prior v1 file, verified byte-for-byte, rather than inventing measurement
quality or modifying that file. A distinct actual SQLite file with an
unsupported schema is refused without reselection or mutation.

The boundary is one disposable host data file with a test-only selector,
not authenticated update authority, active control, production boot, flash,
power-loss testing, or durable multi-unit transactions. A separate local
store remaining readable is not proof of other ECU functions. Approved
admission, approved recovery, physical evidence and independent review remain
open.
