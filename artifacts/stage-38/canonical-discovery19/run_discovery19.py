from __future__ import annotations

import argparse
import csv
import hashlib
import subprocess
import time
from pathlib import Path
from typing import Any

FIXTURE_SHA256 = "0447c2e163d0bc3172f3c8704b18b337c4e7e0218c05aded14f6111bf42b8eba"
EXPECTED_REAL_YEARS = [
    (4999, -15061829, -15057703),
    (5000, -15057703, -15053459),
    (5001, -15053459, -15047892),
]
FUNCTIONS = (
    "gate_index_at_or_before",
    "gate_index_at_or_after",
    "exact_gate_index",
)


def read_real_years(path: Path) -> list[tuple[int, int, int]]:
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != FIXTURE_SHA256:
        raise AssertionError(f"Stage36 fixture SHA-256 mismatch: {digest}")
    with path.open("r", encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != ["label", "yr", "o", "k"]:
            raise AssertionError(f"Unexpected Stage36 fixture header: {reader.fieldnames!r}")
        rows = list(reader)
    real = [
        (int(row["yr"]), int(row["o"]), int(row["k"]))
        for row in rows
        if row["label"] == "real"
    ]
    if real != EXPECTED_REAL_YEARS:
        raise AssertionError(f"Unexpected real Stage36 rows: {real!r}")
    if len(rows) != 8 or sum(row["label"] == "synthetic" for row in rows) != 5:
        raise AssertionError("Stage36 snapshot shape changed; synthetic rows are not used")
    return real


def decode(value: str | bytes | None) -> str:
    if value is None:
        return ""
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    return value


def run_psql(
    container: str,
    database: str,
    sql: str,
    statement_timeout_ms: int,
    external_timeout_seconds: float,
) -> dict[str, Any]:
    command = [
        "docker", "exec", "-e",
        f"PGOPTIONS=-c statement_timeout={statement_timeout_ms}",
        "-u", "postgres", container, "psql", "-X", "-A", "-t",
        "-v", "ON_ERROR_STOP=1", "-d", database, "-c", sql,
    ]
    started = time.monotonic()
    try:
        completed = subprocess.run(
            command,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=external_timeout_seconds,
            check=False,
        )
        stdout = completed.stdout.strip()
        stderr = completed.stderr.strip()
        exit_code: int | None = completed.returncode
        combined = f"{stdout}\n{stderr}".lower()
        if completed.returncode == 0:
            status = "OK"
        elif "statement timeout" in combined or "canceling statement" in combined:
            status = "STATEMENT_TIMEOUT"
        else:
            status = "SQL_ERROR"
    except subprocess.TimeoutExpired as exc:
        stdout = decode(exc.stdout).strip()
        stderr = decode(exc.stderr).strip()
        exit_code = None
        status = "WATCHDOG_TIMEOUT"
    elapsed_ms = round((time.monotonic() - started) * 1000, 3)
    return {
        "exit_code": exit_code,
        "stdout": stdout,
        "stderr": stderr,
        "elapsed_ms": elapsed_ms,
        "status": status,
    }


def parse_triplet(stdout: str) -> tuple[str, str, str]:
    lines = [line.strip() for line in stdout.splitlines() if line.strip()]
    if len(lines) != 1:
        return "", "", ""
    parts = lines[0].split("|")
    if len(parts) != 3:
        return "", "", ""
    return parts[0], parts[1], parts[2]


def parse_single(stdout: str) -> str:
    lines = [line.strip() for line in stdout.splitlines() if line.strip()]
    return lines[0] if len(lines) == 1 else ""


def probe_status(result: dict[str, Any]) -> str:
    if result["status"] == "WATCHDOG_TIMEOUT":
        return "WATCHDOG_TIMEOUT"
    if result["status"] == "STATEMENT_TIMEOUT":
        return "STATEMENT_TIMEOUT"
    if result["status"] != "OK":
        return "SQL_ERROR"
    value = result["stdout"].strip()
    if value == "NULL":
        return "NULL"
    if not value:
        return "EMPTY_OUTPUT"
    return "NON_NULL"


def write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, Any]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def run_finite(
    container: str, evidence: Path, years: list[tuple[int, int, int]]
) -> list[dict[str, Any]]:
    boundaries = [
        ("4999_open", years[0][1]),
        ("4999_5000_shared", years[0][2]),
        ("5000_5001_shared", years[1][2]),
        ("5001_close", years[2][2]),
    ]
    offsets = ((-1, "m1"), (0, "at"), (1, "p1"))
    rows: list[dict[str, Any]] = []

    for boundary_label, boundary_day in boundaries:
        for offset, offset_label in offsets:
            target = boundary_day + offset
            label = f"{boundary_label}_{offset_label}"
            production_sql = (
                "SELECT COALESCE(q.i::text,'NULL') || '|' || "
                "COALESCE(pastafari_sql_tamil.gate_day(q.i)::text,'NULL') || '|' || "
                "COALESCE(pastafari_sql_tamil.gate_day(q.i+1)::text,'NULL') "
                f"FROM (SELECT pastafari_sql_tamil.gate_index_at_or_before({target}::numeric) AS i) AS q;"
            )
            production = run_psql(container, "candidate_prod", production_sql, 120000, 125.0)
            production_index, production_prev, production_next = parse_triplet(production["stdout"])

            reference_warm_sql = (
                "SELECT COALESCE("
                f"pastafari_sql_tamil_test.gate_index_at_or_before({target}::numeric)::text,"
                "'NULL');"
            )
            reference_warm = run_psql(
                container, "differential_ref", reference_warm_sql, 120000, 125.0
            )
            reference_warm_index = parse_single(reference_warm["stdout"])

            reference_cache_sql = (
                "SELECT COALESCE((SELECT max(gate_index)::text "
                "FROM pastafari_sql_tamil_test.gate_cache "
                f"WHERE gate_day<={target}::numeric),'NULL') || '|' || "
                "COALESCE((SELECT gate_day::text FROM pastafari_sql_tamil_test.gate_cache "
                f"WHERE gate_day<={target}::numeric ORDER BY gate_day DESC LIMIT 1),'NULL') || '|' || "
                "COALESCE((SELECT gate_day::text FROM pastafari_sql_tamil_test.gate_cache "
                f"WHERE gate_day>{target}::numeric ORDER BY gate_day ASC LIMIT 1),'NULL');"
            )
            reference = run_psql(
                container, "differential_ref", reference_cache_sql, 120000, 125.0
            )
            reference_index, reference_prev, reference_next = parse_triplet(reference["stdout"])

            rows.append(
                {
                    "label": label,
                    "boundary_label": boundary_label,
                    "boundary_day": boundary_day,
                    "offset": offset,
                    "target": target,
                    "production_sql": production_sql,
                    "production_status": production["status"],
                    "production_exit_code": production["exit_code"],
                    "production_stdout": production["stdout"],
                    "production_stderr": production["stderr"],
                    "production_elapsed_ms": production["elapsed_ms"],
                    "production_index": production_index,
                    "production_previous_gate_day": production_prev,
                    "production_next_gate_day": production_next,
                    "reference_warm_sql": reference_warm_sql,
                    "reference_warm_status": reference_warm["status"],
                    "reference_warm_exit_code": reference_warm["exit_code"],
                    "reference_warm_stdout": reference_warm["stdout"],
                    "reference_warm_stderr": reference_warm["stderr"],
                    "reference_warm_elapsed_ms": reference_warm["elapsed_ms"],
                    "reference_warm_index": reference_warm_index,
                    "reference_cache_sql": reference_cache_sql,
                    "reference_status": reference["status"],
                    "reference_exit_code": reference["exit_code"],
                    "reference_stdout": reference["stdout"],
                    "reference_stderr": reference["stderr"],
                    "reference_elapsed_ms": reference["elapsed_ms"],
                    "reference_index": reference_index,
                    "reference_previous_gate_day": reference_prev,
                    "reference_next_gate_day": reference_next,
                }
            )

    fields = list(rows[0].keys()) if rows else []
    write_csv(evidence / "finite_results.csv", fields, rows)
    return rows


