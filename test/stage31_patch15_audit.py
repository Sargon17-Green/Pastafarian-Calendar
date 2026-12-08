#!/usr/bin/env python3
"""Незалежна перевірка знакового запиту та історичного дефекту."""
from pathlib import Path
import sys
from stage30_discovery15_audit import oracle, make_stones, F, M

def main():
    lines = Path(sys.argv[1]).read_text(encoding="utf-8").splitlines()
    for marker in ("STAGE_31_PATCH15_GREEN", "NATIVE_EXIT=0",
                   f"STAGE_31_ANCHOR|{F}|false|0"):
        if lines.count(marker) != 1:
            raise ValueError("Відсутня або неоднозначна ознака: "+marker)
    got = {}
    for line in lines:
        if line.startswith("STAGE_31_ROW|"):
            vals = tuple(map(int, line.split("|")[1:]))
            if len(vals) != 8 or vals[0] in got:
                raise ValueError("Некоректний або повторений рядок")
            got[vals[0]] = vals[1:]
    stones = make_stones()
    want = {}
    red = controls = gap_red = 0
    for m in (1, 2, 5781, M):
        legacy = oracle(F+m, stones)
        for step in (-m, m):
            correct = oracle(F+step, stones)
            want[step] = correct
            if not 42 <= correct[-1] <= 963:
                raise ValueError("Проміжок поза межами")
            if step < 0:
                if legacy[0]-correct[0] != 2*m:
                    raise ValueError("Історичний дефект втрачено")
                red += 1
                gap_red += legacy[-1] != correct[-1]
            else:
                if legacy != correct:
                    raise ValueError("Додатний контроль не збігається")
                controls += 1
            print("STAGE_31_ORACLE|",step,"|",legacy[0],"|",correct[0],"|",legacy[-1],"|",correct[-1],sep="")
    if got != want or (red, controls, gap_red) != (4, 4, 4):
        raise ValueError("Розбіжність незалежного диференціалу")
    print(f"STAGE_31_COVERAGE|negative={red}|positive={controls}|gap_mismatch={gap_red}|anchor=1")
    print("STAGE_31_DIFFERENTIAL_RESULT=PASS")

if __name__ == "__main__":
    main()
