# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
# SPDX-License-Identifier: MIT
import contextlib
import io
from pathlib import Path
import sys
import unittest
from unittest import mock
from urllib.error import HTTPError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "lab"))
import run_virtual_lab


class VirtualLabRunnerTests(unittest.TestCase):
    def test_service_ports_must_be_distinct(self):
        run_virtual_lab.require_distinct_service_ports(8765, 8000)
        with self.assertRaisesRegex(ValueError, "must use different ports"):
            run_virtual_lab.require_distinct_service_ports(8765, 8765)

    def test_port_validation_rejects_out_of_range_and_busy_ports(self):
        for port in (0, 65536):
            with self.subTest(port=port), self.assertRaises(ValueError):
                run_virtual_lab.require_port(port, "--http-port")
        with mock.patch.object(run_virtual_lab, "free_loopback_port", return_value=False):
            with self.assertRaisesRegex(ValueError, "already in use"):
                run_virtual_lab.require_port(8765, "--http-port")

    def test_duplicate_ports_fail_before_starting_any_process(self):
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr), \
             mock.patch.object(run_virtual_lab, "free_loopback_port", return_value=True), \
             mock.patch.object(run_virtual_lab.subprocess, "Popen") as popen:
            with self.assertRaises(SystemExit) as result:
                run_virtual_lab.main(["--http-port", "8765", "--site-port", "8765"])
        self.assertEqual(result.exception.code, 2)
        self.assertIn("must use different ports", stderr.getvalue())
        popen.assert_not_called()

    def test_external_observation_readiness_reports_bridge_validation_failure(self):
        class Response:
            status = 200
            def __enter__(self):
                return self
            def __exit__(self, *_args):
                return False

        calls = 0
        def request(url, timeout):
            nonlocal calls
            calls += 1
            if url.endswith("/observations"):
                raise HTTPError(url, 503, "unavailable", None, None)
            return Response()

        clock = iter((0.0, 0.1, 0.2, 0.3))
        with mock.patch.object(run_virtual_lab, "urlopen", side_effect=request), \
             mock.patch.object(run_virtual_lab.time, "monotonic", side_effect=lambda: next(clock)), \
             mock.patch.object(run_virtual_lab.time, "sleep"):
            with self.assertRaisesRegex(TimeoutError, "external observation file is not valid.*HTTP 503"):
                run_virtual_lab.wait_for_http(8765, 8000, [], expect_observations=True,
                                              timeout=0.25)
        self.assertGreaterEqual(calls, 3)


if __name__ == "__main__":
    unittest.main()
