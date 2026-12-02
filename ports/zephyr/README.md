# Native Zephyr execution

ZARC uses native Zephyr scheduling and timing facilities; the portable thermal function has no kernel dependency. Use a Zephyr 4.2.0 workspace and its supported host tools.

```sh
west build -b native_sim/native/64 /path/to/ZARC/ports/zephyr
west build -t run
```

The basic application uses uptime and thread sleep. It may require termination after the application thread finishes. The separate replay application in replay/ exercises the common logical fixture under Ztest. See the [native workflow](../../.github/workflows/native-replay.yml) and [reference laboratory](../../docs/reference-lab.md) for exact comparison and retained artifacts.

QEMU and Renode run provider-specific Zephyr builds. The [physical target matrix](../../docs/physical-build-candidates.md) establishes build candidates only. Record the resolved west manifest, board, toolchain, configuration and executable identity. Neither virtual execution nor compilation establishes WCET, physical I/O, hardware safety or production admission.
