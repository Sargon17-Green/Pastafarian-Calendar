#!/usr/bin/env python3
"""Independent Stage16 oracle using itertools' lexicographic permutation iterator."""
from __future__ import annotations

import itertools
import re
import sys

def parse_order(text: str) -> tuple[int, ...]:
    values = tuple(int(part) for part in text.split(","))
    if len(values) != 6:
        raise AssertionError(f"expected six bowl ids, got {text!r}")
    return values

def main() -> int:
    if len(sys.argv) != 2:
        raise SystemExit("usage: stage16_patch08_permutation_oracle.py <cargo-stdout>")
    output = open(sys.argv[1], encoding="utf-8").read()
    permutations = list(itertools.permutations((1, 2, 3, 4, 5, 6)))
    if len(permutations) != 720 or permutations[0] != (1, 2, 3, 4, 5, 6):
        raise AssertionError("independent lexicographic permutation basis is invalid")
    if permutations[-1] != (6, 5, 4, 3, 2, 1) or len(set(permutations)) != 720:
        raise AssertionError("permutation basis endpoints or uniqueness failed")

    unrank_rows = re.findall(r"STAGE16_UNRANK rank0=(\d+) order=([0-9,]+)", output)
    if len(unrank_rows) != 720:
        raise AssertionError(f"expected 720 raw unrank rows, got {len(unrank_rows)}")
    seen = set()
    for expected_rank, (rank_text, order_text) in enumerate(unrank_rows):
        rank0 = int(rank_text)
        order = parse_order(order_text)
        if rank0 != expected_rank:
            raise AssertionError(f"unrank row order mismatch: expected rank {expected_rank}, got {rank0}")
        if order != permutations[expected_rank]:
            raise AssertionError(f"rank0={rank0}: expected {permutations[expected_rank]}, got {order}")
        seen.add(order)
    if len(seen) != 720:
        raise AssertionError(f"expected 720 unique unrank outputs, got {len(seen)}")

    raw_rows = re.findall(
        r"STAGE16_RAW case=([a-z0-9_]+) value=(-?\d+) one_based=(\d+) legacy_rank0=(\d+) order=([0-9,]+)",
        output,
    )
    expected_cases = {
        "v1", "v720", "v721", "v0", "v_minus1", "v_minus719", "v_minus720",
        "v_minus721", "v1441", "v1440", "huge_pos", "huge_neg",
        "huge_cycle_plus1", "huge_cycle_plus720",
    }
    if len(raw_rows) != len(expected_cases):
        raise AssertionError(f"expected {len(expected_cases)} wrapper rows, got {len(raw_rows)}")
    actual_cases = set()
    for case, value_text, one_text, rank_text, order_text in raw_rows:
        if case in actual_cases:
            raise AssertionError(f"duplicate wrapper case {case}")
        actual_cases.add(case)
        value = int(value_text)
        one_based = ((value - 1) % 720) + 1
        legacy_rank0 = one_based - 1
        order = parse_order(order_text)
        if int(one_text) != one_based:
            raise AssertionError(f"{case}: expected oneBased={one_based}, got {one_text}")
        if int(rank_text) != legacy_rank0:
            raise AssertionError(f"{case}: expected legacyRank0={legacy_rank0}, got {rank_text}")
        if order != permutations[legacy_rank0]:
            raise AssertionError(f"{case}: expected {permutations[legacy_rank0]}, got {order}")
    if actual_cases != expected_cases:
        raise AssertionError(f"wrapper case set mismatch: {sorted(actual_cases)}")
    print("STAGE16_PATCH08_ORACLE=PASS RANKS=720 WRAPS=14 UNIQUE=720")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
