# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan and ZARC contributors
# SPDX-License-Identifier: MIT
"""Bind two returned lab captures to build-only manifests without approving them."""
import argparse
import csv
from datetime import datetime
import io
import json
from pathlib import Path
import re
import sys

from build_provenance_manifest import BOARDS, COMMIT, canonical, digest, need, text, unique
from native_replay import parse_output

HEX = re.compile(r"[0-9a-f]{64}")
RAW = ("uart.txt", "programmer.txt", "instrument.csv", "effort.txt")
LABELS = ("board_revision", "serial_alias", "operator_alias", "observer_alias", "fixture_ref",
          "instrument_ref", "calibration_ref", "port_effort_ref")
FORMAT = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:/-]{1,95}")


def obj(path, limit=1024 * 1024):
    result = json.loads(text(path, limit), object_pairs_hook=unique)
    need(type(result) is dict, "expected JSON object")
    return result


def emit(data):
    return json.dumps(data, sort_keys=True, indent=2, allow_nan=False)


def bound_builds(path):
    report = obj(path)
    source = report.get("source_commit")
    need(type(source) is str and COMMIT.fullmatch(source) is not None, "build source identity")
    need(report.get("schema") == 1 and report.get("scope") == "BUILD_ONLY" and
         report.get("physical_execution") == "NOT RUN" and report.get("release_admission") == "OPEN",
         "expected build-only provenance")
    builds = {}
    variants = report.get("variants")
    need(type(variants) is list and len(variants) == 2, "expected two manifested builds")
    for item in variants:
        body = item["manifest"]
        board = body["board"]
        need(board in BOARDS and board not in builds, "expected two distinct manifested boards")
        need(item["manifest_sha256"] == digest(canonical(body)), "provenance manifest digest mismatch")
        sha = body["image"]["sha256"]
        need(body.get("build_scope") == "BUILD_ONLY" and body.get("physical_execution") == "NOT RUN"
             and body.get("qualification_asserted") is False
             and body["source"]["commit"] == source and body["image"]["kind"] == "ELF_BUILD_OUTPUT"
             and type(sha) is str and HEX.fullmatch(sha) is not None
             and body["evidence_sha256"]["zephyr.elf"] == sha,
             "manifest scope, checkout or image mismatch")
        builds[board] = {"board": board, "source_commit": source, "expected_elf_sha256": sha,
                         "build_manifest_sha256": item["manifest_sha256"]}
    need(len({row["expected_elf_sha256"] for row in builds.values()}) == 2,
         "two distinct board images required")
    need(variants[0]["manifest"]["source"] == variants[1]["manifest"]["source"],
         "mixed target source or upstream inputs")
    return builds


def template(provenance):
    builds = bound_builds(provenance)
    rows = {board: {"schema": 1, **entry, "bench_status": "NOT RUN",
                    "standalone_bench_only": None, **dict.fromkeys(LABELS),
                    "started_utc": None, "programmed_input_sha256": None, "port_effort_minutes": None,
                    "timing_limit_us": None, "timing_limit_ref": None, "timing_uncertainty_us": None,
                    "raw_sha256": dict.fromkeys(RAW)} for board, entry in builds.items()}
    return {"schema": 1, "requirements": ["ZARC-PL-006", "ZARC-OUT-002"],
            "operator_report_templates": rows, "physical_execution": "NOT RUN",
            "qualification_asserted": False, "independent_review": "OPEN"}


def positive_int(n):
    return type(n) is int and 0 < n <= 10**9


def measurement(raw):
    rows = list(csv.reader(io.StringIO(raw), strict=True))
    need(2 <= len(rows) <= 10001 and rows[0] == ["sample_index", "step_us"], "instrument CSV schema")
    durations = []
    for i, row in enumerate(rows[1:]):
        need(len(row) == 2 and row[0] == str(i) and re.fullmatch(r"[1-9][0-9]{0,8}", row[1]),
             "instrument sample order or duration")
        durations.append(int(row[1]))
    return {"sample_count": len(durations), "observed_max_us": max(durations)}


def native_baseline(folder, source):
    summary = obj(folder / "comparison.json", 65536)
    need(summary.get("source_commit") == source and summary.get("comparison") == "exact logical frame match"
         and summary.get("qualification_asserted") is False, "native replay not bound to this exact build revision")
    return parse_output(text(folder / "native-stdout.txt", 65536))


