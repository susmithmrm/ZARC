#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
# SPDX-License-Identifier: MIT
"""Build and run the local, read-only ZARC virtual lab."""

import argparse
import os
from pathlib import Path
import queue
import socket
import subprocess
import sys
import threading
import time
from urllib.parse import urlencode
from urllib.error import HTTPError
from urllib.request import urlopen
import webbrowser


ROOT = Path(__file__).resolve().parents[2]


def free_loopback_port(port):
    with socket.socket() as sock:
        try:
            sock.bind(("127.0.0.1", port))
        except OSError:
            return False
    return True


def require_port(port, name):
    if not 1 <= port <= 65535:
        raise ValueError(f"{name} must be in 1..65535")
    if not free_loopback_port(port):
        raise ValueError(f"{name} {port} is already in use on 127.0.0.1")


def require_distinct_service_ports(http_port, site_port):
    if http_port == site_port:
        raise ValueError("--http-port and --site-port must use different ports")


def run_build(preset):
    subprocess.run(["cmake", "--preset", preset], cwd=ROOT, check=True)
    subprocess.run(["cmake", "--build", "--preset", preset, "--target",
                    "zarc_controller_lab_pc"], cwd=ROOT, check=True)


def controller_binary(preset):
    name = "zarc_controller_lab_pc.exe" if os.name == "nt" else "zarc_controller_lab_pc"
    build_root = ROOT / "build" / ("windows" if preset == "desktop-windows" else "linux")
    matches = sorted(build_root.rglob(name)) if build_root.exists() else []
    if not matches:
        raise FileNotFoundError(f"could not find {name} under {build_root}; build first")
    return matches[0]


def wait_for_port_line(process, timeout=10.0):
    lines = queue.Queue()

    def read_line():
        lines.put(process.stdout.readline())

    threading.Thread(target=read_line, daemon=True).start()
    try:
        line = lines.get(timeout=timeout)
    except queue.Empty as exc:
        process.terminate()
        raise TimeoutError("simulated controller did not publish its local port") from exc
    if not line:
        code = process.poll()
        raise RuntimeError(f"simulated controller exited before startup (code {code})")
    try:
        port = int(line.strip())
    except ValueError as exc:
        raise RuntimeError("simulated controller returned an invalid port") from exc
    if not 1 <= port <= 65535:
        raise RuntimeError("simulated controller returned a port outside 1..65535")
    return port


def stop_process(process):
    if process is None or process.poll() is not None:
        return
    process.terminate()
    try:
        process.wait(timeout=3)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait(timeout=3)


