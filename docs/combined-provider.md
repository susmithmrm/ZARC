<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Combined virtual provider execution

One workflow coordinates four independent upstream execution environments using a shared source revision and fixed logical fixtures. This is how ZARC compares execution without conflating different device or timing models.

## Execution and evidence

| Provider | Called workflow | Retained comparison scope |
|---|---|---|
| Zephyr native_sim | [Native replay](../.github/workflows/native-replay.yml) | Host and native logical frames, native build identity |
| QEMU | [QEMU reference](../.github/workflows/qemu-reference.yml) | Executed Twister report, log, ELF and frames |
| Renode | [Renode reference](../.github/workflows/renode-reference.yml) | UART, platform and ELF identity, logical frames |
| SIL Kit | [SIL Kit reference](../.github/workflows/silkit-reference.yml) | Independent coordinated participants, two repetitions, virtual-time grid |

The [combined workflow](../.github/workflows/combined-provider.yml) invokes all four on the caller checkout. Each produces original evidence and its own named combined comparison artifact. The reconciliation job requires successful execution, downloads only same-run artifacts, checks all four scenarios against the host/oracle and verifies the checkout identity. Missing or mismatched evidence fails the combined job.

## Reproduce

Open [GitHub Actions](https://github.com/zarc-labs/ZARC/actions/workflows/combined-provider.yml), choose the intended revision/branch and run the workflow where permitted. Relevant source, fixture, provider and workflow changes also trigger verification. Inspect the completed jobs before downloading the combined-provider-inventory artifact.

For independently collected same-revision artifacts, follow the [provider inventory](provider-inventory.md). Do not combine reports from different source revisions or substitute generated reports for actual provider output.

## Interpretation

A passing combined run supports only the common logical fixture and exact configurations used. It is not a claim about physical device fidelity, timing, calibrated geometry, FMI/Chrono coupling, authenticated supplier origin or product acceptance. Independent review remains open.
