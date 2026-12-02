# Assurance, security and release

## Evidence model

Each claim must identify its requirement, exact source revision, resolved dependencies, build configuration, hardware identity where relevant, assumptions, method, raw results, reviewer and decision. Keep results immutable and distinguish observed data from conclusions. A source mapping is not a passed test. A passed test is not a release authorization.

A change-impact analysis follows dependencies across interfaces, resource budgets, timing, toolchain, hardware, network, safety assumptions and security controls. Evidence may be reused only when applicability is established and accepted by the responsible assessor. Otherwise repeat or replace the affected verification.

## Safety and availability

The vehicle program determines hazards, safety goals, integrity allocations and operating conditions. Evaluate freedom from interference, timing, independent supervision, failure detection, common-cause failures, power and reset behavior, communication loss and safe or degraded states. ISO 26262 and ISO 21448 applicability is assessed by the responsible program; ZARC makes no compliance or certification claim.

## Security and privacy

Define assets, trust boundaries, threat analysis, least privilege, secure identity, key lifecycle, authenticated updates, isolation, diagnostic access, vulnerability handling and data minimization. Use reviewed platform cryptography and boot facilities rather than inventing cryptographic primitives. Treat observation, development and service channels as distinct permissions. Assess ISO/SAE 21434 and applicable UNECE R155/R156 obligations at the vehicle-program level.

## Release and service

A release must bind artifact digests, dependencies, configuration, target identity, compatibility and acceptance decisions. Define interruption recovery, state migration, rollback restrictions and authorization before any update. Validate on representative hardware, including power interruption and loss of communication. Establish maintenance ownership, vulnerability response, spare and replacement policies, diagnostic access and end-of-support procedures.

AI-generated code and advisory outputs are subject to the same engineering review as other inputs. Under frozen Z12 ZARC-ADOPT-054, local or external advisory AI has no direct physical-resource authority. Independently allocated deterministic functions continue when inference is unavailable, expired or failed. A safety-related learned function needs its own lifecycle, data governance, performance envelope and independent assurance.

## Admission states

Proposed: requirement or design exists.
Implemented: reviewed implementation exists.
Verified: applicable evidence supports the specified behavior.
Admitted: accountable configuration-specific acceptance exists.

The [2.0.0 candidate](requirements-v2/Z12.csv) and [current allocation](../requirements/IMPLEMENTATION-ALLOCATION.csv) are proposed, with evidence NOT RUN. Published 1.1.0 and configuration-specific evidence govern acceptance until a successor freeze. Evidence offered across organizations requires provenance, scope, applicable assumptions and a separate recipient decision; unknown impact remains OPEN.
