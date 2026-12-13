#!/usr/bin/env python3
"""Незалежна перевірка Patch05 та збереження історичного дефекту Stage10."""

from __future__ import annotations

import sys
from pathlib import Path

MODULUS = 2**127 - 1
FOUNDATION_DAY = -15055671
CORRECT = (
    (3, 4, 6, 8),
    (5, 7, 10, 12),
    (7, 10, 14, 16),
    (9, 13, 18, 20),
    (11, 16, 22, 24),
    (13, 19, 26, 28),
    (15, 22, 30, 32),
)
REVERSED = tuple(reversed(CORRECT))
GRIND_STONES = (0, 1, 2, 3, 4, 0, 1)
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


def build_snapshot_stones() -> list[tuple[int, int, int, int, int]]:
    rows = [(17, 29, 43, 71, 101)]
    for index in range(2, 47):
        wheat, barley, salt, bitter, red = rows[-1]
        rows.append(
            (
                save(wheat * wheat + 3 * barley + index),
                save(barley * barley + 5 * salt + wheat),
                save(salt * salt + 7 * bitter + barley),
                save(bitter * bitter + 11 * red + salt),
                save(red * red + 13 * wheat + bitter),
            )
        )
    return rows


def hidden_values(
    calculation_day: int,
    target_day: int,
    stones: list[tuple[int, int, int, int, int]],
    coefficients: tuple[tuple[int, int, int, int], ...],
) -> list[int]:
    action = day_count(calculation_day)
    target = day_count(target_day)
    distance = abs(target_day - calculation_day) + 1
    connection = action + target
    direction = 1 if target_day < calculation_day else 2 if target_day == calculation_day else 3

    output: list[int] = []
    for k, (a, b, c, d) in enumerate(coefficients, start=1):
        row = stones[k - 1]
        value = save(
            action + a * target + b * distance + c * connection + d * direction
            + sum(row)
        )
        for grind, stone_index in enumerate(GRIND_STONES, start=1):
            value = save(value * value + 3 * value + row[stone_index] + grind)
        output.append(value)
    return output


def main() -> int:
    if len(sys.argv) != 2:
        raise SystemExit("використання: stage11_patch05_audit.py NATIVE_LOG")
    log = Path(sys.argv[1]).read_text(encoding="utf-8")

    patched: dict[tuple[int, int], int] = {}
    legacy: dict[tuple[int, int], int] = {}
    counts: dict[int, tuple[int, int, int]] = {}
    for line in log.splitlines():
        if line.startswith("STAGE_11_PATCHED|"):
            parts = line.split("|")
            if len(parts) != 4:
                raise SystemExit("неправильний рядок STAGE_11_PATCHED")
            key = (int(parts[1]), int(parts[2]))
            if key in patched:
                raise SystemExit(f"повторений індекс виправленої послідовності: {key}")
            patched[key] = int(parts[3])
        elif line.startswith("STAGE_11_LEGACY|"):
            parts = line.split("|")
            if len(parts) != 4:
                raise SystemExit("неправильний рядок STAGE_11_LEGACY")
            key = (int(parts[1]), int(parts[2]))
            if key in legacy:
                raise SystemExit(f"повторений індекс історичної послідовності: {key}")
            legacy[key] = int(parts[3])
        elif line.startswith("STAGE_11_COUNTS|"):
            parts = line.split("|")
            if len(parts) != 5:
                raise SystemExit("неправильний рядок STAGE_11_COUNTS")
            case_number = int(parts[1])
            if case_number in counts:
                raise SystemExit(f"повторний підсумок випадку: {case_number}")
            counts[case_number] = (int(parts[2]), int(parts[3]), int(parts[4]))

    expected_keys = {(case_number, k) for case_number in CASES for k in range(1, 8)}
    if set(patched) != expected_keys or set(legacy) != expected_keys:
        raise SystemExit("Нативний вивід має містити рівно 28 виправлених та 28 історичних значень")
    if set(counts) != set(CASES):
        raise SystemExit("Нативний вивід не містить підсумків усіх чотирьох випадків")

    stones = build_snapshot_stones()
    for case_number, (calculation_day, target_day) in CASES.items():
        correct = hidden_values(calculation_day, target_day, stones, CORRECT)
        reversed_values = hidden_values(calculation_day, target_day, stones, REVERSED)
        patched_matches = 0
        legacy_divergent = 0
        legacy_controls = 0
        for k in range(1, 8):
            if patched[(case_number, k)] != correct[k - 1]:
                raise SystemExit(f"Розбіжність Patch05 у випадку {case_number}, k={k}")
            patched_matches += 1
            if legacy[(case_number, k)] != reversed_values[k - 1]:
                raise SystemExit(f"Розбіжність історичного маршруту Stage10 у випадку {case_number}, k={k}")
            if legacy[(case_number, k)] != correct[k - 1]:
                legacy_divergent += 1
            else:
                legacy_controls += 1
        if (patched_matches, legacy_divergent, legacy_controls) != (7, 6, 1):
            raise SystemExit(f"Неочікувана різниця у випадку {case_number}")
        if counts[case_number] != (7, 6, 1):
            raise SystemExit(f"Хибний нативний маркер кількості у випадку {case_number}")

    print("STAGE_11_INDEPENDENT_AUDIT|cases=4|patched=28/28|legacy_divergent=24|controls=4")
    print("STAGE_11_DIFFERENTIAL_RESULT=PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
