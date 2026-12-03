<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Trace and verification-status publication candidate

ZARC-ADOPT-051 preparation. The [status publisher](../tools/trace_status_publication.py)
joins canonical IDs to the current mapping ledger and refuses stale verification
IDs and unsupported ledger states. Build it at the checkout you intend to publish:

```sh
python tools/trace_status_publication.py --commit "$(git rev-parse HEAD)"
python tests/test_trace_status_publication.py
```

The [workflow](../.github/workflows/trace-status-publication.yml) retains an exact
checkout report as an Actions artifact. Its default artifact publishes candidate
trace only: it neither invents configuration records nor equates no results to
a pass. Approved configuration-specific verification metadata and the
organization's publication decision are not present in the candidate checkout.

For testing or separately authorized publication, an explicit
`--public-verification-metadata FILE` may provide schema version 1, the full
`source_commit`, a `publication` value of `PUBLIC_METADATA_ONLY`, and the
following arrays. Do not supply private metadata, results or files. The label
is not itself organizational approval.

- `configurations`: `id`, `status` (UNASSESSED, UNSUPPORTED or SUPPORTED), and
  `support_ref` (a public opaque reference, required unless UNASSESSED).
- `results`: `configuration`, `requirement`, `verification`, `status`,
  `evidence_sha256`, and `review_ref` (a public opaque reference).
  Omitted scope/requirement entries appear as MISSING. NOT_RUN, BLOCKED,
  FAILED and PASSED remain separate. FAILED, PASSED and RECORDED_ACCEPTED
  require an evidence digest; RECORDED_ACCEPTED additionally requires a review
  reference and a supported configuration in the exact-revision input.
  NOT_RUN has no digest; BLOCKED can carry a digest for the blocking record.
  All statuses except RECORDED_ACCEPTED require a null review reference.

Only the allowlisted fields are projected, with input hashes. No signature,
authority, artifact content or reviewer independence is verified by this tool.
Formal verification, publication authorization, integration into a public
configuration-status view, and independent comparison against approved records
remain open. The workflow never publishes caller-supplied result metadata.
