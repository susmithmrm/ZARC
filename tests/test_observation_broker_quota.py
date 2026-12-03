# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Exercise actual connected Unix datagram peers using local child processes."""
from contextlib import ExitStack
from pathlib import Path
import select
import socket
import subprocess
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from observation_broker_quota import Broker

CHILD = """import socket, sys
with socket.socket(fileno=int(sys.argv[1])) as wire:
    for payload in sys.argv[2:]:
        wire.send(payload.encode())
"""


class ObservationBrokerTests(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        self.peers, self.clients = {}, {}
        for name in ("core", "alpha", "beta", "gamma"):
            broker, client = socket.socketpair(socket.AF_UNIX, socket.SOCK_DGRAM)
            self.peers[name] = stack.enter_context(broker)
            self.clients[name] = stack.enter_context(client)
        self.broker = Broker(self.peers, "core")

    def send(self, peer, *messages):
        fd = self.clients[peer].fileno()
        subprocess.run(
            [sys.executable, "-B", "-c", CHILD, str(fd), *messages],
            pass_fds=(fd,), timeout=3, check=True,
        )

    def request(self, peer, status):
        ready, _, _ = select.select([self.peers[peer]], [], [], 3)
        self.assertTrue(ready)
        actual, ticket = self.broker.receive(peer)
        self.assertEqual(actual, status)
        self.assertEqual(ticket is not None, status == "ADMITTED")
        return ticket

    def test_bulk_quota_reserve_and_reuse(self):
        self.send("alpha", "SNAP", "SNAP", "SNAP")
        self.send("beta", "SNAP", "SNAP")
        self.send("gamma", "SNAP", "SNAP", "SNAP")
        self.send("core", "SNAP", "SNAP", "SNAP")
        first = self.request("alpha", "ADMITTED")
        self.request("alpha", "ADMITTED")
        self.request("alpha", "PEER_QUOTA")
        self.request("beta", "ADMITTED")
        self.request("beta", "CORE_RESERVED")
        self.request("gamma", "CORE_RESERVED")
        core = self.request("core", "ADMITTED")
        self.assertEqual(len(self.broker.pending), 4)
        self.request("core", "POOL_FULL")
        self.assertEqual(self.broker.complete(first), "alpha")
        with self.assertRaises(ValueError):
            self.broker.complete(first)
        self.request("gamma", "ADMITTED")
        self.assertEqual(self.broker.complete(core), "core")
        self.request("gamma", "CORE_RESERVED")
        self.request("core", "ADMITTED")
        self.assertEqual(len(self.broker.pending), 4)
        print("ZARC_BROKER_QUOTA_OK peer_quota=1 reserve=1 core_admit=1 restored=1")

    def test_invalid_or_empty_input_does_not_consume_capacity(self):
        self.assertEqual(self.broker.receive("alpha"), ("EMPTY", None))
        self.send("alpha", "", "SNAPX", "SNAP")
        self.request("alpha", "INVALID")
        self.request("alpha", "INVALID")
        self.assertEqual(self.broker.pending, {})
        self.request("alpha", "ADMITTED")


if __name__ == "__main__":
    unittest.main()
