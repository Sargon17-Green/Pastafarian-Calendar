#!/usr/bin/env python3
"""Незалежна цілочислова перевірка ізольованого селектора Discovery13."""
from pathlib import Path
import sys
from stage18_pours_audit import parse_rows
from stage22_discovery11_audit import expected_records

M = 2**127 - 1
N = 10
LIMIT = M // N * N

def save(x):
    return (x-1) % M + 1

def rejected_pick(first, step):
    x = first
    count = 0
    while x > LIMIT:
        x = (x-1+step) % M + 1
        count += 1
        if count > 7:
            raise ValueError("Неочікувана довжина хвоста")
    return (x-1) % N + 1, count

def main():
    lines = Path(sys.argv[1]).read_text(encoding="utf-8").splitlines()
    for marker in ("NATIVE_EXIT=1", "STAGE_26_DISCOVERY13_EXPECTED_RED=CONFIRMED",
                   "STAGE_26_COVERAGE|natural=36/36|positive=15|negative=21|tail=16/16|mismatch=13/16|controls=3/16"):
        if lines.count(marker) != 1:
            raise ValueError("Відсутній або повторений маркер " + marker)
    if any("STAGE_26_UNEXPECTED_FAILURE" in line for line in lines):
        raise ValueError("Неочікувана помилка нативної перевірки")
    _, _, _, _, successors, bowls, _, _, _ = expected_records()
    natural = {}
    for case in range(1, 7):
        for q in range(1, 7):
            nxt = successors[(case, q)][0]
            first = save((bowls[(case,q)][0]+182)**2 + 179*bowls[(case,nxt)][0]+1)
            direction = save((first+195)**2 + 193*first + 197*bowls[(case,6)][0])
            step = 1 if direction % 2 else -1
            legacy = (first-1) % N + 1
            assert rejected_pick(first, step) == (legacy, 0)
            natural[(case,q)] = (first,step,legacy)
    tails = {}
    for step in (1,-1):
        for k in range(8):
            first = LIMIT+k
            legacy = (first-1) % N + 1
            corrected, count = rejected_pick(first, step)
            assert count == (0 if k == 0 else 8-k if step == 1 else k)
            tails[(step,k)] = (first,legacy,corrected)
    assert sum(a != b for _,a,b in tails.values()) == 13
    assert sum(s == 1 for _,s,_ in natural.values()) == 15
    if parse_rows(lines, "STAGE_26_NATURAL", 2, 3) != natural:
        raise ValueError("Розбіжність природного потоку")
    if parse_rows(lines, "STAGE_26_TAIL", 2, 3) != tails:
        raise ValueError("Розбіжність хвоста")
    assert M % N == 7
    print("STAGE_26_DIFFERENTIAL_RESULT=PASS_EXPECTED_RED")
    print("STAGE_26_ORACLE|natural=36/36|tail=16/16|mismatch=13|controls=3|rejected=14|positive=15|negative=21")

if __name__ == "__main__":
    main()
