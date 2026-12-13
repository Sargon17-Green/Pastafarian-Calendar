#!/usr/bin/env python3
"""Незалежна точна перевірка Patch12 за прийнятим математичним еталоном Stage22."""
from pathlib import Path
import sys

from stage18_pours_audit import parse_rows
from stage22_discovery11_audit import expected_records

def main():
    if len(sys.argv) != 2:
        raise SystemExit("Запускайте командою stage25_patch12_audit.py NATIVE_LOG")
    lines = Path(sys.argv[1]).read_text(encoding="utf-8").splitlines()
    for marker in ("NATIVE_EXIT=0", "STAGE_25_PATCH12_GREEN=CONFIRMED"):
        if lines.count(marker) != 1:
            raise ValueError(f"Відсутній або повторений маркер {marker}")
    coverage = "STAGE_25_COVERAGE|latch_writes=6/6|order_preserved=6/6|poststir_overwrite=6/6|correct=36/36|mismatch=0/36"
    if lines.count(coverage) != 1:
        raise ValueError("Розбіжність маркера покриття Patch11")

    inputs, drops, poststirs, orders, successors, final_bowls, overwritten, mismatches, controls = expected_records()
    latches = {
        key: (drop46_id, post_stir_id, drop46_id, drop46_id)
        for key, (drop46_id, post_stir_id) in orders.items()
    }
    correct_successors = {
        key: (correct_next, correct_next, key[1] % 6 + 1)
        for key, (correct_next, _overwritten_next) in successors.items()
    }

    per_case = [sum(a != scar for (case, _), (a, b, scar) in correct_successors.items() if case == c) for c in range(1, 7)]
    if per_case != [5, 5, 5, 3, 3, 5] or sum(per_case) != 26:
        raise ValueError("Хибний розподіл очікуваних розбіжностей Discovery12")
    wraps = {}
    for c in range(1, 7):
        order = [orders[(c, p)][0] for p in range(1, 7)]
        if sorted(order) != list(range(1, 7)):
            raise ValueError("Хибна перестановка збереженого порядку")
        if sorted(correct_successors[(c, q)][1] for q in range(1, 7)) != list(range(1, 7)):
            raise ValueError("Хибна перестановка числових наступників")
        wraps[(c,)] = (order[-1], order[0], order[0])
    if parse_rows(lines, "STAGE_25_WRAP", 1, 3) != wraps:
        raise ValueError("Розбіжність під час циклічного переходу")
    observed = (
        parse_rows(lines, "STAGE_25_INPUT", 1, 4),
        parse_rows(lines, "STAGE_25_DROP", 2, 1),
        parse_rows(lines, "STAGE_25_POSTSTIR", 2, 2),
        parse_rows(lines, "STAGE_25_LATCH", 2, 4),
        parse_rows(lines, "STAGE_25_SUCCESSOR", 2, 3),
        parse_rows(lines, "STAGE_25_FINAL_BOWL", 2, 1),
    )
    expected = (inputs, drops, poststirs, latches, correct_successors, final_bowls)
    if observed != expected:
        raise ValueError("Розбіжність у порівнянні збереженого порядку Patch11, подальших перемішувань, наступника чи кінцевого стану чаш")
    if (len(inputs), len(drops), len(poststirs), len(latches), len(correct_successors),
        len(final_bowls), overwritten, mismatches, controls) != (6, 276, 72, 36, 36, 36, 6, 30, 6):
        raise ValueError("Неочікуване покриття успадкованого еталона Discovery11")

    print("STAGE_25_DIFFERENTIAL_RESULT=PASS")
    print("STAGE_25_COVERAGE|drops=276/276|poststirs=72/72|latches=36/36|"
          "successors=36/36|mismatch=0/36|scar_mismatch=26/36|scar_controls=10/36|wrap=6/6|final_bowls=36/36|order46_preserved=6/6")

if __name__ == "__main__":
    main()
