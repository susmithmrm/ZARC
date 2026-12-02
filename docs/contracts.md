<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Interface contracts and local authority

A function interface specifies immutable identity, schema version, owner, direction, unit, range, quality, clock, freshness, ordering, error response and resource bound. Changed semantics require explicit compatibility decisions; matching names do not prove compatibility. Bind logical identities to concrete instances, keep identifiers unique within their namespace and create a new session before sequence reuse. Comparing distinct clocks requires a synchronization and uncertainty model.

## Authority and execution

A publication is not a command, and authentication alone is not permission. Requests require allocated capability, scope, validity interval, state preconditions and a local decision. Each physical output has one accountable owner; requested and observed behavior remain separate. Link loss requires a specified response.

State has a single owner or reviewed synchronization. The native OS owns threads, priorities, interrupts and scheduling. Define bounds for activation, execution demand, jitter, memory, stack, queues, blocking and overload; justify dynamic allocation or unbounded operations in timing-sensitive paths.

The [ordered observation candidate](seeded-epoch.md) implements explicit local epoch admission and rejects unadmitted/retired epochs, duplicate/decreasing sequence, decreasing logical time and wrap within a session. This is not authenticated session establishment, persistent replay protection or vehicle authorization.

## Executable thermal contract

The caller initializes and serializes access to the state. Each invocation supplies a sample on the same monotonic millisecond clock as invocation time.

| Property | Behavior |
|---|---|
| Temperature | Integer millidegrees Celsius, inclusive -40000 to 125000 |
| Sequence and time | Strictly increasing sequence within session; nondecreasing measured time |
| Age | Future and over-age samples rejected; configured maximum age is inclusive |
| Demand | 0 or 1000 permille; on threshold inclusive, off threshold inclusive; hysteresis between |
| Initialization and detected faults | Demand 1000; faults latch until explicit reinitialization |

The response is a reference policy, not a vehicle safe-state decision. A missed invocation cannot generate a new output; independent supervision is outside this function. The C structure layout is in-process only, not a wire format, persistence format or ABI guarantee. Reinitialization is a trusted caller action, not an authorization service.

See the [public interface](../include/zarc/control.h), [implementation](../src/control.c), [control tests](../tests/control_test.c) and [composition model](composition.md).
