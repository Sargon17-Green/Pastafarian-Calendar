#!/usr/bin/env python3
"""Independent lexicographic permutation oracle for Stage16 Discovery08."""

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
        raise SystemExit("STAGE16_DISCOVERY08_ORACLE_FAIL: " + message)


def permutation_table():
    return tuple(permutations(range(1, 7)))


def self_test():
    table = permutation_table()
    checks = [
        len(table) == 720,
        len(set(table)) == 720,
        table[0] == (1, 2, 3, 4, 5, 6),
        table[-1] == (6, 5, 4, 3, 2, 1),
        all(tuple(sorted(item)) == (1, 2, 3, 4, 5, 6) for item in table),
        all(table[i] < table[i + 1] for i in range(719)),
        (1 % 720) == 1,
        ((1 - 1) % 720) == 0,
        (720 % 720) == 0,
        ((720 - 1) % 720) == 719,
    ]
    require(all(checks), "independent factoradic/rank self-test")
    print("STAGE16_DISCOVERY08_ORACLE_SELFTEST=10/10")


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
    order_lines = [line for line in completed.stdout.splitlines() if line.startswith("LEGACY_ORDER|")]
    edge_lines = [line for line in completed.stdout.splitlines() if line.startswith("LEGACY_EDGE|")]
    require(len(order_lines) == 720, f"expected 720 order rows, got {len(order_lines)}")
    require(len(edge_lines) == len(EDGE_VALUES), f"expected {len(EDGE_VALUES)} edge rows")
    require("LEGACY_RANK_BOUNDS=PASS" in completed.stdout, "rank bounds marker")
    require("STAGE16_DISCOVERY08_PROBE_COMPLETE" in completed.stdout, "completion marker")

    observed_orders = []
    divergence_count = 0
    for expected_value, line in enumerate(order_lines, start=1):
        fields = line.split("|")
        require(len(fields) == 4, f"malformed order row: {line}")
        value = int(fields[1])
        rank0 = int(fields[2])
        actual = parse_permutation(fields[3])
        require(value == expected_value, f"order input sequence at {expected_value}")
        legacy_rank = value % PERMUTATION_COUNT
        normative_rank = (value - 1) % PERMUTATION_COUNT
        require(rank0 == legacy_rank, f"legacy residue for value {value}")
        require(actual == table[legacy_rank], f"lexicographic unrank for value {value}")
        require(actual != table[normative_rank], f"expected one-based/zero-based divergence at {value}")
        observed_orders.append(actual)
        divergence_count += 1

    require(len(set(observed_orders)) == 720, "720 consecutive legacy outputs must cover all permutations")

    edge_divergence_count = 0
    for expected_value, line in zip(EDGE_VALUES, edge_lines):
        fields = line.split("|")
        require(len(fields) == 4, f"malformed edge row: {line}")
        value_text = fields[1]
        value = int(value_text)
        rank0 = int(fields[2])
        actual = parse_permutation(fields[3])
        require(value_text == expected_value, f"edge order mismatch for {expected_value}")
        legacy_rank = value % PERMUTATION_COUNT
        normative_rank = (value - 1) % PERMUTATION_COUNT
        require(rank0 == legacy_rank, f"Euclidean BigInt residue for {expected_value}")
        require(actual == table[legacy_rank], f"edge lexicographic unrank for {expected_value}")
        require(actual != table[normative_rank], f"edge divergence for {expected_value}")
        edge_divergence_count += 1

    require(divergence_count == 720, "all 720 one-based inputs must expose the legacy offset")
    require(edge_divergence_count == 8, "all signed/large BigInt edge cases must diverge")

    print(
        "STAGE16_DISCOVERY08_EXPECTED_DIVERGENCE=720/720; "
        "EDGE_CASES=8/8; RANK_BOUNDS=2/2"
    )
    print("STAGE16_DISCOVERY08_NATIVE_GATE_PASS")


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "--self-test":
        self_test()
    elif len(sys.argv) == 2:
        run_probe(sys.argv[1])
    else:
        raise SystemExit("usage: stage16_discovery08_oracle.py --self-test | FORTRAN_EXE")
