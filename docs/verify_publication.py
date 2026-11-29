# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
"""Check the public design artifact and complete tracked-file license allocation."""
import argparse
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
from xml.etree import ElementTree
import csv
import json
import re
import subprocess
import tomllib

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--renderers", action="store_true",
                    help="also run JavaScript syntax checks and renderer fixtures with Node.js")
args = parser.parse_args()

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
AUTHOR = "Susmith Manalil Radhakrishnan"
MISSION = re.search(r"(?m)^ZARC shall provide .+$",
                    (ROOT / "docs/architecture/01-Executive-Strategy.md").read_text(encoding="utf-8"))[0]
with (ROOT / "docs/architecture/12-Requirements-Verification.csv").open(encoding="utf-8", newline="") as stream:
    count = len(list(csv.DictReader(stream)))


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.path, self.ids, self.links, self.authors = path, set(), [], []
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if "id" in attrs:
            assert attrs["id"] not in self.ids, (self.path, attrs["id"])
            self.ids.add(attrs["id"])
        if tag == "meta" and attrs.get("name") == "author":
            self.authors.append(attrs.get("content"))
        self.links.extend(attrs[key] for key in ("href", "src") if attrs.get(key))

    handle_startendtag = handle_starttag


pages = {p.resolve(): Page(p) for p in SITE.rglob("*.html")}
assert pages
for path, page in pages.items():
    body = path.read_text(encoding="utf-8")
    assert page.authors == [AUTHOR] and AUTHOR in body
    assert MISSION in body and f"{count}-requirement Z12 specification" in body, path
    assert 'rel="license" href="LICENSE"' in body and 'href="NOTICE.txt"' in body
    assert not re.search(r"\b(?:CAND-0[12]|candidate-5|INCREMENT\.md|Repository evidence includes)\b", body), path
    for link in page.links:
        target = urlsplit(link)
        if target.scheme or target.netloc:
            for marker in ("https://github.com/susmithmrm/ZARC/blob/main/",
                           "https://github.com/susmithmrm/ZARC/tree/main/"):
                if link.startswith(marker):
                    assert (ROOT / unquote(link[len(marker):].split("#")[0].split("?")[0])).exists(), (path, link)
            continue
        dest = (path.parent / unquote(target.path)).resolve() if target.path else path
        assert dest.is_file(), (path, link)
        if target.fragment and dest in pages:
            assert unquote(target.fragment) in pages[dest].ids, (path, link)

home = (SITE / "index.html").read_text(encoding="utf-8")
assert f"<strong>{count}</strong><span>Specified requirements" in home
for path in SITE.rglob("*.svg"):
    root = ElementTree.parse(path).getroot()
    assert root.tag.endswith("svg"), path
    assert AUTHOR in path.read_text(encoding="utf-8"), path
for path in SITE.rglob("*.css"):
    for ref in re.findall(r"url\(\s*['\"]?([^)'\"]+)", path.read_text(encoding="utf-8")):
        target = urlsplit(ref)
        if not target.scheme and not target.netloc and target.path:
            assert (path.parent / unquote(target.path)).is_file(), (path, ref)
assert (SITE / "LICENSE").read_text(encoding="utf-8") == (ROOT / "LICENSE").read_text(encoding="utf-8")
assert AUTHOR in (ROOT / "LICENSE").read_text(encoding="utf-8")
assert "three.js authors" in (SITE / "vendor/three/LICENSE").read_text(encoding="utf-8")
matrix = json.loads((SITE / "support-matrix.json").read_text(encoding="utf-8"))
assert matrix["records"] and not matrix["production_supported"]
for record in matrix["records"]:
    source = json.loads((ROOT / record["manifest"]).read_text(encoding="utf-8"))
    assert record["status"] == record["maturity"] == "CANDIDATE"
    assert record["maintainer"] == AUTHOR
    for field in ("target", "board", "profile", "revision", "maintainer", "features", "limitations"):
        assert record[field] == source[field], (record["target"], field)
config = tomllib.loads((ROOT / "REUSE.toml").read_text(encoding="utf-8"))
covered = {}
for entry in config["annotations"]:
    for path in entry["path"]:
        assert path not in covered, path
        assert (ROOT / path).is_file(), path
        assert entry["SPDX-License-Identifier"] == "MIT"
        covered[path] = entry["SPDX-FileCopyrightText"]
tracked = set(subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode().split("\0")) - {""}
exempt = {"LICENSE", "LICENSES/MIT.txt", "site/LICENSE", "site/vendor/three/LICENSE"}
assert tracked - exempt == set(covered), (tracked - exempt - set(covered), set(covered) - tracked)
for path, copyright_text in covered.items():
    if path.startswith("site/vendor/three/") and path != "site/vendor/three/README.md":
        assert "three.js authors" in copyright_text and AUTHOR not in copyright_text, path
    else:
        assert AUTHOR in copyright_text, path
print(f"PASS: {len(pages)} pages, SVG/links/anchors, {len(matrix['records'])} candidate records, {len(covered)} license allocations")

if args.renderers:
    for script in ("site/assets/js/sedan.js", "site/telemetry.js", "site/support-matrix.js"):
        subprocess.run(["node", "--check", script], cwd=ROOT, check=True)
    for renderer in ("sedan", "telemetry", "support_matrix"):
        subprocess.run(["node", f"tests/renderers/{renderer}_renderer_test.cjs"],
                       cwd=ROOT, check=True)
