<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Local transactional observation block candidate

SVC-010: one bounded host SQLite block stores the generation, temperature and quality of a benign observation, canonical SHA-256 integrity, strictly increasing generation, explicit unavailable default, versioned schema and transactional v1-to-v2 migration with unavailable quality. The existing SQLite engine provides rollback journal and FULL synchronous commit; a separate process exits with an uncommitted update and the prior committed observation is checked on reopen. Test actual C fixture samples, corrupt digest, unsupported schema, oversize database, invalid fields, duplicate generation and migration refusal. No write can replace an invalid existing block. The returned record is historical, not a current measurement or retained controller state.

This is a trusted local Linux host fixture. No MCU flash/EEPROM, physical power-cut behavior, endurance, redundancy, cryptographic origin authentication, storage-media guarantee or approved retention lifecycle is inferred. SQLite version and test logs are retained. The candidate does not add a storage runtime to the mandatory embedded core.
