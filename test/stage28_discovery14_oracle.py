#!/usr/bin/env python3
"""Independent Stage28 checks for short-ring coverage and the missing wide path.

The reference operates on unbounded Python integers. The observed Fortran
interface is only required to diagnose wide requests, never to select them.
"""

import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path


M = 2**127 - 1
LARGEST_N = 10**320 - 1
MAX_STEP = 2**31 - 1


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def encode(values):
    return (" ".join(map(str, values)) + "\n").encode("ascii")


def vectors():
    for m in range(2, 9):
        for n in range(1, m * m + 2):
            for first in range(1, m + 1):
                for step in (-1, 1):
                    yield "small", (m, n, first, step)

    counts = {1, 2, 3, 6, 7, 10, M // 2, M // 2 + 1, M - 1, M, M + 1, LARGEST_N}
    for k in range(2, 9):
        power = M**k
        counts.update((power - 1, power, power + 1, power // 2 + 1))
    for n in sorted(counts):
        starts = {1, 2, M // 2, M // 2 + 1, M - 1, M}
        if n <= M:
            edge = M - M % n
            starts.update((n, edge - 1, edge, edge + 1))
        for first in sorted(x for x in starts if 1 <= x <= M):
            for step in (-1, 1):
                yield "full_width", (M, n, first, step)

    for m in (-M, -1, 0, 1):
        yield "invalid", (m, 1, 1, 1)
    for m in (2, M):
        for n in (-LARGEST_N, -1, 0):
            yield "invalid", (m, n, 1, 1)
        # Invalid first or step takes precedence over the unsupported-wide status.
        for n in (1, LARGEST_N):
            for first in (-M, -1, 0):
                yield "invalid", (m, n, first, 1)
            if m < M:
                yield "invalid", (m, n, m + 1, -1)
            for step in (-MAX_STEP, -2, 0, 2, MAX_STEP):
                yield "invalid", (m, n, m, step)


def literal(m, n, first, step):
    """Small-domain definition, including unit stepping on the assembled number."""
    require(2 <= m <= 8 and 1 <= n <= m * m + 1, "outside literal check domain")
    value, space, places, answer = 1, 1, 0, first
    while space < n or places == 0:
        value += (answer - 1) * space
        space *= m
        places += 1
        answer += step
        if answer > m:
            answer = 1
        elif answer < 1:
            answer = m
    initial = value
    limit = (space // n) * n
    for distance in range(space):
        if value <= limit:
            return places, space, initial, limit, distance, value, 1 + (value - 1) % n
        value += step
        if value > space:
            value = 1
        elif value < 1:
            value = space
    raise ValueError("small reference exhausted the ring")


def reference(m, n, first, step):
    """Find the minimal digit count and the first covered ring coordinate."""
    # The power reaches n within bit_length(n) digits for m >= 2.
    low, high = 1, n.bit_length()
    while low < high:
        mid = (low + high) // 2
        if m**mid >= n:
            high = mid
        else:
            low = mid + 1
    places = low
    space = m**places
    require(space >= n and (places == 1 or space // m < n), "nonminimal width")

    # Reverse Horner evaluation makes the first answer the least significant digit.
    word = 0
    for j in reversed(range(places)):
        word = m * word + ((first - 1 + step * j) % m)
    require(0 <= word < space, "bad assembled word")
    limit = space - space % n
    initial = word + 1
    distance = 0
    if initial > limit:
        # All rejected positions form the single suffix [limit+1, space].
        # Crossing either boundary once reaches the covered prefix. Earlier
        # unit steps remain in that suffix, including for very large powers.
        distance = space - word if step == 1 else initial - limit
        previous = (word + step * (distance - 1)) % space + 1
        require(previous > limit, "reference skipped an accepted coordinate")
    accepted = (word + step * distance) % space + 1
    require(1 <= accepted <= limit, "reference failed to reach the covered prefix")
    pick = accepted - ((accepted - 1) // n) * n
    require(1 <= pick <= n, "reference selected outside range")
    return places, space, initial, limit, distance, accepted, pick


def model(items):
    counts = {group: Counter() for group in ("small", "full_width", "invalid")}
    widths = Counter()
    reference_hash = hashlib.sha256()
    directions = Counter()
    examples = []
    lines = []
    for group, v in items:
        m, n, first, step = v
        c = counts[group]
        c["rows"] += 1
        require(abs(m) <= M and abs(first) <= M and abs(n) <= LARGEST_N
                and abs(step) <= MAX_STEP, "input exceeds transport limits")
        valid = m >= 2 and n >= 1 and 1 <= first <= m and step in (-1, 1)
        require(valid == (group != "invalid"), "incorrect control classification")
        if not valid:
            observed = (1, 0, 0)
        else:
            result = reference(*v)
            places, space, initial, limit, distance, accepted, pick = result
            if group == "small":
                require(result == literal(*v), "literal traversal disagrees with reference")
                c["literal_checks"] += 1
            if n <= m:
                require(places == 1 and initial == first, "short path changed the answer")
                c["short_success"] += 1
                c["short_rejected_starts"] += int(distance > 0)
                observed = (0, limit, pick)
            else:
                require((m // n) * n == 0 and places >= 2, "unexpected short coverage")
                c["wide_unsupported"] += 1
                c["wide_reference_nonzero_offsets"] += int(distance > 0)
                c["wide_reference_picks_above_m"] += int(pick > m)
                widths[places] += 1
                if distance:
                    directions[step] += 1
                reference_hash.update(encode((*v, *result)))
                if (m, n, first, step) in ((3, 5, 1, -1), (3, 5, 2, 1), (3, 10, 1, 1)):
                    examples.append({"input": v, "places": places, "space": space,
                                     "initial": initial, "limit": limit, "offset": distance,
                                     "accepted": accepted, "reference_pick": pick})
                observed = (2, 0, 0)
        lines.append(encode((*v, *observed)))
    lines.append(encode(("END", len(items))))
    small = counts["small"]
    require(small["rows"] == small["literal_checks"] == 2660, "small domain incomplete")
    require(small["short_success"] == 406 and small["wide_unsupported"] == 2254,
            "small partition changed")
    require(set(widths) == set(range(2, 10)) and set(directions) == {-1, 1},
            "missing wide witness")
    require(len(examples) == 3, "missing reference examples")
    return b"".join(lines), {
        "rows": len(items),
        "groups": counts,
        "short_success": sum(c["short_success"] for c in counts.values()),
        "wide_unsupported": sum(c["wide_unsupported"] for c in counts.values()),
        "invalid_rows": counts["invalid"]["rows"],
        "wide_reference": {
            "digits": dict(widths),
            "examples": examples,
            "nonzero_offsets_by_step": dict(directions),
            "sha256": reference_hash.hexdigest(),
        },
    }


def compare(actual, expected):
    if actual != expected:
        pos = next((i for i, (x, y) in enumerate(zip(actual, expected)) if x != y),
                   min(len(actual), len(expected)))
        raise ValueError(f"stream mismatch at byte {pos}")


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
    rows = expected.splitlines()
    for status in (b"0", b"1", b"2"):
        row = next(r for r in rows[:-1] if r.split()[4] == status)
        for i in range(7):
            fields = row.split()
            fields[i] = str(int(fields[i]) + 1).encode("ascii")
            yield expected.replace(row + b"\n", b" ".join(fields) + b"\n", 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("fixtures", "expected", "audit"))
    parser.add_argument("path", type=Path, nargs="?")
    args = parser.parse_args()
    if (args.path is not None) != (args.mode == "audit"):
        parser.error("only audit requires a path")
    items = list(vectors())
    require(len({v for _, v in items}) == len(items), "duplicate fixture")
    if args.mode == "fixtures":
        sys.stdout.buffer.writelines(encode(v) for _, v in items)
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
    require(rejected == 29, "incomplete corruption checks")
    report.update(corrupt_stream_rejections=rejected, status="EXACT_STREAM_MATCH",
                  stream_sha256=hashlib.sha256(actual).hexdigest())
    print(json.dumps(report, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
