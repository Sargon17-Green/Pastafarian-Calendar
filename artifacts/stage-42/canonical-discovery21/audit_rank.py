#!/usr/bin/env python3
"""பிரிப்பான் சேர்க்கைகளிலிருந்து சுயாதீன அகரவரிசைத் தணிக்கை."""
import csv
import json
import sys
from itertools import combinations, accumulate
from math import comb
from collections import Counter

def oracle(g, k):
    family = []
    for cuts in combinations(range(1, g), k-1):
        edges = (0,) + cuts + (g,)
        family.append(tuple(b-a for a, b in zip(edges, edges[1:])))
    return sorted(family)

def expected():
    rows = {}
    for g in range(6, 13):
        for k in range(6, g+1):
            family = oracle(g, k)
            assert len(family) == comb(g-1, k-1)
            for r in (*range(g+1), None):
                for q, parts in enumerate(family, 1):
                    rows[g, k, r, q] = parts
    return rows

def audit(path):
    reference = expected()
    seen = set()
    counts = Counter()
    internal_cases = set()
    control_cases = set()
    families = set()
    with open(path, newline="", encoding="utf-8") as stream:
        reader = csv.DictReader(stream)
        assert reader.fieldnames == ["g", "k", "r", "family_rank", "parts"]
        for row in reader:
            g, k, q = (int(row[x]) for x in ("g", "k", "family_rank"))
            r = None if row["r"] == "" else int(row["r"])
            key = g, k, r, q
            assert key not in seen and key in reference, key
            seen.add(key)
            parts = tuple(map(int, row["parts"].split(":")))
            assert parts == reference[key], (key, parts, reference[key])
            families.add((g, k))
            if r in (None, 0, g):
                counts["control_rows"] += 1
                control_cases.add((g, k, r))
            else:
                internal_cases.add((g, k, r))
                counts["internal_rows"] += 1
                valid = r in tuple(accumulate(parts))[:-1]
                counts["valid_rows" if valid else "invalid_rows"] += 1
                if g == k:
                    assert valid
    assert seen == set(reference), (len(seen), len(reference))
    assert len(families) == 28 and len(internal_cases) == 252
    assert len(control_cases) == 84
    assert counts["internal_rows"] == 26024
    assert counts["valid_rows"] == 15322
    assert counts["invalid_rows"] == 10702
    assert counts["control_rows"] == sum(
        3*comb(g-1,k-1) for g in range(6,13) for k in range(6,g+1))
    print(json.dumps(dict(families=len(families),
                          internal_cases=len(internal_cases),
                          control_cases=len(control_cases), **counts)))
    print("STAGE42_RANK_AUDIT=PASS")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("பயன்பாடு: audit_rank.py <CSV>")
    audit(sys.argv[1])
