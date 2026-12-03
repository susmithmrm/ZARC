<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Portable C static analysis candidate

VER-010: run actual GCC `-fanalyzer` compilation and Clang static analyzer over the portable thermal core and its C contract tests. Record exact checkout, compiler version, source digests, commands and complete diagnostics even on failure. Any emitted diagnostic or nonzero exit fails the scoped analyzer job. Run strict existing CMake/CTest regression afterward. This is not a complete coding-standard assessment: applicability, MISRA or other licensed rules, target-specific diagnostics, deviations and independent review remain OPEN. The analyzer tools are upstream compiler facilities, not a new analysis engine.

The default host suite also includes the already merged service lifecycle, zonal graph, diagnostic observation, seeded-native parser and thirty-lane inventory regression tests. Those are local fixture checks, not substitutes for actual native/physical provider jobs.
