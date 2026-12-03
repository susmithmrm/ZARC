<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Bounded local transport provider

Candidate ZARC-CON-010: the [transport provider](../tools/transport_provider.py)
declares a byte payload bound, a slot limit per direction, the reject-new full
policy and nonblocking behavior. The local reference implements FIFO in two
independent directions.

Call `start()` to obtain a session, then use that session for readiness,
transmission, reception or stop. `send(A,...)` feeds `receive(B,...)`, and vice
versa. Transmission reports SENT only when the immutable payload is admitted,
FULL when the direction has no slots and INVALID_PAYLOAD for zero-length,
out-of-bound or non-bytes inputs. Receive reports EMPTY when the direction has no
pending data. Stop discards both directions and reports unavailable until start.
A new session never reads older buffered payloads and refuses older session
identities with STALE_SESSION.

Both ends share one trusted, single-threaded local owner. This is not a real
network or bus binding, link state, authenticated identity, deadline guarantee,
or independent peer result. Conformance on each selected real provider and its
declared capabilities remains open.

Run `python3 tests/test_transport_provider.py` for the local conformance cases.
