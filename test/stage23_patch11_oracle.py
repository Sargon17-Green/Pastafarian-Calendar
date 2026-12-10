"""Independent Stage23 Patch11 oracle; enumerates permutations without importing Fortran DUT code."""
from __future__ import annotations

import itertools
import sys
from pathlib import Path

PERMUTATIONS = list(itertools.permutations(range(1, 7)))
EXPECTED_FINAL_RED = {1: [4, 5, 6], 2: [1, 2, 3]}


def drop_rank(fixture: int, index: int) -> int:
    if fixture == 1:
        return 0 if index == 46 else (37 * index + 11) % 720
    return 719 if index == 46 else (97 * index + 17) % 720


def stir_rank(fixture: int, index: int) -> int:
    if fixture == 1:
        return 1 if index == 12 else (53 * index + 101) % 720
    return 23 if index == 12 else (131 * index + 5) % 720


def successor(order: tuple[int, ...], bowl_id: int) -> int:
    position = order.index(bowl_id)
    return order[(position + 1) % 6]


def stage22_rows() -> list[str]:
    rows: list[str] = []
    for fixture in (1, 2):
        latch = PERMUTATIONS[drop_rank(fixture, 46)]
        final_order = PERMUTATIONS[stir_rank(fixture, 12)]
        rows.append("|".join(map(str, ["LATCH", fixture, drop_rank(fixture, 46), *latch])))
        rows.append("|".join(map(str, ["MEMORY", fixture, 46, 12, 58, 2, 12, *final_order])))

        red_positions = []
        for queried_id in range(1, 7):
            correct_next = successor(latch, queried_id)
            legacy_next = successor(final_order, queried_id)
            match = int(correct_next == legacy_next)
            rows.append("|".join(map(str, ["QUERY", fixture, queried_id, correct_next, legacy_next, match])))
            if not match:
                red_positions.append(queried_id)
        if red_positions != EXPECTED_FINAL_RED[fixture]:
            raise AssertionError((fixture, red_positions, EXPECTED_FINAL_RED[fixture]))
        rows.append(
            f"SUMMARY|{fixture}|DROP_WRITES|46|POST_STIR_WRITES|12|TOTAL_WRITES|58|"
            f"LAST_SOURCE|STIR_12|RED_COUNT|3|RED_POSITIONS|{','.join(map(str, red_positions))}"
        )

    rows.extend([
        "CONTROL|DUPLICATE_ORDER|STATUS|2|UNCHANGED|1",
        "CONTROL|OUT_OF_SEQUENCE|STATUS|3|UNCHANGED|1",
        "CONTROL|INVALID_SOURCE|STATUS|1|UNCHANGED|1",
        "CONTROL|INVALID_QUERY_LOW|STATUS|4|NEXT|0|UNCHANGED|1",
        "CONTROL|INVALID_QUERY_HIGH|STATUS|4|NEXT|0|UNCHANGED|1",
        "CONTROL|EARLY_POST_STIR|STATUS|3|UNCHANGED|1",
        "STAGE22_DISCOVERY11_EXPECTED_RED_CONFIRMED",
    ])
    return rows


def bounded_rows() -> list[str]:
    # Preserve the complete Stage22 output and append the single Patch11 latch row.
    return stage22_rows() + ["PATCH11_LATCH|0"]


def rotate_reversed(latch: tuple[int, ...], shift: int) -> tuple[int, ...]:
    base = tuple(reversed(latch))
    return tuple(base[(index + shift) % 6] for index in range(6))


