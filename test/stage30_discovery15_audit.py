#!/usr/bin/env python3
"""Незалежний диференціал маршруту воріт, включно з повним соусом."""
from pathlib import Path
import sys
from stage22_discovery11_audit import expected_case, make_stones

M = 2**127-1
F = -15055671
N = 922

def ring(x):
    return (x-1) % M + 1

def oracle(q, stones):
    _, _, _, successors, bowls, _, _ = expected_case(F, q, stones)
    nxt = successors[(1,)][0]
    first = ring((bowls[1]+182)**2 + 179*bowls[nxt] + 1)
    direction = 1 if ring((first+195)**2+193*first+197*bowls[6]) % 2 else -1
    limit = M-M%N
    accepted = first
    rejected = 0
    while accepted > limit:
        accepted = ring(accepted+direction)
        rejected += 1
        if rejected > M%N:
            raise ValueError("Перевищено довжину відхиленого хвоста")
    rank = (accepted-1)%N+1
    return (q, first, direction, accepted, rejected, rank, 41+rank)

def main():
    lines = Path(sys.argv[1]).read_text(encoding="utf-8").splitlines()
    for marker in ("STAGE_30_DISCOVERY15_EXPECTED_RED", "NATIVE_EXIT=1_EXPECTED",
                   f"STAGE_30_ANCHOR|{F}|false|0"):
        if lines.count(marker) != 1:
            raise ValueError("Відсутня або неоднозначна ознака: "+marker)
    stones = make_stones()
    got = {}
    for line in lines:
        if line.startswith("STAGE_30_ROW|"):
            vals = tuple(map(int, line.split("|")[1:]))
            if len(vals) != 8 or vals[0] in got:
                raise ValueError("Некоректний або повторений рядок")
            got[vals[0]] = vals[1:]
    want = {}
    red = controls = gap_red = 0
    for m in (1,2,5781,M):
        legacy = oracle(F+m, stones)
        for step in (-m,m):
            want[step] = legacy
            correct = oracle(F+step, stones)
            if step < 0:
                if legacy[0]-correct[0] != 2*m:
                    raise ValueError("Некоректна розбіжність дня запиту")
                red += 1
                gap_red += legacy[-1] != correct[-1]
            else:
                if legacy != correct:
                    raise ValueError("Пошкоджено додатний маршрут")
                controls += 1
            print("STAGE_30_ORACLE|",step,"|",legacy[0],"|",correct[0],"|",legacy[-1],"|",correct[-1],sep="")
    if got != want or (red,controls) != (4,4):
        raise ValueError("Розбіжність незалежного диференціалу")
    if gap_red == 0:
        raise ValueError("Немає свідка помилкового проміжку")
    print(f"STAGE_30_COVERAGE|negative={red}|positive={controls}|gap_mismatch={gap_red}|anchor=1")
    print("STAGE_30_DIFFERENTIAL_RESULT=PASS_EXPECTED_RED")

if __name__ == "__main__":
    main()
