<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Build-only composition provenance

PL-001 and PL-008 preparation. Use the existing two-board Zephyr evidence
workflow as the sole builder. The [provenance collector](../tools/build_provenance_manifest.py)
then reads the two retained board bundles against the exact, clean application
checkout and creates one content-addressed manifest for each board.

```sh
python tools/build_provenance_manifest.py --commit "$(git rev-parse HEAD)" ./board-inputs
python tests/test_build_provenance_manifest.py
```

The input directory must contain the same run's two `build-only-*` directories.
The collector requires complete bundle checksum coverage, explicit build-only
disposition, matched checkout and upstream identities, and Git blob identities
for the four files the build attests. It binds the broader application source
trees as checkout context, not as a claim that every file was compiled. It also
checks existing build-fact and memory report identities against the exact
retained build artifacts; binds resolved Kconfig, devicetree, cache, linker map,
toolchain report, declared SDK archive, dependency inventory and ELF output;
and refuses mixed common inputs or identical board images. A manifest hash is
SHA-256 of that manifest serialized with sorted JSON keys and no whitespace.

These are content identities from a trusted local or same-run artifact channel,
not authenticated signatures and not a complete release or deployment
manifest. No board is flashed. A compiler version report is not a compiler
binary identity. Exact toolchain reinstallation/rebuild, full ISA/core/board
revision and ownership capability review, released flash image and installed
identity, and independent acceptance remain open. See
[physical target preparation](physical-build-candidates.md).
