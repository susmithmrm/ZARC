# Integration and open engineering work

The requested integration combines the rewrite branch f792c72de8058618ee3e727af0b1635f07acd006, main c0bd2c392af986df052a8f0bfbf2a965702c7801 (included through 020c3f3c6a928b1faac3a9dbccea61cea6a0b182), requirements 2.0.0 candidate 020c3f3c6a928b1faac3a9dbccea61cea6a0b182, and superseded 1.2.0 proposal 8dffc36cd7d1453dbbcb7b5aea5a2b372dc6a308. Foundation is already an ancestor. The merge retains the rewritten runtime, contracts, composition tool and reference experiment rather than restoring removed architecture and runtime trees. Both published and proposed source histories remain reachable. No release tag is moved.

The 2.0.0 candidate is integrated for development review only. The existing published requirements 1.1.0 remain authoritative until the independent and exact-commit freeze gates are satisfied. Every predecessor acceptance remains preserved in the candidate. The 64 rewrite-branch proposals are mapped in requirements/proposal-reconciliation.json with explicit unresolved gaps and reference-test scope. The previous parallel proposal JSON is replaced by this non-normative reconciliation record.

The [incoming file disposition](integration-disposition.csv) records main and superseded proposal changes against the common base, with source blob identities. PORT_OR_REVIEW_OPEN does not mean implemented, verified, or discarded. In particular the virtual lab, telemetry and optional MDF export depend on the older implementation and must be ported against admitted current contracts; they are not silently restored. Existing historical release, assurance and architecture records remain accessible at their pinned commits. No source-specific hardware, protocol or safety claim is inherited.

## Remaining work

1. The ten partial proposal mappings now have explicit candidate requirements and acceptance additions; see the proposal reconciliation and current candidate. Implementation, physical and independent evidence remain open.
2. The initial [implementation allocation](../requirements/IMPLEMENTATION-ALLOCATION.csv) covers every candidate row and marks missing mappings OPEN. Review and complete allocations against the current architecture and implementation; define native physical portability, transport and host integration, lifecycle, service, virtual-provider and evidence-reuse verification. Port prior changes only where current needs and dependency audit justify them.
3. Complete independent company/sector, licensed-standard, necessity, feasibility and evidence review. Promote the single approved canonical requirements register only after reviewed migration and exact-commit checks. No independent sign-off, physical acceptance, or market leadership is asserted.

## Current allocation and port plan

All 329 candidate rows are assigned to 16 design work packages. See [work packages](../requirements/WORK-PACKAGES.csv), [implementation allocation](../requirements/IMPLEMENTATION-ALLOCATION.csv) and [incoming port plan](../requirements/INCOMING-PORT-PLAN.csv). This is design allocation, not implementation completion. Each of the 25 deferred incoming paths has an explicit work package, source blob and proposed action. Ten paths need feature porting; historical design and validation material needs appropriate replacement review rather than automatic revival. All evidence remains NOT RUN.
