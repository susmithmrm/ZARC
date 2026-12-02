# Integration provenance and allocation

The repository retains published requirements 1.1.0 and prepares a single reviewed successor candidate. Historical proposal and implementation revisions are preserved through Git history, releases and explicit reconciliation records; no release tag is moved.

| Record | Purpose |
|---|---|
| [Integration disposition](integration-disposition.csv) | Source blob identity and disposition of incoming changes |
| [Proposal reconciliation](../requirements/proposal-reconciliation.json) | All 64 earlier proposals and their current scope |
| [Implementation allocation](../requirements/IMPLEMENTATION-ALLOCATION.csv) | Proposed design and verification allocation |
| [Current implementation](../requirements/CURRENT-IMPLEMENTATION.csv) | Actual scoped candidate paths and gaps |
| [Work packages](../requirements/WORK-PACKAGES.csv) | 16 responsibilities covering the candidate |
| [Port progress](../requirements/PORT-PROGRESS.csv) | Disposition of 25 deferred paths |

Keep original source history available for audit. The [integration record at the documentation baseline](https://github.com/zarc-labs/ZARC/blob/f4c981b2ab92868285a92b424b17005346bdc843/docs/integration.md) retains exact historical commit references. A proposed replacement or source link is not evidence of equivalent behavior or accepted implementation.

Use the current source, [provider evidence inventory](provider-inventory.md) and [remaining work](remaining-work.md) to make decisions. Do not restore an implementation merely because a prior design included it. Independent requirements review, hardware verification and exact-revision acceptance remain open.
