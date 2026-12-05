# Candidate project plan

Status: proposed development plan; no funding, staffing, target dates or owner authorization assumed. Product scope is controlled by the active pending requirements revision. The current issue tracker is #379; development and acceptance are separate.

## Milestones and accountable roles

| Milestone | Work packages | Proposed accountable role | Entry and exit | Schedule basis |
| --- | --- | --- | --- | --- |
| M1 Consistent repository | 01–03 | Architecture and Quality owners | Active requirements integrity; corrected registers, publications and claims; traceability assessment; exact-main CI | First priority; no commitment until roles and capacity confirmed |
| M2 Controlled candidate design | 04–09 | Platform and Tooling owners | M1 inputs; reviewed component/interface boundaries, configuration and source/test links; authorized design scope | After affected decisions; parallel bounded experiments remain candidate |
| M3 Virtual integration | 10–16 | Verification owner with domain leads | Reviewed simulation, communication, AI, safety/security, update and measurement scope; reproducible native and virtual tests; explicit unsupported functions | After selected design constraints; no physical equivalence |
| M4 Physical reference | 17 | Hardware and Verification owners | Approved DD-009 scope, hardware, budget, instruments, safe work procedure and preapproved tolerances; actual records | After architecture and laboratory authorization |
| M5 Independent engineering exchange | 18 | Programme and independent recipient owners | Lawful participation, configuration, approved contract and benchmark; recipient-controlled verdict and exit | After H1 entry criteria, participant and resources confirmed |

The [engineering work packages](../design/engineering-services/work-packages.md) define detailed exits. Use the issue/PR and exact-commit records to track candidate work. At each weekly planning review, record actual owner, estimate, remaining effort, planned/actual dates, dependency, cost, risk, and decision. The owner must confirm these fields before a milestone becomes a commitment. Unassigned roles, independent reviewers, laboratory resources and participant agreements are blockers, not implicit assignments.

## Resource and budget control

Prefer existing open-source tools and local/CI synthetic tests for development. Record actual CI usage, tool and hardware costs and named approval before spending; no cost or availability estimate is asserted. For physical or external work, approve the selected scope and itemized resource budget before procurement. Report blocked work immediately to the Programme and Quality owners; escalate unresolved authority or gate decisions at the next review. Do not waive required approval to maintain a date.

## Progress reporting

At every merge update the issue evidence links; weekly review open work, risks, change requests, verification failures and measurements. Separate work started, candidate available, development tested, independent decision and closed. A merge or passing test is not a schedule completion or product verdict. Decisions require date, exact revision, authority, alternatives, rationale, affected scope and follow-up. See [change and review process](../guides/change-and-review-process.md) and [measurement plan](../verification/measurement-plan.md).
