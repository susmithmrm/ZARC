# ARC-027 - Detailed-design readiness and freeze criteria

Status: draft. This document does not approve the architecture. Approval requires the process in section 4, which has not run.

## 1. Readiness summary

| Area | State | Notes |
| --- | --- | --- |
| Frozen baseline identity and integrity | Ready | `baseline.json`; verifier PASS |
| Requirement coverage | Ready (structure) | 380/380 requirements, 46/46 clauses allocated; no unallocated rows |
| Traceability machine-readable and bidirectional | Ready (structure) | Generator `--check` PASS; report regenerated |
| Capability, component, interface registers | Ready | 23 capabilities, 30 components, 28 interfaces |
| ADR set | Ready | ADR-0001..ADR-0020 |
| Narrative architecture chapters | Ready for review | ARC-001..ARC-027 drafted |
| Views | Pending render | 22 VIEW sources required; rendering status recorded in views/README.md |
| NFR allocation | Ready | Values fixed only where SRS fixes them |
| Safety/security concepts | Ready as concepts | No certification, assessment or acceptance claimed |
| Technology evaluation | Ready with open licence items | DEP-003/008/022 open |
| Alternatives | Ready | Gate-driven decision recorded |
| Feasibility | Partially demonstrated | FE-001..FE-003 run; no product runtime evidence |
| Risk register | Ready | RISK-001..RISK-020 |
| Change-request register | Open by design | CR-001..CR-015 proposed to requirements owner |
| CI gates | Pending implementation | Requirements verifier + trace check + architecture validator |
| Independent review | Not performed | No independent human reviewer has reviewed this package |
| Profile acceptance | NOT RUN | No acceptance verdict exists |

## 2. What "ready for detailed design" means here

Detailed design may start when:

1. All 380 requirements and 46 clauses remain allocated with zero unallocated, and the generator check is green.
2. Every identifier referenced in prose exists in the registers (checked by the architecture validator).
3. Every view source renders and is listed with a rendered artifact.
4. No open CR blocks a core design decision. CRs may remain open if the design can proceed behind a declared parameter.
5. No blocker-severity finding remains open in the review record.
6. The CI workflow runs the requirements verifier, the traceability check and the architecture validator, and all pass on the branch.

## 3. Freeze criteria for the 5.0.0 architecture baseline

| # | Criterion | Evidence required | Status |
| --- | --- | --- | --- |
| F1 | Frozen SRS untouched and verified | verifier PASS, hashes match | Met (recorded) |
| F2 | Full allocation, no orphans or duplicates | generator check, report | Met (generated) |
| F3 | Bidirectional traceability present | report sections | Met (structure) |
| F4 | All deliverables ARC-001..ARC-027 present | README register, file links resolve | Pending final render/validator |
| F5 | 22 views authored and rendered | views/ artifacts | Pending |
| F6 | Interface inventory and ICD plan complete | interfaces.csv, ARC-008 | Met |
| F7 | NFR allocation with no invented thresholds | ARC-020 | Met |
| F8 | Safety/security/sim/AI boundaries documented without over-claiming | ARC-012..ARC-015 | Met |
| F9 | Technology evaluation and alternatives with sources | ARC-016, ARC-017 | Met with open licence items |
| F10 | Risk and CR registers populated | ARC-023, ARC-024 | Met |
| F11 | Commercial and feasibility honesty | ARC-022, ARC-026 | Met (negative results stated) |
| F12 | CI green with gates enabled | workflow run on branch | Pending |
| F13 | Review record with all 11 perspectives | review-record.md | Met (internal role review only) |
| F14 | Independent human review | signed verdict by named independent reviewer | **Not met** |
| F15 | PR opened with required sections, not merged | PR link | Pending |

Freeze means F1-F13 and F15 are met and F14 has a scheduled reviewer. Acceptance (profile claims) remains separate and is NOT RUN.

## 4. Approval process (not yet executed)

1. Open PR from `design/5.0.0-system-architecture` with scope, baseline, decisions, traceability, validation, risks, open clarifications, limitations and readiness.
2. CI runs the three gates; results attached to the PR.
3. An independent reviewer with a recorded independence declaration reviews the package (ZARC-VER-022).
4. The reviewer either approves, requests changes, or rejects with findings. Findings enter `review-record.md`.
5. On approval, the architecture baseline is tagged with an immutable identity and the freeze checklist is signed.

No step above has occurred. This document must not be cited as evidence of approval.

## 5. Known limitations carried into detailed design

- No product runtime evidence; timing and footprint are unmeasured (RISK-001/002).
- ICD content is planned, not authored (INT-001..028 are contracts-in-principle).
- Diagnostic, attestation, policy-gate and schema-language choices remain open (CR-003/005/007/008).
- Commercial case is untested (RISK-007).
- The package was prepared with AI assistance under ZARC-ENG-023/024 and ZARC-VER-019 controls; human review is mandatory before any use.

## 6. Immediate next steps

1. Render the 22 views and record their status.
2. Implement `tools/verify_architecture.py` and the CI workflow; run it.
3. Address findings of the internal review recorded in `review-record.md`.
4. Open the PR; request independent review.
5. Schedule the bounded lab experiments FE-004..FE-006 only after architecture approval.
