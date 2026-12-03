<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Frozen 30-worker requirement packets

[Manifest](../requirements/UNMAPPED-30-PACKETS.json) captures exactly 207 unmapped obligations at its specified baseline commit, partitioned into 30 non-overlapping work packets within existing work packages. AGENT labels are prospective worker IDs, not running agents. Every assignment remains UNASSIGNED. The split balances requirement counts approximately while preserving work-package scope; effort and dependencies are not inferred. All 122 previously partially mapped obligations also need remaining work and independent acceptance.

Use a full-history checkout and run `python tools/worker_packets.py` for inventory or `python tools/worker_packets.py --lane AGENT-01` for the first packet, including exact canonical requirement text, acceptance criteria, trace and owner roles. CI validates coverage against the frozen Git commit and produces 30 separate JSON packets. Before starting any packet, re-read main and check concurrent work, merge conflicts and prerequisites. This is a dispatch-ready allocation, not autonomous execution, an approved release or an assurance decision.
