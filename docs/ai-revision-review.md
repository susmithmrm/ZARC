<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Offline synthetic model revision review

ADOPT-068 partial candidate. Run `python3 tools/ai_revision_review_fixture.py`. The existing pinned workload evaluates a changed affine bias. A synthetic review record binds prior and proposed identities, evaluation digest and fixture impact. Missing or failed evaluation, missing review and post-review changes are refused. The reviewer field is an unauthenticated fixture label, not a human or authorization. No production deployment or independent acceptance occurs.
