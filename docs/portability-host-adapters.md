<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Same-artifact host integration paths

HOST-012 candidate: the same paced thermal controller executable runs through a direct process with newline-delimited JSON and through the existing read-only loopback live server, which starts a fresh execution and returns server-sent events. Both paths use the same unmodified C program and all four fault/nominal scenarios. The tool checks all 20 logical frames against the fixed oracle and against each other, validates executable and source identity, and does not treat adapter metadata as part of the controller state. Unlike recorded replay, the live adapter executes the controller after the request.

| Path | Adapter boundary |
|---|---|
| Direct process | Caller starts the exact local binary with a fixed scenario, checks its exit and consumes framed stdout. |
| Live loopback | Local read-only endpoint starts that same binary with an operator-selected scenario, wraps results in a new execution identity and bounded cursors, and refuses a write method. It adds no vehicle or actuator authority. |

From a clean checkout, reproduce the [host workflow](../.github/workflows/host-adapter-comparison.yml) with:

    mkdir -p build
    cc -std=c17 -O2 -Wall -Wextra -Wpedantic -Werror -DZARC_PACED_REFERENCE \
      -Iinclude src/control.c examples/thermal/record.c -o build/zarc_adapter_record
    python tools/host_adapter_comparison.py build/zarc_adapter_record build/host-adapter-comparison
    python tests/test_host_adapter_evidence.py build/host-adapter-comparison -v

CI retains direct output, raw live envelopes, write-method refusal, logical comparison, and the compiler and exact artifact identities. The result is two selected reference **integration paths on the same host OS**, not two distinct OS or target configurations, an SDV production authority model, safety isolation, real-time measurements, or evidence of remote transport. Those, plus independent acceptance, remain open. No hardware runs.
