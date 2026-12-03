<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Independent version axes on a host fixture

ASR-017 preparation. Compile and hash the actual benign thermal host recorder.
Sign declarations for the same selected file using an ephemeral OpenSSL fixture
key, verify the signatures, then evaluate the release tuple, version of the
tested interface, declared target and security epoch as separate fields. A
higher release number cannot satisfy a lower epoch. An older release at the
current epoch still requires a separate recovery approval. The compatible
fixture alone is replayed through the real recorder and logical oracle.

```sh
python tests/test_host_version_axis_policy.py
python tools/host_version_axis_policy.py
```

The report retains the checked declarations, public key, signatures, actual
image identity and observed replay. The numbers and target label are laboratory
policy, not actual product releases, hardware IDs or a security counter.
The ephemeral key is not a trusted production signer. There is no update,
installation, bypass, verified boot, approved rollback procedure or product
decision. The policy owner must identify the admitted artifact classes, exact
interface/version rules, applicable epoch floor, trustworthy signers and
authorized recovery path. Physical verification and independent review remain
open.
