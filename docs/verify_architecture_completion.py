# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Susmith Manalil Radhakrishnan
"""Validate detailed architecture coverage without admitting a configuration."""
import argparse
import csv
import json
import re
import subprocess
from pathlib import Path, PurePosixPath

from verify_baseline import validate_canonical_identity, validate_live_trace_row

ROOT = Path(__file__).resolve().parents[1]
DETAIL = ROOT / "docs/detailed-design"
REAL = ROOT / "docs/realization"
ARCH = ROOT / "docs/architecture"
INSPECTION_DATE = "2026-11-29"
SOURCE_COMMIT = "0fde5ffbd35000ed9e1688b465a5f30c4bfbbbfd"
TARGET_COMMIT = "c626d6872cf9edd943d9773187aef43c2e960ac3"
PROBE_OVERLAY_PATH = "platform/zephyr/architecture-probe/src/main.c"
PROBE_OVERLAY_PURPOSE = "Isolated ZTEST experiment; excluded from the retained runtime and product implementation."
SOURCE_SUCCESSOR_PURPOSE = "Reviewed source successor; exact current blob is pinned; remains candidate evidence and does not change requirement acceptance."
SOURCE_SUCCESSOR_BLOBS = {
    "apps/controller_lab_pc.c": ("e4abadfeb454092943333695c7a5b1e24e31aab0", "b619467c79e60145462713ab9399ba5d4536029d"),
    "platform/zephyr/runtime/src/main.c": ("1103ad4892cdf5a1068bae6f9e1232a511a31a80", "e36e9c50466766fb88e675f429beae624da5d3b1"),
    "platform/zephyr/runtime/src/maintenance_fixture.c": ("efeeef900ee88ffa0927674e819c4e7c1fa62065", "6ebb31fcecc3b689fc7d63df51d90c3d39f5245f"),
    "platform/zephyr/runtime/src/provider_fixture.c": ("72bb770e4aebe9a32eca7d031fb25c58f94f0e6e", "44dcd9cd8ac89d62b282b8fcd0f8057f572dafc6"),
    "platform/zephyr/runtime/src/provider_fixture.h": ("ca86867669cba495872bb8aa1b2e17be28e609b2", "1b7bfde11cfcb964489043e6117a1841c2f463d3"),
}
SDK_ADDITION_PURPOSE = "Isolated read-only SDK example; excluded from retained runtime and historical product source observation."
SDK_ADDITION_PATHS = {
    "apps/sdk-template/README.md",
    "apps/sdk-template/selftest.c",
    "apps/sdk-template/service.c",
    "apps/sdk-template/service.h",
    "apps/sdk-template/virtual_provider.c",
    "platform/zephyr/sdk-template/CMakeLists.txt",
    "platform/zephyr/sdk-template/prj.conf",
    "platform/zephyr/sdk-template/testcase.yaml",
}
# Exact, metadata-only changes to four historical target manifests. The old
# source and carry-forward identities remain immutable; all other source bytes
# are still checked against the reviewed snapshots.
TARGET_MAINTAINER_METADATA = {
    "config/targets/native-sim-companion.json": ("a1e3527268494461d27460670a7d6f611da1f42f", "bf4d67911101818a67a9bd586fc32fec9cfbc1b0"),
    "config/targets/native-sim-edge.json": ("f99d7bae3b3eb54dd7411f07bd076fe1693a7974", "f28a017d50b4b32e1ce727dca7870ea33655a87e"),
    "config/targets/native-sim-integrated.json": ("ec2c7368ba5fb73cf72534345386b59467c2c810", "de43038481df0894d05d1e537e5d79c1f3c5c110"),
    "config/targets/native-sim-zonal.json": ("214e638b6e0c1871c5733aa4cd4a5b7aea0413eb", "59c54587a82d7da2d1b26ba44de8ef81a528980d"),
}

# D05 candidate correction: exact successor source identity, not a rewrite
# of the historical source or observed API record. Wire ABI is unchanged.
D05_SOURCE_PATH = "src/runtime_wire.c"
D05_BASELINE_BLOB = "19533e1f75bea4df6c918c1af6d4d3493be6c7d0"
D05_INTERMEDIATE_BLOB = "ae1e9afcdf2294ce18e615d3be8e61597d9b988c"
# D05 and RF02 are the two exact successor changes to this source.
D05_CURRENT_BLOB = "965c69b294a83d1459a917f0c2cb63e18c4be495"
RF02_TEST_PATH = "tests/runtime_wire_tests.c"
RF02_TEST_BASELINE_BLOB = "be038752801cc66a1233efdbc52357ee2ab9e1a5"
RF02_TEST_CURRENT_BLOB = "788918ec83812a6f390cd4370a9f36ce638596d7"

# Current direct cache test is reviewed separately; historical test identity
# and the historical API observation remain immutable.
CACHE_INVALIDATION_TEST_PATH = "tests/connect_tests.c"
CACHE_INVALIDATION_BASELINE_BLOB = "104244688dd926a400b223d40b87e4eb7f96688f"
CACHE_INVALIDATION_CURRENT_BLOB = "3bb7aa3ae880c4aae858a4bdefba332248326cbc"

# RF08 successor source: preserve same-identity cache watermarks even invalid.
RF08_SOURCE_PATH = "src/connect.c"
RF08_BASELINE_BLOB = "f658a517c445df9ae0897b2e077a37aba4fd7c59"
RF08_CURRENT_BLOB = "a3984b1cd2f79df98dab35780326a78d62f4300f"

# RF06 startup successor, historical identities remain unchanged.
RF06_SOURCE_PATH = "src/runtime.c"
RF06_BASELINE_BLOB = "a305138e05e2ffffbca7fcc6f2d08edbd77827de"
RF06_CURRENT_BLOB = "62f9f19576c94780d6fde0ce1277e72c5b77c084"
RF06_TEST_PATH = "tests/runtime_extension_tests.c"
RF06_TEST_BASELINE_BLOB = "dc0bf855c9f74bac44892dc03b92413e043cc2ba"
RF06_TEST_CURRENT_BLOB = "7c63937133df66fe85acc6dbbcedcdd88c11c2cc"

# RF09 policy regression adds evidence without changing the historical journal ABI.
RF09_TEST_PATH = "tests/diag_store_tests.c"
RF09_TEST_BASELINE_BLOB = "e7c2141490bb6944770a2e59fde855e192cac4d1"
RF09_TEST_CURRENT_BLOB = "25c781c3c820dae056096573a5a6edc4f79d23ba"

# RF13 preserves public signatures and historical source/test evidence.
RF13_SOURCE_PATH = "src/observations.c"
RF13_BASELINE_BLOB = "bda7e0a12f2f6955172adbf71f9be836f3ac7719"
RF13_CURRENT_BLOB = "63223ec9aa5033f02ce3fda5360658a1b8d8c580"
RF13_TEST_PATH = "tests/observation_tests.c"
RF13_TEST_BASELINE_BLOB = "6aef10013ef1318ebc0e7b65f1bef8b9a8b43e50"
RF13_TEST_CURRENT_BLOB = "151f02cfd084a001939d33f31d6d5d6d045b960b"

# D02 narrow quiesce idempotence correction; exact historical and live pins.
D02_SOURCE_PATH = "src/composition.c"
D02_BASELINE_BLOB = "e6bf6f95f6dc4ddf72be28f8e77a1615aa49eb44"
D02_CURRENT_BLOB = "6aa30c0121c9ff892cf4365b6184534c40faa284"
D02_TEST_PATH = "tests/composition_tests.c"
D02_TEST_BASELINE_BLOB = "3872f20fcf302c69dd1509047d207ee6d5983bf4"
D02_TEST_CURRENT_BLOB = "7d3afda6ce5e416b3e9c52acd50cd55dd5ba854e"

# D11 simulated configuration interruption regression only.
D11_TEST_PATH = "tests/config_migration_tests.c"
D11_TEST_BASELINE_BLOB = "3c6e621712ca3e200eebb2275771ea2cfae3443e"
D11_TEST_CURRENT_BLOB = "f1cb69f194180812197532726b4ad3a02a2ff70f"
RUNTIME_TEST_PATH = "tests/runtime_tests.c"
RUNTIME_TEST_BASELINE_BLOB = "b1ae8d8ccc8fa30a98600bb40c1821f270d778bb"
RUNTIME_TEST_CURRENT_BLOB = "862febc348485d743014bea91f0bab80f5e96f10"

EXPECTED_GATES = {
    "A01": "OPEN", "A02": "BLOCKED", "A03": "BLOCKED", "A04": "BLOCKED",
    "A05": "BLOCKED", "A06": "OPEN", "A07": "OPEN",
}
EXPECTED_TAGS = {
    "requirements-v1.0.0": "f0ba658a7eab25bd46f705deddf9e4dcb538dbbd",
    "architecture-v1.0.0": "0a43c27152f935461a81a45b8d492e35f2b7057c",
}
EVIDENCE_CLASSES = (
    "OBSERVED_IMPLEMENTATION", "PROPOSED_DESIGN", "APPROVED_ALLOCATION", "OPEN_EXTERNAL",
)
REFERENCE_PATTERNS = tuple([f"P{i:02d}" for i in range(1, 10)] +
                           [f"R{i:02d}" for i in range(1, 10)])
