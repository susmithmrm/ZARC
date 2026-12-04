<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Two supplier variants from one core

SUP-011 preparation for two synthetic customers on a host. The fixture uses no real customer, proprietary source, device, or vehicle data.

```sh
python tools/supplier_variant_build.py
```

Build the existing C thermal controller once as a static library. Then separately stage only the same public header, common neutral harness, MIT notice, that exact archive, and each variant's own original public C application. Separately link and run each build directory using the same actual portable core and four synthetic inputs. Variant application configuration and marker vary; the common C archive must remain byte-identical. The runner compares exact output to the declared per-variant oracle and checks that the unrelated synthetic marker does not occur in each binary or output. The archive digest, attributable staging paths, notice digest, compiler, binaries, and raw results remain in the CI report.

The public core is MIT and the original synthetic fixture sources use SPDX MIT; neither stages real application source. This test proves neither sandbox isolation nor complete data non-leakage: it checks explicitly copied inputs and two chosen literal canaries. It is not a legal review or independent supplier build. Actual protected input controls, separate organization handoff, real license and support conditions, and customer acceptance trace under SUP-017 remain open.
