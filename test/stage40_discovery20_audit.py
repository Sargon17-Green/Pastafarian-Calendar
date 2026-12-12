#!/usr/bin/env python3
"""Побайтна перевірка вибору кількості котлет за початковим та першим днем."""

from pathlib import Path
import sys

from structure_math20 import FOUNDATION, ask, rank, sauce

MARKER = "STAGE_40_DISCOVERY20_EXPECTED_RED"


def row(*fields):
    return "|".join(map(str, fields))


def gates():
    # Дні воріт відтворюємо в обох напрямках від початкового дня.
    days = {0: FOUNDATION}
    for direction, length in ((-1, 4), (1, 14)):
        for distance in range(1, length+1):
            key = direction * distance
            stream = ask(sauce(FOUNDATION, FOUNDATION+key), 1, 1)
            days[key] = days[key-direction] + direction * (41 + rank(stream, 922))
    actual = tuple(days[k] for k in (-4, 4, 14))
    if actual != (-15057703, -15053459, -15047892):
        raise ValueError("Не збігаються межі прийнятих років")
    return days


def choice(target, gaps):
    state = sauce(FOUNDATION, target)
    stream = ask(state, 2, 20)
    counts = range(6, min(17, gaps)+1)
    selected = rank(stream, len(counts))
    return (*state[0], *state[1], *stream, selected, counts[selected-1])


def expected():
    days = gates()
    rows = []
    changed, wrong, controls = [], [], []
    number = 0
    for year, left, right in ((5000, -4, 4), (5001, 4, 14)):
        first, end = days[left]+1, days[right]
        correct = choice(first, right-left)
        for target in (first, first+1, (first+end)//2, end-1, end):
            number += 1
            old = choice(target, right-left)
            rows.append(row("YEAR", number, FOUNDATION, target, year, left, right,
                            days[left], days[right], int(target != first)))
            rows.append(row("OLD", target, *old))
            rows.append(row("REF", first, *correct))
            if old[:12] != correct[:12]:
                changed.append(number)
            if old[-1] != correct[-1]:
                wrong.append(number)
            if target == first and old == correct:
                controls.append(number)
    if (changed != [2, 3, 4, 5, 7, 8, 9, 10] or
            wrong != [2, 3, 4, 5, 7, 8, 10] or controls != [1, 6]):
        raise ValueError("Не підтверджено очікувану картину розбіжностей")
    return rows + [MARKER]


def audit(data, reference):
    if data != reference:
        raise ValueError("Журнал не відповідає точному послідовному еталону")


def selftest(rows, reference):
    audit(reference, reference)
    mutations = [reference[:-1], reference + b"\n", reference.replace(b"\n", b"\r\n"),
                 reference.replace((MARKER+"\n").encode(), b""),
                 reference.replace(b"OLD|", b"REF|", 1)]
    # Змінюємо ознаку кешу, чашу, порядок на краплі 46 та кількість котлет.
    for line, column in ((3, -1), (4, 2), (5, 8), (25, -1)):
        damaged = rows.copy()
        fields = damaged[line].split("|")
        fields[column] = str(int(fields[column]) - 1)
        damaged[line] = row(*fields)
        mutations.append(("\n".join(damaged)+"\n").encode())
    if len(set(mutations)) != 9:
        raise ValueError("Пошкодження для самотесту не є різними")
    for data in mutations:
        try:
            audit(data, reference)
        except ValueError:
            continue
        raise ValueError("Аудитор прийняв пошкоджені дані")
    print("STAGE_40_DISCOVERY20_AUDITOR_SELFTEST=PASS|rejected=9")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Потрібен шлях до журналу або --self-test")
    lines = expected()
    reference = ("\n".join(lines)+"\n").encode()
    if sys.argv[1] == "--self-test":
        selftest(lines, reference)
    else:
        audit(Path(sys.argv[1]).read_bytes(), reference)
        print("STAGE_40_DISCOVERY20_DIFFERENTIAL=PASS|cases=10|different=8|wrong=7|controls=2")
