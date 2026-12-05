# Candidate cross-provider time authority

WP-08/10. In a separate Linux network namespace with only loopback, a
coordinated SIL Kit 5.0.8 participant owns the ten 50 ms grants. Each grant
calls the pinned Renode external-control client API to check the emulator
clock, advance only that interval, and verify exact post-step clock. The
independent peer must never see a subsequent grant until the prior Renode
advance completes. The exact H743ZI stock-target smoke ELF must boot,
round-trip its codec, reject truncated data and finish three scheduled wakeups
during the resulting 500 ms virtual interval. Native UART and both clock
streams are retained. The API server is never exposed outside this namespace.

This is a time-only co-simulation feasibility increment: it does not exchange
SIL Kit CAN frames at the synchronization barrier, synchronize physical
clocks, implement FMI, or prove repeatability of all peripherals or physical
timing. It does not supersede the separate SocketCAN message bridge.
Dependency source Renode v1.17.1 commit e91f8232b77f0b73d8f0804da6d2b231be4af046 is fetched, not vendored.
See [upstream client](https://github.com/renode/renode/tree/v1.17.1/tools/external_control_client)
and [SIL Kit time API](https://github.com/vectorgrp/sil-kit/blob/v5.0.8/SilKit/include/silkit/services/orchestration/ITimeSyncService.hpp).
No acceptance or actual result is asserted until execution.

Initial CI 47456464669 failed compiling the pinned upstream C client in Release
with GCC maybe-uninitialized diagnostics promoted to errors by upstream flags.
Use Debug for this isolated feasibility build and preserve all upstream -Werror
flags. This is not a disposition of possible upstream defects or optimized
production admission; execution and dependency review remain required.
