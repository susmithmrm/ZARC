<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Independent review and physical verification preparation

This guide prepares evidence; it does not change Z12 requirements, thresholds or approval scope. No independent signature, hardware run or publication authorization is asserted.

## Review decisions

| Gate | Evidence to return |
|---|---|
| F0 | Source revisions, lawful access, rights and source disposition |
| F1 | Independent role/organization, disclosure agreement, scoped need or rejection, evidence, alternatives and pilot conditions |
| F2 | Per-ID necessity, atomicity, conflict/overlap, allocation, applicability, measurable acceptance, predecessor disposition and rationale |
| F3 | Target/configuration, approved constraints, uncertainty, applicable licensed standard/edition, permitted clause references, allocations, test plan and reviewer |
| F4 | Exact revisions, scope, reconciled trace, design allocation and release-validator decision |
| F5 | Owner and independent reviewer decision, scope, unresolved dispositions, evidence IDs and required CI |
| F6 | Approved immutable publication, tag, archive hash, release notes, manifest and change control |

Record reviewer identity, independence/conflicts, date, scope, revision, accepted/rejected/needs-revision decision and evidence locator. Use [REVIEW-PLAN.csv](requirements-v2/REVIEW-PLAN.csv). Never synthesize reviewer results. Public benchmarks are not independent customer validation. Prioritize uncovered Tier2/3 SMEs, fleet/independent repair, manufacturing/EOL, bodybuilders/retrofitters, laboratories/assessors and regional manufacturers/integrators in Latin America, Africa and the Middle East. Ask about unmet needs, workflow, alternatives, cost/effort, constraints and acceptance criteria; no outreach is claimed.

## Physical portability experiment

For ZARC-PL-006 use two independently sourced vendor boards, pinned Zephyr/toolchain, reviewed fixtures and benign loads, no vehicle actuator or safety decision.

| Stage | Required evidence |
|---|---|
| Bench | Board/MCU revision, serial alias, power limits, lab owner, fixture drawing, calibrated instruments and procedure |
| Build | Source/tree identity, resolved west manifest, configuration, binary digest, compiler flags and common-source diff |
| Logical execution | Four shared fixtures on both physical targets with raw outputs compared against oracle and native_sim |
| Measurements | Actual timing, footprint and applicable interface behavior; preapproved tolerance and uncertainty |
| Portability | Independent report, confined target-specific changes, elapsed effort and gaps |
| Correlation | ZARC-ENG-012 and VER-005: equivalent stimuli, model limits, physical measurements and deviations |
| Decision | Reviewer, exact evidence, failures, exclusions and scoped acceptance |

ZARC-ADOPT-045 separately requires a portfolio of 50 representative signal contracts, approved fixtures and BOM. The thermal reference has not satisfied it. Requirements feasibility is distinct from product acceptance.

## Automated preflight

    python tools/review_readiness.py
    python tools/review_readiness.py --require-ready

The first command reports counts and lexical overlap candidates for human triage. The second intentionally fails in the preparation state. No automated release authorization is generated. See [freeze gates](requirements-v2/FREEZE-GATES.md) and [physical candidates](physical-build-candidates.md).
