<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Historical candidate public target matrix

ADOPT-043 / PL-010 partial candidate: generate a build-only public matrix tied to one exact historical checkout.

```sh
python3 tools/public_target_maturity.py examples/thermal/historical-build-maturity.json \
  --evidence-revision 22ef26fa580cc8f815aa0c1dae36c76685cd82a7
```

The [two-vendor build run](https://github.com/zarc-labs/ZARC/actions/runs/47081227997) published NXP FRDM-K64F and ST Nucleo F446RE artifacts. The snapshot was derived by matching their archived board, ZARC commit, Zephyr commit and artifact hashes against the two-board reconciliation archive. Each archive SHA-256 was checked against its GitHub Actions digest; compiler version and compiler record hash come from each board archive. These are historical CI identifiers, not a physical board revision or a release record.

The generator cannot assign simulated, physical or qualified results from build-only inputs, cannot publish this evidence under another source checkout, and rejects reused target ELF identities. It emits unmeasured transport, unknown hardware revision and unsupported production separately. The input snapshot is not an authoritative approved support catalog; extending the generator to real released configurations requires the approved PL-010 register and reviewed capability/evidence mapping. No changes to the site, provider support policy, or release baseline.
