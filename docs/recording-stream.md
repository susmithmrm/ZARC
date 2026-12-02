<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Finite read-only recording stream

A finite server-sent events (SSE) stream transfers immutable host or native_sim reference frames. It does not start a simulator, synchronize clocks or establish a fresh live observation. For paced actual C execution use [running observation](live-reference.md).

Build the host reference, then run:

    python tools/reference_lab.py build/zarc_record nominal build/record.json
    python tools/recording_stream.py build/record.json --port 8765

A local HTTP client can read http://127.0.0.1:8765/events. Metadata includes provider, source and binary identity, logical clock, limitations and recording digest. Frames retain original logical timestamp and generation. Completion means replay ended. Last-Event-ID can resume after the exact recording digest and generation; invalid or mismatched cursors are rejected.

The reference server is IPv4-loopback-only, serial, validates the exact Host, disallows write routes and cross-origin requests, bounds each output to 256 KiB and uses three-second socket-operation timeouts. No production service, authentication or transport-security claim exists. Delivery wall time is not a controller timebase.

Regression coverage includes actual C output, cursor boundaries, immutable snapshots, unknown routes, disallowed origins and methods. Browser integration of this finite replay mode is separate from the running reference browser path. Candidate ZARC-ADOPT-046; independent review and acceptance remain open.
