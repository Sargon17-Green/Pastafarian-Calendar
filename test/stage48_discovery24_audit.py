#!/usr/bin/env python3
"""Порядок перших і останніх появ місяців у щоденному та точному виборах."""

from functools import lru_cache
from pathlib import Path
import sys

from stage47_patch23_audit import encode, pick, row
from stage42_discovery21_audit import choose_year, gates
from structure_math20 import FOUNDATION, M, ask, rank, sauce

MARKER = "STAGE_48_DISCOVERY24_EXPECTED_RED"
SMALL = (
    ((4, 4, 4), 1, 1), ((4, 4, 4), 1, -1), ((4, 5, 6), M, 1),
    ((6, 4, 5), M-1, -1), ((4, 4, 4, 4), 7, 1), ((4, 5, 4), 3, -1),
)


def scenarios():
    yield from SMALL
    days = gates()
    left, _ = choose_year(days, FOUNDATION)
    state = sauce(FOUNDATION, days[left]+1)
    _, lengths = pick()
    yield lengths, *ask(state, 4, 32)


def old_word(lengths, first, step):
    left = list(lengths)
    size = len(left)
    word = []
    for t in range(sum(left)):
        start = ((first-1 + step*t) % M) % size
        month = next((start+j) % size for j in range(size) if left[(start+j) % size])
        left[month] -= 1
        word.append(month+1)
    return tuple(word)


def order(lengths, word):
    ids = tuple(range(1, len(lengths)+1))
    if len(word) != sum(lengths) or tuple(word.count(i) for i in ids) != lengths:
        raise ValueError("Не відтворено всі довжини місяців")
    first = tuple(dict.fromkeys(word))
    last = tuple(reversed(dict.fromkeys(reversed(word))))
    return int(first == ids), int(last == ids)


def small_pick(lengths, first, step):
    # Лише малі входи. Умова відкриття та закриття читається з префікса.
    if sum(lengths) > 16:
        raise ValueError("Повний перебір станів дозволено лише для малих входів")

    def choices(used):
        for i, maximum in enumerate(lengths):
            if used[i] == maximum:
                continue
            if used[i] == 0 and 0 in used[:i]:
                continue
            if used[i]+1 == maximum and used[:i] != lengths[:i]:
                continue
            yield i+1, used[:i] + (used[i]+1,) + used[i+1:]

    @lru_cache(maxsize=None)
    def size(used):
        if used == lengths:
            return 1
        return sum(size(new) for _, new in choices(used))

    prefix = (0,) * len(lengths)
    total = size(prefix)
    position = rank((first, step), total)
    remaining = position
    selected = []
    while prefix != lengths:
        for month, new in choices(prefix):
            block = size(new)
            if remaining <= block:
                selected.append(month)
                prefix = new
                break
            remaining -= block
        else:
            raise ValueError("Ранг поза родиною плетінь")
    size.cache_clear()
    if remaining != 1 or order(lengths, selected) != (1, 1):
        raise ValueError("Помилка розкриття рангу")
    return total, position, tuple(selected)


def expected():
    rows, orders, wrong = [], [], []
    for number, (lengths, first, step) in enumerate(scenarios(), 1):
        old = old_word(lengths, first, step)
        orders.append(order(lengths, old))
        rows.extend((row("INPUT", number, first, step, *lengths),
                     row("OLD", *old), row("ORDER", *orders[-1])))
        if number <= len(SMALL):
            total, position, word = small_pick(lengths, first, step)
            if old != word:
                wrong.append(number)
            rows.append(row("REF", total, position, *word))
        elif len(old) != 4244 or old[0] != 18:
            raise ValueError("Не відтворено дефект реального року")
    if (orders != [(1, 1), (0, 1), (1, 1), (0, 0), (0, 0), (0, 0), (0, 0)] or
            wrong != [1, 2, 3, 4, 5, 6]):
        raise ValueError("Не відтворено очікувану картину розбіжностей")
    return rows + [MARKER]


def audit(data, reference):
    if data != reference:
        raise ValueError("Порушено точний зміст або порядок даних DISCOVERY24")


def selftest(rows, reference):
    audit(reference, reference)
    bad = [encode(rows[:-1]), reference+b"\n", reference.replace(b"\n", b"\r\n")]
    for i, j in ((0, 3), (1, 1), (2, 2), (3, 1), (3, 2), (-3, -1)):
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
    print("STAGE_48_DISCOVERY24_AUDITOR_SELFTEST=PASS|rejected=9")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Потрібен шлях до журналу або --self-test")
    lines = expected()
    snapshot = encode(lines)
    if sys.argv[1] == "--self-test":
        selftest(lines, snapshot)
    else:
        audit(Path(sys.argv[1]).read_bytes(), snapshot)
        print("STAGE_48_DISCOVERY24_DIFFERENTIAL=PASS|small=6|days=4244|first=18")