COMPONENT_IDS = {f"C{i:02d}" for i in range(1, 29)}
INTERFACE_IDS = {f"I{i:02d}" for i in range(1, 19)}
PACKAGE_IDS = {f"WP{i:02d}" for i in range(1, 7)}
DELTA_IDS = {f"D{i:02d}" for i in range(1, 16)}
FINDING_IDS = {f"RF{i:02d}" for i in range(1, 15)}
API_EVIDENCE_CLASSES = {
    "OBSERVED_SOURCE", "GIT_BLOB_IDENTITY", "CANDIDATE_TEST_REFERENCE", "PROPOSED_DESIGN_CONTEXT",
}
API_RETURN_TYPES = {
    "bool", "void", "zarc_advisory_result", "zarc_cancel_status", "zarc_composition_status",
    "zarc_config_status", "zarc_conn_status", "zarc_diag_result", "zarc_event_status", "zarc_status",
    "zarc_stream_status", "zarc_update_status",
}
EXPECTED_DOCUMENTS = {
    "WP01": ("docs/detailed-design/WP01-COMPOSITION.md", "DETAILED_DESIGN", "DETAILED_DESIGN_FOR_REVIEW"),
    "WP02-EVIDENCE": ("docs/detailed-design/WP02-EXECUTION-REVIEW.md", "OBSERVED_EVIDENCE_REVIEW", "EVIDENCE_REVIEW_NOT_ADMISSION"),
    "WP02": ("docs/detailed-design/WP02-LOCAL-AUTHORITY.md", "DETAILED_DESIGN", "DETAILED_DESIGN_FOR_REVIEW"),
    "WP03": ("docs/detailed-design/WP03-OBSERVABILITY-SERVICES.md", "DETAILED_DESIGN", "DETAILED_DESIGN_FOR_REVIEW"),
    "WP04": ("docs/detailed-design/WP04-CONNECTIVITY-HOST.md", "DETAILED_DESIGN", "DETAILED_DESIGN_FOR_REVIEW"),
    "WP05": ("docs/detailed-design/WP05-DEPLOYMENT-ADVISORY.md", "DETAILED_DESIGN", "DETAILED_DESIGN_FOR_REVIEW"),
    "WP06": ("docs/detailed-design/WP06-ASSURANCE-ADOPTION.md", "DETAILED_DESIGN", "DETAILED_DESIGN_FOR_REVIEW"),
    "API-MD": ("docs/detailed-design/OBSERVED-API-BASELINE.md", "OBSERVED_API_CONTRACT", "OBSERVED_IMPLEMENTATION_NOT_APPROVED_ABI"),
    "API-JSON": ("docs/detailed-design/observed-api-baseline.json", "OBSERVED_API_CONTRACT_DATA", "OBSERVED_IMPLEMENTATION_NOT_APPROVED_ABI"),
    "COMPLETION": ("docs/detailed-design/ARCHITECTURE-COMPLETION.md", "INTEGRATED_ARCHITECTURE_RECORD", "COMPLETE_FOR_REVIEW_NOT_ADMISSION"),
}
EXPECTED_PACKAGE_COMPONENTS = {
    "WP01": ["C01"],
    "WP02": ["C02", "C03", "C04", "C05", "C06"],
    "WP03": ["C07", "C08", "C09", "C10", "C11"],
    "WP04": ["C12", "C13", "C14", "C16", "C17", "C18"],
    "WP05": ["C15", "C19"],
    "WP06": ["C20", "C21", "C22", "C23", "C24", "C25", "C26", "C27", "C28"],
}
EXPECTED_INTERFACE_ALLOCATION = {
    "I01": ("WP04", ["WP02", "WP03", "WP06"]),
    "I02": ("WP03", ["WP02", "WP06"]),
    "I03": ("WP03", ["WP02", "WP04", "WP05", "WP06"]),
    "I04": ("WP01", ["WP02", "WP06"]),
    "I05": ("WP02", ["WP03", "WP05"]),
    "I06": ("WP02", ["WP03"]),
    "I07": ("WP03", ["WP05"]),
    "I08": ("WP04", ["WP03"]),
    "I09": ("WP04", ["WP03"]),
    "I10": ("WP04", ["WP03"]),
    "I11": ("WP01", ["WP02", "WP03", "WP04", "WP05", "WP06"]),
    "I12": ("WP06", ["WP03", "WP04"]),
    "I13": ("WP05", ["WP06"]),
    "I14": ("WP04", ["WP02", "WP03", "WP05"]),
    "I15": ("WP05", ["WP02"]),
    "I16": ("WP06", ["WP05"]),
    "I17": ("WP01", ["WP03", "WP04", "WP06"]),
    "I18": ("WP06", ["WP02", "WP04", "WP05"]),
}
SYMBOL_FIELDS = {
    "name", "declaration", "return_type", "source_unit", "summary", "preconditions", "outputs",
    "state_effects", "error_semantics", "caller_context", "reentrancy", "ownership_lifetime",
    "capacity_or_time_contract", "evidence_class", "header_ref", "source_ref", "tests",
}
SYMBOL_OPTIONAL_FIELDS = {"verification_gap"}
CONTRACT_FIELDS = (
    "summary", "preconditions", "outputs", "state_effects", "error_semantics", "caller_context",
    "reentrancy", "ownership_lifetime", "capacity_or_time_contract",
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def expect_keys(value, required, optional=(), context="record"):
    require(isinstance(value, dict), context + " must be an object")
    required = set(required)
    optional = set(optional)
    missing = required - set(value)
    unknown = set(value) - required - optional
    require(not missing, context + " missing fields: " + ", ".join(sorted(missing)))
    require(not unknown, context + " unknown fields: " + ", ".join(sorted(unknown)))


def expect_string(value, context):
    require(isinstance(value, str) and value.strip(), context + " must be a nonempty string")


def expect_bool(value, context):
    require(type(value) is bool, context + " must be boolean")


def expect_int(value, context, minimum=0):
    require(type(value) is int and value >= minimum, context + " must be an integer")


def expect_string_list(value, context, nonempty=False):
    require(isinstance(value, list) and all(isinstance(item, str) and item for item in value),
            context + " must be a string list")
    require(len(value) == len(set(value)), context + " contains duplicates")
    if nonempty:
        require(bool(value), context + " must not be empty")


def load_json(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, "duplicate JSON field: " + key)
            result[key] = value
        return result

    def nonfinite(value):
        raise ValueError("nonfinite JSON number: " + value)

    try:
        return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique,
                          parse_constant=nonfinite)
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        raise ValueError("invalid JSON: " + str(path)) from error


def load_csv(path, key, expected_fields):
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        require(reader.fieldnames == expected_fields, "CSV schema: " + str(path))
        rows = list(reader)
    require(all(None not in row and None not in row.values() for row in rows), "CSV row width: " + str(path))
    result = {row[key]: row for row in rows}
    require(len(result) == len(rows), "duplicate CSV key: " + str(path))
    return result


def safe_path(root, relative):
    require(isinstance(relative, str) and relative and "\\" not in relative,
            "path must be a repository-relative POSIX string: " + repr(relative))
    pure = PurePosixPath(relative)
    require(not pure.is_absolute() and ".." not in pure.parts and pure.as_posix() == relative,
            "path escapes repository: " + relative)
    resolved_root = root.resolve()
    path = (resolved_root / pure).resolve()
    require(path.is_relative_to(resolved_root), "path escapes repository: " + relative)
    require(path.is_file(), "missing file: " + relative)
    return path


def git(root, *arguments):
    return subprocess.check_output(
        ["git", "-C", str(root), *arguments], text=True, stderr=subprocess.PIPE,
    ).strip()


def git_bytes(root, *arguments):
    return subprocess.check_output(["git", "-C", str(root), *arguments], stderr=subprocess.PIPE)


def validate_commit(root, commit):
    require(isinstance(commit, str) and re.fullmatch(r"[0-9a-f]{40}", commit), "invalid commit identity")
    try:
        resolved = git(root, "rev-parse", "--verify", commit + "^{commit}")
    except subprocess.CalledProcessError as error:
        raise ValueError("source commit missing: " + commit) from error
    require(resolved == commit, "source commit missing: " + commit)
    return commit


def blob(root, path):
    return git(root, "hash-object", "--path=" + path, str(safe_path(root, path)))


def historical_blob(root, commit, path):
    safe_path(root, path)
    validate_commit(root, commit)
    try:
        data = git_bytes(root, "cat-file", "blob", commit + ":" + path)
    except subprocess.CalledProcessError as error:
        raise ValueError("historical file missing: " + commit + ":" + path) from error
    return subprocess.check_output(
        ["git", "-C", str(root), "hash-object", "--path=" + path, "--stdin"], input=data,
    ).decode("ascii").strip()


def c_tokens(text):
    tokens = []
    index = 0
    line = 1
    line_start = True
    size = len(text)
    multi = ("...", "->", "++", "--", "<<", ">>", "<=", ">=", "==", "!=", "&&", "||",
             "+=", "-=", "*=", "/=", "%=", "&=", "|=", "^=", "##")
    while index < size:
        char = text[index]
        if char in " \t\r\v\f":
            index += 1
            continue
        if char == "\n":
            line += 1
            index += 1
            line_start = True
            continue
        if text.startswith("//", index):
            end = text.find("\n", index + 2)
            index = size if end < 0 else end
            continue
        if text.startswith("/*", index):
            end = text.find("*/", index + 2)
            require(end >= 0, "unterminated C comment")
            segment = text[index:end + 2]
            line += segment.count("\n")
            if "\n" in segment:
                line_start = segment.rfind("\n") == len(segment) - 1
            index = end + 2
            continue
        if char == "#" and line_start:
            while index < size:
                end = text.find("\n", index)
                if end < 0:
                    index = size
                    break
                continued = text[index:end].endswith("\\")
                index = end + 1
                line += 1
                line_start = True
                if not continued:
                    break
            continue
        line_start = False
        start = index
        start_line = line
        if char.isalpha() or char == "_":
            index += 1
            while index < size and (text[index].isalnum() or text[index] == "_"):
                index += 1
        elif char in "\"'":
            quote = char
            index += 1
            while index < size:
                if text[index] == "\\":
                    index += 2
                    continue
                if text[index] == quote:
                    index += 1
                    break
                if text[index] == "\n":
                    line += 1
                index += 1
            else:
                raise ValueError("unterminated C literal")
        elif char.isdigit():
            index += 1
            while index < size and (text[index].isalnum() or text[index] in "._"):
                index += 1
        else:
            operator = next((item for item in multi if text.startswith(item, index)), None)
            index += len(operator) if operator else 1
        tokens.append((text[start:index], start_line))
    return tokens


def matching_token(tokens, start, opening="(", closing=")"):
    require(tokens[start][0] == opening, "internal C parser error")
    depth = 0
    for index in range(start, len(tokens)):
        value = tokens[index][0]
        if value == opening:
            depth += 1
        elif value == closing:
            depth -= 1
            if depth == 0:
                return index
    raise ValueError("unbalanced C declaration")


