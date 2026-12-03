<!-- SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors -->
<!-- SPDX-License-Identifier: MIT -->
# Two-process observation placement of a common controller

SYS-012 candidate: the same compiled thermal controller object and versioned input fixture are linked into three actual Linux executables. Each runs the existing nominal, stale, invalid-quality, and duplicate-sequence scenarios. All four executions below must match the independent logical oracle and each other.

| Placement | Boundary checked |
|---|---|
| Standalone | The local controller and sample fixture run without any observer. |
| Colocated | A read-only observation is formatted in the same process, without changing controller state. |
| Split, observer present | A separate local process receives all 20 bounded observation rows. Only the local process samples or executes the controller. |
| Split, observer absent | A closed pipe causes all 20 optional offers to be dropped. The local process completes without faults introduced by the observer link and outputs the same logical frames. |

The split executable refuses activation without a write-only pipe. Pipe publication is nonblocking and has no path back into the sensor/controller state. The missing-peer case models a failed local observer link; it does not demonstrate network loss on a product or dynamic relocation. The unchanged generic object, per-placement binary hashes, exact commands, raw outputs and comparison are retained by the [workflow](../.github/workflows/composition-placement-evidence.yml):

    mkdir -p build
    python tools/composition_placement_evidence.py --output build/placement-evidence

This is three software placements on one host, not three admitted target configurations or a real distributed ECU deployment. Allocated resources, measured timing, physical link loss/recovery, cross-host integration, and independent acceptance remain open. No hardware run or actuator connection occurs.
