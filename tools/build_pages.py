# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Build a static public site and check local/repository documentation links."""
import argparse
import csv
from html.parser import HTMLParser
from pathlib import Path
import re
import shutil
import subprocess
from urllib.parse import urlsplit, unquote

ROOT = Path(__file__).resolve().parents[1]
PREFIX = "https://github.com/zarc-labs/ZARC/blob/main/"
MARKDOWN_LINK = re.compile(r"!?\[[^\]\n]+\]\(([^)\s]+)\)")
FENCE = re.compile(r"^\s*(`{3,}|~{3,})")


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


def checked_repo_path(path, source):
    target = path.resolve()
    if not target.is_relative_to(ROOT) or not target.exists():
        raise ValueError(f"{source}: missing repository target {path}")


def check_markdown():
    """Check ordinary inline Markdown links in tracked docs, ignoring code fences.

    Historical pinned-commit and third-party URLs are intentionally not fetched.
    Markdown fragments and reference-style links are not validated by this check.
    """
    raw = subprocess.check_output(["git", "ls-files", "-z", "--", "*.md"], cwd=ROOT)
    documents = [ROOT / p for p in raw.decode("utf-8").split("\0") if p]
    count = 0
    for doc in documents:
        fence = None
        for line in doc.read_text(encoding="utf-8").splitlines():
            match = FENCE.match(line)
            if match:
                marker = match[1]
                if fence is None:
                    fence = marker
                elif marker[0] == fence[0] and len(marker) >= len(fence):
                    fence = None
                continue
            if fence is not None:
                continue
            for match in MARKDOWN_LINK.finditer(line):
                link = match[1]
                if link.startswith(PREFIX):
                    path = ROOT / unquote(urlsplit(link[len(PREFIX):]).path)
                else:
                    parsed = urlsplit(link)
                    if parsed.scheme or parsed.netloc or not parsed.path:
                        continue
                    path = doc.parent / unquote(parsed.path)
                checked_repo_path(path, doc.relative_to(ROOT))
                count += 1
    return len(documents), count


def inventory():
    with (ROOT / "requirements/CURRENT-IMPLEMENTATION.csv").open(
        encoding="utf-8", newline=""
    ) as stream:
        rows = list(csv.DictReader(stream))
    if not rows or len({row["Requirement_ID"] for row in rows}) != len(rows):
        raise ValueError("empty or duplicate requirement inventory")
    for row in rows:
        mapped = bool(row["Candidate_implementation_paths"].strip())
        if not row["Requirement_ID"] or row["Mapping_status"] != (
            "CANDIDATE_PARTIAL" if mapped else "UNMAPPED"
        ):
            raise ValueError(f"inconsistent mapping: {row['Requirement_ID']}")
    return {
        "TOTAL": len(rows),
        "MAPPED": sum(bool(row["Candidate_implementation_paths"].strip()) for row in rows),
        "UNMAPPED": sum(row["Mapping_status"] == "UNMAPPED" for row in rows),
        "NOT_RUN": sum(row["Evidence"] == "NOT RUN" for row in rows),
    }


def build(output):
    counts = inventory()
    docs, doc_links = check_markdown()
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    if not re.fullmatch(r"[a-f0-9]{40}", revision):
        raise ValueError("invalid checkout revision")
    pct = f"{100 * counts['MAPPED'] / counts['TOTAL']:.1f}"
    values = {**counts, "MAPPED_PCT": pct, "MAPPED_PCT_TEXT": pct,
              "REVISION": revision, "REVISION_SHORT": revision[:12]}
    html = (ROOT / "site/index.html").read_text(encoding="utf-8")
    for name, value in values.items():
        marker = "{{" + name + "}}"
        if html.count(marker) != 1:
            raise ValueError(f"missing or repeated marker: {marker}")
        html = html.replace(marker, str(value))
    if "{{" in html:
        raise ValueError("unresolved template marker")
    parser = Links()
    parser.feed(html)
    for link in parser.links:
        if link.startswith(PREFIX):
            path = ROOT / unquote(urlsplit(link[len(PREFIX):]).path)
            checked_repo_path(path, link)
        elif link.startswith("#"):
            if link[1:] not in parser.ids:
                raise ValueError(f"missing fragment: {link}")
        elif not urlsplit(link).scheme:
            checked_repo_path(ROOT / "site" / link, link)
    output.mkdir(parents=True, exist_ok=True)
    (output / "index.html").write_text(html, encoding="utf-8")
    shutil.copyfile(ROOT / "site/styles.css", output / "styles.css")
    (output / ".nojekyll").touch()
    print(f"Built {output}: {counts}; {len(parser.links)} site links; "
          f"{doc_links} repository links across {docs} Markdown files checked")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--output", type=Path, default=ROOT / "build/pages")
    build(cli.parse_args().output)
