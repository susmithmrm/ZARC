# ZARC logical software architecture 1.0.0 — internal design baseline

Copyright (c) 2026 Susmith Manalil Radhakrishnan. SPDX-License-Identifier: MIT.

**Decision:** freeze the logical design snapshot for controlled internal engineering reference, pursuant to the user's explicit instruction of 29 November 2026, after final internal design review and successful release validation. This is a requirements-derived design baseline, not completed SWE.2 acceptance, not approval of every configuration, not a product/software release and not independent agreement. The GitHub release is a pre-release on the architecture review branch; main remains unchanged until the applicable review and merge gates are satisfied.

**Authority:** [requirements-v1.0.0](https://github.com/susmithmrm/ZARC/releases/tag/requirements-v1.0.0) at `f0ba658a7eab25bd46f705deddf9e4dcb538dbbd`; Z12 remains sole normative requirements register. [AGENTS.md](../../AGENTS.md) and [requirements change control](../architecture/BASELINE.md) continue to govern. No new product requirements or alternate baseline.

## Controlled scope

Freeze the exact logical static/dynamic architecture, 28 responsibility areas, 18 interface families, all 267 individual realization decisions and verification references, 101 selection expressions, four profile design directions, lifecycle and deployment models, and planning trace. Candidate examples and analysis contained in the snapshot are preserved with their OPEN or NOT_ADMITTED labels; they are not approved configuration allocations. The [logical manifest](LOGICAL-BASELINE.json) pins exact file identities, including review and reference evidence at publication. Logical interface semantics are stable; concrete ABI, workload and quantitative limits remain subject to approved allocation. The release tag and package are immutable by policy. New evidence may be maintained separately; no silent replacement of the snapshot.

## Final review disposition

| Area | Internal logical review |
|---|---|
| Mission and vision | Native Zephyr, portable reusable domain logic, optional host/AI, open contracts, bounded authority, observable and evolvable design preserved; lifecycle savings not claimed |
| Requirement consistency | 267 primary allocations and individual design reviews; original acceptance, method, gate and verification identity retained; no accepted requirement evidence |
| Static and dynamic design | Defined logical components, dependency direction, lifecycle, failure and ownership boundaries; actual native resolved graphs and quantitative contracts remain OPEN |
| Technical alternatives | Native versus duplicate infrastructure, build-time versus runtime composition, optional providers, deployment boundaries and measured cost criteria reviewed; target feasibility remains OPEN |
| Verification | All five CI lanes passed at the predecessor implementation/experiment commit; exact release design checks required; simulator experiment and inventory collection are not physical or WCET proof |
| Agreement | User authorizes logical snapshot only; accountable product/configuration and independent approval still OPEN |

## Mandatory outstanding gates

| Gate | Disposition | Required closure |
|---|---|---|
| A01 | OPEN | Accountable configuration and affected-party agreement, independent reviewer where allocated |
| A02 | BLOCKED | Resolved native graph, ownership, dependencies, selected/disabled code and data reconciliation |
| A03 | BLOCKED | Approved scope and product facts, all applicable selections and reviewed exclusions, portfolio obligations retained |
| A04 | BLOCKED | Actual runnable/interrupt/callback inventory, supported timing analysis, approved workload and nonblocking owner behavior in the application |
| A05 | BLOCKED | Approved and measured startup, CPU, stack, RAM, flash, queue, energy and headroom allocations |
| A06 | OPEN | Concrete approved interface/lifecycle bounds, fallback, local authority and data/access policy |
| A07 | OPEN | Exact verification procedures, evidence allocation, accountable reviewer and independence |

All 267 acceptance traces remain OPEN. The retained application was not modified. G1-C-LAB physical acceptance, multi-vendor and multi-controller portfolio proof, supplier agreements, licensed standards review, safety/cybersecurity and independent Automotive SPICE assessment remain separate. No blanket support, regulatory, cost or qualification claim. An experiment pass cannot close any of these gates automatically.

## Change control and SWE.3 handoff

Record change request, rationale, affected Z12 IDs, architecture/configuration/interface impacts, timing/resources, safety/security, compatibility, supplier and verification/evidence impact. Obtain accountable approval and required independent review before changing controlled architecture. Update affected trace and verification allocations, run applicable checks, version and publish the successor snapshot; never move released tags. Changes to frozen requirements require a separate SUP.10 requirements baseline revision. Maintain original evidence and decisions for configuration control.

Proceed with detailed design only for independently admitted work packages under AGENTS.md; resolve A01–A07 for the affected scope first. WP01 companion-first composition and applicability, then allocated execution/lifecycle, observability and selected interfaces. No unconditional implementation start or merge is authorized by this logical snapshot.

Release artifacts: logical architecture archive, manifest and SHA256SUMS; exact configuration is identified by the release tag. Do not describe this pre-release as the completed SWE.2 or production release.