def run_probes(
    container: str, evidence: Path
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    nonfinite_rows: list[dict[str, Any]] = []
    control_rows: list[dict[str, Any]] = []

    for function in FUNCTIONS:
        for input_label in ("NaN", "Infinity", "-Infinity"):
            sql = (
                "SELECT COALESCE("
                f"pastafari_sql_tamil.{function}('{input_label}'::numeric)::text,"
                "'NULL');"
            )
            result = run_psql(container, "candidate_prod", sql, 2000, 5.0)
            nonfinite_rows.append(
                {
                    "function": function,
                    "input": input_label,
                    "sql": sql,
                    "exit_code": result["exit_code"],
                    "stdout": result["stdout"],
                    "stderr": result["stderr"],
                    "elapsed_ms": result["elapsed_ms"],
                    "status": probe_status(result),
                }
            )

        for input_label, literal in (("NULL", "NULL::numeric"), ("0.5", "0.5::numeric")):
            sql = (
                "SELECT COALESCE("
                f"pastafari_sql_tamil.{function}({literal})::text,"
                "'NULL');"
            )
            result = run_psql(container, "candidate_prod", sql, 2000, 5.0)
            control_rows.append(
                {
                    "function": function,
                    "input": input_label,
                    "sql": sql,
                    "exit_code": result["exit_code"],
                    "stdout": result["stdout"],
                    "stderr": result["stderr"],
                    "elapsed_ms": result["elapsed_ms"],
                    "status": probe_status(result),
                }
            )

    receipt_fields = [
        "function", "input", "sql", "exit_code", "stdout", "stderr", "elapsed_ms", "status"
    ]
    write_csv(evidence / "nonfinite_receipts.csv", receipt_fields, nonfinite_rows)
    write_csv(evidence / "control_receipts.csv", receipt_fields, control_rows)
    return nonfinite_rows, control_rows


def main() -> int:
    parser = argparse.ArgumentParser(description="Stage38 DISCOVERY19 bounded SQL runner")
    parser.add_argument("--container", required=True)
    parser.add_argument("--evidence", required=True, type=Path)
    args = parser.parse_args()
    args.evidence.mkdir(parents=True, exist_ok=True)

    years = read_real_years(args.evidence / "discovery18_years.csv")
    finite_rows = run_finite(args.container, args.evidence, years)
    nonfinite_rows, control_rows = run_probes(args.container, args.evidence)

    summary = [
        "PROJECT_ID=PC-BRANCH-SQL-TAMIL",
        "STAGE36_YEARS=3",
        f"STAGE38_FINITE_TARGETS={len(finite_rows)}",
        f"STAGE38_NONFINITE_PROBES={len(nonfinite_rows)}",
        f"STAGE38_CONTROLS={len(control_rows)}",
        f"STAGE36_FIXTURE_SHA256={FIXTURE_SHA256}",
    ]
    (args.evidence / "runner-summary.txt").write_text(
        "\n".join(summary) + "\n", encoding="utf-8"
    )
    print("DISCOVERY19_RUNNER=COMPLETE")
    print(f"DISCOVERY19_FINITE_TARGETS={len(finite_rows)}")
    print(f"DISCOVERY19_NONFINITE_PROBES={len(nonfinite_rows)}")
    print(f"DISCOVERY19_CONTROLS={len(control_rows)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
