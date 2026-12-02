"""Isolated virtual subscriber tests using the existing barrier/event shape."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"/"lab"))
from virtual_subscription import Subscription


def observation(sequence=0,capability=1,**kw):
    row=dict(status="COMPLETED",sequence=sequence,capability=capability,value=1,
             quality=1,ready=True,generation=sequence,sample_tick=sequence,
             source_sequence=sequence,boot=7,session=8)
    row.update(kw)
    return row


class Source:
    def __init__(self):
        self.barrier=observation()
        self.events=[]
        self.calls=[]

    def subscribe(self,capability):
        self.calls.append(("barrier",capability))
        return self.barrier

    def event(self,cursor,*,boot,session):
        self.calls.append(("event",cursor,boot,session))
        if not self.events:
            return {"status":"BUSY"}
        result=self.events.pop(0)
        if isinstance(result,Exception):
            raise result
        return result


class SubscriptionTests(unittest.TestCase):
    def test_persistent_cursor_and_bounded_delivery(self):
        source=Source()
        sub=Subscription(source,(1,2))
        first=sub.open(1,0)
        self.assertEqual(first.sequence,0)
        self.assertIsNone(first.desired)
        source.events=[observation(1),observation(2,2),observation(3)]
        self.assertEqual([x.sequence for x in sub.poll(4,2)],[1,2])
        self.assertEqual([x.sequence for x in sub.poll(5,2)],[3])
        self.assertEqual(sub.poll(5),())
        self.assertEqual(sub.metrics()["events"],3)
        self.assertEqual(sub.metrics()["highwater"],2)
        self.assertIsNone(sub.metrics()["cpu"])
        self.assertEqual(source.calls[3],("event",2,7,8))

    def test_gap_requires_explicit_fresh_barrier(self):
        source=Source()
        sub=Subscription(source,(1,))
        sub.open(1,0)
        source.events=[observation(2)]
        self.assertEqual(sub.poll(1),())
        self.assertEqual(sub.state,"GAP")
        calls=len(source.calls)
        self.assertEqual(sub.poll(2),())
        self.assertEqual(len(source.calls),calls)
        source.barrier=observation(4,boot=9,session=10)
        self.assertEqual(sub.open(1,3).boot,9)
        self.assertEqual(sub.metrics()["gaps"],1)

    def test_refusal_and_unavailable_are_not_empty_success(self):
        for result,state in (({"status":"DENIED"},"REFUSED"),
                             ({"status":"UNKNOWN_OUTCOME"},"GAP"),
                             (TimeoutError("fixture"),"UNAVAILABLE"),
                             (observation(1,capability=2),"INVALID"),
                             (observation(1,value=True),"INVALID")):
            source=Source()
            sub=Subscription(source,(1,))
            sub.open(1,0)
            source.events=[result]
            self.assertEqual(sub.poll(1),())
            self.assertEqual(sub.state,state)
            self.assertIsNone(sub.metrics()["cursor"])

    def test_clock_and_close(self):
        source=Source()
        sub=Subscription(source,(1,))
        sub.open(1,4)
        with self.assertRaises(ValueError):
            sub.poll(3)
        with self.assertRaises(ValueError):
            sub.poll(4,9)
        with self.assertRaises(RuntimeError):
            sub.open(1,4)
        sub.close()
        self.assertEqual(sub.poll(5),())
        self.assertEqual(sub.state,"CLOSED")

    def test_producer_epoch_and_source_regression(self):
        for row in (observation(1,boot=8),observation(1,session=9),
                    observation(1,generation=0,source_sequence=0,sample_tick=0)):
            source=Source()
            source.barrier=observation(0,generation=1,source_sequence=1,sample_tick=1)
            sub=Subscription(source,(1,))
            sub.open(1,0)
            source.events=[row]
            self.assertEqual(sub.poll(1),())
            self.assertEqual(sub.state,"GAP")


if __name__=="__main__":
    unittest.main()
