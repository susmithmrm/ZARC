<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Read-only CSV exchange of native reference observations

Candidate ZARC-OUT-005 evidence: the native C reference recording can be
projected into a versioned offline exchange, independently ingested by the
[DuckDB CSV reader](https://duckdb.org/docs/stable/data/csv/overview.html) with a
fixed numeric schema. This is separate from the finite SSE replay and MDF
reader paths. The verifier checks exact source, binary and recording
identity, profile and authority, units, row order and values. The reader
release is pinned. Each verification uses a fresh in-memory connection and
a bounded copy of the exact artifact; changing recordings requires reopening
with the matching identity.

The profile is historical export only. Generation and recorded logical
milliseconds are distinct. A bad fixture input-quality code yields a null
reported temperature, not zero or a current value. A good input-quality code
does not establish that the controller accepted the sample, that a physical
measurement exists, or that the sample is still fresh. The profile does not
publish demand or accept commands.

Run `tools/recording_csv_peer.py export` with an existing reference recording
and a new destination, then run its `verify` command with the same recording
and destination. CI tests the exact valid and invalid fixture projections and
retains source, CSV, manifest and verification report. The format is a scoped
candidate, not a standardized automotive integration. Live peers, deployed
authority or timing budgets, and an independent portfolio review remain open.
