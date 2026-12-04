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

## Status of this candidate

The 2.0.0 register continues to support the current implementation work and its structural checks. The [5.0.0 review](../requirements/5.0.0/README.md) records the proposed requirements transition. The published 1.1.0 register and its controls are available at [their immutable tag](https://github.com/zarc-labs/ZARC/tree/requirements-v1.1.0/docs/architecture). Do not carry candidate implementation mappings into an approved baseline without reviewing their allocation and evidence.

## Structural gate

Run from the repository root:

    python docs/requirements-v2/verify_candidate.py
    python docs/requirements-v2/test_verify_candidate.py

The checks verify candidate identity, trace consistency, unique IDs, exact source acceptance conservation, no missing need coverage at either level, declared scopes, and open evidence/review state. Negative tests deliberately remove or corrupt records. Counts are calculated from the data. A structural pass is not semantic approval. Prior source commits must remain available (full checkout); never replace missing evidence with a fabricated pass.
