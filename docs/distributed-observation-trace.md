<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Distributed synthetic observation trace

This local evidence tool addresses a candidate slice of ZARC-CON-032. Join controller and peer observations by a caller-assigned interaction ID, preserving each endpoint's epoch, sequence, local timestamp and caller-supplied uncertainty. Sequence gaps are reported as ranges, and an interaction without an endpoint span lists that span explicitly. Restart opens a new epoch without allowing the retired epoch to be reused. No time alignment, latency measurement or authority over observed endpoints is implied.

Supply a JSON list on standard input to `python tools/distributed_observation_trace.py`. Each synthetic span must contain exactly the following fields:

```json
[
  {"trace":"a","endpoint":"controller","epoch":"c0","sequence":0,"tick":1000,"uncertainty":2},
  {"trace":"a","endpoint":"peer","epoch":"p0","sequence":0,"tick":10,"uncertainty":7}
]
```

Ticks and uncertainties are in the endpoint's own units. Each endpoint/epoch starts sequence numbering at zero; observations must be supplied in increasing endpoint-local sequence order. Other endpoints may interleave arbitrarily. A trace ID identifies one interaction and must not be reused to identify another. Only one span per endpoint is admitted for each interaction. Input is capped at 64 KiB and 128 spans. Invalid input is rejected with a nonzero exit code and no report.

Run `python tests/test_distributed_observation_trace.py` for CLI fixtures. This is offline synthetic evidence, not an instrumented provider path. Live or virtual independent endpoint capture, authority/provenance, selected host integration, clock uncertainty derivation and allocated control-budget measurement remain open.
