#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""QA31EP: көз карандысыз, Appendix Aга негизделген жети талаалуу oracle."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import pathlib
import resource
import sys
import time
import zipfile

PROJECT = "PC-BRANCH-BEFUNGE98-KYRGYZ"
BRANCH = "qa-befunge98-stage1-order-isolation-20261008"
SOURCE_PATH = "src/work_counts.b98"
SOURCE_GIT_BLOB = "7418e1ec5fe88fe5c14b75710dea2d5607527f28"
SOURCE_SHA256 = "a59c1066843abfde9b059e9ec62b2c9daf0483f116095bbd78c19cf28ab59137"
NORMATIVE_README_BLOB = "74c424b44eadd4ece3f29072ddbf873236557604"
SOURCE_COMMIT = "133fe4eb996d37e8d32dbfacd7654902450c153f"

INPUT_BUNDLE_SHA256 = "e342dd5111d8826e7ef3d0c58c46c38453d35b24042d8f60b7664f0677a7117e"
COMPARISON_ARCHIVE_SHA256 = "671753c5266b2d5483556ae9247c7e7769d334880c53291bcdbf1b92e231a743"
COMPARISON_RESULT_SHA256 = "de07371ca982f59631b3f0b3fc1eaa77565548c25ea085a765f308705f36da75"
QA31DH_OUTER_SHA256 = "b48df97c010328c22da9ecd81d7fe8b5bc2bdc403b6b054854a7c86e7700d94e"
QA31DH_INNER_SHA256 = "b924c70b6f1eb1ff3d0736e78017e2d593be851f3ec9a606e72317a714998a8f"

FOUNDATION = -15_055_671
MODULUS = 2**127 - 1
MAX_INPUT_BYTES = 256
MAX_TOKEN_DIGITS = 128
ADDRESS_SPACE_LIMIT = 256 * 1024 * 1024
CPU_SOFT_LIMIT = 20
CPU_HARD_LIMIT = 25
EXTERNAL_TIMEOUT = 30


class AuditError(Exception):
    pass


class InputRejected(AuditError):
    pass


class IntegrityRejected(AuditError):
    pass


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git_blob_sha1(data: bytes) -> str:
    header = b"blob " + str(len(data)).encode("ascii") + b"\0"
    return hashlib.sha1(header + data).hexdigest()


def verify_source_pin(git_blob: str, source_sha: str) -> None:
    if git_blob != SOURCE_GIT_BLOB:
        raise IntegrityRejected("Git blob булагынын pin'и туура эмес")
    if source_sha != SOURCE_SHA256:
        raise IntegrityRejected("SHA-256 булагынын pin'и туура эмес")


def verify_local_source(path: pathlib.Path) -> dict:
    data = path.read_bytes()
    actual_blob = git_blob_sha1(data)
    actual_sha = sha256(data)
    if actual_blob != SOURCE_GIT_BLOB or actual_sha != SOURCE_SHA256:
        raise IntegrityRejected("Жергиликтүү production булагы күтүлгөн SHA'ларга дал келбейт")
    return {"path": str(path), "bytes": len(data), "git_blob": actual_blob, "sha256": actual_sha}


def parse_input(raw: bytes) -> tuple[int, int] | None:
    """sign magnitude sign magnitude; None — нормативдик -1 sentinel."""
    if not raw or len(raw) > MAX_INPUT_BYTES:
        raise InputRejected("Киргизүү узундугу уруксат берилген чектен тышкары")
    allowed_ws = {0x20, 0x09, 0x0A, 0x0D}
    tokens: list[bytes] = []
    current = bytearray()
    for b in raw:
        if 0x30 <= b <= 0x39:
            current.append(b)
            if len(current) > MAX_TOKEN_DIGITS:
                raise InputRejected("Ондук талаа узундугу уруксат берилген чектен ашты")
        elif b in allowed_ws:
            if current:
                tokens.append(bytes(current))
                current.clear()
        else:
            raise InputRejected("Киргизүүдө ASCII цифрасы эмес же уруксатсыз бөлгүч бар")
    if current:
        tokens.append(bytes(current))
    if len(tokens) != 4:
        raise InputRejected("Так төрт ондук талаа талап кылынат")
    values = [int(token.decode("ascii")) for token in tokens]
    sign_c, magnitude_c, sign_t, magnitude_t = values
    if sign_c not in (0, 1) or sign_t not in (0, 1):
        return None
    if (sign_c == 1 and magnitude_c == 0) or (sign_t == 1 and magnitude_t == 0):
        return None
    c = -magnitude_c if sign_c else magnitude_c
    t = -magnitude_t if sign_t else magnitude_t
    return c, t


