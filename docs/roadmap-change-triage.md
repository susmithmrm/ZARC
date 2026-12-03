<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Roadmap change triage exercises

ENG-030 candidate: `python3 tools/roadmap_change_triage.py` projects three hypothetical changes against five exact committed candidate tables. The cases exercise provider obsolescence (Zephyr), change to a standard exchange format (ReqIF), and a new setup need indicated by stakeholder evidence. Each records the public source and its limits, scoped alternatives, actual requirement traces, a reuse/defer/develop recommendation, and open impact on mandatory core scope. It detects a missing or incomplete reverse need trace and never generates authorization to change the baseline.

The report hashes all inputs and describes a reproducible decision exercise. It does not detect live policy or standards changes, assert new stakeholder facts, exercise governance approvals, or accept any requirement. Run `python3 tests/test_roadmap_change_triage.py` for the real-checkout and missing-trace tests.
