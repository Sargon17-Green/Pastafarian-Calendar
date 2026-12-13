#!/usr/bin/env python3
"""Незалежна перевірка етапу 18. Повторне обчислення видимих крапель і перестановок за зворотним рангом."""
from __future__ import annotations

import math
import sys
from pathlib import Path

MODULUS = 2**127 - 1
FOUNDATION_DAY = -15055671
HIDDEN_COEFFICIENTS = (
    (3, 4, 6, 8), (5, 7, 10, 12), (7, 10, 14, 16),
    (9, 13, 18, 20), (11, 16, 22, 24), (13, 19, 26, 28),
    (15, 22, 30, 32),
)
HIDDEN_GRIND_STONES = (0, 1, 2, 3, 4, 0, 1)
VISIBLE_GRINDS = (
    (3, 5, 7, 11, 0), (5, 7, 11, 13, 1), (7, 11, 13, 17, 2),
    (11, 13, 17, 19, 3), (13, 17, 19, 23, 4), (17, 19, 23, 29, 0),
    (19, 23, 29, 31, 1), (23, 29, 31, 37, 2), (29, 31, 37, 41, 3),
    (31, 37, 41, 43, 4), (37, 41, 43, 47, 0),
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
    delta = day - FOUNDATION_DAY
    return 2 * abs(delta) + (1 if delta >= 0 else 0)


def make_stones() -> list[tuple[int, int, int, int, int]]:
    rows = [(17, 29, 43, 71, 101)]
    for row_index in range(2, 47):
        wheat, barley, salt, bitter, red = rows[-1]
        rows.append((
            save(wheat*wheat + 3*barley + row_index),
            save(barley*barley + 5*salt + wheat),
            save(salt*salt + 7*bitter + barley),
            save(bitter*bitter + 11*red + salt),
            save(red*red + 13*wheat + bitter),
        ))
    return rows


def independent_visible_drop(calc_day: int, target_day: int,
                             stones: list[tuple[int, int, int, int, int]]) -> int:
    action_count = day_count(calc_day)
    target_count = day_count(target_day)
    distance = abs(target_day - calc_day) + 1
    connection = action_count + target_count
    direction = 1 if target_day < calc_day else (2 if target_day == calc_day else 3)
    hidden_values: list[int] = []
    for index, (a, b, c, d) in enumerate(HIDDEN_COEFFICIENTS):
        stone = stones[index]
        accumulator = save(action_count + a*target_count + b*distance
                           + c*connection + d*direction + sum(stone))
        for grind_index, stone_index in enumerate(HIDDEN_GRIND_STONES, start=1):
            accumulator = save(accumulator*accumulator + 3*accumulator
                               + stone[stone_index] + grind_index)
        hidden_values.append(accumulator)

    p1, p3, p7 = hidden_values[0], hidden_values[2], hidden_values[6]
    first_stone = stones[0]
    visible = save(first_stone[0]*action_count + first_stone[1]*target_count
                   + first_stone[2]*distance + first_stone[3]*connection
                   + first_stone[4]*direction + p1 + 3*p3 + 5*p7 + 1)
    for a, b, c, d, stone_index in VISIBLE_GRINDS:
        previous = visible
        visible = save(previous*previous + a*previous + b*p1 + c*p3
                       + d*p7 + first_stone[stone_index])
    return visible


def lexicographic_unrank(rank0: int) -> list[int]:
    if not 0 <= rank0 <= 719:
        raise ValueError("Ранг з відліком від нуля поза межами 0..719")
    available = [1, 2, 3, 4, 5, 6]
    result: list[int] = []
    remainder = rank0
    for slots_left in range(6, 0, -1):
        block = math.factorial(slots_left - 1)
        digit, remainder = divmod(remainder, block)
        result.append(available.pop(digit))
    return result


def read_records(log: str):
    drops, one_based, input_ranks, reverse_ranks = {}, {}, {}, {}
    orders, results, boundaries = {}, {}, {}
    for line in log.splitlines():
        parts = line.split("|")
        tag = parts[0]
        if tag in {"STAGE_18_DROP", "STAGE_18_ONE_BASED",
                   "STAGE_18_INPUT_RANK0", "STAGE_18_REVERSE_RANK0"}:
            if len(parts) != 3:
                raise SystemExit(f"Хибний формат запису {tag}")
            table = {
                "STAGE_18_DROP": drops,
                "STAGE_18_ONE_BASED": one_based,
                "STAGE_18_INPUT_RANK0": input_ranks,
                "STAGE_18_REVERSE_RANK0": reverse_ranks,
            }[tag]
            key = int(parts[1])
            if key in table:
                raise SystemExit(f"Повторений запис {tag} у випадку {key}")
            table[key] = int(parts[2])
        elif tag == "STAGE_18_ORDER":
            if len(parts) != 8:
                raise SystemExit("Хибний формат запису STAGE_18_ORDER")
            key = int(parts[1])
            if key in orders:
                raise SystemExit(f"Повторений запис порядку у випадку {key}")
            orders[key] = [int(value) for value in parts[2:]]
        elif tag == "STAGE_18_RESULT":
            if len(parts) != 5:
                raise SystemExit("Хибний формат запису STAGE_18_RESULT")
            key = int(parts[1])
            if key in results:
                raise SystemExit(f"Повторений результат у випадку {key}")
            results[key] = tuple(int(value) for value in parts[2:])
        elif tag == "STAGE_18_BOUNDARY":
            if len(parts) != 9:
                raise SystemExit("Хибний формат запису STAGE_18_BOUNDARY")
            key = int(parts[1])
            if key in boundaries:
                raise SystemExit(f"Повторені граничні дані {key}")
            boundaries[key] = (int(parts[2]), [int(value) for value in parts[3:]])
    return drops, one_based, input_ranks, reverse_ranks, orders, results, boundaries


def main() -> int:
    if len(sys.argv) != 2:
        raise SystemExit("Запускайте командою stage18_discovery09_audit.py NATIVE_LOG")
    log = Path(sys.argv[1]).read_text(encoding="utf-8")
    if "NATIVE_EXIT=1" not in log:
        raise SystemExit("Для Stage18 очікується код завершення нативної перевірки 1")
    if "STAGE_18_DISCOVERY09_EXPECTED_RED=CONFIRMED" not in log:
        raise SystemExit("Відсутній маркер очікуваного дефекту Stage18")

    drops, one_based, input_ranks, reverse_ranks, orders, results, boundaries = read_records(log)
    expected_cases = set(CASES)
    for table in (drops, one_based, input_ranks, reverse_ranks, orders, results):
        if set(table) != expected_cases:
            raise SystemExit("Нативний вивід має містити рівно по чотири записи кожного типу випадку")

    stones = make_stones()
    for case_number, (calc_day, target_day) in CASES.items():
        drop = independent_visible_drop(calc_day, target_day, stones)
        if drops[case_number] != drop:
            raise SystemExit(f"Розбіжність незалежного обчислення видимої краплі у випадку {case_number}")
        one = ((drop - 1) % 720) + 1
        rank0 = one - 1
        reverse_rank0 = 719 - rank0
        if one_based[case_number] != one or input_ranks[case_number] != rank0:
            raise SystemExit(f"Розбіжність переданого зі Stage17 рангу у випадку {case_number}")
        if reverse_ranks[case_number] != reverse_rank0:
            raise SystemExit(f"Розбіжність зворотного рангу у випадку {case_number}")
        observed = orders[case_number]
        if observed != lexicographic_unrank(reverse_rank0):
            raise SystemExit(f"Розбіжність зворотного порядку у випадку {case_number}")
        if observed == lexicographic_unrank(rank0):
            raise SystemExit(f"Відсутня очікувана розбіжність у випадку {case_number}")
        if sorted(observed) != [1, 2, 3, 4, 5, 6]:
            raise SystemExit(f"Хибна перестановка шести ідентифікаторів у випадку {case_number}")
        if results[case_number] != (1, 0, 1):
            raise SystemExit(f"Розбіжність ознак порядку, виходу за межі або розходження у випадку {case_number}")

    expected_boundaries = {
        0: (719, lexicographic_unrank(719)),
        719: (0, lexicographic_unrank(0)),
    }
    if boundaries != expected_boundaries:
        raise SystemExit("Не збігаються граничні контрольні випадки зворотного рангу")
    print("STAGE_18_INDEPENDENT_AUDIT|valid=4/4|divergent=4/4|boundary=2/2")
    print("STAGE_18_DIFFERENTIAL_RESULT=PASS_EXPECTED_RED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
