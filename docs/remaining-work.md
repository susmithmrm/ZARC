# Remaining work: evidence-based progress

Current reference candidates include host and upstream virtual ECU execution, recorded 3D observation, VSS signal mapping and distinct MDF readback. [CURRENT-IMPLEMENTATION.csv](../requirements/CURRENT-IMPLEMENTATION.csv) accounts for every current requirement: 65 have at least one scoped executable or verification candidate path (previously 63); 264 have no established implementation mapping. The count includes partial paths, not completed requirements. The historical proposal links remain unchanged in IMPLEMENTATION-ALLOCATION.csv. Every acceptance remains NOT RUN and independent review OPEN.

[PORT-PROGRESS.csv](../requirements/PORT-PROGRESS.csv) records a proposed replacement or historical-only disposition for every one of the 25 deferred incoming paths. Ten feature paths have scoped replacements; recorded 3D visualization, finite SSE replay, coordinated two-participant SIL Kit and distinct MDF reader now have scoped paths. Actual running producer, full coupled simulation, calibrated geometry binding and public site deployment remain open. Historical-only means preserve provenance and re-evaluate relevant obligations, not automatically discard their requirements. Replacement candidates do not prove equivalence.

## Physical verification and independent freeze

- ST Nucleo F446RE and NXP FRDM-K64F are build-only candidates; establish fixture, benign loads, instruments, calibration, safe test boundaries, configuration and source identity. Obtain responsible lab review before connecting to hardware; no vehicle actuator or safety decision is part of the current experiment.
- For each selected physical test, record expected behavior, allocated numeric limits, actual traces, uncertainty, deviations and reviewer decision. Host execution does not meet HIL acceptance.
- Independent industry confirmation: prioritize representative OEM, Tier 1/2, semiconductor, commercial/off-highway, tools, repair and assurance stakeholders. Use existing stakeholder coverage and source registers, not invented partner statements.
- Independent semantic review: for each row confirm necessity, atomicity, conflict/overlap, scope and measurable acceptance; preserve predecessor dispositions. Use the existing REVIEW-PLAN.csv. Qualified reviewers must check the applicable licensed standards and product allocation. An internal model review is not an independent verdict.
- Requirements 2.0.0 stays PREPARATION_NOT_FROZEN; keep the published tag unchanged. Run the existing candidate and allocation checks. No release may imply acceptance merely because code or tests are present.

The host, Zephyr native_sim, QEMU, Renode and coordinated SIL Kit CI candidates compare the same four logical scenarios; see [provider inventory](provider-inventory.md) for same-revision reconciliation. Two physical target builds are build-only, not physical execution. Public evidence expanded to 63/69 stakeholder entries. See [review readiness](review-readiness.md) for the physical and independent review entry package and fail-closed preparation preflight.

See [parallel engineering increments](parallel-engineering.md) for executable engineering fact conflict detection, conservative change impact and offline topology reconciliation. All acceptance and independent review remain OPEN.
