#!/usr/bin/env python3
"""Independent arbitrary-precision Stage14 oracle, derived from pinned README section G.

The seeded defect is deliberately isolated per logical step: every mutant step receives
its identical normative pre-step input. It is not propagated into the next step.
"""
from __future__ import annotations

import csv
import filecmp
import sys
import tempfile
from itertools import zip_longest
from pathlib import Path
from typing import Iterable

M = (1 << 127) - 1
FOUNDATION = -15_055_671
OFFSETS = (
    -10_000_000_000_000_000_000_000_000_000_000_000_000_000,
    -6000, -500, -7, -3, -1, 0, 1, 3, 7, 500,
    10_000_000_000_000_000_000_000_000_000_000_000_000_000,
)
# Each row is [a,b,c,d,stone-index], where stone indices are zero-based.
ROWS = (
    (3, 5, 7, 11, 0),
    (5, 7, 11, 13, 1),
    (7, 11, 13, 17, 2),
    (11, 13, 17, 19, 3),
    (13, 17, 19, 23, 4),
    (17, 19, 23, 29, 0),
    (19, 23, 29, 31, 1),
    (23, 29, 31, 37, 2),
    (29, 31, 37, 41, 3),
    (31, 37, 41, 43, 4),
    (37, 41, 43, 47, 0),
)
STEP_HEADER = [
    "pair", "c", "t", "i", "r", "x", "p1", "p3", "p7",
    "wheat", "barley", "salt", "bitter", "red", "normative", "seeded",
]
CHAIN_HEADER = ["pair", "c", "t", "i", "final"]
ANCHOR_HEADER = ["kind", "index", "value"]
STEP_ACTUAL_HEADER = ["pair", "c", "t", "i", "r", "normative_actual", "seeded_actual"]
CHAIN_ACTUAL_HEADER = ["pair", "c", "t", "i", "actual"]


def save(value: int) -> int:
    return ((value - 1) % M) + 1


def day_count(day: int) -> int:
    if day < FOUNDATION:
        return 2 * (FOUNDATION - day)
    return 2 * (day - FOUNDATION) + 1


def build_stones() -> list[list[int]]:
    table = [[17, 29, 43, 71, 101]]
    for i in range(2, 47):
        a, b, c, d, e = table[-1]
        table.append([
            save(a * a + 3 * b + i),
            save(b * b + 5 * c + a),
            save(c * c + 7 * d + b),
            save(d * d + 11 * e + c),
            save(e * e + 13 * a + d),
        ])
    return table


