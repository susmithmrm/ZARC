<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# WP-01: Capability ownership review packet

Review input for **ZARC-OUT-001** and **ZARC-TEC-002**. The first portfolio outcome asks whether ZARC owns only capabilities with a distinct need and justified gap. This packet proposes representative decisions and records what would falsify them. It is not independent review, a benchmark result, or a status change.

Use the [candidate requirements](requirements-v2/Z12.csv), [work-package allocation](../requirements/WORK-PACKAGES.csv), [alternative and source registers](requirements-v2/ALTERNATIVES.csv), and [evaluation method](evaluation.md). Review one exact checkout; the links below are the starting points, not substitutes for pinned evidence.

| Slice and need | Candidate ownership decision | Review evidence still required |
| --- | --- | --- |
| Embedded runtime (N01, N02) | Reuse Zephyr kernel, device and driver facilities (B02). ZARC owns the portable function and explicit composition contract, not an OS, scheduler or generic driver framework. See [architecture](architecture.md) and [Zephyr port](../ports/zephyr/README.md). | Audit native dependencies at the reviewed revision, including minimal build and link map. Resolve any mandatory duplicate or document the exception, alternative and maintenance owner under RT-001. |
| Host execution (N01) | Keep the host C harness as a reference and oracle input, not a second production runtime. Compare to a matched native Zephyr workflow and examine maintained platforms in B03 where scope and lawful access match. See the [reference lab](reference-lab.md). | Match workload, compiler options and outputs. Record raw setup and change effort and equivalent test outcomes; exclude incomparable or inaccessible features. |
| Engineering tooling (N35) | Reuse provider engines and formats (B04–B06). ZARC owns the explicit fixture and evidence reconciliation when generic providers do not supply that project-level contract. See the [provider inventory](provider-inventory.md). | Compare one existing provider-native workflow and the ZARC wrapper at pinned revisions. Measure repeatable setup/change effort without dropping failed cases, raw logs or tool identity; record license and redistribution constraints. |
| Integration (N32, N35) | Treat standards and third-party data models as peers. Retain only the project-specific composition validation or mapping that is not already supplied by an admitted alternative. See [architecture](architecture.md) and the [alternative register](requirements-v2/ALTERNATIVES.csv). | Select one representative versioned interface or configuration change. Compare outcomes, integration effort and traceability under equal constraints. Identify the maintainer and adopt the alternative if it already meets the allocation. |

## First comparison

Use the same bounded thermal-reference fixture and a single configuration-change task. Compare a pinned Zephyr-only workflow with the ZARC-plus-Zephyr workflow using the same engineer instructions, host, compiler, frozen manifest, test inputs, expected outputs and run budget. Measure setup and change effort separately, retain raw command/build/test logs and report failed or excluded trials with reasons. Require identical functional verdicts and disclose any scope that cannot be matched. The first result is a scoped comparison, not a portfolio or production claim.

## Independent decision record

For each slice record requirement and need IDs; exact revisions and tool/artifact hashes; considered alternatives and lawful access; technical constraints; functionally equivalent evidence or `OPEN` with the missing evidence; where ownership belongs; maintenance owner; reviewer identity, independence, date and decision. The allowed outcomes are reuse, coexist, justify a scoped owned capability, or leave `OPEN`. A demonstrated redundant capability should not be added merely because the project can implement it.

Record the decision through the [independent review plan](requirements-v2/REVIEW-PLAN.csv) and [review readiness guidance](review-readiness.md). SYS-010 keeps its separate release-specific feature-exclusion tests. RT-001 and TEC-002 keep their canonical acceptance criteria. No requirement or baseline status is changed by this packet.
