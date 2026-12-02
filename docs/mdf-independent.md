<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# MDF exchange and distinct-reader comparison

Candidate ZARC-CON-033 compares locally generated MDF recordings through two separate implementations: asammdf 8.8.26 writes the reference file; mdfreader 4.5 reads it in a separate environment. Compare all eight integer channels, widths, signedness, units and common relative logical time.

The [reference laboratory](reference-lab.md) describes the writer. The [independent-reader workflow](../.github/workflows/mdf-independent.yml) produces real C records for four scenarios and rejects incorrect source/measurement pairing. Retain raw files, resolved environments and comparison reports. Use only locally generated reference files, not unknown input.

See [ASAM MDF](https://www.asam.net/standards/detail/mdf/) and [mdfreader](https://pypi.org/project/mdfreader/4.5/). Review the reader's license and dependencies before redistribution. No embedded dependency or vendored provider is introduced. Passing this fixture is scoped distinct-reader evidence, not formal MDF conformance or independent human acceptance. Metadata-comment semantic review and broader MDF layouts remain open.
