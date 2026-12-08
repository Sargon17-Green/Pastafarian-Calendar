#!/usr/bin/env python3
"""Незалежний розрахунок очікуваних потоків та широкого вибору."""
from pathlib import Path
import sys
from stage22_discovery11_audit import expected_records

M = 2**127 - 1

def ring(x):
    return 1 + (x-1) % M

def expected(first, step, n, direct=False):
    k, space = 1, M
    while space < n:
        k += 1
        space *= M
    w = first if direct else 1 + sum((ring(first+step*j)-1)*M**j for j in range(k))
    limit = space - space % n
    if w <= limit:
        accepted, rejected = w, 0
    elif step == 1:
        accepted, rejected = 1, space-w+1
    else:
        accepted, rejected = limit, w-limit
    return (0 if direct else k, space, w, limit, accepted, rejected, (accepted-1)%n+1)

def main():
    lines = Path(sys.argv[1]).read_text(encoding="utf-8").splitlines()
    if lines.count("STAGE_29_PATCH14_GREEN") != 1:
        raise ValueError("Відсутня однозначна ознака завершення")
    _, _, _, _, successors, bowls, _, _, _ = expected_records()
    want = {}
    for c in range(1,7):
        for q in range(1,7):
            nxt = successors[c,q][0]
            first = ring((bowls[c,q][0]+182)**2+179*bowls[c,nxt][0]+1)
            d = ring((first+195)**2+193*first+197*bowls[c,6][0])
            step = 1 if d%2 else -1
            for i,n in enumerate((10,M+1,M*M+1),1):
                want["natural",c,3*(q-1)+i,step] = (n,first)+expected(first,step,n)
    for i,n in enumerate((M+1,M*M//2+1),1):
        space=M*M
        limit=space-space%n
        for j,w in enumerate((1,limit-1,limit,limit+1,space),1):
            for step in (-1,1):
                want["edge",i,j,step]=(n,w)+expected(w,step,n,True)
    got={}
    for line in lines:
        if not line.startswith("STAGE_29_ROW|"):
            continue
        p=line.split("|")
        if len(p)!=14:
            raise ValueError("Некоректний рядок")
        key=p[1],int(p[2]),int(p[3]),int(p[6])
        if key in got:
            raise ValueError("Дублікат")
        got[key]=tuple(map(int,p[4:6]+p[7:]))
    if got != want:
        raise ValueError("Розбіжність точних рядків: "+repr(next((k for k in want if got.get(k)!=want[k]),None)))
    if len(got)!=128:
        raise ValueError("Неповне покриття")
    print("STAGE_29_DIFFERENTIAL_RESULT=PASS")
    print("natural=108/108; edge=20/20")

if __name__=="__main__":
    main()
