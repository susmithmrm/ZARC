# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Restore pinned public codec CI evidence without running or trusting artifact code."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET
import zipfile


LIMIT_ZIP = 65_536
LIMIT_MEMBER = 65_536
TOOL_FILES = {"binary.sha256", "CMakeCache.txt", "ctest.xml", "inventory.json"}
TRACE_FILES = {"trace.json"}
TOOL_RUN = "47129149028"
TOOL_CHECKOUT = "55444617e13cbed1b85b897ecc7b3b7fab06884c"
TRACE_CHECKOUT = "a0798ec0d029ac917812c4f93303f80c60cadff9"
PINS = {
    "tools-gcc": ("15733764228", TOOL_RUN, "0df43aef86b535f092338d5422a59021a5a9c3e446f947bdd76720c2f155e2a0"),
    "tools-clang": ("15734778485", TOOL_RUN, "88f4a986837e0219bbbac749c70d0d055fc4cbd2f5b2d445f2c4892c52d26415"),
    "trace": ("15750034954", "47152942864", "7ef8535c46b7bb2d5e65a65b98e5a78591386f1e99da4e74f87240de90158c6a"),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def members(payload, expected, allowed):
    require(0 < len(payload) <= LIMIT_ZIP and sha256(payload) == expected, "archive identity mismatch")
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        entries = archive.infolist()
        require(len(entries) == len(allowed) and {e.filename for e in entries} == allowed,
                "unexpected or duplicate archive member")
        require(all(0 < e.file_size <= LIMIT_MEMBER for e in entries), "archive member size")
        # No extractall: only exact known file names are returned as data.
        result = {entry.filename: archive.read(entry) for entry in entries}
    return result


def inspect_tools(name, files):
    data = json.loads(files["inventory.json"])
    require(data["schema"] == 1 and data["scope"] == "host-observation-codec-contract"
            and data["ci_run_id"] == TOOL_RUN and data["source_checkout"] == TOOL_CHECKOUT
            and data["ci_run_attempt"] == "1", "tool inventory provenance")
    require(data["qualification_asserted"] is False and data["independent_review"] == "OPEN"
            and data["confidence_classification"] == "OPEN", "unsupported tool assessment claim")
    require(sha256(files["CMakeCache.txt"]) == data["cache_sha256"], "configuration identity mismatch")
    cache = files["CMakeCache.txt"].decode("utf-8")
    configured = re.findall(r"^CMAKE_C_COMPILER:[A-Z]+=(.+)$", cache, flags=re.MULTILINE)
    compiler = data["tools"]["compiler"]
    require(configured == [compiler["invoked_path"]]
            and name.removeprefix("tools-") in compiler["version_banner"].lower(), "compiler closure mismatch")
    binary = re.fullmatch(r"([a-f0-9]{64})  build/codec-confidence/zarc_codec_tests\n",
                          files["binary.sha256"].decode("ascii"))
    require(binary is not None, "published binary record mismatch")
    ctest = ET.fromstring(files["ctest.xml"])
    testcases = ctest.findall("testcase")
    require(ctest.tag == "testsuite" and ctest.get("tests") == "1"
            and ctest.get("failures") == ctest.get("skipped") == ctest.get("disabled") == "0"
            and len(testcases) == 1 and testcases[0].get("name") == "observation_codec_contract"
            and testcases[0].get("status") == "run"
            and not any(child.tag in {"failure", "error", "skipped"} for child in testcases[0]),
            "successful codec test record missing")
    return {"checkout": TOOL_CHECKOUT, "tested_binary_sha256": binary[1],
            "compiler": compiler["version_banner"], "compiler_sha256": compiler["sha256"],
            "restored_case": testcases[0].get("name")}


def inspect_trace(files):
    trace = json.loads(files["trace.json"])
    require(trace["checkout"] == TRACE_CHECKOUT and trace["scope"] == "host-synthetic-codec-only"
            and trace["approval"] == "OPEN", "trace provenance")
    tests = trace["fixture_to_requirement"]
    require(set(tests) == {f"OCF-0{i}" for i in range(1, 5)}
            and all(value["executed"] is True for value in tests.values()), "executed trace cases missing")
    required = trace["requirement_to_fixture"]
    require(set(required) == {"ZARC-CON-023", "ZARC-CON-031"}
            and all(set(value["fixture_cases"]) == {case for case, record in tests.items() if key in record["requirements"]}
                    for key, value in required.items()), "trace directions do not agree")
    return {"checkout": TRACE_CHECKOUT, "cases": sorted(tests),
            "tested_binary_sha256": trace["executable_sha256"]}


def inspect(name, payload):
    artifact, run, pin = PINS[name]
    allowed = TRACE_FILES if name == "trace" else TOOL_FILES
    contents = members(payload, pin, allowed)
    details = inspect_trace(contents) if name == "trace" else inspect_tools(name, contents)
    return contents, {"artifact_id": artifact, "run_id": run, "archive_sha256": pin,
                      "members": {path: sha256(value) for path, value in contents.items()}, **details}


def restore(source, dest):
    archives = {}
    records = {}
    for name in PINS:
        with (source / f"{name}.zip").open("rb") as f:
            payload = f.read(LIMIT_ZIP + 1)
        contents, records[name] = inspect(name, payload)
        archives[name] = (payload, contents)
    dest.mkdir()
    for name, (payload, contents) in archives.items():
        (dest / f"{name}.zip").write_bytes(payload)
        restored = dest / name
        restored.mkdir()
        for path, content in contents.items():
            (restored / path).write_bytes(content)
        actual = {path.name: sha256(path.read_bytes()) for path in restored.iterdir()}
        require(actual == records[name]["members"], "restored directory verification failed")
        require(sha256((dest / f"{name}.zip").read_bytes()) == records[name]["archive_sha256"],
                "restored archive verification failed")
    summary = {"schema": 1, "exercise": "AUTOMATED_EVIDENCE_DIRECTORY_RESTORATION",
               "records": records, "tool_source_equals_trace_source": False,
               "binary_restored": False, "independent_restoration": "OPEN", "assessment": "OPEN"}
    (dest / "restoration.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive_directory", type=Path)
    parser.add_argument("new_evidence_directory", type=Path)
    args = parser.parse_args()
    try:
        restore(args.archive_directory, args.new_evidence_directory)
    except (OSError, ValueError, KeyError, zipfile.BadZipFile, ET.ParseError) as error:
        parser.exit(2, f"codec evidence refused: {error}\n")


if __name__ == "__main__":
    main()
