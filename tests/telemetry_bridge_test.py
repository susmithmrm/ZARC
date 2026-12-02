import json
import sys
import threading
import time
import tempfile
import unittest
from copy import deepcopy
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "host"))
sys.path.insert(0, str(ROOT / "tools" / "lab"))
sys.path.insert(0, str(ROOT / "tests" / "host"))
from telemetry_bridge import (TelemetrySource, make_handler,
                              simulated_channel_catalogue, validate_simulated_channels,
                              external_observation_snapshot, serve)
from process_readiness import start_controller
from zarc_host.lab_backend import LabBackend


class Backend:
    def __init__(self, result):
        self.result = result
        self.invalidations = 0

    def snapshot(self, _capability):
        if isinstance(self.result, Exception):
            raise self.result
        return self.result

    def invalidate(self):
        self.invalidations += 1


class BlockingBackend:
    def __init__(self):
        self.entered = threading.Event()
        self.release = threading.Event()
        self.calls = 0
        self.invalidations = 0

    def snapshot(self, _capability):
        self.calls += 1
        self.entered.set()
        if not self.release.wait(timeout=5):
            raise TimeoutError("fixture snapshot was not released")
        return dict(status="COMPLETED", value=1, quality=1,
                    generation=9, boot=55)

    def invalidate(self):
        self.invalidations += 1


