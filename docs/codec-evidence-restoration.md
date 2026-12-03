<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Restore the selected codec CI evidence

This is an automated preservation/restore drill for A03 in the [internal ASPICE preparation sample](aspice-observation-codec-preparation.md), not an independent restoration or assessment.

| Required input name | Public original CI run | Artifact ID | Exact original tested checkout |
| --- | --- | --- | --- |
| `tools-gcc.zip` | [GCC/Clang tool inventory](https://github.com/zarc-labs/ZARC/actions/runs/47129149028) | 15733764228 | `55444617e13cbed1b85b897ecc7b3b7fab06884c` |
| `tools-clang.zip` | [GCC/Clang tool inventory](https://github.com/zarc-labs/ZARC/actions/runs/47129149028) | 15734778485 | `55444617e13cbed1b85b897ecc7b3b7fab06884c` |
| `trace.zip` | [Codec contract consistency](https://github.com/zarc-labs/ZARC/actions/runs/47152942864) | 15750034954 | `a0798ec0d029ac917812c4f93303f80c60cadff9` |

The CI workflow fetches the original ZIP bytes using a repository-local read-only Actions token. The restore tool takes existing originals and writes to a new directory:

```sh
python tools/codec_evidence_restore.py ./original-archives ./restored-codec
```

The [tool](../tools/codec_evidence_restore.py) pins original ZIP digests and allows only the expected bounded files. It reconciles the captured compiler and CMake configuration, parsed CTest result and recorded test binary hash, plus both directions of the exercised trace on its own distinct revision. It copies exact originals and restores their file contents, then rereads and hashes both. The resulting `restoration.json` distinguishes the original artifact, run, checkout and member digests. The inputs are data only; no tool or binary from an archive is executed. The test binary itself was not present in the originals and is not restored.

The workflow republishes this gathered evidence as a repository Actions artifact subject to the repository's retention/access policy. This is not durable records management on its own. If the original ZIPs expire, an authorized custodian must locate the previously retained originals with the same digests or record missing evidence; do not silently substitute a new run. Repository owners still need to approve access, retention and archival controls, arrange a separate person's evidence recovery and exact-scope rerun, and review the result. A03 and ADOPT-032 remain open. No qualification, capability rating or safety acceptance is asserted.
