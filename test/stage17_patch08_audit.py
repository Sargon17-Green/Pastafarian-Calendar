#!/usr/bin/env python3
"""Незалежна перевірка етапу 17 від остачі й переходу до відліку від одиниці до факторіального подання."""
from __future__ import annotations
import math, sys
from pathlib import Path

MODULUS=2**127-1
FOUNDATION_DAY=-15055671
HIDDEN_COEFFICIENTS=((3,4,6,8),(5,7,10,12),(7,10,14,16),(9,13,18,20),(11,16,22,24),(13,19,26,28),(15,22,30,32))
HIDDEN_GRIND_STONES=(0,1,2,3,4,0,1)
VISIBLE_GRINDS=((3,5,7,11,0),(5,7,11,13,1),(7,11,13,17,2),(11,13,17,19,3),(13,17,19,23,4),(17,19,23,29,0),(19,23,29,31,1),(23,29,31,37,2),(29,31,37,41,3),(31,37,41,43,4),(37,41,43,47,0))
CASES={1:(FOUNDATION_DAY,FOUNDATION_DAY+1),2:(FOUNDATION_DAY+2,FOUNDATION_DAY-3),3:(FOUNDATION_DAY+12345,FOUNDATION_DAY+67890),4:(FOUNDATION_DAY,FOUNDATION_DAY)}

def save(x): return 1+((x-1)%MODULUS)
def day_count(d):
    if d==FOUNDATION_DAY: return 1
    if d>FOUNDATION_DAY: return 2*(d-FOUNDATION_DAY)+1
    return 2*(FOUNDATION_DAY-d)
def build_stones():
    rows=[(17,29,43,71,101)]
    for i in range(2,47):
        w,b,s,bi,r=rows[-1]
        rows.append((save(w*w+3*b+i),save(b*b+5*s+w),save(s*s+7*bi+b),save(bi*bi+11*r+s),save(r*r+13*w+bi)))
    return rows
def visible_drop(calc,target,stones):
    action=day_count(calc); target_count=day_count(target)
    distance=abs(target-calc)+1; connection=action+target_count
    direction=1 if target<calc else 2 if target==calc else 3
    hidden=[]
    for a,b,c,d in HIDDEN_COEFFICIENTS:
        row=stones[len(hidden)]
        value=save(action+a*target_count+b*distance+c*connection+d*direction+sum(row))
        for grind,stone_index in enumerate(HIDDEN_GRIND_STONES,1):
            old=value; value=save(old*old+3*old+row[stone_index]+grind)
        hidden.append(value)
    p1,p3,p7=hidden[0],hidden[2],hidden[6]
    first=stones[0]
    value=save(first[0]*action+first[1]*target_count+first[2]*distance+first[3]*connection+first[4]*direction+p1+3*p3+5*p7+1)
    for a,b,c,d,kind in VISIBLE_GRINDS:
        old=value; value=save(old*old+a*old+b*p1+c*p3+d*p7+first[kind])
    return value
def unrank0(rank0):
    if not 0<=rank0<720: raise ValueError("rank0 поза межами 0..719")
    remaining=[1,2,3,4,5,6]; order=[]
    for slots_left in range(6,0,-1):
        q,rank0=divmod(rank0,math.factorial(slots_left-1))
        order.append(remaining.pop(q))
    return order

def main():
    if len(sys.argv)!=2: raise SystemExit("Запускайте командою stage17_patch08_audit.py NATIVE_LOG")
    log=Path(sys.argv[1]).read_text(encoding="utf-8")
    drops={}; one_based={}; ranks={}; orders={}; results={}
    for line in log.splitlines():
        p=line.split("|")
        if p[0]=="STAGE_17_DROP" and len(p)==3: drops[int(p[1])]=int(p[2])
        elif p[0]=="STAGE_17_ONE_BASED" and len(p)==3: one_based[int(p[1])]=int(p[2])
        elif p[0]=="STAGE_17_LEGACY_RANK0" and len(p)==3: ranks[int(p[1])]=int(p[2])
        elif p[0]=="STAGE_17_ORDER" and len(p)==8: orders[int(p[1])]=[int(x) for x in p[2:]]
        elif p[0]=="STAGE_17_RESULT" and len(p)==4: results[int(p[1])]=(int(p[2]),int(p[3]))
    expected=set(CASES)
    if any(set(d)!=expected for d in (drops,one_based,ranks,orders,results)):
        raise SystemExit("Нативний вивід має містити рівно по чотири записи кожного типу")
    stones=build_stones()
    for case,(calc,target) in CASES.items():
        drop=drops[case]
        if drop!=visible_drop(calc,target,stones): raise SystemExit(f"Розбіжність краплі у випадку {case}")
        one=((drop-1)%720)+1
        rank0=one-1
        if one_based[case]!=one or ranks[case]!=rank0: raise SystemExit(f"Розбіжність послідовності рангів у випадку {case}")
        if not 1<=one<=720 or not 0<=rank0<=719: raise SystemExit(f"Розбіжність нормалізованого діапазону у випадку {case}")
        if orders[case]!=unrank0(rank0): raise SystemExit(f"Розбіжність перестановки у випадку {case}")
        if results[case]!=(1,0): raise SystemExit(f"Розбіжність ознак порядку у випадку {case}")
    print("STAGE_17_INDEPENDENT_AUDIT|normalized=4/4|orders=4/4")
    print("STAGE_17_DIFFERENTIAL_RESULT=PASS")
    return 0
if __name__=="__main__": raise SystemExit(main())
