"""Inventory and scan every tracked repository file for terminology and naming candidates."""
# SPDX-License-Identifier: MIT
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import xml.etree.ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
POLICY = "docs/standards/terminology.json"
WORD_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def tracked_paths(root):
    raw = subprocess.check_output(["git", "ls-files", "-z"], cwd=root)
    return sorted(set(raw.decode("utf-8").split("\0")) - {""})


def extract(path):
    if path.suffix.lower() == ".docx":
        lines = []
        with ZipFile(path) as archive:
            for name in sorted(archive.namelist()):
                if name.startswith("word/") and name.endswith(".xml"):
                    root = ET.fromstring(archive.read(name))
                    for paragraph in root.iter(WORD_NS + "p"):
                        lines.append("".join(node.text or "" for node in paragraph.iter(WORD_NS + "t")))
        if not any(lines):
            raise ValueError("no Word text extracted")
        return "word-paragraphs", lines
    if path.suffix.lower() == ".pdf":
        result = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", str(path), "-"],
                                check=True, capture_output=True)
        lines = result.stdout.decode("utf-8").splitlines()
        if not any(line.strip() for line in lines):
            raise ValueError("no PDF text extracted")
        return "pdf-text-lines", lines
    data = path.read_bytes()
    if b"\0" in data:
        raise ValueError("binary format needs an explicit content extractor")
    return "text-lines", data.decode("utf-8-sig").splitlines()


def normalized(text):
    # Also recognize identifiers such as PascalCase, snake_case and kebab-case.
    text = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", text)
    return re.sub(r"[^a-z0-9]+", " ", text.casefold()).strip()


def scan(root):
    policy = json.loads((root / POLICY).read_text(encoding="utf-8"))

    def phrase(word):
        return re.compile(r"(?<!\w)" + re.escape(normalized(word)) + r"(?:s|es)?(?!\w)")

    patterns = [(entry, phrase(entry["term"])) for entry in policy["terms"]]
    review = [(word, phrase(word)) for word in policy["review_words"]]
    files, findings, errors = [], [], []
    paths = tracked_paths(root)
    directories = sorted({str(parent).replace("\\", "/") for rel in paths
                          for parent in Path(rel).parents if str(parent) != "."})
    for rel in paths:
        path = root / rel
        try:
            if path.is_symlink() or not path.is_file():
                raise ValueError("not a regular tracked file")
            data = path.read_bytes()
            kind, lines = extract(path)
            record = {"path": rel, "sha256": hashlib.sha256(data).hexdigest(),
                      "content_kind": kind, "lines_scanned": len(lines),
                      "semantic_review": "PENDING"}
            files.append(record)
            for number, line in enumerate([rel, *lines]):
                # The dictionary itself is scanned, but definitions of discouraged
                # terms are not instances of their use as project names.
                if rel == POLICY and number:
                    continue
                value = normalized(line)
                for entry, pattern in patterns:
                    if pattern.search(value):
                        findings.append({"path": rel, "line": number, "term": entry["term"],
                                         "preferred": entry["preferred"], "action": entry["action"]})
                for word, pattern in review:
                    if pattern.search(value):
                        findings.append({"path": rel, "line": number, "term": word,
                                         "action": "context-review"})
        except (OSError, ValueError, UnicodeError, ET.ParseError,
                subprocess.SubprocessError) as error:
            errors.append({"path": rel, "error": str(error)})
    for rel in paths + directories:
        if re.search(r"(?:^|/)pages\d+\.py$", rel):
            findings.append({"path": rel, "line": 0, "term": "numbered page module",
                             "preferred": "descriptive module name", "action": "avoid"})
    counts = {kind: sum(item["action"] == kind for item in findings)
              for kind in ("avoid", "review", "context-review")}
    return {"schema": 1, "commit": subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=root, text=True).strip(),
        "tracked_files": len(paths), "tracked_directories": directories,
        "scanned_files": len(files), "scanned_lines": sum(f["lines_scanned"] for f in files),
        "files": files, "findings": findings, "counts": counts, "errors": errors,
        "semantic_review_complete": False,
        "limitations": ["Automated line matching is not semantic or visual review.",
                        "PDF text extraction does not establish image-text coverage.",
                        "Line 0 refers to a path rather than file content."]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("build/terminology-audit.json"))
    parser.add_argument("--enforce", action="store_true",
                        help="fail on avoid-classified terms as well as incomplete extraction")
    args = parser.parse_args()
    report = scan(ROOT)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in ("commit", "tracked_files",
                     "scanned_files", "scanned_lines", "counts", "errors")}, indent=2))
    print("Semantic review is pending; automated scanning is not approval.")
    for finding in report["findings"]:
        if finding["action"] == "avoid":
            print(f"{finding['path']}:{finding['line']}: {finding['term']} -> {finding['preferred']}")
    return int(bool(report["errors"] or (args.enforce and report["counts"]["avoid"])))


if __name__ == "__main__":
    raise SystemExit(main())
