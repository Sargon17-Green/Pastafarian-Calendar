#!/usr/bin/env python3
"""Independent forward insertion count; no COBOL execution or acceptance."""
import hashlib
import itertools
import json
import sys
from functools import lru_cache
from math import comb

if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)

def insertion_count(lengths):
    # Restrict a valid word to its first k symbols. Its final symbol is k.
    # d[p] counts restricted words whose symbol k first occurs at position p.
    # When adding symbol k+1, its first occurrence q must exceed p and
    # its last occurrence must be the final position. After q there are
    # L-q+1 old symbols and n-2 indistinguishable new interior occurrences.
    if not lengths or any(n < 2 for n in lengths):
        raise ValueError("expected nonempty lengths >= 2")
    d = {1: 1}
    L = lengths[0]
    for n in lengths[1:]:
        prefix = 0
        next_d = {}
        for q in range(2, L + 2):
            prefix += d.get(q - 1, 0)
            if prefix:
                next_d[q] = prefix * comb(L - q + n - 1, n - 2)
        d = next_d
        L += n
    return sum(d.values())

def literal_count(lengths):
    # Enumerate legal next symbols; independently track opened/closed prefixes.
    @lru_cache(None)
    def rec(r, opened, closed):
        if closed == len(r):
            return 1
        result = 0
        for i in range(closed, min(opened + 1, len(r))):
            if i < opened and r[i] == 1 and i != closed:
                continue
            rr = list(r)
            rr[i] -= 1
            result += rec(tuple(rr), opened + (i == opened),
                          closed + (rr[i] == 0))
        return result
    return rec(tuple(lengths), 0, 0)

def main():
    checks = 0
    for m in range(1, 5):
        for lengths in itertools.product(range(4, 7), repeat=m):
            assert insertion_count(lengths) == literal_count(lengths), lengths
            checks += 1
    example = insertion_count([123, 123, 6])
    assert str(example) == (
        "10833957994079260705755737601438586150242245131059118829223333146120866657711848624"
    )
    lengths = [123] * 44 + [122] * 3
    assert sum(lengths) == 5778 and len(lengths) == 47
    count = insertion_count(lengths)
    decimal = str(count)
    digest = hashlib.sha256(decimal.encode("ascii")).hexdigest()
    assert len(decimal) == 9478
    assert digest == "c753a38d7b6df8d65d41ef6ba02d8cd61c43d9221903d27c0d742c45dcf81cc2"
    modulus = (1 << 127) - 1
    assert modulus**247 < count <= modulus**248
    # Output full exact oracle as small decimal segments, never via COBOL's
    # 8192-character serialization interface. Consumers can rebuild a handle
    # using successive multiply-by-1e9/add-small operations.
    chunks = []
    x = count
    while x:
        x, rem = divmod(x, 10**9)
        chunks.append(rem)
    print(json.dumps({
        "verdict": "FORWARD_INSERTION_ORACLE_ONLY_NOT_NATIVE",
        "literal_checks": checks, "three_month_count": str(example),
        "lengths": lengths, "digits": len(decimal), "decimal_sha256": digest,
        "wide_digits": 248, "base_1e9_little_endian": chunks,
    }, separators=(",", ":")))

if __name__ == "__main__":
    main()
