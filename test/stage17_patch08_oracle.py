#!/usr/bin/env python3
"""Independent normative rank/permutation oracle for Stage17 Patch08."""

from itertools import permutations
import subprocess
import sys

PERMUTATION_COUNT = 720
EDGE_VALUES = (
    "0",
    "-1",
    "-720",
    "721",
    "720",
    "1000000000000000000000000000000000000000000000000721",
    "-1000000000000000000000000000000000000000000000000001",
    "123456789012345678901234567890123456789012345678901234567890",
)


def require(condition, message):
    if not condition:
        raise SystemExit("STAGE17_PATCH08_ORACLE_FAIL: " + message)


def permutation_table():
    return tuple(permutations(range(1, 7)))


def corrected_one_based(value):
    return ((value - 1) % PERMUTATION_COUNT) + 1


def corrected_rank0(value):
    return corrected_one_based(value) - 1


def self_test():
    table = permutation_table()
    checks = [
        len(table) == 720,
        len(set(table)) == 720,
        table[0] == (1, 2, 3, 4, 5, 6),
        table[-1] == (6, 5, 4, 3, 2, 1),
        all(tuple(sorted(item)) == (1, 2, 3, 4, 5, 6) for item in table),
        all(table[i] < table[i + 1] for i in range(719)),
        corrected_one_based(1) == 1,
        corrected_rank0(1) == 0,
        corrected_one_based(720) == 720,
        corrected_rank0(720) == 719,
    ]
    require(all(checks), "independent lexicographic/rank self-test")
    print("STAGE17_PATCH08_ORACLE_SELFTEST=10/10")


def parse_permutation(text):
    values = tuple(int(part) for part in text.split(","))
    require(len(values) == 6, "permutation width")
    require(sorted(values) == [1, 2, 3, 4, 5, 6], "permutation domain")
    return values


def run_probe(executable):
    completed = subprocess.run(
        [executable], capture_output=True, text=True, timeout=30, check=False
    )
    require(completed.returncode == 0, f"Fortran probe exit {completed.returncode}")
    require(not completed.stderr.strip(), "Fortran probe stderr must be empty")

    table = permutation_table()
    order_lines = [line for line in completed.stdout.splitlines() if line.startswith("PATCH08_ORDER|")]
    edge_lines = [line for line in completed.stdout.splitlines() if line.startswith("PATCH08_EDGE|")]
    require(len(order_lines) == 720, f"expected 720 order rows, got {len(order_lines)}")
    require(len(edge_lines) == len(EDGE_VALUES), f"expected {len(EDGE_VALUES)} edge rows")
    require("PATCH08_RANK_BOUNDS=PASS" in completed.stdout, "rank bounds marker")
    require("PATCH08_PROBE_COMPLETE" in completed.stdout, "completion marker")

    observed_orders = []
    divergence_count = 0
    for expected_value, line in enumerate(order_lines, start=1):
        fields = line.split("|")
        require(len(fields) == 5, f"malformed order row: {line}")
        value = int(fields[1])
        one_based = int(fields[2])
        rank0 = int(fields[3])
        actual = parse_permutation(fields[4])
        require(value == expected_value, f"input sequence at {expected_value}")
        expected_one_based = corrected_one_based(value)
        expected_rank0 = expected_one_based - 1
        legacy_rank0 = value % PERMUTATION_COUNT
        require(one_based == expected_one_based, f"one-based residue for {value}")
        require(rank0 == expected_rank0, f"zero-based conversion for {value}")
        require(actual == table[expected_rank0], f"normative unrank for {value}")
        require(actual != table[legacy_rank0], f"legacy offset correction for {value}")
        observed_orders.append(actual)
        divergence_count += 1

    require(len(set(observed_orders)) == 720, "corrected outputs must cover all 720 permutations")

    edge_divergence_count = 0
    for expected_text, line in zip(EDGE_VALUES, edge_lines):
        fields = line.split("|")
        require(len(fields) == 5, f"malformed edge row: {line}")
        value_text = fields[1]
        value = int(value_text)
        one_based = int(fields[2])
        rank0 = int(fields[3])
        actual = parse_permutation(fields[4])
        require(value_text == expected_text, f"edge input mismatch for {expected_text}")
        expected_one_based = corrected_one_based(value)
        expected_rank0 = expected_one_based - 1
        legacy_rank0 = value % PERMUTATION_COUNT
        require(one_based == expected_one_based, f"Euclidean one-based edge residue for {expected_text}")
        require(rank0 == expected_rank0, f"edge zero-based rank for {expected_text}")
        require(actual == table[expected_rank0], f"edge normative unrank for {expected_text}")
        require(actual != table[legacy_rank0], f"edge legacy offset correction for {expected_text}")
        edge_divergence_count += 1

    require(divergence_count == 720, "all 720 one-based inputs must use normative rank")
    require(edge_divergence_count == 8, "all eight signed/large BigInt edges must be corrected")

    print(
        "STAGE17_PATCH08_EXPECTED_NORMATIVE=720/720; "
        "LEGACY_DIVERGENCE=720/720; EDGE_CASES=8/8"
    )
    print("STAGE17_PATCH08_NATIVE_GATE_PASS")


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "--self-test":
        self_test()
    elif len(sys.argv) == 2:
        run_probe(sys.argv[1])
    else:
        raise SystemExit("usage: stage17_patch08_oracle.py --self-test | FORTRAN_EXE")
