"""Independent exact output oracle; no imports from the implementation."""
import itertools
import pathlib
import sys


def expected_rows():
    changed = preserved = 0
    for rank, permutation in enumerate(itertools.permutations(range(1, 7))):
        yield "ORDER|" + "|".join(map(str, (rank, *permutation)))
        edges = dict(zip(permutation, permutation[1:] + permutation[:1]))
        fixed = dict(zip(range(1, 7), (2, 3, 4, 5, 6, 1)))
        for bowl in range(1, 7):
            result, old = edges[bowl], fixed[bowl]
            changed += result != old
            preserved += result == old
            yield f"QUERY|{rank}|{bowl}|{result}|{old}|0"
    if (changed, preserved) != (3456, 864):
        raise ValueError("independent count mismatch")
    yield "CONTROLS|PRE_LATCH|1440|INVALID_ID|1440|PRE_STIR|4320|STATE|13680"
    yield f"STAGE25_PATCH12_NATIVE_COMPLETE|720|4320|{changed}|{preserved}"


def verify(lines):
    for number, (actual, expected) in enumerate(
        itertools.zip_longest(lines, expected_rows()), 1
    ):
        if actual != expected:
            raise ValueError(f"line {number}: {actual!r} != {expected!r}")


def self_test():
    rows = list(expected_rows())
    verify(rows)
    if len(rows) != 5042:
        raise ValueError("line count")
    for bad in (rows[:-1], rows + ["extra"], ["bad"] + rows[1:],
                rows[:1] + ["QUERY|0|1|6|2|0"] + rows[2:]):
        try:
            verify(bad)
        except ValueError:
            continue
        raise ValueError("oracle accepted a corrupted stream")
    print("STAGE25_PATCH12_ORACLE_SELFTEST=5/5")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: stage25_patch12_oracle.py --self-test | native.stdout")
    if sys.argv[1] == "--self-test":
        self_test()
    else:
        verify(pathlib.Path(sys.argv[1]).read_text(encoding="ascii").splitlines())
        print("STAGE25_PATCH12_ORACLE_PASS|720|4320|3456|864")