def exhaustive_rows() -> list[str]:
    rows: list[str] = []
    total_writes = 0
    total_latch_checks = 0
    total_reference_queries = 0
    total_legacy_red = 0
    total_controls = 0

    for rank0, latch in enumerate(PERMUTATIONS):
        controls_before = [
            ("PRE_LATCH_QUERY", 4, 0, 0, 1),
            ("INVALID_SOURCE", 1, 0, 0, 1),
            ("INVALID_PERMUTATION", 2, 0, 0, 1),
            ("OUT_OF_SEQUENCE_DROP", 3, 0, 0, 1),
            ("EARLY_POST_STIR", 3, 0, 0, 1),
            ("INVALID_QUERY_LOW", 4, 0, 0, 1),
            ("INVALID_QUERY_HIGH", 4, 0, 0, 1),
        ]
        rows.extend(
            "|".join(map(str, ["C", rank0, name, status, nxt, has_latch, unchanged]))
            for name, status, nxt, has_latch, unchanged in controls_before
        )
        total_controls += len(controls_before)

        total_writes += 46
        total_latch_checks += 1
        for bowl_id in range(1, 7):
            expected = successor(latch, bowl_id)
            legacy_next = successor(latch, bowl_id)
            rows.append(f"Q|{rank0}|0|{bowl_id}|{expected}|{legacy_next}|0|1|1")
            total_reference_queries += 1

        rows.append(f"C|{rank0}|DUPLICATE_DROP46|3|0|1|1")
        total_controls += 1

        for stir in range(1, 13):
            current = rotate_reversed(latch, stir - 1)
            total_writes += 1
            total_latch_checks += 1
            if stir == 1:
                rows.append(f"C|{rank0}|OUT_OF_SEQUENCE_POST_STIR|3|0|1|1")
                total_controls += 1
            for bowl_id in range(1, 7):
                expected = successor(latch, bowl_id)
                legacy_next = successor(current, bowl_id)
                legacy_match = int(legacy_next == expected)
                rows.append(f"Q|{rank0}|{stir}|{bowl_id}|{expected}|{legacy_next}|0|1|{legacy_match}")
                total_reference_queries += 1
                if legacy_match == 0:
                    total_legacy_red += 1

        rows.append(f"C|{rank0}|RESET_CLEARS_LATCH|4|0|0|1")
        total_controls += 1
        rows.append(
            f"SUMMARY|{rank0}|WRITES|58|LATCH_CHECKS|13|REFERENCE_QUERIES|78|"
            f"LEGACY_DIVERGENCES|72|CONTROLS|10"
        )

    totals = (total_writes, total_latch_checks, total_reference_queries, total_legacy_red, total_controls)
    if totals != (41760, 9360, 56160, 51840, 7200):
        raise AssertionError(totals)
    rows.append("STAGE23_PATCH11_EXHAUSTIVE_PASS|720|41760|9360|56160|51840|7200")
    return rows


def self_test() -> None:
    assert len(PERMUTATIONS) == 720 and len(set(PERMUTATIONS)) == 720
    assert PERMUTATIONS[0] == (1, 2, 3, 4, 5, 6)
    assert PERMUTATIONS[719] == (6, 5, 4, 3, 2, 1)
    assert PERMUTATIONS[1] == (1, 2, 3, 4, 6, 5)
    assert PERMUTATIONS[23] == (1, 2, 6, 5, 4, 3)
    bounded = bounded_rows()
    exhaustive = exhaustive_rows()
    assert len(bounded) == 26
    assert bounded[:25] == stage22_rows()
    assert bounded[-1] == "PATCH11_LATCH|0"
    assert sum(line.startswith("QUERY|") for line in bounded) == 12
    assert sum(line.startswith("CONTROL|") for line in bounded) == 6
    assert sum(line.startswith("Q|") for line in exhaustive) == 56160
    assert sum(line.startswith("C|") for line in exhaustive) == 7200
    assert sum(line.startswith("SUMMARY|") for line in exhaustive) == 720
    assert exhaustive[-1] == "STAGE23_PATCH11_EXHAUSTIVE_PASS|720|41760|9360|56160|51840|7200"
    print("STAGE23_PATCH11_ORACLE_SELFTEST=16/16")


def compare(native_path: str, expected: list[str], gate: str) -> None:
    actual = Path(native_path).read_text(encoding="utf-8").splitlines()
    if actual != expected:
        limit = min(len(actual), len(expected))
        for index in range(limit):
            if actual[index] != expected[index]:
                raise SystemExit(
                    f"{gate} line {index + 1}: actual={actual[index]!r}; expected={expected[index]!r}"
                )
        raise SystemExit(f"{gate} line count mismatch: actual={len(actual)} expected={len(expected)}")
    print(f"{gate}_NATIVE_GATE_PASS")
    print(f"{gate}_EXACT_LINES={len(expected)}")


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["--self-test"]:
        self_test()
    elif len(args) == 2 and args[0] == "bounded":
        compare(args[1], bounded_rows(), "STAGE23_PATCH11_BOUNDED")
    elif len(args) == 2 and args[0] == "exhaustive":
        compare(args[1], exhaustive_rows(), "STAGE23_PATCH11_EXHAUSTIVE")
    else:
        raise SystemExit("usage: stage23_patch11_oracle.py --self-test | bounded <native.stdout> | exhaustive <native.stdout>")
