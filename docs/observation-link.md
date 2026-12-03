<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Local observation contracts

The observation-link reference models independent local sessions and coherent groups without assuming a physical bus or authenticated remote endpoint.

| Contract | Reference behavior |
|---|---|
| Session isolation | Each link has independent state; connecting admits a new epoch, and disconnecting invalidates the current observation. |
| Coherent groups | A receive represents one generation. An incomplete group invalidates the previous complete observation instead of mixing generations. |
| Receipt age | One monotonic caller clock governs both snapshots and structurally valid receive attempts, including duplicates and disconnected states. Epoch changes do not reset this receipt clock. A rollback is refused; values become stale beyond the declared bound. |
| Logical schedule | The cyclic schedule reports missed periods and emits no catch-up burst. Exhaustion refuses the tick without changing its prior state. |
| Packed fixture | A fixed five-byte temperature/quality representation uses signed little-endian temperature and a one-byte quality value. |

## Run the regression

From the repository root:

```sh
python tests/test_observation_link.py
```

The test exercises link isolation, disconnection, epoch replacement, incomplete groups, receipt-age boundaries, missed periods and fixed encoding vectors. See [ordered observation epochs](seeded-epoch.md) and [quality and verification](quality.md).

## Scope and evidence

Candidate paths: CON-002, CON-012, CON-028, CON-030 and CON-031. The implementation is in [observation_link.py](../tools/observation_link.py). These are synthetic local observation contracts, not vehicle requests. Actual bus provider execution, physical timing, profile review, local authority and independent acceptance remain open. No CAN, UART or DBC profile is claimed.
