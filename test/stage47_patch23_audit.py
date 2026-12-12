#!/usr/bin/env python3
"""Побайтна перевірка віртуального списку довжин і широкого вибору."""

from hashlib import sha256
from itertools import pairwise
from math import comb
from pathlib import Path
import sys

from stage46_discovery23_audit import (
    FAMILIES, count, encode, expected as previous, real, row, unrank,
)
from structure_math20 import M, rank

PREVIOUS_SHA256 = "0574225eac0c99d0dfa06e57eda176123ccd299dace3d4868947a44978ff63e1"
LISTS = FAMILIES + ((252, 3), (252, 47), (3000, 47))
MARKER = "STAGE_47_PATCH23_GREEN"


def exact(length, k):
    # Включення-виключення за місяцями, що перевищили допустиму довжину.
    if k == 0:
        return int(length == 0)
    excess = length-4*k
    if not 0 <= excess <= 119*k:
        return 0
    return sum((-1)**j * comb(k, j) * comb(excess-120*j+k-1, k-1)
               for j in range(excess//120+1))


def checked_item(length, k, position):
    parts = unrank(length, k, position)
    if len(parts) != k or sum(parts) != length or not all(4 <= p <= 123 for p in parts):
        raise ValueError("Недопустимий список довжин місяців")
    # Ранг відновлюємо незалежно від таблиці ковзного вікна.
    back = 1
    for j, p in enumerate(parts, 1):
        back += sum(exact(length-x, k-j) for x in range(4, p))
        length -= p
    if back != position:
        raise ValueError("Не відтворено ранг списку довжин")
    return parts


def pick():
    _, length, k, first, step = real()
    size = exact(length, k)
    if not M < size == count(length, k):
        raise ValueError("Не підтверджено широкий вибір")
    position = rank((first, step), size)
    return position, checked_item(length, k, position)


def expected():
    prior = previous()
    if len(prior) != 210 or sha256(encode(prior)).hexdigest() != PREVIOUS_SHA256:
        raise ValueError("Змінився еталон DISCOVERY23")
    rows = prior[:-1]
    if sum(x.startswith("ROW|") for x in rows) != 202:
        raise ValueError("Не відтворено історичні префікси")
    for number, (length, k) in enumerate(LISTS, 1):
        size = count(length, k)
        if not size or size != exact(length, k):
            raise ValueError("Розмір родини не підтверджено незалежним підрахунком")
        rows.append(row("LIST", number, length, k, size))
        positions = (1, min(65, size), (size+1)//2, max(1, size-1), size)
        items = []
        for p in positions:
            parts = checked_item(length, k, p)
            items.append((p, parts))
            rows.append(row("ITEM", number, p, *parts))
        for (a, x), (b, y) in pairwise(sorted(items)):
            if (a == b and x != y) or (a < b and not x < y):
                raise ValueError("Порушено лексикографічну відповідність рангів")
    position, parts = pick()
    return rows + [row("PICK", position, *parts), MARKER]


def audit(data, reference):
    if data != reference:
        raise ValueError("Порушено зміст або порядок даних PATCH23")


def selftest(rows, reference):
    audit(reference, reference)
    bad = [encode(rows[:-1]), reference+b"\n", reference.replace(b"\n", b"\r\n"),
           encode(rows[:210]+rows[211:])]
    # Змінюємо префікс, розмір родини, запитаний ранг, широкий ранг та його результат.
    for i, j in ((2, -1), (209, 4), (-3, 2), (-2, 1), (-2, -1)):
        copy = rows.copy()
        fields = copy[i].split("|")
        fields[j] = str(int(fields[j]) ^ 1)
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
    print("STAGE_47_PATCH23_AUDITOR_SELFTEST=PASS|rejected=9")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Потрібен шлях до журналу або --self-test")
    lines = expected()
    snapshot = encode(lines)
    if sys.argv[1] == "--self-test":
        selftest(lines, snapshot)
    else:
        audit(Path(sys.argv[1]).read_bytes(), snapshot)
        print("STAGE_47_PATCH23_DIFFERENTIAL=PASS|families=9|prefix=202|items=45|wide=1")
