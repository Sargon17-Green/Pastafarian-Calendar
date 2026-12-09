#!/usr/bin/env python3
"""Незалежна перевірка сирих кандидатів, стабільного порядку та рангів."""
import sys
from collections import defaultdict
from pathlib import Path

M = 2**127 - 1

def require(condition, message):
    if not condition:
        raise SystemExit(message)

def rank(first, step, count):
    limit = M // count * count
    if first > limit:
        first = 1 if step == 1 else limit
    return (first - 1) % count + 1

def length(row):
    return row[3] - row[2]

def main():
    cases, legacy = {}, {}
    raw, ordered = defaultdict(list), defaultdict(list)
    marker = 0
    for line in Path(sys.argv[1]).read_text().splitlines():
        if line == "STAGE_33_PATCH16_GREEN":
            marker += 1
            continue
        fields = line.split("|")
        tag = fields[0]
        require(tag in ("CASE", "RAW", "ORDER", "LEGACY"), "Невідомий запис")
        values = list(map(int, fields[1:]))
        key = values[0]
        if tag in ("CASE", "LEGACY"):
            target = cases if tag == "CASE" else legacy
            require(key not in target, "Повторний запис")
            target[key] = values[1:]
        else:
            target = raw if tag == "RAW" else ordered
            require(len(values) == 6 and values[1] == len(target[key]), "Порушено індекс запису")
            target[key].append(tuple(values[2:]))
    require(marker == 1 and set(cases) == {1,2,3,4}, "Неповний корпус")
    require(set(raw) == set(ordered) == set(cases), "Неповні записи")
    require(legacy == {1:[48,44,5777],2:[48,48,5781]}, "Історична розбіжність змінилася")
    require(raw[1] == raw[2] and raw[3] == raw[4], "Корпуси відрізняються")
    require(len(raw[1]) == 49 and len(raw[3]) == 9, "Неочікуваний розмір")
    total = 0
    for key, record in sorted(cases.items()):
        first, step, raw_count, count, rejects, actual_rank, opening, closing, actual_length = record
        require(1 <= first <= M and step in (-1,1), "Некоректний потік")
        expected = sorted((r for r in raw[key] if r[1]-r[0] >= 6 and 252 <= length(r) <= 5778), key=length)
        require(raw_count == len(raw[key]) and count == len(expected), "Розмір родини")
        require(rejects == sum(r[1]-r[0] < 6 or length(r) > 5778 for r in raw[key]), "Лічильник відсіву")
        require(ordered[key] == expected, "Стабільний порядок або склад родини")
        expected_rank = rank(first, step, count)
        r = expected[expected_rank-1]
        require((actual_rank,opening,closing,actual_length) == (expected_rank,r[0],r[1],length(r)), "Ранг або кандидат")
        if key in legacy:
            old = sorted((r for r in raw[key] if 252 <= length(r) <= 5781), key=length)
            old_rank = rank(first, step, len(old))
            require(legacy[key] == [len(old),old_rank,length(old[old_rank-1])], "Старий ранг")
        total += len(expected)
    require([r[0] for r in ordered[3]] == [90,200,20], "Не збережено старий порядок рівних довжин")
    require(total == 96, "Неповне покриття")
    print("STAGE_33_DIFFERENTIAL=PASS|cases=4|ordered=96|raw=116|legacy=2")

if __name__ == "__main__":
    main()
