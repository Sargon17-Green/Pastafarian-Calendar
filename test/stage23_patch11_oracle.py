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


def state_row(fixture: int, stage: int, latch: tuple[int, ...], current: tuple[int, ...]) -> str:
    post_stirs = stage
    last_source = 1 if stage == 0 else 2
    last_index = 46 if stage == 0 else stage
    total = 46 + stage
    fields = [
        "STATE", fixture, stage, 46, post_stirs, total, last_source, last_index, 1, 1,
        *latch, *current,
    ]
    return "|".join(map(str, fields))


def query_row(prefix: str, fixture: int, stage: int, bowl_id: int,
              latch: tuple[int, ...], current: tuple[int, ...]) -> str:
    expected = successor(latch, bowl_id)
    patched = expected
    legacy = successor(current, bowl_id)
    return "|".join(map(str, [
        prefix, fixture, stage, bowl_id, expected, patched, legacy, 0, 0,
        int(patched == expected), int(legacy == expected),
    ]))


def bounded_rows() -> list[str]:
    rows: list[str] = []
    for fixture in (1, 2):
        latch = PERMUTATIONS[drop_rank(fixture, 46)]
        current = latch
        patch_matches = 0
        final_red: list[int] = []

        rows.append(state_row(fixture, 0, latch, current))
        for bowl_id in range(1, 7):
            rows.append(query_row("QUERY", fixture, 0, bowl_id, latch, current))
            patch_matches += 1

        rows.append("CONTROL|DUPLICATE_DROP46|3|0|1|1")

        for stir in range(1, 13):
            current = PERMUTATIONS[stir_rank(fixture, stir)]
            rows.append(state_row(fixture, stir, latch, current))
            for bowl_id in range(1, 7):
                rows.append(query_row("QUERY", fixture, stir, bowl_id, latch, current))
                patch_matches += 1
                if stir == 12 and successor(current, bowl_id) != successor(latch, bowl_id):
                    final_red.append(bowl_id)

        if patch_matches != 78:
            raise AssertionError((fixture, patch_matches))
        if final_red != EXPECTED_FINAL_RED[fixture]:
            raise AssertionError((fixture, final_red, EXPECTED_FINAL_RED[fixture]))
        rows.append(
            f"SUMMARY|{fixture}|PATCHED_MATCHES|78|FINAL_LEGACY_RED|3|"
            f"FINAL_RED_POSITIONS|{','.join(map(str, final_red))}"
        )

    controls = [
        ("PRE_LATCH_QUERY", 4, 0, 0, 1),
        ("INVALID_SOURCE", 1, 0, 0, 1),
        ("INVALID_PERMUTATION", 2, 0, 0, 1),
        ("OUT_OF_SEQUENCE_DROP", 3, 0, 0, 1),
        ("EARLY_POST_STIR", 3, 0, 0, 1),
        ("INVALID_QUERY_LOW", 4, 0, 0, 1),
        ("INVALID_QUERY_HIGH", 4, 0, 0, 1),
        ("RESET_CLEARS_LATCH", 4, 0, 0, 1),
    ]
    rows.extend("|".join(map(str, ["CONTROL", name, status, nxt, has_latch, unchanged]))
                for name, status, nxt, has_latch, unchanged in controls)
    rows.append("STAGE23_PATCH11_LATCH_GATE_PASS")
    return rows


def rotate_reversed(latch: tuple[int, ...], shift: int) -> tuple[int, ...]:
    base = tuple(reversed(latch))
    return tuple(base[(index + shift) % 6] for index in range(6))


def exhaustive_rows() -> list[str]:
    rows: list[str] = []
    total_patched = 0
    total_legacy_red = 0
    total_controls = 0

    for rank0, latch in enumerate(PERMUTATIONS):
        # Ten rejected-state controls are checked before, during, and after the lifecycle.
        controls_before = [
            ("PRE_LATCH_QUERY", 4, 0, 0, 1),
            ("INVALID_SOURCE", 1, 0, 0, 1),
            ("INVALID_PERMUTATION", 2, 0, 0, 1),
            ("OUT_OF_SEQUENCE_DROP", 3, 0, 0, 1),
            ("EARLY_POST_STIR", 3, 0, 0, 1),
            ("INVALID_QUERY_LOW", 4, 0, 0, 1),
            ("INVALID_QUERY_HIGH", 4, 0, 0, 1),
        ]
        rows.extend("|".join(map(str, ["C", rank0, name, status, nxt, has_latch, unchanged]))
                    for name, status, nxt, has_latch, unchanged in controls_before)
        total_controls += len(controls_before)

        # The 46 accepted drops end with the permutation whose rank is rank0.
        current = latch
        for bowl_id in range(1, 7):
            rows.append(query_row("Q", rank0, 0, bowl_id, latch, current))
            total_patched += 1

        rows.append(f"C|{rank0}|DUPLICATE_DROP46|3|0|1|1")
        total_controls += 1

        for stir in range(1, 13):
            current = rotate_reversed(latch, stir - 1)
            if stir == 1:
                rows.append(f"C|{rank0}|OUT_OF_SEQUENCE_POST_STIR|3|0|1|1")
                total_controls += 1
            for bowl_id in range(1, 7):
                rows.append(query_row("Q", rank0, stir, bowl_id, latch, current))
                total_patched += 1
                if successor(current, bowl_id) != successor(latch, bowl_id):
                    total_legacy_red += 1

        rows.append(f"C|{rank0}|RESET_CLEARS_LATCH|4|0|0|1")
        total_controls += 1
        rows.append(
            f"SUMMARY|{rank0}|WRITES|58|PATCHED_MATCHES|78|"
            f"LEGACY_DIVERGENCES|72|CONTROLS|10"
        )

    if total_patched != 56160 or total_legacy_red != 51840 or total_controls != 7200:
        raise AssertionError((total_patched, total_legacy_red, total_controls))
    rows.append("STAGE23_PATCH11_EXHAUSTIVE_PASS|720|41760|56160|51840|7200")
    return rows


def self_test() -> None:
    assert len(PERMUTATIONS) == 720 and len(set(PERMUTATIONS)) == 720
    assert PERMUTATIONS[0] == (1, 2, 3, 4, 5, 6)
    assert PERMUTATIONS[719] == (6, 5, 4, 3, 2, 1)
    assert PERMUTATIONS[1] == (1, 2, 3, 4, 6, 5)
    assert PERMUTATIONS[23] == (1, 2, 6, 5, 4, 3)

    bounded = bounded_rows()
    exhaustive = exhaustive_rows()
    assert sum(line.startswith("QUERY|") for line in bounded) == 156
    assert sum(line.startswith("CONTROL|") for line in bounded) == 10
    assert sum(line.startswith("Q|") for line in exhaustive) == 56160
    assert sum(line.startswith("C|") for line in exhaustive) == 7200
    assert sum(line.startswith("SUMMARY|") for line in exhaustive) == 720
    assert exhaustive[-1] == "STAGE23_PATCH11_EXHAUSTIVE_PASS|720|41760|56160|51840|7200"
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
