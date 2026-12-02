<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Engineering collaboration and change assessment

Three candidate tools support engineering decisions without automatically approving them.

| Tool | Executable scope | Deliberate limit |
|---|---|---|
| [Engineering facts](../tools/engineering_facts.py) | Versioned benign fact revisions, exact base digest, equal value provenance and conflict blocking | No external supplier authority or approved change decision |
| [Change impact](../tools/change_impact.py) | Requirement/path links, parent/child review candidates, unresolved and unmapped items | No complete dependency graph or evidence/test waiver |
| [Observation topology](../tools/observation_topology.py) | Compare declared source, binary and provider identities to offline recordings; flag missing, unexpected, stale and mismatched observations | No authenticated discovery, time synchronization or actual vehicle state |

The fact tool preserves submitted/base revisions even when no resolution exists. Unit conversion, deletion, external identity validation and reviewed resolution are open. The topology inventory is caller-declared, with receipt age measured on a separate caller-controlled logical clock; missing or stale reports do not yield usable observations. Retain raw quality and fault.

Run CTest or the individual Python tests. To assess a source change:

    python tools/change_impact.py --path src/control.c

For ZARC-ENG-008 and ZARC-VER-021 reference cases:

    python tools/change_impact.py --reference-cases cases.json

Each case declares id, paths, changed_requirements, affected_checks, unaffected_checks and unknown_checks. The three check sets must completely and disjointly partition the verification ID inventory; unknown is not unaffected. Each case must identify a change. Reports identify known misses, unnecessary known-unaffected selections, uncertain checks, unresolved triage and unknown paths; totals are counts across cases, not unique checks or effort savings.

Synthetic labels test misses, false inclusions and malformed partitions. They do not prove a reviewed real corpus or authorize skipping CI. Compare with [evaluation strategy](evaluation.md) and [assurance](assurance.md).

Related candidate contracts: [incident reproduction and logical coordination](incident-coordination.md), [scoped evidence and correlation](scoped-evidence.md), and [host measurement](host-measurement.md).
