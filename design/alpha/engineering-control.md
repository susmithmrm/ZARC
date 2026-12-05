# Candidate detailed design — engineering control plane (PR #327)

Scope CMP-007/008/020/022/023/012/013/017; host-only precursor.
Use existing H0 canonical digest and recorded native artifact parser rather than
a new format for the frozen H0 exchange package.

Composition accepts a strict versioned object, selected services and exact
capability booleans, versioned identities, dependency IDs, exclusive resources
and declared RAM/flash/CPU allocations. Bound service count and integer values.
Reject unknown fields, missing mandatory features, unavailable or unknown
capabilities, dependency cycles and over-budget sums. Resolve deterministic
start order and immutable input digest. Test exact and one-over budgets
independently. No claim of measured resource use or board admission.

The plan takes a declared dependency graph, changed nodes and mandatory
verification nodes. Propagate affectedness transitively, then include all
prerequisites. Unscheduled work is a reuse candidate only; require evidence
applicability review before reuse. Existing H0 impact analysis and acceptance
rules remain authoritative for the H0 workspace. Recorded Renode adapter
declares fidelity limitations, invokes existing read-only parser and compares
logical replay. Live fixture control and time authority remain separate.

Advisory proposal gate requires bounded provenance, registry match, confidence,
validity interval, domain and explicit policy authorization. Only review,
documentation or test recommendations are permitted. Returns review candidate
or rejection; no action executor or acceptance authority. Model authenticity,
evaluation and deployment decisions are external prerequisites.

Deployment is a pure state transition model: READY -> STAGED -> HEALTH_PENDING
-> accepted new image, confirmed prior image, or RECOVERY_BLOCKED.
Identity, monotonic accepted counter, external signature/compatibility and
maintenance admission are prerequisites. No flash, bootloader, persistent
storage, cryptographic verification or actual recovery side effect is claimed.

Evidence digest binds configuration, source commit, environment, source result
and exact artifact bytes. An externally trusted record digest is necessary for
integrity verification; source verdict never changes on integrity success.
No signer authority, production signature or independent recipient decision is
implemented here. Negative tests cover invalid manifest, stale/forbidden
proposals, wrong activation identity, failed health and evidence mutation.
