# Successor requirements review and promotion

## Authority

The project owner authorized a comprehensive clean rewrite of the automotive engineering requirements and removal of obsolete project material. This is a review candidate, not an accepted successor baseline. The sole active normative register remains [Z12 at the published 1.1.0 commit](https://github.com/zarc-labs/ZARC/blob/c0bd2c392af986df052a8f0bfbf2a965702c7801/docs/architecture/12-Requirements-Verification.csv). Do not use the draft for implementation acceptance or release claims.

- [Complete rewritten successor candidate](Z12-REWRITE-CANDIDATE.csv): 267 normative statement rewrites, eight acceptance extensions implementing candidate strategic changes C01–C05, original acceptance text preserved as an exact prefix in every case; all statuses DRAFT and evidence NOT RUN.
- [Preservation and review inventory](Z12-INDUSTRY-REVIEW-INVENTORY.csv): every source ID and exact source commit, proposed successor ID, industry need allocation, change request and structural preservation result. Internal side-by-side semantic comparison completed with corrections; independent review remains OPEN. Editorial rewrites are intended to preserve meaning, not yet approved as nonsemantic revisions.
- [Industry needs and differentiation review](INDUSTRY-NEEDS-FREEZE-REVIEW.md): needs, source register, global coverage plan, alternatives and freeze gates.

## Scope of cleanup

Remove redundant active material once identified and verified against its replacement. The duplicated sponsorship section in README was removed. Do not remove vehicle interoperability, supported migration, legally required service access, released configuration evidence, trace records, immutable release tags, previous approvals or Git history on the basis of age. Existing vehicle technologies are supported interoperability profiles, not an obsolete implementation architecture. Do not delete code in a requirements-only change. Identify obsolete active references through dependency and link checks, record disposition and verify that no required content or links are lost. Comprehensive cleanup remains open.

## Candidate structure

One successor row per existing ID; no ID reuse, no removed requirement, no new mandatory dependency by default. Rewrite the normative statements as outcome-oriented obligations. Existing exact applicability, objective, design reference, verification ID, method, gate, owner and NOT RUN evidence fields are retained. The candidate deliberately retains every prior acceptance criterion verbatim; new acceptance cases are additive and not a replacement for existing verification. A pinned baseline is the reference for semantic conservation, not a second active specification.

C01: system-wide justification for reuse vs. independent implementation (RT-001 and SUP-015). C02: equivalent-scope comparison of integration, defect isolation, manual work, repeat verification and change-impact selection correctness (VER-017, ADOPT-042, ADOPT-081). C03: stakeholder, sector and region evidence coverage and external responsibility (SUP-015, ADOPT-082). C04: product-selected repair, retrofit, multistage and data-access scope (ADOPT-030, ADOPT-077). C05: technology-horizon review and change triggers (SUP-015).

## Freeze and promotion sequence

1. Compare every source and candidate normative statement clause by clause; independently review applicable technical, licensing, assurance and stakeholder obligations. Resolve all lost, stronger, weaker, ambiguous, duplicate or unallocated obligations. Retain the source ID where semantic ownership is unchanged; record explicit retirement/consolidation and successor mapping for any proposed deletion. Internal side-by-side comparison is recorded in SEMANTIC-REVIEW.md; independent review and any resulting corrections remain OPEN.
2. Expand and validate public sources and stakeholder/sector/region needs; record unavailable private data and exclusions explicitly. No company-wide coverage or leadership claim is established by the current representative mapping.
3. Approve the exact successor normative changes under existing BASELINE.md change control. Determine version according to semantic compatibility, not the number of rewritten lines. Settle the eight acceptance extensions and any changes arising from independent review.
4. Replace the contents of the canonical Z12 with the reviewed successor. Remove the separate candidate CSV after promotion so there is only one active normative register. Retain the change inventory and historical source tag for provenance. Synchronize acceptance, design, allocation, applicability, trace and any impacted references/tests. Update README and release notes; recompute controlled Git blob identities and exact approved successor manifest. Do not bypass historical tag and canonical identity checks: extend version-specific verification for the newly approved exact blob and preserve prior tag verification.
5. Run exact-commit requirements, trace, documentation, licensing and release gates; verify all reported outcomes and record independent review limits. Keep implementation acceptance NOT RUN until actual applicable evidence exists.
6. Only after approved gates publish a new immutable requirements tag and release. Do not overwrite or move any prior tag. No implementation activity is part of this proposal.

## Reproducible structural comparison

From a repository checkout containing the pinned source commit, run:

    python docs/strategy/verify_rewrite_candidate.py

This checks structural retention and acceptance-text preservation only. Passing it cannot establish semantic equivalence, product qualification, completeness of public research or external approval.
