#!/usr/bin/env python3
"""Перевірка обходу генератора повторних назв і всіх малих перестановок."""

from hashlib import sha256
from itertools import permutations
from pathlib import Path
import sys

from stage44_discovery22_audit import encode, expected as previous, names, row, trials

PREVIOUS_SHA256 = "d766e5ccfa4a841e9a7d43bbf8607afc60876a32c1188f9be8a1de2cf455a7f9"
MARKER = "STAGE_45_PATCH22_GREEN"


def small():
    total = equal = weighted = 0
    for n in range(1, 7):
        for k in range(1, n+1):
            family = permutations(range(1, n+1), k)
            for position, indices in enumerate(family, 1):
                old, correct = names(n, k, position)
                # Зворотне перетворення цифр старого генератора на ранг.
                value = 0
                for digit in reversed(old):
                    value = n*value + digit-1
                if correct != indices or value != position-1:
                    raise ValueError("Ранг не узгоджується з повним перебором")
                total += 1
                equal += old == indices
                weighted += position * sum(j*x for j, x in enumerate(indices, 1))
    if (total, equal, weighted) != (2365, 29, 34299622):
        raise ValueError("Порушено контрольні суми малих родин")
    return row("SMALL", total, equal, weighted)


def expected():
    prior = previous()
    if len(prior) != 79 or sha256(encode(prior)).hexdigest() != PREVIOUS_SHA256:
        raise ValueError("Змінився еталон DISCOVERY22")
    rows = []
    bypass = equal = 0
    for i, (header, (old, correct)) in enumerate(trials()):
        triple = prior[3*i:3*i+3]
        if triple != [row(*header), row("OLD", *old), row("REF", *correct)]:
            raise ValueError("Не відтворено попередній випадок")
        # Зіставляємо послідовності повністю, включно з порядком і довжиною.
        use_old = old == correct
        bypass += not use_old
        equal += use_old
        rows.extend(triple)
        rows.append(row("PATCH", int(use_old), *correct))
    if (bypass, equal) != (22, 4):
        raise ValueError("Неправильна кількість обходів або збігів")
    return rows + [small(), MARKER]


def audit(data, reference):
    if data != reference:
        raise ValueError("Порушено точний вміст або порядок даних PATCH22")


def selftest(rows, reference):
    audit(reference, reference)
    bad = [encode(rows[:-1]), reference+b"\n", reference.replace(b"\n", b"\r\n")]
    # Ознака старого результату без повторів у випадку 3, перший збіг,
    # окремий індекс та всі три контрольні числа в малих родинах.
    for i, j in ((19, 1), (75, 1), (7, -1), (-2, 1), (-2, 2), (-2, 3)):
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
    print("STAGE_45_PATCH22_AUDITOR_SELFTEST=PASS|rejected=9")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Потрібен шлях до журналу або --self-test")
    lines = expected()
    snapshot = encode(lines)
    if sys.argv[1] == "--self-test":
        selftest(lines, snapshot)
    else:
        audit(Path(sys.argv[1]).read_bytes(), snapshot)
        print("STAGE_45_PATCH22_DIFFERENTIAL=PASS|natural=18|edge=8|bypass=22|equal=4|small=2365")
