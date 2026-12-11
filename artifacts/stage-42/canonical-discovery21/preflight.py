#!/usr/bin/env python3
"""கட்டம்42: தனித்த கணித முன்சோதனை; PostgreSQL இயக்கம் அல்ல."""
from itertools import combinations
from math import comb
import json


def family(g, k):
    # எல்லா நேர்ம முழு எண் பகிர்வுகளும் அகரவரிசையில்.
    def walk(rem, slots, prefix):
        if slots == 1:
            yield prefix + (rem,)
        else:
            for x in range(1, rem - slots + 2):
                yield from walk(rem - x, slots - 1, prefix + (x,))
    return list(walk(g, k, ()))


def main():
    families = offsets = legacy_rows = valid_rows = invalid_rows = controls = 0
    first = None
    for g in range(6, 13):
        for k in range(6, g + 1):
            all_parts = family(g, k)
            assert len(all_parts) == len(set(all_parts)) == comb(g - 1, k - 1)
            assert all_parts == sorted(all_parts)
            assert all(len(p) == k and min(p) > 0 and sum(p) == g for p in all_parts)
            families += 1
            for r in (None, 0, g):
                assert all_parts == family(g, k)
                controls += 1
            for r in range(1, g):
                valid = [p for p in all_parts if r in {sum(p[:j]) for j in range(1, k)}]
                oracle = []
                for cuts in combinations(range(1, g), k - 1):
                    if r in cuts:
                        edges = (0,) + cuts + (g,)
                        oracle.append(tuple(b - a for a, b in zip(edges, edges[1:])))
                assert valid == sorted(oracle)
                assert len(valid) == comb(g - 2, k - 2)
                bad = len(all_parts) - len(valid)
                assert bad == (comb(g - 2, k - 1) if k < g else 0)
                offsets += 1
                legacy_rows += len(all_parts)
                valid_rows += len(valid)
                invalid_rows += bad
                if bad and first is None:
                    q, p = next((q, p) for q, p in enumerate(all_parts, 1) if p not in valid)
                    first = dict(g=g, k=k, r=r, legacy_rank=q, partition=p,
                                 legacy_count=len(all_parts), valid_count=len(valid))
    assert invalid_rows > 0 and first is not None
    print(json.dumps(dict(families=families, internal_offset_cases=offsets,
                          legacy_rows=legacy_rows, valid_rows=valid_rows,
                          invalid_rows=invalid_rows, control_cases=controls,
                          first_invalid=first), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
