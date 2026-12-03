<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Measured synthetic AI host fixture

ADOPT-070 partial candidate. Run `python3 tools/ai_host_benchmark.py`. Reuse the pinned 49-input int8 affine workload, checking every measured batch against the functional fixture. Record host batch wall times and variance range after three warm-ups. Measure peak Python allocations in a separate traced batch; this is not process RSS or embedded RAM. Timing includes fixture preprocessing and Python execution, not startup. Correctness refers only to the fixture and its declared threshold margin. Energy, independent reproduction, target measurements, MLPerf participation, and acceptance remain open.
