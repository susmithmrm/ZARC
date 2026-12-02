"""Executable recording, replay, validation and offline-view regressions."""
from copy import deepcopy
from pathlib import Path
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from lab_recording import SCENARIOS, load, save, validate, loads
from reference_lab import run
from recording_view import render
from recording_stream import RecordingReplay, make_server
from http.client import HTTPConnection
from threading import Thread

BINARY=Path(sys.argv.pop(1))

class ReferenceLab(unittest.TestCase):
    def test_scenarios_repeat(self):
        for scenario in SCENARIOS:
            with self.subTest(scenario=scenario):
                self.assertEqual(run(BINARY,scenario),run(BINARY,scenario))

    def test_save_and_view(self):
        record=run(BINARY,"invalid")
        with tempfile.TemporaryDirectory() as directory:
            p=Path(directory)/"record.json"
            save(record,p)
            self.assertEqual(record,load(p))
            with self.assertRaises(FileExistsError):
                save(record,p)
        page=render(record)
        self.assertIn("Offline logical-time experiment",page)
        self.assertIn("<td>45000</td>",page)
        self.assertNotIn("<script",page)

    def test_invalid_records(self):
        source=run(BINARY,"nominal")
        mutations=[
            lambda r:r.update(qualification_asserted=True),
            lambda r:r["frames"][0].update(input_quality=True),
            lambda r:r["frames"][1].update(generation=0),
            lambda r:r["frames"][1].update(now_ms=0),
            lambda r:r["frames"][0].update(temperature_mc=2**31),
            lambda r:r["frames"][0].update(extra=1),
            lambda r:r.update(frames=r["frames"]*25),
        ]
        for change in mutations:
            r=deepcopy(source)
            change(r)
            with self.assertRaises(ValueError):
                validate(r)
        with self.assertRaises(ValueError):
            loads('{"a":1,"a":2}')

    def test_recorded_sse_and_resume(self):
        source=run(BINARY,"nominal")
        replay=RecordingReplay(source)
        data=replay.stream()
        self.assertIn(b"event: recording\n",data)
        self.assertIn(b'"mode":"recorded-replay"',data)
        self.assertEqual(data.count(b"event: frame\n"),len(source["frames"]))
        self.assertIn(b"event: complete\n",data)
        resumed=replay.stream(replay.identity+":0")
        self.assertEqual(resumed.count(b"event: frame\n"),len(source["frames"])-1)
        self.assertEqual(replay.stream(replay.identity+":"+str(len(source["frames"])-1)).count(b"event: frame\n"),0)
        source["frames"][0]["temperature_mc"]=9
        self.assertEqual(data,replay.stream())
        for cursor in ("", "b"*64+":0", replay.identity+":01", replay.identity+":120"):
            with self.assertRaises(ValueError):
                replay.stream(cursor)

    def test_loopback_replay_http(self):
        source=run(BINARY,"invalid")
        with make_server(source,0) as server:
            worker=Thread(target=server.serve_forever,daemon=True)
            worker.start()
            def request(method="GET",path="/events",headers=None):
                connection=HTTPConnection("127.0.0.1",server.server_port,timeout=5)
                try:
                    connection.request(method,path,headers=headers or {})
                    reply=connection.getresponse()
                    return reply.status,reply.getheader("Content-Type"),reply.read()
                finally:
                    connection.close()
            try:
                status,kind,body=request()
                self.assertEqual(status,200)
                self.assertTrue(kind.startswith("text/event-stream"))
                self.assertEqual(body,RecordingReplay(source).stream())
                self.assertEqual(request(headers={"Origin":"http://other.invalid"})[0],403)
                self.assertEqual(request(headers={"Host":"other.invalid"})[0],403)
                self.assertEqual(request(headers={"Last-Event-ID":"invalid"})[0],400)
                self.assertEqual(request(path="/control")[0],404)
                self.assertEqual(request(method="POST")[0],405)
            finally:
                server.shutdown()
                worker.join(timeout=5)
                self.assertFalse(worker.is_alive())

if __name__=="__main__":
    unittest.main()
