# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
import json
from pathlib import Path
import tempfile
import unittest
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from wp01_zephyr_comparison import SOURCES, edit, parse, stage


def simulated_output(prefix, demand_at_hot):
    """Fixed parser fixture only; not a native execution."""
    lines = []
    for name in ("nominal", "stale", "invalid", "duplicate"):
        faults = {"nominal": 0, "stale": 7, "invalid": 3, "duplicate": 8}
        for i, t in enumerate([20000, 35000, 45000, 35000, 25000]):
            f = faults[name] if i >= 3 else 0
            d = 1000 if f else demand_at_hot if i in (2, 3) else 0
            data = dict(generation=i, now_ms=i * 10, sequence=2 if name == "duplicate" and i == 3 else i,
                        measured_ms=9 if name == "stale" and i == 3 else i * 10, temperature_mc=t,
                        input_quality=0 if name == "invalid" and i == 3 else 1,
                        simulated_demand_permille=d, fault=f)
            lines.append(f"{prefix}_FRAME {name} " + json.dumps(data))
    return "\n".join(lines + [prefix + "_REPLAY_COMPLETE", ""])


class ComparisonContract(unittest.TestCase):
    def test_exact_sources_and_matched_configuration(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            for kind, (source, old, new) in SOURCES.items():
                target = directory / kind
                stage(ROOT, target, kind)
                original = (target / "main.c").read_text()
                self.assertEqual(original, (ROOT / source).read_text())
                self.assertEqual(edit(kind, original), original.replace(old, new))
                with self.assertRaisesRegex(ValueError, "exact source edit"):
                    edit(kind, original + original)
            self.assertEqual((directory / "upstream/prj.conf").read_bytes(),
                             (directory / "zarc/prj.conf").read_bytes())
            self.assertNotIn("observation_codec.c", (directory / "upstream/CMakeLists.txt").read_text())

    def test_parser_for_two_paths_and_phases(self):
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "stdout"
            outputs = []
            for prefix in ("UPSTREAM", "ZARC"):
                for phase, demand in (("setup", 1000), ("change", 0)):
                    log.write_text(simulated_output(prefix, demand))
                    outputs.append(parse(log, prefix, phase))
            self.assertEqual(outputs[:2], outputs[2:])
            self.assertNotEqual(outputs[0], outputs[1])

    def test_refuse_wrong_phase_and_incomplete_records(self):
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "stdout"
            original = simulated_output("ZARC", 0)
            for modified, reason in ((original, "oracle mismatch"),
                                     (original.replace("ZARC_REPLAY_COMPLETE", ""), "did not complete"),
                                     (original + "ZARC_REPLAY_COMPLETE\n", "duplicate"),
                                     ("ZARC_REPLAY_COMPLETE\n" + original, "late frame")):
                log.write_text(modified)
                with self.assertRaisesRegex(ValueError, reason):
                    parse(log, "ZARC", "setup")


if __name__ == "__main__":
    unittest.main()