def public_declarations(path):
    tokens = c_tokens(path.read_text(encoding="utf-8"))
    result = {}
    for index in range(1, len(tokens) - 1):
        name, line = tokens[index]
        if not re.fullmatch(r"zarc_[A-Za-z0-9_]+", name) or tokens[index + 1][0] != "(":
            continue
        return_type = tokens[index - 1][0]
        if return_type not in API_RETURN_TYPES:
            continue
        close = matching_token(tokens, index + 1)
        if close + 1 >= len(tokens) or tokens[close + 1][0] != ";":
            continue
        declaration = tuple(value for value, _line in tokens[index - 1:close + 2])
        require(name not in result, "duplicate public declaration: " + name)
        result[name] = {
            "tokens": declaration, "return_type": return_type, "line": tokens[index - 1][1],
        }
    return result


def source_definitions(path):
    tokens = c_tokens(path.read_text(encoding="utf-8"))
    result = {}
    for index in range(1, len(tokens) - 1):
        name, line = tokens[index]
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name) or tokens[index + 1][0] != "(":
            continue
        return_type = tokens[index - 1][0]
        if return_type not in API_RETURN_TYPES:
            continue
        close = matching_token(tokens, index + 1)
        cursor = close + 1
        while cursor < len(tokens) and tokens[cursor][0] not in {";", "{"}:
            cursor += 1
        if cursor >= len(tokens) or tokens[cursor][0] != "{":
            continue
        body_end = matching_token(tokens, cursor, "{", "}")
        calls = {
            tokens[position][0]
            for position in range(cursor + 1, body_end)
            if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", tokens[position][0])
            and position + 1 < body_end and tokens[position + 1][0] == "("
        }
        require(name not in result, "duplicate C function definition: " + name + " in " + str(path))
        result[name] = {
            "tokens": tuple(value for value, _line in tokens[index - 1:close + 1]),
            "return_type": return_type, "line": tokens[index - 1][1], "calls": calls,
        }
    return result


def normalize_declaration(value):
    return tuple(token for token, _line in c_tokens(value))


def signature_shape(tokens):
    require(len(tokens) >= 4 and tokens[2] == "(" and tokens[-1] == ")", "invalid C signature")
    parameters = []
    current = []
    depth = 0
    for token in tokens[3:-1]:
        if token == "," and depth == 0:
            parameters.append(current)
            current = []
            continue
        if token == "(":
            depth += 1
        elif token == ")":
            depth -= 1
        current.append(token)
    if current or tokens[3:-1]:
        parameters.append(current)
    type_words = {"void", "const", "volatile", "restrict", "unsigned", "signed", "short", "long",
                  "int", "char", "float", "double", "struct", "union", "enum", "bool", "size_t"}
    shapes = []
    for parameter in parameters:
        if parameter and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", parameter[-1]):
            name = parameter[-1]
            is_type = name in type_words or name.startswith(("zarc_", "uint", "int"))
            if not is_type:
                parameter = parameter[:-1]
        shapes.append(tuple(parameter))
    return tokens[0], tokens[1], tuple(shapes)


def visible_markdown(text):
    lines = []
    fence = None
    for line in text.splitlines():
        match = re.match(r"^\s*(`{3,}|~{3,})", line)
        if match:
            marker = match.group(1)[0]
            if fence is None:
                fence = marker
            elif fence == marker:
                fence = None
            continue
        if fence is None:
            lines.append(line)
    text = "\n".join(lines)
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)


def validate_package_document(text, requirement_ids, interface_ids, supporting_interface_ids=()):
    text = visible_markdown(text)
    declared_requirements = set(re.findall(r"\bZARC-[A-Z]+-\d{3}\b", text))
    missing_requirements = set(requirement_ids) - declared_requirements
    require(not missing_requirements,
            "package document requirement coverage: " + ", ".join(sorted(missing_requirements)))
    declared_interfaces = set(re.findall(r"\bI\d{2}\b", text))
    require(declared_interfaces <= INTERFACE_IDS,
            "package document unknown interface: " + ", ".join(sorted(declared_interfaces - INTERFACE_IDS)))
    expected_interfaces = set(interface_ids) | set(supporting_interface_ids)
    require(declared_interfaces == expected_interfaces,
            "package document interface set differs: " + ", ".join(sorted(declared_interfaces ^ expected_interfaces)))
    for evidence_class in EVIDENCE_CLASSES:
        require(evidence_class in text, "package document evidence class: " + evidence_class)
    return len(declared_requirements & set(requirement_ids)), len(set(interface_ids))


def validate_reference_patterns(text):
    text = visible_markdown(text)
    declared = set(re.findall(r"\b[PR]\d{2}\b", text))
    require(declared <= set(REFERENCE_PATTERNS),
            "unknown reference pattern: " + ", ".join(sorted(declared - set(REFERENCE_PATTERNS))))
    missing = set(REFERENCE_PATTERNS) - declared
    require(not missing, "reference pattern coverage: " + ", ".join(sorted(missing)))
    return len(declared)


def validate_catalog(root, catalog, requirement_ids):
    expect_keys(catalog, {"schema", "baseline", "source_inspection_commit", "status", "note", "components"},
                context="component catalog")
    require(catalog["schema"] == 1 and catalog["baseline"] == "requirements-v1.0.0",
            "component catalog identity")
    require(catalog["status"] == "PROPOSED_FOR_REVIEW", "component catalog status")
    expect_string(catalog["note"], "component catalog note")
    validate_commit(root, catalog["source_inspection_commit"])
    components = catalog["components"]
    require(isinstance(components, list), "component list")
    by_id = {}
    for component in components:
        expect_keys(component, {"id", "name", "placement", "requirements", "candidate_paths", "responsibility",
                                "interfaces", "verification_design", "status", "design_review"},
                    context="component " + str(component.get("id")))
        cid = component["id"]
        require(cid in COMPONENT_IDS and cid not in by_id, "unknown or duplicate component: " + str(cid))
        by_id[cid] = component
        for field in ("name", "placement", "responsibility", "verification_design"):
            expect_string(component[field], cid + " " + field)
        expect_string_list(component["requirements"], cid + " requirements", nonempty=True)
        expect_string_list(component["candidate_paths"], cid + " candidate paths", nonempty=True)
        expect_string_list(component["interfaces"], cid + " interfaces", nonempty=True)
        require(set(component["requirements"]) <= requirement_ids, cid + " unknown requirement")
        require(set(component["interfaces"]) <= INTERFACE_IDS, cid + " unknown interface")
        require(component["status"] == "PROPOSED_FOR_REVIEW", cid + " status")
        for path in component["candidate_paths"]:
            safe_path(root, path)
        reviews = component["design_review"]
        require(isinstance(reviews, list), cid + " design review")
        review_requirements = [review.get("requirement") for review in reviews]
        require(len(review_requirements) == len(set(review_requirements)) and
                set(review_requirements) == set(component["requirements"]), cid + " design review coverage")
        for review in reviews:
            expect_keys(review, {"requirement", "realization", "disposition", "scope_proposal",
                                 "portfolio_nonwaivable", "additional_scope_proposals", "scope_resolution",
                                 "verification_reference"}, context=cid + " design review")
            expect_string(review["realization"], cid + " realization")
            expect_string(review["scope_resolution"], cid + " scope resolution")
            expect_bool(review["portfolio_nonwaivable"], cid + " portfolio_nonwaivable")
            expect_string_list(review["additional_scope_proposals"], cid + " additional scopes")
            require(review["disposition"] == "OPEN_REVIEW_AND_EVIDENCE", cid + " review disposition")
            reference = review["verification_reference"]
            expect_keys(reference, {"id", "method", "gate", "status", "acceptance_source"},
                        context=cid + " verification reference")
            for field in ("id", "method", "gate", "acceptance_source"):
                expect_string(reference[field], cid + " verification " + field)
            require(reference["status"] == "NOT RUN", cid + " verification status")
    require(set(by_id) == COMPONENT_IDS, "component set")
    allocated = [rid for component in components for rid in component["requirements"]]
    require(len(allocated) == len(set(allocated)) and set(allocated) == requirement_ids,
            "catalog requirement allocation")
    return by_id


def validate_interface_catalog(root, interface_catalog, components):
    expect_keys(interface_catalog, {"schema", "status", "interfaces"}, context="interface catalog")
    require(interface_catalog["schema"] == 1 and interface_catalog["status"] == "PROPOSED_FOR_REVIEW",
            "interface catalog identity")
    interfaces = interface_catalog["interfaces"]
    require(isinstance(interfaces, list), "interface list")
    by_id = {}
    for interface in interfaces:
        expect_keys(interface, {"id", "name", "authority", "participants", "data", "execution", "failure",
                                "verification", "version"}, context="interface " + str(interface.get("id")))
        iid = interface["id"]
        require(iid in INTERFACE_IDS and iid not in by_id, "unknown or duplicate interface: " + str(iid))
        by_id[iid] = interface
        for field in ("name", "authority", "data", "execution", "failure", "verification", "version"):
            expect_string(interface[field], iid + " " + field)
        expect_string_list(interface["participants"], iid + " participants", nonempty=True)
        require(set(interface["participants"]) <= COMPONENT_IDS, iid + " unknown participant")
    require(set(by_id) == INTERFACE_IDS, "interface set")
    for cid, component in components.items():
        require(set(component["interfaces"]) <= INTERFACE_IDS, cid + " unknown interface")
        for iid in component["interfaces"]:
            require(cid in by_id[iid]["participants"], cid + " absent from interface participants: " + iid)
    return by_id