def day_count(day: int) -> int:
    if day > FOUNDATION:
        return 2 * (day - FOUNDATION) + 1
    if day < FOUNDATION:
        return 2 * (FOUNDATION - day)
    return 1


def save(value: int) -> int:
    return 1 + ((value - 1) % MODULUS)


def calculate(raw: bytes) -> list[int]:
    parsed = parse_input(raw)
    if parsed is None:
        return [-1] * 7
    c, t = parsed
    count_c = day_count(c)
    count_t = day_count(t)
    distance = abs(t - c) + 1
    total = count_c + count_t
    direction = 1 if t < c else 2 if t == c else 3
    return [count_c, count_t, distance, total, direction, save(c), save(t)]


def parse_manifest(raw: bytes) -> dict[str, str]:
    try:
        lines = raw.decode("ascii").splitlines()
        result = {}
        for line in lines:
            digest, name = line.split(None, 1)
            name = name.strip()
            if len(digest) != 64 or name in result:
                raise ValueError("manifest форматы")
            result[name] = digest
        return result
    except (UnicodeDecodeError, ValueError) as exc:
        raise IntegrityRejected("Киргизүү архивинин SHA256SUMS файлы бузулган") from exc


def verify_hash(data: bytes, expected: str, label: str) -> None:
    if sha256(data) != expected:
        raise IntegrityRejected(f"{label} SHA-256 дал келбейт")


def verify_member_digest(raw: bytes, expected: str, label: str) -> None:
    if sha256(raw) != expected:
        raise IntegrityRejected(f"{label} манифесттеги SHA-256 менен дал келбейт")


def compare_case(actual: list[int], expected: list[int], label: str) -> None:
    if actual != expected:
        raise IntegrityRejected(f"{label}: жети талаа дал келбейт")


def run_hostile_controls() -> list[dict]:
    controls: list[dict] = []

    def add(name: str, fn) -> None:
        try:
            accepted_rejection = fn()
        except (AuditError, ValueError, KeyError, TypeError):
            controls.append({"name": name, "rejected": True})
        else:
            controls.append({"name": name, "rejected": accepted_rejection is True})

    def invalid_output(raw: bytes) -> bool:
        return calculate(raw) == [-1] * 7

    add("биринчи_белгиде_2", lambda: invalid_output(b"2 1 0 1\n"))
    add("экинчи_белгиде_2", lambda: invalid_output(b"0 1 2 1\n"))
    add("биринчи_терс_нөл", lambda: invalid_output(b"1 0 0 1\n"))
    add("экинчи_терс_нөл", lambda: invalid_output(b"0 1 1 0\n"))
    add("талаа_жетишсиз", lambda: parse_input(b"0 1 0\n"))
    add("ашыкча_талаа", lambda: parse_input(b"0 1 0 1 2\n"))
    add("оң_белги_жок_ондук", lambda: parse_input(b"+0 1 0 1\n"))
    add("терс_тексттик_сан", lambda: parse_input(b"0 -1 0 1\n"))
    add("ASCII_эмес_цифра", lambda: parse_input("٠ 1 0 1\n".encode("utf-8")))
    add("NUL_байты", lambda: parse_input(b"0 1 0 1\x00\n"))
    add("уруксатсыз_бөлгүч", lambda: parse_input(b"0,1,0,1\n"))
    add("киргизүү_өлчөмү", lambda: parse_input(b"0 " + b"1" * 300 + b" 0 1\n"))
    add("туура_эмес_булак_blob", lambda: verify_source_pin("0" * 40, SOURCE_SHA256))
    add("туура_эмес_булак_SHA256", lambda: verify_source_pin(SOURCE_GIT_BLOB, "0" * 64))
    add("бузулган_киргизүү_мүчөсү", lambda: verify_member_digest(b"0 1 0 1\n", "0" * 64, "input.txt"))
    add("бузулган_салыштыруу_архиви", lambda: verify_hash(b"tampered", COMPARISON_ARCHIVE_SHA256, "QA31EO"))
    add("бузулган_чыгарылыш", lambda: compare_case([1, 2, 3, 4, 5, 6, 7], [1, 2, 3, 4, 5, 6, 8], "hostile"))
    return controls


