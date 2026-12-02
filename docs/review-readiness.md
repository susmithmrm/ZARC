# Independent review and physical evidence entry package

Status: preparation; no independent signature, hardware run or publication authorization exists.
The candidate Z12 register remains the normative proposal. This package does not change a requirement, threshold or accepted scope.

## Review evidence required

| Gate | Accountable action | Evidence to return |
|---|---|---|
| F0 | Project governance and legal reviewer check original and successor sources | Exact revision, lawful access, rights and source disposition |
| F1 | Independent industry participants assess needs | Role, organization, agreed disclosure, scoped need or rejection, evidence, current alternative, pilot conditions |
| F2 | Independent domain reviewer examines every candidate ID | Necessity, atomicity, conflict/overlap, allocation, applicability, acceptance measurability, predecessor disposition, proposed change and rationale |
| F3 | Responsible engineers and qualified assurance reviewers assess feasibility | Target/configuration, approved constraints, uncertainty, applicable licensed standard and edition, clause references under allowed access, allocations, test plan and reviewer |
| F4 | Architecture/verification owners review integrated canonical migration | Exact revisions, reference inventory, resolved scope rules, reconciled trace, design allocation, release-validator decision |
| F5 | Owner and accountable independent reviewers decide the exact candidate | Reviewed scope, unresolved dispositions, evidence IDs, dated decision and required CI |
| F6 | Release manager publishes only approved immutable candidate | Tag, archive hash, release notes, manifest, verification and change control |

Record reviewer identity and independence (including conflicts), date, scope, source revision,
accepted/rejected/needs-revision decision, and evidence locator for each decision. Never fill
a reviewer or result field from an automated check. Use REVIEW-PLAN.csv for per-ID inventory.
Public benchmarks are discovery evidence, not customer interviews or independent confirmation.
Prioritize the six uncovered stakeholder groups: Tier2/Tier3 SMEs, fleet/independent repair,
manufacturing/EOL, bodybuilders/retrofitters, laboratories/assessors, and regional manufacturers
and integrators in Latin America/Africa/Middle East. Ask about current workflow, unmet need,
existing alternatives, cost/effort baseline, integration constraints, and acceptance criteria.
No outreach is claimed.

## Physical reference experiment

For ZARC-PL-006 nominate a second independent MCU vendor in addition to the first, using
upstream-supported boards, pinned Zephyr/toolchain, reviewed fixture and benign test loads.
No vehicle actuators or real safety decisions. The following test stages are proposed; all
physical results are NOT RUN.

| Stage | Required evidence |
|---|---|
| Bench admission | Vendor, exact board/MCU revision, serial alias, power limits, lab owner, fixture drawing, instrument calibration and safe operating procedure |
| Build identity | Source/tree hash, resolved west manifest, board config, binary digest, compiler and build flags; common core/domain source diff |
| Logical reference | Execute the shared nominal, stale, invalid and duplicate fixtures on both targets; capture raw outputs and compare with fixed oracle and native_sim |
| Physical behavior | Record actual timing, resource footprint and applicable interface behavior with calibrated instruments; approved tolerance and uncertainty before measurement |
| Portability | Independent report, changes confined to approved target integration, elapsed engineering effort and uncovered behavior |
| Correlation | ZARC-ENG-012 and VER-005: compare same logical stimulus, model limits, physical measurement and deviations; no simulation-only closure |
| Decision | Reviewer, exact evidence, failures, exclusions and scoped acceptance; no general product or vehicle qualification |

ZARC-ADOPT-045's 50 representative signal contracts, approved physical fixtures and BOM
remain a separate portfolio obligation. The thermal reference has not satisfied them.
Feasibility review for requirements freeze is distinct from later physical product acceptance.

## Automated preflight

`python tools/review_readiness.py` reports current counts and lexical overlap candidates for
human triage. `python tools/review_readiness.py --require-ready` intentionally returns failure
in this preparation increment: no machine-generated release authorization. The current tool
is not a future release publisher. The independent approval process must be implemented and
reviewed before any freeze. Structural verification remains a separate CI check.
