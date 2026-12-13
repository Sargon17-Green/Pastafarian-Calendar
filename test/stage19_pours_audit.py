#!/usr/bin/env python3
"""Незалежна перевірка етапу 19 для зіставлень позицій із чашами та виправлених наливань."""
from pathlib import Path
import sys

from stage18_discovery09_audit import independent_visible_drop, make_stones, save
from stage18_pours_audit import POUR_CASES, ORDERS, initial_bowls, parse_rows

COEFFICIENTS = (3, 5, 7)


def audit(lines):
    for marker in ("NATIVE_EXIT=0", "STAGE_19_PATCH09_GREEN=PASS"):
        if lines.count(marker) != 1:
            raise ValueError(f"Відсутній або повторений маркер {marker}")

    inputs = parse_rows(lines, "STAGE_19_PATCH_INPUT", 1, 4)
    aliases = parse_rows(lines, "STAGE_19_ALIAS", 2, 1)
    pours = parse_rows(lines, "STAGE_19_POUR", 2, 3)
    stones = make_stones()
    active = zeros = alias_count = 0

    for case, (calculation_day, target_day) in POUR_CASES.items():
        drop = independent_visible_drop(calculation_day, target_day, stones)
        rank0 = (drop - 1) % len(ORDERS)
        if case == 5 and rank0 != 0:
            raise ValueError("Для прямого порядку на межі потрібно rank0=0")
        if case == 6 and rank0 != 719:
            raise ValueError("Для зворотного порядку на межі потрібно rank0=719")
        if inputs.pop((case,), None) != (calculation_day, target_day, drop, rank0):
            raise ValueError(f"Розбіжність переданих із Patch08 даних у випадку {case}")

        order = ORDERS[rank0]
        bowls = initial_bowls(calculation_day, target_day)
        for position, bowl_id in enumerate(order, 1):
            if aliases.pop((case, position), None) != (bowl_id,):
                raise ValueError(f"Розбіжність зіставлення у випадку {case}, позиція {position}")
            alias_count += 1
            bowl_value = bowls[bowl_id - 1]
            if position <= 3:
                factor = stones[0][position - 1]
                expected = save(drop * drop + factor * bowl_value +
                                COEFFICIENTS[position - 1])
                active += 1
            else:
                expected = 0
                zeros += 1
            observed = pours.pop((case, position), None)
            if observed != (bowl_id, bowl_value, expected):
                raise ValueError(f"Розбіжність виправленого наливання у випадку {case}, позиція {position}")

    if inputs or aliases or pours or (alias_count, active, zeros) != (36, 18, 18):
        raise ValueError("Відсутні, повторені, зайві або неправильно підраховані записи")
    return alias_count, active, zeros


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Запускайте командою stage19_pours_audit.py NATIVE_LOG")
    counts = audit(Path(sys.argv[1]).read_text(encoding="utf-8").splitlines())
    print("STAGE_19_ALIAS_DIFFERENTIAL|positions=%d/36" % counts[0])
    print("STAGE_19_POUR_DIFFERENTIAL|active=%d/18|zero=%d/18" % (counts[1], counts[2]))
    print("STAGE_19_DIFFERENTIAL_RESULT=PASS")