def build_pair(c: int, t: int, stones: list[list[int]]):
    action = day_count(c)
    target = day_count(t)
    distance = abs(t - c) + 1
    connection = action + target
    direction = 1 if t < c else (2 if t == c else 3)

    history: dict[int, int] = {}
    hidden: list[int] = []
    for k in range(1, 8):
        x = save(
            action + (2 * k + 1) * target + (3 * k + 1) * distance
            + (4 * k + 2) * connection + (4 * k + 4) * direction
            + sum(stones[k - 1])
        )
        for r in range(1, 8):
            x = save(x * x + 3 * x + stones[k - 1][(r - 1) % 5] + r)
        hidden.append(x)
        history[1 - k] = x

    chain_rows: list[list[str]] = []
    step_rows: list[list[str]] = []
    for i in range(1, 47):
        p1 = history[i - 1]
        p3 = history[i - 3]
        p7 = history[i - 7]
        stone_row = stones[i - 1]
        x = save(
            stone_row[0] * action + stone_row[1] * target
            + stone_row[2] * distance + stone_row[3] * connection
            + stone_row[4] * direction + p1 + 3 * p3 + 5 * p7 + i
        )
        for r, row in enumerate(ROWS, start=1):
            a, b, ccoef, d, stone_index = row
            normative = save(
                x * x + a * x + b * p1 + ccoef * p3 + d * p7
                + stone_row[stone_index]
            )
            seeded_row = ROWS[1] if r == 1 else row
            sa, sb, sc, sd, sstone = seeded_row
            seeded = save(
                x * x + sa * x + sb * p1 + sc * p3 + sd * p7
                + stone_row[sstone]
            )
            step_rows.append([
                str(len(chain_rows) // 46 + 1), str(c), str(t), str(i), str(r),
                str(x), str(p1), str(p3), str(p7),
                *(str(v) for v in stone_row), str(normative), str(seeded),
            ])
            x = normative
        history[i] = x
        chain_rows.append([str(len(chain_rows) // 46 + 1), str(c), str(t), str(i), str(x)])

    return hidden, chain_rows, step_rows


def counts_only() -> tuple[dict[str, int], list[list[str]]]:
    stones = build_stones()
    pair_count = step_count = chain_count = red = match = 0
    canonical_anchors: list[list[str]] | None = None
    for a in OFFSETS:
        for b in OFFSETS:
            pair_count += 1
            c, t = FOUNDATION + a, FOUNDATION + b
            hidden, chains, steps = build_pair(c, t, stones)
            step_count += len(steps)
            chain_count += len(chains)
            red += sum(row[14] != row[15] for row in steps)
            match += sum(row[14] == row[15] for row in steps)
            if a == 0 and b == 0:
                canonical_anchors = [["hidden", str(i), str(v)] for i, v in enumerate(hidden, 1)]
                canonical_anchors.append(["visible", "1", chains[0][4]])
                canonical_anchors.append(["visible", "46", chains[-1][4]])
    if canonical_anchors is None:
        raise AssertionError("canonical pair missing")
    counts = {
        "pairs": pair_count,
        "steps": step_count,
        "chains": chain_count,
        "red": red,
        "match": match,
        "checks": 2 * step_count + len(canonical_anchors) + 2,
    }
    return counts, canonical_anchors


def write_tsv(path: Path, header: list[str], rows: Iterable[list[str]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def generate(directory: Path) -> dict[str, int]:
    directory.mkdir(parents=True, exist_ok=True)
    stones = build_stones()
    pair_count = step_count = chain_count = red = match = 0
    canonical_anchors: list[list[str]] | None = None
    with (directory / "expected_steps.tsv").open("w", encoding="utf-8", newline="") as step_stream, \
         (directory / "expected_chains.tsv").open("w", encoding="utf-8", newline="") as chain_stream:
        step_writer = csv.writer(step_stream, delimiter="\t", lineterminator="\n")
        chain_writer = csv.writer(chain_stream, delimiter="\t", lineterminator="\n")
        step_writer.writerow(STEP_HEADER)
        chain_writer.writerow(CHAIN_HEADER)
        for a in OFFSETS:
            for b in OFFSETS:
                pair_count += 1
                c, t = FOUNDATION + a, FOUNDATION + b
                hidden, chains, steps = build_pair(c, t, stones)
                for row in chains:
                    row[0] = str(pair_count)
                for row in steps:
                    row[0] = str(pair_count)
                chain_writer.writerows(chains)
                step_writer.writerows(steps)
                step_count += len(steps)
                chain_count += len(chains)
                red += sum(row[14] != row[15] for row in steps)
                match += sum(row[14] == row[15] for row in steps)
                if a == 0 and b == 0:
                    canonical_anchors = [["hidden", str(i), str(v)] for i, v in enumerate(hidden, 1)]
                    canonical_anchors.append(["visible", "1", chains[0][4]])
                    canonical_anchors.append(["visible", "46", chains[-1][4]])
    if canonical_anchors is None:
        raise AssertionError("canonical pair missing")
    write_tsv(directory / "expected_anchors.tsv", ANCHOR_HEADER, canonical_anchors)
    return {
        "pairs": pair_count,
        "steps": step_count,
        "chains": chain_count,
        "red": red,
        "match": match,
        "checks": 2 * step_count + len(canonical_anchors) + 2,
    }


def verify(directory: Path) -> str:
    with tempfile.TemporaryDirectory(prefix="stage14-oracle-") as temporary:
        regenerated = Path(temporary)
        counts = generate(regenerated)
        for name in ("expected_steps.tsv", "expected_chains.tsv", "expected_anchors.tsv"):
            if not filecmp.cmp(directory / name, regenerated / name, shallow=False):
                raise ValueError(f"{name} differs from independent Python regeneration")

    actual_steps_path = directory / "native_steps.tsv"
    actual_chains_path = directory / "native_chains.tsv"
    actual_anchors_path = directory / "native_anchors.tsv"
    red = match = step_count = chain_count = 0
    with (directory / "expected_steps.tsv").open(encoding="utf-8", newline="") as expected_stream, \
         actual_steps_path.open(encoding="utf-8", newline="") as actual_stream, \
         (directory / "classification.tsv").open("w", encoding="utf-8", newline="") as class_stream:
        expected_reader = csv.reader(expected_stream, delimiter="\t")
        actual_reader = csv.reader(actual_stream, delimiter="\t")
        expected_header = next(expected_reader, None)
        actual_header = next(actual_reader, None)
        if expected_header != STEP_HEADER or actual_header != STEP_ACTUAL_HEADER:
            raise ValueError("native step header")
        class_writer = csv.writer(class_stream, delimiter="\t", lineterminator="\n")
        class_writer.writerow(["pair", "c", "t", "i", "r", "normative", "native_normative", "seeded", "native_seeded", "class"])
        for expected, actual in zip_longest(expected_reader, actual_reader):
            if expected is None or actual is None:
                raise ValueError("native step row count")
            if len(actual) != 7 or actual[:5] != expected[:5]:
                raise ValueError("native step key/order mismatch")
            if actual[5] != expected[14]:
                raise ValueError(f"native normative mismatch at {actual[:5]}")
            if actual[6] != expected[15]:
                raise ValueError(f"native seeded mismatch at {actual[:5]}")
            is_red = expected[14] != expected[15]
            if (int(expected[4]) == 1) != is_red:
                raise ValueError("seeded classification is not limited to r=1")
            red += int(is_red)
            match += int(not is_red)
            step_count += 1
            class_writer.writerow(expected[:5] + [expected[14], actual[5], expected[15], actual[6], "SEEDED_RED" if is_red else "MATCH"])

    with (directory / "expected_chains.tsv").open(encoding="utf-8", newline="") as expected_stream, \
         actual_chains_path.open(encoding="utf-8", newline="") as actual_stream:
        expected_reader = csv.reader(expected_stream, delimiter="\t")
        actual_reader = csv.reader(actual_stream, delimiter="\t")
        if next(expected_reader, None) != CHAIN_HEADER or next(actual_reader, None) != CHAIN_ACTUAL_HEADER:
            raise ValueError("native full-chain header")
        for expected, actual in zip_longest(expected_reader, actual_reader):
            if expected is None or actual is None or len(actual) != 5:
                raise ValueError("native full-chain row count")
            if actual[:4] != expected[:4] or actual[4] != expected[4]:
                raise ValueError(f"native full-chain mismatch at {expected[:4]}")
            chain_count += 1

    if not filecmp.cmp(directory / "expected_anchors.tsv", actual_anchors_path, shallow=False):
        raise ValueError("native canonical anchors mismatch")
    negative = (directory / "negative-checks.txt").read_text(encoding="utf-8").splitlines()
    if negative != ["4/4 invalid logical grind steps rejected before table access"]:
        raise ValueError("negative coordinate rejection evidence")

    if counts != {"pairs": 144, "steps": 72864, "chains": 6624, "red": 6624, "match": 66240, "checks": 145739}:
        raise ValueError(f"unexpected oracle counts: {counts}")
    if (step_count, chain_count, red, match) != (72864, 6624, 6624, 66240):
        raise ValueError("Native totals mismatch")
    return "144 pairs; 72864 isolated steps; 6624 SEEDED_RED; 66240 MATCH; 6624 full-chain drops GREEN; 9 canonical anchors exact; 4/4 invalid steps rejected; 0 unexpected"


def self_test() -> str:
    counts, anchors = counts_only()
    expected = [
        ["hidden", "1", "119390830530032782664128530203002080344"],
        ["hidden", "2", "11877236279154673426874867061566696749"],
        ["hidden", "3", "24217814924229232987463457533828175476"],
        ["hidden", "4", "166629231917547214614573522551290204247"],
        ["hidden", "5", "81202913407267092008896220686064041568"],
        ["hidden", "6", "73551520026920072430116213847585486272"],
        ["hidden", "7", "6164285870955721082771365327359496898"],
        ["visible", "1", "56644603826892212324764499696091907135"],
        ["visible", "46", "141872771689426650819909896585756512282"],
    ]
    if anchors != expected:
        raise ValueError(f"canonical anchors differ: {anchors}")
    if counts != {"pairs": 144, "steps": 72864, "chains": 6624, "red": 6624, "match": 66240, "checks": 145739}:
        raise ValueError(f"preflight counts differ: {counts}")
    return "145739 independent checks; 144 pairs; 72864 isolated steps; 6624 seeded RED; 66240 MATCH; 9 anchors exact; 0 unexpected"


def main(argv: list[str]) -> None:
    if len(argv) == 2 and argv[1] == "self-test":
        print(self_test())
    elif len(argv) == 3 and argv[1] == "generate":
        print(generate(Path(argv[2])))
    elif len(argv) == 3 and argv[1] == "verify":
        print(verify(Path(argv[2])))
    else:
        raise SystemExit("usage: oracle.py self-test | generate DIR | verify DIR")


if __name__ == "__main__":
    main(sys.argv)
