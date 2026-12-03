<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Local read-only diagnostic session

SVC-016: reuse the existing event policy and validated C reference recording. A declared local client profile limits read-only event or function-availability views. The owner explicitly sets availability; capacity, absolute session expiry, unique local session IDs and request scopes are bounded. Expiry and owner unavailability invalidate sessions. Tests exercise refused operations, unlisted clients, cross-client session mismatch, simultaneous session capacity, exact expiry, disconnect/reopen, immutable returned views and actual stale-fault reference evidence. Historical diagnostic views never become current measurements by opening a session.

This is a local single-owner contract tested by a separate test caller, not an independent external diagnostic client, UDS, DoIP, SOVD, authenticated authorization, remote service, actual scheduler or physical function inhibition. Production session and diagnostic provider integration, accountable authority and independent peer verification remain OPEN.
