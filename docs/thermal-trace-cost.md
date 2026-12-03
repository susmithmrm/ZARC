<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Matched host thermal trace overhead

RT-033 partial candidate: run `python3 tools/thermal_trace_cost.py` from a clean Linux/GCC checkout. Two binaries compile the actual portable C controller and exact shared thermal inputs on one host. The only build-option difference is the trace selector. Both execute the same 20,000 steps and must match a fixed complete result oracle. Trace-on emits and validates 100,000 ordered bytes, while trace-off emits none. Each binary is hashed and identified separately; the compiled instrumented binary is not substituted for the uninstrumented binary.

Measurements keep GNU ELF text/data/BSS, file size, alternating same-host process wall and child CPU time, captured bytes and end-to-end observed collection throughput. The report retains signed paired deltas and exact build identities. Collection timing includes process startup and pipe capture, and host ELF sizes are not target RAM/flash. No calibrated timing, target link throughput, stack/heap measurement, WCET, energy, approved trace policy or acceptance. The 4 KiB trace buffer belongs to the standalone instrumented harness, not the controller API.
