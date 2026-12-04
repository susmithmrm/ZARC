# ARC-025 - Dependency and licensing register

Status: draft. Licence facts checked 2026-12-04 where marked.

## 1. Usage modes

- **Runtime:** linked into or shipped with a controller image. Licence obligations propagate to the product.
- **Tooling:** used on the build/verification host; not shipped. Copyleft here does not reach the image unless artefacts are embedded.
- **Doc:** used to produce this package; not shipped.
- **Interop:** a specification or protocol, not code.

## 2. Register

| ID | Dependency | Role | Licence | Obligation | Commercial constraint | Status | Owner |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DEP-001 | Zephyr RTOS | Runtime (native reference) | Apache-2.0 | NOTICE, attribution, patent grant | Permissive; trademark policy separate | Verified | Platform lead |
| DEP-002 | west + CMake | Tooling | Apache-2.0 / BSD-3 | Attribution | None material | Cited | Platform lead |
| DEP-003 | Zephyr SDK toolchain | Tooling | Apache-2.0 with bundled toolchain components under their own licences | Per-component notices; some components carry GPL exceptions for embedded use | Must be reviewed per target | Assumption (component mix varies) | Toolchain lead |
| DEP-004 | FreeRTOS-Kernel | Runtime (alternative provider only) | MIT | Attribution | None material | Verified | Platform lead |
| DEP-005 | SIL Kit | Tooling/test (SIL orchestration) | MIT | Attribution | None material | Verified | Verification lead |
| DEP-006 | Renode | Tooling/test (virtual execution provider) | MIT per repo LICENSE; GitHub metadata reports NOASSERTION | Attribution; read licence file, not badge | None material for MIT use | Verified | Verification lead |
| DEP-007 | QEMU | Tooling/test | GPL-2.0 | Copyleft for QEMU itself; not linked into image | Distribution of modified QEMU triggers source obligations | Cited | Verification lead |
| DEP-008 | CARLA | Tooling/test (scenario simulation) | MIT simulator; Unreal Engine under Epic terms | UE licence terms apply to engine and assets | Commercial use of UE requires review; not for safety evidence | Verified (repo) + Assumption (UE terms) | Verification lead |
| DEP-009 | COVESA VSS | Interop/schema | Apache-2.0 | Attribution | None material | Cited | Data lead |
| DEP-010 | SOME/IP specification | Interop | Open specification (COVESA) | Conformance to spec; no code obligation | None material | Cited | Network lead |
| DEP-011 | MQTT (OASIS) / Eclipse Paho | Interop / optional runtime | OASIS spec; Paho EPL-2.0 | EPL reciprocity for Paho modifications; separate distribution | Keep off-board only to avoid EPL in image | Cited | Network lead |
| DEP-012 | DDS (OMG) + implementation | Interop / optional runtime | Spec free; implementation licences vary (e.g. Apache-2.0, EPL) | Per implementation | Choose per deployment; record in manifest | Cited | Network lead |
| DEP-013 | FMI standard | Interop | Spec free; tools vary | None for spec | Tool costs vary | Cited | Verification lead |
| DEP-014 | ASAM MCD-2 MC / ODX / SOVD | Interop | ASAM member/licence terms | Member access and usage terms | Budget for membership/documents | Cited | Engineering lead |
| DEP-015 | AUTOSAR specifications | Interop | Membership-based access | Membership and usage terms | Budget; no redistribution of specs | Cited | Engineering lead |
| DEP-016 | QNX | Optional runtime (HPC guest) | Proprietary | Commercial agreement | Per-unit or per-project fees; safety variants cost more | Cited | Commercial lead |
| DEP-017 | Linux kernel | Runtime (HPC guest only) | GPL-2.0 | Source availability for kernel and modules | Keep out of MCU core to avoid obligations in safety scope | Cited | Host lead |
| DEP-018 | RAUC | Tooling/runtime (HPC update) | LGPL-2.1 | Relink rights if modified; notices | Static linking requires care | Cited | Update lead |
| DEP-019 | SWUpdate | Tooling/runtime (HPC update) | GPL-2.0 | Copyleft; source availability | Distribution model must be reviewed | Cited | Update lead |
| DEP-020 | Uptane | Design reference | Open specification | None for spec | None material | Cited | Security lead |
| DEP-021 | MLPerf Tiny | Benchmark methodology | MLCommons benchmark terms (open) | Attribution per suite terms | None material | Cited | AI lead |
| DEP-022 | TFLite Micro / ONNX Runtime / vendor NPU runtime | Optional runtime (AI provider) | Apache-2.0 / MIT / vendor terms | Per provider | Vendor NPU runtimes may have redistribution limits | Cited | AI lead |
| DEP-023 | Mermaid CLI (`@mermaid-js/mermaid-cli`) | Doc tooling | MIT | Attribution | None material; not shipped | Verified via npm install success | Doc owner |
| DEP-024 | Python standard library + verifier scripts | Tooling | PSF-2.0 | Notice | None material | Cited | Tooling owner |
| DEP-025 | Node.js / npm | Tooling | MIT-style | Notice | None material | Cited | Tooling owner |

## 3. Copyleft boundary rule

GPL, LGPL and EPL dependencies are permitted only where their obligations are contained:

- Tooling-only use does not reach the controller image.
- HPC guest use is separated from the MCU core.
- Any runtime copyleft component must be named in the deployment manifest and reviewed before a support claim (ZARC-PRF-003).

## 4. Obligations to carry into release

- Maintain a NOTICE/attribution file generated from the resolved dependency inventory.
- Record licence obligations in the release evidence pack (ZARC-VER-003).
- Re-run licence review on every dependency update; an update is a change with impact assessment (ZARC-VER-021).

## 5. Open items

- Zephyr SDK component-by-component licence review per target (DEP-003).
- Epic/Unreal terms for CARLA in commercial scenarios (DEP-008).
- Vendor NPU runtime redistribution terms per silicon vendor (DEP-022).
- Membership cost model for ASAM/AUTOSAR access (DEP-014/015) as input to ARC-026.
