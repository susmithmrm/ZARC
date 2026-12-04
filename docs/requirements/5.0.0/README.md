# ZARC requirements 5.0.0

The [approval record](approval.json) controls the approved scope of this register. The [release history](https://github.com/zarc-labs/ZARC/releases) records publication of tagged baselines.

## Authority and scope

[requirements.csv](requirements.csv) contains the canonical requirement records. [clauses.csv](clauses.csv) contains independently scoped clauses keyed to their parent requirement. [needs.csv](needs.csv) defines stakeholder needs. The `Parent` field identifies the first stakeholder need listed in the requirement's reviewed trace, and `Stakeholder_needs` preserves the full ordered set. The parent field makes no architecture or design allocation.

[vocabulary.csv](vocabulary.csv) defines 111 selectable activation conditions and 20 scope qualifiers used by the register. A slash separates an applicability condition from its assessment scope, as specified by the SRS. [trace.csv](trace.csv) reserves one method and stable verification ID per requirement. `BASELINED` identifies records in this fixed snapshot. The approval record governs its authority. `NOT RUN` is the evidence state of every row. There are no design, execution, compliance, or independent acceptance claims in this register.

The first delivery covers a local engineering preflight and an independent supplier handoff on existing tools. Embedded and deployment claims require their own configurations and allocated acceptance criteria. The baseline addresses requirements only. It grants no market, supplier-access, deployment, or certification decision.

The [Word publication](SRS-5.0.0.docx) and [PDF publication](SRS-5.0.0.pdf) preserve the reviewed prose and figures. The register governs their normative catalog. The validator compares the Word requirements verbatim to the controlled CSV fields. Differences fail CI. Edit the register and regenerate the publications under controlled change when an amendment is required.

## Change and history

[SUP.10 #303](https://github.com/zarc-labs/ZARC/issues/303) records the review. The [historical mapping](mapping-1.0.0-to-5.0.0.csv) accounts for each of the 267 requirements at the immutable v1.0.0 tag. Two obligations consolidate into existing successors. Remaining IDs are preserved even where scope, statement, acceptance, or verification has changed. Secondary successors preserve allocation links and do not claim independent equivalence. Review marks indicate pending semantic disposition. Implementation and 2.0.0 candidate traces are not migrated by this snapshot.

Historical gate disposition: the v1.0.0 and v1.1.0 requirements verifiers pass at their own tags. The v1.1.0 realization verifier also passes. Its separate logical evidence snapshot records the probe `platform/zephyr/architecture-probe/src/main.c` at blob `4ae95d3c4555865391d42979935c5d08bafbda51`; the v1.1.0 tag contains `73d78175e8837d24a3167f586f33917aa8bf4dab` after the D10 probe changes. Retain the former identity as historical evidence and exclude both from 5.0.0 acceptance. A future admitted LAB must review and verify the actual selected source. The current funding file has one `custom` key, two distinct URLs, and one existing REUSE annotation. It requires no change. Neither legacy tag is moved or rewritten.

## Verification and release

- Run `python docs/verify_requirements_5.py` from a full checkout with the historical tags.
- Review every changed disposition against the pinned source. Record the approved scope and remaining allocations in the decision record. No product evidence is required merely to approve defined requirements.
- The [manifest](manifest.json) binds the controlled files by Git blob and both publications by SHA-256. The accountable maintainer or designated release signer signs the `decision` object in `approval.json` after setting `status` to `APPROVED`, entering `signer`, `approved_at` in UTC, and the `selected_scope`. Sign the exact UTF-8 bytes of `json.dumps(decision, sort_keys=True, ensure_ascii=False, separators=(",", ":"))` with `ssh-keygen -Y sign -n zarc-requirements-approval` and place the armored signature in the record. The signing key's public entry belongs in a separately trusted allowed-signers file or the protected repository variable `ZARC_REQUIREMENTS_ALLOWED_SIGNERS`. The maintainer authorized a one-time delegated signer for 5.0.0. Its [version-scoped public key](../../../.github/allowed-signers/requirements-v5.0.0) is recorded separately from the snapshot. Never publish the private key.
- Run `python docs/verify_requirements_5.py --require-approved --allowed-signers <trusted-file>` and the complete required CI suite at the exact merge commit. The publication workflow creates the immutable `requirements-v5.0.0` tag only after both pass and attaches the DOCX, PDF and SHA-256 checksums to the release. Preserve the existing tags.
