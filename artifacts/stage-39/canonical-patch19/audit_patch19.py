from __future__ import annotations

import csv
import hashlib
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path

YEARS_SHA256 = "0447c2e163d0bc3172f3c8704b18b337c4e7e0218c05aded14f6111bf42b8eba"
ACTUAL_PATH_SHA256 = "c551ec62821b873de78530c1dab3a2a955f7eeb04c0d202e154b99e934eb0fc3"
EXPECTED_REAL_YEARS = [
    (4999, -15061829, -15057703),
    (5000, -15057703, -15053459),
    (5001, -15053459, -15047892),
]
FUNCTIONS = {
    "gate_index_at_or_before",
    "gate_index_at_or_after",
    "exact_gate_index",
}


def read_csv(root: Path, name: str) -> list[dict[str, str]]:
    with (root / name).open("r", encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def integer(value: str, label: str) -> int:
    if value is None or value == "" or value.strip() != value:
        raise AssertionError(f"{label}: முழுமையற்ற அல்லது தவறான முழு எண் {value!r}")
    try:
        number = Decimal(value)
    except InvalidOperation as exc:
        raise AssertionError(f"{label}: தவறான numeric மதிப்பு {value!r}") from exc
    if not number.is_finite() or number != number.to_integral_value():
        raise AssertionError(f"{label}: வரையறுக்கப்பட்ட முழு எண் எதிர்பார்க்கப்பட்டது; கிடைத்தது {value!r}")
    return int(number)


def verify_fixtures(root: Path) -> list[tuple[int, int, int]]:
    years_path = root / "discovery18_years.csv"
    years_digest = hashlib.sha256(years_path.read_bytes()).hexdigest()
    assert years_digest == YEARS_SHA256, (years_digest, YEARS_SHA256)
    years_rows = read_csv(root, "discovery18_years.csv")
    assert years_rows and list(years_rows[0]) == ["label", "yr", "o", "k"]
    real = [
        (int(row["yr"]), int(row["o"]), int(row["k"]))
        for row in years_rows if row["label"] == "real"
    ]
    assert real == EXPECTED_REAL_YEARS, real
    assert len(years_rows) == 8
    assert sum(row["label"] == "synthetic" for row in years_rows) == 5
    assert real[0][2] == real[1][1] and real[1][2] == real[2][1]

    path_file = root / "discovery18_actual_path.csv"
    path_digest = hashlib.sha256(path_file.read_bytes()).hexdigest()
    assert path_digest == ACTUAL_PATH_SHA256, (path_digest, ACTUAL_PATH_SHA256)
    path_rows = read_csv(root, "discovery18_actual_path.csv")
    assert list(path_rows[0]) == ["c", "target", "legacy", "normative"]
    assert path_rows == [
        {"c": "-15055671", "target": "-15053459", "legacy": "5011", "normative": "5000"}
    ]
    return real


def expected_targets(years: list[tuple[int, int, int]]) -> dict[str, tuple[str, int, int]]:
    boundaries = [
        ("4999_open", years[0][1]),
        ("4999_5000_shared", years[0][2]),
        ("5000_5001_shared", years[1][2]),
        ("5001_close", years[2][2]),
    ]
    result: dict[str, tuple[str, int, int]] = {}
    for boundary, day in boundaries:
        for offset, suffix in ((-1, "m1"), (0, "at"), (1, "p1")):
            result[f"{boundary}_{suffix}"] = (boundary, day, offset)
    return result


def verify_finite(root: Path, years: list[tuple[int, int, int]]) -> int:
    rows = read_csv(root, "finite_results.csv")
    expected = expected_targets(years)
    assert len(rows) == 12, len(rows)
    actual = {row["label"]: row for row in rows}
    assert len(actual) == 12 and set(actual) == set(expected), set(actual)

    normalized: dict[str, dict[str, int]] = {}
    for label, (boundary, day, offset) in expected.items():
        row = actual[label]
        assert row["boundary_label"] == boundary, (label, row)
        assert integer(row["boundary_day"], f"{label}.boundary_day") == day
        assert integer(row["offset"], f"{label}.offset") == offset
        target = day + offset
        assert integer(row["target"], f"{label}.target") == target
        for prefix in ("production", "reference"):
            assert row[f"{prefix}_status"] == "OK", (
                label, prefix, row[f"{prefix}_status"], row[f"{prefix}_stderr"]
            )
            assert row[f"{prefix}_exit_code"] == "0", (
                label, prefix, row[f"{prefix}_exit_code"]
            )
        prod_i = integer(row["production_index"], f"{label}.production_index")
        prod_prev = integer(
            row["production_previous_gate_day"], f"{label}.production_previous_gate_day"
        )
        prod_next = integer(
            row["production_next_gate_day"], f"{label}.production_next_gate_day"
        )
        ref_i = integer(row["reference_index"], f"{label}.reference_index")
        ref_prev = integer(
            row["reference_previous_gate_day"], f"{label}.reference_previous_gate_day"
        )
        ref_next = integer(
            row["reference_next_gate_day"], f"{label}.reference_next_gate_day"
        )
        assert (prod_i, prod_prev, prod_next) == (ref_i, ref_prev, ref_next), (
            label, (prod_i, prod_prev, prod_next), (ref_i, ref_prev, ref_next)
        )
        assert ref_prev <= target < ref_next and ref_prev < ref_next, (
            label, target, ref_prev, ref_next
        )
        normalized[label] = {
            "target": target,
            "production_index": prod_i,
            "production_previous": prod_prev,
            "production_next": prod_next,
            "reference_index": ref_i,
            "reference_previous": ref_prev,
            "reference_next": ref_next,
        }

    for boundary, day in [
        ("4999_open", years[0][1]),
        ("4999_5000_shared", years[0][2]),
        ("5000_5001_shared", years[1][2]),
        ("5001_close", years[2][2]),
    ]:
        before = normalized[f"{boundary}_m1"]
        exact = normalized[f"{boundary}_at"]
        after = normalized[f"{boundary}_p1"]
        for prefix in ("production", "reference"):
            assert exact[f"{prefix}_index"] == before[f"{prefix}_index"] + 1
            assert after[f"{prefix}_index"] == exact[f"{prefix}_index"]
            assert exact[f"{prefix}_previous"] == day
            assert before[f"{prefix}_next"] == day
            assert after[f"{prefix}_previous"] == day
    return len(rows)


def verify_receipts(
    root: Path, filename: str, inputs: tuple[str, ...]
) -> list[dict[str, str]]:
    rows = read_csv(root, filename)
    expected = {(function, value) for function in FUNCTIONS for value in inputs}
    actual = {(row["function"], row["input"]) for row in rows}
    assert len(rows) == len(expected), (filename, len(rows), len(expected))
    assert actual == expected, (filename, actual, expected)
    for row in rows:
        assert row["status"] == "NULL", (filename, row)
        assert row["exit_code"] == "0", (filename, row)
        assert row["stdout"].strip() == "NULL", (filename, row)
        assert Decimal(row["elapsed_ms"]) < Decimal("2000"), (filename, row)
    return rows


def verify_integrity(root: Path) -> None:
    static_check = (root / "static-check.txt").read_text(encoding="utf-8")
    assert "PATCH19_STATIC_GUARD=PASS" in static_check
    before = (root / "production-functions-before.sql").read_bytes()
    after = (root / "production-functions-after.sql").read_bytes()
    assert before == after, "சோதனைகளின்போது production function வரையறைகள் மாறின"
    assert "stage39_production_schema_isolated" in (
        root / "production-isolation-after.txt"
    ).read_text(encoding="utf-8")
    assert "stage39_reference_oracle_isolated" in (
        root / "reference-isolation-after.txt"
    ).read_text(encoding="utf-8")
    locks = (root / "source-git-locks.txt").read_text(encoding="utf-8").splitlines()
    assert len(locks) == 22, len(locks)
    assert locks[-1].endswith("sql/test/10_normative_reference.sql")
    assert sum(
        line.endswith(".sql") and not line.endswith("sql/test/10_normative_reference.sql")
        for line in locks
    ) == 21


def main() -> int:
    root = Path(sys.argv[1])
    years = verify_fixtures(root)
    finite_count = verify_finite(root, years)
    nonfinite = verify_receipts(
        root, "nonfinite_receipts.csv", ("NaN", "Infinity", "-Infinity")
    )
    controls = verify_receipts(root, "control_receipts.csv", ("NULL", "0.5"))
    verify_integrity(root)

    print("PATCH19_FIXTURES=PASS YEARS=3 ACTUAL_PATH=PASS")
    print(f"PATCH19_FINITE_RECEIPTS=PASS TARGETS={finite_count}")
    print("PATCH19_FINITE_MISMATCHES=0")
    print("PATCH19_REFERENCE_INTERVAL_ORACLE=PASS TARGETS=12")
    print("PATCH19_SHARED_BOUNDARIES=PASS COUNT=2")
    print(f"PATCH19_NONFINITE_RECEIPTS=PASS COUNT={len(nonfinite)}")
    print("PATCH19_NONFINITE_NULL=9/9")
    print("PATCH19_NONFINITE_TIMEOUTS=0")
    print(f"PATCH19_CONTROLS=PASS COUNT={len(controls)}")
    print("PATCH19_STATIC_GUARD=PASS")
    print("PATCH19_PRODUCTION_FUNCTIONS_UNCHANGED=PASS")
    print("PATCH19_SOURCE_GIT_LOCKS=21/21")
    print("PATCH19_CLASSIFICATION=ACCEPTED_GREEN")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