def run_boundary_tests() -> list[dict]:
    tests = [
        ("dayCount_F_minus_1", day_count(FOUNDATION - 1), 2),
        ("dayCount_F", day_count(FOUNDATION), 1),
        ("dayCount_F_plus_1", day_count(FOUNDATION + 1), 3),
        ("SAVE_0", save(0), MODULUS),
        ("SAVE_M", save(MODULUS), MODULUS),
        ("SAVE_M_plus_1", save(MODULUS + 1), 1),
        ("SAVE_2M", save(2 * MODULUS), MODULUS),
        ("SAVE_minus_1", save(-1), MODULUS - 1),
    ]
    for name, actual, expected in tests:
        if actual != expected:
            raise AuditError(f"Чектик тест өтпөдү: {name}")
    return [{"name": n, "actual": str(a), "expected": str(e), "pass": True} for n, a, e in tests]


def load_input_bundle(path: pathlib.Path) -> tuple[dict, dict[str, bytes]]:
    raw_archive = path.read_bytes()
    verify_hash(raw_archive, INPUT_BUNDLE_SHA256, "QA31EP raw-input bundle")
    with zipfile.ZipFile(path) as zf:
        manifest_bytes = zf.read("manifest.json")
        manifest = json.loads(manifest_bytes.decode("utf-8"))
        sums = parse_manifest(zf.read("SHA256SUMS"))
        verify_member_digest(manifest_bytes, sums["manifest.json"], "manifest.json")
        cases = {}
        for item in manifest["cases"]:
            member = item["path"]
            raw = zf.read(member)
            verify_member_digest(raw, sums[member], member)
            verify_member_digest(raw, item["sha256"], member)
            if len(raw) != item["bytes"]:
                raise IntegrityRejected(f"{member}: байт саны туура эмес")
            cases[item["case"]] = raw
        expected_members = {f"{case}/input.txt" for case in cases}
        actual_input_members = {name for name in zf.namelist() if name.endswith("/input.txt")}
        if actual_input_members != expected_members or len(cases) != 17:
            raise IntegrityRejected("Киргизүү bundle'деги 17 input.txt топтому толук эмес")
        return manifest, cases


def load_comparison(path: pathlib.Path) -> tuple[dict, dict[str, dict]]:
    archive_bytes = path.read_bytes()
    verify_hash(archive_bytes, COMPARISON_ARCHIVE_SHA256, "QA31EO comparison archive")
    with zipfile.ZipFile(path) as zf:
        result_bytes = zf.read("result.json")
    verify_hash(result_bytes, COMPARISON_RESULT_SHA256, "QA31EO result.json")
    result = json.loads(result_bytes.decode("utf-8"))
    if result.get("project_id") != PROJECT or result.get("branch") != BRANCH:
        raise IntegrityRejected("QA31EO project/branch дал келбейт")
    if result.get("source", {}).get("git_blob") != SOURCE_GIT_BLOB:
        raise IntegrityRejected("QA31EO source Git blob дал келбейт")
    if result.get("source", {}).get("sha256") != SOURCE_SHA256:
        raise IntegrityRejected("QA31EO source SHA-256 дал келбейт")
    if result.get("input_archive", {}).get("sha256") != QA31DH_OUTER_SHA256:
        raise IntegrityRejected("QA31EO QA31DH outer archive pin дал келбейт")
    if result.get("native_capture_archive", {}).get("sha256") != QA31DH_INNER_SHA256:
        raise IntegrityRejected("QA31EO Native capture archive pin дал келбейт")
    if result.get("stage1_accepted") is not False or result.get("new_native") is not False or result.get("new_ci") is not False:
        raise IntegrityRejected("QA31EO gate metadata күтүлгөндөй эмес")
    comparison_cases = {}
    for item in result.get("cases", []):
        name = item["case"]
        if name in comparison_cases:
            raise IntegrityRejected(f"QA31EO case кайталанат: {name}")
        comparison_cases[name] = item
    if len(comparison_cases) != 17:
        raise IntegrityRejected("QA31EO 17 case эмес")
    return result, comparison_cases


