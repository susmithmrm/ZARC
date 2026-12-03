<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Offline host OpenMetrics profile

Candidate ZARC-CON-027 evidence: the versioned
`zarc-historical-openmetrics-v1` profile is an optional host-only export of
one historical synthetic sample in [OpenMetrics 1.0 text](https://prometheus.io/docs/instrumenting/exposition_formats/#openmetrics-text-format).
It is not a mandatory controller dependency or a deployed HTTP scrape service.

Authority is read-only and historical. The profile exports fixture quality,
generation, and its reported temperature in degrees Celsius only when fixture
quality is valid. Invalid quality omits the temperature, so a prior value is
not copied into another artifact. A valid quality tag does not imply a
current or physical measurement. The exporter only reads admitted reference
recordings and creates a new artifact; no control or calibration is exposed.
Unknown profiles or unavailable generations produce no artifact.

CI builds the native C reference and verifies its recorded fixtures using the
pinned upstream Prometheus Python OpenMetrics parser, independent of the ZARC
formatter. The evidence includes checked, unavailable and refused cases and
exact source and binary identity. Formal admission, an authorized deployed
peer, sector protocol coverage and operational qualification remain open.