class TelemetryBridgeTests(unittest.TestCase):
    def test_server_bind_failure_does_not_start_telemetry_worker(self):
        class TrackingSource:
            def __init__(self):
                self.started = False
                self.stopped = False

            def start(self):
                self.started = True

            def stop(self):
                self.stopped = True

        source = TrackingSource()
        with patch("telemetry_bridge.TelemetrySource", return_value=source), \
             patch("telemetry_bridge.ThreadingHTTPServer",
                   side_effect=OSError("address already in use")):
            with self.assertRaisesRegex(OSError, "address already in use"):
                serve(1234, http_port=8765)
        self.assertFalse(source.started)
        self.assertFalse(source.stopped)

    def test_persistent_bridge_does_not_refresh_empty_poll_and_rebarriers(self):
        def row(sequence, boot=7):
            return dict(status="COMPLETED", sequence=sequence, capability=1,
                        value=1, quality=1, ready=True, generation=sequence,
                        sample_tick=sequence, source_sequence=sequence, boot=boot, session=1)
        class Source(Backend):
            def subscribe(self, capability):
                return self.result
            def event(self, cursor, **_epoch):
                return self.next_event
        backend = Source(row(0))
        backend.next_event = {"status": "BUSY"}
        ticks = iter(range(100, 200))
        source = TelemetrySource(backend, clock_ms=lambda: next(ticks), persistent=True)
        first = source.poll_once()
        self.assertEqual(first["status"], "COMPLETED")
        empty = source.poll_once()
        self.assertEqual(empty["captured_at_ms"], first["captured_at_ms"])
        self.assertEqual(empty["subscription_metrics"]["empty"], 1)
        backend.next_event = row(2)
        gap = source.poll_once()
        self.assertEqual(gap["status"], "UNKNOWN_OUTCOME")
        self.assertEqual(gap["subscription_metrics"]["gaps"], 1)
        backend.result = row(3, boot=8)
        recovered = source.poll_once()
        self.assertEqual(recovered["boot"], 8)
        self.assertEqual(recovered["subscription_metrics"]["barriers"], 2)
        source.stop()

    def test_external_snapshot_contract_and_rejections(self):
        record = {"schema": 2, "provenance": "external_bench_observation",
                  "channels": [{"id": "BENCH-021", "unit": "state", "value": 1,
                                "quality": "VALID", "captured_at_ms": 1000,
                                "source": "test fixture"}]}
        self.assertIsNone(external_observation_snapshot(None))
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "snapshot.json"
            path.write_text(json.dumps(record), encoding="utf-8")
            self.assertEqual(external_observation_snapshot(path), record)
            for updates in ({"value": 2}, {"unit": "rpm"}, {"id": "unknown"},
                            {"value": True}, {"captured_at_ms": -1},
                            {"quality": "INVALID"}, {"source": ""}):
                bad = deepcopy(record)
                bad["channels"][0].update(updates)
                path.write_text(json.dumps(bad), encoding="utf-8")
                self.assertIsNone(external_observation_snapshot(path))
            bad = deepcopy(record)
            bad["channels"] *= 2
            path.write_text(json.dumps(bad), encoding="utf-8")
            self.assertIsNone(external_observation_snapshot(path))
            path.write_bytes(b" " * 65537)
            self.assertIsNone(external_observation_snapshot(path))


    def test_simulated_catalogue_is_deterministic_typed_and_separate(self):
        first = simulated_channel_catalogue()
        second = simulated_channel_catalogue()
        self.assertEqual(first, second)
        self.assertEqual(first["catalogue_id"], "reference-bench-50-v1")
        self.assertEqual(first["status"], "SIMULATED")
        self.assertEqual(first["provenance"], "simulated_reference_bench")
        self.assertEqual(first["sample_tick_ms"], 0)
        channels = first["channels"]
        self.assertEqual(len(channels), 50)
        self.assertEqual(channels[0]["id"], "BENCH-001")
        self.assertEqual(channels[-1]["id"], "BENCH-050")
        self.assertEqual(len({channel["id"] for channel in channels}), 50)
        for channel in channels:
            self.assertTrue(channel["name"] and channel["unit"] and channel["source"])
            self.assertEqual(channel["quality"], "SIMULATED")
            self.assertEqual(channel["provenance"], "simulated_reference_bench")
            self.assertEqual(channel["sample_tick_ms"], 0)
            self.assertLessEqual(channel["value_min"], channel["value"])
            self.assertLessEqual(channel["value"], channel["value_max"])
        self.assertTrue(validate_simulated_channels(channels))

    def test_simulated_catalogue_rejects_bad_shape_and_provenance(self):
        original = simulated_channel_catalogue()["channels"]
        for mutate in (
            lambda rows: rows[1].update(id=rows[0]["id"]),
            lambda rows: rows[0].pop("unit"),
            lambda rows: rows[0].update(value=rows[0]["value_max"] + 1),
            lambda rows: rows[0].update(provenance="simulated_controller"),
            lambda rows: rows[0].update(quality="VALID"),
            lambda rows: rows[0].update(sample_tick_ms=False),
            lambda rows: rows[0].update(value=True),
        ):
            rows = deepcopy(original)
            mutate(rows)
            with self.assertRaises(ValueError):
                validate_simulated_channels(rows)
        with self.assertRaises(ValueError):
            validate_simulated_channels(original[:-1])

    def test_simulated_catalogue_accepts_declared_boundary_values(self):
        rows = deepcopy(simulated_channel_catalogue()["channels"])
        rows[0]["value"] = rows[0]["value_min"]
        rows[1]["value"] = rows[1]["value_max"]
        self.assertTrue(validate_simulated_channels(rows))
        rows[1]["value"] = rows[1]["value_max"] + 0.01
        with self.assertRaises(ValueError):
            validate_simulated_channels(rows)

    def test_valid_observation_retains_provenance_and_source_identity(self):
        backend = Backend(dict(status="COMPLETED", value=1, quality=1,
                               generation=9, boot=55))
        source = TelemetrySource(backend, clock_ms=lambda: 1234)
        state = source.poll_once()
        self.assertEqual(state["status"], "COMPLETED")
        self.assertEqual(state["provenance"], "simulated_controller")
        self.assertEqual((state["value"], state["quality"], state["generation"],
                          state["boot"], state["captured_at_ms"]), (1, 1, 9, 55, 1234))

    def test_invalid_peer_data_fails_closed_and_keeps_last_sample(self):
        backend = Backend(dict(status="COMPLETED", value=1, quality=9,
                               generation=9, boot=55))
        source = TelemetrySource(backend, clock_ms=lambda: 100)
        state = source.poll_once()
        self.assertEqual(state["status"], "UNAVAILABLE")
        self.assertNotIn("last_good", state)
        self.assertEqual(backend.invalidations, 1)

    def test_completed_observation_validation_preserves_last_good(self):
        valid = dict(status="COMPLETED", value=1, quality=1,
                     generation=9, boot=55)
        cases = []
        for field in ("value", "quality", "boot", "generation"):
            cases.append((f"missing {field}", {k: v for k, v in valid.items()
                                               if k != field}))
        invalid_values = {
            "value": (True, 1.0, -1, 4),
            "quality": (True, 1.0, -1, 4),
            "boot": (True, 1.0, 0, -1, 1 << 64),
            "generation": (True, 1.0, -1, 1 << 64),
        }
        for field, values in invalid_values.items():
            for value in values:
                cases.append((f"{field}={value!r}", {**valid, field: value}))
        for label, observation in cases:
            with self.subTest(label=label):
                ticks = iter(range(100, 1000))
                backend = Backend(valid)
                source = TelemetrySource(backend, clock_ms=lambda: next(ticks))
                self.assertEqual(source.poll_once()["status"], "COMPLETED")
                before = source.snapshot()
                backend.result = observation
                state = source.poll_once()
                self.assertEqual(state["status"], "UNAVAILABLE")
                for field in ("value", "quality", "boot", "generation"):
                    self.assertNotIn(field, state)
                self.assertEqual(state["last_good"], before["last_good"])
                self.assertNotEqual(state["captured_at_ms"], before["captured_at_ms"])
                self.assertEqual(backend.invalidations, 1)

    def test_completed_observation_accepts_typed_boundaries(self):
        observations = (
            dict(status="COMPLETED", value=0, quality=0, boot=1, generation=0),
            dict(status="COMPLETED", value=3, quality=3, boot=(1 << 64) - 1,
                 generation=(1 << 64) - 1),
        )
        for observation in observations:
            with self.subTest(observation=observation):
                source = TelemetrySource(Backend(observation))
                state = source.poll_once()
                self.assertEqual(state["status"], "COMPLETED")
                self.assertEqual(state["last_good"]["value"], observation["value"])
                self.assertEqual(state["last_good"]["quality"], observation["quality"])

    def test_double_start_and_restart_are_rejected(self):
        backend = BlockingBackend()
        source = TelemetrySource(backend, poll_seconds=30)
        self.addCleanup(source.stop)
        self.addCleanup(backend.release.set)
        source.start()
        with self.assertRaises(RuntimeError):
            source.start()
        backend.release.set()
        source.stop(timeout=2)
        self.assertEqual(backend.invalidations, 1)
        source.stop(timeout=2)
        self.assertEqual(backend.invalidations, 1)
        with self.assertRaises(RuntimeError):
            source.start()
        with self.assertRaises(RuntimeError):
            source.poll_once()

    def test_concurrent_snapshot_and_poll_are_bounded_and_serialized(self):
        backend = BlockingBackend()
        source = TelemetrySource(backend, poll_seconds=30)
        self.addCleanup(source.stop)
        self.addCleanup(backend.release.set)
        source.start()
        self.assertTrue(backend.entered.wait(timeout=1))
        before = source.snapshot()
        self.assertEqual(before["status"], "UNAVAILABLE")

        snapshots = []
        snapshot_thread = threading.Thread(target=lambda: snapshots.append(source.snapshot()),
                                           daemon=True)
        snapshot_thread.start()
        snapshot_thread.join(timeout=0.5)
        self.assertFalse(snapshot_thread.is_alive(), "snapshot blocked behind backend poll")
        self.assertEqual(snapshots, [before])

        poll_started = threading.Event()
        polled = []
        errors = []
        def poll():
            poll_started.set()
            try:
                polled.append(source.poll_once())
            except BaseException as error:
                errors.append(error)
        poll_thread = threading.Thread(target=poll, daemon=True)
        poll_thread.start()
        self.assertTrue(poll_started.wait(timeout=1))
        self.assertFalse(polled, "concurrent poll bypassed backend serialization")
        backend.release.set()
        poll_thread.join(timeout=2)
        self.assertFalse(poll_thread.is_alive())
        self.assertEqual(errors, [])
        self.assertEqual(polled[0]["status"], "COMPLETED")
        source.stop(timeout=2)
        self.assertEqual(source.snapshot()["status"], "COMPLETED")
        self.assertEqual(backend.invalidations, 1)

    def test_bounded_stop_keeps_live_worker_backend_and_discards_late_sample(self):
        backend = BlockingBackend()
        source = TelemetrySource(backend, poll_seconds=30)
        self.addCleanup(source.stop)
        self.addCleanup(backend.release.set)
        source.start()
        self.assertTrue(backend.entered.wait(timeout=1))
        before = source.snapshot()
        started = time.monotonic()
        with self.assertRaises(TimeoutError):
            source.stop(timeout=0.05)
        self.assertLess(time.monotonic() - started, 1)
        self.assertEqual(backend.invalidations, 0)
        self.assertTrue(source._thread.is_alive())
        self.assertEqual(source.snapshot(), before)
        with self.assertRaises(RuntimeError):
            source.poll_once()
        backend.release.set()
        source._thread.join(timeout=2)
        self.assertFalse(source._thread.is_alive())
        source.stop(timeout=1)
        self.assertEqual(backend.calls, 1)
        self.assertEqual(backend.invalidations, 1)
        self.assertEqual(source.snapshot(), before)
        with self.assertRaises(RuntimeError):
            source.start()

    def test_stop_waits_for_in_flight_manual_poll_before_invalidation(self):
        backend = BlockingBackend()
        source = TelemetrySource(backend)
        self.addCleanup(source.stop)
        self.addCleanup(backend.release.set)
        before = source.snapshot()
        errors = []
        def poll():
            try:
                source.poll_once()
            except BaseException as error:
                errors.append(error)
        worker = threading.Thread(target=poll, daemon=True)
        worker.start()
        self.assertTrue(backend.entered.wait(timeout=1))
        with self.assertRaises(TimeoutError):
            source.stop(timeout=0.05)
        self.assertEqual(backend.invalidations, 0)
        backend.release.set()
        worker.join(timeout=2)
        self.assertFalse(worker.is_alive())
        self.assertEqual(errors, [])
        source.stop(timeout=1)
        self.assertEqual(backend.invalidations, 1)
        self.assertEqual(source.snapshot(), before)

    def test_external_only_http_is_read_only_and_origin_scoped(self):
        record = {"schema": 2, "provenance": "external_bench_observation",
                  "channels": [{"id": "BENCH-021", "unit": "state", "value": 1,
                                "quality": "VALID", "captured_at_ms": 1000,
                                "source": "test fixture"}]}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "snapshot.json"
            path.write_text(json.dumps(record), encoding="utf-8")
            origin = "http://127.0.0.1:8000"
            server = ThreadingHTTPServer(("127.0.0.1", 0),
                                         make_handler(None, {origin}, path))
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                url = f"http://127.0.0.1:{server.server_port}"
                with urlopen(Request(url + "/observations", headers={"Origin": origin}),
                             timeout=2) as response:
                    self.assertEqual(json.loads(response.read()), record)
                    self.assertEqual(response.headers["Access-Control-Allow-Origin"], origin)
                for route, method, request_origin, code in (
                    ("/snapshot", "GET", origin, 503),
                    ("/observations", "GET", "https://untrusted.example", 403),
                    ("/observations", "POST", origin, 501),
                    ("/control", "GET", origin, 404),
                ):
                    with self.assertRaises(HTTPError) as error:
                        urlopen(Request(url + route, method=method,
                                        headers={"Origin": request_origin}), timeout=2)
                    self.assertEqual(error.exception.code, code)
                    error.exception.close()
                path.unlink()
                with self.assertRaises(HTTPError) as error:
                    urlopen(url + "/observations", timeout=2)
                self.assertEqual(error.exception.code, 503)
                error.exception.close()
            finally:
                server.shutdown()
                server.server_close()
                thread.join(timeout=2)

    def test_http_is_read_only_and_origin_scoped(self):
        source = TelemetrySource(Backend({"status": "UNAVAILABLE"}))
        server = ThreadingHTTPServer(("127.0.0.1", 0),
                                     make_handler(source, {"https://zarc-labs.github.io"}))
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            url = f"http://127.0.0.1:{server.server_port}/snapshot"
            req = Request(url, headers={"Origin": "https://zarc-labs.github.io"})
            with urlopen(req, timeout=2) as response:
                payload = json.loads(response.read())
                self.assertEqual(response.headers["Access-Control-Allow-Origin"],
                                 "https://zarc-labs.github.io")
                self.assertEqual(payload["status"], "UNAVAILABLE")
                self.assertEqual(response.headers["Cache-Control"], "no-store")
            catalogue_request = Request(url.replace("/snapshot", "/channels"),
                                        headers={"Origin": "https://zarc-labs.github.io"})
            with urlopen(catalogue_request, timeout=2) as response:
                catalogue = json.loads(response.read())
                self.assertEqual(response.headers["Access-Control-Allow-Origin"],
                                 "https://zarc-labs.github.io")
                self.assertEqual(response.headers["Cache-Control"], "no-store")
                self.assertEqual(catalogue["provenance"], "simulated_reference_bench")
                self.assertEqual(len(catalogue["channels"]), 50)
                self.assertTrue(all(row["quality"] == "SIMULATED" and
                                    row["provenance"] == "simulated_reference_bench"
                                    for row in catalogue["channels"]))
            bad_origin = Request(url, headers={"Origin": "https://untrusted.example"})
            with self.assertRaises(HTTPError) as error:
                urlopen(bad_origin, timeout=2)
            self.assertEqual(error.exception.code, 403)
            error.exception.close()
            with self.assertRaises(HTTPError) as missing:
                urlopen(url.replace("/snapshot", "/control"), timeout=2)
            self.assertEqual(missing.exception.code, 404)
            missing.exception.close()
            with self.assertRaises(HTTPError) as no_write:
                urlopen(Request(url.replace("/snapshot", "/channels"), method="POST"), timeout=2)
            self.assertEqual(no_write.exception.code, 501)
            no_write.exception.close()
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)


def test_controller_integration(binary):
    controller = start_controller([binary, "71"])
    source = None
    try:
        source = TelemetrySource(LabBackend(controller.port), persistent=True)
        state = source.poll_once()
        if state["status"] != "COMPLETED" or state["provenance"] != "simulated_controller":
            raise AssertionError(f"unexpected controller observation: {state}")
        if state["value"] not in (0, 1) or state["quality"] != 1 or state["boot"] != 71:
            raise AssertionError(f"unexpected controller sample: {state}")
    finally:
        if source is not None:
            source.stop()
        controller.close()


if __name__ == "__main__":
    if len(sys.argv) > 1:
        test_controller_integration(sys.argv[1])
        sys.argv = sys.argv[:1]
    unittest.main()
