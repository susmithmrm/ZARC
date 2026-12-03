<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Optional GraphML dependency change review

ADOPT-034 preparation. The selected test-tool dependency
[NetworkX](https://pypi.org/project/networkx/3.4.2/) did not have a lock at
the named predecessor. Compare the exact Git checkout and hash-pinned lock
to the actual wheel and its metadata. Require the exact provider version,
published Python and license declarations, and no default transitive
dependencies outside the selected review scope. From the same wheel, run the
existing independent GraphML roundtrip and reject stale/unknown reports.

The workflow retains revision, lock and wheel digests, Python runtime,
declared compatibility and license metadata, the semantic exchange report
and the bounded result. The package is installed without optional extras or
runtime deployment commitments. This does not claim legal sufficiency,
external support commitments, approval of the inventory or an upgrade
policy. Owners must still decide those gates for every admitted release.
