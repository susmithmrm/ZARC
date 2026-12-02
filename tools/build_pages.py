# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Build a static public site and check its repository/local navigation."""
import argparse
import csv
from html.parser import HTMLParser
from pathlib import Path
import shutil
from urllib.parse import urlsplit, unquote

ROOT = Path(__file__).resolve().parents[1]
PREFIX = "https://github.com/zarc-labs/ZARC/blob/main/"

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key == "id":
                if value in self.ids:
                    raise ValueError(f"duplicate id: {value}")
                self.ids.add(value)
            if key in ("href", "src") and value:
                self.links.append(value)

def build(output):
    with (ROOT / "requirements/CURRENT-IMPLEMENTATION.csv").open(
        encoding="utf-8", newline=""
    ) as stream:
        rows = list(csv.DictReader(stream))
    if not rows or len({row["Requirement_ID"] for row in rows}) != len(rows):
        raise ValueError("empty or duplicate requirement inventory")
    counts = {
        "TOTAL": len(rows),
        "MAPPED": sum(bool(row["Candidate_implementation_paths"].strip()) for row in rows),
        "UNMAPPED": sum(row["Mapping_status"] == "UNMAPPED" for row in rows),
        "NOT_RUN": sum(row["Evidence"] == "NOT RUN" for row in rows),
    }
    if counts["MAPPED"] + counts["UNMAPPED"] != counts["TOTAL"]:
        raise ValueError("mapping totals do not reconcile")
    html = (ROOT / "site/index.html").read_text(encoding="utf-8")
    for name, count in counts.items():
        marker = "{{" + name + "}}"
        if html.count(marker) != 1:
            raise ValueError(f"missing or repeated marker: {marker}")
        html = html.replace(marker, str(count))
    if "{{" in html:
        raise ValueError("unresolved template marker")
    parser = Links()
    parser.feed(html)
    for link in parser.links:
        if link.startswith(PREFIX):
            path = unquote(urlsplit(link[len(PREFIX):]).path)
            if not (ROOT / path).is_file():
                raise ValueError(f"missing repository link: {link}")
        elif link.startswith("#"):
            if link[1:] not in parser.ids:
                raise ValueError(f"missing fragment: {link}")
        elif not urlsplit(link).scheme:
            if not (ROOT / "site" / link).is_file():
                raise ValueError(f"missing site asset: {link}")
    output.mkdir(parents=True, exist_ok=True)
    (output / "index.html").write_text(html, encoding="utf-8")
    shutil.copyfile(ROOT / "site/styles.css", output / "styles.css")
    (output / ".nojekyll").touch()
    print(f"Built {output}: {counts}; {len(parser.links)} links checked")

if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--output", type=Path, default=ROOT / "build/pages")
    build(cli.parse_args().output)
