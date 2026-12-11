from __future__ import annotations

import csv
import hashlib
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path

FIXTURE_SHA256 = "0447c2e163d0bc3172f3c8704b18b337c4e7e0218c05aded14f6111bf42b8eba"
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
        raise AssertionError(f"{label}: missing or malformed integer {value!r}")
    try:
        number = Decimal(value)
    except InvalidOperation as exc:
        raise AssertionError(f"{label}: invalid numeric value {value!r}") from exc
    if not number.is_finite() or number != number.to_integral_value():
        raise AssertionError(f"{label}: expected finite integer, got {value!r}")
    return int(number)


def optional_integer(value: str, label: str) -> int | None:
    if value in (None, "", "NULL"):
        return None
    try:
        return integer(value, label)
    except AssertionError:
        return None


def verify_fixture(path: Path) -> list[tuple[int, int, int]]:
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    assert digest == FIXTURE_SHA256, (digest, FIXTURE_SHA256)
    with path.open("r", encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        assert reader.fieldnames == ["label", "yr", "o", "k"], reader.fieldnames
        all_rows = list(reader)
    real = [
        (int(row["yr"]), int(row["o"]), int(row["k"]))
        for row in all_rows
        if row["label"] == "real"
    ]
    assert real == EXPECTED_REAL_YEARS, real
    assert len(all_rows) == 8 and sum(row["label"] == "synthetic" for row in all_rows) == 5
    assert real[0][2] == real[1][1]
    assert real[1][2] == real[2][1]
    return real


def expected_targets(
    years: list[tuple[int, int, int]]
) -> dict[str, tuple[str, int, int]]:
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


def verify_finite(
    root: Path, years: list[tuple[int, int, int]]
) -> tuple[int, int]:
    rows = read_csv(root, "finite_results.csv")
    expected = expected_targets(years)
    assert len(rows) == 12, len(rows)
    actual = {row["label"]: row for row in rows}
    assert len(actual) == 12 and set(actual) == set(expected), set(actual)

    normalized: dict[str, dict[str, int | None]] = {}
    mismatches: set[str] = set()
    for label, (boundary, day, offset) in expected.items():
        row = actual[label]
        assert row["boundary_label"] == boundary, (label, row)
        assert integer(row["boundary_day"], f"{label}.boundary_day") == day
        assert integer(row["offset"], f"{label}.offset") == offset
        target = day + offset
        assert integer(row["target"], f"{label}.target") == target
        assert row["production_status"] == "OK", (
            label, row["production_status"], row["production_stderr"]
        )
        assert row["reference_warm_status"] == "OK", (
            label, row["reference_warm_status"], row["reference_warm_stderr"]
        )
        assert row["reference_status"] == "OK", (
            label, row["reference_status"], row["reference_stderr"]
        )
        assert row["production_exit_code"] == "0", (label, row["production_exit_code"])
        assert row["reference_warm_exit_code"] == "0", (
            label, row["reference_warm_exit_code"]
        )
        assert row["reference_exit_code"] == "0", (label, row["reference_exit_code"])

        prod_i = optional_integer(row["production_index"], f"{label}.production_index")
        prod_prev = optional_integer(
            row["production_previous_gate_day"], f"{label}.production_previous_gate_day"
        )
        prod_next = optional_integer(
            row["production_next_gate_day"], f"{label}.production_next_gate_day"
        )
        warm_i = integer(row["reference_warm_index"], f"{label}.reference_warm_index")
        ref_i = integer(row["reference_index"], f"{label}.reference_index")
        ref_prev = integer(
            row["reference_previous_gate_day"], f"{label}.reference_previous_gate_day"
        )
        ref_next = integer(
            row["reference_next_gate_day"], f"{label}.reference_next_gate_day"
        )

        # Reference-cache outputs are the independent oracle and must be self-consistent.
        assert warm_i == ref_i, (label, warm_i, ref_i)
        assert ref_prev <= target < ref_next, (label, target, ref_prev, ref_next)
        assert ref_prev < ref_next, (label, ref_prev, ref_next)

        if (
            prod_i is None
            or prod_prev is None
            or prod_next is None
            or prod_i != ref_i
            or prod_prev != ref_prev
            or prod_next != ref_next
            or not (prod_prev <= target < prod_next)
            or not (prod_prev < prod_next)
        ):
            mismatches.add(label)

        normalized[label] = {
            "target": target,
            "production_index": prod_i,
            "production_previous": prod_prev,
            "production_next": prod_next,
            "reference_index": ref_i,
            "reference_previous": ref_prev,
            "reference_next": ref_next,
        }

    # ஒவ்வொரு எல்லையிலும் d-1, d, d+1 ஆகிய மூன்று குறியீடுகளின் தொடர்ச்சியைச் சரிபார்க்கவும்.
    for boundary, day in [
        ("4999_open", years[0][1]),
        ("4999_5000_shared", years[0][2]),
        ("5000_5001_shared", years[1][2]),
        ("5001_close", years[2][2]),
    ]:
        before = normalized[f"{boundary}_m1"]
        exact = normalized[f"{boundary}_at"]
        after = normalized[f"{boundary}_p1"]

        ref_continuity = (
            exact["reference_index"] == before["reference_index"] + 1
            and after["reference_index"] == exact["reference_index"]
            and exact["reference_previous"] == day
            and before["reference_next"] == day
            and after["reference_previous"] == day
        )
        assert ref_continuity, (boundary, before, exact, after)

        prod_continuity = (
            before["production_index"] is not None
            and exact["production_index"] is not None
            and after["production_index"] is not None
            and before["production_previous"] is not None
            and exact["production_previous"] is not None
            and after["production_previous"] is not None
            and before["production_next"] is not None
            and exact["production_next"] is not None
            and after["production_next"] is not None
            and exact["production_index"] == before["production_index"] + 1
            and after["production_index"] == exact["production_index"]
            and exact["production_previous"] == day
            and before["production_next"] == day
            and after["production_previous"] == day
        )
        if not prod_continuity:
            mismatches.add(f"{boundary}_continuity")

    return len(rows), len(mismatches)


def verify_receipts(
    root: Path,
    filename: str,
    inputs: tuple[str, ...],
    expected_status: str | None,
) -> list[dict[str, str]]:
    rows = read_csv(root, filename)
    expected = {(function, value) for function in FUNCTIONS for value in inputs}
    actual = {(row["function"], row["input"]) for row in rows}
    assert len(rows) == len(expected), (filename, len(rows), len(expected))
    assert actual == expected, (filename, actual, expected)
    for row in rows:
        assert row["status"] in {
            "NULL", "NON_NULL", "STATEMENT_TIMEOUT", "WATCHDOG_TIMEOUT",
            "SQL_ERROR", "EMPTY_OUTPUT"
        }, (filename, row)
        if row["status"] in {"SQL_ERROR", "EMPTY_OUTPUT"}:
            raise AssertionError(f"{filename}: probe did not produce a valid receipt: {row!r}")
        if expected_status is not None:
            assert row["status"] == expected_status, (filename, row)
        if row["status"] == "NULL":
            assert row["exit_code"] == "0" and row["stdout"].strip() == "NULL", (
                filename, row
            )
        if row["status"] == "NON_NULL":
            assert row["exit_code"] == "0" and row["stdout"].strip() not in ("", "NULL"), (
                filename, row
            )
        elapsed = Decimal(row["elapsed_ms"])
        if filename == "control_receipts.csv":
            assert elapsed < Decimal("2000"), (filename, row)
        if row["status"] in {"STATEMENT_TIMEOUT", "WATCHDOG_TIMEOUT"}:
            assert row["exit_code"] != "0" and elapsed <= Decimal("5000"), (
                filename, row
            )
    return rows


def main() -> int:
    root = Path(sys.argv[1])
    years = verify_fixture(root / "discovery18_years.csv")
    finite_count, finite_mismatches = verify_finite(root, years)
    nonfinite = verify_receipts(
        root, "nonfinite_receipts.csv", ("NaN", "Infinity", "-Infinity"), None
    )
    verify_receipts(root, "control_receipts.csv", ("NULL", "0.5"), "NULL")

    timeouts = sum(
        row["status"] in {"STATEMENT_TIMEOUT", "WATCHDOG_TIMEOUT"} for row in nonfinite
    )
    non_null = sum(row["status"] == "NON_NULL" for row in nonfinite)
    assert (
        timeouts + non_null + sum(row["status"] == "NULL" for row in nonfinite) == 9
    )

    print("DISCOVERY19_FIXTURE=PASS YEARS=3 SOURCE=STAGE36")
    print(f"DISCOVERY19_FINITE_RECEIPTS=PASS TARGETS={finite_count}")
    print(f"DISCOVERY19_FINITE_MISMATCHES={finite_mismatches}")
    print("DISCOVERY19_REFERENCE_INTERVAL_ORACLE=PASS TARGETS=12")
    print("DISCOVERY19_SHARED_BOUNDARIES=PASS COUNT=2")
    print("DISCOVERY19_NONFINITE_RECEIPTS=PASS COUNT=9")
    print(f"DISCOVERY19_NONFINITE_DEFECTS=TIMEOUTS:{timeouts} NON_NULL:{non_null}")
    print("DISCOVERY19_CONTROLS=PASS COUNT=6")

    if finite_mismatches or timeouts or non_null:
        classification = "ACCEPTED_EXPECTED_RED"
    else:
        classification = "ACCEPTED_GREEN_NO_DEFECT"
    print(f"DISCOVERY19_CLASSIFICATION={classification}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
