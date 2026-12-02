"""Read-only localhost bridge from the desktop lab controller to the sedan twin.

The bridge exposes observations only. It binds loopback and does not provide a
request/actuation path. Data is explicitly marked as simulated-controller data.
"""
import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import math
from pathlib import Path
import threading
import time

from zarc_host.lab_backend import LabBackend
from virtual_subscription import Subscription


# Deterministic, simulation-only reference bench signals. This catalogue is
# separate from TelemetrySource and never represents controller feedback.
SIMULATED_CHANNEL_SPECS = (
    ("BENCH-001", "Bench supply voltage", "power", "input", 12.4, "V", 0.0, 16.0),
    ("BENCH-002", "Bench branch current", "power", "input", 0.55, "A", 0.0, 5.0),
    ("BENCH-003", "Controller board temperature", "environment", "input", 34.0, "degC", -40.0, 125.0),
    ("BENCH-004", "Ambient temperature", "environment", "input", 22.5, "degC", -40.0, 85.0),
    ("BENCH-005", "Cabin humidity", "environment", "input", 47.0, "%", 0.0, 100.0),
    ("BENCH-006", "Ambient light", "environment", "input", 315.0, "lx", 0.0, 100000.0),
    ("BENCH-007", "Rain sensor level", "environment", "input", 4.0, "%", 0.0, 100.0),
    ("BENCH-008", "Front left time-of-flight distance", "distance", "input", 648.0, "mm", 0.0, 4000.0),
    ("BENCH-009", "Front right time-of-flight distance", "distance", "input", 652.0, "mm", 0.0, 4000.0),
    ("BENCH-010", "Rear left time-of-flight distance", "distance", "input", 1208.0, "mm", 0.0, 4000.0),
    ("BENCH-011", "Rear right time-of-flight distance", "distance", "input", 1192.0, "mm", 0.0, 4000.0),
    ("BENCH-012", "Front left ultrasonic distance", "distance", "input", 711.0, "mm", 0.0, 5000.0),
    ("BENCH-013", "Front right ultrasonic distance", "distance", "input", 704.0, "mm", 0.0, 5000.0),
    ("BENCH-014", "Rear left ultrasonic distance", "distance", "input", 1360.0, "mm", 0.0, 5000.0),
    ("BENCH-015", "Rear right ultrasonic distance", "distance", "input", 1373.0, "mm", 0.0, 5000.0),
    ("BENCH-016", "Front left wheel Hall pulses", "motion", "input", 1200.0, "count", 0.0, 65535.0),
    ("BENCH-017", "Front right wheel Hall pulses", "motion", "input", 1182.0, "count", 0.0, 65535.0),
    ("BENCH-018", "Rear left wheel Hall pulses", "motion", "input", 1213.0, "count", 0.0, 65535.0),
    ("BENCH-019", "Rear right wheel Hall pulses", "motion", "input", 1207.0, "count", 0.0, 65535.0),
    ("BENCH-020", "Steering encoder angle", "motion", "input", 2.5, "deg", -720.0, 720.0),
    ("BENCH-021", "Driver door switch", "body", "input", 0.0, "state", 0.0, 1.0),
    ("BENCH-022", "Passenger door switch", "body", "input", 0.0, "state", 0.0, 1.0),
    ("BENCH-023", "Rear left door switch", "body", "input", 1.0, "state", 0.0, 1.0),
    ("BENCH-024", "Rear right door switch", "body", "input", 0.0, "state", 0.0, 1.0),
    ("BENCH-025", "Trunk switch", "body", "input", 0.0, "state", 0.0, 1.0),
    ("BENCH-026", "Hood switch", "body", "input", 0.0, "state", 0.0, 1.0),
    ("BENCH-027", "Front left window position", "body", "feedback", 100.0, "%", 0.0, 100.0),
    ("BENCH-028", "Front right window position", "body", "feedback", 100.0, "%", 0.0, 100.0),
    ("BENCH-029", "Rear left window position", "body", "feedback", 40.0, "%", 0.0, 100.0),
    ("BENCH-030", "Rear right window position", "body", "feedback", 40.0, "%", 0.0, 100.0),
    ("BENCH-031", "Seat load sensor", "body", "input", 12.0, "kg", 0.0, 200.0),
    ("BENCH-032", "Cooling fan tachometer", "actuator", "feedback", 840.0, "rpm", 0.0, 8000.0),
    ("BENCH-033", "Wiper position feedback", "actuator", "feedback", 0.0, "deg", -90.0, 90.0),
    ("BENCH-034", "Front left lamp feedback", "actuator", "feedback", 1.0, "state", 0.0, 1.0),
    ("BENCH-035", "Front right lamp feedback", "actuator", "feedback", 1.0, "state", 0.0, 1.0),
    ("BENCH-036", "Rear left lamp feedback", "actuator", "feedback", 1.0, "state", 0.0, 1.0),
    ("BENCH-037", "Rear right lamp feedback", "actuator", "feedback", 1.0, "state", 0.0, 1.0),
    ("BENCH-038", "Cabin lamp feedback", "actuator", "feedback", 0.0, "state", 0.0, 1.0),
    ("BENCH-039", "Left indicator feedback", "actuator", "feedback", 0.0, "state", 0.0, 1.0),
    ("BENCH-040", "Right indicator feedback", "actuator", "feedback", 0.0, "state", 0.0, 1.0),
    ("BENCH-041", "Cooling fan output duty", "actuator", "feedback", 28.0, "%", 0.0, 100.0),
    ("BENCH-042", "Wiper servo position", "actuator", "feedback", 0.0, "deg", -90.0, 90.0),
    ("BENCH-043", "Left window motor state", "actuator", "feedback", 0.0, "state", 0.0, 1.0),
    ("BENCH-044", "Right window motor state", "actuator", "feedback", 0.0, "state", 0.0, 1.0),
    ("BENCH-045", "Central lock feedback", "body", "feedback", 1.0, "state", 0.0, 1.0),
    ("BENCH-046", "CAN link state", "network", "status", 1.0, "state", 0.0, 1.0),
    ("BENCH-047", "UART link state", "network", "status", 1.0, "state", 0.0, 1.0),
    ("BENCH-048", "IPC queue depth", "network", "status", 0.0, "count", 0.0, 64.0),
    ("BENCH-049", "Controller health state", "controller", "status", 1.0, "state", 0.0, 1.0),
    ("BENCH-050", "Diagnostic fault count", "controller", "status", 0.0, "count", 0.0, 255.0),
)


