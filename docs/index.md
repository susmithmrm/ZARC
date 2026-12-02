<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# ZARC documentation

**Choose a starting point.** ZARC connects automotive software engineering contracts, execution, observation and evidence. This library separates practical instructions from proposed architecture and assurance decisions.

## Start here

| Guide | Purpose |
|---|---|
| [Quick demonstration](demo.md) | Build, record, observe and compare the reference |
| [Architecture](architecture.md) | System boundaries, responsibilities and placement |
| [Quality and verification](quality.md) | Test layers, repeatability and evidence limits |
| [Implementation status](remaining-work.md) | Candidate mappings, gaps and next priorities |

## 01 · Design and composition

| Topic | Guide |
|---|---|
| Interface identity, local authority and time | [Contracts](contracts.md) |
| Exact package and typed-port resolution | [Composition](composition.md) |
| Development gates and allocation | [Delivery sequence](delivery.md) |
| Comparative experiments | [Evaluation](evaluation.md) |

## 02 · Execute and compare

| Topic | Guide |
|---|---|
| Host, native simulation and QEMU | [Reference laboratory](reference-lab.md) |
| Native operating-system execution | [Zephyr](../ports/zephyr/README.md) |
| Virtual STM32 experiment | [Renode](renode-reference.md) |
| Recording exchange and independent virtual participants | [SIL Kit exchange](silkit-reference.md) · [Coordinated SIL Kit](silkit-coordinated.md) |
| Shared workflow and artifact reconciliation | [Combined provider execution](combined-provider.md) · [Provider inventory](provider-inventory.md) |
| Deterministic input variation and local session semantics | [Seeded scenarios and epochs](seeded-epoch.md) |
| Host timing samples and line/branch coverage | [Host measurement](host-measurement.md) |

## 03 · Observe and model

| Topic | Guide |
|---|---|
| Recorded 3D view and geometry | [Recorded observation](twin-reference.md) |
| Actual paced C execution | [Running reference](live-reference.md) |
| Coherent observation groups, sessions and logical deadlines | [Observation links](observation-link.md) |
| Finite immutable transfer | [Recording stream](recording-stream.md) |
| Data exchange and distinct reader | [MDF](mdf-independent.md) |
| Mechanical, thermal and energy model | [Synthetic plant](plant-reference.md) |
| Upstream numerical models | [FMI](fmi-reference.md) · [Provider runtime](provider-runtime.md) |
| Vehicle signal semantics | [VSS mapping](vss-mapping.md) · [VSS plant](vss-plant.md) |

## 04 · Engineering lifecycle and evidence

| Topic | Guide |
|---|---|
| Facts, change impact and topology | [Engineering tools](parallel-engineering.md) |
| Incident reproduction and logical coordination | [Incident and coordination](incident-coordination.md) |
| Supplier evidence, recipient decisions and correlation | [Scoped evidence](scoped-evidence.md) |
| Component metadata and fixture compatibility | [Component exchange](component-exchange.md) |
| Release-review declarations and dependency transition | [Release review inputs](release-review-inputs.md) |
| Requirements and source trace | [Registers](../requirements/README.md) · [Candidate model](requirements-v2/REQUIREMENTS-MODEL.md) |
| Baseline and acceptance decisions | [Freeze gates](requirements-v2/FREEZE-GATES.md) · [Assurance](assurance.md) |
| Provenance and review preparation | [Integration](integration.md) · [Review readiness](review-readiness.md) |
| Physical target preparation | [Build candidates](physical-build-candidates.md) |
| Contribution and disclosure | [Contributing](../CONTRIBUTING.md) · [Security](../SECURITY.md) |

**Evidence boundary:** a logical fixture match is not physical validation; a build is not execution; a mapping is not acceptance. Repository records and exact workflow artifacts take precedence over summaries.
