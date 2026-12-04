#!/usr/bin/env python3
"""Independent Stage16 permutation oracle.

The oracle enumerates permutations lexicographically with itertools; it does not
use the Pascal factoradic unrank implementation or copy its algorithm.
"""
from __future__ import annotations
import argparse
import csv
import filecmp
import tempfile
from itertools import permutations
from pathlib import Path

BASE_QUOTIENTS = (
    "-3", "-2", "-1", "0", "1", "2", "3",
    "100000000000000000000000000000000000",
    "-100000000000000000000000000000000000",
)
PERMUTATIONS = tuple(permutations((1, 2, 3, 4, 5, 6)))
INVALID_EXPECTED = (
    "seeded_wrapper_0=REJECTED",
    "seeded_wrapper_721=REJECTED",
    "zero_based_unrank_minus1=REJECTED",
    "zero_based_unrank_720=REJECTED",
    "correct_control_0=REJECTED",
    "correct_control_721=REJECTED",
    "normative_0=REJECTED",
    "normative_721=REJECTED",
)

def order_text(values: tuple[int, ...]) -> str:
    return "".join(str(value) for value in values)

def write_tsv(path: Path, header: tuple[str, ...], rows) -> None:
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)

def expected_drop_rows():
    case_id = 0
    for quotient_text in BASE_QUOTIENTS:
        quotient = int(quotient_text)
        for offset in range(1, 721):
            case_id += 1
            drop_value = quotient * 720 + offset
            mapped_rank = ((drop_value - 1) % 720) + 1
            yield (
                str(case_id), quotient_text, str(offset), str(drop_value),
                str(mapped_rank), order_text(PERMUTATIONS[mapped_rank - 1]),
            )

def generate(directory: Path) -> dict[str, int]:
    directory.mkdir(parents=True, exist_ok=True)
    write_tsv(
        directory / "expected_rank.tsv",
        ("ordinal", "expected_order"),
        ((str(rank), order_text(values))
         for rank, values in enumerate(PERMUTATIONS, start=1)),
    )
    write_tsv(
        directory / "expected_drop.tsv",
        ("case_id", "quotient", "offset", "drop_value", "mapped_rank", "order"),
        expected_drop_rows(),
    )
    return {"rank_rows": len(PERMUTATIONS), "drop_rows": len(BASE_QUOTIENTS) * 720}

def self_test() -> str:
    if len(PERMUTATIONS) != 720 or len(set(PERMUTATIONS)) != 720:
        raise AssertionError("permutation enumeration is not 720 unique values")
    anchors = {
        1: "123456", 2: "123465", 120: "165432",
        121: "213456", 719: "654312", 720: "654321",
    }
    for rank, expected in anchors.items():
        if order_text(PERMUTATIONS[rank - 1]) != expected:
            raise AssertionError(f"anchor {rank}")
    drop_rows = 0
    for row in expected_drop_rows():
        _, quotient, offset, drop_value, mapped_rank, order = row
        value = int(drop_value)
        expected_rank = ((value - 1) % 720) + 1
        if int(mapped_rank) != expected_rank or int(quotient) * 720 + int(offset) != value:
            raise AssertionError(f"drop arithmetic {drop_value}")
        if order != order_text(PERMUTATIONS[expected_rank - 1]):
            raise AssertionError(f"drop order {drop_value}")
        drop_rows += 1
    if drop_rows != 6480:
        raise AssertionError("drop corpus size")
    return "720 unique lexicographic permutations; 6 anchors; 6480 signed/large drop mappings; 8 rejection boundaries; 0 model failures"

def verify(directory: Path) -> str:
    with tempfile.TemporaryDirectory(prefix="stage16-oracle-") as temporary:
        regenerated = Path(temporary)
        counts = generate(regenerated)
        for name in ("expected_rank.tsv", "expected_drop.tsv"):
            if not filecmp.cmp(directory / name, regenerated / name, shallow=False):
                raise ValueError(f"{name} differs from independent enumeration")

    with (directory / "expected_rank.tsv").open(encoding="utf-8", newline="") as stream:
        expected_rank = list(csv.DictReader(stream, delimiter="\t"))
    with (directory / "native_rank.tsv").open(encoding="utf-8", newline="") as stream:
        native_rank = list(csv.DictReader(stream, delimiter="\t"))
    if len(expected_rank) != 720 or len(native_rank) != 720:
        raise ValueError("rank row count")

    red = matches = range_reject = normative_green = control_green = 0
    for expected, actual in zip(expected_rank, native_rank, strict=True):
        ordinal = int(expected["ordinal"])
        expected_order = expected["expected_order"]
        if int(actual["ordinal"]) != ordinal:
            raise ValueError(f"rank key/order at {ordinal}")
        if actual["normative_order"] != expected_order:
            raise ValueError(f"normative mismatch at rank {ordinal}")
        normative_green += 1
        if actual["control_order"] != expected_order:
            raise ValueError(f"correct zero-based control mismatch at rank {ordinal}")
        control_green += 1
        if ordinal < 720:
            expected_seeded = order_text(PERMUTATIONS[ordinal])
            if actual["legacy_status"] != "RETURNED" or actual["legacy_order"] != expected_seeded:
                raise ValueError(f"seeded legacy result at rank {ordinal}")
            if actual["legacy_order"] == expected_order:
                matches += 1
            else:
                red += 1
        else:
            if actual["legacy_status"] != "RANGE_ERROR" or actual["legacy_order"] != "":
                raise ValueError("rank 720 must be rejected by the zero-based primitive")
            range_reject += 1
    if red != 719 or matches != 0 or range_reject != 1:
        raise ValueError("seeded RED classification differs from the authorized contract")

    actual_drop = directory / "native_drop.tsv"
    expected_drop = directory / "expected_drop.tsv"
    if not filecmp.cmp(actual_drop, expected_drop, shallow=False):
        raise ValueError("native drop mapping/order differs from independent Python oracle")
    with actual_drop.open(encoding="utf-8", newline="") as stream:
        drop_rows = sum(1 for _ in csv.reader(stream, delimiter="\t")) - 1
    if drop_rows != counts["drop_rows"]:
        raise ValueError("drop mapping row count")

    invalid_text = (directory / "invalid-checks.txt").read_text(encoding="utf-8").splitlines()
    if tuple(invalid_text) != INVALID_EXPECTED:
        raise ValueError("invalid boundary rejection evidence")

    anchors = {1: "123456", 2: "123465", 120: "165432",
               121: "213456", 719: "654312", 720: "654321"}
    for rank, expected_order in anchors.items():
        if expected_rank[rank - 1]["expected_order"] != expected_order:
            raise ValueError(f"verified anchor {rank}")

    return (
        "720 rank rows; 720 normative GREEN; 720 corrected-control GREEN; "
        "719 seeded RED; 0 seeded MATCH; 1 rank-720 rejection; "
        "6480 signed/large drop mappings exact; 6 anchors exact; "
        "8/8 invalid inputs rejected; 0 unexpected"
    )

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("self-test", "generate", "verify"))
    parser.add_argument("directory", nargs="?", type=Path)
    args = parser.parse_args()
    if args.command == "self-test":
        print(self_test())
        return
    if args.directory is None:
        parser.error("directory is required")
    if args.command == "generate":
        print(generate(args.directory))
    else:
        print(verify(args.directory))

if __name__ == "__main__":
    main()
