<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# SIL Kit recording exchange

This host-only experiment uses upstream [SIL Kit 5.0.7](https://github.com/vectorgrp/sil-kit/releases/tag/v5.0.7) and a separate CMake project. It checks exchange of an immutable reference record between two local processes through a registry on 127.0.0.1:8500. It is not a new middleware implementation.

The producer publishes a validated finite recording; the observer compares exact bytes and semantics. Process waits and payloads are bounded. Discovery retries repeat an observation, not a command. Retain the source recording, received bytes, upstream revisions and logs. See the [provider API](https://vectorgrp.github.io/sil-kit-docs/for-developers/developers.html) and [workflow](../.github/workflows/silkit-reference.yml).

This exchange experiment has no synchronized virtual-time claim. The separate [coordinated SIL Kit reference](silkit-coordinated.md) executes independent sensor and ECU participants under virtual time. Both are local disposable-lab candidates, not authenticated production transports, and expose no actuator route. Upstream license and dependency review and actual workflow evidence are required before admission.

Candidate trace: ZARC-ADOPT-047 / ZARC-ENG-010 / ZARC-VER-005.
