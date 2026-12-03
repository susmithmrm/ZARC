<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Supplier onboarding: synthetic exchange records

For SUP-001 and SUP-018 preparation, two benign fixture suppliers provide separately versioned owner, interface, dependency, build-profile, license and limitation declarations. Their shared composition includes a count-producing source and a required-input sink. Existing ZARC composition validation checks the actual interfaces and exact dependency graph. Each packet additionally checks exact packet-selected port and dependency declarations against the plan, requires an exercised component, and records the result digest. No proprietary implementation source is requested or loaded.

```sh
python tests/test_supplier_onboarding.py
python tools/supplier_onboarding.py lab/supplier-onboarding/source-packet.json lab/supplier-onboarding/composition.json LICENSE
python tools/supplier_onboarding.py lab/supplier-onboarding/sink-packet.json lab/supplier-onboarding/composition.json LICENSE
```

Onboarding checklist: include an accountable declared owner and exact component version; versioned port and dependency identities matching an executable validator input; the selected build/profile designation; the declared MIT notice digest and the notice; and explicit limitations. The checked composition, packet and local conformance result have distinct digests. Missing fields, changed notices, mismatched versions, and incompatible plans are refused. CI retains both report records. The only supported build profile is declarative composition; it does not compile binary supplier code. A matching notice/digest verifies fixture identity, not ownership, license validity, or admission.

The fixture companies are synthetic. Actual supplier onboarding, independent conformance using the public SDK, binary/ABI or deployment verification, broader licensing, and independent acceptance remain open. No external authority or endorsement is asserted.
