<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Comparing execution evidence

The inventory reconciles independently obtained provider artifacts for one exact source revision. It compares actual logical frames with a fixed oracle, validates provider-specific identity fields and checks the virtual-time grid. It does not manufacture evidence or establish physical fidelity.

```sh
python tools/provider_evidence.py HOST_DIRECTORY --native NATIVE_DIRECTORY --qemu QEMU_DIRECTORY --renode RENODE_DIRECTORY --silkit COORDINATED_DIRECTORY
```

The host directory contains the four SCENARIO-host.json files from native replay or equivalent validated host runs. Each other directory is optional; missing evidence is reported MISSING. Obtain original artifacts from trusted execution workflows on the same checkout. Do not mix PR revisions.

For concurrent native_sim, QEMU, Renode and coordinated SIL Kit execution on one checkout, use the [combined workflow](combined-provider.md). Its reconciliation fails if a required provider is missing.

Retain the report hashes together with raw artifacts, configuration and source identity. Hashes document identity, not authenticated origin. The regression test uses synthetic provider reports with actual host records; it is not an independent provider execution. Consult the [provider inventory workflow](../.github/workflows/provider-inventory.yml) and [reference laboratory](reference-lab.md). A complete inventory does not imply hardware validation or requirement acceptance.
