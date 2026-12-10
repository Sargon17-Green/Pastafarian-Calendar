from __future__ import annotations

import csv
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path


def read_rows(root: Path, name: str, expected_header: list[str]) -> list[dict[str, str]]:
    with (root / name).open("r", encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != expected_header:
            raise AssertionError((name, reader.fieldnames, expected_header))
        return list(reader)


def integer(row: dict[str, str], key: str) -> int:
    value = row[key]
    if not value or value.strip() != value:
        raise AssertionError(f"{key}: invalid integer representation {value!r}")
    try:
        number = Decimal(value)
    except InvalidOperation as exc:
        raise AssertionError(f"{key}: invalid numeric value {value!r}") from exc
    if not number.is_finite() or number != number.to_integral_value():
        raise AssertionError(f"{key}: expected a finite integer, got {value!r}")
    return int(number)


def main() -> int:
    root = Path(sys.argv[1])
    years_rows = read_rows(root, "patch18_years.csv", ["label", "yr", "o", "k"])
    targets_rows = read_rows(root, "patch18_targets.csv", ["label", "target"])
    results_rows = read_rows(
        root,
        "patch18_results.csv",
        [
            "label",
            "target",
            "expected_year",
            "expected_open",
            "expected_close",
            "actual_year",
            "actual_open",
            "actual_close",
            "legacy_guess",
        ],
    )
    actual_path_rows = read_rows(
        root, "discovery18_actual_path.csv", ["c", "target", "legacy", "normative"]
    )

    years = [
        (integer(row, "yr"), integer(row, "o"), integer(row, "k"))
        for row in years_rows
    ]
    years.sort()
    assert len(years) == 3, years
    assert [year for year, _, _ in years] == [4999, 5000, 5001], years
    assert all(open_day < close_day for _, open_day, close_day in years), years
    assert all(252 <= close_day - open_day <= 5778 for _, open_day, close_day in years), years
    assert years[0][2] == years[1][1], years
    assert years[1][2] == years[2][1], years

    assert len(actual_path_rows) == 1, actual_path_rows
    actual_path = actual_path_rows[0]
    assert integer(actual_path, "c") == -15055671, actual_path
    assert integer(actual_path, "target") == years[1][2], actual_path
    assert integer(actual_path, "legacy") == 5011, actual_path
    assert integer(actual_path, "normative") == 5000, actual_path

    expected_targets = {
        "previous_first": years[0][1] + 1,
        "previous_last": years[0][2],
        "boundary_5000_open": years[1][1],
        "year5000_first": years[1][1] + 1,
        "year5000_last": years[1][2],
        "boundary_5001_open": years[2][1],
        "year5001_first": years[2][1] + 1,
        "year5001_last": years[2][2],
    }
    expected_labels = set(expected_targets)

    assert len(targets_rows) == 8, len(targets_rows)
    targets = {row["label"]: integer(row, "target") for row in targets_rows}
    assert len(targets) == 8 and set(targets) == expected_labels, targets
    assert targets == expected_targets, (targets, expected_targets)

    assert len(results_rows) == 8, len(results_rows)
    results = {row["label"]: row for row in results_rows}
    assert len(results) == 8 and set(results) == expected_labels, results

    anchor_first_day = years[1][1] + 1
    divergences: set[str] = set()

    for label in sorted(expected_labels):
        target = expected_targets[label]
        matches = [
            (year, open_day, close_day)
            for year, open_day, close_day in years
            if open_day < target <= close_day
        ]
        assert len(matches) == 1, (label, target, matches)
        expected_year, expected_open, expected_close = matches[0]
        row = results[label]

        assert integer(row, "target") == target, (label, row)
        assert integer(row, "expected_year") == expected_year, (label, row)
        assert integer(row, "expected_open") == expected_open, (label, row)
        assert integer(row, "expected_close") == expected_close, (label, row)
        assert integer(row, "actual_year") == expected_year, (label, row)
        assert integer(row, "actual_open") == expected_open, (label, row)
        assert integer(row, "actual_close") == expected_close, (label, row)

        legacy_guess = 5000 + ((target - anchor_first_day) // 365)
        assert integer(row, "legacy_guess") == legacy_guess, (label, row)
        if legacy_guess != expected_year:
            divergences.add(label)

    assert divergences == {
        "previous_first",
        "year5000_last",
        "boundary_5001_open",
        "year5001_first",
        "year5001_last",
    }, divergences
    assert results["boundary_5000_open"]["actual_year"] == "4999"
    assert results["boundary_5001_open"]["actual_year"] == "5000"
    assert results["year5000_last"]["actual_year"] == "5000"
    assert results["year5000_last"]["legacy_guess"] == "5011"

    print("PATCH18_FIXTURE_AUDIT=PASS YEARS=3 ACTUAL_PATH=1")
    print("PATCH18_INDEPENDENT_AUDIT=PASS CASES=8 LEGACY_RED=5")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
