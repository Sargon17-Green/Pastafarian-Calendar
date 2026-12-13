#!/usr/bin/env python3
"""Перевірка фіксованої чаші Discovery09 незалежно від реалізації на Chapel."""
from itertools import permutations
from pathlib import Path
import sys

from stage18_discovery09_audit import (
    CASES, FOUNDATION_DAY, day_count, independent_visible_drop, make_stones, save,
)

POUR_CASES = {
    **CASES,
    5: (FOUNDATION_DAY, FOUNDATION_DAY + 550),
    6: (FOUNDATION_DAY, FOUNDATION_DAY + 1006),
}
ORDERS = tuple(permutations(range(1, 7)))
PRIMES = (17, 19, 23, 29, 31, 37)


def initial_bowls(c, t):
    action, target = day_count(c), day_count(t)
    direction = 1 if t < c else 2 if t == c else 3
    common = action + abs(t - c) + 1 + (action + target) + direction
    return tuple(save((common + target * bowl + prime**2)**2 + bowl)
                 for bowl, prime in enumerate(PRIMES, 1))


def parse_rows(lines, tag, key_size, value_size):
    rows = {}
    for line in lines:
        fields = line.split("|")
        if fields[0] != tag:
            continue
        if len(fields) != 1 + key_size + value_size:
            raise ValueError(f"Хибний запис {tag}: {line}")
        values = tuple(map(int, fields[1:]))
        key = values[:key_size]
        if key in rows:
            raise ValueError(f"Повторений запис {tag}: {key}")
        rows[key] = values[key_size:]
    return rows


def audit(lines):
    for marker in ("NATIVE_EXIT=1", "STAGE_18_FIXED_POURS_EXPECTED_RED=CONFIRMED"):
        if lines.count(marker) != 1:
            raise ValueError(f"Відсутній або повторений маркер {marker}")
    inputs = parse_rows(lines, "STAGE_18_POUR_INPUT", 1, 4)
    rows = parse_rows(lines, "STAGE_18_POUR", 2, 3)
    stones = make_stones()
    divergent = controls = zeros = 0
    for case, (c, t) in POUR_CASES.items():
        drop = independent_visible_drop(c, t, stones)
        rank = (drop - 1) % len(ORDERS)
        if inputs.pop((case,), None) != (c, t, drop, rank):
            raise ValueError(f"Розбіжність переданих зі Stage17 даних у випадку {case}")
        if case in (5, 6) and rank != (0 if case == 5 else 719):
            raise ValueError(f"Хибний ранг для крайнього випадку {case}")
        bowls = initial_bowls(c, t)
        for pos, bowl_id in enumerate(ORDERS[rank], 1):
            raw = expected = 0
            if pos <= 3:
                factor = stones[0][pos - 1]
                offset = (3, 5, 7)[pos - 1]  # перша видима крапля, i=1
                raw = save(drop*drop + factor * bowls[pos - 1] + offset)
                expected = save(drop*drop + factor * bowls[bowl_id - 1] + offset)
                if (raw != expected) != (bowl_id != pos):
                    raise ValueError(f"Неінформативний активний контроль {case}, {pos}")
                divergent += raw != expected
                controls += raw == expected
            else:
                zeros += 1
            if rows.pop((case, pos), None) != (bowl_id, bowls[pos - 1], raw):
                raise ValueError(f"Розбіжність порядку, початкової чаші або наливання у випадку {case}, {pos}")
    if inputs or rows or (divergent, controls, zeros) != (13, 5, 18):
        raise ValueError(f"Зайві записи або хибне покриття {divergent}, {controls}, {zeros}")
    return divergent, controls, zeros


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Запускайте командою stage18_pours_audit.py NATIVE_LOG")
    counts = audit(Path(sys.argv[1]).read_text(encoding="utf-8").splitlines())
    print("STAGE_18_POURS|positions=36/36|divergent=%d|active_controls=%d|zero=%d" % counts)
    print("STAGE_18_POUR_DIFFERENTIAL=PASS_EXPECTED_RED")
