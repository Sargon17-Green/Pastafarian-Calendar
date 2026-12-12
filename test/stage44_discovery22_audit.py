#!/usr/bin/env python3
"""Еталон індексів назв котлет і місяців у двох системах числення."""

from math import perm
from pathlib import Path
import sys

from stage42_discovery21_audit import encode, row, scenarios
from structure_math20 import ask, rank, sauce

MARKER = "STAGE_44_DISCOVERY22_EXPECTED_RED"


def names(n, k, position):
    if not 1 <= k <= n or not 1 <= position <= perm(n, k):
        raise ValueError("Недопустимий ранг або розмір родини назв")
    # Стара система має сталу основу й видає молодшу цифру першою.
    old = tuple(1 + (position-1)//(n**j) % n for j in range(k))
    # Розкладаємо ранг у змішаній системі від молодшого розряду.
    value = position-1
    digits = []
    for base in range(n-k+1, n+1):
        value, digit = divmod(value, base)
        digits.append(digit)
    remaining = list(range(1, n+1))
    correct = tuple(remaining.pop(d) for d in reversed(digits))
    # Зворотне ранжування за кількістю менших невикористаних індексів.
    restored = 0
    for j, item in enumerate(correct):
        smaller = item-1-sum(x < item for x in correct[:j])
        restored += smaller * perm(n-j-1, k-j-1)
    if value or len(set(correct)) != k or restored+1 != position:
        raise ValueError("Часткова перестановка не відтворює ранг")
    return old, correct


def trials():
    for case, _, _, _ in scenarios():
        number, c, _, _, start, end, cutlets, _, _ = case
        state = sauce(c, start+1)
        length = end-start
        lo, hi = (length+122)//123, min(47, length//4)
        if not 3 <= lo <= hi <= 47:
            raise ValueError("Некоректний діапазон кількості місяців")
        months = lo + rank(ask(state, 3, 30), hi-lo+1) - 1
        for n, k, seal in ((17, cutlets, 22), (47, months, 33)):
            stream = ask(state, 5, seal)
            size = perm(n, k)
            selected = rank(stream, size)
            yield ("NAME", number, n, k, *stream, size, selected), names(n, k, selected)
    for n in (17, 47):
        for k in (1, n):
            for selected in (1, perm(n, k)):
                yield ("EDGE", n, k, selected), names(n, k, selected)


def expected():
    rows = []
    natural = wrong = repeats = edge = 0
    for header, (old, correct) in trials():
        if header[0] == "NAME":
            natural += 1
            wrong += old != correct
            repeats += len(set(old)) < len(old)
        else:
            edge += 1
            if (len(old) == 1) != (old == correct):
                raise ValueError("Хибний контроль граничного рангу")
        rows.extend((row(*header), row("OLD", *old), row("REF", *correct)))
    if (natural, wrong, repeats, edge) != (18, 18, 17, 8):
        raise ValueError("Не відтворено очікувані помилки вибору назв")
    return rows + [MARKER]


def audit(data, reference):
    if data != reference:
        raise ValueError("Порушено зміст або порядок даних DISCOVERY22")


def selftest(rows, reference):
    audit(reference, reference)
    bad = [encode(rows[:-1]), reference+b"\n", reference.replace(b"\n", b"\r\n")]
    # Напрямок, розмір, ранг, стара назва, правильна назва, крайній ранг.
    for i, j in ((0, 5), (3, 6), (3, 7), (1, 1), (5, -1), (-4, 3)):
        copy = rows.copy()
        fields = copy[i].split("|")
        value = int(fields[j])
        fields[j] = str(-value if j == 5 else value+1)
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
    print("STAGE_44_DISCOVERY22_AUDITOR_SELFTEST=PASS|rejected=9")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Потрібен шлях до журналу або --self-test")
    lines = expected()
    snapshot = encode(lines)
    if sys.argv[1] == "--self-test":
        selftest(lines, snapshot)
    else:
        audit(Path(sys.argv[1]).read_bytes(), snapshot)
        print("STAGE_44_DISCOVERY22_DIFFERENTIAL=PASS|natural=18|wrong=18|repeats=17|edge=8")
