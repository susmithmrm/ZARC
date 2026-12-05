# ARC-028 - Architecture finalization work package and status register

Status: draft. This register records the state of the AF-01..AF-15 finalization
activities against the evidence held in this repository. It does not approve the
architecture, does not disposition change requests, and does not assert acceptance.
Acceptance is NOT RUN.

## 1. Purpose and rules

The AF-01..AF-15 work package closes the draft architecture package into a
candidate baseline. Earlier summaries of this package used completed-tense
wording ("all reviewed", "all dispositioned", "finalized", "approval recorded")
that the evidence does not support. This register is the authoritative status
record and removes that ambiguity.

1. An activity is **MET** only when its evidence exists in this repository and is
   reproducible at a named commit. A green check on an unrelated branch is not
   evidence for a candidate commit.
2. "Reviewed" means independently reviewed unless the evidence cell says
   "internal role review" or "mechanical check". The internal role review in
   [review-record.md](review-record.md) is neither independent nor an approval.
3. A change request is not dispositioned by this package. Disposition belongs to
   the requirements owner; an approved normative change to the frozen SRS
   requires a new baseline revision under ZARC-R3-GV-07. Rejection, withdrawal or
   clarification that does not change normative text does not itself revise the baseline.
4. A merge is not approval. CI success is not approval. A generated but unsigned
   review pack is not a review.
5. Closing AF-04, AF-06, AF-09 or AF-11 changes architecture content. AF-14 must
   therefore be evaluated on the commit that includes those changes, not on an
   earlier commit.
6. AF-01..AF-14 are architecture-team activities. AF-15 is the independent gate
   that validates their result. Team-level completion is never recorded as
   independent approval.

## 2. State definitions

| State | Meaning |
| --- | --- |
| MET | Evidence exists in this repository, is reproducible, and covers the stated outcome at a named commit. |
| PARTIAL | A mechanical or structural check exists, but independent judgement or content required by the activity is outstanding. |
| NOT MET | The evidence is absent, unmerged, or contradicts the claimed outcome. |
| BLOCKED | The activity depends on a decision or owner outside this package and cannot be closed here. |

## 3. Finalization register

| AF | Activity | Required outcome | Evidence in repository | Reproduce | State | Blocking dependency |
| --- | --- | --- | --- | --- | --- | --- |
| AF-01 | Complete semantic requirement audit | Every requirement and clause semantically audited with findings, by an independent reviewer | traceability.csv 380 rows, clause-traceability.csv 46 rows, RF-001..RF-020 from internal role review | `python tools/gen_architecture_traceability.py --check` | PARTIAL | Independent semantic audit under ZARC-VER-022 |
| AF-02 | Review component responsibilities | All 30 components responsibility-reviewed, not only referenced | components.csv, 05-system-architecture.md, zero-orphan validator output | `python tools/verify_architecture.py` | PARTIAL | Independent review of component responsibilities |
| AF-03 | Review interface boundaries | All 28 interface boundaries specified and reviewed | interfaces.csv, 08-interfaces.md; ICD-001..ICD-028 are planned, not authored | `python tools/verify_architecture.py` | PARTIAL | ICD authoring; CR-003 and CR-004 |
| AF-04 | Resolve existing change requests | All 15 CRs dispositioned by the requirements owner with decision references | 24-change-requests.md: CR-001..CR-015 all Proposed | `python tools/verify_architecture.py` | NOT MET | Requirements board decision; re-baseline under ZARC-R3-GV-07 |
| AF-05 | Review architectural decisions | All 20 ADRs reviewed beyond authoring | adr/ 20 records, adr/README.md mapping, internal role review | `python tools/verify_architecture.py` | PARTIAL | Independent review of ADR decisions |
| AF-06 | Finalize virtual-first architecture | Provider, wiring, time and fidelity contracts fixed in the baseline | 14-simulation-twin.md principles; DD-003 contract principles; clock and binding candidates #326, #327, #329, #330 | `python tools/verify_architecture.py` | NOT MET | Merge and reconcile #326, #329, #330, then codify contracts |
| AF-07 | Review non-functional architecture | Budgets, scalability and timing constraints reviewed against measurement | 20-nfr-allocation.md 26 NFRs; timing and scalability recorded as Not tested in 22-feasibility.md; RISK-001 and RISK-002 | `python tools/verify_architecture.py` | NOT MET | FE-004..FE-006 after approval |
| AF-08 | Review safety and cybersecurity | Authority, isolation and failure boundaries reviewed as concepts without certification claim | 12-safety.md, 13-security.md; internal concept review RF-002, RF-010; open CR-001, CR-005, CR-007, CR-009 | `python tools/verify_architecture.py` | MET | Concept scope only; no ASIL, certification or compliance claim |
| AF-09 | Review implementation alignment | All current prototypes and pull requests reconciled into one baseline | Merged #320..#325; alpha #326..#332 included in integration candidate; semantic reconciliation not complete | `python tools/verify_architecture.py` | NOT MET | Merge and reconcile all open alpha pull requests |
| AF-10 | Review technology and licensing | Dependencies and alternatives approved with licences resolved | 16-technology-evaluation.md 28 technologies; 25-dependencies-licensing.md; open DEP-003, DEP-008, DEP-022 | `python tools/verify_architecture.py` | NOT MET | Legal and architecture review of open licence items |
| AF-11 | Update architecture feasibility | Actual native and simulation results incorporated into ARC-022 | 22-feasibility.md includes development SIL evidence; native and SIL candidates #329, #330, #331 require integrated evidence review | `python tools/verify_architecture.py` | NOT MET | Merge measured results; rerun FE; update ARC-022 |
| AF-12 | Review architecture risks | All existing risks reviewed and new risks from increments captured | 23-risks.md RISK-001..RISK-020 | `python tools/verify_architecture.py` | PARTIAL | Risk review against merged alpha increments |
| AF-13 | Regenerate architecture views | Diagrams and machine registers regenerated from the final content | views/ 22 Mermaid sources and SVGs rendered 2026-12-04; validator PASS | `python tools/verify_architecture.py` | PARTIAL | Regenerate after AF-06 and AF-09 |
| AF-14 | Run final architecture verification | Passing CI on the exact candidate commit | CI green on branches; no candidate commit defined until AF-04, AF-06, AF-09 and AF-11 close | `python tools/verify_architecture.py` | NOT MET | A named candidate commit after all content changes |
| AF-15 | Independent architecture approval | Recorded independent verdict and immutable baseline tag | review-record.md section 4: reviewer not named; unsigned pack from #324; baseline remains 5.0.0-draft.1 | `python tools/verify_architecture.py` | NOT MET | Named independent reviewer and verdict under ZARC-VER-022 |

