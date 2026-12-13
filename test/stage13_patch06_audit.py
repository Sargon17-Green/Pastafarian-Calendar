#!/usr/bin/env python3
"""Незалежна перевірка Patch06 етапу 13. Функція priorPatch зіставляє недодатні позиції з прихованою історією."""

from __future__ import annotations

import sys
from pathlib import Path

MODULUS = 2**127 - 1
FOUNDATION_DAY = -15055671
HIDDEN_COEFFICIENTS = (
    (3, 4, 6, 8),
    (5, 7, 10, 12),
    (7, 10, 14, 16),
    (9, 13, 18, 20),
    (11, 16, 22, 24),
    (13, 19, 26, 28),
    (15, 22, 30, 32),
)
HIDDEN_GRIND_STONES = (0, 1, 2, 3, 4, 0, 1)
CASES = {
    1: (FOUNDATION_DAY, FOUNDATION_DAY + 1),
    2: (FOUNDATION_DAY + 2, FOUNDATION_DAY - 3),
    3: (FOUNDATION_DAY + 12345, FOUNDATION_DAY + 67890),
    4: (FOUNDATION_DAY, FOUNDATION_DAY),
}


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


def hidden_values(calculation_day: int, target_day: int,
                  stones: list[tuple[int, int, int, int, int]]) -> list[int]:
    action = day_count(calculation_day)
    target = day_count(target_day)
    distance = abs(target_day - calculation_day) + 1
    connection = action + target
    direction = 1 if target_day < calculation_day else 2 if target_day == calculation_day else 3

    output: list[int] = []
    for k, (a, b, c, d) in enumerate(HIDDEN_COEFFICIENTS, start=1):
        row = stones[k-1]
        value = save(action + a*target + b*distance + c*connection + d*direction + sum(row))
        for grind, stone_index in enumerate(HIDDEN_GRIND_STONES, start=1):
            old_value = value
            value = save(old_value*old_value + 3*old_value + row[stone_index] + grind)
        output.append(value)
    return output


def main() -> int:
    if len(sys.argv) != 2:
        raise SystemExit("Запускайте командою stage13_patch06_audit.py NATIVE_LOG")
    log = Path(sys.argv[1]).read_text(encoding="utf-8")

    mapped: dict[tuple[int, int], int] = {}
    positive: dict[int, tuple[int, int, int, int, int]] = {}
    helper_valid: list[tuple[int, int, int, int, int]] = []
    helper_hidden: list[tuple[int, int, int, int, int]] = []
    counts: dict[int, tuple[int, int]] = {}

    for line in log.splitlines():
        if line.startswith("STAGE_13_MAPPED|"):
            parts = line.split("|")
            if len(parts) != 4:
                raise SystemExit("Хибний формат запису STAGE_13_MAPPED")
            key = (int(parts[1]), int(parts[2]))
            if key in mapped:
                raise SystemExit(f"Повторене відображення прихованого значення {key}")
            mapped[key] = int(parts[3])
        elif line.startswith("STAGE_13_POSITIVE|"):
            parts = line.split("|")
            if len(parts) != 7:
                raise SystemExit("Хибний формат запису STAGE_13_POSITIVE")
            case_number = int(parts[1])
            positive[case_number] = tuple(int(x) for x in parts[2:])
        elif line.startswith("STAGE_13_HELPER_VALID|"):
            parts = line.split("|")
            if len(parts) != 6:
                raise SystemExit("Хибний формат запису STAGE_13_HELPER_VALID")
            helper_valid.append(tuple(int(x) for x in parts[1:]))
        elif line.startswith("STAGE_13_HELPER_HIDDEN|"):
            parts = line.split("|")
            if len(parts) != 6:
                raise SystemExit("Хибний формат запису STAGE_13_HELPER_HIDDEN")
            helper_hidden.append(tuple(int(x) for x in parts[1:]))
        elif line.startswith("STAGE_13_COUNTS|"):
            parts = line.split("|")
            if len(parts) != 4:
                raise SystemExit("Хибний формат запису STAGE_13_COUNTS")
            counts[int(parts[1])] = (int(parts[2]), int(parts[3]))

    expected_keys = {(case_number, k) for case_number in CASES for k in range(1, 8)}
    if set(mapped) != expected_keys:
        raise SystemExit("Нативний вивід має містити рівно 28 відображених прихованих значень")
    if set(positive) != set(CASES) or set(counts) != set(CASES):
        raise SystemExit("Нативний вивід має містити чотири проби додатних позицій і чотири підсумки кількостей")

    expected_valid = [
        (2, 1, 1, 101, 1),
        (4, 1, 3, 303, 1),
        (46, 3, 43, 4343, 1),
        (46, 1, 45, 4545, 1),
    ]
    if sorted(helper_valid) != sorted(expected_valid):
        raise SystemExit("Розбіжність проб делегування додатних позицій до LegacyPrior")

    expected_hidden_fixture = [(k, 1-k, k, k*1000, 2) for k in range(1, 8)]
    if sorted(helper_hidden) != expected_hidden_fixture:
        raise SystemExit("Розбіжність контрольного відображення від’ємних індексів priorPatch у приховану історію")

    stones = build_stones()
    for case_number, (calculation_day, target_day) in CASES.items():
        expected_hidden = hidden_values(calculation_day, target_day, stones)
        for k in range(1, 8):
            if mapped[(case_number, k)] != expected_hidden[k-1]:
                raise SystemExit(f"Розбіжність відображення прихованих позицій у випадку {case_number}, k={k}")
        expected_positive = (2, 1, 1, expected_hidden[0], 1)
        if positive[case_number] != expected_positive:
            raise SystemExit(f"Розбіжність гілки додатних позицій у випадку {case_number}")
        if counts[case_number] != (7, 1):
            raise SystemExit(f"Розбіжність кількостей за гілками Patch06 у випадку {case_number}")

    print("STAGE_13_INDEPENDENT_AUDIT|mapped=28/28|positive=4/4|helper_valid=4/4|helper_hidden=7/7")
    print("STAGE_13_DIFFERENTIAL_RESULT=PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
