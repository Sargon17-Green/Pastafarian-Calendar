#!/usr/bin/env python3
"""Незалежна перевірка Patch11 за прийнятим математичним еталоном Stage22."""
from pathlib import Path
import sys

from stage18_pours_audit import parse_rows
from stage22_discovery11_audit import expected_records

def main():
    if len(sys.argv) != 2:
        raise SystemExit("Запускайте командою stage23_patch11_audit.py NATIVE_LOG")
    lines = Path(sys.argv[1]).read_text(encoding="utf-8").splitlines()
    for marker in ("NATIVE_EXIT=0", "STAGE_23_PATCH11_GREEN=CONFIRMED"):
        if lines.count(marker) != 1:
            raise ValueError(f"Відсутній або повторений маркер {marker}")
    coverage = "STAGE_23_COVERAGE|latch_writes=6/6|order_preserved=6/6|poststir_overwrite=6/6|successor_correct=36/36"
    if lines.count(coverage) != 1:
        raise ValueError("Розбіжність маркера покриття Patch11")

    inputs, drops, poststirs, orders, successors, final_bowls, overwritten, mismatches, controls = expected_records()
    latches = {
        key: (drop46_id, post_stir_id, drop46_id, drop46_id)
        for key, (drop46_id, post_stir_id) in orders.items()
    }
    correct_successors = {
        key: (correct_next, correct_next)
        for key, (correct_next, _overwritten_next) in successors.items()
    }

    observed = (
        parse_rows(lines, "STAGE_23_INPUT", 1, 4),
        parse_rows(lines, "STAGE_23_DROP", 2, 1),
        parse_rows(lines, "STAGE_23_POSTSTIR", 2, 2),
        parse_rows(lines, "STAGE_23_LATCH", 2, 4),
        parse_rows(lines, "STAGE_23_SUCCESSOR", 2, 2),
        parse_rows(lines, "STAGE_23_FINAL_BOWL", 2, 1),
    )
    expected = (inputs, drops, poststirs, latches, correct_successors, final_bowls)
    if observed != expected:
        raise ValueError("Розбіжність у порівнянні збереженого порядку Patch11, подальших перемішувань, наступника чи кінцевого стану чаш")
    if (len(inputs), len(drops), len(poststirs), len(latches), len(correct_successors),
        len(final_bowls), overwritten, mismatches, controls) != (6, 276, 72, 36, 36, 36, 6, 30, 6):
        raise ValueError("Неочікуване покриття успадкованого еталона Discovery11")

    print("STAGE_23_DIFFERENTIAL_RESULT=PASS")
    print("STAGE_23_COVERAGE|drops=276/276|poststirs=72/72|latches=36/36|"
          "successors=36/36|final_bowls=36/36|order46_preserved=6/6")

if __name__ == "__main__":
    main()
