# Candidate signed evidence and update admission

WP-09/14/15: verify detached Ed25519 signatures through the existing local
OpenSSL provider (no new cryptographic algorithm). The caller must supply the
exact externally trusted public-key SHA-256; a signature over a self-provided
untrusted key is not enough. The same alpha evidence verifier checks artifact
bytes and preserves the source verdict separately from integrity and
acceptance. Development keys in the tests are ephemeral, generated in a
temporary directory, and never committed/uploaded. No trusted production
organization or key-rotation/revocation policy is asserted.

Signed update metadata binds exact target, configuration, artifact digest and
counter. Actual signature verification is now exercised before candidate
staging. Compatibility and maintenance authority remain explicit external
preconditions. State transitions remain simulated; no flash, physical control,
bootloader integration, power-loss persistence, certificate issuance,
production identity or independent acceptance. Negative tests reject wrong
trust anchor, tampering, scope mismatch, stale counter, and failed health.