def validate_simulated_channels(channels):
    """Validate the fixed 50-channel fixture, including provenance and ranges."""
    if not isinstance(channels, (tuple, list)) or len(channels) != 50:
        raise ValueError("simulated reference catalogue must contain exactly 50 channels")
    seen = set()
    required = {"id", "name", "group", "direction", "value", "unit", "quality",
                "source", "sample_tick_ms", "provenance", "value_min", "value_max"}
    for channel in channels:
        if not isinstance(channel, dict) or set(channel) != required:
            raise ValueError("simulated channel schema mismatch")
        ident = channel["id"]
        if not isinstance(ident, str) or not ident or ident in seen:
            raise ValueError("simulated channel ID missing or duplicated")
        seen.add(ident)
        if any(not isinstance(channel[k], str) or not channel[k].strip()
               for k in ("name", "group", "direction", "unit", "source")):
            raise ValueError("simulated channel metadata missing")
        if channel["direction"] not in ("input", "feedback", "status"):
            raise ValueError("invalid simulated channel direction")
        if (type(channel["value"]) not in (int, float) or
                type(channel["value_min"]) not in (int, float) or
                type(channel["value_max"]) not in (int, float) or
                not channel["value_min"] <= channel["value"] <= channel["value_max"]):
            raise ValueError("simulated channel value outside declared range")
        if (channel["quality"] != "SIMULATED" or
                channel["provenance"] != "simulated_reference_bench" or
                type(channel["sample_tick_ms"]) is not int or
                channel["sample_tick_ms"] != 0):
            raise ValueError("simulated channel provenance or time invalid")
    return True


