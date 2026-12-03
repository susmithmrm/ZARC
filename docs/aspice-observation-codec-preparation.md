<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Automotive SPICE 4.1 preparation: observation codec

**Internal evidence review only.** ADOPT-032 remains open. This page is not an independent process assessment, capability determination, certification, or product release approval. No process has been rated.

## Reference and scope

The reference is the [English Automotive SPICE PRM/PAM 4.1](https://vda-qmc.de/wp-content/uploads/2026/09/Automotive-SPICE-PAM-v41.pdf), released 24 August 2026 and listed by [VDA QMC](https://vda-qmc.de/en/automotive-spice/automotive-spice-veroeffentlichungen/). A customer or assessment sponsor must confirm the applicable edition and assessment scope. The crosswalk below uses process identifiers to organize original ZARC observations; it does not reproduce the model or prescribe assessment findings.

Readout scope: development of the five-byte synthetic temperature/quality codec and its integration in the Zephyr replay. Evidence review baseline: [`642f8771317b773ebc8a92cb001397683fa12a10`](https://github.com/zarc-labs/ZARC/commit/642f8771317b773ebc8a92cb001397683fa12a10). [#188](https://github.com/zarc-labs/ZARC/pull/188) implemented the unit and integration; [#193](https://github.com/zarc-labs/ZARC/pull/193) added the trace. Both CON-023 and CON-031 are partial in the [live ledger at the review baseline](https://github.com/zarc-labs/ZARC/blob/642f8771317b773ebc8a92cb001397683fa12a10/requirements/CURRENT-IMPLEMENTATION.csv). No production device, general serializer, physical verification, independent interoperability, supplier, project-wide process capability or customer acceptance is inferred. [Historical #13](https://github.com/zarc-labs/ZARC/pull/13) prepared a predecessor scope; its plans are not substituted for current evidence.

## Crosswalk of observed evidence

| Process reference | Evidence seen in the selected sample | Limit and action |
| --- | --- | --- |
| SWE.1 | The [canonical register](https://github.com/zarc-labs/ZARC/blob/642f8771317b773ebc8a92cb001397683fa12a10/docs/requirements-v2/Z12.csv) contains CON-023 and CON-031 and the live ledger links implementation and tests. | The fixture is narrower than both requirements; no controlled fixture-level decomposition and bidirectional consistency decision evidenced. A01. |
| SWE.3 | [Codec design note](https://github.com/zarc-labs/ZARC/blob/642f8771317b773ebc8a92cb001397683fa12a10/docs/native-observation-codec.md), [public header](https://github.com/zarc-labs/ZARC/blob/642f8771317b773ebc8a92cb001397683fa12a10/include/zarc/observation_codec.h) and [C source](https://github.com/zarc-labs/ZARC/blob/642f8771317b773ebc8a92cb001397683fa12a10/src/observation_codec.c) record the fixed boundary, encoding, checks and output-on-refusal behavior. | No separately reviewed design record or trace back from individual design choices. A01. |
| SWE.4 | [Unit-test source](https://github.com/zarc-labs/ZARC/blob/642f8771317b773ebc8a92cb001397683fa12a10/tests/observation_codec_test.c), [host CI](https://github.com/zarc-labs/ZARC/actions/runs/47079003798) and [static checks](https://github.com/zarc-labs/ZARC/actions/runs/47079003770) show fixed vectors, exhaustive fixture round-trip, refusals and analysis on GCC and Clang. | No signed review, approved regression selection rule, or retained unit verification summary covering skipped and non-applicable cases. A02, A04. |
| SWE.5 | [Zephyr replay source](https://github.com/zarc-labs/ZARC/blob/642f8771317b773ebc8a92cb001397683fa12a10/ports/zephyr/replay/main.c) uses the C decoder before running the reference controller. [Native replay CI](https://github.com/zarc-labs/ZARC/actions/runs/47079003823) passed on this specific PR test configuration. | No independently approved integration plan, reusable execution manifest or external bus peer; behavior above the fixed fixture is not demonstrated. A02, A03. |
| SUP.8 | PR, merge and test inputs have distinct identities. Logs for the host, Clang static checks and native replay point to test merge `371c2c7`, combining codec head `193f67d129dbaac2ab6a7187649c26fa465a3e8e` with base `ff5beed631d1ca5cb65243a685fda8dda54df08a`. The shipped merge commit is different. | No approved baseline/evidence manifest retained across artifact expiry or demonstrated independent restoration in this sample. A03. |
| SUP.1 | The sampled PR has public CI outcomes but no submitted GitHub review was found at inspection. | CI is not independent quality assurance. Approved review criteria, named independent reviewer, discrepancy evidence and escalation remain open. A04. |

## Internal action register

These are proposed roles, not assignments or sign-offs. Actions are OPEN unless closed by the indicated evidence, not by opening a PR. Independent assessment of the process sample is a separate deliverable.

| Action | Proposed owner role | Action and observable closure condition | State |
| --- | --- | --- | --- |
| A01 | Requirements and design owners | Approve a fixture-level contract and link each scoped behavioral obligation both ways to design/source/tests. Record explicit limits against CON-023 and CON-031 rather than inheriting acceptance. Close with a dated consistency review against the exact revision. | OPEN |
| A02 | Verification lead | Predefine unit and integration verification selection, entry/exit conditions and change-triggered regression choices. Record selected, omitted and failed cases with rationale and references to results on the tested checkout. Close with a reviewed verification summary delivered to the scope owner. | OPEN |
| A03 | Configuration manager | Store permitted evidence in a retained manifest with source/head/base/checkout distinction, dependency and compiler identities, access, retention and digests. Demonstrate that a second person can locate and rerun the cited sample from those inputs. Close with a restoration record and verification result. | OPEN |
| A04 | Quality owner and independent reviewer | Agree review criteria, confirm independence, inspect work-product and process examples and track findings to resolution or explicit escalation. Close with the authorized independent gap assessment and its reviewed action register published for the agreed audience. | OPEN |

Suggested sequence: requirements/design clarification and verification plan can proceed together; collect durable configuration evidence on the next exact run; then hand off the scoped package for independent review. Anything outside the sample needs separate scope and evidence. This page changes no baseline or acceptance state.
