#!/usr/bin/env python3
"""Точний перебір розбиттів року за множинами внутрішніх меж."""

from itertools import combinations, pairwise
from math import comb
from pathlib import Path
import sys

from structure_math20 import FOUNDATION, ask, rank, sauce

DAYS = (-15055671, -15055326, -15056615, -15053677, -15057703,
        -15052605, -15051795, -15055670, -15055672)
MARKER = "STAGE_42_DISCOVERY21_EXPECTED_RED"


def gates():
    days = {0: FOUNDATION}
    for step, limit in ((-1, min(DAYS)-5778), (1, max(DAYS)+5778)):
        i = 0
        while step * (limit-days[i]) > 0:
            i += step
            answer = ask(sauce(FOUNDATION, FOUNDATION+i), 1, 1)
            days[i] = days[i-step] + step * (41 + rank(answer, 922))
    return days


def choose_year(days, c):
    years = sorted((end-start, start, left, right)
                   for left, start in days.items() if start < c
                   for right, end in days.items() if end >= c and right-left >= 6
                   and 252 <= end-start <= 5778)
    pick = rank(ask(sauce(c, c), 1, 10), len(years))
    return years[pick-1][2:]


def families(gaps, k, offset):
    # Упорядковані набори префіксних сум однозначно задають додатні частини.
    # Перша відмінна сума змінює відповідну частину на ту саму величину.
    full, legal = [], []
    for cuts in combinations(range(1, gaps), k-1):
        parts = tuple(b-a for a, b in pairwise((0, *cuts, gaps)))
        if min(parts) < 1 or sum(parts) != gaps or (full and parts <= full[-1]):
            raise ValueError("Некоректне лексикографічне розбиття")
        full.append(parts)
        if offset < 0 or offset in cuts:
            legal.append(parts)
    size = comb(gaps-1, k-1)
    allowed = size if offset < 0 else comb(gaps-2, k-2)
    if len(full) != size or len(legal) != allowed or not allowed:
        raise ValueError("Не збігається кількість розбиттів")
    return full, legal


def scenarios():
    days = gates()
    for number, c in enumerate(DAYS, 1):
        a, b = choose_year(days, c)
        gaps = b-a
        offset = next((j-a for j in range(a+1, b) if days[j] == c), -1)
        state = sauce(c, days[a]+1)
        k = 5 + rank(ask(state, 2, 20), min(gaps, 17)-5)
        stream = ask(state, 2, 21)
        full, legal = families(gaps, k, offset)
        case = (number, c, a, b, days[a], days[b], k, *stream)
        yield case, offset, full, legal


def row(*fields):
    return "|".join(map(str, fields))


def expected():
    rows, wrong, missing, offsets = [], [], [], []
    for case, offset, full, legal in scenarios():
        stream = case[-2:]
        old_rank = rank(stream, len(full))
        old = full[old_rank-1]
        correct = legal[rank(stream, len(legal))-1]
        offsets.append(offset)
        if old != correct:
            wrong.append(case[0])
        if old not in legal:
            missing.append(case[0])
        rows.extend((row("CASE", *case), row("OLD", len(full), old_rank, *old),
                     row("REF", *correct)))
    if (offsets != [4, 6, 7, 2, -1, 1, 4, -1, -1] or
            wrong != [1, 2, 3, 6, 7] or missing != [2, 3, 7]):
        raise ValueError("Не підтверджено очікувані межі та розбіжності")
    return rows + [MARKER]


def encode(rows):
    return ("\n".join(rows)+"\n").encode("ascii")


def audit(data, reference):
    if data != reference:
        raise ValueError("Порушено точний зміст або порядок даних DISCOVERY21")


def selftest(rows, reference):
    audit(reference, reference)
    bad = [encode(rows[:-1]), reference+b"\n", reference.replace(b"\n", b"\r\n")]
    # Перевіряємо індекс воріт, початок і напрямок потоку, розмір, ранг, частину.
    for i, j in ((0, 3), (3, 8), (3, 9), (4, 1), (4, 2), (5, 1)):
        copy = rows.copy()
        fields = copy[i].split("|")
        value = int(fields[j])
        fields[j] = str(-value if j == 9 else value+1)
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
    print("STAGE_42_DISCOVERY21_AUDITOR_SELFTEST=PASS|rejected=9")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Потрібен шлях до журналу або --self-test")
    lines = expected()
    snapshot = encode(lines)
    if sys.argv[1] == "--self-test":
        selftest(lines, snapshot)
    else:
        audit(Path(sys.argv[1]).read_bytes(), snapshot)
        print("STAGE_42_DISCOVERY21_DIFFERENTIAL=PASS|cases=9|wrong=5|missing=3|controls=4")