def simulated_channel_catalogue():
    channels = [{"id": ident, "name": name, "group": group, "direction": direction,
                 "value": value, "unit": unit, "quality": "SIMULATED",
                 "source": "deterministic_reference_scenario", "sample_tick_ms": 0,
                 "provenance": "simulated_reference_bench", "value_min": low,
                 "value_max": high}
                for ident, name, group, direction, value, unit, low, high
                in SIMULATED_CHANNEL_SPECS]
    validate_simulated_channels(channels)
    return {"schema": 1, "catalogue_id": "reference-bench-50-v1",
            "status": "SIMULATED", "provenance": "simulated_reference_bench",
            "sample_tick_ms": 0, "channels": channels}


class TelemetrySource:
    """Single-use observation source with serialized backend access.

    ``poll_once`` is also allowed before ``start`` for one-shot consumers.
    ``start`` may be called once; after ``stop`` neither restart nor polling is
    allowed. Stop never invalidates the backend until the worker and any
    in-flight manual poll have exited.
    """
    def __init__(self, backend, capability=1, poll_seconds=0.2, clock_ms=None, *, persistent=False):
        if type(capability) is not int or capability <= 0:
            raise ValueError("capability must be positive")
        if (type(poll_seconds) not in (int, float) or
                not math.isfinite(poll_seconds) or poll_seconds <= 0):
            raise ValueError("poll interval must be positive and finite")
        if clock_ms is not None and not callable(clock_ms):
            raise ValueError("clock must be callable")
        self.backend = backend
        self._subscription = Subscription(backend, (capability,)) if persistent else None
        self.capability = capability
        self.poll_seconds = poll_seconds
        self.clock_ms = clock_ms or (lambda: int(time.time() * 1000))
        self._lock = threading.Lock()
        self._poll_lock = threading.Lock()
        self._lifecycle_lock = threading.Lock()
        self._stop_lock = threading.Lock()
        self._stop = threading.Event()
        self._started = False
        self._stop_requested = False
        self._closed = False
        self._thread = None
        self._last_good = None
        self._state = {"schema": 1, "status": "UNAVAILABLE",
                       "provenance": "simulated_controller",
                       "captured_at_ms": self.clock_ms(),
                       "capability": capability}

    def start(self):
        with self._lifecycle_lock:
            if self._started or self._stop_requested:
                raise RuntimeError("TelemetrySource is single-use")
            thread = threading.Thread(target=self._run, name="zarc-telemetry",
                                      daemon=True)
            self._thread = thread
            self._started = True
            try:
                thread.start()
            except BaseException:
                self._thread = None
                self._started = False
                raise

    def stop(self, timeout=2.0):
        if (type(timeout) not in (int, float) or not math.isfinite(timeout)
                or timeout <= 0):
            raise ValueError("stop timeout must be positive and finite")
        deadline = time.monotonic() + timeout
        if not self._stop_lock.acquire(timeout=timeout):
            raise TimeoutError("another stop is still in progress")
        try:
            with self._lifecycle_lock:
                if self._closed:
                    return
                self._stop_requested = True
                self._stop.set()
                thread = self._thread
            if thread is not None and thread.is_alive():
                thread.join(timeout=max(0.0, deadline - time.monotonic()))
                if thread.is_alive():
                    raise TimeoutError("telemetry worker did not stop")
            if not self._poll_lock.acquire(timeout=max(0.0, deadline - time.monotonic())):
                raise TimeoutError("telemetry poll did not stop")
            try:
                if self._subscription is not None:
                    self._subscription.close()
                self.backend.invalidate()
                with self._lifecycle_lock:
                    self._closed = True
            finally:
                self._poll_lock.release()
        finally:
            self._stop_lock.release()

    def snapshot(self):
        with self._lock:
            result = dict(self._state)
            if "subscription_metrics" in result:
                result["subscription_metrics"] = dict(result["subscription_metrics"])
            if self._last_good is not None:
                result["last_good"] = dict(self._last_good)
        return result

    def _unavailable(self, status, now):
        return {"schema": 1, "status": status,
                "provenance": "simulated_controller",
                "captured_at_ms": now,
                "capability": self.capability}

    def _poll_subscription(self):
        # Receive timing is monotonic and separate from the display wall clock.
        sub = self._subscription
        tick = time.monotonic_ns() // 1_000_000
        if sub.state == "ACTIVE":
            events = sub.poll(tick)
            event = events[-1] if events and sub.state == "ACTIVE" else None
        else:
            event = sub.open(self.capability, tick)
        if sub.state != "ACTIVE":
            if sub.state in ("INVALID", "UNAVAILABLE"):
                self.backend.invalidate()
            return {"status": {"GAP": "UNKNOWN_OUTCOME", "REFUSED": "DENIED",
                               "INVALID": "INVALID"}.get(sub.state, "UNAVAILABLE")}
        if event is None:
            # Empty poll is not a new sample and must not extend freshness.
            return None
        return dict(status="COMPLETED", value=event.value, quality=event.quality,
                    boot=event.boot, generation=event.generation,
                    source_sequence=event.source_sequence, sample_tick=event.sample_tick,
                    sequence=event.sequence, session=event.session, ready=event.ready)

    def poll_once(self):
        with self._lifecycle_lock:
            if self._stop_requested:
                raise RuntimeError("TelemetrySource has been stopped")
        with self._poll_lock:
            with self._lifecycle_lock:
                if self._stop_requested:
                    raise RuntimeError("TelemetrySource has been stopped")
            now = self.clock_ms()
            last_good = None
            try:
                observation = (self._poll_subscription() if self._subscription is not None
                               else self.backend.snapshot(self.capability))
                if observation is None and self._subscription is not None:
                    with self._lifecycle_lock:
                        if not self._stop_requested:
                            with self._lock:
                                self._state["subscription_metrics"] = self._subscription.metrics()
                    return self.snapshot()
                if not isinstance(observation, dict):
                    raise ValueError("observation must be an object")
                if observation.get("status") == "COMPLETED":
                    value = observation["value"]
                    quality = observation["quality"]
                    boot = observation["boot"]
                    generation = observation["generation"]
                    if (type(value) is not int or not 0 <= value <= 3 or
                            type(quality) is not int or not 0 <= quality <= 3 or
                            type(boot) is not int or not 1 <= boot <= 0xFFFFFFFFFFFFFFFF or
                            type(generation) is not int or
                            not 0 <= generation <= 0xFFFFFFFFFFFFFFFF):
                        raise ValueError("invalid observation values")
                    last_good = {"value": value, "quality": quality,
                                 "generation": generation, "boot": boot,
                                 "captured_at_ms": now}
                    if self._subscription is not None:
                        last_good.update({k: observation[k] for k in ("source_sequence", "sample_tick", "sequence", "session", "ready")})
                    state = {"schema": 1, "status": "COMPLETED",
                             "provenance": "simulated_controller",
                             "captured_at_ms": now,
                             "capability": self.capability,
                             **last_good}
                else:
                    state = self._unavailable(observation.get("status", "UNAVAILABLE"), now)
            except (OSError, ValueError, KeyError, TypeError):
                if self._subscription is not None:
                    self._subscription.close()
                self.backend.invalidate()
                state = self._unavailable("UNAVAILABLE", now)
            if self._subscription is not None:
                state["subscription_metrics"] = self._subscription.metrics()
            with self._lifecycle_lock:
                if not self._stop_requested:
                    with self._lock:
                        self._state = state
                        if last_good is not None:
                            self._last_good = last_good
            return self.snapshot()

    def _run(self):
        while not self._stop.is_set():
            try:
                self.poll_once()
            except RuntimeError:
                if self._stop.is_set():
                    return
                raise
            self._stop.wait(self.poll_seconds)


