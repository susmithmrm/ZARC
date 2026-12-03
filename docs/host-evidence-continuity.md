<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Cross-revision host evidence continuity

OUT-008 preparation. Replay three known changes drawn from Git history against
the same standalone host method. Each before/after record comes from actual
portable C output at its own clean checkout, validated against the fixed
four-scenario logical oracle. The workflow retains six scoped manifest
inventories, input hashes, replay records, comparison reports and the exact
analysis checkout. Run from a full checkout:

```sh
python tests/test_host_evidence_continuity.py
bash tests/run_host_evidence_continuity.sh build/evidence-continuity
```

- The pacing-option change to the original C recorder invalidates the old
  scope even though the default logical observations agree.
- A documentation-only change preserves the original exact-revision evidence
  as a candidate for review. The old manifest is not relabeled as new evidence.
- A new tool outside the declared dependency scope and documentation allowlist
  has unknown impact, even where observed values agree.

This is a fixed host fixture, not a general dependency analyzer or reuse
authority. Compiler and interpreter executables are identified, not every
dynamic library or runner assumption. Cross-organization custody, trusted
external digests, configuration-specific dependencies and an independent
recipient decision are open. No old result satisfies a current required test.