def validate_controlled_models(root, requirement_ids):
    baseline = json.loads(git(root, "show", "requirements-v1.0.0:docs/architecture/BASELINE.json"))
    expect_keys(baseline, {"schema", "baseline", "version", "release_type", "decision", "approval_scope",
                           "author", "date", "canonical_register", "requirements", "acceptance_not_run",
                           "initial_open_trace", "applicability_expressions", "diagrams", "controlled_files",
                           "initial_snapshot", "external_admission"}, context="requirements baseline")
    require(baseline["schema"] == 1 and baseline["baseline"] == "requirements-v1.0.0" and
            baseline["version"] == "1.0.0", "requirements baseline identity")
    require(baseline["requirements"] == baseline["acceptance_not_run"] == baseline["initial_open_trace"] == 267,
            "requirements baseline counts")
    require(baseline["applicability_expressions"] == 101 and baseline["diagrams"] == 26,
            "requirements baseline expression/diagram counts")
    require(baseline["external_admission"] == "OPEN", "requirements baseline admission")
    for field in ("controlled_files", "initial_snapshot"):
        expect_string_list([item.get("path") for item in baseline[field]], "baseline " + field, nonempty=True)
        for item in baseline[field]:
            expect_keys(item, {"path", "git_blob_sha"}, context="baseline controlled file")
            safe_path(root, item["path"])
            require(re.fullmatch(r"[0-9a-f]{40}", item["git_blob_sha"]), "baseline blob identity")

    reference = load_json(root / "docs/realization/reference-design.json")
    expect_keys(reference, {"schema", "baseline", "status", "configuration_analysis", "first_slice",
                            "implementation_order", "implementation_order_basis", "lifecycle_model",
                            "profile_realization", "deployment_policy_model", "cross_profile_ports",
                            "retained_source_review"}, context="reference design")
    require(reference["schema"] == 1 and reference["baseline"] == "requirements-v1.0.0" and
            reference["status"] == "DESIGN_PROPOSAL_NOT_ADMISSION", "reference design identity")
    profiles = reference["profile_realization"]
    require(isinstance(profiles, list) and len(profiles) == 4, "reference profiles")
    require({item.get("profile") for item in profiles} == {"companion", "edge", "zonal", "integrated"},
            "reference profile set")
    ports = reference["cross_profile_ports"]
    require(isinstance(ports, list) and len(ports) == 9 and
            {item.get("id") for item in ports} == set(REFERENCE_PATTERNS[9:]), "reference port set")
    require(len(reference["configuration_analysis"]) == 4, "reference configuration analysis")
    require(isinstance(reference["lifecycle_model"], dict) and isinstance(reference["deployment_policy_model"], dict),
            "reference lifecycle/deployment models")

    selection = load_json(root / "docs/realization/selection-model.json")
    expect_keys(selection, {"schema", "baseline", "status", "authority", "semantics", "rules",
                            "portfolio_nonwaivable", "scope_policy"}, context="selection model")
    require(selection["schema"] == 1 and selection["baseline"] == "requirements-v1.0.0" and
            selection["status"] == "DESIGN_PROPOSAL_NOT_ADMISSION", "selection model identity")
    rules = selection["rules"]
    require(isinstance(rules, list) and len(rules) == 101, "selection rule count")
    for rule in rules:
        expect_keys(rule, {"expression", "operator", "inputs", "prerequisites", "conditional_review",
                           "frozen_interpretation", "conditional_facts", "conditional_dependencies",
                           "fact_provenance", "review_status"}, context="selection rule")
        for field in ("expression", "operator", "frozen_interpretation", "fact_provenance", "review_status"):
            expect_string(rule[field], "selection rule " + field)
        require(rule["conditional_review"] is None or
                (isinstance(rule["conditional_review"], str) and rule["conditional_review"].strip()),
                "selection rule conditional_review")
        for field in ("inputs", "prerequisites", "conditional_facts"):
            expect_string_list(rule[field], "selection rule " + field)
        require(isinstance(rule["conditional_dependencies"], list), "selection rule conditional_dependencies")
        for dependency in rule["conditional_dependencies"]:
            expect_keys(dependency, {"when", "require"}, context="selection conditional dependency")
            expect_string(dependency["when"], "selection dependency when")
            expect_string(dependency["require"], "selection dependency require")
        require(rule["review_status"] == "OPEN", "selection rule promotion")
    require(isinstance(selection["portfolio_nonwaivable"], list) and selection["portfolio_nonwaivable"],
            "selection portfolio obligations")
    require(isinstance(selection["scope_policy"], dict), "selection scope policy")


def validate_registers(root):
    canonical_fields = ["ID", "Parent", "Profiles", "Requirement", "Design_ref", "Verification_ID", "Method",
                        "Acceptance", "Gate", "Owner", "Status", "Evidence"]
    trace_fields = ["Requirement", "Design", "Verification", "Method", "Acceptance", "Candidate_code",
                    "Candidate_tests", "Status", "Open_evidence"]
    canonical = load_csv(root / "docs/architecture/12-Requirements-Verification.csv", "ID", canonical_fields)
    trace = load_csv(root / "docs/REQUIREMENT-TRACE.csv", "Requirement", trace_fields)
    requirement_ids = set(canonical)
    require(len(canonical) == len(trace) == 267 and set(trace) == requirement_ids,
            "requirement registers")
    require(all(re.fullmatch(r"ZARC-[A-Z]+-\d{3}", rid) for rid in requirement_ids),
            "requirement identifier vocabulary")
    for rid, row in canonical.items():
        require(row["Status"] == "BASELINED" and row["Evidence"] == "NOT RUN", "canonical acceptance: " + rid)
        require(all(row[field].strip() for field in canonical_fields), "empty canonical field: " + rid)
        traced = trace[rid]
        validate_live_trace_row(root, traced)
        require(traced["Design"] == row["Design_ref"] and traced["Verification"] == row["Verification_ID"] and
                traced["Method"] == row["Method"] and traced["Acceptance"] == row["Acceptance"],
                "trace/canonical mismatch: " + rid)
        require(all(traced[field].strip() for field in ("Design", "Verification", "Method", "Acceptance", "Open_evidence")),
                "empty trace field: " + rid)
    return canonical


def validate_catalog_reviews(components, canonical):
    for cid, component in components.items():
        for review in component["design_review"]:
            rid = review["requirement"]
            reference = review["verification_reference"]
            row = canonical[rid]
            require(reference["id"] == row["Verification_ID"] and reference["method"] == row["Method"] and
                    reference["gate"] == row["Gate"], "catalog verification mismatch: " + rid)


def tree_paths(root, commit, paths):
    raw = git_bytes(root, "ls-tree", "-rz", commit, "--", *paths)
    result = {}
    for record in raw.split(b"\0"):
        if not record:
            continue
        metadata, path = record.split(b"\t", 1)
        _mode, kind, _sha = metadata.decode("ascii").split(" ")
        if kind == "blob":
            result[path.decode("utf-8")] = True
    return set(result)


