<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Upstream numerical provider runtime

These experiments evaluate bounded upstream model execution without claiming a general simulation engine or a calibrated vehicle.

## FMI

The workflow builds only Dahlquist FMI 2.0 from the exact Reference-FMUs v0.0.39 source commit c8d4e6d90fa14be49d7622badf30e38eebea5e0a. The locally built artifact digest is passed to FMPy 0.3.26 in a bounded non-root network-disabled container with only model/results mounted. Retain source, compiler configuration, dependencies, image identity, digest and repeated fixed 100 ms Euler grid results. Observed digest is not independent integrity approval. Base-image digest and transitive lock remain review items; see [FMI contract](fmi-reference.md) and [runtime workflow](../.github/workflows/fmi-runtime.yml).

## Chrono

The selected official package is Chrono 9.0.0 linux-64 py310_4853. Force minus drag evaluated at the prior step drives a rigid body; actual position and velocity feed the lumped synthetic thermal and battery balance. Compare to the analytic reference at 10 ms using declared residual limits of 0.01 m/s, 0.1 m and 10 J. Repeat nominal; exercise rest and drag cases. Retain package/environment metadata and numerical residuals. See [Chrono body API](https://api.projectchrono.org/9.0.0/classchrono_1_1_ch_body.html), [installation](https://api.projectchrono.org/9.0.0/pychrono_installation.html) and [runtime workflow](../.github/workflows/chrono-runtime.yml).

The two experiments do not establish an integrated FMI-to-Chrono closed-loop system. Provider run artifacts, independent review, dependency/license decisions and calibrated physical correlation remain necessary.
