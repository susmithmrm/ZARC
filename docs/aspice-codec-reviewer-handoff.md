<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# A04 reviewer handoff: observation codec process sample

**Prepared for review, not reviewed.** This package is limited to the five-byte synthetic host codec and its development/verification work products. It supports the existing [internal preparation crosswalk](aspice-observation-codec-preparation.md) for ADOPT-032, using the [VDA QMC English Automotive SPICE PRM/PAM 4.1](https://vda-qmc.de/wp-content/uploads/2026/09/Automotive-SPICE-PAM-v41.pdf) as reference context. The criteria below are project-specific briefing questions, not copied model indicators or a rating rubric. No approved program, reviewer, independence decision, assessment window, product, or authorized publication audience is implied.

## Retrieve the exact sample

From a full public Git checkout, run:

```sh
python tools/aspice_codec_handoff.py --repo . > codec-review-index.json
```

The index resolves committed work products from [sample baseline `75729caec52c46465c659ab564c8e6358adc8d41`](https://github.com/zarc-labs/ZARC/commit/75729caec52c46465c659ab564c8e6358adc8d41), not working-tree files. It lists stable IDs, path, purpose, exact Git blob identity, bytes and SHA-256. A changed or unavailable pinned product is a failed index, not a new sample. The historical CI records have separately identified tested checkouts:

- [CI-A01](https://github.com/zarc-labs/ZARC/actions/runs/47152942864): executed bidirectional codec trace.
- [CI-A02](https://github.com/zarc-labs/ZARC/actions/runs/47164489310): prior plan and result; this run selected the codec only, not the shared-control branch.
- [CI-TOOLS](https://github.com/zarc-labs/ZARC/actions/runs/47129149028): paired GCC/Clang tool and test records on their recorded common checkout.

Check out the indexed source or the separately stated run checkout as applicable. Compare identities before making an evidence statement. Do not equate historical PR checkouts with the selected main baseline. If artifacts are inaccessible, log the evidence gap rather than silently substituting another run. A03 independent restoration and approved retention remain open; no restoration candidate is counted as a completed work product in this handoff.

## Proposed review criteria

Quality owner: agree sample scope and exclusions, set an authorized evidence audience, verify reviewer independence and conflicts, and assign escalation authority before commencing. A reviewer can use the following as inspection prompts; every outcome begins unassessed.

| Criterion | Work products to inspect | What to establish before disposition |
| --- | --- | --- |
| C01: Scope and linkage | WP-CROSSWALK, WP-CANON, WP-LEDGER, WP-A01-DECISIONS | The fixture reasons for excluding conventional peer, nested decoding, hardware and product applicability are explicit. Trace links represent partial evidence only. |
| C02: Design-to-execution consistency | WP-A01-API, WP-A01-IMPL, WP-A01-HARNESS, WP-A01-RUNNER, CI-A01 | Select two distinct obligations and trace in both directions. Check known vectors, behavior on refusal, linked executable case, exact revision and raw observed result. |
| C03: Test selection and exclusions | WP-A02-POLICY, WP-A02-RUNNER, WP-A02-TEST, CI-A02 | Check the selected and omitted test rationale, plan-to-results hash, and whether an unexecuted or failed case remains visible. Inspect shared-input regression selection separately from the historical codec-only run. |
| C04: Evidence identity and tooling | WP-TOOLS, CI-TOOLS, all indexed identities | Confirm scope and cache/tool/test record consistency and determine whether original evidence can be recovered. Record the A03 retention/independent restore gap as unresolved until separate proof exists. |
| C05: Disposition and communication | WP-CROSSWALK, discrepancy worksheet | Verify agreed scope, assigned owners, timeliness, correction evidence and escalation/closure record. Confirm who may receive the authorized report. |

## Discrepancy worksheet

Start with an empty register. For each actual discrepancy, copy this schema into an approved location; do not enter personal information or restricted CI details into a public report.

```text
Finding ID and opened UTC:
Scope criterion and affected work-product ID(s):
Exact source or run checkout + blob/artifact digest:
Expected versus observed (include reproduction, not speculation):
Evidence state (present / missing / inconsistent):
Impact and disposition (open / blocked / proposed corrective action / escalated / independently closed):
Accountable owner and agreed due date:
Interim containment or claims/action held:
Escalation role, timestamp and decision record:
Corrected evidence ID and independent closure rationale/date:
```

An integrity mismatch, unsupported evidence claim, absent independence decision, or missing required proof blocks the affected conclusion. Route the discrepancy to the quality owner, with the configuration manager for records/identity and verification owner for tests. The quality owner escalates an unassigned, overdue, or disputed blocking finding to the designated program decision authority; until allocation, no owner or escalation is presumed. Record handling and keep the affected claim open. The preparer does not close their own discrepancies. Non-blocking improvements may be tracked separately but still need an owner and due date before disposition. A04 and ADOPT-032 remain open until the appropriately authorized independent work and reviewed register actually exist.
