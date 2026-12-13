#!/usr/bin/env python3
"""Незалежний еталон точної арифметики для Patch13. Код кандидата не імпортується."""
from pathlib import Path
import sys
from stage18_pours_audit import parse_rows
from stage22_discovery11_audit import expected_records

M = 2**127-1
N = 10
L = M//N*N

def wrap(x):
    return (x-1)%M+1

def reference(x, d, n):
    limit = M//n*n
    if x <= limit:
        y, count = x, 0
    elif d == 1:
        y, count = 1, M-x+1
    else:
        y, count = limit, x-limit
    return y, count, (y-1)%n+1

def main():
    lines = Path(sys.argv[1]).read_text(encoding="utf-8").splitlines()
    for marker in ("NATIVE_EXIT=0", "STAGE_27_PATCH13_GREEN=CONFIRMED"):
        if lines.count(marker) != 1:
            raise ValueError("Відсутній або повторений маркер "+marker)
    if any("STAGE_27_UNEXPECTED_FAILURE" in line for line in lines):
        raise ValueError("Помилка нативної перевірки")
    _, _, _, _, successors, bowls, _, _, _ = expected_records()
    natural = {}
    for c in range(1,7):
        for q in range(1,7):
            nxt = successors[c,q][0]
            x = wrap((bowls[c,q][0]+182)**2+179*bowls[c,nxt][0]+1)
            d = 1 if wrap((x+195)**2+193*x+197*bowls[c,6][0])%2 else -1
            natural[c,q] = (x,d,(x-1)%N+1,*reference(x,d,N))
    tails = {(d,k):(L+k,(L+k-1)%N+1,*reference(L+k,d,N))
             for d in (1,-1) for k in range(8)}
    domains = {(i,d):(n,M,*reference(M,d,n))
               for i,n in enumerate((1,M,M-1,2),1) for d in (1,-1)}
    assert sum(row[1]==1 for row in natural.values())==15
    assert all(row[4]==0 and row[2]==row[5] for row in natural.values())
    assert sum(row[1]!=row[4] for row in tails.values())==13
    assert sum(row[3]>0 for row in tails.values())==14
    for tag, expected, width in (("NATURAL",natural,6),("TAIL",tails,5),("DOMAIN",domains,5)):
        if parse_rows(lines,"STAGE_27_"+tag,2,width)!=expected:
            raise ValueError(tag+" — розбіжність порівняння")
    print("STAGE_27_DIFFERENTIAL_RESULT=PASS")
    print("STAGE_27_ORACLE|natural=36/36|tail=16/16|domains=8/8|scar=13/3|rejected=14|positive=15|negative=21")

if __name__ == "__main__":
    main()