def wait_for_http(bridge_port, site_port, processes, expect_observations=False, timeout=5.0):
    deadline = time.monotonic() + timeout
    last_error = None
    while time.monotonic() < deadline:
        failed = [p for p in processes if p.poll() is not None]
        if failed:
            raise RuntimeError("a virtual lab service exited during startup; check port use and build output")
        try:
            with urlopen(f"http://127.0.0.1:{bridge_port}/channels", timeout=0.25) as response:
                if response.status != 200:
                    raise RuntimeError("telemetry bridge returned an unexpected status")
            with urlopen(f"http://127.0.0.1:{site_port}/modern-architecture.html", timeout=0.25) as response:
                if response.status != 200:
                    raise RuntimeError("local site server returned an unexpected status")
            if expect_observations:
                with urlopen(f"http://127.0.0.1:{bridge_port}/observations", timeout=0.25) as response:
                    if response.status != 200:
                        raise RuntimeError("external observation file is not valid for the bridge")
            return
        except HTTPError as exc:
            # urllib raises HTTPError for non-2xx responses before the status
            # check above can run. Keep retrying during startup (a producer may
            # still be replacing its snapshot), then report the actual route
            # status instead of hiding it behind a generic readiness timeout.
            route = "/observations" if expect_observations and exc.code == 503 else "local service"
            if route == "/observations":
                last_error = "external observation file is not valid for the bridge (HTTP 503)"
            else:
                last_error = f"{route} returned HTTP {exc.code}"
            time.sleep(0.1)
        except OSError:
            time.sleep(0.1)
    detail = f": {last_error}" if last_error else ""
    raise TimeoutError(f"local telemetry bridge or site preview did not become ready{detail}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skip-build", action="store_true",
                        help="use the already-built desktop lab controller")
    parser.add_argument("--http-port", type=int, default=8765,
                        help="read-only telemetry bridge port (default: 8765)")
    parser.add_argument("--site-port", type=int, default=8000,
                        help="local static-site preview port (default: 8000)")
    parser.add_argument("--signal-file", type=Path,
                        help="optional local read-only bench observation JSON, refreshed by its producer")
    parser.add_argument("--no-browser", action="store_true",
                        help="print the page URL without opening a browser")
    args = parser.parse_args(argv)
    try:
        require_port(args.http_port, "--http-port")
        require_port(args.site_port, "--site-port")
        require_distinct_service_ports(args.http_port, args.site_port)
    except ValueError as exc:
        parser.error(str(exc))
    if args.signal_file is not None and not args.signal_file.is_file():
        parser.error("--signal-file must name an existing regular JSON file")

    preset = "desktop-windows" if os.name == "nt" else "desktop-linux"
    children = []
    try:
        if not args.skip_build:
            run_build(preset)
        binary = controller_binary(preset)
        boot = time.time_ns()
        controller = subprocess.Popen([str(binary), str(boot)], cwd=ROOT,
                                      stdout=subprocess.PIPE, stderr=None,
                                      text=True, bufsize=1)
        children.append(controller)
        controller_port = wait_for_port_line(controller)

        origin = f"http://127.0.0.1:{args.site_port}"
        bridge_args = [sys.executable, str(ROOT / "tools/lab/telemetry_bridge.py"),
                       "--controller-port", str(controller_port),
                       "--http-port", str(args.http_port), "--allow-origin", origin]
        if args.signal_file is not None:
            bridge_args.extend(["--signal-file", str(args.signal_file.resolve())])
        bridge = subprocess.Popen(
            bridge_args,
            cwd=ROOT, env={**os.environ, "PYTHONPATH": str(ROOT / "host")},
            stdout=subprocess.DEVNULL, stderr=None)
        children.append(bridge)
        site = subprocess.Popen(
            [sys.executable, "-m", "http.server", "--bind", "127.0.0.1",
             "--directory", str(ROOT / "site"), str(args.site_port)],
            cwd=ROOT, stdout=subprocess.DEVNULL, stderr=None)
        children.append(site)
        wait_for_http(args.http_port, args.site_port, children,
                      expect_observations=args.signal_file is not None)

        bridge_url = f"http://127.0.0.1:{args.http_port}/snapshot"
        launch = {"telemetry": bridge_url, "connect": "1"}
        if args.signal_file is not None:
            launch["twin"] = "external"
        url = origin + "/modern-architecture.html?" + urlencode(launch)
        print("ZARC virtual lab is running.")
        print(f"Interactive architecture: {url}")
        print(f"Read-only simulated observations: {bridge_url}")
        if args.signal_file is not None:
            print(f"Optional read-only producer feed: http://127.0.0.1:{args.http_port}/observations")
            print("The page connects to this read-only feed; producer identity and mappings remain unverified.")
        print("Controller data is from a synthetic desktop simulation.")
        if args.signal_file is None:
            print("No physical device is connected by this runner.")
        else:
            print("The optional file feed is producer-declared and read-only; the runner does not authenticate its source or connect to a vehicle.")
        print("Press Ctrl+C to stop all local services.")
        if not args.no_browser:
            webbrowser.open(url)
        while True:
            for child in children:
                if child.poll() is not None:
                    raise RuntimeError(f"a virtual lab service exited (code {child.returncode})")
            time.sleep(0.25)
    except KeyboardInterrupt:
        return 0
    except (OSError, RuntimeError, subprocess.CalledProcessError, TimeoutError) as exc:
        print(f"Virtual lab could not start: {exc}", file=sys.stderr)
        return 1
    finally:
        for child in reversed(children):
            stop_process(child)


if __name__ == "__main__":
    raise SystemExit(main())
