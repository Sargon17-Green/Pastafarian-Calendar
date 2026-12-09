from __future__ import annotations

import csv
import sys
from pathlib import Path


def read_rows(root: Path, name: str) -> list[dict[str, str]]:
    with (root / name).open("r", encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def integer(row: dict[str, str], key: str) -> int:
    value = row[key]
    if not value or value.strip() != value:
        raise AssertionError(f"{key}: invalid integer representation {value!r}")
    return int(value)


def main() -> int:
    root = Path(sys.argv[1])
    years_rows = read_rows(root, "patch18_years.csv")
    targets_rows = read_rows(root, "patch18_targets.csv")
    results_rows = read_rows(root, "patch18_results.csv")

    years = [
        (integer(row, "yr"), integer(row, "o"), integer(row, "k"))
        for row in years_rows
    ]
    years.sort()
    assert [year for year, _, _ in years] == [4999, 5000, 5001], years
    assert years[0][2] == years[1][1], years
    assert years[1][2] == years[2][1], years
    assert all(open_day < close_day for _, open_day, close_day in years), years

    expected_labels = {
        "previous_first",
        "previous_last",
        "boundary_5000_open",
        "year5000_first",
        "year5000_last",
        "boundary_5001_open",
        "year5001_first",
        "year5001_last",
    }
    targets = {
        row["label"]: integer(row, "target")
        for row in targets_rows
    }
    assert set(targets) == expected_labels, targets

    results = {row["label"]: row for row in results_rows}
    assert set(results) == expected_labels, results
    assert len(results_rows) == 8, len(results_rows)

    anchor_first_day = next(open_day + 1 for year, open_day, _ in years if year == 5000)
    divergences: set[str] = set()

    for label in sorted(expected_labels):
        target = targets[label]
        matches = [
            (year, open_day, close_day)
            for year, open_day, close_day in years
            if open_day < target <= close_day
        ]
        assert len(matches) == 1, (label, target, matches)
        expected_year, expected_open, expected_close = matches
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

    print("PATCH18_INDEPENDENT_AUDIT=PASS CASES=8 LEGACY_RED=5")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
