# Requirements and evidence

The [published 5.0.0 release](https://github.com/zarc-labs/ZARC/releases/tag/requirements-v5.0.0) is ZARC’s approved internal requirements baseline. Its [controlled register](../docs/requirements/5.0.0/README.md) links to the signed approval and exact publication files. The tables below describe implementation mappings for the [2.0.0 candidate](../docs/requirements-v2/Z12.csv).

| Register | Role |
|---|---|
| [Candidate model](../docs/requirements-v2/REQUIREMENTS-MODEL.md) | Hierarchy, applicability and verification model |
| [Predecessor reconciliation](../docs/requirements-v2/RECONCILIATION.csv) | Preserved obligations and dispositions |
| [Work packages](WORK-PACKAGES.csv) | Design allocation |
| [Implementation allocation](IMPLEMENTATION-ALLOCATION.csv) | Proposed design/evidence links |
| [Current implementation](CURRENT-IMPLEMENTATION.csv) | Scoped executable or verification candidates and unmapped rows |
| [Proposal reconciliation](proposal-reconciliation.json) | Earlier proposal mapping, including unresolved obligations |
| [Review plan](../docs/requirements-v2/REVIEW-PLAN.csv) | Independent review inventory |

From the repository root:

```sh
python tools/check_requirements.py
python docs/requirements-v2/verify_candidate.py
python docs/requirements-v2/test_verify_candidate.py
python tools/review_readiness.py
```

Structural checks do not approve requirements, evidence, or releases. Use the [current implementation register](CURRENT-IMPLEMENTATION.csv) for scoped mappings and the [status guide](../docs/remaining-work.md) for interpretation. Preserve the published baseline until the formal change process authorizes promotion.


## Historical requirements

- [Requirements 1.1.0](https://github.com/zarc-labs/ZARC/releases/tag/requirements-v1.1.0) is the previous published baseline.
- [The 3.0.0 candidate](https://github.com/zarc-labs/ZARC/tree/f272af2802293cf22db28aa3a08241ca6d61cdb0/docs/requirements-v3) preserves its register and proposal trace at the original commit.
