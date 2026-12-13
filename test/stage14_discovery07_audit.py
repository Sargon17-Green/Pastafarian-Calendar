#!/usr/bin/env python3
"""Незалежна перевірка історичного дефекту індексації помелів видимих крапель до введення службового рядка на етапі 14."""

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
VISIBLE_GRINDS = (
    (3, 5, 7, 11, 0),
    (5, 7, 11, 13, 1),
    (7, 11, 13, 17, 2),
    (11, 13, 17, 19, 3),
    (13, 17, 19, 23, 4),
    (17, 19, 23, 29, 0),
    (19, 23, 29, 31, 1),
    (23, 29, 31, 37, 2),
    (29, 31, 37, 41, 3),
    (31, 37, 41, 43, 4),
    (37, 41, 43, 47, 0),
)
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
                  stones: list[tuple[int, int, int, int, int]]) -> tuple[list[int], tuple[int, int, int, int, int]]:
    action = day_count(calculation_day)
    target = day_count(target_day)
    distance = abs(target_day - calculation_day) + 1
    connection = action + target
    direction = 1 if target_day < calculation_day else 2 if target_day == calculation_day else 3
    counts = (action, target, distance, connection, direction)

    hidden: list[int] = []
    for k, (a, b, c, d) in enumerate(HIDDEN_COEFFICIENTS, start=1):
        row = stones[k-1]
        value = save(action + a*target + b*distance + c*connection + d*direction + sum(row))
        for grind, stone_index in enumerate(HIDDEN_GRIND_STONES, start=1):
            old_value = value
            value = save(old_value*old_value + 3*old_value + row[stone_index] + grind)
        hidden.append(value)
    return hidden, counts


def visible_first_drop(calculation_day: int, target_day: int,
                       stones: list[tuple[int, int, int, int, int]]) -> tuple[int, list[int], list[int]]:
    hidden, counts = hidden_values(calculation_day, target_day, stones)
    action, target, distance, connection, direction = counts
    p1, p3, p7 = hidden[0], hidden[2], hidden[6]
    first_stone = stones[0]
    base = save(
        first_stone[0]*action + first_stone[1]*target
        + first_stone[2]*distance + first_stone[3]*connection
        + first_stone[4]*direction + p1 + 3*p3 + 5*p7 + 1
    )

    normative: list[int] = []
    value = base
    for a, b, c, d, kind in VISIBLE_GRINDS:
        old_value = value
        value = save(old_value*old_value + a*old_value
                     + b*p1 + c*p3 + d*p7 + first_stone[kind])
        normative.append(value)

    # Індекси старої таблиці охоплюють 0..10, а незмінений цикл запитує 1..11.
    # Тому помел 1 починається з рядка 2, помел 10 досягає рядка 11, а помел 11 відсутній.
    legacy: list[int] = []
    value = base
    for grind in range(1, 11):
        a, b, c, d, kind = VISIBLE_GRINDS[grind]
        old_value = value
        value = save(old_value*old_value + a*old_value
                     + b*p1 + c*p3 + d*p7 + first_stone[kind])
        legacy.append(value)
    return base, legacy, normative


def main() -> int:
    if len(sys.argv) != 2:
        raise SystemExit("Запускайте командою stage14_discovery07_audit.py NATIVE_LOG")
    log = Path(sys.argv[1]).read_text(encoding="utf-8")

    bases: dict[int, int] = {}
    mapped: dict[tuple[int, int], int] = {}
    results: dict[int, tuple[int, int, int, int]] = {}

    for line in log.splitlines():
        if line.startswith("STAGE_14_BASE|"):
            parts = line.split("|")
            if len(parts) != 3:
                raise SystemExit("Хибний формат запису STAGE_14_BASE")
            case_number = int(parts[1])
            if case_number in bases:
                raise SystemExit(f"Повторене початкове значення у випадку {case_number}")
            bases[case_number] = int(parts[2])
        elif line.startswith("STAGE_14_LEGACY_GRIND|"):
            parts = line.split("|")
            if len(parts) != 4:
                raise SystemExit("Хибний формат запису STAGE_14_LEGACY_GRIND")
            key = (int(parts[1]), int(parts[2]))
            if key in mapped:
                raise SystemExit(f"Повторений історичний результат помелу {key}")
            mapped[key] = int(parts[3])
        elif line.startswith("STAGE_14_RESULT|"):
            parts = line.split("|")
            if len(parts) != 6:
                raise SystemExit("Хибний формат запису STAGE_14_RESULT")
            case_number = int(parts[1])
            if case_number in results:
                raise SystemExit(f"Повторений результат у випадку {case_number}")
            results[case_number] = tuple(int(x) for x in parts[2:])

    expected_grinds = {(case_number, grind) for case_number in CASES for grind in range(1, 11)}
    if set(bases) != set(CASES) or set(results) != set(CASES):
        raise SystemExit("Нативний вивід має містити рівно чотири початкові значення й чотири результати")
    if set(mapped) != expected_grinds:
        raise SystemExit("Нативний вивід має містити рівно 40 історичних значень помелу")

    stones = build_stones()
    shifted = 0
    missing = 0
    complete = 0
    for case_number, (calculation_day, target_day) in CASES.items():
        expected_base, expected_legacy, expected_normative = visible_first_drop(
            calculation_day, target_day, stones
        )
        if bases[case_number] != expected_base:
            raise SystemExit(f"Розбіжність початкового значення у випадку {case_number}")
        native_legacy = [mapped[(case_number, grind)] for grind in range(1, 11)]
        if native_legacy != expected_legacy:
            raise SystemExit(f"Розбіжність історичної зміщеної послідовності у випадку {case_number}")
        if any(a == b for a, b in zip(native_legacy, expected_normative[:10])):
            raise SystemExit(f"Відсутня очікувана розбіжність індексу помелу у випадку {case_number}")
        shifted += sum(a != b for a, b in zip(native_legacy, expected_normative[:10]))

        grinds_completed, missing_index, partial_value, normative_value = results[case_number]
        if (grinds_completed, missing_index) != (10, 11):
            raise SystemExit(f"Не збігається індекс пропущеного помелу у випадку {case_number}")
        if partial_value != expected_legacy[-1] or normative_value != expected_normative[-1]:
            raise SystemExit(f"Розбіжність кінцевого часткового чи нормативного значення у випадку {case_number}")
        if partial_value == normative_value:
            raise SystemExit(f"Неочікуваний збіг кінцевого результату у випадку {case_number}")
        missing += 1

    if shifted != 40 or missing != 4 or complete != 0:
        raise SystemExit("Не збігаються підсумки відтворення очікуваного дефекту")

    print("STAGE_14_INDEPENDENT_AUDIT|shifted=40/40|missing=4/4|complete=0/4")
    print("STAGE_14_DIFFERENTIAL_RESULT=PASS_EXPECTED_RED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
