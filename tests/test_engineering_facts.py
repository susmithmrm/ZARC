import copy
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from engineering_facts import identity, resolve

def fact(key, value, source="supplier-a", unit="bytes"):
    return {"key":key, "value":value, "unit":unit, "source":source,
            "revision":"1.0", "owner":"platform"}

class Facts(unittest.TestCase):
    def setUp(self):
        self.base = [fact("memory", 128)]
        self.before = identity(self.base)

    def change(self, name, *facts):
        return {"id":name,"base_sha256":self.before,"facts":list(facts)}

    def test_equal_and_compatible_edits(self):
        a = self.change("a",fact("memory",256),fact("stack",64))
        b = self.change("b",fact("memory",256,"supplier-b"))
        result = resolve(self.base,[a,b])
        self.assertEqual(result,resolve(self.base,[b,a]))
        self.assertEqual(len(result["proposed_facts"][0]["provenance"]),2)
        self.assertEqual(result["admission"],"none")
        self.assertEqual(self.base,[fact("memory",128)])
        self.assertNotEqual(result["before_sha256"],result["after_sha256"])

    def test_conflict_blocks_all_resolution(self):
        a = self.change("a",fact("memory",256),fact("stack",64))
        b = self.change("b",fact("memory",512,"supplier-b"))
        result = resolve(self.base,[a,b])
        self.assertIsNone(result["proposed_facts"])
        self.assertIsNone(result["after_sha256"])
        self.assertEqual(len(result["conflicts"][0]["proposals"]),2)
        self.assertEqual(result["conflicts"][0]["base"],self.base[0])
        self.assertEqual(result["submitted_changes"],[a,b])

    def test_units_and_types_not_silently_equivalent(self):
        for other in (fact("memory",128,unit="count"),fact("memory",True)):
            result = resolve(self.base,[self.change("a",self.base[0]),self.change("b",other)])
            self.assertTrue(result["conflicts"])

    def test_invalid_input(self):
        change = self.change("a",fact("memory",256))
        for bad in (dict(change,base_sha256="wrong"),dict(change,facts=[self.base[0]]*2)):
            with self.assertRaises(ValueError):
                resolve(self.base,[bad])
        with self.assertRaises(ValueError):
            resolve(self.base,[change,copy.deepcopy(change)])

if __name__ == "__main__":
    unittest.main()
