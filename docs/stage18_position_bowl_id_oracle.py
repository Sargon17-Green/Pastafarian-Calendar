#!/usr/bin/env python3
"""Independent Stage18 position-to-bowl-ID oracle using itertools permutations."""
from __future__ import annotations
import csv
import sys
from itertools import permutations
from pathlib import Path

PERMUTATIONS = tuple(permutations((1, 2, 3, 4, 5, 6)))
BASE_QUOTIENTS = (-3, -2, -1, 0, 1, 2, 3, 10**35, -(10**35))
ANCHORS = {1:"123456", 2:"123465", 120:"165432", 121:"213456", 719:"654312", 720:"654321"}


def order_text(order):
    return "".join(str(x) for x in order)


def seeded_next(order, bowl_id):
    # Deliberately wrong: bowl_id is treated as a one-based position.
    return order[bowl_id % 6]


def correct_next(order, bowl_id):
    position = order.index(bowl_id)
    return order[(position + 1) % 6]


def write_tsv(path, header, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def read_tsv(path):
    with path.open("r", encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def self_test():
    if len(PERMUTATIONS) != 720 or len(set(PERMUTATIONS)) != 720:
        raise AssertionError("permutation enumeration")
    for ordinal, expected in ANCHORS.items():
        if order_text(PERMUTATIONS[ordinal - 1]) != expected:
            raise AssertionError(f"anchor {ordinal}")
    red = match = 0
    per_bowl = {b: [0, 0] for b in range(1, 7)}
    for order in PERMUTATIONS:
        for bowl_id in range(1, 7):
            correct = correct_next(order, bowl_id)
            seeded = seeded_next(order, bowl_id)
            if correct == seeded:
                match += 1
                per_bowl[bowl_id][1] += 1
            else:
                red += 1
                per_bowl[bowl_id][0] += 1
    if (red, match) != (3600, 720):
        raise AssertionError((red, match))
    if any(counts != [600, 120] for counts in per_bowl.values()):
        raise AssertionError(per_bowl)
    if (red * 9, match * 9) != (32400, 6480):
        raise AssertionError("nine live drop blocks")
    print("720 unique permutations; 4320 permutation/ID queries; 3600 seeded RED; 720 seeded MATCH; 9 live blocks => 38880 queries, 32400 RED, 6480 MATCH; 4 invalid boundaries")


def generate(directory):
    directory.mkdir(parents=True, exist_ok=True)
    rows = []
    drop_case = 0
    case_id = 0
    for quotient in BASE_QUOTIENTS:
        for offset in range(1, 721):
            drop_case += 1
            drop_value = quotient * 720 + offset
            rank1 = ((drop_value - 1) % 720) + 1
            order = PERMUTATIONS[rank1 - 1]
            for bowl_id in range(1, 7):
                case_id += 1
                correct = correct_next(order, bowl_id)
                seeded = seeded_next(order, bowl_id)
                classification = "SEEDED_MATCH" if correct == seeded else "SEEDED_RED"
                rows.append((
                    case_id, drop_case, quotient, offset, drop_value,
                    order_text(order), bowl_id, correct, seeded, classification,
                ))
    write_tsv(
        directory / "expected.tsv",
        ("case_id","drop_case","quotient","offset","drop_value","order",
         "queried_bowl_id","correct_next","seeded_next","classification"),
        rows,
    )
    print({"drop_values": drop_case, "query_cases": case_id})


def verify(directory):
    expected = read_tsv(directory / "expected.tsv")
    native = read_tsv(directory / "native.tsv")
    if len(expected) != 38880 or len(native) != 38880:
        raise AssertionError("query case count")
    red = match = 0
    per_bowl = {b: [0, 0] for b in range(1, 7)}
    for exp, got in zip(expected, native, strict=True):
        value = int(exp["drop_value"])
        rank1 = ((value - 1) % 720) + 1
        order = PERMUTATIONS[rank1 - 1]
        bowl_id = int(exp["queried_bowl_id"])
        correct = correct_next(order, bowl_id)
        seeded = seeded_next(order, bowl_id)
        classification = "SEEDED_MATCH" if correct == seeded else "SEEDED_RED"
        expected_drop_case = (int(exp["case_id"]) - 1) // 6 + 1
        if exp["order"] != order_text(order) or int(exp["drop_case"]) != expected_drop_case:
            raise AssertionError("oracle row identity")
        if (exp["correct_next"], exp["seeded_next"], exp["classification"]) != (str(correct),str(seeded),classification):
            raise AssertionError("oracle expectation")
        for field in ("case_id","drop_case","quotient","offset","drop_value","order",
                      "queried_bowl_id","correct_next","seeded_next","classification"):
            if got[field] != exp[field]:
                raise AssertionError(f"native mismatch {field} at case {exp['case_id']}")
        if classification == "SEEDED_RED":
            red += 1
            per_bowl[bowl_id][0] += 1
        else:
            match += 1
            per_bowl[bowl_id][1] += 1
    if (red, match) != (32400, 6480):
        raise AssertionError((red, match))
    if any(counts != [5400,1080] for counts in per_bowl.values()):
        raise AssertionError(per_bowl)
    invalid = {}
    for line in (directory/"invalid-checks.txt").read_text(encoding="utf-8").splitlines():
        key, value = line.split("=", 1)
        invalid[key] = value
    if invalid != {
        "control_query_0":"REJECTED",
        "control_query_7":"REJECTED",
        "seeded_query_0":"REJECTED",
        "seeded_query_7":"REJECTED",
    }:
        raise AssertionError(invalid)
    print("6480/6480 live drop values; 38880/38880 bowl-ID queries exact; 32400 seeded RED; 6480 seeded MATCH; 5400 RED + 1080 MATCH per ID; 4/4 invalid boundaries rejected; 0 unexpected")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("usage: oracle.py self-test|generate DIR|verify DIR")
    cmd=sys.argv[1]
    if cmd=="self-test":
        self_test()
    elif cmd=="generate" and len(sys.argv)==3:
        generate(Path(sys.argv[2]))
    elif cmd=="verify" and len(sys.argv)==3:
        verify(Path(sys.argv[2]))
    else:
        raise SystemExit("invalid command or arguments")


if __name__=="__main__":
    main()
