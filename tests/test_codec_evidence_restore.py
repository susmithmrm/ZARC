# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
import io
from pathlib import Path
import sys
import unittest
import warnings
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from codec_evidence_restore import members, sha256


def archive(items):
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as writer:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            for name, value in items:
                writer.writestr(name, value)
    return output.getvalue()


class RestoreTest(unittest.TestCase):
    def test_exact_pinned_members_are_read(self):
        blob = archive([("trace.json", b"fixture")])
        self.assertEqual(members(blob, sha256(blob), {"trace.json"}), {"trace.json": b"fixture"})

    def test_modified_bytes_refused_before_parsing(self):
        blob = archive([("trace.json", b"fixture")])
        with self.assertRaisesRegex(ValueError, "identity mismatch"):
            members(blob + b"!", sha256(blob), {"trace.json"})

    def test_traversal_and_duplicate_members_refused(self):
        for entries in [[("../trace.json", b"ignored")], [("trace.json", b"a"), ("trace.json", b"b")]]:
            blob = archive(entries)
            with self.subTest(entries=entries), self.assertRaisesRegex(ValueError, "archive member"):
                members(blob, sha256(blob), {"trace.json"})

    def test_oversized_decompressed_member_refused(self):
        blob = archive([("trace.json", b"a" * 65_537)])
        with self.assertRaisesRegex(ValueError, "member size"):
            members(blob, sha256(blob), {"trace.json"})


if __name__ == "__main__":
    unittest.main()
