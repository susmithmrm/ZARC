# ZARC Requirements 1.2.0 — baseline and change control

**Baseline identifier:** requirements-v1.2.0
**Configuration authority:** Z12  
**Project author and maintainer:** Susmith Manalil Radhakrishnan  
**Scope:** internal development requirements baseline; no software/product qualification  
**Baseline decision:** the project owner authorized the comprehensive industry-driven rewrite and internal freeze direction. This branch proposes requirements 1.2.0; it becomes authoritative only after reviewed integration and exact-commit release validation. All 267 IDs, applicability expressions, verification IDs, methods, gates and owners are preserved; all previous acceptance text is retained, with eight extensions. The published predecessor is requirements-v1.1.0 at c0bd2c392af986df052a8f0bfbf2a965702c7801. The earlier requirements-v1.0.0 tag remains immutable. No independent signature, exhaustive company coverage or external stakeholder agreement is asserted.
**Release identity:** the Git tag and release, once published, identify the exact reviewed commit.

## Configuration items

The [baseline manifest](BASELINE.json) contains Git blob identities of the controlled design files. Z12 is the sole normative requirements register. Z01–Z11 and Z13–Z24 provide design allocations, assumptions, review, architecture and realization guidance; the diagrams and templates are informative. The [derived trace](../REQUIREMENT-TRACE.csv) and development allocation provide initial planning, not implementation evidence. The tag pins the complete initial snapshot. Live trace and verification records are maintained separately after freeze. BASELINED and NOT RUN are distinct: specification approval does not establish implemented or verified behavior.

## Requirements review and decision

| Review area | Internal freeze disposition |
|---|---|
| Mission, stakeholders and architecture scope | Industry pain-point register, representative needs trace and internal review recorded; expanded regional and stakeholder validation, OEM and supplier contractual agreement remain open |
| Requirement identity, completeness and exact duplicates | Machine-check at release gate |
| Trace, allocations and applicability definitions | Machine-check at release gate; executable product resolver open |
| Semantic necessity, atomicity, feasibility, consistency | Internal side-by-side comparison of all 267 statements completed with precision corrections; independent semantic and licensed-standard review open |
| Safety, cybersecurity, reliability and cost | Allocated design objectives; item-specific analysis, independent assurance and equivalent-scope cost evidence open |
| Documentation, licensing, public presentation | Machine-check at release gate; browser capture and deployment separately tracked |
| Implementation and qualification | 267 OPEN trace records, with candidate links retained; all acceptance evidence NOT RUN |
| Known implementation-phase dependency | Status test still expects a historical requirement count; implementation test correction is outside this freeze |

The [industry-needs review](../strategy/INDUSTRY-NEEDS-FREEZE-REVIEW.md), [preservation inventory](../strategy/Z12-INDUSTRY-REVIEW-INVENTORY.csv), and [internal semantic comparison](../strategy/SEMANTIC-REVIEW.md) document rationale and remaining external dependencies. The [Z15 findings](15-Review-Findings.csv) remain open for implementation and external admission. The internal freeze is not an Automotive SPICE assessment or a declaration of ISO compliance. Public process references: [VDA QMC Automotive SPICE](https://vda-qmc.de/en/automotive-spice/) and [NASA requirements management](https://www.nasa.gov/reference/6-2-requirements-management/). No claim of full independent review is made.

## Release gates

1. Confirm configuration, count, stable IDs, required fields, verification identifiers and exact statement uniqueness.
2. Verify canonical-to-trace and development allocation consistency, selection dictionary, design links and diagrams.
3. Verify controlled file identities and license allocation; validate public asset and renderer fixture checks.
4. Require successful automated checks on the exact release commit before creating the immutable tag and official GitHub release.
5. Publish a requirements-only archive, checksums and release notes. The normal GitHub source archives are repository snapshots, not qualified software deliverables.
6. Confirm the tag and release point to the same commit and record the outcome in the release service. Never rewrite a release tag.

## Configuration change control

Any stakeholder can propose a change through the [change request template](../../.github/ISSUE_TEMPLATE/requirements-change.md). Assign a responsible owner and identify requirement IDs, reason, proposed normative wording, acceptance and affected scope. Analyze architecture, interfaces, dependencies, applicability, timing/resources, backward compatibility, safety/security, reliability, privacy, cost, supplier obligations and verification impact. Obtain explicit maintainer approval and independent reviewers where the allocated scope requires them. Do not represent one person as independent of their own work.

The approved change is implemented in a reviewed pull request with synchronized Z12 and derived records. Preserve IDs; never silently delete or reuse an ID. Record new, changed and retired requirements and rationale. Update affected design, applicability and verification allocations. Verify the updated configuration, regenerate the manifest and release a new tag. Use patch revisions for editorial corrections with no semantic effect, minor for compatible extensions and major for incompatible normative changes. Published versions remain immutable by policy; administrative tag protection is a separate repository setting. Urgent changes require the same documented disposition, including expedited review and explicit affected-release notification.

## Implementation handoff

Use the frozen Z12 for source assessment, architecture realization and exact configuration-specific acceptance. Retain open external dependencies; never convert design review or simulator output into physical qualification. A product release requires additional applicable implementation, verification, assurance and customer acceptance gates.
