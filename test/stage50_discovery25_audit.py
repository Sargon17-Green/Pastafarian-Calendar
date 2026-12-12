#!/usr/bin/env python3
"""День місяця за входженнями його номера в точному плетінні року 5000."""

from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys

from stage49_patch24_audit import encode, expected as previous, real_weaving, row
from stage42_discovery21_audit import choose_year, gates
from structure_math20 import FOUNDATION

PREVIOUS_SHA256 = "d900ed4aa67297f1fa040c9b050d4090cd5ad2712377abc7a8b9c2421f564146"
MARKER = "STAGE_50_DISCOVERY25_EXPECTED_RED"


def days():
    calendar = gates()
    left, right = choose_year(calendar, FOUNDATION)
    first = calendar[left]+1
    lengths, _, _, _, _, word = real_weaving()
    if first != -15057702 or calendar[right]-first+1 != len(word) or len(word) != 4244:
        raise ValueError("Порушено межі року 5000")
    seen = Counter()
    for position, month in enumerate(word, 1):
        target = first+position-1
        # Історична формула §18 бере відкриття року за початок кожного місяця.
        old = target-first+1
        seen[month] += 1
        yield position, target, month, old, seen[month]
    if seen != Counter(dict(enumerate(lengths, 1))):
        raise ValueError("Не збігаються загальні кількості днів у місяцях")


def expected():
    prior = previous()
    if len(prior) != 36 or sha256(encode(prior)).hexdigest() != PREVIOUS_SHA256:
        raise ValueError("Змінено еталон PATCH24")
    rows, controls = [], []
    for position, target, month, old, occurrence in days():
        if old == occurrence:
            controls.append(position)
        rows.append(row("DAY", position, target, month, old, occurrence))
    if len(rows) != 4244 or controls != [1]:
        raise ValueError("Не підтверджено 4243 розбіжності та єдиний контроль")
    return rows + [MARKER]


def audit(data, reference):
    if data != reference:
        raise ValueError("Порушено зміст або порядок даних DISCOVERY25")


def selftest(rows, reference):
    audit(reference, reference)
    bad = [encode(rows[:-1]), reference+b"\n", reference.replace(b"\n", b"\r\n"),
           encode(rows[:1]+rows[2:]), encode([rows[1], rows[0]]+rows[2:])]
    # Перший день, перша розбіжність, розірваний місяць та останнє входження.
    for i, j in ((0, 2), (1, 4), (7, 3), (-2, 5)):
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
    print("STAGE_50_DISCOVERY25_AUDITOR_SELFTEST=PASS|rejected=9")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Потрібен шлях до журналу або --self-test")
    lines = expected()
    snapshot = encode(lines)
    if sys.argv[1] == "--self-test":
        selftest(lines, snapshot)
    else:
        audit(Path(sys.argv[1]).read_bytes(), snapshot)
        print("STAGE_50_DISCOVERY25_DIFFERENTIAL=PASS|days=4244|wrong=4243|controls=1")
