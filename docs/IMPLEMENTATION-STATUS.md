# ZARC — implementation status and open work

This is a navigation guide to engineering progress and open work for the checkout you are reviewing. It does not duplicate the live evidence register or claim product acceptance.

**At a glance:** Requirements and the logical design have internal baselines; software candidate engineering is underway. Physical target admission, independent assurance and production acceptance remain open.

For proposed Automotive SPICE 4.1 readiness scope, trace review and open-gate disposition, see [process preparation](process/README.md). This is not a capability assessment.

## How to read the project status

A design decision, source mapping, test result and accepted requirement are different records. Use the following distinctions when reviewing progress:

| Label | Meaning |
|---|---|
| Frozen baseline | Approved for internal reference; not a qualified product |
| Candidate | Proposed configuration, implementation or evidence under review |
| OPEN | An acceptance criterion, review or dependency remains unresolved |
| NOT RUN | No accepted execution verdict is recorded for the requirement |
| Accepted | Requires the approved scope and evidence for the exact configuration |

## Where to find authoritative records

| Question | Authoritative record |
|---|---|
| What must ZARC do and how is it verified? | [Z12 requirements and acceptance criteria](architecture/12-Requirements-Verification.csv) and [requirements change control](architecture/BASELINE.md) |
| What logical architecture was agreed for internal engineering? | [Logical baseline decision](realization/LOGICAL-BASELINE.md) and [SWE.2 realization](realization/SOFTWARE-ARCHITECTURE.md) |
| What has been reviewed, and which design gaps remain? | [Detailed architecture review record](detailed-design/ARCHITECTURE-COMPLETION.md) |
| Which configuration is being considered and which gates are open? | [Companion admission record](realization/COMPANION-ADMISSION.md) |
| What implementation and acceptance evidence has been recorded? | [Derived requirement trace](REQUIREMENT-TRACE.csv) and [verification evidence guide](HIL-AND-EVIDENCE.md) |

## Check live progress

From the repository root, run:

```sh
python tools/project_status.py
```

This produces current trace counts and candidate target status. The report reads the tracked trace and target manifests. Supply `--junit PATH` to report a particular test run alongside that status. Detailed source and test behavior must be assessed before assigning implementation coverage. Source presence, simulator results, CI results, and design review do not establish requirement acceptance.

Keep local build output and generated reports under `build/`. Use exact-commit CI artifacts for shared build logs and test runs. When referencing a result from an earlier release or review, cite its commit or tag and preserve its original verdict. The published [requirements snapshot](https://github.com/zarc-labs/ZARC/releases/tag/requirements-v1.0.0) and [logical architecture snapshot](https://github.com/zarc-labs/ZARC/releases/tag/architecture-v1.0.0) preserve their original records.

## Exact-revision review worklist

Run the existing [closure planning tool](../tools/m03_closure_plan.py) from a checkout containing the controlled reference history:

```sh
python tools/m03_closure_plan.py --revision HEAD --out build/m03-closure-plan.json
```

The CI candidate-graph artifact contains the same report. Its `review_worklist` indexes every canonical requirement, including mapped requirements that still need acceptance evidence, together with the exact source/test references, open-evidence text, owner role, historical planning category where available, and component-related deviation/gate review leads. It retains all architecture gates and findings, including corrected-in-record findings, from the same commit. The input snapshot digests are recorded. The [regression](../tests/m03_closure_plan_test.py) checks complete membership and rejects unsupported verdict changes.

Use this worklist to partition evidence preparation by owner role and identify unresolved dependencies without removing mapped requirements from review. It is not a named reviewer assignment, independent assessment, approved applicability decision, execution verdict or release approval. A historical mapping-gap category does not capture every current blocker. Any actual review or acceptance must use the existing controlled evidence process.

## Remaining engineering work

| Workstream | Planned result |
|---|---|
| Source assessment | Actual code and test allocations mapped to Z12 |
| Component architecture | Typed composition, deployment identities and system graph |
| Observability | Authorized views, provenance and bounded resource measurement |
| Lifecycle | Version compatibility, state migration and recovery |
| Integration | Selected physical targets, peers, host and AI providers |
| Verification | Positive, negative, boundary and integration evidence |
| Assurance | Independent review for the exact product configuration |

Use [Z16 realization](architecture/realization/16-Implementation-Realization.md), [development allocation](architecture/realization/17-Development-Allocation.csv) and [Z09 verification](architecture/09-Verification-Engineering.md). Hardware support, vendor dependencies, independent qualification and production acceptance remain open.

