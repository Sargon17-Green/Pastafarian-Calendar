#!/usr/bin/env python3
"""Independent Stage15 Patch07 oracle for the sentinel-preserving grind table."""
from pathlib import Path
import subprocess
import sys

SENTINEL = (0, 0, 0, 0, 0)
NORMATIVE_ROWS = (
    (3, 5, 7, 11, 1),
    (5, 7, 11, 13, 2),
    (7, 11, 13, 17, 3),
    (11, 13, 17, 19, 4),
    (13, 17, 19, 23, 5),
    (17, 19, 23, 29, 1),
    (19, 23, 29, 31, 2),
    (23, 29, 31, 37, 3),
    (29, 31, 37, 41, 4),
    (31, 37, 41, 43, 5),
    (37, 41, 43, 47, 1),
)


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def expected_lines():
    lines = ["PATCH07_BOUNDS|0|11"]
    lines.append("PATCH07_SENTINEL|0|" + "|".join(map(str, SENTINEL)))
    for grind, row in enumerate(NORMATIVE_ROWS, start=1):
        lines.append(f"PATCH07_ROW|{grind}|" + "|".join(map(str, row)))
    lines.append("STAGE15_PATCH07_PROBE_COMPLETE")
    return lines


def self_test():
    checks = (
        len(NORMATIVE_ROWS) == 11,
        SENTINEL == (0, 0, 0, 0, 0),
        NORMATIVE_ROWS[0] == (3, 5, 7, 11, 1),
        NORMATIVE_ROWS[-1] == (37, 41, 43, 47, 1),
        len(set(NORMATIVE_ROWS)) == 11,
        all(row != SENTINEL for row in NORMATIVE_ROWS),
        tuple(range(1, 12)) == tuple(range(1, len(NORMATIVE_ROWS) + 1)),
        len(NORMATIVE_ROWS) + 1 == 12,
        all(1 <= row[4] <= 5 for row in NORMATIVE_ROWS),
        len(expected_lines()) == 14,
        expected_lines()[1] == "PATCH07_SENTINEL|0|0|0|0|0|0",
        expected_lines()[-1] == "STAGE15_PATCH07_PROBE_COMPLETE",
    )
    require(all(checks), "Patch07 oracle self-test")
    print("STAGE15_PATCH07_ORACLE_SELFTEST=12/12")


def run(executable):
    result = subprocess.run(
        [executable], text=True, capture_output=True, timeout=10, check=False
    )
    evidence = Path("evidence")
    evidence.mkdir(parents=True, exist_ok=True)
    (evidence / "native.stdout").write_text(result.stdout, encoding="utf-8")
    (evidence / "native.stderr").write_text(result.stderr, encoding="utf-8")
    (evidence / "native-exit.txt").write_text(f"{result.returncode}\n", encoding="utf-8")

    require(result.returncode == 0, f"Native exit={result.returncode}")
    require(result.stderr == "", "Native stderr must be empty")
    actual = result.stdout.splitlines()
    expected = expected_lines()
    require(actual == expected, "exact sentinel and ordered 1..11 normative rows")
    require(actual[0] == "PATCH07_BOUNDS|0|11", "table bounds")
    require(actual[1] == "PATCH07_SENTINEL|0|0|0|0|0|0", "sentinel row")
    require(
        len([line for line in actual if line.startswith("PATCH07_ROW|")]) == 11,
        "consumer must emit exactly eleven real grind rows",
    )

    print("STAGE15_PATCH07_SENTINEL=1/1; REAL_GRINDS=11/11; EXACT_ROWS=11/11")
    print("STAGE15_PATCH07_NATIVE_GATE_PASS")


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "--self-test":
        self_test()
    elif len(sys.argv) == 2:
        run(sys.argv[1])
    else:
        raise SystemExit("usage: stage15_patch07_oracle.py [--self-test|NATIVE_EXECUTABLE]")
