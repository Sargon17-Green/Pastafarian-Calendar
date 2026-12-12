#!/usr/bin/env python3
"""Перевірка належності дня на спільних воротах п’яти суміжних років."""

from bisect import bisect_left
from hashlib import sha256
from itertools import pairwise
from pathlib import Path
import sys

FIXTURE_SHA256 = "6f5475de0ebb0c71d7d75bb11b4bcb10ae041e795364a15dec28906c6d32b261"
MARKER = "STAGE_52_DISCOVERY26_EXPECTED_RED"


def row(*fields):
    return "|".join(map(str, fields))


def encode(rows):
    return ("\n".join(rows)+"\n").encode("ascii")


def years():
    data = (Path(__file__).parent / "fixtures" / "stage36_patch18_years.txt").read_bytes()
    if sha256(data).hexdigest() != FIXTURE_SHA256:
        raise ValueError("Змінено підтверджений знімок років")
    records = [line.split("|") for line in data.decode("ascii").splitlines()]
    spans = sorted(tuple(map(int, r[2:])) for r in records if r[0] == "YEAR")
    if [y[0] for y in spans] != list(range(4998, 5003)):
        raise ValueError("Потрібні п’ять послідовних років")
    for _, a, b, first, last in spans:
        if b-a < 6 or not 252 <= last-first <= 5778:
            raise ValueError("Неприпустимі межі року")
    for earlier, later in pairwise(spans):
        if (earlier[2], earlier[4]) != (later[1], later[3]):
            raise ValueError("Сусідні роки не мають спільних воріт")
    for r in records:
        if r[0] == "BOUNDARY":
            target = int(r[2])
            matches = [y for y in spans if y[3] < target <= y[4]]
            if matches != [tuple(map(int, r[3:]))]:
                raise ValueError("Порушено контроль належності граничного дня")
    return spans


def walks():
    spans = years()
    closes = [y[4] for y in spans]
    number = 0
    for start in range(4999, 5003):
        for boundary in spans[1:]:
            for delta in (-1, 0, 1):
                number += 1
                target = boundary[3]+delta
                # У старій моделі два замкнені інтервали збігаються на воротах.
                # Першим відвідується найближчий до стартового року.
                candidates = [y for y in spans if y[3] <= target <= y[4]]
                old = min(candidates, key=lambda y: abs(y[0]-start))
                # Правильний рік є першим, чиє закриття не передує дню.
                correct = spans[bisect_left(closes, target)]
                if not correct[3] < target <= correct[4]:
                    raise ValueError("Не визначено рік граничного дня")
                if (old != correct) != (delta == 0 and start >= boundary[0]):
                    raise ValueError("Старий обхід не відповідає умові суворої нерівності")
                yield number, start, target, old, correct


def expected():
    rows = []
    wrong = []
    for number, start, target, old, correct in walks():
        if old != correct:
            wrong.append(number)
        forward = max(0, old[0]-start)
        backward = max(0, start-old[0])
        rows.append(row("WALK", number, start, target, *old, forward, backward, correct[0]))
    if len(rows) != 48 or wrong != [2, 14, 17, 26, 29, 32, 38, 41, 44, 47]:
        raise ValueError("Не відтворено очікувані помилки на воротах")
    return rows + [MARKER]


def audit(data, reference):
    if data != reference:
        raise ValueError("Порушено зміст або порядок даних DISCOVERY26")


def selftest(rows, reference):
    audit(reference, reference)
    bad = [encode(rows[:-1]), reference+b"\n", reference.replace(b"\n", b"\r\n")]
    # Ціль, обраний рік, ворота, обидва лічильники та правильна відповідь.
    for i, j in ((1, 3), (13, 4), (28, 7), (11, 9), (36, 10), (46, 11)):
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
    print("STAGE_52_DISCOVERY26_AUDITOR_SELFTEST=PASS|rejected=9")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Потрібен шлях до журналу або --self-test")
    lines = expected()
    snapshot = encode(lines)
    if sys.argv[1] == "--self-test":
        selftest(lines, snapshot)
    else:
        audit(Path(sys.argv[1]).read_bytes(), snapshot)
        print("STAGE_52_DISCOVERY26_DIFFERENTIAL=PASS|walks=48|wrong=10|controls=38")
