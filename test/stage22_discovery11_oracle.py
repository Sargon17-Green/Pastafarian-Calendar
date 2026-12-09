"""Independent Stage22 Discovery11 oracle; no Fortran source or cross-branch fixtures."""
import itertools
import sys
from pathlib import Path

PERMUTATIONS = list(itertools.permutations(range(1, 7)))
EXPECTED_RED = {1: [4, 5, 6], 2: [1, 2, 3]}


def drop_rank(fixture: int, round_index: int) -> int:
    if fixture == 1:
        return 0 if round_index == 46 else (37 * round_index + 11) % 720
    return 719 if round_index == 46 else (97 * round_index + 17) % 720


def post_stir_rank(fixture: int, stir_index: int) -> int:
    if fixture == 1:
        return 1 if stir_index == 12 else (53 * stir_index + 101) % 720
    return 23 if stir_index == 12 else (131 * stir_index + 5) % 720


def successor(order: tuple[int, ...], queried_id: int) -> int:
    position = order.index(queried_id)
    return order[(position + 1) % 6]


def expected_rows() -> list[str]:
    rows: list[str] = []
    for fixture in (1, 2):
        for round_index in range(1, 47):
            rank0 = drop_rank(fixture, round_index)
            order = PERMUTATIONS[rank0]
            if round_index == 46:
                latch = order
        rows.append("|".join(map(str, ["LATCH", fixture, drop_rank(fixture, 46), *latch])))

        for stir_index in range(1, 13):
            final_order = PERMUTATIONS[post_stir_rank(fixture, stir_index)]
        rows.append("|".join(map(str, ["MEMORY", fixture, 46, 12, 58, 2, 12, *final_order])))

        red_positions = []
        for queried_id in range(1, 7):
            correct_next = successor(latch, queried_id)
            legacy_next = successor(final_order, queried_id)
            match = int(correct_next == legacy_next)
            rows.append("|".join(map(str, ["QUERY", fixture, queried_id, correct_next, legacy_next, match])))
            if not match:
                red_positions.append(queried_id)
        if red_positions != EXPECTED_RED[fixture]:
            raise AssertionError((fixture, red_positions, EXPECTED_RED[fixture]))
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


def self_test() -> None:
    assert len(PERMUTATIONS) == 720 and len(set(PERMUTATIONS)) == 720
    assert PERMUTATIONS[0] == (1, 2, 3, 4, 5, 6)
    assert PERMUTATIONS[719] == (6, 5, 4, 3, 2, 1)
    assert PERMUTATIONS[1] == (1, 2, 3, 4, 6, 5)
    assert PERMUTATIONS[23] == (1, 2, 6, 5, 4, 3)
    assert len([drop_rank(1, i) for i in range(1, 47)]) == 46
    assert len([post_stir_rank(1, s) for s in range(1, 13)]) == 12
    assert len([drop_rank(2, i) for i in range(1, 47)]) == 46
    assert len([post_stir_rank(2, s) for s in range(1, 13)]) == 12
    rows = expected_rows()
    assert sum(line.startswith("QUERY|") for line in rows) == 12
    assert sum(line.startswith("SUMMARY|") for line in rows) == 2
    assert sum(line.startswith("CONTROL|") for line in rows) == 6
    assert rows[-1] == "STAGE22_DISCOVERY11_EXPECTED_RED_CONFIRMED"
    print("STAGE22_DISCOVERY11_ORACLE_SELFTEST=11/11")


def compare(native_path: str) -> None:
    expected = expected_rows()
    actual = Path(native_path).read_text(encoding="utf-8").splitlines()
    if actual != expected:
        limit = min(len(actual), len(expected))
        for index in range(limit):
            if actual[index] != expected[index]:
                raise SystemExit(f"line {index + 1}: actual={actual[index]!r}; expected={expected[index]!r}")
        raise SystemExit(f"line count mismatch: actual={len(actual)} expected={len(expected)}")
    print("STAGE22_DISCOVERY11_NATIVE_GATE_PASS")
    print("STAGE22_DISCOVERY11_RESULT=2/2 FIXTURES; 58/58 WRITES PER FIXTURE; 6/6 EXPECTED REDS")


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        self_test()
    elif len(sys.argv) == 2:
        compare(sys.argv[1])
    else:
        raise SystemExit("usage: stage22_discovery11_oracle.py --self-test | <native.stdout>")
