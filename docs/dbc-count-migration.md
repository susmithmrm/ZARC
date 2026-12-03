<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Offline count-signal migration fixture

SUP-006 candidate, scoped to one original MIT-licensed synthetic DBC fixture. [Vector's overview](https://elearning.vector.com/mod/glossary/showentry.php?eid=1734) describes DBC as a way to identify data and express scaling and offsets. This project is not a DBC-standard implementation or distribution of vendor material.

```sh
python tools/dbc_count_migration.py lab/dbc-migration/bench-count.dbc 733764e6116650005ee4549b5ab79f86552d26a5b86de89752692f3509d963ad
```

The migration preserves source version, names, node roles, frame identifier and length, signal offset/width/ordering, unsigned type, integer scaling and offset, physical range and unit. It translates the contract into an actual ZARC composition-v2 plan and passes it through the existing composition validator. Frame encoding metadata and aliases remain in the report because a native composition contract alone cannot represent them.

Only one standard frame, one unsigned Intel-order count signal, one transmitter/receiver pair and an exact integral positive-scale range bounded to 0–1000 are admitted. Unsupported statements, additional signals, fractional or mismatched ranges, ambiguous roles and unhandled unit or layout refuse the whole document. Absent initial and invalid values are explicit nulls; present attributes are deliberately refused rather than silently changed. Native quality/clock/timing and demonstration resource declarations are explicit fixture placeholders, not inherited DBC semantics.

No CAN sending, bus binding, electrical or timing conformance, network authority or automatic product admission. Use only a lawful authorized fixture. Other formats, selected production mappings, independent review and acceptance remain open.
