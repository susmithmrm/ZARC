# Companion engineering increment — evidence, trace and native graph

Copyright (c) 2026 Susmith Manalil Radhakrishnan. SPDX-License-Identifier: MIT.

Status: proposed increment, not configuration admission or requirement acceptance. Source inspection at `047f395f8ae5358838ecaa7b53b02d4745082d4f`. Maintainer scope authorization recorded in issue #9. Work packages #10, #11, #12 and #14. No spending authorization or changes to normative baseline.

## Scope of changes

- SUP.8/SUP.9: historical run 46233479319 actual synthetic merge 7451942ecb1acea77321b9c547957e5da2a97547 is retained by branch evidence/native-run-46233479319. Treat as immutable evidence reference, never merge it into main or move it. CI first fetches the exact commit SHA directly and verifies it; if the host does not serve raw-SHA fetches, CI fetches the named evidence ref and verifies that it resolves to the same SHA before detached checkout. Git source inspection uses a sanitized location environment and verifies checkout root. Feasibility analysis consumes committed manifest bytes rather than mutable working-tree bytes.
- SWE.2: native graph capture now binds the declared graph to same-run manifest, resolved Kconfig, DTS, map and ELF artifact hashes; existing generated-header, Ninja and archive checks remain. DTS binding, runtime component/port/deployment graph, final binary reachability, actual runtime and deployed/observed identity remain explicitly unresolved. No additional hardware configuration source.
- SWE.1–6: 13 additional candidate source/test links in the live trace, with specific evidence gaps. Historical 22-row increment retained. Candidate trace rows remain OPEN; all 267 canonical verdicts remain NOT RUN. No candidate path is proof of executed verification. Reconcile remaining rows individually, including external responsibility.
- SWE.2/RT: current native owner still waits synchronously for SAMPLE and EFFECT replies (up to two 4 ms timeout allowances in one iteration), and sleeps 1 ms between iterations. This increment does not change application execution or claim timing closure. The existing native lifecycle probe demonstrates isolated delayed completion and quiescence. It is not retained runtime proof.

## Proposed real-time implementation slice (D10 / A04)

Review exact native owner and provider source before a separately reviewed runtime change. Retain native Zephyr timers and static queues; no generic scheduler/HAL. Distinguish sample acquisition from effect acknowledgement and observed feedback. Do not waive readiness, stale sample policy or effect ownership.

| Work item | Candidate contract and verification |
| --- | --- |
| Owner release | Monotonic native periodic release, one bounded iteration per release, no synchronous provider waits. Report late/skipped release; no catch-up burst. Verify delay, overrun and timebase boundaries. |
| Provider handoff | Separate bounded sample and effect slots, nonblocking submission/completion polling, explicit queue-full result. One owner per slot; stale/replayed epoch and token rejected. No timeout alone releases an outstanding effect. |
| Worker | Worker owns native device, validates epoch/token/deadline before effect. Acknowledgement distinguishes applied/refused/expired; subsequent independent sample is the only feedback. Report provider failure without fabricating completion. |
| Quiescence | Stop new work, drain or explicitly resolve outstanding ownership with bounded deadline; timeout leaves unavailable state and retained ownership. No unsafe automatic retry. |
| Test plan | Delayed provider across three periods; full queue; expired/duplicate token; late reply; independent observed feedback; host outage; quiesce with pending work; required dependency fault; retained ownership after timeout. |
| Timing and resource evidence | Record actual contexts, priority, IRQ/callback interference, queue/storage sizing, release jitter, execution and instrumentation overhead. Candidate 10 ms period/8 ms deadline are unapproved; observed max is not WCET. |

Before implementation, disposition D01 observation failure and D13 capacity allocations with A06, review application source/API record and preserve historical source identities. A02–A05 remain BLOCKED; A01/A06/A07 OPEN. No physical measurement, independent review or formal Automotive SPICE rating.

## Historical evidence ref availability and recovery

The accountable repository maintainer owns the retained evidence ref. CI does not publish reconciliation output unless the fetched object resolves to the exact pinned commit. A missing ref, SHA mismatch, or unavailable object is a failed evidence run: stop publication and keep the prior report unchanged. Recovery may restore `refs/heads/evidence/native-run-46233479319` only at `7451942ecb1acea77321b9c547957e5da2a97547`, followed by GitHub read-back of the ref and a rerun of the exact workflow. If the object cannot be recovered, record the evidence as unavailable and raise a reviewed change; never substitute a nearby commit or rewrite historical evidence. Repository-level branch protection against deletion or retargeting has not been verified and remains an open SUP.8/SUP.9 action.

## Verification

Run the existing native evidence, build graph, feasibility and desktop regression suites; require exact-head CI. This record describes proposed actions and inspected source, not a test result. Physical evidence and external acceptance remain open.