def external_observation_snapshot(signal_file):
    """Read an explicitly selected local producer snapshot, never a command."""
    if signal_file is None:
        return None
    specs = {row[0]: row for row in SIMULATED_CHANNEL_SPECS}
    try:
        path = Path(signal_file)
        if not path.is_file():
            return None
        with path.open("rb") as stream:
            raw = stream.read(65537)
        if len(raw) > 65536:
            return None
        record = json.loads(raw)
        if (not isinstance(record, dict) or record.get("schema") != 2 or
                record.get("provenance") != "external_bench_observation" or
                not isinstance(record.get("channels"), list) or len(record["channels"]) > 50):
            return None
        seen = set()
        channels = []
        for c in record["channels"]:
            if not isinstance(c, dict) or set(c) != {"id", "unit", "value", "quality", "captured_at_ms", "source"}:
                return None
            ident = c["id"]
            if not isinstance(ident, str) or ident not in specs or ident in seen:
                return None
            seen.add(ident)
            _, _, _, _, _, unit, low, high = specs[ident]
            if (c["unit"] != unit or type(c["value"]) not in (int, float) or
                    not low <= c["value"] <= high or
                    (unit in ("state", "count") and int(c["value"]) != c["value"]) or
                    c["quality"] not in ("VALID", "STALE", "FAULT", "UNKNOWN") or
                    type(c["captured_at_ms"]) is not int or not 0 <= c["captured_at_ms"] <= 2**53-1 or
                    not isinstance(c["source"], str) or not c["source"].strip() or len(c["source"]) > 120):
                return None
            channels.append(c)
        return {"schema": 2, "provenance": "external_bench_observation", "channels": channels}
    except (OSError, ValueError, UnicodeError, TypeError):
        return None