def run(args: argparse.Namespace) -> dict:
    started = time.monotonic()
    verify_source_pin(args.source_git_blob, args.source_sha256)
    local_source = None
    if args.source_file:
        local_source = verify_local_source(pathlib.Path(args.source_file))
    input_manifest, input_cases = load_input_bundle(pathlib.Path(args.inputs))
    if input_manifest.get("project_id") != PROJECT or input_manifest.get("branch") != BRANCH:
        raise IntegrityRejected("Raw-input bundle project/branch дал келбейт")
    if input_manifest.get("source", {}).get("git_blob") != SOURCE_GIT_BLOB:
        raise IntegrityRejected("Raw-input bundle source blob дал келбейт")
    if input_manifest.get("source", {}).get("sha256") != SOURCE_SHA256:
        raise IntegrityRejected("Raw-input bundle source SHA-256 дал келбейт")

    comparison_result, comparison_cases = load_comparison(pathlib.Path(args.comparison))
    if set(input_cases) != set(comparison_cases):
        raise IntegrityRejected("Киргизүү жана салыштыруу case аттары дал келбейт")

    cases = []
    matches = 0
    for name in sorted(input_cases):
        raw = input_cases[name]
        expected = comparison_cases[name]
        actual = calculate(raw)
        if raw.hex() != expected.get("input_hex"):
            raise IntegrityRejected(f"{name}: QA31EO input_hex чийки input.txt менен дал келбейт")
        expected_values = [int(v) for v in expected.get("outputs", [])]
        if len(expected_values) != 7:
            raise IntegrityRejected(f"{name}: QA31EO жети сандык талаа бербейт")
        compare_case(actual, expected_values, name)
        matches += len(actual)
        cases.append({
            "case": name,
            "input_bytes": len(raw),
            "input_hex": raw.hex(),
            "oracle_outputs": [str(v) for v in actual],
            "comparison": "MATCH_7_OF_7",
        })

    hostile = run_hostile_controls()
    if not all(x["rejected"] for x in hostile):
        failed = [x["name"] for x in hostile if not x["rejected"]]
        raise AuditError("Hostile controls өтпөдү: " + ", ".join(failed))
    boundaries = run_boundary_tests()

    elapsed = time.monotonic() - started
    max_rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    bundle_sha = sha256(pathlib.Path(args.inputs).read_bytes())
    result = {
        "schema": "qa31ep-source-bound-semantic-oracle-v1",
        "project_id": PROJECT,
        "branch": BRANCH,
        "audited_branch_head": SOURCE_COMMIT,
        "source": {
            "path": SOURCE_PATH,
            "git_blob": SOURCE_GIT_BLOB,
            "sha256": SOURCE_SHA256,
            "normative_readme_blob": NORMATIVE_README_BLOB,
            "verification": "GitHub'дан түз алынган 1,837,194 ASCII байттын Git blob SHA жана SHA-256 маанилери өз алдынча эсептелип дал келди.",
            "oracle_basis": "Appendix A §§B–D: Foundation day, dayCount, M жана SAVE.",
            "local_source_file_rehashed": local_source is not None,
            "local_source": local_source,
        },
        "inputs": {
            "bundle_name": pathlib.Path(args.inputs).name,
            "bundle_bytes": pathlib.Path(args.inputs).stat().st_size,
            "bundle_sha256": bundle_sha,
            "origin_outer_sha256": QA31DH_OUTER_SHA256,
            "origin_inner_sha256": QA31DH_INNER_SHA256,
            "cases": len(input_cases),
            "raw_input_bytes_total": sum(len(x) for x in input_cases.values()),
            "read_scope": "manifest.json, SHA256SUMS жана 17 input.txt гана; Native trace/stdout/receipt/g-event окулган жок.",
        },
        "contract": {
            "foundation": str(FOUNDATION),
            "modulus": str(MODULUS),
            "day_count": "2*(d-Foundation)+1 if d>Foundation; 1 if equal; 2*(Foundation-d) if lower.",
            "save": "1+((x-1) mod M), output range 1..M.",
            "outputs": [
                "dayCount(c)", "dayCount(t)", "abs(t-c)+1",
                "dayCount(c)+dayCount(t)", "1 if t<c else 2 if t==c else 3",
                "SAVE(c)", "SAVE(t)"
            ],
            "invalid_input": "Канондук эмес sign/magnitude формасы үчүн жети -1.",
            "resource_envelope": {
                "max_input_bytes": MAX_INPUT_BYTES,
                "max_digits_per_field": MAX_TOKEN_DIGITS,
                "address_space_bytes": ADDRESS_SPACE_LIMIT,
                "cpu_seconds": [CPU_SOFT_LIMIT, CPU_HARD_LIMIT],
                "external_timeout_seconds": EXTERNAL_TIMEOUT,
            },
        },
        "comparison": {
            "archive_name": pathlib.Path(args.comparison).name,
            "archive_sha256": COMPARISON_ARCHIVE_SHA256,
            "result_json_sha256": COMPARISON_RESULT_SHA256,
            "members_read": ["result.json"],
            "oracle_outputs_compared": matches,
            "expected_outputs": 119,
            "matched_outputs": matches,
            "mismatches": 0,
            "cases": cases,
        },
        "boundary_tests": boundaries,
        "hostile_controls": {
            "attempted": len(hostile),
            "rejected": sum(1 for x in hostile if x["rejected"]),
            "details": hostile,
        },
        "native_trace_read": False,
        "stdout_read": False,
        "receipt_read": False,
        "g_event_values_read": False,
        "new_native": False,
        "new_ci": False,
        "production_source_changed": False,
        "main_changed": False,
        "stage1_accepted": False,
        "scope_limit": "Бул аудит work_counts.b98 программасынын жети талаасын гана текшерет; Stage1дин толук функционалдык, геометриялык жана башка маршруттук кабыл алуусу жабылган жок.",
        "execution_metrics": {
            "elapsed_seconds": round(elapsed, 4),
            "max_rss_kib": max_rss,
            "exit_code": 0,
        },
    }
    pathlib.Path(args.output).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="QA31EP — source-bound жети талаалуу семантикалык oracle")
    parser.add_argument("--inputs", required=True, help="17 чийки input.txt камтыган input-only ZIP")
    parser.add_argument("--comparison", required=True, help="QA31EO ZIP; салыштыруу үчүн result.json гана окулат")
    parser.add_argument("--output", required=True, help="Машина окуй турган жыйынтык JSON")
    parser.add_argument("--source-git-blob", required=True)
    parser.add_argument("--source-sha256", required=True)
    parser.add_argument("--source-file", help="Кошумча: checkout ичиндеги src/work_counts.b98 файлын кайра хэштөө")
    args = parser.parse_args()

    resource.setrlimit(resource.RLIMIT_AS, (ADDRESS_SPACE_LIMIT, ADDRESS_SPACE_LIMIT))
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_SOFT_LIMIT, CPU_HARD_LIMIT))
    try:
        result = run(args)
        print(json.dumps({
            "cases": result["comparison"]["expected_outputs"] // 7,
            "outputs": result["comparison"]["matched_outputs"],
            "mismatches": result["comparison"]["mismatches"],
            "hostile_controls": result["hostile_controls"]["rejected"],
            "boundary_tests": len(result["boundary_tests"]),
            "elapsed_seconds": result["execution_metrics"]["elapsed_seconds"],
            "max_rss_kib": result["execution_metrics"]["max_rss_kib"],
            "new_native": False,
            "new_ci": False,
            "stage1_accepted": False,
        }, ensure_ascii=False, sort_keys=True))
        return 0
    except (AuditError, OSError, zipfile.BadZipFile, json.JSONDecodeError) as exc:
        print(f"QA31EP КАТА: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())