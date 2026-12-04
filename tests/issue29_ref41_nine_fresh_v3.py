#!/usr/bin/env python3
"""One-shot REF-41 Python-only verification of the nine v206 frozen projections.

This runner never builds or invokes Ada. It calls the exact pinned original
Python NormativeCalendar.calendar_date_ids once for each of the nine missing
v204/v205 pairs, compares all five fields with the pinned v206 receipt, and
preserves the full 45-month Python weave snapshot for the separate oracle work.
"""
from __future__ import annotations

import gc
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import resource
import signal
import subprocess
import sys
import time

if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)

BASE = "bb7804974a58321c01a78fd4036019361231aa82"
BRANCH = "qa/issue29-ref41-nine-fresh-v3-20261204"
ACTIVATION = "ci(issue29): one-shot REF-41 nine-case Python verification v3; no Ada"
REF41_COMMIT = "0e4e75886dea4f4c7e0b6e39cce79e1d66f046f4"
REF41_BLOB = "d58298c6b7be58fc1d1e2d64a0d203b7c42e4d53"
REF41_BYTES = 39749
REF41_SHA256 = "75d56765b45892940326f67bd85a2c7c9874c01e43b49ee3553c9f6192d94378"
V206_COMMIT = "429a073bc4a38140c8b9f4495bae1abb1d3bb479"
V206_BLOB = "a0d35505c4bba07680f4c40e3d1802333d936f4b"
V206_PATH = "qa/issue29/v206_disposition.json"
EXPECTED_PAIRS = [
    (-15055671, -15057695),  # v204
    (-15055671, -15055658),  # v205
    (-15055671, -15056671),  # v205
    (-15055671, -15054671),  # v205
    (-15055671, -15057702),  # v205
    (-15055671, -15057696),  # v205
    (-15055671, -15056944),  # v205
    (-15055671, -15056943),  # v205
    (-15055671, -15055670),  # v205
]
PATHS = {
    ".github/workflows/issue29-ref41-nine-fresh-v3.yml",
    "tests/issue29_ref41_nine_fresh_v3.py",
}
ADA_SOURCE_BLOBS = {
    "src/normative_oracle.adb": "0be8f8ab4ddef26d34963d5567707a511ebda50b",
    "src/canonical_full_weave_gmp_v164.adb": "845bd8905943a54e63d6aba0334404a5051fe666",
    "src/canonical_wide_rank_gmp_v164.adb": "52b8814c2ab1924cdebafe893a65d97cd3ccfa61",
}
EVIDENCE = Path("evidence")


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git(*args: str, cwd: str = ".") -> str:
    return subprocess.check_output(
        ["git", "-C", cwd, *args], stderr=subprocess.DEVNULL
    ).decode("utf-8").strip()


def write_json(path: Path, value: object) -> None:
    path.write_text(
        json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
        encoding="utf-8",
    )


def load_module(path: Path):
    spec = importlib.util.spec_from_file_location(
        "normative_reference_ref41_exact", path
    )
    require(spec is not None and spec.loader is not None, "REF-41 import spec missing")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def set_limits() -> None:
    resource.setrlimit(resource.RLIMIT_CPU, (600, 600))
    resource.setrlimit(
        resource.RLIMIT_AS, (3 * 1024 * 1024 * 1024, 3 * 1024 * 1024 * 1024)
    )
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))


def alarm_handler(_signum, _frame) -> None:
    raise TimeoutError("900-second total reference-run deadline exceeded")


