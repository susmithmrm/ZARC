<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Coordinated SIL Kit virtual ECU

The sensor and controller are independent local processes. Upstream SIL Kit 5.0.7 supplies the system controller and coordinated virtual time. At each 10 ms virtual step the sensor publishes actual input fields; the controller consumes only the prior-step sample and executes the original C thermal function. This respects the upstream guarantee concerning past timestamps rather than assuming delivery at the current timestamp.

Record source logical time and actual virtual consumption time. The fixture logical time is one virtual step behind so the stale and duplicate oracle remains comparable. Run nominal, stale, invalid and duplicate cases twice; compare exact host/oracle output and repeatability. Missing samples, duplicate generation, incorrect timestamps and incomplete execution fail the experiment.

See [simulation documentation](https://vectorgrp.github.io/sil-kit-docs/simulation/simulation.html), [utilities](https://vectorgrp.github.io/sil-kit-docs/utilities/utilities.html) and the [workflow](../.github/workflows/silkit-reference.yml). Include coordinated output in the [same-revision inventory](provider-inventory.md). The [recording exchange](silkit-reference.md) is a different experiment.

No physical latency, actuator, actual vehicle-network fidelity or multi-ECU portfolio is established. Review genuine CI artifacts and configuration before claiming execution; independent acceptance remains open.
