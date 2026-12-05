#!/usr/bin/env python3
"""Independent Stage14 Discovery07 oracle for the canonical 11 grind rows."""
from pathlib import Path
import subprocess
import sys

# Independent transcription of the normative VISIBLE_GRINDS table.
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


def self_test():
    require(len(NORMATIVE_ROWS) == 11, "normative row count")
    require(NORMATIVE_ROWS[0] == (3, 5, 7, 11, 1), "first normative row")
    require(NORMATIVE_ROWS[-1] == (37, 41, 43, 47, 1), "last normative row")
    require(len(set(NORMATIVE_ROWS)) == 11, "all normative rows unique")
    require((0, 10) == (0, len(NORMATIVE_ROWS) - 1), "legacy bounds model")
    require(tuple(range(1, 12)) == tuple(range(1, len(NORMATIVE_ROWS) + 1)), "consumer range")
    require(
        all(NORMATIVE_ROWS[grind] != NORMATIVE_ROWS[grind - 1] for grind in range(1, 11)),
        "all ten shifted rows diverge",
    )
    require(11 > 10, "final request is outside legacy upper bound")
    print("STAGE14_DISCOVERY07_ORACLE_SELFTEST=8/8")


def parse_row(line):
    parts = line.split("|")
    require(len(parts) == 7 and parts[0] == "LEGACY_ROW", f"malformed row: {line!r}")
    return int(parts[1]), tuple(int(value) for value in parts[2:])


def run(executable):
    result = subprocess.run(
        [executable], text=True, capture_output=True, timeout=10, check=False
    )
    evidence = Path("evidence")
    evidence.mkdir(parents=True, exist_ok=True)
    (evidence / "native.stdout").write_text(result.stdout, encoding="utf-8")
    (evidence / "native.stderr").write_text(result.stderr, encoding="utf-8")
    (evidence / "native-exit.txt").write_text(f"{result.returncode}\n", encoding="utf-8")

    stdout_lines = result.stdout.splitlines()
    require(stdout_lines, "native probe emitted no stdout")
    require(stdout_lines[0] == "LEGACY_BOUNDS|0|10", "legacy bounds changed")
    records = [parse_row(line) for line in stdout_lines[1:]]
    require(
        len(records) == 10,
        f"expected ten rows before checked upper-bound failure, got {len(records)}",
    )
    require(
        [grind for grind, _ in records] == list(range(1, 11)),
        "requested grind sequence",
    )

    mismatches = 0
    for grind, actual in records:
        normative = NORMATIVE_ROWS[grind - 1]
        shifted = NORMATIVE_ROWS[grind]
        require(
            actual == shifted,
            f"legacy row {grind} did not resolve to canonical row {grind + 1}",
        )
        require(actual != normative, f"legacy row {grind} unexpectedly matched normative row")
        mismatches += 1

    require(mismatches == 10, f"expected ten shifted rows, got {mismatches}")
    require(result.returncode != 0, "legacy probe unexpectedly completed successfully")
    require("Index '11'" in result.stderr, "missing checked out-of-range index 11 diagnostic")
    require("upper bound of 10" in result.stderr, "missing checked upper-bound 10 diagnostic")
    require(
        "STAGE14_DISCOVERY07_PROBE_COMPLETE" not in result.stdout,
        "probe unexpectedly reached completion",
    )

    print(f"NATIVE_EXIT={result.returncode}")
    print("NATIVE_STDOUT_BEGIN")
    print(result.stdout, end="")
    print("NATIVE_STDOUT_END")
    print("NATIVE_STDERR_BEGIN")
    print(result.stderr, end="")
    print("NATIVE_STDERR_END")
    print(
        "STAGE14_DISCOVERY07_EXPECTED_RED=10/10_SHIFTED; "
        "FINAL_INDEX=11_OUT_OF_BOUNDS; BOUNDS=0:10"
    )
    print("STAGE14_DISCOVERY07_NATIVE_GATE_PASS")


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "--self-test":
        self_test()
    elif len(sys.argv) == 2:
        run(sys.argv[1])
    else:
        raise SystemExit(
            "usage: stage14_discovery07_oracle.py [--self-test|NATIVE_EXECUTABLE]"
        )
