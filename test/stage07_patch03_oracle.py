#!/usr/bin/env python3
"""Independent arbitrary-precision oracle for Stage07 Patch03."""
from __future__ import annotations

import argparse
import re
from pathlib import Path

FOUNDATION = -15_055_671
CASE_RE = re.compile(
    r"^CASE=(\d+) C=(-?\d+) T=(-?\d+) RAW=(\d+) CHRONO=(\d+) "
    r"EFFECTIVE=(\d+) DISTANCE=(\d+) CORRECTED=([TF])$"
)


def day_tag(day: int) -> int:
    value = 2 * abs(day - FOUNDATION)
    if day >= FOUNDATION:
        value += 1
    if day == FOUNDATION and value != 1:
        value = 1
    return value


def expected(c_day: int, t_day: int) -> tuple[int, int, int, int, bool]:
    raw = abs(day_tag(c_day) - day_tag(t_day))
    chronological = abs(t_day - c_day)
    effective = chronological if raw != chronological else raw
    distance = effective + 1
    return raw, chronological, effective, distance, raw != chronological


def self_test() -> None:
    cases = [
        (FOUNDATION, FOUNDATION),
        (FOUNDATION - 1, FOUNDATION),
        (FOUNDATION, FOUNDATION + 1),
        (FOUNDATION - 10, FOUNDATION - 9),
        (FOUNDATION + 1, FOUNDATION + 100),
        (FOUNDATION - 100, FOUNDATION - 1),
        (FOUNDATION - 10**40, FOUNDATION + 10**40),
        (FOUNDATION + 10**40, FOUNDATION - 10**40),
    ]
    assert day_tag(FOUNDATION) == 1
    assert day_tag(FOUNDATION - 1) == 2
    assert day_tag(FOUNDATION + 1) == 3
    for c_day, t_day in cases:
        raw, chronological, effective, distance, corrected = expected(c_day, t_day)
        assert effective == chronological
        assert distance == abs(t_day - c_day) + 1
        assert corrected is (raw != chronological)
    assert expected(FOUNDATION, FOUNDATION)[3] == 1
    assert expected(FOUNDATION - 1, FOUNDATION)[3] == 2
    print("STAGE07_PATCH03_ORACLE_SELFTEST=8/8")


def verify_native(log_path: Path) -> None:
    text = log_path.read_text(encoding="utf-8")
    rows: list[tuple[int, int, int, int, int, int, int, bool]] = []
    for line in text.splitlines():
        match = CASE_RE.fullmatch(line.strip())
        if not match:
            continue
        index, c, t, raw, chronological, effective, distance, corrected = match.groups()
        rows.append((
            int(index), int(c), int(t), int(raw), int(chronological),
            int(effective), int(distance), corrected == "T",
        ))

    if len(rows) != 20:
        raise SystemExit(f"expected 20 Native CASE rows, got {len(rows)}")

    corrected_count = 0
    unchanged_count = 0
    for expected_index, row in enumerate(rows, 1):
        index, c_day, t_day, raw, chronological, effective, distance, corrected = row
        if index != expected_index:
            raise SystemExit(f"non-contiguous Native case index: {index}")
        oracle = expected(c_day, t_day)
        actual = (raw, chronological, effective, distance, corrected)
        if actual != oracle:
            raise SystemExit(
                f"case {index} mismatch: Native={actual}, independent oracle={oracle}"
            )
        if corrected:
            corrected_count += 1
        else:
            unchanged_count += 1

    if (corrected_count, unchanged_count) != (16, 4):
        raise SystemExit(
            f"wrong correction census: corrected={corrected_count}, unchanged={unchanged_count}"
        )
    required = (
        "STAGE07_PATCH03 CASES=20 CORRECTED=16 UNCHANGED=4 ISOLATION=2 METRICS=1",
        "STAGE07_PATCH03_NATIVE_GATE_PASS",
    )
    for marker in required:
        if marker not in text:
            raise SystemExit(f"missing Native marker: {marker}")
    print("STAGE07_PATCH03_INDEPENDENT_ORACLE=20/20 CORRECTED=16 UNCHANGED=4")
    print("STAGE07_PATCH03_ORACLE_PASS")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--native-log", type=Path)
    args = parser.parse_args()
    if args.self_test:
        self_test()
    if args.native_log is not None:
        verify_native(args.native_log)
    if not args.self_test and args.native_log is None:
        parser.error("select --self-test or --native-log")


if __name__ == "__main__":
    main()
