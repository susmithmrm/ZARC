# Successor requirements review and promotion

## Authority and current branch state

The project owner authorized a comprehensive clean rewrite of automotive engineering requirements and removal of obsolete project material. The [published requirements 1.1.0 register](https://github.com/zarc-labs/ZARC/blob/c0bd2c392af986df052a8f0bfbf2a965702c7801/docs/architecture/12-Requirements-Verification.csv) remains authoritative on main until reviewed integration and exact-commit release validation. This branch stages the proposed 1.2.0 internal baseline in its single canonical [Z12 register](../architecture/12-Requirements-Verification.csv). BASELINED in this proposed branch is the intended internal freeze state, not independent review or product qualification. All evidence remains NOT RUN.

- All 267 IDs and normative statements have a one-to-one successor; 259 acceptance fields are identical and eight retain the original text plus extensions. The separate draft CSV has been deleted after transfer.
- [Preservation inventory](Z12-INDUSTRY-REVIEW-INVENTORY.csv) records the source commit, ID, need trace, change reason and internal review disposition for every record.
- [Semantic comparison](SEMANTIC-REVIEW.md) records the internal review and precision corrections. Independent stakeholder, technical and licensed-standard reviews remain OPEN.
- [Industry needs and differentiation](INDUSTRY-NEEDS-FREEZE-REVIEW.md) records representative source evidence, coverage gaps and candidate changes C01–C05. It is not a second normative register.

## Cleanup and preservation

The duplicate README section was removed. The temporary duplicate normative CSV has been removed. No released history, acceptance evidence, source code, supported conventional-vehicle interoperability or migration capability is removed. Age alone is not a reason to delete an artifact. Further obsolete implementation or design cleanup requires dependency checks, documented disposition and verification of preserved obligations.

## Review and release gate

Canonical Z12, derived trace acceptance and development allocation acceptance are synchronized in the branch. The version-specific validator pins the exact successor blob and verifies the earlier immutable tags; controlled architecture files are identified by their actual Git blobs. Scope remains 267 requirements, 101 applicability expressions and 26 diagrams. Candidate implementation paths and OPEN evidence have not been promoted. Verify all exact-commit checks before integration and publication. Independent review, wider company-specific stakeholder validation and any resulting requirement changes remain open and must not be misrepresented. The user authorized the internal direction, not independent external approval. No new release or tag may overwrite a previous one.

C01: system-wide justification for reuse vs. independent implementation (RT-001, SUP-015). C02: equivalent-scope comparison of integration, defect isolation, manual effort, repeat verification and change-impact selection correctness (VER-017, ADOPT-042, ADOPT-081). C03: region, sector and stakeholder evidence coverage and external responsibility (SUP-015, ADOPT-082). C04: selected authorized repair, bodybuilder, retrofit, multistage and data-access scope (ADOPT-030, ADOPT-077). C05: technology-horizon assessment and significant change triggers (SUP-015).

## Reproducible checks

Run from a repository checkout containing the pinned source commit:

    python docs/strategy/verify_rewrite_candidate.py
    python docs/verify_baseline.py
    python docs/verify_realization.py
    python docs/verify_documentation.py
    python docs/verify_publication.py --renderers

Structural passing results do not establish semantic equivalence, complete industry coverage, market leadership or external acceptance.
