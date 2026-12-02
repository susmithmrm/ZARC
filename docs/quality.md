<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Quality and verification

Quality is assessed against declared behavior and configuration, not by the number of source files or a blanket assertion that the code is perfect. The following layers are deliberately separate.

## Verification layers

| Layer | What it checks | What it does not establish |
|---|---|---|
| Default host CTest suite | C thermal logic, composition, recording and replay, engineering tools, provider ingestion, seeded and epoch contracts, incident/coordination, scoped evidence, synthetic plant, FMI contract and VSS mapping | Actual external provider execution or physical qualification |
| Dedicated provider workflows | Actual execution using selected upstream environments and retained artifacts | Device fidelity outside the experiment |
| Combined provider workflow | Four virtual providers on one source revision, matching logical frames | Cross-provider seeded runs or fully coupled vehicle model |
| Browser workflow | Reference recording, actual local C producer, GLB/glTF round trip and bounded geometry | Calibrated geometry, vehicle feedback or production security |
| Host measurement and coverage | Observed process workload and instrumented line/branch counts | WCET, MCU power, MC/DC or endurance acceptance |
| Requirements validation | Structural trace, predecessor obligations, candidate inventory and open evidence states | Independent necessity, feasibility or product admission |
| Public documentation | Static build, repository/local navigation and browser layout checks | Technical or safety acceptance |

## Reproduce and inspect

Build the default host suite using the [quick start](../README.md). List CTest cases with ctest --test-dir build -N; run ctest --test-dir build --output-on-failure (add -C Debug for multi-config generators). Linux also runs the dependency-free host measurement regression. Optional external dependencies remain isolated in their dedicated workflow.

Read [GitHub Actions](https://github.com/zarc-labs/ZARC/actions) for exact workflow conclusions. An earlier green run is not proof of the current commit. Inspect the retained raw artifacts, configuration and source identity, and record deviations instead of filling missing evidence.

The [combined provider guide](combined-provider.md), [host measurements](host-measurement.md), [physical build candidates](physical-build-candidates.md) and [review readiness](review-readiness.md) define the remaining verification boundaries. A software source review does not replace independent product assessment.

## Documentation checks

The [site build guide](../site/README.md) describes the static website, current-register metrics and link validation. The website contains no external runtime scripts and never executes the reference controllers. Canonical Markdown remains in the repository; published summaries link back to exact engineering guides.
