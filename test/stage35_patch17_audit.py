#!/usr/bin/env python3
"""Незалежна перевірка груп рівної довжини й остаточного вибору."""
from collections import defaultdict
from itertools import permutations
from pathlib import Path
import sys

M = 2**127 - 1

def require(condition, message):
    if not condition:
        raise SystemExit(message)

def length(row):
    return row[3] - row[2]

def main():
    lines = Path(sys.argv[1]).read_text().splitlines()
    require(lines and lines[-1] == "STAGE_35_PATCH17_GREEN"
            and lines.count(lines[-1]) == 1, "Невірний маркер")
    raw, cases, perm, ordered = [], {}, {}, defaultdict(list)
    anchor = groups = None
    for line in lines[:-1]:
        tag, *fields = line.split("|")
        v = list(map(int, fields))
        if tag == "ANCHOR":
            require(anchor is None and len(v) == 2 and v[0] == 5000, "Рік")
            anchor = v[1]
        elif tag == "RAW":
            require(len(v) == 5 and v[0] == len(raw), "Сирий запис")
            raw.append(tuple(v[1:]))
        elif tag == "CASE":
            require(len(v) == 8 and v[0] not in cases, "Маршрут")
            cases[v[0]] = v[1:]
        elif tag == "ORDER":
            require(len(v) == 6 and v[1] == len(ordered[v[0]]), "Порядок")
            ordered[v[0]].append(tuple(v[2:]))
        elif tag == "PERM":
            require(len(v) == 13 and v[0] == len(perm)+1, "Перестановка")
            key = tuple(v[1:6])
            require(key not in perm, "Повторна перестановка")
            perm[key] = v[6:]
        elif tag == "GROUPS":
            require(groups is None and len(v) == 8, "Групи")
            groups = v
        else:
            raise SystemExit("Невідомий запис")
    require(anchor is not None and len(raw) == 10, "Корпус")
    valid = [r for r in raw if r[2] < anchor <= r[3] and r[1]-r[0] >= 6
             and 252 <= length(r) <= 5778]
    legacy = sorted(valid, key=length)
    norm = sorted(valid, key=lambda r: (length(r), r[2]))
    require(valid == raw[:5] and [r[0] for r in legacy] == [-1,-2,-4,-3,-5]
            and [r[0] for r in norm] == [-1,-4,-3,-2,-5], "Історичний свідок")
    require(set(cases) == set(ordered) == set(range(1,7)), "Маршрути")
    for k, (first, step, rank, *selected) in sorted(cases.items()):
        require(1 <= first <= M and step in (-1,1), "Потік")
        limit = M//len(norm)*len(norm)
        accepted = first if first <= limit else (1 if step == 1 else limit)
        expected_rank = (accepted-1)%len(norm)+1
        require(ordered[k] == norm and rank == expected_rank
                and tuple(selected) == norm[rank-1], "Вибір")
        if k <= 5:
            require(first == rank == k and step == 1, "Спрямований ранг")
    require(set(perm) == set(permutations(range(5))), "Неповні перестановки")
    for key, receipt in perm.items():
        old = sorted([raw[i] for i in key], key=length)
        inversions = sum(length(a) == length(b) and a[2] > b[2]
                         for i,a in enumerate(old) for b in old[i+1:])
        require(receipt == [r[0] for r in norm]+[1,inversions], "Локальний ремонт групи")
    require(groups == [2,3,-4,-7,-1,-8,-10,-9], "Дві групи")
    print("STAGE_35_DIFFERENTIAL=PASS|cases=6|raw=10|ordered=30|permutations=120|permutation_rows=600|groups=2")

if __name__ == "__main__":
    main()
