<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Public-source GCC host demonstration

For SUP-016 preparation, use the public Git checkout on the supported Ubuntu/Debian GCC/glibc host fixture. Install Git, GCC, binutils and libc development headers using distribution tooling; the build does not fetch packages or optional providers.

```sh
sh tools/public_host_build.sh "$(git rev-parse HEAD)" ./public-host-evidence
```

The script takes a full commit and a new evidence directory. It extracts only selected portable C source, headers, the existing thermal demo and codec test, and license records from the selected commit. It compiles and executes the demo and codec test twice in separate fresh directories. It checks matching binary and output hashes and refuses an unexpected dynamic library declaration. Evidence includes exact Git blob identities, inputs and output hashes, declared direct dynamic dependencies and interpreter, GCC-reported include dependencies, tool versions, selected installed package versions, hashes of their distro copyright files, and first-party notices. The optional provider, SDK and browser paths are expressly excluded; see [third-party notices](../THIRD_PARTY_NOTICES.md).

The Ubuntu CI run requires the selected distro package and copyright inventory. Other GCC/glibc hosts can run the replay but report unresolved package identity when they do not have that distro inventory.

The artifact is a scoped inventory, not a complete transitive SBOM or a license opinion. The compiler, C library, linker, and OS are external inputs. Matching binaries in one recorded environment do not promise byte identity on another; runner image and packages may change. The workflow run is project-operated, not an independent public-source build/review, not sufficient for SUP-016 acceptance, and makes no blanket royalty, third-party licensing, or distribution claim.
