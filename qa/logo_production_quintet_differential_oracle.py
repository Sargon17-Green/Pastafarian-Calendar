#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

M = (1 << 127) - 1
BASE = 10_000


def fail(message: str) -> None:
    raise SystemExit(f"UP_DIFF_PYTHON_FAIL {message}")


def parse_bi(parts: list[str], pos: int) -> tuple[int, int]:
    if pos + 2 > len(parts):
        fail("truncated BI header")
    sign = int(parts[pos])
    count = int(parts[pos + 1])
    if sign not in (-1, 1) or count < 1:
        fail("invalid BI sign/count")
    end = pos + 2 + count
    if end > len(parts):
        fail("truncated BI digits")
    digits = [int(x) for x in parts[pos + 2:end]]
    if any(x < 0 or x >= BASE for x in digits):
        fail("digit outside base-10000 range")
    if digits[-1] == 0:
        fail("non-canonical high zero digit")
    value = sign * sum(d * (BASE ** i) for i, d in enumerate(digits))
    return value, end


def normalize(value: int) -> int:
    return ((value - 1) % M) + 1


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--native-log", required=True, type=Path)
    args = parser.parse_args()
    lines = [line.strip() for line in args.native_log.read_text(encoding="utf-8", errors="replace").splitlines()]

    if any("UP_FAIL" in line for line in lines):
        fail("Native log contains UP_FAIL")
    required = (
        "UP_SAUCE",
        "UP_PRODUCTION_QUINTET 5",
        "UP_RANK_DISPATCH 1",
        "UP_DIFF_ASK_CASES 600",
        "UP_DIFF_FULL_STREAMS 48",
        "UP_DIFF_NATIVE_CHECKS 1248",
        "UP_DIFF_NATIVE_PASIS",
    )
    for marker in required:
        if marker not in lines:
            fail(f"missing marker: {marker}")

    bowls: dict[int, int] = {}
    order: list[int] | None = None
    streams: dict[tuple[int, int], tuple[int, int]] = {}
    native_step_counts: tuple[int, int] | None = None
    full_stream_pairs: set[tuple[int, int]] = set()
    bowl_lines = order_lines = stream_lines = 0

    for line in lines:
        parts = line.split()
        if not parts:
            continue
        if parts[0] == "UP_DIFF_BOWL":
            bowl_lines += 1
            if len(parts) < 5:
                fail("short UP_DIFF_BOWL line")
            bowl_id = int(parts[1])
            value, end = parse_bi(parts, 2)
            if end != len(parts) or bowl_id in bowls:
                fail("extra fields or duplicate bowl id")
            bowls[bowl_id] = value
        elif parts[0] == "UP_DIFF_ORDER":
            order_lines += 1
            if order is not None:
                fail("duplicate UP_DIFF_ORDER")
            order = [int(x) for x in parts[1:]]
        elif parts[0] == "UP_DIFF_STREAM":
            stream_lines += 1
            if len(parts) < 7:
                fail("short UP_DIFF_STREAM line")
            query_id, seal = int(parts[1]), int(parts[2])
            first_value, end = parse_bi(parts, 3)
            if end + 1 != len(parts):
                fail("unexpected fields on UP_DIFF_STREAM line")
            step = int(parts[end])
            key = (query_id, seal)
            if key in streams:
                fail(f"duplicate ASK pair {key}")
            streams[key] = (first_value, step)
        elif parts[0] == "UP_DIFF_STEP_COUNTS":
            if native_step_counts is not None or len(parts) != 3:
                fail("invalid/duplicate UP_DIFF_STEP_COUNTS")
            native_step_counts = (int(parts[1]), int(parts[2]))
        elif parts[0] == "UP_DIFF_FULL_STREAM":
            if len(parts) != 3:
                fail("invalid UP_DIFF_FULL_STREAM")
            full_stream_pairs.add((int(parts[1]), int(parts[2])))

    if bowl_lines != 6 or set(bowls) != set(range(1, 7)):
        fail(f"expected six unique bowls, got {bowl_lines}/{sorted(bowls)}")
    if order_lines != 1 or order is None or len(order) != 6 or sorted(order) != [1, 2, 3, 4, 5, 6]:
        fail("sauce order is not a permutation of 1..6")
    if any(not (1 <= value <= M) for value in bowls.values()):
        fail("sauce bowl outside canonical 127-bit domain")
    if stream_lines != 600 or len(streams) != 600:
        fail(f"expected 600 unique ASK outputs, got {stream_lines}/{len(streams)}")
    expected_full = {(qid, seal) for qid in range(1, 7) for seal in (0, 1, 11, 12, 20, 21, 98, 99)}
    if full_stream_pairs != expected_full:
        fail(f"full downstream stream set mismatch: {len(full_stream_pairs)}")
    if native_step_counts is None:
        fail("missing Native step-count marker")

    positive = negative = 0
    for query_id in range(1, 7):
        next_id = order[(order.index(query_id) + 1) % 6]
        for seal in range(100):
            key = (query_id, seal)
            if key not in streams:
                fail(f"missing ASK pair {key}")
            actual_first, actual_step = streams[key]
            if not (1 <= actual_first <= M) or actual_step not in (-1, 1):
                fail(f"non-canonical ASK output {key}")
            expected_first = normalize((bowls[query_id] + seal + 181) ** 2 + 179 * bowls[next_id] + seal)
            direction_value = normalize((expected_first + seal + 194) ** 2 + 193 * expected_first + 197 * bowls[6])
            expected_step = 1 if direction_value % 2 else -1
            if (actual_first, actual_step) != (expected_first, expected_step):
                fail(f"independent ASK mismatch {key}")
            if actual_step == 1:
                positive += 1
            else:
                negative += 1

    if positive == 0 or negative == 0:
        fail(f"both step directions not covered: +{positive}/-{negative}")
    if native_step_counts != (positive, negative):
        fail(f"Native/Python step-count mismatch: {native_step_counts} != {(positive, negative)}")

    print("UP_DIFF_PYTHON_CASES 600")
    print(f"UP_DIFF_PYTHON_STEP_COUNTS {positive} {negative}")
    print("UP_DIFF_PYTHON_PASS")


if __name__ == "__main__":
    main()
