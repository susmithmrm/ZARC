# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT

from contextlib import contextmanager
import json
from pathlib import Path
import subprocess
import sys
import threading
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from host_readiness import ReadinessObserver
from lab_recording import save
from recording_stream import make_server
from reference_lab import run


@contextmanager
def serve(server):
    worker = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.02})
    worker.start()
    try:
        yield
    finally:
        server.shutdown()
        worker.join(timeout=3)
        if worker.is_alive():
            raise RuntimeError("replay server did not stop")


class HostReadinessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.nominal = run(BINARY, "nominal")
        cls.stale = run(BINARY, "stale")

    def assert_no_physical_or_control(self, report):
        self.assertEqual(report["physical"], {"state": "UNAVAILABLE", "reason": "NO_PHYSICAL_SOURCE"})
        self.assertEqual(report["capabilities"], ["read-recording-service-status"])
        self.assertFalse(report["control_authority"])
        self.assertFalse(report["current_measurement"])

    def test_listener_startup_ready_and_outage_against_actual_recording(self):
        observer = ReadinessObserver(self.nominal)
        with make_server(self.nominal, port=0) as server:
            port = server.server_port
            startup = observer.snapshot(port)
            self.assertEqual(startup["service"]["reason"], "NO_RESPONSE")
            with serve(server):
                ready = observer.snapshot(port)
                self.assertEqual(ready["service"]["state"], "READY")
                self.assertEqual(ready["service"]["reason"], "EXACT_RECORDED_REPLAY")
                self.assertEqual(len(ready["service"]["recording_sha256"]), 64)
        outage = observer.snapshot(port)
        for report in (startup, ready, outage):
            self.assert_no_physical_or_control(report)
        for report in (startup, outage):
            self.assertEqual(report["service"]["state"], "UNAVAILABLE")
            self.assertIsNone(report["service"]["recording_sha256"])

    def test_other_actual_recording_is_not_admitted(self):
        observer = ReadinessObserver(self.nominal)
        with make_server(self.stale, port=0) as server, serve(server):
            mismatch = observer.snapshot(server.server_port)
        self.assertEqual(mismatch["service"]["state"], "UNAVAILABLE")
        self.assertEqual(mismatch["service"]["reason"], "RECORDING_MISMATCH")
        self.assert_no_physical_or_control(mismatch)

    def test_read_only_cli(self):
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as work:
            path = Path(work) / "record.json"
            save(self.nominal, path)
            with make_server(self.nominal, port=0) as server, serve(server):
                result = subprocess.run([sys.executable, "-B", str(ROOT / "tools/host_readiness.py"),
                                         str(path), "--port", str(server.server_port)],
                                        check=True, capture_output=True, timeout=5)
        report = json.loads(result.stdout)
        self.assertEqual(report["service"]["state"], "READY")
        self.assert_no_physical_or_control(report)


if __name__ == "__main__":
    BINARY = Path(sys.argv.pop(1))
    unittest.main()
