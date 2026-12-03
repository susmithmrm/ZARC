<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Local read-only diagnostic session

SVC-016: reuse the existing event policy and validated C reference recording. A declared local client profile limits read-only event or function-availability views. The owner explicitly sets availability; capacity, absolute session expiry, unique local session IDs and request scopes are bounded. Expiry and owner unavailability invalidate sessions. Tests exercise refused operations, unlisted clients, cross-client session mismatch, simultaneous session capacity, exact expiry, disconnect/reopen, immutable returned views and actual stale-fault reference evidence. Historical diagnostic views never become current measurements by opening a session.

This is a local single-owner contract tested by a separate test caller, not an independent external diagnostic client, UDS, DoIP, SOVD, authenticated authorization, remote service, actual scheduler or physical function inhibition. Production session and diagnostic provider integration, accountable authority and independent peer verification remain OPEN.

## Versioned local service catalog

Candidate ZARC-ADOPT-017: `describe(client, session, version, now)` returns a deterministic, hashable JSON-compatible catalog for a currently active local session. Schema 1 lists only that client's admitted operations and their response names. Event readers receive configured event-to-diagnostic-code mappings; availability readers receive configured function identifiers. Do not treat either view as a current measurement. A ready owner with no matching session and an unavailable owner report distinct failure states; an active client requesting an unknown schema receives UNSUPPORTED_VERSION. The catalog is not ODX, an approved UDS service-ID map, or evidence from an independent diagnostic tester.
