# Zephyr experiment

Use a Zephyr 4.2.0 workspace with its documented host tools and native simulator prerequisites. From that workspace, with ZARC available at an absolute path:

```sh
west build -b native_sim/native/64 /path/to/ZARC/ports/zephyr
west build -t run
```

The application uses Zephyr uptime and thread sleep. It does not establish a periodic deadline, measure worst-case execution time, use a physical driver or implement a hardware safety mechanism. The native simulator run may require termination after the application thread finishes. Record the resolved Zephyr commit, toolchain and board configuration for each experiment. No physical target is admitted.
