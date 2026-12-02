<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Release review and dependency transition inputs

Prepare consistent review inputs for human-written and AI-assisted changes, while keeping the acceptance decision separate from automated checking.

## Review readiness

The reference compares change revision, declared scope, required test inventory and evidence hashes. Missing or failed tests block readiness. A NOT_RUN record cannot carry a passing artifact identity. Automated, conflicted or out-of-scope reviewer declarations cannot meet readiness.

A complete set of declarations can become READY_FOR_INDEPENDENT_REVIEW; acceptance stays OPEN. The tool does not verify identities, reviewer authority or artifact authenticity.

## Dependency transition

Versioned dependencies have a digest, owner, availability and legal-access disposition. A declared end-of-support or unavailable dependency identifies affected configurations and required reverification. Maintenance ownership and unresolved alternatives remain visible. No reconstruction, license admission or substitute feasibility is asserted.

## Reproduce

```sh
python tests/test_release_review_inputs.py
```

The [implementation](../tools/release_review_inputs.py) checks synthetic declarations for VER-019, VER-022, ENG-024, ENG-021 and ENG-022. Refer to [review readiness](review-readiness.md), [assurance boundaries](assurance.md) and the [candidate freeze gates](requirements-v2/FREEZE-GATES.md) for the actual decision process.
