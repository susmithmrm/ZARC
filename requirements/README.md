# System requirements

The [frozen Z12 register](https://github.com/zarc-labs/ZARC/blob/c0bd2c392af986df052a8f0bfbf2a965702c7801/docs/architecture/12-Requirements-Verification.csv) is the requirements authority for this work. Its identity is tag `requirements-v1.1.0` at commit `c0bd2c392af986df052a8f0bfbf2a965702c7801`. The ID reconciliation below was reviewed against the immutable `requirements-v1.0.0` predecessor. Version 1.1.0 changes only VER-017 acceptance and preserves all requirement IDs.

[`system.json`](system.json) preserves branch-local proposals. Its applicability and verification fields describe draft scope and methods. Candidate paths identify material for review. Review a proposal against Z12 before allocation, and route any normative change through SUP.10. Run `python tools/check_requirements.py` from a Git checkout with the frozen tag available to check draft structure and ID collisions.

## Resolution of draft ID conflicts

The original branch labels below appeared in draft history. They now resolve to the original frozen obligations in Z12. The corresponding draft proposals have separate identifiers. The Z12 links identify related scope for allocation review. Acceptance remains open.

| Former branch label | Draft proposal | Related frozen Z12 scope |
|---|---|---|
| `ZARC-SYS-001` | `DRAFT-SYS-001` Multi-placement composition | `ZARC-SYS-012` selected relocatable components and `ZARC-ADOPT-022` distributed and zonal or hybrid coexistence. Coverage of every listed placement remains open. |
| `ZARC-SYS-002` | `DRAFT-SYS-002` Native scheduling and interrupts | `ZARC-RT-001` native Zephyr execution and portable domain logic. |
| `ZARC-SYS-003` | `DRAFT-SYS-003` Physical resource ownership | `ZARC-SYS-002` designated owner or approved arbitration and `ZARC-SYS-007` lifecycle authority. Current tests cover logical ownership. |
| `ZARC-SYS-004` | `DRAFT-SYS-004` Preserve semantics across placements | `ZARC-SYS-012` admitted relocations and `ZARC-PL-006` benign portability across physical MCU vendors. |
| `ZARC-SYS-005` | `DRAFT-SYS-005` Unsupported configurations | `ZARC-PL-007` unsupported target capabilities and `ZARC-ASR-008` release support scope. |
| `ZARC-SYS-006` | `DRAFT-SYS-006` Function dependency resolution | `ZARC-SVC-002` missing dependencies and cycles, and `ZARC-PL-003` build-time dependency rejection. |
| `ZARC-SYS-007` | `DRAFT-SYS-007` Reject declared overcommit | `ZARC-ADOPT-053` workload-derived profile budgets and `ZARC-RT-026` enforceable allocations for selected consolidated applications. The compiler tests cover declared totals. |
| `ZARC-NET-001` | `DRAFT-NET-001` Preserve signal semantics | `ZARC-SVC-021` selected transformations and `ZARC-ADOPT-021` selected legacy interoperability. |
| `ZARC-NET-002` | `DRAFT-NET-002` Delivery and ordering | `ZARC-CON-018` selected transport provider guarantees. |
| `ZARC-NET-003` | `DRAFT-NET-003` Behavior on communication loss | `ZARC-SYS-001` independent allocated control and `ZARC-CON-012` selected transport link-loss handling. |
| `ZARC-NET-004` | `DRAFT-NET-004` Binding trust boundary | `ZARC-CON-001` selected external operation authority. The trust boundary for each selected binding remains an architecture review item. |
| `ZARC-NET-005` | `DRAFT-NET-005` Clock synchronization uncertainty | `ZARC-CON-014` selected transport clock and freshness contract. |
