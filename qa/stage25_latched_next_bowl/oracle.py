#!/usr/bin/env python3
"""Stage25 xam matrisinin müstəqil leksikoqrafik yoxlanması."""
from itertools import permutations
from pathlib import Path
import sys

orders = list(permutations(range(1, 7)))
rows = {}
different = 0
for line in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
    parts = line.split()
    if "P25" not in parts:
        continue
    fields = parts[parts.index("P25") + 1:]
    if len(fields) != 5:
        raise ValueError("xam sətir quruluşu yanlışdır")
    rank, queried = map(int, fields[:2])
    order = tuple(map(int, fields[2].split(",")))
    actual, fixed = map(int, fields[3:])
    key = rank, queried
    if key in rows or not 1 <= rank <= 720 or not 1 <= queried <= 6:
        raise ValueError("təkrar və ya sərhəddən kənar sorğu")
    expected_order = orders[rank - 1]
    successor_map = dict(zip(expected_order, expected_order[1:] + expected_order[:1]))
    if order != expected_order or actual != successor_map[queried]:
        raise ValueError(f"latch və ya nəticə uyğun deyil: {key}")
    if fixed != queried % 6 + 1:
        raise ValueError("köhnə xəritə uyğun deyil")
    rows[key] = actual
    different += actual != fixed
if len(rows) != 4320 or different != 3456 or rows[2, 6] != 5:
    raise ValueError("matris və ya şahid natamamdır")
print("PATCH12_ORACLE=PASS ROWS=720 QUERIES=4320 CORRECTED=3456 EQUAL=864")
