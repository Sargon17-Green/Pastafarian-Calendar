#!/usr/bin/env python3
"""Перевірка точного розміру родини місяців та обмеженого префікса списку."""

from pathlib import Path
import sys

from stage42_discovery21_audit import choose_year, encode, gates, row
from structure_math20 import FOUNDATION, ask, rank, sauce

FAMILIES = ((369, 3), (368, 3), (367, 3), (359, 3), (5778, 47), (4244, 45))
MARKER = "STAGE_46_DISCOVERY23_EXPECTED_RED"
MIN_DAYS = 4
MAX_DAYS = 123
WIDTH = MAX_DAYS - MIN_DAYS


def table(k):
    # Віднімаємо від кожної довжини обов'язкові чотири дні.
    # Для суми надлишків s вікно охоплює індекси від s-119 до s.
    layers = [[1]]
    for slots in range(1, k+1):
        prev = layers[-1]
        current = []
        window = 0
        for s in range(slots*WIDTH+1):
            if s < len(prev):
                window += prev[s]
            if s > WIDTH:
                window -= prev[s-WIDTH-1]
            current.append(window)
        if current != current[::-1] or sum(current) != (WIDTH+1)**slots:
            raise ValueError("Порушено симетрію або суму коефіцієнтів")
        layers.append(current)
    return layers


WAYS = table(47)


def count(length, k):
    if not 0 <= k <= 47:
        raise ValueError("Кількість місяців поза межами таблиці")
    extra = length-k*MIN_DAYS
    return WAYS[k][extra] if 0 <= extra <= k*WIDTH else 0


def unrank(length, k, position):
    if not 1 <= position <= count(length, k):
        raise ValueError("Ранг виходить за межі родини")
    answer = []
    for remaining in reversed(range(k)):
        for x in range(MIN_DAYS, MAX_DAYS+1):
            size = count(length-x, remaining)
            if position <= size:
                answer.append(x)
                length -= x
                break
            position -= size
    if length or position != 1 or len(answer) != k:
        raise ValueError("Не завершено розкриття рангу")
    return tuple(answer)


def real():
    days = gates()
    c = FOUNDATION
    left, right = choose_year(days, c)
    length = days[right]-days[left]
    state = sauce(c, days[left]+1)
    lo, hi = (length+122)//123, min(47, length//4)
    k = lo + rank(ask(state, 3, 30), hi-lo+1) - 1
    if (length, k) != FAMILIES[-1]:
        raise ValueError("Рік 5000 не збігається з контрольною парою")
    return c, length, k, *ask(state, 3, 31)


def expected():
    rows = [row("REAL", *real())]
    total = truncated = 0
    for number, (length, k) in enumerate(FAMILIES, 1):
        size = count(length, k)
        limit = min(64, size)
        truncated += size > limit
        total += limit
        rows.append(row("FAMILY", number, length, k, size, limit, int(size > limit)))
        last = ()
        for pos in range(1, limit+1):
            item = unrank(length, k, pos)
            if item <= last or sum(item) != length:
                raise ValueError("Не збігається порядок або довжина року")
            rows.append(row("ROW", number, pos, *item))
            last = item
    if total != 202 or truncated != 3 or count(4244, 45) <= 2**127-1:
        raise ValueError("Не підтверджено розмір родин або обсяг префіксів")
    return rows + [MARKER]


def audit(data, reference):
    if data != reference:
        raise ValueError("Порушено зміст або порядок даних DISCOVERY23")


def selftest(rows, reference):
    audit(reference, reference)
    bad = [encode(rows[:-1]), reference+b"\n", reference.replace(b"\n", b"\r\n"),
           encode(rows[:-2]+rows[-1:])]
    # Перевіряємо потік, точний розмір, ознаку зрізу, ранг і довжину місяця.
    for i, j in ((0, 4), (-66, 4), (-66, 6), (-2, 2), (-2, -1)):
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
    print("STAGE_46_DISCOVERY23_AUDITOR_SELFTEST=PASS|rejected=9")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Потрібен шлях до журналу або --self-test")
    lines = expected()
    snapshot = encode(lines)
    if sys.argv[1] == "--self-test":
        selftest(lines, snapshot)
    else:
        audit(Path(sys.argv[1]).read_bytes(), snapshot)
        print("STAGE_46_DISCOVERY23_DIFFERENTIAL=PASS|families=6|truncated=3|rows=202")