def guard_and_pin_sources() -> tuple[dict, dict]:
    require(os.environ.get("GITHUB_EVENT_NAME") == "push", "event is not push")
    require(os.environ.get("GITHUB_RUN_ATTEMPT") == "1", "rerun forbidden")
    require(
        os.environ.get("GITHUB_REF") == "refs/heads/" + BRANCH,
        "branch mismatch",
    )
    event_path = Path(os.environ.get("GITHUB_EVENT_PATH", "/missing-event"))
    require(event_path.is_file(), "push event payload missing")
    event = json.loads(event_path.read_text(encoding="utf-8"))
    require(
        event.get("head_commit", {}).get("message") == ACTIVATION,
        "activation commit message mismatch",
    )

    head = git("rev-parse", "HEAD")
    require(head == os.environ.get("GITHUB_SHA"), "checkout HEAD mismatch")
    require(
        subprocess.run(
            ["git", "merge-base", "--is-ancestor", BASE, head],
            check=False,
        ).returncode == 0,
        "pinned Ada baseline is not an ancestor",
    )
    changed = git("diff", "--name-only", BASE + "..." + head).splitlines()
    require(set(changed) == PATHS and len(changed) == 2, "unexpected changed paths")

    for path, expected_blob in ADA_SOURCE_BLOBS.items():
        actual_blob = git("rev-parse", BASE + ":" + path)
        require(actual_blob == expected_blob, "Ada source pin mismatch: " + path)

    ref41_path = Path("ref41/tests/normative_reference.py")
    require(ref41_path.is_file(), "pinned REF-41 file missing")
    ref41_bytes = ref41_path.read_bytes()
    require(len(ref41_bytes) == REF41_BYTES, "REF-41 byte length mismatch")
    require(sha256(ref41_bytes) == REF41_SHA256, "REF-41 byte SHA256 mismatch")
    require(
        git("rev-parse", "HEAD", cwd="ref41") == REF41_COMMIT,
        "REF-41 checkout commit mismatch",
    )
    require(
        git("rev-parse", "HEAD:" + "tests/normative_reference.py", cwd="ref41")
        == REF41_BLOB,
        "REF-41 Git blob mismatch",
    )

    v206_path = Path("v206") / V206_PATH
    require(v206_path.is_file(), "pinned v206 disposition missing")
    require(git("rev-parse", "HEAD", cwd="v206") == V206_COMMIT,
            "v206 disposition commit mismatch")
    require(
        git("rev-parse", "HEAD:" + V206_PATH, cwd="v206") == V206_BLOB,
        "v206 disposition Git blob mismatch",
    )
    v206_bytes = v206_path.read_bytes()
    disposition = json.loads(v206_bytes)
    require(
        disposition.get("disposition")
        == "CORRECTED_VERSION_FOCUSED_REGRESSION_PASS_NOT_SOAK_ADMITTED",
        "v206 disposition label mismatch",
    )
    require(
        disposition.get("historical_original", {}).get("status")
        == "CONFIRMED_ORIGINAL_SOURCE_MISMATCH_IMMUTABLE",
        "historical original failure state mismatch",
    )
    require(
        disposition.get("gates", {}).get("STOP_NEW_NATIVE_SOAK_DISPATCH") is True,
        "native dispatch hold is not preserved in v206",
    )
    require(
        disposition.get("corrected", {}).get("normative_oracle_blob")
        == ADA_SOURCE_BLOBS["src/normative_oracle.adb"],
        "v206 normative source blob differs",
    )
    require(
        disposition.get("corrected", {}).get("weave_body_blob")
        == ADA_SOURCE_BLOBS["src/canonical_full_weave_gmp_v164.adb"],
        "v206 weave source blob differs",
    )

    records = [
        row for row in disposition["reconciled"]["records"]
        if row.get("source") in {"v204", "v205"}
    ]
    require(len(records) == 9, "v206 does not contain exactly nine frozen cases")
    pairs = [(int(row["c"]), int(row["t"])) for row in records]
    require(pairs == EXPECTED_PAIRS, "v204/v205 pair order or values changed")
    require(sum(row["source"] == "v204" for row in records) == 1,
            "expected exactly one v204 case")
    require(sum(row["source"] == "v205" for row in records) == 8,
            "expected exactly eight v205 cases")
    require(all(len(row["fields"]) == 5 for row in records),
            "v206 expected field count is not five")

    identity = {
        "branch": BRANCH,
        "head": head,
        "baseline": BASE,
        "changed_paths": changed,
        "ref41_commit": REF41_COMMIT,
        "ref41_blob": REF41_BLOB,
        "ref41_bytes": REF41_BYTES,
        "ref41_sha256": REF41_SHA256,
        "v206_commit": V206_COMMIT,
        "v206_blob": V206_BLOB,
        "v206_sha256": sha256(v206_bytes),
        "ada_source_blobs_read_only": ADA_SOURCE_BLOBS,
        "ada_native_calls": 0,
        "ada_calendar_calls": 0,
        "python_reference_calls_planned": 9,
        "soak_years": 0,
    }
    write_json(EVIDENCE / "source-lock.json", identity)
    return identity, {"disposition": disposition, "records": records}


