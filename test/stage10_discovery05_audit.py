#!/usr/bin/env python3
"""Незалежна перевірка очікуваного дефекту Stage 10 без Chapel-коду."""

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
    for k in range(1, 8):
        wheat, barley, salt, bitter, red = stones[k - 1]
        a, b, c, d = coefficients[k - 1]
        value = save(
            action + a * target + b * distance + c * connection + d * direction
            + wheat + barley + salt + bitter + red
        )
        for grind, stone_index in enumerate(GRIND_STONES, start=1):
            old_value = value
            value = save(old_value * old_value + 3 * old_value + stones[k - 1][stone_index] + grind)
        output.append(value)
    return output


def main() -> int:
    if len(sys.argv) != 2:
        raise SystemExit("використання: stage10_discovery05_audit.py NATIVE_LOG")
    log = Path(sys.argv[1]).read_text(encoding="utf-8")

    actual: dict[tuple[int, int], int] = {}
    counts: dict[int, tuple[int, int]] = {}
    for line in log.splitlines():
        if line.startswith("STAGE_10_HIDDEN|"):
            parts = line.split("|")
            if len(parts) != 4:
                raise SystemExit("неправильний рядок STAGE_10_HIDDEN")
            key = (int(parts[1]), int(parts[2]))
            if key in actual:
                raise SystemExit(f"повторний індекс прихованої краплі: {key}")
            actual[key] = int(parts[3])
        elif line.startswith("STAGE_10_COUNTS|"):
            parts = line.split("|")
            if len(parts) != 4:
                raise SystemExit("неправильний рядок STAGE_10_COUNTS")
            case_index = int(parts[1])
            if case_index in counts:
                raise SystemExit(f"повторний підсумок випадку: {case_index}")
            counts[case_index] = (int(parts[2]), int(parts[3]))

    expected_keys = {(case_index, k) for case_index in CASES for k in range(1, 8)}
    if set(actual) != expected_keys:
        raise SystemExit("Нативний вивід не містить рівно 28 унікальних значень прихованих крапель")
    if set(counts) != set(CASES):
        raise SystemExit("Нативний вивід не містить підсумків усіх чотирьох випадків")

    stones = build_snapshot_stones()
    total_divergent = 0
    total_controls = 0
    for case_index, (calculation_day, target_day) in CASES.items():
        correct = hidden_values(calculation_day, target_day, stones, CORRECT)
        legacy = hidden_values(calculation_day, target_day, stones, REVERSED)
        divergent = 0
        controls = 0
        for k in range(1, 8):
            value = actual[(case_index, k)]
            if value != legacy[k - 1]:
                raise SystemExit(f"Розбіжність історичного результату у випадку {case_index}, k={k}")
            if value != correct[k - 1]:
                divergent += 1
            else:
                controls += 1
        if (divergent, controls) != (6, 1) or counts[case_index] != (6, 1):
            raise SystemExit(f"Неочікувані кількості порівнянь у випадку {case_index}")
        if actual[(case_index, 4)] != correct[3]:
            raise SystemExit(f"Не пройдено контроль середнього коефіцієнта у випадку {case_index}")
        total_divergent += divergent
        total_controls += controls

    if (total_divergent, total_controls) != (24, 4):
        raise SystemExit("Сумарні кількості відхилень і збігів відрізняються від 24/4")

    print("STAGE_10_INDEPENDENT_AUDIT|cases=4|values=28|divergent=24|controls=4")
    print("STAGE_10_DIFFERENTIAL_RESULT=PASS_EXPECTED_RED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
