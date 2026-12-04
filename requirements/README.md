# Requirements and evidence

ZARC maintains one approved requirements baseline: [1.1.0](https://github.com/zarc-labs/ZARC/releases/tag/requirements-v1.1.0). The integrated [2.0.0 candidate](../docs/requirements-v2/Z12.csv) is a development proposal pending [review and freeze](../docs/requirements-v2/FREEZE-GATES.md). The [5.0.0 controlled register](../docs/requirements/5.0.0/README.md) is under signed freeze review.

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

Structural checks do not approve a requirement, evidence or release. At the documentation baseline there are 329 candidate rows, 75 scoped mappings, 254 unmapped rows, no accepted implementation results and no independent sign-off. Use the CSV for current counts and the [status guide](../docs/remaining-work.md) for interpretation. Preserve the published baseline and acceptance criteria until the formal change process authorizes promotion.
