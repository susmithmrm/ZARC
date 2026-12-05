# Candidate release plan and criteria

Status: proposed; no product release authorized. Historical signed requirements release and active pending requirements revision are distinct.

Release owner names scope, product configuration, supported profiles, artifact identities, source and toolchain revisions, support/end-of-life policy, selected requirements/clauses, dependencies, and applicable approval authorities. Quality owner checks all criteria before publishing:
- Approved requirements and architecture for exact scope; authorized disposition of blocking changes, risks, and exclusions.
- Reproducible build and resolved native configuration; artifact digests, build provenance, dependency inventory/SBOM, licensing and generated NOTICE; support and known limitations.
- Exact-revision scoped verification records and independently reviewed acceptance decisions where required; preserve failed, skipped and unsupported results.
- Approved deployment/recovery and selected safety/cybersecurity evidence; no simulated evidence promoted to physical validation.
- Profile declaration accurately reflects supported configurations, referenced results and deviations. C0 declares identity and scope only; no evidence identifiers or verdict.
- Named release authority signs exact package/manifest; immutable release identity and controlled publication. No retroactive reuse of earlier signature.

For a development candidate, publish only scoped development records with draft/pending labels. Release package and tag creation require actual owner authorization and verified exit criteria. Issue #373 tracks the release gate; #318 and #354 track architecture and requirements approval; #319 tracks independent H1 evidence. No release is scheduled or claimed.
