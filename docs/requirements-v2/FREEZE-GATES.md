# Requirements 2.0.0 freeze gates

Candidate only. The project owner has authorized preparation. This is not a freeze approval, an independent stakeholder endorsement, a certification or an implementation claim.

| Gate | Exit evidence | Current disposition |
|---|---|---|
| F0 provenance | Pin published 1.1.0 and prior 1.2.0 draft; candidate manifest and source register | Structurally checked; source versions and licenses need review |
| F1 stakeholder validation | Representative independent OEM, Tier 1/2, semiconductor, commercial/off-highway, tool and assurance feedback; unresolved geographies/companies documented | OPEN |
| F2 necessity and uniqueness | Per-row independent review: necessity, atomicity, allocation, semantic overlap, split/retirement, accepted source scope and alternatives | OPEN |
| F3 feasibility and verification | Qualified review of target budgets, interface access, safety/security applicability, accepted thresholds, representative scenarios and method | OPEN |
| F4 canonical migration | One canonical register and updated architecture/trace/allocation/selection/verification/publication contracts | OPEN |
| F5 baseline decision | Explicit approved scope, unresolved items disposed, independently reviewed evidence; required CI green at exact release commit | OPEN |
| F6 publication | Immutable 2.0.0 tag/release, release notes, baseline manifest and change control | NOT STARTED |

Structural validation is not a substitute for any open gate. Requirements acceptance criteria may define future evidence; no implementation must be falsely marked complete to freeze requirements. A requirements freeze is distinct from product acceptance. Independent review can lead to additional requirements, consolidation or retirement; no fixed count.

## Canonical migration plan (requirements and design only)

Current published register: docs/architecture/12-Requirements-Verification.csv. Candidate: docs/requirements-v2/Z12.csv. Before promotion, inventory references to all prior IDs, the hardcoded 267/101 counts and original CSV schema. Resolve retirement links, split links, parent hierarchy, applicability and evidence allocation. Reconcile docs/REQUIREMENT-TRACE.csv, docs/architecture/realization/17-Development-Allocation.csv, architecture realization component catalog, selection model, existing architecture/design documents and test plans. Update docs/architecture/09-Verification-Engineering.md scope semantics, docs/verify_baseline.py, tests/baseline_validation_test.py and all dependent validation, release, site/documentation and manifest paths. Verify no reference remains dangling and no obsolete active parallel normative document remains. Preserve source evidence and Git history, existing vehicle compatibility, and immutable releases. Re-derive architecture after approved outcomes; never simply port an obsolete allocation as a new decision. Publish only after the owner-approved candidate and all required checks are reviewed at the exact revision.

## Structural gate

Run from the repository root:

    python docs/requirements-v2/verify_candidate.py
    python docs/requirements-v2/test_verify_candidate.py

The checks verify candidate identity, trace consistency, unique IDs, exact source acceptance conservation, no missing need coverage at either level, declared scopes, and open evidence/review state. Negative tests deliberately remove or corrupt records. Counts are calculated from the data. A structural pass is not semantic approval. Prior source commits must remain available (full checkout); never replace missing evidence with a fabricated pass.

## Integrated development branch migration note

The rewrite branch no longer contains the predecessor architecture tree. Preserve the published baseline through its immutable tag, use the candidate as the only proposed successor, and migrate the approved register to a single canonical current path. Update the actual rewrite-branch CMake and verification workflow, current composition/contract/assurance documents and the implementation allocation. Do not recreate removed predecessor paths solely to satisfy obsolete tooling. Historical port/review records remain explicitly open until justified by the admitted current architecture.
