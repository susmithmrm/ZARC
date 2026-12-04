<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Customer integration review prerequisites

SUP-017 preparation for two public synthetic records, not customers or agreements. The command reruns the [existing supplier onboarding validators](supplier-onboarding-fixture.md) for the actual source and sink fixtures, binds each exact package and fixture result to a distinct controlled record, and attaches the existing canonical requirement/acceptance hashes. It does not create, revise or duplicate Z12.

```sh
python tools/customer_package_review.py > customer-package-review.json
```

A reviewed real integration requires an authorized product/integration owner and customer quality decision owner to identify the two representative customer packages and agree the exact configuration, clause references, evidence audience, confidentiality/access conditions, responsible parties, verification criteria and acceptance authority. In a controlled system they should map each customer clause either to an exact existing canonical obligation or an owned product-specific allocation; keep the two records and their Evidence IDs distinct. The independent or customer reviewer must review the applicable scoped evidence and record the precise acceptance decision. The tool does not contact anyone.

Each named quality framework is an **input gap**, not an assumed requirement or exclusion: IATF customer-specific requirements, APQP/PPAP or VDA 2, FMEA, 8D and field change. The responsible parties must supply the actual clauses, applicability and evidence obligations, or record authorized non-applicability. Use only material authorized for that record and audience. These public synthetic fixtures include no private contract or application, no applicability assessment, no published customer decision and no platform certification. Both real partner packages and SUP-017 acceptance remain open.