def validate_source(root, observation, catalog, api, canonical):
    expect_keys(observation, {"commit", "inspection_date", "tracked_roots", "method",
                              "carry_forward_verified", "limitation", "candidate_experiment_overlays",
                              "candidate_experiment_additions"},
                context="source observation")
    commit = observation["commit"]
    require(commit == SOURCE_COMMIT and observation["inspection_date"] == INSPECTION_DATE,
            "source observation identity")
    roots = observation["tracked_roots"]
    require(roots == ["src", "include", "host", "platform", "interfaces", "apps", "config"],
            "source observation roots")
    expect_string(observation["method"], "source observation method")
    require("clean filters and path attributes" in observation["method"],
            "source observation must use Git clean filters and path attributes")
    expect_string(observation["limitation"], "source observation limitation")
    carry = observation["carry_forward_verified"]
    expect_keys(carry, {"target_commit", "audited_c_content_identical", "method"}, context="carry-forward")
    target = carry["target_commit"]
    require(target == TARGET_COMMIT, "carry-forward target")
    expect_bool(carry["audited_c_content_identical"], "carry-forward identity")
    require(carry["audited_c_content_identical"], "carry-forward identity not verified")
    expect_string(carry["method"], "carry-forward method")
    validate_commit(root, commit)
    validate_commit(root, target)

    expected = tree_paths(root, commit, roots)
    target_paths = tree_paths(root, target, roots)
    require(expected == target_paths, "carry-forward source membership differs")
    raw_current = git_bytes(root, "ls-files", "--cached", "--others", "--exclude-standard", "-z", "--", *roots)
    current = {item.decode("utf-8") for item in raw_current.split(b"\0") if item}
    additions = observation["candidate_experiment_additions"]
    require(isinstance(additions, list), "candidate experiment additions must be a list")
    addition_by_path = {}
    for item in additions:
        expect_keys(item, {"path", "current_blob", "purpose"}, context="candidate experiment addition")
        path = item["path"]
        require(isinstance(path, str) and path in SDK_ADDITION_PATHS and path not in addition_by_path,
                "candidate experiment addition path")
        require(path not in expected and path not in target_paths, "addition overlaps reviewed source")
        require(item["purpose"] == SDK_ADDITION_PURPOSE, "candidate experiment addition purpose")
        require(isinstance(item["current_blob"], str)
                and re.fullmatch(r"[0-9a-f]{40}", item["current_blob"]) is not None,
                "candidate experiment addition blob identity")
        addition_by_path[path] = item
    require(set(addition_by_path) == SDK_ADDITION_PATHS, "candidate experiment addition set")
    require(current == expected | SDK_ADDITION_PATHS, "reviewed source tree membership changed")
    for path, item in sorted(addition_by_path.items()):
        require(blob(root, path) == item["current_blob"], "candidate experiment addition content changed: " + path)
    overlays = observation["candidate_experiment_overlays"]
    require(isinstance(overlays, list), "candidate experiment overlays must be a list")
    overlay_by_path = {}
    for overlay in overlays:
        expect_keys(overlay, {"path", "baseline_blob", "current_blob", "purpose"},
                    context="candidate experiment overlay")
        path = overlay["path"]
        require(path in ({PROBE_OVERLAY_PATH} | set(SOURCE_SUCCESSOR_BLOBS)) and path not in overlay_by_path,
                "candidate experiment overlay path")
        require(path in expected, "candidate experiment overlay is not in the reviewed source tree")
        expected_purpose = (PROBE_OVERLAY_PURPOSE if path == PROBE_OVERLAY_PATH
                            else SOURCE_SUCCESSOR_PURPOSE)
        require(overlay["purpose"] == expected_purpose, "candidate experiment overlay purpose")
        require(re.fullmatch(r"[0-9a-f]{40}", overlay["baseline_blob"]) is not None and
                re.fullmatch(r"[0-9a-f]{40}", overlay["current_blob"]) is not None,
                "candidate experiment overlay blob identity")
        overlay_by_path[path] = overlay
    require(set(overlay_by_path) == {PROBE_OVERLAY_PATH} | set(SOURCE_SUCCESSOR_BLOBS),
            "candidate experiment overlay set")

    for path in sorted(expected):
        if path == PROBE_OVERLAY_PATH:
            overlay = overlay_by_path[path]
            require(historical_blob(root, commit, path) == historical_blob(root, target, path)
                    == overlay["baseline_blob"], "candidate experiment overlay baseline changed")
            require(blob(root, path) == overlay["current_blob"],
                    "candidate experiment overlay content changed")
            continue
        if path in SOURCE_SUCCESSOR_BLOBS:
            baseline_blob, current_blob = SOURCE_SUCCESSOR_BLOBS[path]
            overlay = overlay_by_path[path]
            require(historical_blob(root, commit, path) == historical_blob(root, target, path)
                    == baseline_blob == overlay["baseline_blob"],
                    "reviewed source successor baseline changed: " + path)
            require(blob(root, path) == current_blob == overlay["current_blob"],
                    "reviewed source successor content changed: " + path)
            continue
        if path == D05_SOURCE_PATH:
            require(historical_blob(root, commit, path) == historical_blob(root, target, path)
                    == D05_BASELINE_BLOB, "D05 historical source identity changed")
            require(blob(root, path) == D05_CURRENT_BLOB, "D05 candidate source identity changed")
            continue
        if path == RF08_SOURCE_PATH:
            require(historical_blob(root, commit, path) == historical_blob(root, target, path)
                    == RF08_BASELINE_BLOB, "RF08 historical source identity changed")
            require(blob(root, path) == RF08_CURRENT_BLOB, "RF08 candidate source identity changed")
            continue
        if path == RF06_SOURCE_PATH:
            require(historical_blob(root, commit, path) == historical_blob(root, target, path)
                    == RF06_BASELINE_BLOB, "RF06 historical source identity changed")
            require(blob(root, path) == RF06_CURRENT_BLOB, "RF06 candidate source identity changed")
            continue
        if path == D02_SOURCE_PATH:
            require(historical_blob(root, commit, path) == historical_blob(root, target, path)
                    == D02_BASELINE_BLOB, "D02 historical source identity changed")
            require(blob(root, path) == D02_CURRENT_BLOB, "D02 candidate source identity changed")
            continue
        if path == RF13_SOURCE_PATH:
            require(historical_blob(root, commit, path) == historical_blob(root, target, path)
                    == RF13_BASELINE_BLOB, "RF13 historical source identity changed")
            require(blob(root, path) == RF13_CURRENT_BLOB, "RF13 candidate source identity changed")
            continue
        if path in TARGET_MAINTAINER_METADATA:
            baseline_blob, current_blob = TARGET_MAINTAINER_METADATA[path]
            require(historical_blob(root, commit, path) == historical_blob(root, target, path)
                    == baseline_blob, "target maintainer metadata baseline changed: " + path)
            require(blob(root, path) == current_blob, "target maintainer metadata content changed: " + path)
            continue
        require(historical_blob(root, commit, path) == historical_blob(root, target, path) == blob(root, path),
                "reviewed source changed: " + path)

    candidate_paths = {path for component in catalog["components"] for path in component["candidate_paths"]}
    # Pin the maintained verification tools separately from the historical observation.
    maintained_candidates = {
        # Current governance and canonical repository navigation were reviewed as
        # editorial maintenance (PR #47/#48). The historical source/target blobs
        # above must still match; these exact live identities are checked separately.
        # PR #77 adds only the canonical project-name paragraph to the
        # previously pinned governance text. Preserve the historical checks.
        "AGENTS.md": "f000f6af51677c8230d73cb100f2e9ff0bbbee98",
        "CONTRIBUTING.md": "d39a272813a2eaf7d4f590b465b074cc366504b1",
        "site/telemetry.js": "74ebf80725883d1aac1562e1faa042f215b3e9f1",
        "site/support-matrix.js": "1597ac913b3db601432e60ffd1e408b7e7723600",
        "docs/verify_baseline.py": "e127ffad3e4fa5f66c9e204eea1eb87fa06c140b",
        "docs/architecture/10-Supplier-Ecosystem-Roadmap.md": "a7ea7cf8b0c237977a8bda263dc4a51e6350864d",
        "docs/architecture/19-Platform-Capabilities-and-Partner-Adoption.md": "99a9f1dcba4eefed09739e52a3b8cbe58aff0eff",
        "site/support-matrix.json": "28d20b0241e37f8b0ceb94cfa482dd5d9abdadd6",
        **{path: current for path, (_, current) in TARGET_MAINTAINER_METADATA.items()},
        **{path: current for path, (_, current) in SOURCE_SUCCESSOR_BLOBS.items()},
        D05_SOURCE_PATH: D05_CURRENT_BLOB,
        RF08_SOURCE_PATH: RF08_CURRENT_BLOB,
        RF06_SOURCE_PATH: RF06_CURRENT_BLOB,
        RF06_TEST_PATH: RF06_TEST_CURRENT_BLOB,
        RF02_TEST_PATH: RF02_TEST_CURRENT_BLOB,
        RF09_TEST_PATH: RF09_TEST_CURRENT_BLOB,
        RF13_SOURCE_PATH: RF13_CURRENT_BLOB,
        RF13_TEST_PATH: RF13_TEST_CURRENT_BLOB,
        D02_SOURCE_PATH: D02_CURRENT_BLOB,
        D02_TEST_PATH: D02_TEST_CURRENT_BLOB,
        D11_TEST_PATH: D11_TEST_CURRENT_BLOB,
        RUNTIME_TEST_PATH: RUNTIME_TEST_CURRENT_BLOB,
        CACHE_INVALIDATION_TEST_PATH: CACHE_INVALIDATION_CURRENT_BLOB,
        "tests/loopback_test.py": "5c607d7096fbd378f26f8f1c455db4d7880cfef5",
        "tests/measurement_tools_test.py": "b669c4266086a4f6c762fa706171e406ac8b843f",
        "tools/build_evidence.py": "43276fef64013315834e941b904094d25b6fc8b8",
        "tools/change_impact.py": "c3eca663122e4d535f8340e073b85e07e61e5f9a",
        "tools/coding_audit.py": "94a3bf5b5e03c9494a2c55f1f8ef55e7ca592d24",
        "tools/dependency_boundary.py": "2b1b9a004a8502e1a9fc459150fb5734f16ecdcf",
        "tools/hil_observations.py": "a0654bbb08cec75d9819e4499e63fa2dd0b9b47e",
        "tools/project_status.py": "360a56c669b3e5029e293fa640b52edebdf992df",
        "tools/supplier_admission.py": "87793c5a9d1a2ce09f74f360e8dec3fe73b547d5",
        "tools/target_manifest.py": "0749c01fec8856c0f778ffd6738d845949c142f1",
        "tools/timing_analysis.py": "4b7e7995f0b80c41a2df2715d3a982d2e338c724",
        "tools/timing_evidence.py": "6d40bfea76ca2d6506f73e71ecddad3bbccdbfe2",
        "tools/verify_evidence.py": "675f93c613986c8e3f0a71f5c2ddccb898bd395e",
    }
    for path in sorted(candidate_paths):
        target_blob = historical_blob(root, target, path)
        require(historical_blob(root, commit, path) == target_blob
                and blob(root, path) == maintained_candidates.get(path, target_blob),
                "reviewed catalog candidate changed: " + path)

    candidate_tests = {test for header in api["headers"] for symbol in header["symbols"] for test in symbol["tests"]}
    candidate_tests.update(test for unit in api["units"] for test in unit["tests"])
    require(PROBE_OVERLAY_PATH not in candidate_paths and PROBE_OVERLAY_PATH not in candidate_tests,
            "candidate experiment overlay overlaps product candidate allocation")
    require(not SDK_ADDITION_PATHS & (candidate_paths | candidate_tests),
            "candidate experiment additions overlap historical product candidate allocation")
    runtime_cmake = safe_path(root, "platform/zephyr/runtime/CMakeLists.txt").read_text(encoding="utf-8")
    require("architecture-probe" not in runtime_cmake and "sdk-template" not in runtime_cmake,
            "candidate experiment linked into retained runtime")
    for path in sorted(candidate_tests):
        if path == D02_TEST_PATH:
            require(historical_blob(root, commit, path) == historical_blob(root, target, path)
                    == D02_TEST_BASELINE_BLOB, "D02 historical test identity changed")
            require(blob(root, path) == D02_TEST_CURRENT_BLOB, "D02 candidate test identity changed")
            continue
        if path == D11_TEST_PATH:
            require(historical_blob(root, commit, path) == historical_blob(root, target, path)
                    == D11_TEST_BASELINE_BLOB, "D11 historical test identity changed")
            require(blob(root, path) == D11_TEST_CURRENT_BLOB, "D11 candidate test identity changed")
            continue
        if path == RF13_TEST_PATH:
            require(historical_blob(root, commit, path) == historical_blob(root, target, path)
                    == RF13_TEST_BASELINE_BLOB, "RF13 historical test identity changed")
            require(blob(root, path) == RF13_TEST_CURRENT_BLOB, "RF13 candidate test identity changed")
            continue
        if path == RF09_TEST_PATH:
            require(historical_blob(root, commit, path) == historical_blob(root, target, path)
                    == RF09_TEST_BASELINE_BLOB, "RF09 historical test identity changed")
            require(blob(root, path) == RF09_TEST_CURRENT_BLOB, "RF09 candidate test identity changed")
            continue
        if path == RF02_TEST_PATH:
            require(historical_blob(root, commit, path) == historical_blob(root, target, path)
                    == RF02_TEST_BASELINE_BLOB, "RF02 historical test identity changed")
            require(blob(root, path) == RF02_TEST_CURRENT_BLOB, "RF02 candidate test identity changed")
            continue
        if path == RF06_TEST_PATH:
            require(historical_blob(root, commit, path) == historical_blob(root, target, path)
                    == RF06_TEST_BASELINE_BLOB, "RF06 historical test identity changed")
            require(blob(root, path) == RF06_TEST_CURRENT_BLOB, "RF06 candidate test identity changed")
            continue
        if path == CACHE_INVALIDATION_TEST_PATH:
            require(historical_blob(root, commit, path) == historical_blob(root, target, path)
                    == CACHE_INVALIDATION_BASELINE_BLOB, "cache test historical identity changed")
            require(blob(root, path) == CACHE_INVALIDATION_CURRENT_BLOB,
                    "cache invalidation candidate test identity changed")
            continue
        if path == RUNTIME_TEST_PATH:
            require(historical_blob(root, commit, path) == historical_blob(root, target, path)
                    == RUNTIME_TEST_BASELINE_BLOB, "runtime test historical identity changed")
            require(blob(root, path) == RUNTIME_TEST_CURRENT_BLOB,
                    "runtime candidate test identity changed")
            continue
        require(historical_blob(root, commit, path) == historical_blob(root, target, path) == blob(root, path),
                "reviewed candidate C test changed: " + path)
    return len(expected), len(candidate_paths), len(candidate_tests)


