#!/usr/bin/env python3
"""Незалежна перевірка нативних записів DISCOVERY03 етапу 6 мовою Python."""
import sys
from pathlib import Path

FOUNDATION_DAY = -15055671

def fixtures():
    offsets = [
        (-1, 0),
        (-1, 1),
        (0, 2),
        (-2, 0),
        (0, 1),
        (0, 0),
    ]
    for exponent in (257, 300, 521):
        n = 1 << exponent
        offsets.extend([
            (-n, n),
            (-n, -n + 1),
            (n, n + 1),
            (-n, -n),
            (n, n),
        ])

    rows = []
    for left_offset, right_offset in offsets:
        for left, right in (
            (FOUNDATION_DAY + left_offset, FOUNDATION_DAY + right_offset),
            (FOUNDATION_DAY + right_offset, FOUNDATION_DAY + left_offset),
        ):
            def independent_patch02_tag(day):
                distance = abs(day - FOUNDATION_DAY)
                return 2 * distance if day < FOUNDATION_DAY else 2 * distance + 1

            legacy = abs(independent_patch02_tag(left) - independent_patch02_tag(right))
            chronological = abs(right - left) + 1
            rows.append((left, right, legacy, chronological))
    return rows

def audit(path):
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    expected = fixtures()
    actual = [
        tuple(map(int, line.split("|")[1:]))
        for line in lines
        if line.startswith("CASE|")
    ]

    if actual != expected:
        raise SystemExit("Нативні записи етапу 6 відрізняються від незалежного арифметичного еталона")
    if len(actual) != 42:
        raise SystemExit(f"Очікувалося 42 напрямлені випадки, отримано {len(actual)}")
    if "NATIVE_EXIT=1" not in lines:
        raise SystemExit("Регресійна перевірка Discovery03 не повернула очікуваного ненульового коду")
    if "STAGE_06_DISCOVERY_03_EXPECTED_RED=CONFIRMED" not in lines:
        raise SystemExit("Відсутній точний маркер очікуваного дефекту")
    if not any("DISCOVERY03_EXPECTED_RED:" in line for line in lines):
        raise SystemExit("Регресійна перевірка не виявила зазначеної історичної розбіжності")

    divergences = sum(legacy != chronological for _, _, legacy, chronological in actual)
    controls = sum(legacy == chronological for _, _, legacy, chronological in actual)
    if (divergences, controls) != (26, 16):
        raise SystemExit(f"Неочікувані кількості розбіжностей і контрольних збігів {divergences}/{controls}")

    for index in range(0, len(actual), 2):
        left = actual[index]
        right = actual[index + 1]
        if left[0] != right[1] or left[1] != right[0]:
            raise SystemExit("Для напрямленої пари бракує зворотної пари")
        if left[2:] != right[2:]:
            raise SystemExit("Відстань несиметрична при зміні напрямку")

    print("STAGE_06_DIFFERENTIAL=42/42; CHRONOLOGY_DIVERGENCES=26; CONTROLS=16; EXPECTED_RED=CONFIRMED")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Запускайте командою stage06_discovery03_audit.py NATIVE_LOG")
    audit(sys.argv[1])
