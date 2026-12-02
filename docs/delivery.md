# Engineering delivery sequence

| Gate | Deliverable | Exit evidence |
|---|---|---|
| G0 | System scope and first executable function | Reviewed requirements, interface and reproducible host tests. |
| G1 | Composition and native execution | Versioned package model, resource validation, native simulator and two physical MCU configurations. |
| G2 | Distributed functions | Defined data and authority contracts, bounded communication, loss behavior, independent integration exercise. |
| G3 | Heterogeneous deployment | Central compute, zone and real-time island integration with demonstrated isolation and resource behavior. |
| G4 | Lifecycle services | Diagnostic access, artifact identity, compatibility, recovery and change-impact evidence. |
| G5 | Comparative research | Matched baselines, raw results, independent review and published limitations. |
| G6 | Configuration admission | Program-specific safety and security obligations, physical evidence, accountable acceptance and maintenance ownership. |

Gates are cumulative obligations, not calendar promises. A gate cannot be closed by documentation volume or test count alone.

## Workstreams

Composition and package contracts; native platform integration; communication and semantic interoperability; local control and supervision; diagnostics and service; release and recovery; evidence and change impact; virtual and physical validation; security and privacy; governance and supplier participation.

Each workstream must publish concrete interfaces and tests before claiming completion. Prefer existing standard facilities when they satisfy the requirements. Introduce a new mechanism only when a documented gap and comparative evidence justify its maintenance cost.

## Immediate experiment

The thermal function is intentionally small. First execute the host and Zephyr builds, review its contracts and tests, then measure the same function on nominated physical platforms using a benign laboratory load. Physical I/O, watchdog behavior and safe-state design require their own requirements and review before connection. Do not connect this experiment to vehicle actuators.
