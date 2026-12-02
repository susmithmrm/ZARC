# Interface and composition contracts

## Semantic identity

A published interface must declare an immutable identifier, schema version, owner, direction, unit, range, quality model, time domain, maximum age, ordering rule, error behavior and resource bound. A schema change requires an explicit compatibility decision; matching field names alone do not establish compatibility.

A deployment binds logical identities to concrete instances. Numeric identifiers must be unique within their declared namespace. A producer restart establishes a new session before sequence numbers can be reused. Clocks from distinct domains cannot be compared without a documented synchronization and uncertainty model.

## Authority

A data publication is not a command. An authenticated identity is not automatically authorized. A request requires a declared capability, scope, validity interval, state preconditions and local acceptance decision. A physical output has a single accountable owner. Feedback reports observed behavior separately from requested behavior. Loss of communication must trigger the response defined by the function's hazard and availability analysis.

## Execution

Function state has an explicit owner. Concurrent access requires a reviewed synchronization model. Periodic activation, priority, interrupt handling and scheduling belong to the native execution environment. Define maximum execution demand, activation jitter, memory, stack, queue depth, blocking and overload response per configuration. Dynamic allocation and unbounded queues in timing-sensitive paths require explicit justification.

## Thermal experiment contract

The caller initializes a state object before use and serializes all access. Every step consumes a new temperature sample. The sample and invocation time share a monotonic millisecond clock. Temperature is in milli-degrees Celsius and accepted in [-40000, 125000]. Sequence numbers must increase strictly within the session; measured time must not decrease. Samples dated in the future or older than the configured maximum age are rejected. The maximum age itself is inclusive.

Demand is 0 or 1000 permille. At or above the on threshold it becomes 1000; at or below the off threshold it becomes 0; between thresholds it retains its previous value. Initial demand is 1000. Any detected fault latches demand at 1000 until explicit reinitialization by the caller. This is a chosen simulation response, not a vehicle safe state. No output is produced when the caller fails to invoke the function; a real deployment needs independent supervision.

The C structure layout is an in-process interface only. It is not a wire format, persistent format, ABI guarantee or proof of isolation. Do not expose the state object to untrusted writers. Reinitialization is a trusted caller action, not an authorization service.
