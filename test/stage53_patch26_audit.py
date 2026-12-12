#!/usr/bin/env python3
"""Перевірка точного обходу суміжних років для напіввідкритих інтервалів."""

from hashlib import sha256
from pathlib import Path
import sys

from stage52_discovery26_audit import encode, expected as previous, row, walks, years

PREVIOUS_SHA256 = "15b250f250aca321fdcfa29027e16c2d9878b57c0181639a2edfb84da14484c7"
MARKER = "STAGE_53_PATCH26_GREEN"


def expected():
    prior = previous()
    if len(prior) != 49 or sha256(encode(prior)).hexdigest() != PREVIOUS_SHA256:
        raise ValueError("Змінено еталон DISCOVERY26")
    spans = years()
    rows = []
    wrong = 0
    observed = {}
    for number, start, target, old, correct in walks():
        # Рахуємо перетнуті ворота без симуляції покрокових переходів.
        forward = sum(y[0] >= start and y[4] < target for y in spans)
        backward = sum(y[0] <= start and target <= y[3] for y in spans)
        if forward * backward or start + forward - backward != correct[0]:
            raise ValueError("Хибне число переходів через ворота")
        if observed.setdefault(target, correct) != correct:
            raise ValueError("Результат залежить від початкового року")
        if not correct[3] < target <= correct[4]:
            raise ValueError("День поза належним роком")
        wrong += old != correct
        rows.append(row("PATCH", number, start, target, *correct, forward, backward, old[0]))
    if (len(rows), len(observed), wrong) != (48, 12, 10):
        raise ValueError("Не відтворено попередню регресію та всі контрольні дні")
    return rows + [MARKER]


def audit(data, reference):
    if data != reference:
        raise ValueError("Порушено зміст або порядок даних PATCH26")


def selftest(rows, reference):
    audit(reference, reference)
    bad = [encode(rows[:-1]), reference+b"\n", reference.replace(b"\n", b"\r\n")]
    # Підміна правильного року старим, обох меж, лічильників і старого номера.
    for i, j in ((1, 4), (13, 7), (28, 8), (11, 9), (36, 10), (46, 11)):
        altered = rows.copy()
        fields = altered[i].split("|")
        fields[j] = str(int(fields[j])+1)
        altered[i] = row(*fields)
        bad.append(encode(altered))
    if len(set(bad)) != 9:
        raise ValueError("Пошкодження не є різними")
    for data in bad:
        try:
            audit(data, reference)
        except ValueError:
            continue
        raise ValueError("Пропущено пошкодження даних")
    print("STAGE_53_PATCH26_AUDITOR_SELFTEST=PASS|rejected=9")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Потрібен шлях до журналу або --self-test")
    lines = expected()
    snapshot = encode(lines)
    if sys.argv[1] == "--self-test":
        selftest(lines, snapshot)
    else:
        audit(Path(sys.argv[1]).read_bytes(), snapshot)
        print("STAGE_53_PATCH26_DIFFERENTIAL=PASS|walks=48|legacy_wrong=10|patched_wrong=0")
