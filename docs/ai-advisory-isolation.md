<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Host controller and advisory sidecar

ADOPT-054 partial candidate. Compile the exact checkout's actual `zarc_record` C target; then run `python3 tools/ai_advisory_isolation.py build/zarc_record`. This compares repeated actual C controller recordings and their existing oracle against baseline in nominal and invalid-quality scenarios. The synthetic advisory consumer exercises usable, malformed, expired, low-confidence, disabled, unavailable, provider-failure, timeout and overload outcomes. An actual host thread remains blocked while the C subprocess completes; a one-slot sidecar rejects overload, times out and discards the eventual result. Only accepted advice has an advisory value and it never enters the C invocation. Run `python3 tests/test_ai_advisory_isolation.py build/zarc_record` for CLI tests.

The fixture shows bounded host admission and separation of the selected reference outputs, not approved embedded timing or resource allocations. This is not a real inference engine, provider/network integration, compile-time disabled build, physical control path, safety evidence or acceptance.
