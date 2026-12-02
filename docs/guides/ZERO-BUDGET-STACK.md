# ZARC zero-budget development stack

This stack runs ZARC's desktop simulation and interactive architecture view on an existing computer, using free and open-source development tools. It has no mandatory cloud account, paid simulator, paid asset, or new runtime package. Internet access is needed to obtain the repository and, for the native Zephyr workflow, upstream Zephyr sources. Hardware, hosting quotas, and optional services are outside the zero-cost software claim.

## Stack choices

| Layer | Selected tool | Role and boundary |
|---|---|---|
| Domain and controller | Portable C17, CMake, Ninja, GCC/Clang or MSVC | Builds the existing desktop controller fixture. |
| RTOS development | Zephyr v4.2.0 `native_sim` with west and Twister | Runs the native Zephyr candidate in an emulated host process; it is not a physical board or a timing/qualification result. Setup is documented in [the Zephyr guide](../../platform/zephyr/README.md). |
| Host observation | Python 3 standard library | A local bridge reads the desktop controller and exposes bounded read-only snapshots over loopback. |
| Interactive view | Existing HTML, CSS, JavaScript, WebGL model and SVG fallback | Runs locally in a browser with no remote assets. The view and its labels remain illustrative and simulation-only. |
| Source and continuous integration | Git and GitHub Actions | Source is reproducible from the repository. Hosted CI has service quotas and is optional for local use. |

The normal local flow uses the desktop controller fixture because it starts without a Zephyr workspace. The native Zephyr simulator is the next, separate verification layer; the desktop fixture does not replace it.

## One-command local run

Install Python 3, Node.js, CMake, Ninja and a C17 compiler using your operating system's package manager or existing developer tools. CMake uses Node.js for the repository's renderer checks even when this command only builds the controller. Then, from the repository root, run:

```sh
python tools/lab/run_virtual_lab.py
```

The runner configures the existing desktop CMake preset, builds `zarc_controller_lab_pc`, starts that simulated controller, starts the read-only local telemetry bridge and serves the static site on loopback. It opens the interactive vehicle architecture page. Press `Ctrl+C` in the terminal to stop all three processes. If the controller was already built, add `--skip-build`. Use `--no-browser` to print the page URL without opening it. Ports can be changed with `--http-port` and `--site-port`.

The local page URL is printed by the runner. The bridge only binds to `127.0.0.1`; it exposes read-only `GET` routes for `/snapshot` and `/channels`, and does not expose a command or actuator route. The page accepts the runner's telemetry URL only when it is HTTP on localhost and points to `/snapshot`. The bridge and site ports must be different and unused when the runner starts.

To display data from a separately authorized local bench producer, pass its continuously refreshed JSON file with `--signal-file PATH`. That enables the read-only `/observations` route. The runner checks the file against the bridge schema before opening the page, then selects the external bench view and starts read-only polling. This option only reads the chosen file. It does not open a CAN, OBD, vehicle-Ethernet or USB connection, authenticate the producer, or prove that signal IDs correspond to the displayed vehicle components.

The file uses the bounded schema validated by the bridge and page:

```json
{
  "schema": 2,
  "provenance": "external_bench_observation",
  "channels": [
    {
      "id": "BENCH-001",
      "unit": "V",
      "value": 12.4,
      "quality": "VALID",
      "captured_at_ms": 1796170000000,
      "source": "authorized-bench-producer"
    }
  ]
}
```

Use the producer's capture timestamp in epoch milliseconds and only report `VALID` for fresh, valid measurements. IDs, units and ranges must match the existing 50-channel catalog. The UI marks stale and invalid observations ineligible for overlays; producer identity and physical mapping remain unverified.

## Native Zephyr simulation

For native RTOS development, use the repository's pinned Zephyr v4.2.0 workflow and `native_sim/native/64` Twister target in [platform/zephyr/README.md](../../platform/zephyr/README.md). The CI workflow records the upstream revision, frozen west manifest and simulator-only UART patch alongside the native test logs. Do not apply that UART patch to physical drivers.

## What this provides

- A repeatable local path from source build to a live, read-only simulation view.
- No dependency on Renode, paid 3D assets, paid modeling software, a cloud telemetry service or physical vehicle access for this virtual path.
- Separate simulation provenance for the desktop controller observation and the deterministic reference-bench channel catalogue.
- A direct path to run Zephyr's native simulator using existing project instructions and automation.

## Limits

The desktop controller is a software fixture with synthetic feedback. The channel catalogue is deterministic reference data. Neither represents signals sampled from a real car. The runner itself does not connect to CAN, vehicle Ethernet, USB devices, a development board or an actuator. An optional file may be supplied by an independently operated bench producer, but this path does not authenticate that producer or qualify its source and mapping. The browser visualization is an engineering concept, not manufacturer CAD, a calibrated digital twin, a physical topology reconciliation or a production interface. Host timing and simulation output cannot establish real-time performance, safety, security, physical conformance or automotive qualification.

## Optional offline measurement exchange (CON-033 candidate)

Export the existing browser's schema-3 recorded bench JSON to an MDF 4.10 file using the separately installed open-source asammdf provider. This is a host-only engineering candidate; the default lab and embedded runtime remain unchanged.

```sh
python -m venv .venv-mdf
# Activate the virtual environment before installing the optional provider.
python -m pip install asammdf==8.8.26
python tools/lab/mdf_export.py zarc-bench-recording.json recording.mf4
python tests/mdf_export_test.py --mdf-roundtrip
```

The adapter preserves BENCH identifiers, catalogue units, original numeric values, producer-declared source, exact capture epoch milliseconds and all four quality states. Relative time is seconds from the earliest capture; repeated identical samples are deduplicated and gaps are not interpolated. Unknown fields, inconsistent units/ranges, conflicting or regressing sample times and source changes are refused rather than silently converted. The input is limited to 1 MiB, 120 frames, 50 channels and a 24-hour capture span; output must be a new local .mf4 path on a filesystem supporting hard links. Source labels and values remain producer declarations, not authenticated measurements. Only recorded bench schema-3 data is supported; runtime replay, bus frames, diagnostic exchange, raw sensor data and vehicle signal transformations are not supported. The provider is separately licensed and the direct dependency is pinned; exact transitive dependencies and independent consumer interoperability remain open. No MDF conformity, physical signal binding or product acceptance is claimed. See [ASAM MDF](https://www.asam.net/standards/detail/mdf/) and the [provider documentation](https://asammdf.readthedocs.io/).
