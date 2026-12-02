<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Read-only reference recording stream

Candidate scope for ZARC-ADOPT-046: finite SSE transfer of actual recorded host or native_sim reference output. This does not execute a simulator in real time, synchronize clocks, establish physical signal identity, or provide vehicle control. It complements the offline viewer; browser integration remains open.

From a clean full checkout, build the existing reference executable, then:

    python tools/reference_lab.py build/zarc_record nominal build/record.json
    python tools/recording_stream.py build/record.json --port 8765

A local HTTP client can GET http://127.0.0.1:8765/events. The immutable recording metadata includes the provider, source and binary identity, logical clock, limitations and recording digest. Each frame carries the original logical timestamp and generation. The final complete event means the finite replay ended; it does not establish a fresh live observation. A valid Last-Event-ID resumes after that exact recording digest and generation. Reject mismatched or invalid cursors rather than substituting observations.

The service binds IPv4 loopback only, allows no write routes or cross-origin requests, checks the exact Host, limits each output to 256 KiB and uses a serial server and three-second socket-operation timeouts. It is not designed for remote, untrusted or production deployment; no authentication or transport-security claim. A same-machine process is not an independently authenticated identity. Replay is not paced and wall-clock delivery time is not a controller timebase. Browser disconnect/freshness semantics and live producer scheduling remain open.

Regression cases exercise actual C output, cursor boundaries, immutable snapshots, unknown routes, disallowed origins and methods. All independent review and acceptance remain OPEN / NOT RUN.
