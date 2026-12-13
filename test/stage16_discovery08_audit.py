#!/usr/bin/env python3
"""Незалежна перевірка початкових рангів drop-1 та діапазону з відліком від нуля на етапі 16."""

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


def normative_visible_drop(calculation_day: int, target_day: int,
                           stones: list[tuple[int, int, int, int, int]]) -> int:
    action = day_count(calculation_day)
    target = day_count(target_day)
    distance = abs(target_day - calculation_day) + 1
    connection = action + target
    direction = 1 if target_day < calculation_day else 2 if target_day == calculation_day else 3
    hidden: list[int] = []
    for k, (a, b, c, d) in enumerate(HIDDEN_COEFFICIENTS, start=1):
        row = stones[k-1]
        value = save(action + a*target + b*distance + c*connection + d*direction + sum(row))
        for grind, stone_index in enumerate(HIDDEN_GRIND_STONES, start=1):
            old_value = value
            value = save(old_value*old_value + 3*old_value + row[stone_index] + grind)
        hidden.append(value)

    p1, p3, p7 = hidden[0], hidden[2], hidden[6]
    first_stone = stones[0]
    value = save(
        first_stone[0]*action + first_stone[1]*target
        + first_stone[2]*distance + first_stone[3]*connection
        + first_stone[4]*direction + p1 + 3*p3 + 5*p7 + 1
    )
    for a, b, c, d, kind in VISIBLE_GRINDS:
        old_value = value
        value = save(old_value*old_value + a*old_value
                     + b*p1 + c*p3 + d*p7 + first_stone[kind])
    return value


def main() -> int:
    if len(sys.argv) != 2:
        raise SystemExit("Запускайте командою stage16_discovery08_audit.py NATIVE_LOG")
    log = Path(sys.argv[1]).read_text(encoding="utf-8")

    drops: dict[int, int] = {}
    raw_ranks: dict[int, int] = {}
    results: dict[int, tuple[int, int]] = {}
    for line in log.splitlines():
        if line.startswith("STAGE_16_DROP|"):
            parts = line.split("|")
            if len(parts) != 3:
                raise SystemExit("Хибний формат запису STAGE_16_DROP")
            case_number = int(parts[1])
            if case_number in drops:
                raise SystemExit(f"Повторене значення краплі у випадку {case_number}")
            drops[case_number] = int(parts[2])
        elif line.startswith("STAGE_16_RAW_RANK0|"):
            parts = line.split("|")
            if len(parts) != 3:
                raise SystemExit("Хибний формат запису STAGE_16_RAW_RANK0")
            case_number = int(parts[1])
            if case_number in raw_ranks:
                raise SystemExit(f"Повторений початковий ранг у випадку {case_number}")
            raw_ranks[case_number] = int(parts[2])
        elif line.startswith("STAGE_16_RESULT|"):
            parts = line.split("|")
            if len(parts) != 4:
                raise SystemExit("Хибний формат запису STAGE_16_RESULT")
            case_number = int(parts[1])
            if case_number in results:
                raise SystemExit(f"Повторений результат у випадку {case_number}")
            results[case_number] = (int(parts[2]), int(parts[3]))

    if set(drops) != set(CASES) or set(raw_ranks) != set(CASES) or set(results) != set(CASES):
        raise SystemExit("Нативний вивід має містити рівно по чотири краплі, ранги й результати")

    stones = build_stones()
    out_of_range = 0
    normalized_domain = 0
    for case_number, (calculation_day, target_day) in CASES.items():
        expected_drop = normative_visible_drop(calculation_day, target_day, stones)
        drop = drops[case_number]
        raw_rank0 = raw_ranks[case_number]
        out_flag, has_order = results[case_number]
        if drop != expected_drop:
            raise SystemExit(f"Розбіжність значення краплі у випадку {case_number}")
        if raw_rank0 != drop - 1:
            raise SystemExit(f"Початковий ранг відрізняється від drop-1 у випадку {case_number}")
        if raw_rank0 <= 719 or (out_flag, has_order) != (1, 0):
            raise SystemExit(f"Відсутній очікуваний вихід початкового рангу за межі діапазону з відліком від нуля у випадку {case_number}")
        out_of_range += 1

        one_based = ((drop - 1) % 720) + 1
        normalized_rank0 = one_based - 1
        if not 0 <= normalized_rank0 <= 719:
            raise SystemExit(f"Нормалізований ранг Patch08 поза межами 0..719 у випадку {case_number}")
        normalized_domain += 1

    if out_of_range != 4 or normalized_domain != 4:
        raise SystemExit("Розбіжність підсумків відтворення очікуваного дефекту Stage16")

    print("STAGE_16_INDEPENDENT_AUDIT|raw_out_of_range=4/4|normalized_domain=4/4")
    print("STAGE_16_DIFFERENTIAL_RESULT=PASS_EXPECTED_RED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
