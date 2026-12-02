<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Assurance and release boundaries

ZARC keeps four distinct decisions: proposed design, reviewed implementation, applicable verification and accountable configuration-specific admission. A source mapping is not a test result; a test result is not release approval. The [approved requirements](../requirements/README.md) govern obligations, and the 2.0.0 candidate remains under review.

## Evidence contract

Record requirement ID, exact source revision, dependencies, configuration, target identity, assumptions, method, raw results, uncertainty, reviewer and decision. Retain immutable evidence and distinguish observation from inference. Reuse requires a reviewed applicability decision across interfaces, resource bounds, timing, tools, hardware, networks, safety and security assumptions. Unknown impact remains open.

## Safety and security responsibilities

The vehicle program owns hazards, safety goals, integrity allocations and operating conditions, including interference, supervision, common-cause failures, power/reset, communication loss and degraded states. ISO 26262 and ISO 21448 applicability is program-specific.

Allocate assets, trust boundaries, identity, least privilege, key lifecycle, secure boot/update, isolation, diagnostics, vulnerability management and data minimization. Prefer reviewed platform cryptography. Separate observation, development, service and control permissions. ISO/SAE 21434 and UNECE R155/R156 applicability is assessed by the responsible program. ZARC claims no certification or regulatory conformity.

## Lifecycle admission

Bind artifacts to digest, configuration, dependencies, target, compatibility and decisions; verify interruption recovery, migration and rollback constraints on representative hardware. Define maintenance, diagnostics, vulnerability response, replacement and end-of-support ownership.

AI-generated contributions follow the same review obligations. Advisory AI has no direct physical-resource authority (ZARC-ADOPT-054); deterministic allocated behavior remains independent of inference availability. Learned safety-related functions require their own lifecycle and independent assessment.

[Current mapping](../requirements/CURRENT-IMPLEMENTATION.csv) and [review readiness](review-readiness.md) distinguish candidate paths from acceptance. Cross-organization evidence needs provenance, scope and recipient review.
