# Native reference lab: recorded execution and offline observation

The first provider is the actual portable C thermal reference compiled for a host. It is not a new simulation engine. The fixed nominal, stale, invalid-quality and duplicate-sequence scenarios run the same domain function, with logical milliseconds and independent expected outputs. No physical plant, network transport, actuator, security service or hardware timing is modeled. No independent simulator or physical bench is admitted yet.

From a clean full checkout:

    cmake -S . -B build
    cmake --build build
    ctest --test-dir build --output-on-failure
    python tools/reference_lab.py build/zarc_record nominal build/record.json
    python tools/recording_view.py build/record.json build/record.html

On Windows use the appropriate executable path (for multi-config generators, e.g. build/Debug/zarc_record.exe). Open the generated HTML locally. It shows actual recorded C output, raw sample metadata, quality, demand and fault, with no interpolation or physical vehicle claim.

Optional MDF: use a separate Python environment with the previously selected asammdf 8.8.26 provider and its dependencies, subject to license review. No embedded dependency is added. See [ASAM MDF](https://www.asam.net/standards/detail/mdf/) and [provider API](https://asammdf.readthedocs.io/en/stable/api.html).

    python -m pip install asammdf==8.8.26
    python tools/mdf_recording.py build/record.json build/record.mf4
    python tests/test_mdf_recording.py build/zarc_record

MDF 4.10 contains exact integer raw inputs, logical time, generation, input quality, simulated demand and fault; the writer checks a same-provider round trip before exclusive output publication. This is not independent-reader conformance. The recorded binary digest and checkout commit are observations, not proof the binary was built from that commit; use a controlled clean build and retain build configuration. Input values are raw observations, not necessarily valid or physically meaningful. The format is offline only; no live telemetry, multi-node simulator, 3D vehicle twin, independent MDF reader or physical acceptance is claimed.

Next admission: select maintained Renode/QEMU/SIL Kit providers using the same logical scenario, record their exact versions and fidelity, and demonstrate independent execution and physical comparison. Do not invent a competing engine.

## Native Zephyr replay

The shared logical inputs live in examples/thermal/reference_scenario.h. The separate Zephyr Ztest application in ports/zephyr/replay uses the same portable C control function and input fixture; it sleeps via native kernel APIs but uses explicitly logical input times for comparison. The CI job builds against Zephyr 4.2.0, records the resolved revision and frozen manifest, executes native_sim/native/64 and checks all four scenarios against the independent oracle and host frames. The native output is stored as schema 2 with provider identity, not relabeled host data. It can be rendered by the same offline view and exported by the optional MDF writer. See [Zephyr native_sim documentation](https://docs.zephyrproject.org/4.2.0/boards/native/native_sim/doc/index.html). This is not a second MCU emulator, vehicle plant, measured WCET or physical acceptance. Renode, QEMU, SIL Kit and independent physical benches remain open.

## QEMU provider candidate

The same Zephyr replay Ztest is selected by upstream Twister on qemu_cortex_m3, using the upstream Zephyr v4.2.0 workspace and SDK 0.17.2 Arm toolchain. The comparison tool requires a passing executed Twister suite, successful project marker, complete actual execution log and exact host/oracle frame agreement. It records the ELF, manifest, log and report digests and keeps emulator evidence separate. The workflow is a candidate until actual CI execution passes. This does not establish physical timing, full device fidelity, independent admission, Renode, SIL Kit or HIL. No emulator engine is implemented in ZARC.
