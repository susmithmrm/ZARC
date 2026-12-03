<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# GraphML trace exchange candidate

SUP-014 preparation. The selected candidate profile uses the open
[GraphML format](https://graphml.graphdrawing.org/specification.html) rather than
assuming ReqIF or access to a commercial tool. It exchanges a bounded directed
trace graph: stable requirement, configuration, verification and evidence
identifiers, version and verdict fields, record digests, and typed link IDs.
The profile restricts scopes and link endpoints, refuses ambiguous metadata,
and reports unsupported optional GraphML fields and affected object IDs. It
does not silently reinterpret them as native fields or write back to Z12.

```sh
python tools/trace_graphml_exchange.py export input.json exchange.graphml
python tools/trace_graphml_exchange.py import exchange.graphml imported.json
python tests/test_trace_graphml_exchange.py
```

The [workflow](../.github/workflows/trace-graphml-exchange.yml) takes three
actual requirement and verification IDs and traces from the exact candidate
checkout. It separates NOT_RUN test status from recorded candidate ledger-row
digests. The hash-pinned, separately maintained [NetworkX implementation](https://networkx.org/documentation/stable/reference/readwrite/graphml.html)
reconstructs the open-format graph without importing the ZARC converter,
re-exports it with an extra field, and reads its own export. The ZARC converter
then independently reads the return file, checks semantic equality and lists
the unsupported field explicitly. CI retains both GraphML files, native
snapshots, tool version, comparison report and hashes.

This is a narrow graph profile, not full GraphML compatibility or ReqIF support.
Use trusted local files only. A record digest does not authenticate the source,
prove a test result or approve an exchange authority. Tool/profile adoption,
owner-authorized disclosure and independent review remain open.
