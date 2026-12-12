#!/usr/bin/env python3
"""Незалежний обхід від року 5000 і перевірка закриттів років 1, 0 та −1."""

from bisect import bisect_right
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from itertools import accumulate, pairwise
from multiprocessing import get_context
import sys

from structure_math20 import FOUNDATION, ask, rank, sauce
from stage54_integration_audit import anchor, catalogs, encode, row, structure

# Закріплено за попереднім арифметичним обходом тієї самої гілки.
YEAR_SHA256 = "2cbf0f58233e082973cd503b7cfd526e7d8b2a121ae4821de92f3f7846503496"
CLOSINGS = (
    (1, -42477, -42467, -36378305, -36373688),
    (0, -42487, -42477, -36383648, -36378305),
    (-1, -42495, -42487, -36387501, -36383648),
)


def gaps(start, stop):
    """Проміжок з номером i веде від воріт −i+1 до воріт −i."""
    return [41 + rank(ask(sauce(FOUNDATION, FOUNDATION-i), 1, 1), 922)
            for i in range(start, stop)]


def generate():
    # Два процеси загалом. Незалежні лише проміжки, самі роки обходимо послідовно.
    with ProcessPoolExecutor(max_workers=1, mp_context=get_context("fork")) as worker:
        later = worker.submit(gaps, 21251, 42501)
        spans = gaps(1, 21251) + later.result()
    if len(spans) != 42500 or not all(42 <= gap <= 963 for gap in spans):
        raise ValueError("Неправильна кількість або довжина проміжків воріт")
    distance = tuple(accumulate(spans, initial=0))
    gates, left, right = anchor(FOUNDATION)
    if (left, right, gates[left], gates[right]) != (-4, 4, -15057703, -15053459):
        raise ValueError("Не відтворено якір року 5000")
    if any(gates[i] != FOUNDATION-distance[-i] for i in gates if i <= 0):
        raise ValueError("Розбіжність початкових воріт")
    closed = -left
    rows = []
    for year in range(4999, -2, -1):
        # Після шести проміжків довжина вже не менша за 252 дні.
        # Перше перевищення 5778 мусить бути присутнім у таблиці.
        first = closed + 6
        stop = bisect_right(distance, distance[closed]+5778, lo=first)
        if not first < stop < len(distance):
            raise ValueError("Не знайдено повну родину попереднього року")
        last_day = FOUNDATION-distance[closed]
        stream = ask(sauce(FOUNDATION, last_day), 1, 12)
        opened = first + rank(stream, stop-first) - 1
        opening_day = FOUNDATION-distance[opened]
        if not 252 <= last_day-opening_day <= 5778:
            raise ValueError("Недопустима тривалість року")
        values = (year, -opened, -closed, opening_day, last_day)
        if year <= 1 and values != CLOSINGS[1-year]:
            raise ValueError("Не збігаються контрольні межі далекого року")
        rows.append(row("YEAR", *values))
        closed = opened
    data = encode(rows)
    if len(rows) != 5001 or sha256(data).hexdigest() != YEAR_SHA256:
        raise ValueError("Не збігається точний журнал переходів від року 5000")
    return data


def dates():
    # Перевірка вмісту трьох років відокремлена від повного визначення меж.
    # Відновлюємо кожні внутрішні ворота за абсолютним номером проміжку.
    cutlet_catalog, month_catalog = catalogs()
    rows = []
    for i, (year, left, right, opening_day, last_day) in enumerate(CLOSINGS, 101):
        boundaries = tuple(accumulate(gaps(1-right, 1-left)[::-1], initial=opening_day))
        if len(boundaries) != right-left+1 or boundaries[-1] != last_day or not all(
                42 <= b-a <= 963 for a, b in pairwise(boundaries)):
            raise ValueError("Не збігаються внутрішні ворота далекого року")
        limits, cutlets, months, word = structure(FOUNDATION, year, boundaries)
        if (limits[0] != opening_day or limits[-1] != last_day or
                len(limits) != len(cutlets)+1 or len(word) != last_day-opening_day or
                word[-1] != len(months) or cutlets[-1] not in cutlet_catalog or
                months[-1] not in month_catalog):
            raise ValueError("Недопустима структура дня закриття")
        day = word.count(word[-1])
        if not 4 <= day <= 123:
            raise ValueError("Неприпустима кількість появ останнього місяця")
        rows.append(row("DATE", i, FOUNDATION, last_day, year,
                        cutlets[-1], last_day-limits[-2], months[-1], day))
    return encode(rows)


if __name__ == "__main__":
    if sys.argv[1:] == ["--generate"]:
        answer = generate()
    elif sys.argv[1:] == ["--dates"]:
        answer = dates()
    else:
        raise SystemExit("Вкажіть --generate або --dates")
    sys.stdout.buffer.write(answer)