def board_result(folder, entry, native):
    data = obj(folder / "report.json", 65536)
    fields = set(template_fields(entry))
    need(set(data) == fields and type(data["schema"]) is int and data["schema"] == 1, "bench report fields")
    need(all(data[key] == expected for key, expected in entry.items()), "bench report image or build identity")
    result = {"board": entry["board"], "status": data["bench_status"], "discrepancies": [],
              "logical_frames": "OPEN", "timing": "OPEN"}
    messages = result["discrepancies"]
    status = data["bench_status"]
    need(status in ("NOT RUN", "ABORTED", "CAPTURES RETURNED"), "unknown bench status")
    if status == "NOT RUN":
        messages.append("BENCH_NOT_RUN")
        return result
    need(data["standalone_bench_only"] is True, "standalone bench scope not declared")
    if status == "ABORTED":
        messages.append("BENCH_ABORTED_REVIEW_RAW_CAPTURE")
        return result
    need(all(type(data[key]) is str and FORMAT.fullmatch(data[key]) is not None for key in LABELS if key not in ("instrument_ref", "calibration_ref"))
         and data["operator_alias"] != data["observer_alias"], "bench labels or operator/observer conflict")
    need(type(data["started_utc"]) is str and re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", data["started_utc"]),
         "UTC run timestamp")
    datetime.fromisoformat(data["started_utc"][:-1] + "+00:00")
    need(data["programmed_input_sha256"] == entry["expected_elf_sha256"], "reported programmer input is a different image")
    need(type(data["port_effort_minutes"]) is int and 0 <= data["port_effort_minutes"] <= 100000,
         "port effort not recorded")
    checksums = data["raw_sha256"]
    need(type(checksums) is dict and set(checksums) == set(RAW), "raw capture inventory")
    retained = {}
    for name in RAW:
        try:
            if checksums[name] is None:
                raise ValueError(f"{name} not returned")
            raw = text(folder / name, 65536 if name == "uart.txt" else 1024 * 1024)
            # Hash the actual bytes rather than a newline-normalized text form.
            need(digest(raw.encode("utf-8")) == checksums[name], f"{name} digest differs")
            retained[name] = raw
        except (OSError, ValueError):
            messages.append(f"MISSING_OR_INVALID_RAW:{name}")
    if "programmer.txt" in retained:
        line = "ZARC_FLASH_INPUT_SHA256 " + entry["expected_elf_sha256"]
        markers = [row for row in retained["programmer.txt"].splitlines() if row.startswith("ZARC_FLASH_INPUT_SHA256 ")]
        if markers != [line]:
            messages.append("PROGRAMMER_INPUT_MARKER_MISMATCH")
    if "uart.txt" in retained:
        try:
            observed = parse_output(retained["uart.txt"])
            result["logical_frames"] = "MATCHED_ORACLE_AND_NATIVE" if observed == native else "DIFFERS_FROM_NATIVE"
        except (KeyError, ValueError) as error:
            result["logical_frames"] = "INVALID_CAPTURE"
            result["logical_detail"] = str(error)
        if result["logical_frames"] != "MATCHED_ORACLE_AND_NATIVE":
            messages.append("LOGICAL_FRAME_DISCREPANCY")
    if "instrument.csv" in retained:
        try:
            result["timing"] = numbers = measurement(retained["instrument.csv"])
            limit = data["timing_limit_us"]
            uncertainty = data["timing_uncertainty_us"]
            reference = data["timing_limit_ref"]
            need(positive_int(limit) and type(uncertainty) is int and 0 <= uncertainty <= 10**9
                 and type(reference) is str and FORMAT.fullmatch(reference)
                 and all(type(data[key]) is str and FORMAT.fullmatch(data[key])
                         for key in ("instrument_ref", "calibration_ref")),
                 "measurement references, declared limit or uncertainty missing")
            numbers.update({"declared_limit_us": limit, "declared_limit_ref": reference,
                            "reported_uncertainty_us": uncertainty})
            if numbers["observed_max_us"] + uncertainty > limit:
                messages.append("DECLARED_TIMING_LIMIT_EXCEEDED")
        except (ValueError, csv.Error):
            messages.append("TIMING_DATA_OR_DECLARED_LIMIT_INVALID")
    return result


def template_fields(entry):
    return {"schema", *entry, "bench_status", "standalone_bench_only", *LABELS, "started_utc",
            "programmed_input_sha256", "port_effort_minutes", "timing_limit_us", "timing_limit_ref",
            "timing_uncertainty_us", "raw_sha256"}


def assess(provenance, native_folder, captures):
    builds = bound_builds(provenance)
    native = native_baseline(native_folder, next(iter(builds.values()))["source_commit"])
    boards = []
    for board in BOARDS:
        try:
            item = board_result(captures / board, builds[board], native)
        except (KeyError, TypeError, OSError, ValueError) as error:
            item = {"board": board, "status": "UNVERIFIED_INTAKE",
                    "discrepancies": ["REPORT_MISSING_OR_INVALID"], "detail": str(error)}
        boards.append(item)
    return {"schema": 1, "source_commit": next(iter(builds.values()))["source_commit"],
            "intake": "DISCREPANCIES" if any(item["discrepancies"] for item in boards) else "REVIEW_REQUIRED",
            "boards": boards, "physical_execution": "OPERATOR_REPORTS_ONLY",
            "image_installation_identity": "NOT INDEPENDENTLY VERIFIED",
            "qualification_asserted": False, "independent_review": "OPEN",
            "out_002_remaining": ["selected host configurations", "measured resource evidence",
                                  "independent review and portability decision"],
            "pl_006_remaining": ["independent physical conformance", "additional ISA coverage"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    for mode in ("prepare", "check"):
        cmd = modes.add_parser(mode)
        cmd.add_argument("provenance", type=Path)
        if mode == "check":
            cmd.add_argument("native_comparison", type=Path)
            cmd.add_argument("captures", type=Path)
    args = parser.parse_args()
    try:
        report = (template(args.provenance) if args.mode == "prepare" else
                  assess(args.provenance, args.native_comparison, args.captures))
    except (KeyError, TypeError, OSError, ValueError) as error:
        parser.exit(2, f"portability intake refused: {error}\n")
    print(emit(report))
    return 1 if report.get("intake") == "DISCREPANCIES" else 0


if __name__ == "__main__":
    sys.exit(main())
