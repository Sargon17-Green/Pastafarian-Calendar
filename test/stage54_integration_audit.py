#!/usr/bin/env python3
"""Незалежний еталон п'яти полів календарної дати українською мовою."""

from bisect import bisect_left
from functools import lru_cache
from hashlib import sha256
from itertools import accumulate
import json
from math import comb, perm
from pathlib import Path
import re
import sys

from structure_math20 import FOUNDATION, ask, rank, sauce
from stage42_discovery21_audit import choose_year, row
from stage43_patch21_audit import pascal, unrank as partition
from stage44_discovery22_audit import names
from stage47_patch23_audit import checked_item, exact
from stage49_patch24_audit import real_weaving, wide_pick

CATALOG_SHA256 = "a64b0571788a349bb351ff5132404e0da767784c4a83a80cb95e10057aa418df"
MARKER = "STAGE_54_INTEGRATION_GREEN"
TARGETS = (FOUNDATION, FOUNDATION-1, FOUNDATION+1, -15057702, -15053459, FOUNDATION)


def encode(rows):
    return ("\n".join(rows)+"\n").encode("utf-8")


@lru_cache(maxsize=1)
def catalogs():
    path = Path(__file__).resolve().parents[1] / "src" / "SourceLanguageCatalog.chpl"
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != CATALOG_SHA256:
        raise ValueError("Змінено джерело канонічних назв")
    result = []
    for kind, size in (("CUTLET", 17), ("MONTH", 47)):
        pattern = rf"const {kind}_NAMES_UK: \[{kind}_DOMAIN\] string = (\[.*?\]);"
        matches = re.findall(pattern, raw.decode("utf-8"), re.DOTALL)
        if len(matches) != 1:
            raise ValueError("Немає однозначного каталогу назв")
        values = tuple(json.loads(matches[0]))
        if len(set(values)) != size or len(values) != size or not all(values):
            raise ValueError("Хибна кількість або повторення назв")
        result.append(values)
    return tuple(result)


def cover(gates, center):
    for sign in (-1, 1):
        pos = min(gates) if sign < 0 else max(gates)
        while sign*(gates[pos]-center) < 5778:
            pos += sign
            stream = ask(sauce(FOUNDATION, FOUNDATION+pos), 1, 1)
            gates[pos] = gates[pos-sign] + sign*(41+rank(stream, 922))


@lru_cache(maxsize=8)
def anchor(c):
    gates = {0: FOUNDATION}
    cover(gates, c)
    left, right = choose_year(gates, c)
    return gates, left, right


def find_year(c, t):
    gates, left, right = anchor(c)
    year = 5000
    while not gates[left] < t <= gates[right]:
        direction = 1 if t > gates[right] else -1
        shared = right if direction == 1 else left
        day = gates[shared]
        cover(gates, day)
        options = sorted((i for i in gates if direction*(i-shared) >= 6
                          and 252 <= direction*(gates[i]-day) <= 5778),
                         reverse=direction < 0)
        stream = ask(sauce(c, day), 1, 11 if direction == 1 else 12)
        other = options[rank(stream, len(options))-1]
        left, right = sorted((shared, other))
        year += direction
    return year, left, right, tuple(gates[i] for i in range(left, right+1))


def chosen_names(catalog, k, state, seal):
    n = len(catalog)
    selected = rank(ask(state, 5, seal), perm(n, k))
    _, indices = names(n, k, selected)
    return tuple(catalog[i-1] for i in indices)


@lru_cache(maxsize=8)
def structure(c, year, boundaries):
    cutlets, months = catalogs()
    length = boundaries[-1]-boundaries[0]
    gaps = len(boundaries)-1
    state = sauce(c, boundaries[0]+1)
    k = 5 + rank(ask(state, 2, 20), min(17, gaps)-5)
    offset = boundaries.index(c) if c in boundaries[1:-1] else -1
    fixed = int(offset > 0)
    size = comb(gaps-1-fixed, k-1-fixed)
    parts = partition(pascal(gaps, k), offset, rank(ask(state, 2, 21), size))
    limits = tuple(boundaries[i] for i in accumulate(parts, initial=0))
    cutlet_names = chosen_names(cutlets, k, state, 22)
    lo, hi = (length+122)//123, min(47, length//4)
    m = lo-1 + rank(ask(state, 3, 30), hi-lo+1)
    pos = rank(ask(state, 3, 31), exact(length, m))
    lengths = checked_item(length, m, pos)
    stream = ask(state, 4, 32)
    if (c, year) == (FOUNDATION, 5000):
        frozen, first, step, _, _, word = real_weaving()
        if (lengths, stream) != (frozen, (first, step)):
            raise ValueError("Не підтверджено вхід перевіреного плетіння")
    else:
        _, _, word = wide_pick(lengths, *stream)
    month_names = chosen_names(months, m, state, 33)
    return limits, cutlet_names, month_names, word


def date_fields(c, t):
    year, _, _, boundaries = find_year(c, t)
    limits, cutlets, months, word = structure(c, year, boundaries)
    slot = bisect_left(limits, t)-1
    elapsed = t-boundaries[0]
    month = word[elapsed-1]
    return year, cutlets[slot], t-limits[slot], months[month-1], word[:elapsed].count(month)


def expected():
    rows = []
    for i, t in enumerate(TARGETS, 1):
        fields = date_fields(FOUNDATION, t)
        # Запити 1 та 6 починаються з порожнього кешу.
        rows.append(row("DATE", i, FOUNDATION, t, *fields, int(1 < i < 6)))
    if rows[0].split("|")[2:] != rows[-1].split("|")[2:]:
        raise ValueError("Повторний холодний запит змінив відповідь")
    return rows + [MARKER]


def audit(data, reference):
    if data != reference:
        raise ValueError("Порушено точні поля, назви або порядок дат")


def selftest(rows, reference):
    audit(reference, reference)
    bad = [encode(rows[:-1]), reference+b"\n", reference.replace(b"\n", b"\r\n")]
    for i, j in ((0, 4), (1, 5), (2, 6), (3, 7), (4, 8), (5, 9)):
        copy = rows.copy()
        fields = copy[i].split("|")
        if j in (5, 7):
            fields[j] = fields[j][:-1]
        else:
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
    print("STAGE_54_INTEGRATION_AUDITOR_SELFTEST=PASS|rejected=9")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Потрібен шлях до журналу або --self-test")
    lines = expected()
    snapshot = encode(lines)
    if sys.argv[1] == "--self-test":
        selftest(lines, snapshot)
    else:
        audit(Path(sys.argv[1]).read_bytes(), snapshot)
        print("STAGE_54_INTEGRATION_DIFFERENTIAL=PASS|dates=6|fields=30|cold=2|warm=4")
