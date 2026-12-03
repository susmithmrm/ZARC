<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Native observation codec over a pseudoterminal

Candidate ZARC-CON-011 evidence: a Linux Python companion and a separate C
process exchange the existing five-byte temperature/quality profile bidirectionally
through an actual kernel pseudoterminal in raw mode. Python's standard-library
codec, native C codec and fixed golden bytes agree on signed lower/upper endpoints
and quality tags. An invalid-quality observation remains marked invalid; its raw
value is not a validated measurement. The sender splits its first write across a
record and coalesces the remainder, and the fixture repeats on a fresh
pseudoterminal in reverse record order.

Build with `cc -std=c17 -Wall -Wextra -Werror -Iinclude src/observation_codec.c tests/observation_pty_peer.c -o pty-peer`
and run `python3 tests/observation_pty_exchange.py ./pty-peer`. CI retains the
exact source and binary identities and the two-session report.

A pseudoterminal establishes local byte-stream and codec semantics only.
There is no physical serial port, baud/flow-control measurement, approved
target UART driver or link profile, product availability claim, or control
operation. Target UART configuration and HIL remain open.
