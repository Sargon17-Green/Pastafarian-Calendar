#!/usr/bin/env python3
"""Незалежний арифметичний еталон із прийнятим у цій гілці відновленням вхідних даних Stage19."""
from pathlib import Path
import sys
from stage18_discovery09_audit import independent_visible_drop, make_stones, save
from stage18_pours_audit import POUR_CASES, ORDERS, initial_bowls, parse_rows

def expected_records():
    inputs, rows = {}, {}
    stones = make_stones()
    for case, (c, t) in POUR_CASES.items():
        drop = independent_visible_drop(c, t, stones)
        rank = (drop - 1) % 720
        order = ORDERS[rank]
        old = dict(enumerate(initial_bowls(c, t), 1))
        working = old.copy()
        pours = [save(drop**2 + stones[0][p]*old[order[p]] + (3,5,7)[p])
                 if p < 3 else 0 for p in range(6)]
        factors = [stones[0][p] for p in (0,1,2,3,4,0)]
        inputs[(case,)] = (c,t,drop,rank)
        for p, bowl in enumerate(order):
            prev_id, next_id = order[(p-1)%6], order[(p+1)%6]
            def value(state):
                total = state[bowl] + 2*state[prev_id] + 3*state[next_id] + pours[p] + drop + factors[p]
                return save(total**2 + 5*state[prev_id]*state[next_id] + p+1)
            snapshot = value(old)
            working[bowl] = value(working)
            rows[(case,p+1)] = (bowl,old[bowl],pours[p],working[bowl],snapshot)
    return inputs, rows

def main():
    inputs, rows = expected_records()
    required = sum(row[-1] != row[-2] for (_,p),row in rows.items() if p in (2,3,6))
    other = sum(row[-1] != row[-2] for (_,p),row in rows.items() if p in (4,5))
    controls = sum(row[-1] == row[-2] for (_,p),row in rows.items() if p == 1)
    if (len(inputs),len(rows),required,other,controls) != (6,36,18,12,6):
        raise ValueError("Неочікуване покриття за незалежним прогнозом")
    if len(sys.argv) == 2:
        lines = Path(sys.argv[1]).read_text(encoding="utf-8").splitlines()
        for marker in ("NATIVE_EXIT=1","STAGE_20_DISCOVERY10_EXPECTED_RED=CONFIRMED"):
            if lines.count(marker) != 1:
                raise ValueError(f"Відсутній або повторений маркер {marker}")
        if parse_rows(lines,"STAGE_20_INPUT",1,4) != inputs:
            raise ValueError("Розбіжність переданих зі Stage19 даних")
        if parse_rows(lines,"STAGE_20_BOWL",2,5) != rows:
            raise ValueError("Розбіжність значення чаші на Stage20")
        print("STAGE_20_DIFFERENTIAL_RESULT=PASS_EXPECTED_RED")
    elif len(sys.argv) == 1:
        print("PREDICTION_ONLY; NATIVE_NOT_RUN")
    else:
        raise SystemExit("Запускайте командою stage20_discovery10_audit.py [NATIVE_LOG]")
    print(f"STAGE_20_COVERAGE|controls={controls}/6|required_red={required}/18|additional_red={other}/12")

if __name__ == "__main__":
    main()
