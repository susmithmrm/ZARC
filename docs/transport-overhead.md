<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Loopback transport overhead baseline

ZARC-CON-013 candidate evidence: a bounded loopback client reads the exact
finite SSE replay from a native C reference recording. Each exchange accounts
for request bytes, response headers, body framing and canonical frame bytes.
HTTP application bytes exclude TCP/IP, retransmissions, transport encryption
and the physical line.

Five trials retain separate scripted times for SSE encoding, loopback connect
and read, and a distinct in-process queue exercise. These times overlap in
scope and are not additive. The queue admits two copies of a bounded reference
frame, refuses the next, then drains both. Its extent counts queued payload
bytes, not Python objects or kernel buffers. The queue is not in the HTTP path.
There is no production rate, stress load, timing guarantee or measured RT budget.

The utilization model multiplies measured application bytes per exchange by the
declared nominal exchange rate and divides by a caller-supplied application byte
budget, rounding up to permille. It can exceed 1000. This is offered application
load against a model input, not measured line utilization or an approved budget.

Run `python3 tools/transport_overhead.py recording.json --model-hz 5 --model-app-bytes-per-second 100000`
after generating the native C trace with `tools/reference_lab.py`. CI retains the
exact synthetic trace and the JSON accounting report. Allocation and validation
of processing, actual line and actual queue overhead on selected providers remain
open.
