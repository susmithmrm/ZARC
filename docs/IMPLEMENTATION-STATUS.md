# ZARC — implementation phase plan

Use this guide to find the requirements, design, and evidence records for the checkout you are reviewing.

For proposed Automotive SPICE 4.1 readiness scope, trace review and open-gate disposition, see [process preparation](process/README.md). This is not a capability assessment.

| Question | Authoritative record |
|---|---|
| What must ZARC do and how is it verified? | [Z12 requirements and acceptance criteria](architecture/12-Requirements-Verification.csv) and [requirements change control](architecture/BASELINE.md) |
| What logical architecture was agreed for internal engineering? | [Logical baseline decision](realization/LOGICAL-BASELINE.md) and [SWE.2 realization](realization/SOFTWARE-ARCHITECTURE.md) |
| What has been reviewed, and which design gaps remain? | [Detailed architecture review record](detailed-design/ARCHITECTURE-COMPLETION.md) |
| Which configuration is being considered and which gates are open? | [Companion admission record](realization/COMPANION-ADMISSION.md) |
| What implementation and acceptance evidence has been recorded? | [Derived requirement trace](REQUIREMENT-TRACE.csv) and [verification evidence guide](HIL-AND-EVIDENCE.md) |

Run `python tools/project_status.py` from the repository root for current trace counts and candidate target status. The report reads the tracked trace and target manifests. Supply `--junit PATH` to report a particular test run alongside that status. Detailed source and test behavior must be assessed before assigning implementation coverage. Source presence, simulator results, CI results, and design review do not establish requirement acceptance.

Keep local build output and generated reports under `build/`. Use exact-commit CI artifacts for shared build logs and test runs. When referencing a result from an earlier release or review, cite its commit or tag and preserve its original verdict. The published [requirements snapshot](https://github.com/susmithmrm/ZARC/releases/tag/requirements-v1.0.0) and [logical architecture snapshot](https://github.com/susmithmrm/ZARC/releases/tag/architecture-v1.0.0) preserve their original records.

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
