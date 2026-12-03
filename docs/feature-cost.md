<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Matched host feature cost candidate

ENG-028: compare the already selected actual feature-on/off Release ELF fixture on one runner with the same compiler, declared CMake flags and project source directory. Retain each binary/cache identity, exact mandatory core oracle, GNU size text/data/bss section counts, actual file size, alternating paired process wall time and child CPU deltas (100 pairs after five warmups each). Report signed on-minus-off deltas, raw samples, median, nearest-rank p95, min/max and observed range. Feature-on emits extra output, so the paired measurement includes output capture and startup; it does not isolate a micro-operation. GNU size is not measured physical memory. Power, energy, embedded RAM/flash and calibrated uncertainty are explicitly unavailable. No claim of superiority, WCET, independent benchmark or formal acceptance.
