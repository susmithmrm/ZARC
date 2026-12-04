# ZARC 3.0.0 requirements freeze candidate

This snapshot captures the requirements known at the time of review, ahead of implementation. The combined register has **346 rows**. It preserves all 329 rows from the 2.0 candidate, including their original acceptance text and evidence fields, and adds 17 requirements. This Git commit identifies the capture snapshot. Formal promotion from candidate to baseline requires the review decisions below.

| File | Purpose |
| --- | --- |
| [Z12.csv](Z12.csv) | Combined 3.0 candidate register with detailed obligations, scopes, owners, and acceptance criteria |
| [PROPOSAL-TRACE.csv](PROPOSAL-TRACE.csv) | Each of the 43 proposal clauses and its acceptance criterion, with candidate register links |
| [2.0 needs](../requirements-v2/NEEDS.csv) | Definitions and sources for the retained need IDs |
| [2.0 predecessor reconciliation](../requirements-v2/RECONCILIATION.csv) | Earlier source obligations and acceptance text to use during formal reconciliation |

The predecessor is [the 329-row 2.0 candidate at `285ceb0`](https://github.com/zarc-labs/ZARC/blob/285ceb0e8a103c1c52a9978055b73a0662c28b4b/docs/requirements-v2/Z12.csv). The [3.0 proposal](https://chatgpt.com/library?file_id=libfile_39afc338340c81918bfd56ea7217814f&account_id=personal) supplies the adoption profiles and clause IDs. Its reviewed themes include worldwide OEM and supplier coexistence, and [ECAVA's common architecture and interoperability direction](https://digital-strategy.ec.europa.eu/en/policies/vehicle-alliance). These are inputs to stakeholder and feasibility review.

The 17 additions cover local read-only inspection, independent profile selection and removal, first use for small suppliers, public contracts and version handling, distinct compatibility verdicts, evidence state and migration, tool or component substitution, participant-level costs, repeatable value, independent stakeholder validation, predecessor reconciliation, release scope and controlled baseline changes. For each proposal clause, the trace indicates either a supplement or an existing obligation to review for reuse. Every trace decision remains open for semantic review, including whether the linked acceptance criteria jointly cover the proposal.

## Applicability

The existing 329 rows retain their original scope, gate, and allocation fields. For additions, `ALL_PROFILES` applies to the advertised portfolio or applicable profile review, as described by the individual requirement. `INSPECT` reads an authorized export, `VALIDATE` checks a selected public contract, `VERIFY` produces or exchanges evidence, and `ASSESS_CHANGE` reviews change and evidence applicability. Deployment and release integration are program-specific. Review selects applicable obligations using the existing applicability model and the named profile. An unresolved mandatory allocation blocks the affected claim.

## Freeze review

| Decision | Required evidence | State |
| --- | --- | --- |
| Source and conservation | Compare with the published 1.1.0 baseline and the 2.0 candidate. Resolve predecessor clauses and proposal acceptance links. | Capture complete for the 329-row candidate. Independent reconciliation open. |
| Need, necessity and feasibility | Confirm first-release needs with independent participants. Review coverage, overlap, lawful interface access and measurable criteria. | Open |
| Scope and responsibilities | Approve the profiles, supported configurations, external owners, and disposition of open or deferred obligations. | Open |
| Baseline decision | Review the exact register revision. Record the accountable decision and approved scope before publishing its immutable release identity. | Open |

After approval, publish a versioned requirements baseline and route changes through `ZARC-R3-GV-07`. Product verification and acceptance evidence are tracked separately. The repository's currently published baseline remains the authority during this review.
