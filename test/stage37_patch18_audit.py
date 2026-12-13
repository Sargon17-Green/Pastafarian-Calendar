#!/usr/bin/env python3
"""Незалежний аудит PATCH18: еталон з перевіреного архіву Stage36."""
import hashlib
import sys
from pathlib import Path

SNAPSHOT_SHA = "6f5475de0ebb0c71d7d75bb11b4bcb10ae041e795364a15dec28906c6d32b261"
MARKER = "STAGE_37_PATCH18_GREEN"
SUMMARY = "STAGE_37_PATCH18_DIFFERENTIAL=PASS|boundaries=9|mismatches=6|controls=3|next=4|previous=4|estimates=8"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def oracle(path):
    data = path.read_bytes()
    require(hashlib.sha256(data).hexdigest() == SNAPSHOT_SHA, "Знімок не збігається")
    lines = [line.split("|") for line in data.decode("ascii").splitlines()]
    require(len(lines) == 15, "Неповний знімок")
    years = {}
    for line in lines[:5]:
        require(len(line) == 7 and line[0] == "YEAR", "Неправильний запис року")
        y = tuple(map(int, line[2:]))
        require(y[0] not in years, "Повтор року")
        require(y[2] - y[1] >= 6 and 252 <= y[4] - y[3] <= 5778, "Межі року")
        years[y[0]] = y
    require(set(years) == set(range(4998, 5003)), "Набір років")
    for number in range(4998, 5002):
        left, right = years[number], years[number + 1]
        require((left[2], left[4]) == (right[1], right[3]), "Несуміжні роки")
    a, prev, nxt = years[5000], years[4999], years[5001]
    first = a[3] + 1
    targets = [a[3] - 1, a[3], first, a[4] - 1, a[4], a[4] + 1,
               nxt[4], nxt[4] + 1, prev[3]]
    require(lines[-1] == ["META", "FOUNDATION_DAY", "-15055671", "M", str((1 << 127)-1)],
            "Метадані знімка")
    expected = []
    disagreements = forward = backward = 0
    for i, target in enumerate(targets, 1):
        containing = [y for y in years.values() if y[3] < target <= y[4]]
        require(len(containing) == 1, "Неоднозначне покриття")
        y = containing[0]
        require(lines[i + 4] == ["BOUNDARY", str(i), str(target), *map(str, y)],
                "Границя знімка не відповідає незалежному покриттю")
        guess = 5000 + (target - first) // 365
        f, b = max(0, y[0]-5000), max(0, 5000-y[0])
        disagreements += guess != y[0]
        forward += f
        backward += b
        expected.append("|".join(map(str, ("WALK", i, target, *y, guess, f, b))))
    require((disagreements, forward, backward) == (6, 4, 4), "Лічильники контрольного корпусу")
    for i, offset in enumerate([-366, -365, -1, 0, 364, 365, -(1 << 200), 1 << 200], 1):
        expected.append(f"ESTIMATE|{i}|{first + offset}|{5000 + offset // 365}")
    return expected + [MARKER]


def validate(actual, expected):
    require(actual == expected, "Розбіжність точних записів, порядку або лічильників нативної перевірки")


def self_test(expected):
    validate(expected.copy(), expected)
    changes = []
    # Пошкодження результату, межі, телеметрії, кроку, порядку та маркера.
    for col in (3, 6, 8, 9, 10):
        bad = expected.copy()
        fields = bad[5].split("|")
        fields[col] = str(int(fields[col]) + 1)
        bad[5] = "|".join(fields)
        changes.append(bad)
    bad = expected.copy()
    bad[0], bad[1] = bad[1], bad[0]
    changes.append(bad)
    changes += [expected[:-1], expected + [MARKER], expected[:10] + expected[11:]]
    for bad in changes:
        try:
            validate(bad, expected)
        except ValueError:
            continue
        raise ValueError("Пошкоджений контроль помилково прийнято")
    print(f"STAGE_37_PATCH18_AUDITOR_SELFTEST=PASS|rejected={len(changes)}")


def main():
    require(len(sys.argv) == 3, "Використання: audit.py ЗНІМОК ЖУРНАЛ/--self-test")
    expected = oracle(Path(sys.argv[1]))
    if sys.argv[2] == "--self-test":
        self_test(expected)
    else:
        validate(Path(sys.argv[2]).read_text(encoding="utf-8").splitlines(), expected)
        print(SUMMARY)


if __name__ == "__main__":
    main()
