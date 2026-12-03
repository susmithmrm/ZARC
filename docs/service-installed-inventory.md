<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Exact installed host service inventory candidate

ASR-019 preparation. Build an archived and a current benign C recorder from
exact source revisions, then copy them only into a disposable local fixture.
Fingerprint the actual fixture controller marker, installed executable, and
installed scenario configuration independently of the intended fixture plan.
Resolve a component source version only through the observed image hash.
The before and after runs execute the installed binary and read the installed
configuration, then validate actual output against the existing logical oracle.
An old installed image remains old when desired intent changes; missing
configuration is null rather than a desired fingerprint.

```sh
python tests/test_service_installed_inventory.py
python tools/service_installed_inventory.py
```

This experiment writes only an isolated temporary directory and creates a
temporary detached worktree for the pinned trusted historical revision. It
does not contact an external service or deploy firmware. The marker is not a
physical serial or authenticated identity, the configuration is a benign replay
selector, a model is not selected, and the fixture plan is not deployment
authorization. Real controller/manufacturing records, approved service process,
selected model inventory, persistence and independent release review remain
open. This records observed files, not recovery timing, safe activation or
physical service qualification.
