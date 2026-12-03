<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Tool inventory and confidence gaps: host observation codec

ADOPT-033 preparation for one engineering tool use: the synthetic host C observation codec contract. The selected tools are not in an approved safety toolchain in this analysis. This is not a classification, qualification, safety argument, Automotive SPICE rating, or a release decision. See the [separate process crosswalk](aspice-observation-codec-preparation.md).

## Observed evidence

The following actual runs sampled the codec change [#188](https://github.com/zarc-labs/ZARC/pull/188), whose job logs identify test checkout `371c2c7330b45acc786585d3fe71d4a1262fd3dd`. This is the tested merge, not a PR head or a subsequent main revision. The source/test paths were also located in the [review baseline](https://github.com/zarc-labs/ZARC/commit/a18b53bb8e8141a54883b31746d3bd79ff206897).

| Tool use | Observation and source |
| --- | --- |
| Host compile, regression | [GCC job](https://github.com/zarc-labs/ZARC/actions/runs/47079003798/job/144157666245) identifies GNU 13.3.0; [Clang job](https://github.com/zarc-labs/ZARC/actions/runs/47079003798/job/144157665766) identifies Clang 18.1.3. Both log Python 3.12.3, Ubuntu runner image `20261129.29.1`, and the passed codec contract. |
| Static analysis | [GCC static job](https://github.com/zarc-labs/ZARC/actions/runs/47079003770/job/144157666776) identifies GNU 13.3.0 and runner image `20261122.23.1`; [Clang static job](https://github.com/zarc-labs/ZARC/actions/runs/47079003770/job/144157666270) identifies Clang 18.1.3 and runner image `20261129.29.1`. Both jobs succeeded. Identical source and compiler version strings do not establish identical environments or analyzer capabilities. |
| Adjacent native comparison | [Native replay job](https://github.com/zarc-labs/ZARC/actions/runs/47079003823/job/144157665413) reports CMake 3.31.6, GNU 13.3.0 and Zephyr 4.2.0 at `413b789deb391d3a37d06b463288a5fe765ee57e`. Four logical scenarios matched the host reference. This comparison shares portable C code with the host and is not an independent tool oracle or physical evidence. |

The dedicated host workflow runs the codec contract for GCC and Clang, saves the actual checkout, CMake selections, invoked/resolved executable paths, tool banners and executable SHA-256, cache hash, test binary hash, and CTest XML from that run. It refuses to generate the record if CMake selected a different compiler than requested. The manifest is collected from the specific build; no prior runner version is assumed. The inventory includes configuration/generation dependencies used to gather evidence, not just the tools that compile the codec. The historical replay and static jobs are adjacent corroboration, not part of this new artifact.

## Candidate tool confidence questions

| Tool scope | Possible impact on this work product | Observed check and gap | Proposed closure for an approved use |
| --- | --- | --- | --- |
| CMake and configured build executor | Wrong flags, source selection or tool resolution could produce a passing but out-of-scope binary. | Cache/real-path matching and binary identity support review; selected command coverage and failure-detection validation are not established. | Have a build owner reconcile the exact compile/link inputs and independently demonstrate deliberate wrong configuration is detected. |
| GCC and Clang, with linker and runtime inputs | A compiler or linker error could create incorrect codec behavior or invalidate the observed test conditions. | Two compiler families, known expected bytes, exact bounds and refusal tests reduce reliance on one execution path. Shared sources and host-only coverage leave correlated failure and target differences. | Approve exact intended platforms/options and identify resolved assembler, linker and runtime closure; assess representative validation cases and vendor evidence for the approved tool use. |
| CTest, test binary and Python evidence collection | Wrong test selection, an unexecuted case or erroneous evidence recording could present an unjustified pass. | No-test-as-error, CTest XML and a distinct test binary hash support reconciliation. XML producer/consumer and tool behavior have not been independently reviewed. | Review raw outcomes against the harness and independent expected vectors; exercise skipped tests, corrupted artifacts, wrong identities and management of tool changes. |
| Native replay and analyzer paths (adjacent, no new qualification scope) | An analyzer can miss faults and native simulation can diverge from selected physical targets. | Run logs and source identity provide historical reproducibility anchors; artifact retention, transitive dependency reproducibility and exact target applicability are open. | Inventory the actually selected full toolchain after safety/product allocation; document failure modes, detection rationale and chosen validation/review methods. |

Proposed owners: verification lead to document intended use and misuse, configuration manager to retain tool/evidence baselines and tool changes, independent tool assessor to review impact, detection and any qualification obligation, and product safety owner to decide actual applicability. All decisions are **OPEN**. Do not equate SHA-256 identity or a passing test with tool validation and do not infer a tool confidence level.
