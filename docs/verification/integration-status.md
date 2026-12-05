# Development integration status

The repository owner requested integration into main before further development on 2026-12-05. This combines PRs #315 (H0 detailed design), #316 (H0 host prototype) and #320 (Renode feasibility), following the merge of #317 (clause evidence-planning correction). This is source integration only, superseding the earlier draft-branch merge hold for development purposes; it is not an independent review, baseline approval, or a release authorization.

- The active SRS 5.0.0 revision is pending approval after the terminology revision (PR #347), which changed the ZARC-VER-023 wording and regenerated the Word and PDF publications. The historical signed release at tag `requirements-v5.0.0` remains unchanged.
- Architecture 5.0.0-draft.1 remains a draft. Independent review issue #318 and H1 handoff issue #319 remain open.
- H0 evidence is synthetic host only. Requirements acceptance NOT RUN; C0 remains unchanged.
- Renode head 8e49ff5: GitHub reported successful native smoke, host tooling, GPIO, PWM, ADC, ADC voltage, classic CAN, peer CAN, CAN FD, peer CAN FD, flash, I2C, PWM duty, integrated telemetry and SIL Kit jobs. SPI and watchdog failed; Ethernet was in progress at the integration check. These are development results on the named head, not evidence for the combined commit or physical hardware.
- Keep the failing scenarios visible. No hardware procurement, physical flash authorization or qualification is implied.
- The combined revision requires its own CI and remains subject to protected-main rules.

Source PRs: https://github.com/zarc-labs/ZARC/pull/315, https://github.com/zarc-labs/ZARC/pull/316, https://github.com/zarc-labs/ZARC/pull/320.

## Merged development source

PR #320 merged into main at 9e6e723 after all required status and CodeQL checks
passed. All original development branches were removed by the repository's merge
cleanup; no open PRs remained at that checkpoint. Combined run 47449360810
confirmed 13/16 peripheral cases, with SPI/watchdog failed and Ethernet pending
at this checkpoint. The failed tests are not acceptance evidence. The corrective
branch retains the exact payload and native reboot criteria.

## Virtual vehicle development integration — 2026-12-05

- PR #321 merged SPI and watchdog corrections; PR #323 merged the Ethernet oracle correction. All 16 Renode peripheral jobs passed on 8b8d5e9, run 47452609513.
- PR #324 merged reproducible preparation of 426 unsigned requirement/clause review entries and the candidate physical correlation plan. Independent architecture approval remains outstanding.
- The owner requested development integration of PRs #322 and #325. Both original native variants passed their Robot scenarios, but their artifact collection failed after execution: the aggregate report is generated at the repository root rather than in the requested results directory (runs 47453508635 and 47453519613). The collector is corrected; the complete evidence exchange is not verified until a fresh successful run. No product acceptance is inferred from this merge.
- QEMU shared logical fixture, SIL Kit coordinated time grants, VSS catalog mapping and host tests passed on cf998e5 (run 47453519572). Cross-provider Renode/SIL Kit lockstep, system-wide resource measurements, physical correlation and independent H1 acceptance remain open. Architecture is draft; C0 and NOT RUN are unchanged.