## 4. Contradictions this register resolves

1. **AF-01 must match the baseline after AF-04.** The frozen SRS remains
   untouched unless an authorized disposition changes normative requirements.
   If that occurs, a new baseline revision is required and AF-01 must be
   re-audited against that revision. Other dispositions still require an owner record.
2. **AF-15 is downstream of F14.** No immutable architecture tag may be created
   until an independent reviewer records a verdict. Until then the identity stays
   `5.0.0-draft.1`.
3. **AF-14 follows AF-11, not the other way round.** A candidate commit that does
   not yet contain the measured results cannot be the final verification target.
4. **AF-13 before content freeze is stale by construction.** Views regenerated
   before AF-06 and AF-09 close do not represent the final package.

## 5. Unreconciled increments

The following alpha increments were identified in the earlier status snapshot. They are integrated in the combined candidate tree for reconciliation and CI; inclusion does not establish approval or requirement acceptance:

- #326 alpha native core: typed contract, lifecycle, resources and bounded observations.
- #327 alpha engineering control plane: composition, change plan, advisory policy and recovery.
- #328 alpha implementation assessment and detailed-design worklists.
- #329 SIL Kit coordinated time driving a native Renode H743ZI clock.
- #330 native CAN FD contract binding and diagnostic/resource observations.
- #331 four-ECU live automotive telemetry and stream evidence.
- #332 detached signed evidence and verified candidate update admission.

These are the source material for AF-06, AF-09 and AF-11. They are not evidence for a closed baseline until their integrated results have been reviewed against the applicable acceptance criteria.

## 6. Exit rule

1. AF-01..AF-13 are closed with evidence at one commit.
2. That commit is named as the candidate commit and CI is run on it; AF-14 is
   evaluated there and nowhere else.
3. An independent reviewer with a recorded independence declaration reviews the
   candidate and records a verdict in [review-record.md](review-record.md); AF-15
   is evaluated on that verdict.
4. Only then is an immutable architecture tag created and the freeze checklist
   signed.

Until steps 1-4 complete, the architecture baseline is `5.0.0-draft.1`, the
requirements acceptance state is NOT RUN, and no item in this register may be
quoted as approval, certification or acceptance.
