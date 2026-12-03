<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Synthetic factory end-of-line unit record

Run `python tests/test_factory_unit_fixture.py`. The fixture correlates an explicitly declared part, firmware SHA-256, configuration SHA-256 and mandatory test list with a synthetic station observation, serial and optional predecessor serial. It retains declared and observed identities and test outcomes in returned records. Mismatch, duplicate accepted serial, missing/failed/unknown tests and invalid replacement linkage are unresolved. Unresolved records do not consume either identity. Malformed input is refused. Repeating the same inputs in a fresh station yields the same records.

This is a candidate for ADOPT-009, and only supports the factory-record portion of OUT-013. The station label and input digests are supplied fixture data, not authenticated identity or measured device contents. The synthetic accepted state is in-memory and single station; cross-station uniqueness, production provisioning, independent factory/service pilot, approved retention and secure storage, credential lifecycle (ASR-005) and actual authority remain open. No factory or product acceptance is claimed.
