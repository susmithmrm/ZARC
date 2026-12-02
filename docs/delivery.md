<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Engineering delivery and admission

Delivery is organized around outcomes and exit evidence, not feature counts.

| Gate | Objective | Required exit evidence |
|---|---|---|
| G0 | Allocation and architecture | Approved scope, feasibility, allocations, architecture and risk |
| G1 | Portable and native laboratory | Benign execution and allocated lab budgets |
| G2 | Physical portability and developer lifecycle | Exact-target portability, recovery and reproducible workflow |
| G3 | Selected hosts, peers and heterogeneous integration | Applicable protocol, resource and isolation evidence |
| G4 | Scoped assurance and partner review | Applicable safety, security and independent partner evidence |
| G5 | Portfolio adoption | Independent adoption evidence, exact release and support decision |

These gates are distinct from the requirements freeze gates. The [16 work packages](../requirements/WORK-PACKAGES.csv) allocate the candidate; [current implementation](../requirements/CURRENT-IMPLEMENTATION.csv) and [remaining work](remaining-work.md) identify evidence gaps. Historical verification guidance remains available at [the pinned revision](https://github.com/zarc-labs/ZARC/blob/c0bd2c392af986df052a8f0bfbf2a965702c7801/docs/architecture/09-Verification-Engineering.md).

Engineering streams cover contracts, composition, native execution, communications, local authority and supervision, diagnostics, lifecycle and recovery, evidence and change impact, virtual and physical validation, security, governance and supplier participation. Use upstream facilities wherever they meet allocated needs; justify new mechanisms with measured gaps.

The immediate laboratory progression is shared host and virtual ECU reference execution, same-revision artifact comparison, approved benign fixtures and actual physical measurements on nominated boards. No vehicle actuator connection is authorized by this guide.
