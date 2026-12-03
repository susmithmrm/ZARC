<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Bounded codec verification selection and reporting

A02 evidence preparation for the [internal ASPICE codec sample](aspice-observation-codec-preparation.md), with the same scope as the local five-byte synthetic host codec. This is not a release-wide verification plan or approval. Run from a clean Git checkout with Python, Git and a C17 compiler:

```sh
python tools/codec_verification_selection.py <full-ancestor-sha> ./codec-selection-evidence
```

The base must be an ancestor of the actual checked-out commit. The entry point computes the complete changed-path list and writes the machine-readable plan before executing anything. The baseline always runs the real observation codec test. A recorded change to the shared control C unit, header, controller test or common CMake configuration extends selection to the real host controller regression. A separately retained omission rationale explains why that regression was not selected otherwise and why Zephyr replay, independent conventional packed peer and physical verification are excluded from this particular sample. This ruleset does not replace repository-wide CI or decide all impacts of unclassified changed paths.

Both selected cases compile the actual portable source and execute its existing host tests. Passing execution is the only success state; build failure, failed execution, missing executable or runner error cannot be treated as pass or silently omitted. Results bind the exact JSON plan by SHA-256, record tested checkout and compiler command, binary identity where available, return codes and bounded diagnostic output; failure exits nonzero after saving the results. CI retains evidence on success or failure. CMake configuration changes select the shared regression, but the direct compiler command does not itself verify the CMake build; repository CI handles that independently.

Before A02 can close, owners must review selection against the approved scope and change impacts, settle domain or independent peer exclusions, review and communicate the verification summary, and retain the evidence under approved controls. ADOPT-032 assessment, any process rating, and release decisions remain open.