def make_handler(source, allowed_origins, signal_file=None):
    class Handler(BaseHTTPRequestHandler):
        def _cors(self):
            origin = self.headers.get("Origin")
            if origin in allowed_origins:
                self.send_header("Access-Control-Allow-Origin", origin)
                self.send_header("Vary", "Origin")

        def do_OPTIONS(self):
            origin = self.headers.get("Origin")
            if origin not in allowed_origins:
                self.send_error(403)
                return
            self.send_response(204)
            self._cors()
            self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            self.end_headers()

        def do_GET(self):
            origin = self.headers.get("Origin")
            if origin and origin not in allowed_origins:
                self.send_error(403)
                return
            if self.path == "/observations":
                record = external_observation_snapshot(signal_file)
                if record is None:
                    self.send_error(503)
                    return
                body = json.dumps(record, separators=(",", ":"), allow_nan=False).encode()
            elif self.path == "/channels":
                body = json.dumps(simulated_channel_catalogue(), separators=(",", ":"),
                                  allow_nan=False).encode()
            elif self.path == "/snapshot":
                if source is None:
                    self.send_error(503)
                    return
                body = json.dumps(source.snapshot(), separators=(",", ":"),
                                  allow_nan=False).encode()
            else:
                self.send_error(404)
                return
            origin = self.headers.get("Origin")
            if origin and origin not in allowed_origins:
                self.send_error(403)
                return
            self.send_response(200)
            self._cors()
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, _format, *_args):
            pass
    return Handler


def serve(controller_port, http_port=8765, poll_ms=200, allowed_origins=None, signal_file=None):
    source = (TelemetrySource(LabBackend(controller_port), poll_seconds=poll_ms / 1000, persistent=True)
              if controller_port is not None else None)
    origins = set(allowed_origins or ("https://zarc-labs.github.io",))
    server = ThreadingHTTPServer(("127.0.0.1", http_port), make_handler(source, origins, signal_file))
    try:
        # Bind first: if the port is unavailable, no background telemetry
        # worker should be left polling after server construction fails.
        if source is not None:
            source.start()
        print(f"Read-only ZARC telemetry at http://127.0.0.1:{server.server_port}/snapshot", flush=True)
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        if source is not None:
            source.stop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--controller-port", type=int,
                        help="port printed by zarc_controller_lab_pc")
    parser.add_argument("--http-port", type=int, default=8765)
    parser.add_argument("--poll-ms", type=int, default=200)
    parser.add_argument("--allow-origin", action="append", default=[],
                        help="additional exact page origin allowed to read snapshots")
    parser.add_argument("--signal-file", type=Path, help="explicit local read-only external bench snapshot JSON")
    args = parser.parse_args()
    if args.controller_port is None and args.signal_file is None:
        parser.error("select --controller-port or --signal-file")
    if ((args.controller_port is not None and not 1 <= args.controller_port <= 65535)
            or not 0 <= args.http_port <= 65535):
        parser.error("ports must be in 1..65535 (HTTP also accepts 0 for an ephemeral port)")
    if not 20 <= args.poll_ms <= 5000:
        parser.error("--poll-ms must be between 20 and 5000")
    serve(args.controller_port, args.http_port, args.poll_ms, args.allow_origin, args.signal_file)


if __name__ == "__main__":
    main()
