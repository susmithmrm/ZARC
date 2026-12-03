# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
from dataclasses import FrozenInstanceError
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from transport_provider import Capabilities, LocalTransport, Result, Side, Status, TransportProvider


class ConformanceTests(unittest.TestCase):
    def make_provider(self) -> TransportProvider:
        return LocalTransport(frame_bytes=3, slots_per_direction=2)

    def test_declared_capabilities_and_bounds(self):
        provider = self.make_provider()
        self.assertEqual(provider.capabilities, Capabilities(3, 2))
        with self.assertRaises(FrozenInstanceError):
            provider.capabilities.frame_bytes = 99
        for args in ((0, 1), (4097, 1), (3, 65), (3, True)):
            with self.assertRaises(ValueError):
                LocalTransport(*args)
        session = provider.start()
        self.assertEqual(provider.status(session), Status.READY)
        for payload in (b"", b"1234", bytearray(b"1"), "1"):
            self.assertEqual(provider.send(Side.A, session, payload), Result(Status.INVALID_PAYLOAD))
        self.assertEqual(provider.receive(Side.B, session), Result(Status.EMPTY))
        with self.assertRaises(ValueError):
            provider.send("A", session, b"1")
        with self.assertRaises(ValueError):
            provider.receive(Side.B, True)

    def test_independent_directions_and_full_keeps_fifo(self):
        provider = self.make_provider()
        session = provider.start()
        for value in (b"123", b"2"):
            self.assertEqual(provider.send(Side.A, session, value), Result(Status.SENT))
        self.assertEqual(provider.send(Side.A, session, b"3"), Result(Status.FULL))
        self.assertEqual(provider.receive(Side.A, session), Result(Status.EMPTY))
        self.assertEqual(provider.send(Side.B, session, b"xyz"), Result(Status.SENT))
        self.assertEqual(provider.receive(Side.B, session), Result(Status.RECEIVED, b"123"))
        self.assertEqual(provider.send(Side.A, session, b"4"), Result(Status.SENT))
        self.assertEqual(provider.receive(Side.A, session), Result(Status.RECEIVED, b"xyz"))
        self.assertEqual(provider.receive(Side.B, session), Result(Status.RECEIVED, b"2"))
        self.assertEqual(provider.receive(Side.B, session), Result(Status.RECEIVED, b"4"))
        self.assertEqual(provider.receive(Side.B, session), Result(Status.EMPTY))

    def test_restart_discards_both_directions_and_refuses_old_session(self):
        provider = self.make_provider()
        self.assertEqual(provider.status(1), Status.UNAVAILABLE)
        self.assertEqual(provider.send(Side.A, 1, b"x"), Result(Status.UNAVAILABLE))
        old = provider.start()
        self.assertEqual(provider.send(Side.A, old, b"abc"), Result(Status.SENT))
        self.assertEqual(provider.send(Side.B, old, b"xyz"), Result(Status.SENT))
        with self.assertRaises(ValueError):
            provider.start()
        self.assertTrue(provider.stop(old))
        self.assertFalse(provider.stop(old))
        self.assertEqual(provider.receive(Side.A, old), Result(Status.UNAVAILABLE))
        new = provider.start()
        self.assertGreater(new, old)
        self.assertEqual(provider.status(old), Status.STALE_SESSION)
        self.assertEqual(provider.send(Side.A, old, b"1"), Result(Status.STALE_SESSION))
        self.assertEqual(provider.receive(Side.B, old), Result(Status.STALE_SESSION))
        self.assertFalse(provider.stop(old))
        self.assertEqual(provider.receive(Side.A, new), Result(Status.EMPTY))
        self.assertEqual(provider.receive(Side.B, new), Result(Status.EMPTY))
        self.assertEqual(provider.send(Side.B, new, b"0"), Result(Status.SENT))
        self.assertEqual(provider.receive(Side.A, new), Result(Status.RECEIVED, b"0"))


if __name__ == "__main__":
    unittest.main()