def reaches(graph, public_nodes, direct, test, target):
    pending = [public_nodes[name] for name in direct.get(test, set()) if name in public_nodes]
    target_node = public_nodes[target]
    seen = set()
    while pending:
        node = pending.pop()
        if node == target_node:
            return True
        if node in seen:
            continue
        seen.add(node)
        pending.extend(graph.get(node, set()) - seen)
    return False


def parse_markdown_cells(line):
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def validate_api_markdown(text, api, symbols, headers, units):
    require(re.search(r"(?m)^\*\*Status:\*\* `OBSERVED_IMPLEMENTATION_NOT_APPROVED_ABI`\\?$", text),
            "API Markdown status")
    require("**Inspected HEAD:** `" + api["inspected_head"] + "`" in text, "API Markdown inspected HEAD")
    require("**Audit carry-forward:** `" + api["carry_forward_verified"]["target_commit"] + "`" in text,
            "API Markdown carry-forward")
    require("**Inspection date:** `" + api["inspection_date"] + "`" in text, "API Markdown inspection date")
    require(f"**Inventory:** {len(headers)} public headers, {len(units)} corresponding source units, {len(symbols)} public functions" in text,
            "API Markdown inventory")
    for evidence_class in API_EVIDENCE_CLASSES:
        require("`" + evidence_class + "`" in text, "API Markdown evidence class: " + evidence_class)

    blob_rows = {}
    allocation_rows = {}
    for line in text.splitlines():
        if line.startswith("| `include/zarc/"):
            cells = parse_markdown_cells(line)
            require(len(cells) == 5, "API Markdown blob row")
            blob_rows[cells[0].strip("`")] = (cells[1].strip("`"), cells[2].strip("`"),
                                               cells[3].strip("`"), int(cells[4]))
        elif line.startswith("| `src/"):
            cells = parse_markdown_cells(line)
            require(len(cells) == 3, "API Markdown allocation row")
            allocation_rows[cells[0].strip("`")] = (cells[1], cells[2])
    require(set(blob_rows) == set(headers), "API Markdown blob header set")
    unit_by_path = {unit["path"]: unit for unit in units}
    for path, header in headers.items():
        unit_path = "src/" + Path(path).stem + ".c"
        require(blob_rows[path] == (header["blob"], unit_path, unit_by_path[unit_path]["blob"], len(header["symbols"])),
                "API Markdown blob row: " + path)
    require(set(allocation_rows) == set(unit_by_path), "API Markdown unit allocation set")
    for path, unit in unit_by_path.items():
        markdown_components = ", ".join(re.findall(r"C\d{2}", unit["component"]))
        require(allocation_rows[path] == (markdown_components, ", ".join(unit["interfaces"])),
                "API Markdown unit allocation: " + path)

    markdown_symbols = {path: [] for path in headers}
    current = None
    heading = re.compile(r"^### 5\.\d+ `(include/zarc/[^`]+\.h)` — (\d+) functions?$")
    for line in text.splitlines():
        match = heading.match(line)
        if match:
            current = match.group(1)
            require(current in markdown_symbols and int(match.group(2)) == len(headers[current]["symbols"]),
                    "API Markdown section count: " + current)
            continue
        if not line.startswith("| [`zarc_"):
            continue
        require(current is not None, "API Markdown symbol outside section")
        cells = parse_markdown_cells(line)
        require(len(cells) == 6, "API Markdown symbol row")
        name_match = re.match(r"\[`(zarc_[A-Za-z0-9_]+)`\]\(([^)]+)\)", cells[0])
        source_match = re.match(r"\[[^]]+\]\(([^)]+)\)", cells[1])
        require(name_match and source_match, "API Markdown symbol refs")
        name = name_match.group(1)
        tests = re.findall(r"\]\(\.\./\.\./(tests/[^)#]+\.c)\)", cells[5])
        markdown_symbols[current].append((name, name_match.group(2), source_match.group(1), tests))
    for path, header in headers.items():
        expected = [(symbol["name"], symbol["header_ref"], symbol["source_ref"], symbol["tests"])
                    for symbol in header["symbols"]]
        require(markdown_symbols[path] == expected, "API Markdown symbol table: " + path)
    require(re.search(r"Result: \*\*PASS — 19 headers, 19 units, 112 symbols", text),
            "API Markdown completeness result")
    for wording in ("strict duplicate-key/nonfinite-JSON rejection", "Git-attribute-aware historical/current blob identity",
                    "full static/internal/cross-unit call graph", "exact tokenized declaration/definition equality"):
        require(wording in text, "API Markdown validation method: " + wording)


