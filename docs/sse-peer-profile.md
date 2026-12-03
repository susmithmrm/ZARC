<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Finite recorded SSE peer profile

Candidate ZARC-ENG-034 evidence: the exact local, read-only recording stream
generated from a native C fixture is consumed using two upstream EventSource
implementations. [Node.js EventSource](https://nodejs.org/download/release/latest-v24.x/docs/api/globals.html#class-eventsource)
requires its experimental flag. Chromium supplies the browser implementation.
The probe compares its delivered event data, event IDs and end marker with
Node.js and the exact native recording. Playwright drives Chromium but does not
parse the SSE feed.

| Peer fixture | Subset checked by the probe | Not checked here |
|---|---|---|
| Node.js EventSource | Initial finite replay; typed event ordering and frame identities | Native cursor reconnect |
| Chromium EventSource | Initial finite replay; typed event ordering and frame identities; native reconnect at final cursor with zero repeated frames | Mid-stream interruption and replay from a partial cursor |

The peer report retains exact runtime versions and source, binary and recording
identity. A feature outside a tested subset remains unverified, not necessarily
incompatible. This scope does not admit a deployed interface, authenticated
transport, live observations or cross-provider, physical or standard conformance.
An independent review and any required production admission remain open.
