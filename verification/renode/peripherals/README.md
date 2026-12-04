# Parallel virtual peripheral experiments

Candidate feasibility only; acceptance NOT RUN. All images target Zephyr v4.2.0
nucleo_h743zi and run on the Renode v1.17.1 STM32H743 model with explicit board
pin mapping. The images are separate native test applications, not a single
integrated ZARC product. Each ELF is eligible for later identical-image comparison
only after physical board admission. No real network, external actuator or target
hardware is connected.

| Job | Actual oracle | Limits |
| --- | --- | --- |
| gpio | independently observed LED changes, ordered UART records, second node remains unchanged until its own input | no timing or electrical claim |
| pwm | native driver calibration and observed red LED high/low | no calibrated duty cycle or frequency claim |
| watchdog | application prints feed sequence, stops feeding, boots again | no physical reset time |
| can | three received native classic-CAN loopback counters | not CAN FD framing, arbitration or physical bus |
| adc | pinned upstream ADC API suite reports successful completion | no injected voltage oracle, ADC calibration or accuracy claim |
| ethernet | two isolated virtual machines exchange and compare echo payload | provisional PHY, no external traffic, TSN or physical link validation |

GPIO telemetry is an illustrative sequence, not a stable twin schema. Actual
timestamped VSS signal mapping, deterministic time/seed replay, independent evidence
packaging, CAN FD multi-node exchange, ADC controlled stimulus, flash/RAM footprint,
PWM duty-cycle oracle, fault/recovery scenarios beyond watchdog, and physical
correlation remain separate increments. No requirement acceptance is inferred.

Research references:
- [Zephyr H743ZI v4.2.0 board DTS](https://github.com/zephyrproject-rtos/zephyr/blob/v4.2.0/boards/st/nucleo_h743zi/nucleo_h743zi.dts)
- [Renode STM32H743 model](https://github.com/renode/renode/blob/v1.17.1/platforms/cpus/stm32h743.repl)
- [Renode STM32H7 common model](https://github.com/renode/renode/blob/v1.17.1/platforms/cpus/stm32h7.repl)
- [Related H753ZI upstream model tests](https://github.com/renode/renode/blob/v1.17.1/tests/platforms/nucleo_h753zi.robot)
- [Renode testing API](https://renode.readthedocs.io/en/latest/basic/renode-testing-api.html)

Related H753 results are design references, not H743 results. Upstream Zephyr
sample applications and ADC suite are built from the pinned workspace, not copied
into ZARC. License admission remains pending. Model register defaults for Ethernet
are provisional and must be compared to the exact board revision. Matrix fail-fast
is disabled; a failed test remains a failure and artifacts are retained when possible.
