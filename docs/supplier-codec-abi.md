<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# C++ supplier observation codec ABI fixture

PL-011 preparation for a selected host boundary. The fixture compiles ZARC's original C17 codec as a static C archive and separately compiles a C++17 caller using the public header. The caller links through C symbols, passes a typed value by value, and exercises return status and caller-owned output buffers. C and C++ agree on observed size, offset, alignment and width only for the selected compiler/ABI combinations recorded by the workflow. No new runtime is required by the C library; the optional C++ test consumer uses the C++ toolchain.

```sh
sh tools/supplier_codec_abi.sh "$(uname -m)" ./supplier-codec-abi-evidence
```

The pair verifies the in-process ABI separately from the wire contract. The five-byte wire value is four signed little-endian millidegree octets plus the quality octet, never the struct's object representation. For successful test cases, explicit positive and negative octets check both directions, neighboring caller bytes stay untouched, and changing the input buffer after return does not change the decoded value. Wrong length, invalid wire quality and out-of-range encode values are refused without modifying caller output. Lifetime, concurrent access or overlapping buffers beyond the public preconditions are not asserted.

The workflow runs the same vectors on Linux x86-64 and ARM64, using public [GitHub runner labels](https://docs.github.com/en/actions/reference/runners/github-hosted-runners). Evidence retains actual architecture, compiler targets and versions, source commit, binary and input digests, and observed layout/result. The fixture does not establish a versioned compatible shared-library ABI, general supplier admission, big-endian, MCU, non-Linux, Rust, independently integrated software or production support. The broader interface inventory, approved ABI policy, independent review and acceptance remain open.
