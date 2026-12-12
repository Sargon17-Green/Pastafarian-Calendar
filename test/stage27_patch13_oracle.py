#!/usr/bin/env python3
"""Stage27 Patch13 stream oracle. Python integers, no production imports."""

import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path


MAX_M = (1 << 127) - 1
MAX_STEP = (1 << 31) - 1
STAGE26_FIXTURE_SHA256 = "196828e37d10fdc0b9198982546682375aad0a000ce3c98bbc4387fc8cbd6465"
ZERO_RESULT = (1, 0, 0, 0, 0)


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def at(m, first, step, offset):
    """One-based circular coordinate, evaluated with unbounded arithmetic."""
    return 1 + (first - 1 + step * offset) % m


def reference(m, n, first, step):
    if m < 1 or not 1 <= n <= m or not 1 <= first <= m or step not in (-1, 1):
        return ZERO_RESULT

    tail = m % n
    limit = m - tail
    offset = 0
    if first > limit:
        # The rejected suffix has length tail < n <= limit. In either
        # direction we must enter the accepted interval by offset tail.
        # We cannot leave it again before tail. Thus this predicate is
        # monotone on [0, tail], even though the whole stream is periodic.
        lo, hi = 0, tail
        require(at(m, first, step, hi) <= limit, "missing bracket")
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if at(m, first, step, mid) > limit:
                lo = mid
            else:
                hi = mid
        offset = hi
    x = at(m, first, step, offset)
    require(1 <= x <= limit, "accepted value outside covered blocks")
    if offset:
        require(at(m, first, step, offset - 1) > limit, "earlier accepted value")
    if m <= 20:
        # Direct traversal with explicit wrapping, independent of at().
        walked = first
        for distance in range(m):
            if walked <= limit:
                break
            walked += step
            if walked == 0:
                walked = m
            elif walked == m + 1:
                walked = 1
        require((distance, walked) == (offset, x), "small-ring traversal mismatch")
    pick = x - n * ((x - 1) // n)
    require(1 <= pick <= n, "selection outside bucket range")
    return 0, limit, x, offset, pick


def original_vectors():
    for m in range(1, 21):
        for n in range(1, m + 1):
            for first in range(1, m + 1):
                for step in (-1, 1):
                    yield "small", (m, n, first, step)
    m = MAX_M
    for n in (1, 2, 3, 6, 7, 10, 2**126 - 1, 2**126, m - 1, m):
        edge = m - m % n
        starts = {1, n, m - 1, m, edge - 1, edge, edge + 1, edge + 2}
        for first in sorted(starts):
            if 1 <= first <= m:
                for step in (-1, 1):
                    yield "real", (m, n, first, step)


def extra_vectors():
    # Exercise word boundaries, exact multiples, near-half divisors and
    # interior starts in long rejection tails. Duplicates are removed later.
    sizes = {MAX_M, MAX_M - 1}
    for bits in (31, 63, 64, 126):
        sizes.update((2**bits - 1, 2**bits, 2**bits + 1))
    for m in sorted(sizes):
        for n in sorted({1, 2, 3, 10, m // 3 + 1, m // 2, m // 2 + 1, m - 1, m}):
            edge = m - m % n
            starts = {1, n, edge - 1, edge, edge + 1, (edge + m) // 2, m - 1, m}
            for first in sorted(starts):
                if 1 <= first <= m:
                    for step in (-1, 1):
                        yield m, n, first, step


def controls():
    for m in (0, -1, -MAX_M):
        yield m, 1, 1, 1
    for m in (1, 11, MAX_M):
        for bad in (-MAX_M, -1, 0):
            yield m, bad, 1, 1
            yield m, 1, bad, -1
        if m < MAX_M:
            yield m, m + 1, 1, -1
            yield m, 1, m + 1, 1
        for step in (-MAX_STEP, -2, 0, 2, MAX_STEP):
            yield m, m, m, step


def vectors():
    seen = set()
    for group, vector in original_vectors():
        require(vector not in seen, "duplicate Stage26 vector")
        seen.add(vector)
        yield group, vector
    for vector in extra_vectors():
        if vector not in seen:
            seen.add(vector)
            yield "boundary", vector
    for vector in controls():
        require(vector not in seen, "duplicate control")
        seen.add(vector)
        yield "invalid", vector


def encode(values):
    return (" ".join(map(str, values)) + "\n").encode("ascii")


def inputs(items):
    return b"".join(encode(v) for _, v in items)


def model(items):
    lines = []
    groups = {k: Counter(rows=0, corrected=0, preserved=0, rejected_starts=0)
              for k in ("small", "real", "boundary")}
    invalid = 0
    longest = {-1: 0, 1: 0}
    for group, vector in items:
        m, n, first, step = vector
        result = reference(*vector)
        status, _, _, offset, pick = result
        if group == "invalid":
            require(result == ZERO_RESULT, "invalid vector did not fail closed")
            invalid += 1
        else:
            require(status == 0, "unexpected domain rejection")
            raw = (first - 1) % n + 1
            counts = groups[group]
            counts["rows"] += 1
            counts["corrected" if pick != raw else "preserved"] += 1
            counts["rejected_starts"] += int(offset != 0)
            longest[step] = max(longest[step], offset)
        lines.append(encode((*vector, *result)))
    for group, expected in (("small", (5740, 742, 4998, 886)), ("real", (100, 20, 80, 28))):
        keys = ("rows", "corrected", "preserved", "rejected_starts")
        require(tuple(groups[group][k] for k in keys) == expected, group + " baseline changed")
    require(all(value == 2**126 - 1 for value in longest.values()), "missing longest offsets")
    require(invalid == 40 and groups["boundary"]["rows"] > 0, "missing controls")
    lines.append(encode(("END", len(items))))
    report = {
        "groups": groups,
        "invalid_rows": invalid,
        "maximum_offset": {"backward": longest[-1], "forward": longest[1]},
        "rows": len(items),
        "stage26": {"rows": 5840, "corrected": 762, "preserved": 5078, "rejected_starts": 914},
    }
    return b"".join(lines), report


def compare(actual, expected):
    if actual != expected:
        index = next((i for i, (a, b) in enumerate(zip(actual, expected)) if a != b),
                     min(len(actual), len(expected)))
        raise ValueError(f"stream mismatch at byte {index}, row {expected.count(bytes([10]), 0, index) + 1}")


def mutations(expected):
    first, second, rest = expected.split(b"\n", 2)
    yield rest
    yield first + b"\n" + expected
    yield second + b"\n" + first + b"\n" + rest
    yield expected.rsplit(b"END ", 1)[0]
    yield expected.rsplit(b"END ", 1)[0] + b"END 0\n"
    yield expected[:-1]
    yield expected + b"\n"
    yield expected.replace(b" ", b"  ", 1)
    for col in range(9):
        fields = first.split()
        fields[col] = str(int(fields[col]) + 1).encode("ascii")
        yield b" ".join(fields) + expected[len(first):]
    # Invalid records must have status 1 and all four result fields zero.
    prefix, invalid, end, empty = expected.rsplit(b"\n", 3)
    for col in range(4, 9):
        fields = invalid.split()
        fields[col] = b"0" if col == 4 else b"1"
        yield b"\n".join((prefix, b" ".join(fields), end, empty))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("fixtures", "expected", "audit"))
    parser.add_argument("path", type=Path, nargs="?")
    args = parser.parse_args()
    if (args.path is not None) != (args.mode == "audit"):
        parser.error("only audit takes a required path")
    items = list(vectors())
    require(hashlib.sha256(inputs(items[:5840])).hexdigest() == STAGE26_FIXTURE_SHA256,
            "original Stage26 inputs changed")
    if args.mode == "fixtures":
        sys.stdout.buffer.write(inputs(items))
        return
    expected, report = model(items)
    if args.mode == "expected":
        sys.stdout.buffer.write(expected)
        return
    with args.path.open("rb") as stream:
        actual = stream.read(len(expected) + 1)
    compare(actual, expected)
    rejected = 0
    for bad in mutations(expected):
        try:
            compare(bad, expected)
        except ValueError:
            rejected += 1
        else:
            raise ValueError("corrupt control accepted")
    require(rejected == 22, "missing corruption controls")
    report.update(corrupt_stream_rejections=rejected, status="EXACT_STREAM_MATCH",
                  stream_sha256=hashlib.sha256(actual).hexdigest())
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
