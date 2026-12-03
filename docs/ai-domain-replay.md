<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Synthetic AI operating-domain replay

ADOPT-064 partial candidate. Run `python3 tools/ai_domain_replay.py` for the pinned synthetic boundary, missing and degraded quality, in-domain shift and ambiguous-score cases. The existing affine model executes only for in-scope inputs; the uncertainty check can then suppress model advice. Reports exact scenario hash, per-case numeric error where available, and fallback counts. This narrow host fixture is not a real dataset, approved operating domain, application safety fallback or acceptance.
