<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# ZARC documentation

**Choose a starting point.** ZARC connects automotive software engineering contracts, execution, observation and evidence. This library separates practical instructions from proposed architecture and assurance decisions.

## Start here

| Guide | Purpose |
|---|---|
| [Quick demonstration](demo.md) | Build, record, observe and compare the reference |
| [Requirements 5.0.0](requirements/5.0.0/README.md) | Controlled register, publications, approval and scope |
| [Architecture](architecture.md) | System boundaries, responsibilities and placement |
| [Quality and verification](quality.md) | Test layers, repeatability and evidence limits |
| [Implementation status](remaining-work.md) | Candidate mappings, gaps and next priorities |

The [public engineering portal](https://zarc-labs.github.io/ZARC/) renders this library at its checkout, including a searchable requirements explorer and recorded reference lab. See [case studies](portal-case-studies.md) for evaluator workflows.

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
| Seeded virtual providers | [QEMU](seeded-qemu.md) · [Renode](seeded-renode.md) · [SIL Kit](seeded-silkit.md) |
| Shared workflow and artifact reconciliation | [Combined provider execution](combined-provider.md) · [Provider inventory](provider-inventory.md) |
| Deterministic input variation and local session semantics | [Seeded scenarios and epochs](seeded-epoch.md) · [Native seeded scenarios](seeded-native.md) |
| Host timing samples and line/branch coverage | [Host measurement](host-measurement.md) · [Feature cost](feature-cost.md) |

## 03 · Observe and model

| Topic | Guide |
|---|---|
| Recorded 3D view and geometry | [Recorded observation](twin-reference.md) |
| Actual paced C execution | [Running reference](live-reference.md) · [Native twin stream](native-twin-stream.md) |
| Coherent observation groups, sessions and logical deadlines | [Observation links](observation-link.md) |
| Finite immutable transfer | [Recording stream](recording-stream.md) |
| Data exchange and distinct reader | [MDF](mdf-independent.md) |
| Mechanical, thermal and energy model | [Synthetic plant](plant-reference.md) |
| Upstream numerical models | [FMI](fmi-reference.md) · [Provider runtime](provider-runtime.md) · [Chrono controller loop](chrono-controller-loop.md) |
| Vehicle signal semantics | [VSS mapping](vss-mapping.md) · [VSS plant](vss-plant.md) |

## 04 · Engineering lifecycle and evidence

| Topic | Guide |
|---|---|
| Facts, change impact and topology | [Engineering tools](parallel-engineering.md) |
| Incident reproduction and logical coordination | [Incident and coordination](incident-coordination.md) |
| Supplier evidence, recipient decisions and correlation | [Scoped evidence](scoped-evidence.md) |
| Component metadata and fixture compatibility | [Component exchange](component-exchange.md) |
| Release-review declarations and dependency transition | [Release review inputs](release-review-inputs.md) |
| Requirements and source trace | [5.0.0 controlled register](requirements/5.0.0/README.md) · [Implementation registers](../requirements/README.md) · [2.0.0 candidate model](requirements-v2/REQUIREMENTS-MODEL.md) |
| Baseline and acceptance decisions | [5.0.0 approval record](requirements/5.0.0/approval.json) · [2.0.0 candidate review](requirements-v2/FREEZE-GATES.md) · [Assurance](assurance.md) |
| Provenance and review preparation | [Integration](integration.md) · [Review readiness](review-readiness.md) |
| Physical target preparation | [Build candidates](physical-build-candidates.md) · [Native build facts](native-build-facts.md) |
| Zonal allocations | [Zonal graph](zonal-graph.md) · [Observation catalog](observation-catalog.md) |
| Requirement applicability | [Applicability candidate](applicability-candidate.md) |
| Transactional observation persistence | [Observation store](observation-store.md) |
| Service lifecycle and diagnostic observation | [Lifecycle](service-lifecycle.md) · [Diagnostics](diagnostic-observation.md) |
| Public website and domain evaluation | [Portal build](../site/README.md) · [Domain decision](website-domain.md) |
| Contribution and disclosure | [Contributing](../CONTRIBUTING.md) · [Security](../SECURITY.md) |

**Evidence boundary:** a logical fixture match is not physical validation; a build is not execution; a mapping is not acceptance. Repository records and exact workflow artifacts take precedence over summaries.