def validate_api(root, api_path, inspected_head, catalog, canonical, interface_catalog, markdown_path):
    api = load_json(api_path)
    expect_keys(api, {"schema_version", "status", "inspected_head", "inspection_date", "carry_forward_verified",
                      "baseline", "scope", "counts", "evidence_classes", "common_contract", "headers", "units"},
                context="observed API")
    require(api["schema_version"] == 1 and api["status"] == "OBSERVED_IMPLEMENTATION_NOT_APPROVED_ABI",
            "observed API identity")
    require(api["inspected_head"] == inspected_head and api["inspection_date"] == INSPECTION_DATE,
            "observed API inspection identity")
    carry = api["carry_forward_verified"]
    expect_keys(carry, {"target_commit", "audited_c_content_identical", "method"}, context="API carry-forward")
    require(carry["target_commit"] == TARGET_COMMIT, "API carry-forward target")
    expect_bool(carry["audited_c_content_identical"], "API carry-forward identity")
    require(carry["audited_c_content_identical"], "API carry-forward not verified")
    expect_string(carry["method"], "API carry-forward method")
    require(api["baseline"] == {"requirements": "requirements-v1.0.0",
                                "requirements_commit": EXPECTED_TAGS["requirements-v1.0.0"]},
            "API requirements baseline")
    expect_keys(api["scope"], {"inventory", "boundary", "authority", "verification"}, context="API scope")
    for field, value in api["scope"].items():
        expect_string(value, "API scope " + field)
    expect_keys(api["evidence_classes"], API_EVIDENCE_CLASSES, context="API evidence classes")
    for field, value in api["evidence_classes"].items():
        expect_string(value, "API evidence class " + field)
    common = api["common_contract"]
    expect_keys(common, {"rules", "ownership_vocabulary", "error_vocabulary", "time_and_capacity"},
                context="API common contract")
    expect_string_list(common["rules"], "API common rules", nonempty=True)
    expect_keys(common["ownership_vocabulary"], {"caller_owned", "borrowed", "copied", "retained",
                                                  "effect_owned", "output_on_success"}, context="API ownership")
    expect_keys(common["error_vocabulary"], API_RETURN_TYPES - {"void"}, context="API errors")
    expect_keys(common["time_and_capacity"], {"time", "observed_capacities", "serialization"},
                context="API time/capacity")
    for field, value in common["ownership_vocabulary"].items():
        expect_string(value, "API ownership " + field)
    for field, value in common["error_vocabulary"].items():
        expect_string(value, "API error " + field)
    for field, value in common["time_and_capacity"].items():
        expect_string(value, "API time/capacity " + field)

    headers_list = api["headers"]
    units_list = api["units"]
    require(isinstance(headers_list, list) and isinstance(units_list, list), "API inventories")
    expected_headers = {path.relative_to(root).as_posix() for path in (root / "include/zarc").glob("*.h")}
    expected_units = {path.relative_to(root).as_posix() for path in (root / "src").glob("*.c")}
    headers = {}
    units = {}
    symbols = {}
    header_declarations = {}
    for header in headers_list:
        expect_keys(header, {"path", "blob", "symbols"}, context="API header")
        path = header["path"]
        require(path in expected_headers and path not in headers, "unknown or duplicate API header: " + str(path))
        safe_path(root, path)
        require(re.fullmatch(r"[0-9a-f]{40}", header["blob"]), "API header blob: " + path)
        require(header["blob"] == historical_blob(root, inspected_head, path) == blob(root, path),
                "reviewed API header blob changed: " + path)
        require(isinstance(header["symbols"], list), "missing API symbols: " + path)
        headers[path] = header
        declared = public_declarations(safe_path(root, path))
        header_declarations[path] = declared
        names = [symbol.get("name") for symbol in header["symbols"]]
        require(len(names) == len(set(names)) and names == list(declared), "public symbol inventory differs: " + path)
        for symbol in header["symbols"]:
            expect_keys(symbol, SYMBOL_FIELDS, SYMBOL_OPTIONAL_FIELDS, context="API symbol " + str(symbol.get("name")))
            name = symbol["name"]
            require(name not in symbols, "duplicate public symbol: " + name)
            for field in ("name", "declaration", "return_type", "source_unit", "header_ref", "source_ref"):
                expect_string(symbol[field], name + " " + field)
            for field in CONTRACT_FIELDS:
                expect_string(symbol[field], name + " " + field)
            require(symbol["return_type"] in API_RETURN_TYPES and
                    symbol["return_type"] == declared[name]["return_type"], "API return type: " + name)
            require(normalize_declaration(symbol["declaration"]) == declared[name]["tokens"],
                    "declaration differs: " + name)
            expected_unit = "src/" + Path(path).stem + ".c"
            require(symbol["source_unit"] == expected_unit, "API source unit: " + name)
            require(symbol["header_ref"] == "../../" + path + "#L" + str(declared[name]["line"]),
                    "API header reference: " + name)
            evidence = symbol["evidence_class"]
            expect_string_list(evidence, name + " evidence class", nonempty=True)
            require(set(evidence) <= API_EVIDENCE_CLASSES, name + " unknown evidence class")
            require({"OBSERVED_SOURCE", "GIT_BLOB_IDENTITY"} <= set(evidence), name + " missing evidence class")
            tests = symbol["tests"]
            expect_string_list(tests, name + " tests")
            for test in tests:
                require(test.startswith("tests/") and test.endswith(".c"), name + " invalid candidate test")
                safe_path(root, test)
            require(("CANDIDATE_TEST_REFERENCE" in evidence) == bool(tests), name + " test evidence mismatch")
            if not tests:
                require(isinstance(symbol.get("verification_gap"), str) and symbol["verification_gap"].strip(),
                        "missing verification gap: " + name)
            elif "verification_gap" in symbol:
                expect_string(symbol["verification_gap"], name + " verification gap")
            symbols[name] = symbol
    require(set(headers) == expected_headers and len(headers) == 19, "public header inventory differs")

    source_definitions_by_path = {}
    all_definitions = {}
    for path in sorted(expected_units):
        definitions = source_definitions(safe_path(root, path))
        source_definitions_by_path[path] = definitions
        for name, definition in definitions.items():
            all_definitions.setdefault(name, []).append((path, definition))
    for name, symbol in symbols.items():
        matches = all_definitions.get(name, [])
        require(len(matches) == 1 and matches[0][0] == symbol["source_unit"],
                "public source definition: " + name)
        definition = matches[0][1]
        declaration = header_declarations[symbol["source_unit"].replace("src/", "include/zarc/").replace(".c", ".h")][name]
        require(signature_shape(definition["tokens"]) == signature_shape(declaration["tokens"][:-1]),
                "source/header signature differs: " + name)
        require(symbol["source_ref"] == "../../" + symbol["source_unit"] + "#L" + str(definition["line"]),
                "API source reference: " + name)

    for unit in units_list:
        expect_keys(unit, {"path", "blob", "component", "interfaces", "requirement_ids", "tests", "notes"},
                    context="API unit")
        path = unit["path"]
        require(path in expected_units and path not in units, "unknown or duplicate API unit: " + str(path))
        safe_path(root, path)
        require(re.fullmatch(r"[0-9a-f]{40}", unit["blob"]), "API unit blob: " + path)
        require(unit["blob"] == historical_blob(root, inspected_head, path),
                "reviewed historical API unit blob changed: " + path)
        expected_live_blob = {D05_SOURCE_PATH: D05_CURRENT_BLOB,
                              RF08_SOURCE_PATH: RF08_CURRENT_BLOB,
                              RF06_SOURCE_PATH: RF06_CURRENT_BLOB,
                              RF13_SOURCE_PATH: RF13_CURRENT_BLOB,
                              D02_SOURCE_PATH: D02_CURRENT_BLOB}.get(path, unit["blob"])
        require(blob(root, path) == expected_live_blob,
                "reviewed API unit blob changed: " + path)
        component_ids = re.findall(r"C\d{2}", unit["component"])
        require(component_ids and len(component_ids) == len(set(component_ids)) and
                set(component_ids) <= COMPONENT_IDS, "API unit components: " + path)
        label = "allocation" if len(component_ids) == 1 else "allocations"
        require(unit["component"] == ", ".join(component_ids) +
                " (candidate catalog " + label + ", not accepted trace)", "API component wording: " + path)
        expected_requirements = {rid for cid in component_ids for rid in catalog[cid]["requirements"]}
        expect_string_list(unit["requirement_ids"], path + " requirement IDs", nonempty=True)
        require(set(unit["requirement_ids"]) == expected_requirements and set(unit["requirement_ids"]) <= set(canonical),
                "API unit requirement allocation: " + path)
        expected_interfaces = {iid for cid in component_ids for iid in catalog[cid]["interfaces"]}
        expect_string_list(unit["interfaces"], path + " interfaces", nonempty=True)
        require(set(unit["interfaces"]) == expected_interfaces and set(unit["interfaces"]) <= set(interface_catalog),
                "API unit interface allocation: " + path)
        expect_string_list(unit["tests"], path + " tests", nonempty=True)
        for test in unit["tests"]:
            require(test.startswith("tests/") and test.endswith(".c"), path + " invalid candidate test")
            safe_path(root, test)
        expect_string(unit["notes"], path + " notes")
        units[path] = unit
    require(set(units) == expected_units and len(units) == 19, "public source unit inventory differs")
    require(api["counts"] == {"headers": len(headers), "units": len(units), "symbols": len(symbols)} and
            len(symbols) == 112, "API inventory counts")

    all_nodes = {(path, name) for path, definitions in source_definitions_by_path.items()
                 for name in definitions}
    public_nodes = {name: (symbol["source_unit"], name) for name, symbol in symbols.items()}
    graph = {}
    for path, definitions in source_definitions_by_path.items():
        for name, definition in definitions.items():
            edges = set()
            for called in definition["calls"]:
                if (path, called) in all_nodes:
                    edges.add((path, called))
                elif called in public_nodes:
                    edges.add(public_nodes[called])
            graph[(path, name)] = edges
    test_paths = sorted({test for symbol in symbols.values() for test in symbol["tests"]} |
                        {test for unit in units.values() for test in unit["tests"]})
    direct = {}
    for test in test_paths:
        tokens = c_tokens(safe_path(root, test).read_text(encoding="utf-8"))
        direct[test] = {tokens[index][0] for index in range(len(tokens) - 1)
                        if tokens[index][0] in symbols and tokens[index + 1][0] == "("}
    for name, symbol in symbols.items():
        has_direct_call = any(name in direct.get(test, set()) for test in symbol["tests"])
        require(("verification_gap" in symbol) == (not has_direct_call),
                "direct-call verification gap mismatch: " + name)
        for test in symbol["tests"]:
            require(reaches(graph, public_nodes, direct, test, name), "candidate test does not reach API symbol: " + name + " " + test)
    for path, unit in units.items():
        unit_symbols = {symbol["name"] for header in headers.values() for symbol in header["symbols"]
                        if symbol["source_unit"] == path}
        for test in unit["tests"]:
            require(any(reaches(graph, public_nodes, direct, test, name) for name in unit_symbols),
                    "candidate test does not reach API unit: " + path + " " + test)
    gaps = sorted(name for name, symbol in symbols.items() if not symbol["tests"])
    require(gaps == ["zarc_cache_invalidate"], "historical API verification gap set")
    require("zarc_cache_invalidate" in direct.get(CACHE_INVALIDATION_TEST_PATH, set()),
            "successor direct cache invalidation test missing")
    validate_api_markdown(safe_path(root, markdown_path).read_text(encoding="utf-8"), api, symbols, headers, list(units.values()))
    return len(headers), len(units), len(symbols), len(test_paths), gaps


