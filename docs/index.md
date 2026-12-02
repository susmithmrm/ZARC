<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# ZARC documentation

ZARC is an engineering platform for assembling, executing and verifying automotive and off-highway software on explicitly admitted configurations. Start with the problem and constraints, then select the appropriate execution or verification path. The current reference is deliberately small; broader portfolio goals remain subject to evidence.

## Engineering and architecture

- [Architecture](architecture.md): system boundaries and allocation.
- [Contracts](contracts.md): identities, data, time, local authority and resources.
- [Composition](composition.md): deterministic resolution of a single-node plan.
- [Engineering facts, change impact and topology](parallel-engineering.md): scoped engineering tools.
- [Scoped evidence and correlation](scoped-evidence.md), [incident reproduction and logical coordination](incident-coordination.md), and [host measurement and coverage](host-measurement.md).
- [Delivery sequence](delivery.md) and [comparative evaluation](evaluation.md): proposed development and assessment.

## Run and observe

- [Demonstration](demo.md) and [reference laboratory](reference-lab.md).
- [Zephyr](../ports/zephyr/README.md), [Renode](renode-reference.md), [SIL Kit recording exchange](silkit-reference.md), [coordinated SIL Kit](silkit-coordinated.md).
- [Seeded scenarios and ordered observation epochs](seeded-epoch.md): reproducible input variation and local session semantics.
- [Combined provider execution](combined-provider.md): one workflow, four virtual providers and same-run reconciliation.
- [Provider evidence inventory](provider-inventory.md): same-revision comparisons.
- [Recorded 3D observation](twin-reference.md), [running observation](live-reference.md), [finite recording stream](recording-stream.md), [independent MDF reader](mdf-independent.md).
- [Synthetic plant](plant-reference.md), [FMI](fmi-reference.md), [provider runtime](provider-runtime.md), [VSS mapping](vss-mapping.md) and [VSS plant](vss-plant.md).

## Evidence and decisions

- [Requirements](../requirements/README.md), [candidate model](requirements-v2/REQUIREMENTS-MODEL.md) and [freeze gates](requirements-v2/FREEZE-GATES.md).
- [Current status](remaining-work.md), [integration provenance](integration.md) and [review readiness](review-readiness.md).
- [Physical build candidates](physical-build-candidates.md), [assurance](assurance.md) and [contribution rules](../CONTRIBUTING.md).

**Read evidence according to its scope.** A logical fixture match is not physical validation; a build is not execution; a mapping is not acceptance. Repository records and exact workflow artifacts take precedence over summaries.
