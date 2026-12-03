# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from observation_link import Link,CyclicSchedule,pack_temperature,unpack_temperature,MAX

class Contract(unittest.TestCase):
    def test_isolation_and_coherence(self):
        a,b=Link(["temperature","quality"],20),Link(["temperature","quality"],20)
        e="a"*32;f="b"*32
        a.connect(e);b.connect(e)
        for link in (a,b):
            self.assertEqual(link.receive(e,0,0,10,{"temperature":30000,"quality":1}),"OBSERVED")
        self.assertEqual(a.snapshot(30)["status"],"SIMULATED")
        self.assertEqual(a.snapshot(31)["status"],"STALE")
        self.assertEqual(a.receive(e,1,10,31,{"temperature":31000}),"INCOMPLETE")
        self.assertIsNone(a.snapshot(31)["values"])
        self.assertEqual(a.receive(e,1,10,32,{"temperature":31000,"quality":1}),"DUPLICATE")
        a.disconnect();self.assertEqual(a.snapshot(32)["status"],"UNAVAILABLE")
        self.assertEqual(b.snapshot(20)["status"],"SIMULATED")
        a.connect(f)
        self.assertEqual(a.receive(e,2,20,32,{}),"UNADMITTED_EPOCH")
        self.assertEqual(a.receive(f,0,0,32,{"temperature":32000,"quality":1}),"OBSERVED")
        with self.assertRaises(ValueError):a.receive(f,1,10,33,{"unexpected":1})
        self.assertEqual(a.snapshot(33)["generation"],0)
        with self.assertRaises(ValueError):a.connect(e)
    def test_clock_across_snapshots_and_reconnect(self):
        link=Link(["temperature"],20)
        epoch="a"*32;new="b"*32
        link.connect(epoch)
        self.assertEqual(link.receive(epoch,0,0,10,{"temperature":30000}),"OBSERVED")
        self.assertEqual(link.snapshot(31)["status"],"STALE")
        with self.assertRaises(ValueError):link.snapshot(30)
        self.assertEqual(link.receive(epoch,1,10,30,{"temperature":30001}),"STALE_RECEIPT_CLOCK")
        self.assertEqual(link.snapshot(31)["status"],"STALE")
        link.disconnect()
        self.assertEqual(link.snapshot(40)["status"],"UNAVAILABLE")
        link.connect(new)
        self.assertEqual(link.receive(new,0,0,39,{"temperature":30002}),"STALE_RECEIPT_CLOCK")
        self.assertEqual(link.receive(new,0,0,40,{"temperature":30002}),"OBSERVED")
        self.assertEqual(link.snapshot(40)["generation"],0)
        self.assertEqual(link.receive(new,0,0,50,{"temperature":30002}),"DUPLICATE")
        with self.assertRaises(ValueError):link.snapshot(49)
        self.assertEqual(link.snapshot(50)["age_ms"],10)
    def test_schedule(self):
        s=CyclicSchedule(10)
        self.assertEqual(s.tick(0),{"due":True,"missed_periods":0,"scheduled_ms":0})
        self.assertFalse(s.tick(9)["due"])
        self.assertEqual(s.tick(35),{"due":True,"missed_periods":2,"scheduled_ms":30})
        self.assertFalse(s.tick(39)["due"])
        with self.assertRaises(ValueError):s.tick(38)
        with self.assertRaises(ValueError):CyclicSchedule(0)
        exhausted=CyclicSchedule(1,MAX)
        self.assertFalse(exhausted.tick(MAX-1)["due"])
        with self.assertRaises(ValueError):exhausted.tick(MAX)
        self.assertEqual(exhausted.last,MAX-1)
        self.assertEqual(exhausted.next,MAX)
    def test_encoding(self):
        self.assertEqual(pack_temperature(-1,1),b"\xff\xff\xff\xff\x01")
        self.assertEqual(pack_temperature(25000,0),b"\xa8\x61\x00\x00\x00")
        for t in (-40000,0,125000):
            for q in (0,1):
                self.assertEqual(unpack_temperature(pack_temperature(t,q)),{"temperature_mc":t,"quality":q})
        for raw in (b"",b"\x00"*6,b"\x00"*4+b"\x02"):
            with self.assertRaises(ValueError):unpack_temperature(raw)
        with self.assertRaises(ValueError):pack_temperature(True,1)
if __name__=="__main__":unittest.main()