def validate_completion_model(model, root, catalog, interfaces, canonical):
    expect_keys(model, {"schema", "status", "baseline", "logical_baseline", "inspection_date", "authority",
                        "evidence_classes", "documents", "packages", "interfaces", "acceptance", "admission_gates",
                        "source_observation", "observed_api", "open_deltas", "review_findings", "verification_hooks"},
                context="completion model")
    require(model["schema"] == 1 and model["status"] == "DETAILED_ARCHITECTURE_COMPLETE_FOR_REVIEW_ADMISSION_OPEN",
            "completion identity")
    require(model["baseline"] == "requirements-v1.0.0" and model["logical_baseline"] == "architecture-v1.0.0" and
            model["inspection_date"] == INSPECTION_DATE, "completion baseline")
    authority = model["authority"]
    expect_keys(authority, {"normative_register", "change_control", "meaning"}, context="completion authority")
    require(authority["normative_register"] == "docs/architecture/12-Requirements-Verification.csv" and
            authority["change_control"] == "AGENTS.md and docs/architecture/BASELINE.md", "completion authority sources")
    for field, value in authority.items():
        expect_string(value, "completion authority " + field)
    require("not admitted SWE.3 work products" in authority["meaning"], "completion authority overclaim")
    expect_keys(model["evidence_classes"], EVIDENCE_CLASSES, context="completion evidence classes")
    for field, value in model["evidence_classes"].items():
        expect_string(value, "completion evidence class " + field)

    documents = model["documents"]
    require(isinstance(documents, list), "missing documents")
    doc_by_id = {}
    for item in documents:
        expect_keys(item, {"id", "path", "kind", "status"}, context="completion document")
        did = item["id"]
        require(did in EXPECTED_DOCUMENTS and did not in doc_by_id, "unknown or duplicate document: " + str(did))
        require((item["path"], item["kind"], item["status"]) == EXPECTED_DOCUMENTS[did],
                "document metadata: " + did)
        safe_path(root, item["path"])
        doc_by_id[did] = item
    require(set(doc_by_id) == set(EXPECTED_DOCUMENTS), "document set")

    packages = model["packages"]
    require(isinstance(packages, list), "missing packages")
    package_by_id = {}
    assigned = []
    requirement_count = 0
    for package in packages:
        expect_keys(package, {"id", "document", "components", "requirement_count", "status", "scope"},
                    context="completion package")
        pid = package["id"]
        require(pid in PACKAGE_IDS and pid not in package_by_id, "unknown or duplicate package: " + str(pid))
        require(package["document"] == pid and pid in doc_by_id, "unknown package document: " + pid)
        require(package["status"] == "DETAILED_DESIGN_FOR_REVIEW", "package status: " + pid)
        expect_string(package["scope"], pid + " scope")
        ids = package["components"]
        expect_string_list(ids, pid + " components", nonempty=True)
        require(ids == EXPECTED_PACKAGE_COMPONENTS[pid], "package component allocation: " + pid)
        assigned.extend(ids)
        count = sum(len(catalog[cid]["requirements"]) for cid in ids)
        require(type(package["requirement_count"]) is int and package["requirement_count"] == count,
                "package requirement count: " + pid)
        requirement_count += count
        package_by_id[pid] = package
    require(set(package_by_id) == PACKAGE_IDS, "package set")
    require(len(assigned) == len(set(assigned)) and set(assigned) == COMPONENT_IDS,
            "component package coverage")
    require(requirement_count == 267, "detailed requirement coverage")

    coverage = model["interfaces"]
    require(isinstance(coverage, list), "missing interface coverage")
    covered = {}
    for item in coverage:
        expect_keys(item, {"id", "primary_package", "supporting_packages", "contract_status"},
                    context="completion interface")
        iid = item["id"]
        require(iid in INTERFACE_IDS and iid not in covered, "unknown or duplicate interface coverage: " + str(iid))
        primary, supporting = EXPECTED_INTERFACE_ALLOCATION[iid]
        require(item["primary_package"] == primary and item["supporting_packages"] == supporting,
                "interface package allocation: " + iid)
        expect_string_list(item["supporting_packages"], iid + " supporting packages")
        require(primary in package_by_id and set(supporting) <= PACKAGE_IDS, "unknown interface package: " + iid)
        require(item["contract_status"] == "PROPOSED_DESIGN_OPEN_ALLOCATION", "interface status: " + iid)
        refs = [primary, *supporting]
        package_components = {cid for ref in refs for cid in package_by_id[ref]["components"]}
        require(package_components & set(interfaces[iid]["participants"]),
                "interface has no package participant: " + iid)
        covered[iid] = item
    require(set(covered) == INTERFACE_IDS, "interface package coverage")

    documented_requirements = 0
    documented_interfaces = 0
    package_texts = []
    all_requirement_ids = set(canonical)
    for pid in sorted(package_by_id):
        package = package_by_id[pid]
        text = safe_path(root, doc_by_id[package["document"]]["path"]).read_text(encoding="utf-8")
        package_texts.append(text)
        requirement_ids = {rid for cid in package["components"] for rid in catalog[cid]["requirements"]}
        primary_interfaces = {iid for iid, item in covered.items() if item["primary_package"] == pid}
        supporting_interfaces = {iid for iid, item in covered.items() if pid in item["supporting_packages"]}
        count, interface_count = validate_package_document(
            text, requirement_ids, primary_interfaces, supporting_interfaces)
        require(all(rid in all_requirement_ids for rid in re.findall(r"\bZARC-[A-Z]+-\d{3}\b", visible_markdown(text))),
                "package unknown requirement: " + pid)
        documented_requirements += count
        documented_interfaces += interface_count
    require(documented_requirements == 267 and documented_interfaces == 18,
            "documented package coverage")
    documented_reference_patterns = validate_reference_patterns("\n".join(package_texts))

    # The completion model describes the frozen inspection record, not later
    # candidate references in the live derived trace. No acceptance promotion.
    require(model["acceptance"] == {
        "requirements": 267, "canonical_status": "BASELINED", "canonical_evidence": "NOT RUN",
        "trace_status": "OPEN", "candidate_code_populated": False, "candidate_tests_populated": False,
    }, "acceptance state")
    gates = model["admission_gates"]
    require(isinstance(gates, list), "missing admission gates")
    gate_status = {}
    for item in gates:
        expect_keys(item, {"id", "status", "responsible_role", "closure_evidence"}, context="admission gate")
        gid = item["id"]
        require(gid in EXPECTED_GATES and gid not in gate_status, "unknown or duplicate admission gate: " + str(gid))
        expect_string(item["responsible_role"], gid + " responsible role")
        expect_string(item["closure_evidence"], gid + " closure evidence")
        gate_status[gid] = item["status"]
    require(gate_status == EXPECTED_GATES, "admission gate state")

    for register_name, expected_ids in (("open_deltas", DELTA_IDS), ("review_findings", FINDING_IDS)):
        records = model[register_name]
        require(isinstance(records, list), "missing " + register_name)
        by_id = {}
        for item in records:
            if register_name == "open_deltas":
                expect_keys(item, {"id", "title", "status", "evidence_class", "sources", "components", "interfaces",
                                   "gates", "owner_role", "disposition"}, context="open delta")
                expect_string(item["title"], "delta title")
                expect_string(item["disposition"], "delta disposition")
                require(item["status"] == "OPEN", "open delta status: " + str(item.get("id")))
            else:
                expect_keys(item, {"id", "severity", "status", "finding", "required_disposition", "evidence_class",
                                   "sources", "components", "interfaces", "gates", "owner_role"}, context="review finding")
                expect_string(item["finding"], "finding evidence")
                expect_string(item["required_disposition"], "finding disposition")
                require(item["severity"] in {"CRITICAL", "HIGH", "MEDIUM", "LOW"}, "finding severity")
                expected_status = "CORRECTED_IN_RECORD" if item.get("id") == "RF14" else "OPEN"
                require(item["status"] == expected_status, "finding status: " + str(item.get("id")))
            rid = item["id"]
            require(rid in expected_ids and rid not in by_id, "unknown or duplicate " + register_name + ": " + str(rid))
            require(item["evidence_class"] in {"OBSERVED_IMPLEMENTATION", "PROPOSED_DESIGN"},
                    register_name + " evidence class: " + rid)
            expect_string(item["owner_role"], rid + " owner role")
            expect_string_list(item["sources"], rid + " sources", nonempty=True)
            expect_string_list(item["components"], rid + " components", nonempty=True)
            expect_string_list(item["interfaces"], rid + " interfaces", nonempty=True)
            expect_string_list(item["gates"], rid + " gates", nonempty=True)
            require(set(item["components"]) <= COMPONENT_IDS, rid + " unknown component")
            require(set(item["interfaces"]) <= INTERFACE_IDS, rid + " unknown interface")
            require(set(item["gates"]) <= set(EXPECTED_GATES), rid + " unknown gate")
            for path in item["sources"]:
                safe_path(root, path)
            by_id[rid] = item
        require(set(by_id) == expected_ids, register_name + " set")

    hooks = model["verification_hooks"]
    expect_keys(hooks, {"structural_gate", "regression", "existing_baseline", "candidate_tests", "required_external"},
                context="verification hooks")
    require(hooks["structural_gate"] == "docs/verify_architecture_completion.py" and
            hooks["regression"] == "tests/architecture_completion_test.py", "verification hook identity")
    safe_path(root, hooks["structural_gate"])
    safe_path(root, hooks["regression"])
    expect_string_list(hooks["existing_baseline"], "existing baseline validators", nonempty=True)
    for path in hooks["existing_baseline"]:
        safe_path(root, path)
    expect_string(hooks["candidate_tests"], "candidate test statement")
    expect_string_list(hooks["required_external"], "required external evidence", nonempty=True)
    return documented_requirements, documented_interfaces, documented_reference_patterns


def validate(model, root=ROOT):
    root = root.resolve()
    require(isinstance(model, dict), "completion model must be an object")
    for tag, expected in EXPECTED_TAGS.items():
        require(git(root, "rev-parse", tag + "^{commit}") == expected, "baseline tag moved: " + tag)
    validate_canonical_identity(root, load_json(root / "docs/architecture/BASELINE.json"))
    canonical = validate_registers(root)
    requirement_ids = set(canonical)
    validate_controlled_models(root, requirement_ids)
    catalog_list = load_json(root / "docs/realization/component-catalog.json")
    components = validate_catalog(root, catalog_list, requirement_ids)
    validate_catalog_reviews(components, canonical)
    interface_list = load_json(root / "docs/realization/interface-catalog.json")
    interfaces = validate_interface_catalog(root, interface_list, components)
    documented_requirements, documented_interfaces, documented_patterns = validate_completion_model(
        model, root, components, interfaces, canonical)
    observation = model["source_observation"]
    api = load_json(safe_path(root, model["observed_api"]["json"]))
    require(model["observed_api"] == {
        "markdown": "docs/detailed-design/OBSERVED-API-BASELINE.md",
        "json": "docs/detailed-design/observed-api-baseline.json",
        "status": "OBSERVED_IMPLEMENTATION_NOT_APPROVED_ABI",
    }, "observed API metadata")
    source_files, candidate_files, candidate_tests = validate_source(
        root, observation, catalog_list, api, canonical)
    headers, units, symbols, reachable_tests, gaps = validate_api(
        root, safe_path(root, model["observed_api"]["json"]), observation["commit"], components, canonical,
        interfaces, model["observed_api"]["markdown"])
    return {
        "packages": len(model["packages"]), "components": len(components), "interfaces": len(interfaces),
        "requirements": len(requirement_ids), "public_headers": headers, "source_units": units,
        "public_symbols": symbols, "reviewed_source_files": source_files,
        "reviewed_catalog_candidates": candidate_files, "reviewed_candidate_c_tests": candidate_tests,
        "reachable_candidate_tests": reachable_tests, "api_verification_gaps": gaps,
        "successor_cache_invalidation_test": CACHE_INVALIDATION_TEST_PATH,
        "current_unmapped_api_test_references": [name for name in gaps if name != "zarc_cache_invalidate"],
        "open_deltas": len(model["open_deltas"]), "review_findings": len(model["review_findings"]),
        "documented_requirements": documented_requirements,
        "documented_primary_interfaces": documented_interfaces,
        "documented_reference_patterns": documented_patterns,
        "admission": "NOT_ADMITTED", "acceptance": "NOT_RUN",
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", type=Path, default=DETAIL / "architecture-completion.json")
    args = parser.parse_args()
    result = validate(load_json(args.model))
    print("PASS: detailed architecture coverage " + json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
