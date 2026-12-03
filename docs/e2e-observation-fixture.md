<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Historical observation checksum fixture

Candidate ZARC-CON-029 evidence: a pinned open-source
[autosar-e2e](https://autosar-e2e.readthedocs.io/en/stable/api.html) provider
protects the existing five-byte synthetic temperature/quality observation
from a native C reference recording. This is a fixed offline fixture using
the [AUTOSAR E2E Profile 5 checksum and counter](https://www.autosar.org/fileadmin/standards/R25-11/FO/AUTOSAR_FO_PRS_E2EProtocol.pdf#page=135)
subset. The fixture data ID has no allocation outside this test.

Each normal case preserves the exact five-byte observation, passes the
provider checksum check and matches an independent CPython CRC16
calculation. A normal counter sequence includes 255 to 0 wrap. The fixture
includes an invalid-quality observation, with no change to its quality flag.
The result does not imply a current measurement or control authority.

This does not test a safety-related path, a real receiver state machine,
runtime freshness, allocated residual error or behavior with physical timing.
Approved protection provider and configuration, independent review, selected
hardware and formal acceptance remain open.
