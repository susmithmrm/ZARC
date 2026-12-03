<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Portable thermal numerical contract

RT-025 preparation for the reference thermal controller in `src/control.c`.
The controller accepts signed 32-bit integral millidegrees; its inclusive
operating profile is −40,000 to 125,000. It does not convert or round a sensor
value. Any quantization or rounding ahead of its typed input belongs to the
producer. It produces only 0 or 1000 unsigned 16-bit simulated permille, with
hysteresis around the configured signed thresholds. There is no floating-point
arithmetic or floating-point context dependency in this algorithm.

Timestamps and sequence numbers are unsigned 64-bit quantities. Age is
subtracted only after refusing a timestamp in the future; the maximum age is
inclusive. Neither time nor sequence wraps inside a session. A sequence wrap
is invalid; a regressing observer clock is invalid. No overflow recovery or
product-level behavior follows from this fixture.

The fixture uses 17 fixed cases with expected outcomes, including integer type
extremes, exact and one-past limits, and wrapped sequence. The workflow compiles
and executes the same production reference source and vectors with GCC and
Clang on x86-64 and AArch64 Linux hosts, retaining runtime output, exact source,
compiler identity, architecture and flags. This does not substitute for
selected MCU builds/runs, approved cross-algorithm scope or independent review.
