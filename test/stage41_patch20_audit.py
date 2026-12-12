#!/usr/bin/env python3
"""Перевірка походження соусу, сліду викликів і вибору для PATCH20."""

import hashlib
from pathlib import Path
import sys

from stage40_discovery20_audit import expected as previous_expected

PREVIOUS_SHA256 = "024d837303b4a3262ea221975eb219dfdcb375565c4c4e25fdeae82193abc34f"
MARKER = "STAGE_41_PATCH20_GREEN"


def encode(rows):
    return ("\n".join(rows) + "\n").encode("ascii")


def expected():
    previous = previous_expected()
    if len(previous) != 31 or hashlib.sha256(encode(previous)).hexdigest() != PREVIOUS_SHA256:
        raise ValueError("Еталон DISCOVERY20 змінився")
    rows = []
    wrong = recomputed = 0
    for i in range(10):
        year, old, ref = previous[3*i:3*i+3]
        x, y = old.split("|"), ref.split("|")
        again = int(x[1] != y[1])
        recomputed += again
        wrong += x[-1] != y[-1]
        # Старий стан ізольований від вибору навіть у випадку однакових днів.
        ghost = "|".join(["GHOST", *x[1:14], "0", "0"])
        patched = "|".join(["PATCH", *y[1:]])
        trace = f"TRACE|{i+1}|{again}|1|0"
        rows.extend((year, old, ref, ghost, patched, trace))
    if (wrong, recomputed) != (7, 8):
        raise ValueError("Не відтворено попередні помилки та умову перерахунку")
    return rows + [MARKER]


def audit(data, reference):
    if data != reference:
        raise ValueError("Неправильний результат, порядок або слід викликів PATCH20")


def selftest(rows, reference):
    audit(reference, reference)
    mutations = [encode(rows[:-1]), reference + b"\n", reference.replace(b"\n", b"\r\n")]
    # Підміна нового результату старим, навіть коли кількість котлет збігається.
    for case in (2, 9):
        altered = rows.copy()
        start = 6*(case-1)
        altered[start+4] = rows[start+1].replace("OLD|", "PATCH|", 1)
        mutations.append(encode(altered))
    # Примарна копія звернулася до вибору, невірний порядок чаш, помилковий
    # повторний виклик для першого дня або пропущений для іншої цілі.
    for line, column in ((3, -1), (9, 8), (5, 2), (11, 2)):
        altered = rows.copy()
        fields = altered[line].split("|")
        fields[column] = str(int(fields[column]) ^ 1)
        altered[line] = "|".join(fields)
        mutations.append(encode(altered))
    if len(set(mutations)) != 9:
        raise ValueError("Варіанти пошкоджень не є різними")
    for data in mutations:
        try:
            audit(data, reference)
        except ValueError:
            continue
        raise ValueError("Аудитор пропустив пошкодження")
    print("STAGE_41_PATCH20_AUDITOR_SELFTEST=PASS|rejected=9")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Потрібен шлях до журналу або --self-test")
    lines = expected()
    snapshot = encode(lines)
    if sys.argv[1] == "--self-test":
        selftest(lines, snapshot)
    else:
        audit(Path(sys.argv[1]).read_bytes(), snapshot)
        print("STAGE_41_PATCH20_DIFFERENTIAL=PASS|cases=10|legacy_wrong=7|recomputed=8|ghost_picks=0|patched_wrong=0")
