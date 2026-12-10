#!/usr/bin/env python3
"""Fail-closed verifier for two frozen-source full-range year-boundary streams.

Does not import, compile, or execute either calendar engine. It validates
already-produced JSONL streams and emits a canonical manifest only on full match.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
from typing import Any, BinaryIO

SCHEMA = "PASTAFARI_FULL_RANGE_BOUNDARY_STREAM_V001/1"
MANIFEST_SCHEMA = "PASTAFARI_CANONICAL_BOUNDARY_MANIFEST_V001/1"
C = "-15055671"
FIRST_YEAR, LAST_YEAR = 0, 9999
YEAR_COUNT = 10000
YEAR_MIN, YEAR_MAX = 252, 5778
GAP_MIN, GAP_MAX = 42, 963
DECIMAL = re.compile(r"^(?:0|-?[1-9][0-9]*)$")

SOURCES = {
    "PYTHON_REF41": {
        "source_commit": "0e4e75886dea4f4c7e0b6e39cce79e1d66f046f4",
        "source_path": "tests/normative_reference.py",
        "source_sha256": "75d56765b45892940326f67bd85a2c7c9874c01e43b49ee3553c9f6192d94378",
        "source_blob_sha1": None,
    },
    "KOTLIN_PROD_CY": {
        "source_commit": "0c703446d8a3b7435698bd16402ac5fa30e461c9",
        "source_path": "src/main/kotlin/pastafari/ProductionYearNavigator.kt",
        "source_sha256": None,
        "source_blob_sha1": "60a883d078e6ab2d3bdd8cf8958d91bb7025a9de",
    },
}
HEADER_KEYS = {
    "record_type", "schema", "source_id", "source_commit", "source_path",
    "source_sha256", "source_blob_sha1", "calculation_day", "first_year",
    "last_year", "year_count",
}
ROW_KEYS = {
    "record_type", "calculation_day", "year", "open_gate_index",
    "close_gate_index", "open_gate_day", "close_gate_day",
    "first_target_day", "last_target_day", "length_days", "gate_days",
}


class EvidenceError(ValueError):
    def __init__(self, code: str, detail: str):
        super().__init__(f"{code}: {detail}")
        self.code = code


def no_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def parse_record(raw: bytes, label: str, line: int) -> dict[str, Any]:
    if not raw.endswith(b"\n") or raw.endswith(b"\r\n"):
        raise EvidenceError("E_LINE_TERMINATOR", f"{label}:{line}: expected LF")
    try:
        value = json.loads(raw.decode("utf-8"), object_pairs_hook=no_duplicate_keys)
    except (UnicodeError, json.JSONDecodeError, ValueError) as exc:
        raise EvidenceError("E_JSON", f"{label}:{line}: {exc}") from exc
    if not isinstance(value, dict):
        raise EvidenceError("E_RECORD_TYPE", f"{label}:{line}: expected object")
    return value


def decimal(row: dict[str, Any], key: str, label: str, line: int) -> int:
    value = row.get(key)
    if not isinstance(value, str) or not DECIMAL.fullmatch(value):
        raise EvidenceError("E_DECIMAL", f"{label}:{line}: noncanonical {key}")
    return int(value)


def validate_header(header: dict[str, Any], source_id: str, label: str) -> None:
    if set(header) != HEADER_KEYS:
        raise EvidenceError("E_HEADER_FIELDS", f"{label}: unexpected fields")
    expected = SOURCES.get(source_id)
    if expected is None or header["source_id"] != source_id:
        raise EvidenceError("E_SOURCE_ID", f"{label}: wrong source id")
    if header["record_type"] != "header" or header["schema"] != SCHEMA:
        raise EvidenceError("E_HEADER_SCHEMA", f"{label}: wrong schema")
    for key, value in expected.items():
        if header[key] != value:
            raise EvidenceError("E_SOURCE_PIN", f"{label}: {key} differs from frozen pin")
    if header["calculation_day"] != C:
        raise EvidenceError("E_CALCULATION_DAY", f"{label}: c is not fixed")
    if type(header["first_year"]) is not int or header["first_year"] != FIRST_YEAR:
        raise EvidenceError("E_YEAR_RANGE", f"{label}: wrong first year")
    if type(header["last_year"]) is not int or header["last_year"] != LAST_YEAR:
        raise EvidenceError("E_YEAR_RANGE", f"{label}: wrong last year")
    if type(header["year_count"]) is not int or header["year_count"] != YEAR_COUNT:
        raise EvidenceError("E_YEAR_COUNT", f"{label}: wrong year count")


class Stream:
    def __init__(self, path: Path, source_id: str):
        self.path = path
        self.label = str(path)
        self.file: BinaryIO = path.open("rb")
        self.hash = hashlib.sha256()
        self.line = 0
        self.count = 0
        try:
            raw = self.file.readline()
            if not raw:
                raise EvidenceError("E_EMPTY_STREAM", self.label)
            self.hash.update(raw)
            self.line = 1
            self.header = parse_record(raw, self.label, self.line)
            validate_header(self.header, source_id, self.label)
        except Exception:
            self.close()
            raise

    def read_year(self, expected_year: int, previous: dict[str, Any] | None):
        raw = self.file.readline()
        if not raw:
            raise EvidenceError("E_MISSING_YEAR", f"{self.label}: missing {expected_year}")
        self.line += 1
        self.hash.update(raw)
        row = parse_record(raw, self.label, self.line)
        if set(row) != ROW_KEYS or row["record_type"] != "year":
            raise EvidenceError("E_ROW_FIELDS", f"{self.label}:{self.line}: wrong year row")
        if row["calculation_day"] != C:
            raise EvidenceError("E_CALCULATION_DAY", f"{self.label}:{self.line}: c changed")

        keys = (
            "year", "open_gate_index", "close_gate_index", "open_gate_day",
            "close_gate_day", "first_target_day", "last_target_day", "length_days",
        )
        n = {key: decimal(row, key, self.label, self.line) for key in keys}
        if n["year"] != expected_year:
            raise EvidenceError("E_YEAR_ORDER", f"{self.label}:{self.line}: expected {expected_year}, got {n['year']}")

        gates = row["gate_days"]
        if not isinstance(gates, list) or len(gates) < 7:
            raise EvidenceError("E_GATE_VECTOR", f"{self.label}:{self.line}: need at least 7 gate days")
        gv = []
        for i, value in enumerate(gates):
            if not isinstance(value, str) or not DECIMAL.fullmatch(value):
                raise EvidenceError("E_GATE_DECIMAL", f"{self.label}:{self.line}: invalid gate_days[{i}]")
            gv.append(int(value))
        span = n["close_gate_index"] - n["open_gate_index"]
        if span < 6 or span != len(gv) - 1:
            raise EvidenceError("E_GATE_INDEX_SPAN", f"{self.label}:{self.line}: gate index/vector mismatch")
        if n["open_gate_index"] >= n["close_gate_index"]:
            raise EvidenceError("E_GATE_ORDER", f"{self.label}:{self.line}: reversed indexes")
        if gv[0] != n["open_gate_day"] or gv[-1] != n["close_gate_day"]:
            raise EvidenceError("E_GATE_ENDPOINT", f"{self.label}:{self.line}: gate endpoints differ")
        gaps = [b - a for a, b in zip(gv, gv[1:])]
        if any(g < GAP_MIN or g > GAP_MAX for g in gaps):
            raise EvidenceError("E_GATE_GAP_RANGE", f"{self.label}:{self.line}: gap outside 42..963")
        length = n["close_gate_day"] - n["open_gate_day"]
        if length != n["length_days"]:
            raise EvidenceError("E_LENGTH_ARITHMETIC", f"{self.label}:{self.line}: length arithmetic mismatch")
        if not YEAR_MIN <= length <= YEAR_MAX:
            raise EvidenceError("E_YEAR_LENGTH_RANGE", f"{self.label}:{self.line}: {length} outside 252..5778")
        if n["first_target_day"] != n["open_gate_day"] + 1:
            raise EvidenceError("E_FIRST_TARGET", f"{self.label}:{self.line}: first day must be open+1")
        if n["last_target_day"] != n["close_gate_day"]:
            raise EvidenceError("E_LAST_TARGET", f"{self.label}:{self.line}: last day must equal close")
        if previous is not None:
            if (previous["close_gate_index"] != row["open_gate_index"]
                    or previous["close_gate_day"] != row["open_gate_day"]
                    or previous["gate_days"][-1] != row["gate_days"][0]):
                raise EvidenceError("E_YEAR_CONTIGUITY", f"{self.label}:{self.line}: discontinuity before {expected_year}")
        self.count += 1
        return row

    def finish(self):
        if self.file.readline():
            raise EvidenceError("E_EXTRA_RECORD", f"{self.label}: extra rows after {LAST_YEAR}")
        return self.hash.hexdigest()

    def close(self):
        self.file.close()


def canonical_header():
    return {
        "record_type": "header",
        "schema": MANIFEST_SCHEMA,
        "calculation_day": C,
        "first_year": FIRST_YEAR,
        "last_year": LAST_YEAR,
        "year_count": YEAR_COUNT,
        "year_min_days": YEAR_MIN,
        "year_max_days": YEAR_MAX,
        "gate_gap_min": GAP_MIN,
        "gate_gap_max": GAP_MAX,
        "sources": [{"source_id": sid, **pin} for sid, pin in SOURCES.items()],
        "algorithmic_independence_certified": False,
        "canonical_oracle_certified": False,
    }


def verify(python_path: Path, kotlin_path: Path, manifest_path: Path):
    part = Path(str(manifest_path) + ".part")
    if manifest_path.exists() or part.exists():
        raise EvidenceError("E_OUTPUT_EXISTS", str(manifest_path))
    py = Stream(python_path, "PYTHON_REF41")
    try:
        kt = Stream(kotlin_path, "KOTLIN_PROD_CY")
    except Exception:
        py.close()
        raise
    manifest_hash = hashlib.sha256()
    gaps_compared = 0
    try:
        with part.open("xb") as out:
            def write(obj):
                raw = (json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":")) + "\n").encode()
                out.write(raw)
                manifest_hash.update(raw)

            write(canonical_header())
            py_prev = kt_prev = None
            for year in range(FIRST_YEAR, LAST_YEAR + 1):
                a = py.read_year(year, py_prev)
                b = kt.read_year(year, kt_prev)
                if a != b:
                    field = next((k for k in sorted(ROW_KEYS) if a.get(k) != b.get(k)), "unknown")
                    raise EvidenceError("E_SOURCE_MISMATCH", f"year {year}, field {field}")
                write(a)
                gaps_compared += len(a["gate_days"]) - 1
                py_prev = kt_prev = a
            py_sha, kt_sha = py.finish(), kt.finish()
            out.flush()
            os.fsync(out.fileno())
        os.rename(part, manifest_path)
        return {
            "schema": "PASTAFARI_FULL_RANGE_BOUNDARY_VERDICT_V001/1",
            "status": "FULL_RANGE_TWO_SOURCE_BOUNDARIES_MATCH_NOT_INDEPENDENT_ORACLE_CERTIFIED",
            "calculation_day": C,
            "first_year": FIRST_YEAR,
            "last_year": LAST_YEAR,
            "years_compared": YEAR_COUNT,
            "gate_intervals_compared": gaps_compared,
            "python_stream_sha256": py_sha,
            "kotlin_stream_sha256": kt_sha,
            "canonical_manifest_sha256": manifest_hash.hexdigest(),
            "canonical_manifest_file": manifest_path.name,
            "algorithmic_independence_certified": False,
            "canonical_oracle_certified": False,
            "annual_credit": 0,
            "admitted_engines": 0,
            "converter_date_calls": 0,
            "soak_started": False,
            "main_modified": False,
        }
    finally:
        py.close()
        kt.close()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--python", type=Path, required=True)
    p.add_argument("--kotlin", type=Path, required=True)
    p.add_argument("--manifest", type=Path, required=True)
    p.add_argument("--verdict", type=Path, required=True)
    args = p.parse_args()
    try:
        resolved = [p.resolve() for p in (args.python, args.kotlin, args.manifest, args.verdict)]
        if len(set(resolved)) != len(resolved):
            raise EvidenceError("E_PATH_COLLISION", "input, manifest and verdict paths must be distinct")
        if args.verdict.exists():
            raise EvidenceError("E_OUTPUT_EXISTS", str(args.verdict))
        result = verify(args.python, args.kotlin, args.manifest)
        result["verdict_file"] = args.verdict.name
        with args.verdict.open("x", encoding="utf-8", newline="\n") as f:
            json.dump(result, f, sort_keys=True, indent=2, ensure_ascii=False)
            f.write("\n")
        print(json.dumps(result, sort_keys=True, ensure_ascii=False))
        return 0
    except (OSError, EvidenceError) as exc:
        failure = {
            "schema": "PASTAFARI_FULL_RANGE_BOUNDARY_VERDICT_V001/1",
            "status": "INVALID_OR_MISMATCHED_BOUNDARY_EVIDENCE",
            "error": str(exc),
            "partial_manifest_file": Path(str(args.manifest) + ".part").name if Path(str(args.manifest) + ".part").exists() else None,
            "annual_credit": 0,
            "admitted_engines": 0,
            "converter_date_calls": 0,
            "soak_started": False,
            "main_modified": False,
        }
        if not args.verdict.exists():
            with args.verdict.open("x", encoding="utf-8", newline="\n") as f:
                json.dump(failure, f, sort_keys=True, indent=2, ensure_ascii=False)
                f.write("\n")
        print(json.dumps(failure, sort_keys=True, ensure_ascii=False))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
