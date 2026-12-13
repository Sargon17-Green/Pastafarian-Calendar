#!/usr/bin/env python3
"""Patch14 exact stream gate. Only the input generator is shared with Discovery14."""

import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

from stage28_discovery14_oracle import vectors as prior_inputs


MAX_M = 2**127 - 1
MAX_N = 10**320 - 1
PREFIX_HASH = "a45307b3ef16ac8c8dd54ce172d937b61f8196a410ef5db5e130c159be114e6d"
OBSERVATION = "8c482d68f6884458995e7db3338a631639de1982050ff7fe2b0aea9716c9684d"
WIDE_HASH = "43b1b5344382d7738014d5637b88f756bcd3c4f7b05f19a8b1d383f09bd0ed38"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def encode(*fields):
    return (" ".join(map(str, fields)) + "\n").encode("ascii")


def cases():
    prefix = [v for _, v in prior_inputs()]
    require(len(set(prefix)) == len(prefix) == 3212, "prefix length")
    require(hashlib.sha256(b"".join(encode(*v) for v in prefix)).hexdigest() == PREFIX_HASH,
            "Stage28 fixture drift")
    extra = set()
    # Exercise many wraps, machine and limb boundaries, exact powers and long rejections.
    for m in (2, 3, 7, 10, 10**9 - 1, 10**9, 10**9 + 1, 2**63 - 1, 2**64, MAX_M - 1, MAX_M):
        counts = {m - 1, m, m + 1, 2**127, 2**128 - 1, 2**256, MAX_N}
        for exponent in (2, 3, 4, 7, 9, 31, 127, 511, 1063):
            size = m**exponent
            if size > 2 * MAX_N:
                break
            counts.update([size - 1, size, size + 1, size // 2 + 1])
        for n in counts:
            if 1 <= n <= MAX_N:
                for x in {1, 2, (m + 1) // 2, m - 1, m}:
                    for step in (-1, 1):
                        extra.add((m, n, x, step))
    for m in (3, 10**9, MAX_M - 1):
        for n in (m, m + 1, MAX_N):
            for x, step in ((m + 1, 1), (0, -1), (m, 0), (m, -2)):
                extra.add((m, n, x, step))
    return prefix + sorted(extra.difference(prefix))


def first_hit(m, n, x, step):
    """Evaluate from the most significant digit and bisect the first covered position."""
    width = 1
    # Repeated division of N-1 gives the least positive width, including exact powers.
    q = (n - 1) // m
    while q:
        width += 1
        q //= m
    size = m**width
    require(size >= n and (width == 1 or size // m < n), "width")
    word = 0
    for i in range(width - 1, -1, -1):
        word = word * m + (x - 1 + i * step) % m
    limit = size - size % n

    def coordinate(t):
        return (word + step * t) % size + 1

    # In at most size % n steps a rejected start reaches the prefix.
    # This interval is shorter than N, so it cannot exit the prefix again.
    left, right = -1, size % n
    require(coordinate(right) <= limit or coordinate(0) <= limit, "no covered position")
    if coordinate(0) <= limit:
        right = 0
    while right - left > 1:
        mid = (left + right) // 2
        if coordinate(mid) <= limit:
            right = mid
        else:
            left = mid
    accepted = coordinate(right)
    require(1 <= accepted <= limit and (right == 0 or coordinate(right - 1) > limit),
            "wrong first hit")
    pick = accepted % n or n
    if size <= 4096:
        digits = [(x - 1 + step * i) % m for i in range(width)]
        y = 1 + sum(v * m**i for i, v in enumerate(digits))
        require(y == word + 1, "digit order")
        for distance in range(size):
            if y <= limit:
                break
            y += step
            if y > size:
                y = 1
            elif y < 1:
                y = size
        require((distance, y) == (right, accepted), "literal rejection")
    return width, size, word + 1, limit, right, accepted, pick


def predict(items):
    groups = [Counter(), Counter()]
    baseline = hashlib.sha256()
    wide = hashlib.sha256()
    rows = []
    examples = {}
    max_offsets = {-1: 0, 1: 0}
    max_places = 0
    for i, v in enumerate(items):
        m, n, x, step = v
        require(abs(n) <= MAX_N and abs(m) <= MAX_M and abs(x) <= MAX_M, "transport width")
        valid = m >= 2 and n > 0 and 1 <= x <= m and step in (-1, 1)
        group = groups[int(i >= 3212)]
        if valid:
            trace = first_hit(*v)
            width, size, initial, limit, distance, accepted, pick = trace
            category = "wide" if n > m else "short"
            require((width > 1) == (n > m), "dispatcher")
            result = (0, *trace)
            if n > m:
                if i < 3212:
                    wide.update(encode(*v, *trace))
                prior = (2, 0, 0)
                group["wide_rejections"] += int(distance > 0)
                group["picks_above_m"] += int(pick > m)
                max_offsets[step] = max(max_offsets[step], distance)
                max_places = max(max_places, width)
                if distance and step == 1:
                    examples.setdefault("forward", i)
                if distance and step == -1:
                    examples.setdefault("backward", i)
            else:
                prior = (0, limit, pick)
                require(size == m and initial == x, "short start changed")
            if size <= 4096:
                group["literal"] += 1
        else:
            category = "invalid"
            result = (1, 0, 0, 0, 0, 0, 0, 0)
            prior = (1, 0, 0)
        group[category] += 1
        if i < 3212:
            baseline.update(encode(*v, *prior))
        examples.setdefault(category, i)
        rows.append(encode(*v, *result))
    baseline.update(encode("END", 3212))
    require(baseline.hexdigest() == OBSERVATION, "original observed stream")
    require(wide.hexdigest() == WIDE_HASH, "original reference digest")
    require([groups[0][k] for k in ("short", "wide", "invalid", "wide_rejections", "picks_above_m")]
            == [554, 2614, 44, 489, 1793], "baseline totals")
    require(min(max_offsets.values()) > MAX_M and max_places == 1064, "missing limit case")
    rows.append(encode("END", len(items)))
    report = dict(rows=len(items), prefix=groups[0], additional=groups[1],
                  max_places=max_places, max_offset_bits={k: v.bit_length() for k, v in max_offsets.items()},
                  original_stream_sha256=baseline.hexdigest(), original_wide_sha256=wide.hexdigest())
    return rows, examples, report


def mutations(rows, examples):
    stream = b"".join(rows)
    yield stream[len(rows[0]):]
    yield rows[0] + stream
    yield rows[1] + rows[0] + stream[len(rows[0]) + len(rows[1]):]
    yield stream[:-len(rows[-1])]
    yield stream[:-len(rows[-1])] + b"END 0\n"
    yield stream[:-1]
    yield stream + b"\n"
    yield stream.replace(b" ", b"  ", 1)
    for group in ("short", "invalid", "forward", "backward"):
        index = examples[group]
        fields = list(map(int, rows[index].split()))
        require(len(fields) == 12, "column count")
        for j in range(12):
            changed = fields.copy()
            changed[j] += 1
            yield b"".join(rows[:index] + [encode(*changed)] + rows[index+1:])


def compare(received, expected):
    if received != expected:
        raise ValueError("byte stream differs")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["fixtures", "expected", "audit"])
    parser.add_argument("path", type=Path, nargs="?")
    args = parser.parse_args()
    require((args.mode == "audit") == (args.path is not None), "audit needs one path")
    items = cases()
    if args.mode == "fixtures":
        sys.stdout.buffer.writelines(encode(*v) for v in items)
        return
    rows, examples, report = predict(items)
    expected = b"".join(rows)
    if args.mode == "expected":
        sys.stdout.buffer.write(expected)
        return
    with args.path.open("rb") as f:
        received = f.read(len(expected) + 1)
    compare(received, expected)
    rejected = 0
    for altered in mutations(rows, examples):
        try:
            compare(altered, expected)
        except ValueError:
            rejected += 1
        else:
            raise ValueError("corrupted stream accepted")
    require(rejected == 56, "corruption count")
    report.update(status="EXACT_STREAM_MATCH", corrupt_stream_rejections=rejected,
                  stream_sha256=hashlib.sha256(received).hexdigest())
    print(json.dumps(report, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
