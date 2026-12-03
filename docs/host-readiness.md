<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Readiness of a local recorded-observation service

ZARC-HOST-005 candidate: [the local host observer](../tools/host_readiness.py)
checks the existing loopback replay service with one bounded read-only GET. It
marks the replay service READY only if the response is the exact finite stream
for an admitted reference recording. A different recording, wrong response
type, excessive body or unavailable listener cannot be considered ready. Every
snapshot separately reports no physical source and no control capability, even
when the recorded service is READY. There is no last-known-ready fallback.

The fixture starts the actual local replay server over native C recording
output and checks a listener that has not begun serving, a ready exact replay,
a different native recording, and a stopped server. Replay identity detects an
unexpected recording, not an authenticated peer or physical source. The local
host observer makes no transport deadline or live telemetry claim.

Run `python3 tests/test_host_readiness.py build/zarc_record` after building the
native reference. This does not select or qualify a deployed SDV mapping or
demonstrate physical readiness; those integration requirements remain open.
