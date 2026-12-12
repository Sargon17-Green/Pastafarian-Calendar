#!/usr/bin/env python3
"""Qısa normativ halqa üçün müstəqil tamədəd oracle və qərəz hesabatı."""
import hashlib
import json
import random
import sys
from collections import Counter
from fractions import Fraction
from itertools import zip_longest
from math import comb, perm
from pathlib import Path

M = 2**127 - 1

def cases():
    for m in range(1, 65):
        for n in range(1, m + 1):
            for first in range(1, m + 1):
                for step in (-1, 1):
                    yield (m, n, first, step)
    ns = {
        1, 2, 3, 5, 12, 45, 132, 922, 19044,
        comb(136, 16), perm(17, 17), perm(47, 24),
        M // 3, M // 2, M // 2 + 1, M - 2, M - 1, M,
    }
    rng = random.Random(20261212)
    ns.update(rng.randrange(1, M + 1) for _ in range(256))
    real = set()
    for n in sorted(ns):
        limit = (M // n) * n
        fs = {1, M, limit, limit + 1, limit - 1, M - 1, n, n + 1}
        fs.update(rng.randrange(1, M + 1) for _ in range(4))
        for first in fs:
            if 1 <= first <= M:
                for step in (-1, 1):
                    real.add((M, n, first, step))
    yield from sorted(real)
    yield from [
        (0, 1, 1, 1), (M + 1, 1, 1, 1),
        (M, 1, 0, 1), (M, 1, M + 1, 1),
        (M, 5, 1, 0), (M, 5, 1, 2), (M, 5, 1, -2),
        (M, 0, 1, 1), (M, M + 1, 1, 1),
    ]

def expected(m, n, first, step):
    if not (1 <= m <= M and 1 <= n <= m and 1 <= first <= m and step in (-1, 1)):
        return None
    limit = (m // n) * n
    if m <= 64 or m - limit <= 1024:
        # Həqiqi normativ dövr, namizədin düsturu deyil.
        x, offset = first, 0
        while x > limit:
            x = 1 + ((x - 1 + step) % m)
            offset += 1
        return x, offset, 1 + (x - 1) % n
    # Dairədə ilk qəbul intervalının sərhədinə yönlü məsafə.
    # Böyük qalıq üçün faktiki dövrün bütün addımlarını gəzmək mümkün deyil.
    if first <= limit:
        offset = 0
    else:
        boundary = {1: 1, -1: limit}[step]
        offset = ((boundary - first) * step) % m
    x = 1 + ((first - 1 + step * offset) % m)
    assert 1 <= x <= limit
    if offset:
        assert 1 + ((first - 1 + step * (offset - 1)) % m) > limit
        assert first > limit and offset <= m - limit
        if step == 1:
            assert first + offset == m + 1
        else:
            assert first - offset == limit
    return x, offset, 1 + (x - 1) % n

def generate(path):
    with path.open("w", encoding="ascii", newline="\n") as out:
        for i, row in enumerate(cases(), 1):
            out.write("\t".join(map(str, (i, *row))) + "\n")

def verify(inputs, outputs, report):
    distribution = {}
    small = real = invalid = loops = huge = 0
    max_offset = 0
    with inputs.open(encoding="ascii") as inp, outputs.open(encoding="ascii") as out:
        for i, (row, actual, raw) in enumerate(zip_longest(cases(), out, inp), 1):
            assert row is not None and actual is not None and raw is not None, ("ROW_COUNT", i)
            assert raw.rstrip("\n") == "\t".join(map(str, (i, *row))), ("INPUT", i)
            m, n, first, step = row
            want = expected(*row)
            fields = actual.rstrip("\n").split("\t")
            assert fields[0] == str(i), ("ID", i)
            if want is None:
                assert fields[1:] == ["ERR"], ("INVALID", i)
                invalid += 1
                continue
            assert fields[1:] == list(map(str, want)), ("MISMATCH", i, row, fields, want)
            if m <= 64:
                small += 1
                distribution.setdefault((m, n, step), Counter())[want[2]] += 1
            else:
                real += 1
            loops += int(m <= 64 or m % n <= 1024)
            huge += int(want[1] > 2**64 - 1)
            max_offset = max(max_offset, want[1])
    assert small == 2 * sum(m*m for m in range(1, 65))
    assert invalid == 9 and real >= 5000 and huge > 0
    assert len(distribution) == 2 * sum(range(1, 65))
    for (m, n, step), counts in distribution.items():
        q, r = divmod(m, n)
        expected_counts = [q] * n
        expected_counts[0 if step == 1 else -1] += r
        assert [counts[j] for j in range(1, n + 1)] == expected_counts
        assert sum(counts.values()) == m
        tv = Fraction(sum(abs(n*counts[j]-m) for j in range(1, n + 1)), 2*m*n)
        assert tv == Fraction(r*(n-1), m*n)
    q, r = divmod(M, 5)
    assert r == 2
    result = {
        "status": "CANONICAL_RING_QA_PASS_NOT_STAGE27_ACCEPTANCE",
        "small_exact": small, "real_exact": real, "invalid_exact": invalid,
        "literal_loop_exact": loops, "offset_over_u64": huge,
        "max_offset": str(max_offset),
        "distribution_cases": len(distribution),
        "n5_positive_counts": [str(q+2), *([str(q)]*4)],
        "n5_negative_counts": [*([str(q)]*4), str(q+2)],
        "n922_remainder": M % 922,
        "input_sha256": hashlib.sha256(inputs.read_bytes()).hexdigest(),
        "output_sha256": hashlib.sha256(outputs.read_bytes()).hexdigest(),
        "exact_uniformity_claimed": False, "production_changed": False,
        "wide_changed": False, "stage27_accepted": False,
    }
    report.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, sort_keys=True))

if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "generate":
        generate(Path(sys.argv[2]))
    elif len(sys.argv) == 5 and sys.argv[1] == "verify":
        verify(*(Path(p) for p in sys.argv[2:]))
    else:
        raise SystemExit("İstifadə: generate INPUT | verify INPUT OUTPUT REPORT")
