#!/usr/bin/env python3
"""Full Native comparison of the locked D160 base and C/D candidates V159–V157."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import resource
import shutil
import subprocess
import sys
import time
from collections import Counter

if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(20000)

BASE = "982c2b82f71585171bab6a18415a42b9836060e6"
BASE_TREE = "2f9e4785ba47a5cefc69df20902fe5ce627cdef0"
BASE_TEST_BLOB = "36d893a55ae4bd7999c54d1695df69f65039654c0"
BIGINT_BLOB = "8fe3803e6a2c4c6c7e9608bcb70db89b526e060f"
ORACLE_BLOB = "aa8d40ecc1fb01bb12dba29850890ae479462458"
BRANCH = "qa/awk-sprakrevisjon-v157-v159-20261212"
SOURCE_PATH = "tests/awk_boundary_regression.awk"
REVISION_PATH = "qa/sprakprov_v157_v159_revisjonar.json"
OUTPUT = Path("sprakprov_v157_v159")
QA_FILES = {
    "qa/sprakprov_v157_v159.py",
    REVISION_PATH,
    ".github/workflows/sprakprov-v157-v159.yml",
}
BASE_FILES = (
    "src/bigint.awk",
    "src/normative_oracle.awk",
    "CANONICAL_NAMES_LOCK.sha256",
    "docs/SOURCE_LANGUAGE_CATALOG.md",
    "src/source_language_catalog.awk",
    ".github/workflows/canonical-names-lock.yml",
)
M = (1 << 127) - 1
BEGIN = "BEGIN {\n"
SPECS = (
    (159, "fdc368d4cda1a8a3d60edfa7d89676ad7527a743", "FIFTY_EIGHTH", "FIFTY_SEVENTH", "5b8a88c0"),
    (158, "3b6a0ef3aa253a5e2ed9176d5b27a3ac54d6061a", "FIFTY_SEVENTH", "FIFTY_SIXTH", "b948036b"),
    (157, "58043df98a6c4b169166ad809745791e084fab01", "FIFTY_SIXTH", "FIFTY_FIFTH", "bf2ffb56"),
)
REVISIONS = {
    "B": "982c2b82f71585171bab6a18415a42b9836060e6",
    "C159": "55382187ed2a64630e64be57928312426b73938e",
    "D159": "10e574e3d0dbb357d833023fe1c130b5b7f73256",
    "C158": "24de2477490e0b9e99885d245ad450b1be494380",
    "D158": "07fe50be4d2bae06c4c11507d4c3b118e2cae842",
    "C157": "cb05bd64051f0a09f1343aa5e5c15ad9b6c562f7",
    "D157": "7161487944977cc4abeb952d5f238432cc672a36",
}
PINS = {
    "B": ("36d893a55ae4bd799c54d1695df69f65039654c0", "e9438a419090526676c2dfe6742233c560a75df0e1647bd23e97910520c98453", 352391),
    "C159": ("750029cded0346e529e81388c3c76aeeff7c6c03", "deea2dfa5a5f07d9552c44d32ad4ed3dd8da219f5d636add5b15723f6b00ced3", 353003),
    "D159": ("4a62e86070f90160d6e4dfffe9824a1808700386", "5086d9279169040fb7561ac45be3f08f692dc4249dc0e101a9ddabba203ae857", 355098),
    "C158": ("c840d0353a3c493eacb1500d79108a59ef18076d", "19fdcbac138ea438d35006a5af61e750870ceb45b9533f08ab8f61583f3d2cce", 355710),
    "D158": ("46076db76801a5121999e0274348451d387850c4", "2282f180d1aca10b0f54dcddf5d08399c1f1d5cb65f2c1b7b56905549a7d186e", 357812),
    "C157": ("c929bd961ed7a27f18915e3c56c317482230b111", "0fbef7e15f582f4fbbbd492d3b2a98b659a4c8188017f9375795641bf8ff0c4d", 358420),
    "D157": ("46d2f51c882af8c98b039ddc359e4c0662d03f68", "0314aabe8fc1985ca4f105cc96eb0be9124a2039eff32882685d3d2c3dc208a5", 360504),
}
ORDER = tuple(REVISIONS)
POWER_SUFFIXES = (
    "FIFTY_SIXTH", "FIFTY_SEVENTH", "FIFTY_EIGHTH", "FIFTY_NINTH",
    "SIXTIETH", "SIXTY_FIRST", "SIXTY_SECOND", "SIXTY_THIRD",
    "SIXTY_FOURTH", "SIXTY_FIFTH", "SIXTY_SIXTH", "SIXTY_SEVENTH",
    "SIXTY_EIGHTH", "SIXTY_NINTH", "SEVENTIETH", "SEVENTY_FIRST",
    "SEVENTY_SECOND", "SEVENTY_THIRD", "SEVENTY_FOURTH", "SEVENTY_FIFTH",
    "SEVENTY_SIXTH",
)
TOTALS = {
    "assertions": 5105,
    "powers": 147,
    "route_markers": 124,
    "new_path_markers": 121,
    "old_path_markers": 0,
    "transcript_lines": 5504,
}

def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)

def sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()

def git_blob_sha(raw: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()

def git(*args: str, input_bytes: bytes | None = None) -> bytes:
    return subprocess.check_output(["git", *args], input=input_bytes, timeout=60)

def git_bytes(revision: str, path: str) -> bytes:
    return git("show", f"{revision}:{path}")

def parent_of(revision: str) -> str:
    fields = git("rev-list", "--parents", "-n", "1", revision).decode().split()
    require(len(fields) == 2, f"Unexpected parent structure for {revision}: {fields}")
    return fields[1]

def changed_paths(revision: str) -> list[str]:
    return sorted(
        line for line in git("diff-tree", "--no-commit-id", "--name-only", "-r", revision).decode().splitlines()
        if line
    )

def subject(revision: str) -> str:
    return git("show", "-s", "--format=%s", revision).decode().strip()

def once(text: str, old: str, new: str) -> str:
    require(text.count(old) == 1, "Missing/non-unique anchor: " + old[:100])
    return text.replace(old, new, 1)

def fnv_utf16(text: str) -> str:
    value = 2166136261
    raw = text.encode("utf-16-le")
    for offset in range(0, len(raw), 2):
        value = ((value ^ int.from_bytes(raw[offset:offset + 2], "little")) * 16777619) & 0xffffffff
    return f"{value:08x}"

def mark(version: int) -> str:
    return f"    # Overgang frå {version-1} til {version} siffer ved M=2^127−1 (V{version}).\n"

def tail(version: int) -> str:
    return f'    expect_exact("brei omslag framover ved opphavleg M^{version-1}+1 ({version} siffer)", CHOSEN_RANK, EXPECTED_WRAP)\n\n'

def indent(block: str) -> str:
    return "\n".join("    " + line if line else line for line in block.rstrip().split("\n")) + "\n"

def pair(source: str, spec: tuple) -> tuple[str, str]:
    version, historical, suffix, previous, expected_block_fnv = spec
    require(source.count(BEGIN) == 1, "BEGIN count mismatch")
    require(source.count(mark(version)) == 1 and source.count(tail(version)) == 1, f"Ambiguous V{version} block")
    start = source.index(mark(version), source.index(BEGIN))
    end = source.index(tail(version), start) + len(tail(version))
    block = source[start:end]
    require(fnv_utf16(block) == expected_block_fnv, f"Historical block FNV mismatch V{version}")
    require(block.count("expect_exact(") == 4, f"Expected four assertions in V{version}")
    power = "WIDE_HUNDRED_" + suffix
    prior = "WIDE_HUNDRED_" + previous
    route = f"sprakveg_v{version}"
    helper = f"sprakgrunnlag_v{version+1}"
    function = f"sprakny_v{version}"
    require(not any(name in source for name in (route, helper, function)), f"Existing V{version} helper")
    helpers = (
        f"# Vegval for den språklege rettinga av V{version} ({historical}).\n"
        f"function {route}() {{\n"
        "    return 0\n"
        "}\n"
        f"function {helper}(forrige, modulus) {{\n"
        f"    if ({route}() != 0) return {power}\n"
        "    return bi_mul(forrige,modulus)\n"
        "}\n\n"
    )
    start_if = (
        "    # Den opphavlege prøva er bevart, men slått av gjennom vegvalet.\n"
        f"    if ({route}() == 1) {{\n"
    )
    end_if = (
        "    }\n"
        f"    {power}={helper}({prior},M)\n\n"
    )
    wrapped = start_if + indent(block) + end_if
    candidate_c = once(once(source, block, wrapped), BEGIN, helpers + BEGIN)
    helper_d = once(helpers, "    return 0\n", "    return 2\n")
    helper_d += (
        f"# Ny gjennomføring av V{version}-prøvene med dei opphavlege kontrolluttrykka.\n"
        f"function {function}() {{\n"
        + indent(block)
        + "}\n\n"
    )
    wrapped_d = (
        start_if + indent(block)
        + f"    }} else if ({route}() == 2) {{\n"
        + f"        {function}()\n"
        + end_if
    )
    candidate_d = once(once(candidate_c, helpers, helper_d), wrapped, wrapped_d)
    require(once(once(candidate_c, helpers, ""), wrapped, block) == source, f"C reverse mismatch V{version}")
    require(once(once(candidate_d, helper_d, helpers), wrapped_d, wrapped) == candidate_c, f"D reverse mismatch V{version}")
    return candidate_c, candidate_d

def prepare_candidates(base_source: str) -> dict[str, str]:
    states = {"B": base_source}
    current = base_source
    for spec in SPECS:
        candidate_c, candidate_d = pair(current, spec)
        version = spec[0]
        states[f"C{version}"] = candidate_c
        states[f"D{version}"] = candidate_d
        current = candidate_d
    return states

def instrument_route(source: str, function: str, tag: str) -> str:
    pattern = re.compile(r"(?m)^([ \t]*)if \(" + re.escape(function) + r"\(\) == 1\) \{\n")
    matches = list(pattern.finditer(source))
    require(len(matches) == 1, f"Expected one BEGIN route conditional for {function}, got {len(matches)}")
    match = matches[0]
    indentation = match.group(1)
    replacement = (
        indentation + f'printf "VEG|{tag}|%d\\n", {function}()\n'
        + match.group(0)
        + indentation + f'    print "GAMAL|{tag}"\n'
    )
    return source[:match.start()] + replacement + source[match.end():]

def instrument_function(source: str, function: str, tag: str) -> str:
    anchor = f"function {function}() {{\n"
    return once(source, anchor, anchor + f'    print "NY|{tag}"\n')

def instrument(source: str) -> str:
    text = once(
        source,
        "    CASES++\n",
        '    CASES++\n    printf "PROV|%s|%s|%s\\n", label, actual, expected\n',
    )
    generic_routes = re.findall(r"(?m)^function (sprakveg_v([0-9]+))\(\) \{\n", text)
    require(generic_routes, "No generic route functions found")
    for function, version in generic_routes:
        text = instrument_route(text, function, version)
        new_function = f"sprakny_v{version}"
        if re.search(r"(?m)^function " + re.escape(new_function) + r"\(\) \{\n", text):
            text = instrument_function(text, new_function, version)
    special = (
        ("spraktillegg_v161", "tillegg161"),
        ("sprakplass_v161", "plass161"),
    )
    for function, tag in special:
        if re.search(r"(?m)^function " + re.escape(function) + r"\(\) \{\n", text):
            text = instrument_route(text, function, tag)
    for function, tag in (
        ("spraktilleggny_v161", "tillegg161"),
        ("sprakflytt_v161", "plass161"),
    ):
        if re.search(r"(?m)^function " + re.escape(function) + r"\(\) \{\n", text):
            text = instrument_function(text, function, tag)
    powers = "".join(
        f'    printf "POTENS|{number}|%s\\n", WIDE_HUNDRED_{suffix}\n'
        for number, suffix in zip(range(156, 177), POWER_SUFFIXES)
    )
    text = once(text, "    if (FAILURES) {\n", powers + "    if (FAILURES) {\n")
    return text

def horner(coefficients: list[int]) -> int:
    value = 0
    for coefficient in reversed(coefficients):
        value = value * M + coefficient
    return value

def boundary_labels(exponent: int) -> tuple[str, str, str, str]:
    if exponent <= 173:
        return (
            f"brei grense ved opphavleg M^{exponent} ({exponent} siffer)",
            f"brei avvising framover ved opphavleg M^{exponent}+1 ({exponent+1} siffer)",
            f"brei godkjenning bakover ved opphavleg M^{exponent}+1 ({exponent+1} siffer)",
            f"brei omslag framover ved opphavleg M^{exponent}+1 ({exponent+1} siffer)",
        )
    return (
        f"vid opphavleg {exponent}-siffergrense",
        f"vid opphavleg {exponent+1}-siffer avvising framover",
        f"vid opphavleg {exponent+1}-siffer godkjenning bakover",
        f"vid opphavleg {exponent+1}-siffer omslag framover",
    )

def boundary_values(exponent: int) -> tuple[int, int, int, int]:
    return (
        horner([index-exponent for index in range(exponent)] + [1]),
        1,
        horner([exponent+1, -2] + [-index for index in range(2, exponent)] + [1]),
        horner([1-exponent, 1] + [index-1 for index in range(2, exponent)]),
    )

def parse_output(stdout: bytes) -> dict:
    text = stdout.decode("utf-8", "strict")
    rows = []
    powers = {}
    routes = {}
    new_paths = []
    old_paths = []
    final = []
    for line in text.splitlines():
        if line.startswith("PROV|"):
            fields = line.split("|", 3)
            require(len(fields) == 4, "Malformed PROV line")
            rows.append(tuple(fields[1:]))
        elif line.startswith("POTENS|"):
            fields = line.split("|", 2)
            require(len(fields) == 3, "Malformed POTENS line")
            require(fields[1] not in powers, "Duplicate power marker")
            powers[fields[1]] = fields[2]
        elif line.startswith("VEG|"):
            fields = line.split("|", 2)
            require(len(fields) == 3, "Malformed VEG line")
            require(fields[1] not in routes, "Duplicate route marker")
            routes[fields[1]] = int(fields[2])
        elif line.startswith("NY|"):
            new_paths.append(line.split("|", 1)[1])
        elif line.startswith("GAMAL|"):
            old_paths.append(line.split("|", 1)[1])
        elif line.startswith("BESTÅTT:"):
            final.append(line)
        else:
            raise ValueError("Unexpected stdout line: " + line[:160])
    require(len(final) == 1 and text.splitlines()[-1] == final[0], "Missing or non-terminal PASS line")
    return {
        "rows": rows,
        "powers": powers,
        "routes": routes,
        "new_paths": new_paths,
        "old_paths": old_paths,
        "final": final[0],
        "transcript_lines": len(text.splitlines()),
    }

def route_expectations(source: str) -> tuple[dict[str, int], Counter]:
    routes = {}
    for function, version in re.findall(r"(?m)^function (sprakveg_v([0-9]+))\(\) \{\n", source):
        start = source.index(f"function {function}() {{\n")
        end = source.index("\n}\n", start)
        body = source[start:end]
        match = re.search(r"(?m)^\s*return ([02])\s*$", body)
        require(match is not None, "Cannot read route return: " + function)
        routes[version] = int(match.group(1))
    for function, tag in (("spraktillegg_v161", "tillegg161"), ("sprakplass_v161", "plass161")):
        if f"function {function}() {{\n" in source:
            start = source.index(f"function {function}() {{\n")
            end = source.index("\n}\n", start)
            body = source[start:end]
            match = re.search(r"(?m)^\s*return ([02])\s*$", body)
            require(match is not None, "Cannot read special route return: " + function)
            routes[tag] = int(match.group(1))
    new_paths = Counter()
    for _, version in re.findall(r"(?m)^function (sprakny_v([0-9]+))\(\) \{\n", source):
        if routes.get(version) == 2:
            new_paths[version] += 1
    if routes.get("tillegg161") == 2 and "function spraktilleggny_v161() {\n" in source:
        new_paths["tillegg161"] += 1
    if routes.get("tillegg161") == 2 and routes.get("plass161") == 2 and "function sprakflytt_v161() {\n" in source:
        new_paths["plass161"] += 1
    return routes, new_paths

def verify_candidate_output(name: str, source: str, parsed: dict, baseline_rows: list[tuple] | None) -> None:
    is_control = name == "B"
    removed_version = int(name[1:]) if name.startswith("C") else None
    expected_rows = 731 if not name.startswith("C") else 727
    require(len(parsed["rows"]) == expected_rows, f"{name}: expected {expected_rows} assertion rows, got {len(parsed['rows'])}")
    require(all(actual == expected for _, actual, expected in parsed["rows"]), f"{name}: actual/expected mismatch")
    require(parsed["final"] == f"BESTÅTT: {expected_rows} innebygde AWK-grensepåstandar", f"{name}: final PASS text mismatch")
    require(parsed["old_paths"] == [], f"{name}: an unexpected legacy path ran")
    route_values, expected_new = route_expectations(source)
    require(parsed["routes"] == route_values, f"{name}: route values differ from source helpers")
    require(Counter(parsed["new_paths"]) == expected_new, f"{name}: executed helper paths differ")
    candidate_version = int(name[1:]) if name != "B" else None
    expected_route_count = 16 if candidate_version is None else 16 + sum(candidate_version <= threshold for threshold in (159, 158, 157))
    require(len(parsed["routes"]) == expected_route_count, f"{name}: route marker count mismatch")
    expected_powers = {str(n): str(M ** n) for n in range(156, 177)}
    require(parsed["powers"] == expected_powers, f"{name}: power chain M^156..M^176 mismatch")
    for exponent in range(156, 177):
        if removed_version is not None and exponent == removed_version - 1:
            continue
        expected_labels = boundary_labels(exponent)
        expected_values = tuple(str(x) for x in boundary_values(exponent))
        actual = [row for row in parsed["rows"] if row[0] in expected_labels]
        require(len(actual) == 4, f"{name}: expected four V{exponent+1} rows")
        require(tuple(row[0] for row in actual) == expected_labels, f"{name}: label order mismatch V{exponent+1}")
        require(tuple(row[1] for row in actual) == expected_values, f"{name}: independent Horner values mismatch V{exponent+1}")
        require(tuple(row[2] for row in actual) == expected_values, f"{name}: embedded expected values mismatch V{exponent+1}")
    if not is_control:
        require(baseline_rows is not None, "Baseline rows unavailable")
        if name.startswith("C"):
            exponent = removed_version - 1
            removed_labels = set(boundary_labels(exponent))
            expected = [row for row in baseline_rows if row[0] not in removed_labels]
        else:
            expected = baseline_rows
        require(parsed["rows"] == expected, f"{name}: candidate changed assertions outside its exact four-row delta")

def limit_memory() -> None:
    resource.setrlimit(resource.RLIMIT_AS, (2 * 1024**3, 2 * 1024**3))

def write_json(path: Path, value: dict) -> None:
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    temporary.replace(path)

def main() -> None:
    repo = Path.cwd()
    head = os.environ.get("GITHUB_SHA", "")
    run_id = int(os.environ.get("GITHUB_RUN_ID", "0"))
    ref_name = os.environ.get("GITHUB_REF_NAME", "")
    require(re.fullmatch(r"[0-9a-f]{40}", head) is not None and run_id > 0, "Invalid workflow identity")
    require(ref_name == BRANCH, "Workflow ran on an unexpected branch")
    require(git("rev-parse", "HEAD").decode().strip() == head, "Checked-out HEAD mismatch")
    require(not git("status", "--porcelain", "--untracked-files=all"), "Working tree is not clean before testing")
    require(git("rev-parse", BASE + "^{tree}").decode().strip() == BASE_TREE, "D160 base tree mismatch")
    qa_initial = "6f425f3d80336b21eec09d1f6e402e99c84f18d1"
    require(parent_of(qa_initial) == REVISIONS["D157"], "Initial QA commit is not based on D157")
    require(git("merge-base", "--is-ancestor", qa_initial, head) == b"", "Initial QA commit is not an ancestor of HEAD")
    require(changed_paths(qa_initial) == sorted(QA_FILES), "Initial QA commit changed unexpected files")
    require(changed_paths(head) == ["qa/sprakprov_v157_v159.py"], "Latest QA correction changed unexpected files")
    require(sorted(line for line in git("diff", "--name-only", REVISIONS["D157"], head).decode().splitlines() if line) == sorted(QA_FILES), "QA chain changed unexpected files since D157")
    require(git("rev-parse", BASE + "^{commit}").decode().strip() == BASE, "D160 commit mismatch")

    revision_file = json.loads((repo / REVISION_PATH).read_text(encoding="utf-8"))
    require(revision_file == REVISIONS, "Revision manifest mismatch")
    base_source = git_bytes(BASE, SOURCE_PATH)
    require(git("rev-parse", f"{BASE}:{SOURCE_PATH}").decode().strip() == BASE_TEST_BLOB, "D160 test blob mismatch")
    require(sha(base_source) == PINS["B"][1] and len(base_source) == PINS["B"][2], "D160 source SHA/size mismatch")
    for path, expected_blob in ((BASE_FILES[0], BIGINT_BLOB), (BASE_FILES[1], ORACLE_BLOB)):
        raw = git_bytes(BASE, path)
        require(git_blob_sha(raw) == expected_blob, "Locked production source blob mismatch: " + path)
    for path in BASE_FILES:
        expected = git_bytes(BASE, path)
        require((repo / path).read_bytes() == expected, "Working tree differs from D160 base: " + path)
    lock_lines = (repo / "CANONICAL_NAMES_LOCK.sha256").read_text(encoding="utf-8").splitlines()
    for line in lock_lines:
        if not line.strip():
            continue
        expected_hash, path = line.split(maxsplit=1)
        require(sha(git_bytes(BASE, path)) == expected_hash, "Canonical name lock mismatch: " + path)

    states = prepare_candidates(base_source.decode("utf-8", "strict"))
    previous = BASE
    sources = {}
    commit_report = []
    subjects = {
        "C159": "Språkprøving V159: ta mellombels bort dei fire grensepåstandane",
        "D159": "Språkprøving V159: gjennomfør dei fire grensepåstandane på nytt",
        "C158": "Språkprøving V158: ta mellombels bort dei fire grensepåstandane",
        "D158": "Språkprøving V158: gjennomfør dei fire grensepåstandane på nytt",
        "C157": "Språkprøving V157: ta mellombels bort dei fire grensepåstandane",
        "D157": "Språkprøving V157: gjennomfør dei fire grensepåstandane på nytt",
    }
    for name in ORDER:
        revision = REVISIONS[name]
        if name != "B":
            require(parent_of(revision) == previous, name + ": Git parent mismatch")
            require(changed_paths(revision) == [SOURCE_PATH], name + ": unexpected changed paths")
            require(subject(revision) == subjects[name], name + ": commit subject mismatch")
            require(git("merge-base", "--is-ancestor", revision, head) == b"", name + ": not an ancestor of workflow HEAD")
        source = git_bytes(revision, SOURCE_PATH)
        expected_source = states[name].encode("utf-8")
        require(source == expected_source, name + ": source is not the exact defined C/D transformation")
        blob = git("rev-parse", f"{revision}:{SOURCE_PATH}").decode().strip()
        digest = sha(source)
        require((blob, digest, len(source)) == PINS[name], name + ": source pin mismatch")
        sources[name] = source.decode("utf-8", "strict")
        commit_report.append({
            "candidate": name,
            "commit": revision,
            "parent": previous if name != "B" else None,
            "git_blob_sha1": blob,
            "source_sha256": digest,
            "source_bytes": len(source),
            "exact_transformation": True,
        })
        previous = revision
    require(previous == REVISIONS["D157"], "Final candidate revision mismatch")

    OUTPUT.mkdir(exist_ok=False)
    report = {
        "schema": "awk-v157-v159-native-qa-v001",
        "run_id": run_id,
        "workflow_sha": head,
        "branch": BRANCH,
        "D160_base": BASE,
        "candidate_commits": commit_report,
        "candidates": {},
        "totals": {
            "assertions": 0,
            "powers": 0,
            "route_markers": 0,
            "new_path_markers": 0,
            "old_path_markers": 0,
            "transcript_lines": 0,
        },
    }
    write_json(OUTPUT / "rapport.json", report)
    for name in ORDER:
        instrumented = instrument(sources[name]).encode("utf-8")
        (OUTPUT / (name + ".source.awk")).write_bytes(sources[name].encode("utf-8"))
        (OUTPUT / (name + ".instrumented.awk")).write_bytes(instrumented)
    baseline_rows = None
    for name in ORDER:
        instrumented_path = OUTPUT / (name + ".instrumented.awk")
        instrumented = instrumented_path.read_bytes()
        started = time.monotonic()
        stdout = b""
        stderr = b""
        exit_code = 125
        try:
            process = subprocess.run(
                [shutil.which("awk") or "awk", "-f", "src/bigint.awk", "-f", "src/normative_oracle.awk", "-f", str(instrumented_path)],
                cwd=repo,
                input=b"",
                capture_output=True,
                timeout=1800,
                env={**os.environ, "LC_ALL": "C"},
                preexec_fn=limit_memory,
                check=False,
            )
            stdout, stderr, exit_code = process.stdout, process.stderr, process.returncode
        except subprocess.TimeoutExpired as error:
            stdout, stderr, exit_code = error.stdout or b"", error.stderr or b"", 124
        seconds = round(time.monotonic() - started, 3)
        (OUTPUT / (name + ".ut.txt")).write_bytes(stdout)
        (OUTPUT / (name + ".feil.txt")).write_bytes(stderr)
        parsed = parse_output(stdout) if exit_code == 0 else {"rows": [], "powers": {}, "routes": {}, "new_paths": [], "old_paths": [], "final": "", "transcript_lines": len(stdout.splitlines())}
        record = {
            "revision": REVISIONS[name],
            "source_sha256": sha(sources[name].encode()),
            "instrumented_sha256": sha(instrumented),
            "stdout_sha256": sha(stdout),
            "stderr_sha256": sha(stderr),
            "exit_code": exit_code,
            "seconds": seconds,
            "max_child_rss_kib": resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
            "assertions": len(parsed["rows"]),
            "powers": len(parsed["powers"]),
            "route_markers": len(parsed["routes"]),
            "new_path_markers": len(parsed["new_paths"]),
            "old_path_markers": len(parsed["old_paths"]),
            "transcript_lines": parsed["transcript_lines"],
            "final": parsed["final"],
        }
        report["candidates"][name] = record
        write_json(OUTPUT / "rapport.json", report)
        require(exit_code == 0, name + f": AWK exit code {exit_code}")
        require(stderr == b"", name + ": stderr is not empty")
        verify_candidate_output(name, sources[name], parsed, baseline_rows)
        if name == "B":
            baseline_rows = parsed["rows"]
        report["totals"]["assertions"] += record["assertions"]
        report["totals"]["powers"] += record["powers"]
        report["totals"]["route_markers"] += record["route_markers"]
        report["totals"]["new_path_markers"] += record["new_path_markers"]
        report["totals"]["old_path_markers"] += record["old_path_markers"]
        report["totals"]["transcript_lines"] += record["transcript_lines"]
        write_json(OUTPUT / "rapport.json", report)
        print(name, "BESTÅTT", seconds, "sekund", flush=True)
    require(report["totals"] == TOTALS, "Aggregate QA totals mismatch")
    require(git("rev-parse", "HEAD").decode().strip() == head, "HEAD changed during testing")
    require(not git("status", "--porcelain", "--untracked-files=no"), "Tracked working tree changed during testing")
    report["status"] = "PASS"
    report["independent_numeric_oracle"] = "Python arbitrary-precision Horner evaluation for all 84 assertions V157–V177"
    report["candidate_relation"] = "D candidates byte-for-byte restore baseline assertion transcript; C candidates remove exactly four assertions at their target version"
    write_json(OUTPUT / "rapport.json", report)
    print("BESTÅTT: alle sju Native-samanlikningane og den uavhengige heiltalskontrollen.", flush=True)

if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        OUTPUT.mkdir(parents=True, exist_ok=True)
        (OUTPUT / "feil.txt").write_text(str(error) + "\n", encoding="utf-8")
        print("FEIL:", error, file=sys.stderr, flush=True)
        raise
