<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Native interrupt-context handoff

RT-003 candidate. Zephyr native_sim's IRQ offload runs the actual fixture
handler in interrupt context. The handler makes exactly one fixed-size
`k_msgq_put(..., K_NO_WAIT)` attempt with a four-byte sequence value into a
four-entry static queue. It updates bounded test accounting, has no loops or
retries, and calls no remote communication, storage or allocation code. The
thread-side fixture waits for no worker: it synchronously triggers 16
interrupt invocations, then checks the four accepted FIFO records and 12
explicit full-queue refusals. A seventeenth invocation succeeds after drain.
Offload scaffolding is test infrastructure, not an interrupt source or part of
the measured handler body.

The retained min/max native-cycle samples cover the handler body from its
first timestamp through queue admission and disposition accounting. They
exclude interrupt entry/return and sample recording. The native timer may not
advance within these code paths; zero is retained rather than interpreted as
zero hardware duration. Samples are observations, not a physical bound or
proof about nested or concurrent service.

Build `ports/zephyr/isr_budget` using `west build -b native_sim/native/64` in the
configured Zephyr 4.2 workspace. CI retains exact source and provider identity,
configuration, digest and actual build/run output. The acceptance handoff is
to identify the selected physical interrupt source and complete ISR call
path, establish an approved worst-case budget, and capture independent
entry/exit timing under approved representative and maximum interference
loads on the benign target. Hardware evidence and independent review remain open.
