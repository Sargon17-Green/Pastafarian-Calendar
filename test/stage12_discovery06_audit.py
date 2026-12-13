#!/usr/bin/env python3
"""Незалежна перевірка Discovery06 для prior лише з видимими краплями й трьох позицій без історії."""

from __future__ import annotations

import sys
from pathlib import Path

MODULUS = 2**127 - 1
FOUNDATION_DAY = -15055671
COEFFICIENTS = (
    (3, 4, 6, 8),
    (5, 7, 10, 12),
    (7, 10, 14, 16),
    (9, 13, 18, 20),
    (11, 16, 22, 24),
    (13, 19, 26, 28),
    (15, 22, 30, 32),
)
GRIND_STONES = (0, 1, 2, 3, 4, 0, 1)


def save(value: int) -> int:
    return 1 + ((value - 1) % MODULUS)


def day_count(day: int) -> int:
    if day == FOUNDATION_DAY:
        return 1
    if day > FOUNDATION_DAY:
        return 2 * (day - FOUNDATION_DAY) + 1
    return 2 * (FOUNDATION_DAY - day)


def build_stones() -> list[tuple[int, int, int, int, int]]:
    rows = [(17, 29, 43, 71, 101)]
    for index in range(2, 47):
        wheat, barley, salt, bitter, red = rows[-1]
        rows.append((
            save(wheat*wheat + 3*barley + index),
            save(barley*barley + 5*salt + wheat),
            save(salt*salt + 7*bitter + barley),
            save(bitter*bitter + 11*red + salt),
            save(red*red + 13*wheat + bitter),
        ))
    return rows


def hidden_one_for_probe() -> int:
    calculation = FOUNDATION_DAY
    target_day = FOUNDATION_DAY + 1
    action = day_count(calculation)
    target = day_count(target_day)
    distance = abs(target_day - calculation) + 1
    connection = action + target
    direction = 3
    row = build_stones()[0]
    a, b, c, d = COEFFICIENTS[0]
    value = save(action + a*target + b*distance + c*connection + d*direction + sum(row))
    for grind, stone_index in enumerate(GRIND_STONES, start=1):
        value = save(value*value + 3*value + row[stone_index] + grind)
    return value


def main() -> int:
    if len(sys.argv) != 2:
        raise SystemExit("використання: stage12_discovery06_audit.py NATIVE_LOG")
    log = Path(sys.argv[1]).read_text(encoding="utf-8")
    probe = []
    valid = []
    missing = []
    for line in log.splitlines():
        if line.startswith("STAGE_12_PROBE|"):
            parts = line.split("|")
            if len(parts) != 6:
                raise SystemExit("неправильний STAGE_12_PROBE")
            probe.append(tuple(int(x) for x in parts[1:]))
        elif line.startswith("STAGE_12_VALID|"):
            parts = line.split("|")
            if len(parts) != 6:
                raise SystemExit("неправильний STAGE_12_VALID")
            valid.append(tuple(int(x) for x in parts[1:]))
        elif line.startswith("STAGE_12_MISSING|"):
            parts = line.split("|")
            if len(parts) != 8:
                raise SystemExit("неправильний STAGE_12_MISSING")
            missing.append(tuple(int(x) for x in parts[1:]))

    expected_valid = [
        (2, 1, 1, 1, 101),
        (4, 1, 3, 1, 303),
        (46, 3, 43, 1, 4343),
        (46, 1, 45, 1, 4545),
    ]
    if sorted(valid) != sorted(expected_valid):
        raise SystemExit(f"Розбіжність діапазону додатних видимих позицій {valid}")

    if len(probe) != 1:
        raise SystemExit(f"Очікувалася одна виробнича проба, отримано {len(probe)}")
    i, back, slot, has_value, value = probe[0]
    if (i, back, slot, has_value) != (2, 1, 1, 1):
        raise SystemExit("Виробнича проба не відповідає i=2/back=1/slot=1")
    if value != hidden_one_for_probe():
        raise SystemExit("Значення виробничої проби відрізняється від незалежного обчислення hidden1 у Patch05")

    expected = [
        (1, 1, 1, 0, 0, 0, 1),
        (2, 1, 3, -2, 0, 0, 3),
        (3, 1, 7, -6, 0, 0, 7),
    ]
    if sorted(missing) != expected:
        raise SystemExit(f"Не збігаються випадки без історії {missing}")
    if "STAGE_12_DISCOVERY06_EXPECTED_RED=CONFIRMED" not in log:
        raise SystemExit("Відсутній маркер очікуваного дефекту")
    if "NATIVE_EXIT=1" not in log:
        raise SystemExit("Очікуваний код завершення нативної перевірки дорівнює 1")

    print("STAGE_12_INDEPENDENT_AUDIT|valid_slots=1,3,43,45|production_probe=PASS|missing=3/3|red_slots=0,-2,-6")
    print("STAGE_12_DIFFERENTIAL_RESULT=PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