def main() -> int:
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    set_limits()
    signal.signal(signal.SIGALRM, alarm_handler)
    signal.alarm(900)
    started = time.monotonic()
    run_file = EVIDENCE / "RUN_STARTED_ONCE"
    with run_file.open("x", encoding="ascii") as handle:
        handle.write(os.environ.get("GITHUB_SHA", "missing") + "\n")
        handle.flush()
        os.fsync(handle.fileno())

    result = {
        "status": "FAIL_CLOSED",
        "python_reference_calls": 0,
        "ada_native_calls": 0,
        "ada_calendar_calls": 0,
        "soak_years": 0,
    }
    try:
        identity, pinned = guard_and_pin_sources()
        module = load_module(Path("ref41/tests/normative_reference.py"))
        snapshot_box: dict = {}
        case_lines = EVIDENCE / "cases.jsonl"
        case_lines.write_text("", encoding="utf-8")

        for index, row in enumerate(pinned["records"], start=1):
            calculation_day = int(row["c"])
            target_day = int(row["t"])
            expected = [int(x) for x in row["fields"]]
            captured: dict = {}
            calendar = module.NormativeCalendar()

            original_weave = calendar.choose_month_weaving

            def capture_weave(sauce_result, lengths):
                sequence = original_weave(sauce_result, lengths)
                lengths_tuple = tuple(int(x) for x in lengths)
                sequence_tuple = tuple(int(x) for x in sequence)
                if "snapshot" not in snapshot_box:
                    family = module.MonthWeavingFamily(lengths_tuple)
                    count = int(family.count())
                    stream = module.ask_bowl(
                        sauce_result, 4, module.SEAL_MONTH_WEAVING
                    )
                    rank = int(module.choose_rank(stream, count))
                    require(
                        tuple(family.unrank1(rank)) == sequence_tuple,
                        "captured REF-41 count/rank/unrank self-check failed",
                    )
                    lower_bound = math.prod(x - 1 for x in lengths_tuple)
                    snapshot = {
                        "month_count": len(lengths_tuple),
                        "year_length": sum(lengths_tuple),
                        "month_lengths": list(lengths_tuple),
                        "global_weave_count": str(count),
                        "global_weave_count_digits": len(str(count)),
                        "global_weave_rank": str(rank),
                        "global_weave_rank_digits": len(str(rank)),
                        "weave_length": len(sequence_tuple),
                        "weave_sha256_ascii_comma_separated": sha256(
                            ",".join(map(str, sequence_tuple)).encode("ascii")
                        ),
                        "weave": list(sequence_tuple),
                        "v312_full_state_reachable_vector_lower_bound": str(
                            lower_bound
                        ),
                        "v312_full_state_lower_bound_digits": len(str(lower_bound)),
                        "v312_full_state_lower_bound_bits": lower_bound.bit_length(),
                        "v312_lower_bound_proof": (
                            "After opening all labels once, each remaining coordinate "
                            "r_i can independently take every integer 1..L_i-1. "
                            "Every such vector is reachable by consuming L_i-r_i "
                            "additional occurrences while leaving at least one "
                            "occurrence of each label. Thus the memoized full-state "
                            "DP has at least product(L_i-1) distinct states with "
                            "opened=month_count and closed=0."
                        ),
                    }
                    snapshot_box["snapshot"] = snapshot
                else:
                    prior = snapshot_box["snapshot"]
                    require(
                        list(lengths_tuple) == prior["month_lengths"],
                        "month lengths changed across same-year Python calls",
                    )
                    require(
                        len(sequence_tuple) == prior["weave_length"]
                        and sha256(
                            ",".join(map(str, sequence_tuple)).encode("ascii")
                        )
                        == prior["weave_sha256_ascii_comma_separated"],
                        "Python weave changed across same-year calls",
                    )
                captured["month_lengths"] = list(lengths_tuple)
                captured["weave_sha256"] = sha256(
                    ",".join(map(str, sequence_tuple)).encode("ascii")
                )
                return sequence

            calendar.choose_month_weaving = capture_weave
            original_build = calendar.build_year_structure

            def capture_build(calculation_day, year):
                structure = original_build(calculation_day, year)
                captured["year_structure"] = {
                    "year_number": int(year.number),
                    "open_gate_day": int(year.open_gate_day),
                    "close_gate_day": int(year.close_gate_day),
                    "year_length": int(year.close_gate_day - year.open_gate_day),
                    "month_count": int(structure.month_count),
                    "month_lengths": [int(x) for x in structure.month_lengths],
                    "weave_length": len(structure.month_weaving),
                    "month_name_indices": [int(x) for x in structure.month_name_indices],
                }
                return structure

            calendar.build_year_structure = capture_build

            case_started = time.monotonic()
            ids = calendar.calendar_date_ids(calculation_day, target_day)
            actual = [
                int(ids.year_number),
                int(ids.cutlet_name_index),
                int(ids.day_in_cutlet),
                int(ids.month_name_index),
                int(ids.day_in_month),
            ]
            require(len(actual) == 5, "REF-41 returned wrong field count")
            require(4900 <= actual[0] <= 5100, "year outside accepted domain")
            require(1 <= actual[1] <= 17, "cutlet index outside accepted domain")
            require(1 <= actual[2] <= 5778, "cutlet day outside accepted domain")
            require(1 <= actual[3] <= 47, "month index outside accepted domain")
            require(1 <= actual[4] <= 123, "month day outside accepted domain")
            structure = captured.get("year_structure")
            require(structure is not None, "REF-41 structure capture missing")
            require(structure["year_number"] == 5000, "unexpected year in target")
            require(structure["month_count"] == 45, "expected 45-month geometry absent")
            require(structure["year_length"] == 4244, "expected 4,244-day geometry absent")
            require(structure["weave_length"] == 4244, "REF-41 weave length mismatch")
            require(actual == expected, "fresh REF-41 output differs from v206 frozen projection")

            record = {
                "case": index,
                "source": row["source"],
                "calculation_day": calculation_day,
                "target_day": target_day,
                "expected_five_fields": expected,
                "fresh_ref41_five_fields": actual,
                "field_matches": [a == e for a, e in zip(actual, expected)],
                "status": "PASS",
                "elapsed_seconds": round(time.monotonic() - case_started, 6),
                "year_structure": structure,
                "weave_sha256": captured["weave_sha256"],
            }
            with case_lines.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")
                handle.flush()
                os.fsync(handle.fileno())

            result["python_reference_calls"] += 1
            result["last_completed_case"] = index
            del calendar
            gc.collect()

        snapshot = snapshot_box.get("snapshot")
        require(snapshot is not None, "full Python weave snapshot missing")
        require(result["python_reference_calls"] == 9, "not all nine Python calls completed")
        require(sum(
            len(json.loads(line)["field_matches"])
            for line in case_lines.read_text(encoding="utf-8").splitlines()
        ) == 45, "expected exactly 45 field comparisons")
        write_json(EVIDENCE / "weave-snapshot.json", snapshot)

        result.update({
            "status": "PASS_REF41_NINE_FRESH_NO_ADA",
            "pairs": 9,
            "fields": 45,
            "all_fields_match_v206": True,
            "month_count": snapshot["month_count"],
            "year_length": snapshot["year_length"],
            "weave_count_digits": snapshot["global_weave_count_digits"],
            "weave_rank_digits": snapshot["global_weave_rank_digits"],
            "v312_full_state_lower_bound_digits":
                snapshot["v312_full_state_lower_bound_digits"],
            "elapsed_seconds": round(time.monotonic() - started, 6),
            "identity": identity,
        })
        write_json(EVIDENCE / "result.json", result)
        print("REF41_NINE_CASES=9/9")
        print("REF41_FIVE_FIELDS=45/45")
        print("ADA_NATIVE_CALLS=0")
        print("ADA_CALENDAR_CALLS=0")
        print("SOAK_YEARS=0")
        print("V329V3_REF41_NINE_FRESH_PASS_NO_ADA")
        return 0
    except BaseException as exc:
        result.update({
            "status": "FAIL_CLOSED",
            "failure_type": type(exc).__name__,
            "failure": str(exc),
            "elapsed_seconds": round(time.monotonic() - started, 6),
        })
        write_json(EVIDENCE / "result.json", result)
        raise
    finally:
        signal.alarm(0)


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] != "--run-once":
        raise SystemExit("usage: issue29_ref41_nine_fresh.py --run-once")
    raise SystemExit(main())
