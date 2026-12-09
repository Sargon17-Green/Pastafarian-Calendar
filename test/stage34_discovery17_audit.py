#!/usr/bin/env python3
"""Незалежний аудит дефекту порядку року 5000."""
import re
import sys
from pathlib import Path
from collections import defaultdict

M = 2**127 - 1

def require(ok, message):
    if not ok:
        raise SystemExit(message)

def main():
    raw, cases, order = [], {}, defaultdict(list)
    anchor = None
    lines = Path(sys.argv[1]).read_text().splitlines()
    marker = "STAGE_34_DISCOVERY17_EXPECTED_RED"
    require(lines.count(marker) == 1, "Неоднозначний маркер очікуваної помилки")
    split = lines.index(marker)
    tail = lines[split+1:]
    require(bool(tail) and re.fullmatch(
        r"test/stage34_discovery17_tests\.chpl:\d+: error: halt reached - STAGE_34_INTENTIONAL_RED", tail[0]),
        "Немає точного повідомлення навмисного halt")
    # Дозволено лише відомий службовий стек Chapel після навмисного halt.
    # Інші рядки, додаткові помилки або записи після маркера відхиляються.
    if len(tail) > 1:
        require(len(tail) == 8 and tail[1:3] == ["Stacktrace", ""] and
                all(re.fullmatch(r"halt\(\) at \$CHPL_HOME/modules/standard/Errors\.chpl:\d+", s)
                    for s in tail[3:5]) and
                re.fullmatch(r"main\(\) at test/stage34_discovery17_tests\.chpl:\d+", tail[5]) and
                tail[6:] == ["", "Disable full stacktrace by setting 'CHPL_RT_UNWIND=0'"],
                "Невідомий або неповний стек Chapel")
    for line in lines[:split]:
        tag, *fields = line.split("|")
        v = list(map(int, fields))
        if tag == "ANCHOR":
            require(anchor is None and len(v)==2 and v[0]==5000, "Невірний рік")
            anchor = v[1]
        elif tag == "RAW":
            require(len(v)==5 and v[0]==len(raw), "Сирий запис")
            raw.append(tuple(v[1:]))
        elif tag == "CASE":
            require(len(v)==8 and v[0] not in cases, "Запис маршруту")
            cases[v[0]] = v[1:]
        elif tag == "ORDER":
            require(len(v)==6 and v[1]==len(order[v[0]]), "Порядок запису")
            order[v[0]].append(tuple(v[2:]))
        else:
            raise SystemExit("Невідомий запис")
    require(anchor is not None and len(raw)==10, "Неповні докази")
    require(set(cases)==set(order)==set(range(1,7)), "Неповний набір маршрутів")
    length = lambda r: r[3]-r[2]
    valid = [r for r in raw if r[2]<anchor<=r[3] and r[1]-r[0]>=6 and 252<=length(r)<=5778]
    legacy = sorted(valid, key=length)
    normative = sorted(valid, key=lambda r:(length(r),r[2]))
    require([r[0] for r in legacy]==[-1,-2,-4,-3,-5], "Історичний порядок")
    require([r[0] for r in normative]==[-1,-4,-3,-2,-5], "Нормативний порядок")
    mismatch=controls=0
    for k, record in sorted(cases.items()):
        first, step, actual_rank, *selected = record
        require(1<=first<=M and step in (-1,1), "Потік")
        n=len(legacy)
        limit=M//n*n
        accepted=first if first<=limit else (1 if step==1 else limit)
        rank=(accepted-1)%n+1
        require(order[k]==legacy and actual_rank==rank and tuple(selected)==legacy[rank-1], "Історичний маршрут")
        if k<=5:
            require(first==k and step==1 and rank==k, "Спрямований ранг")
            if legacy[rank-1]!=normative[rank-1]:
                mismatch+=1
            else:
                controls+=1
        print(f"STAGE_34_CASE|{k}|rank={rank}|legacy_open={legacy[rank-1][0]}|normative_open={normative[rank-1][0]}")
    require((mismatch,controls)==(3,2), "Диференціал не підтверджено")
    print("STAGE_34_DIFFERENTIAL=PASS_EXPECTED_RED|cases=6|raw=10|ordered=30|mismatches=3|controls=2")

if __name__ == "__main__":
    main()
