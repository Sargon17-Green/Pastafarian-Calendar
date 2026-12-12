#!/usr/bin/env python3
"""Зіставлення PATCH21 з повним малим перебором і таблицею Паскаля."""

from hashlib import sha256
from itertools import accumulate, pairwise
from math import comb
from pathlib import Path
import sys

from stage42_discovery21_audit import encode, expected as previous, row, scenarios
from structure_math20 import rank

PREVIOUS_SHA256 = "003a6a17a2a7b0ecaf2fce9be87b39b3de913cdac9da93a5393d44822eda2c04"
MARKER = "STAGE_43_PATCH21_GREEN"


def pascal(n, k):
    # ways[m][r] рахує вибір r різних меж серед m доступних.
    ways = [[1] + [0]*(k-1)]
    for _ in range(n-1):
        last = ways[-1]
        ways.append([1] + [last[j-1]+last[j] for j in range(1, k)])
    return ways


def unrank(ways, offset, position):
    n, k = len(ways), len(ways[0])
    required = offset
    cuts = [0]
    for remaining in range(k-2, -1, -1):
        for candidate in range(cuts[-1]+1, n-remaining):
            if 0 < required < candidate:
                break
            # Якщо обов’язкову межу ще не взято, резервуємо її серед решти.
            reserved = int(required > candidate)
            block = (ways[n-1-candidate-reserved][remaining-reserved]
                     if remaining >= reserved else 0)
            if position > block:
                position -= block
                continue
            cuts.append(candidate)
            if required == candidate:
                required = -1
            break
        if len(cuts) != k-remaining:
            raise ValueError("Ранг поза родиною")
    if position != 1 or required != -1:
        raise ValueError("Незавершений вибір меж")
    parts = tuple(b-a for a, b in pairwise(cuts + [n]))
    if len(parts) != k or sum(parts) != n or min(parts) < 1:
        raise ValueError("Некоректні частини розбиття")
    if offset > 0 and offset not in tuple(accumulate(parts))[:-1]:
        raise ValueError("Пропущено внутрішню межу")
    return parts


def expected():
    prior = previous()
    if len(prior) != 28 or sha256(encode(prior)).hexdigest() != PREVIOUS_SHA256:
        raise ValueError("Порушено цілісність еталона DISCOVERY21")
    rows = []
    items = wrong = 0
    for case, offset, full, legal in scenarios():
        number, _, left, right, _, _, k, *stream = case
        start = 3*(number-1)
        rows.extend(prior[start:start+3])
        chosen = rank(stream, len(legal))
        parts = legal[chosen-1]
        if row("REF", *parts) != prior[start+2]:
            raise ValueError("Не збігається попередній еталон")
        wrong += full[rank(stream, len(full))-1] != parts
        rows.append(row("PATCH", offset, len(legal), chosen, *parts))
        ways = pascal(right-left, k)
        for pos, item in enumerate(legal, 1):
            if unrank(ways, offset, pos) != item:
                raise ValueError("Динамічний підрахунок суперечить повному перебору")
            rows.append(row("ITEM", number, pos, *item))
            items += 1
    if (items, wrong) != (255, 5):
        raise ValueError("Змінено обсяг перевірки")
    ways = pascal(137, 17)
    for offset in (-1, 1, 68, 136):
        reserved = int(offset > 0)
        size = ways[136-reserved][16-reserved]
        if size != comb(136-reserved, 16-reserved):
            raise ValueError("Хибний розмір великої родини")
        for pos in (1, (size+1)//2, size):
            rows.append(row("LARGE", offset, size, pos, *unrank(ways, offset, pos)))
    return rows + [MARKER]


def audit(data, reference):
    if data != reference:
        raise ValueError("Зміст або порядок журналу PATCH21 порушено")


def selftest(rows, reference):
    audit(reference, reference)
    bad = [encode(rows[:-1]), reference+b"\n", reference.replace(b"\n", b"\r\n"),
           encode(rows[:4]+rows[5:]), encode(rows[:4]+[rows[5], rows[4]]+rows[6:])]
    for i, j in ((3, 1), (3, 3), (-12, 2), (-3, -1)):
        copy = rows.copy()
        fields = copy[i].split("|")
        fields[j] = str(int(fields[j])+1)
        copy[i] = row(*fields)
        bad.append(encode(copy))
    if len(set(bad)) != 9:
        raise ValueError("Пошкодження не є різними")
    for data in bad:
        try:
            audit(data, reference)
        except ValueError:
            continue
        raise ValueError("Пропущено пошкодження даних")
    print("STAGE_43_PATCH21_AUDITOR_SELFTEST=PASS|rejected=9")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Потрібен шлях до журналу або --self-test")
    lines = expected()
    snapshot = encode(lines)
    if sys.argv[1] == "--self-test":
        selftest(lines, snapshot)
    else:
        audit(Path(sys.argv[1]).read_bytes(), snapshot)
        print("STAGE_43_PATCH21_DIFFERENTIAL=PASS|cases=9|legacy_wrong=5|patched_wrong=0|items=255|large=12")
