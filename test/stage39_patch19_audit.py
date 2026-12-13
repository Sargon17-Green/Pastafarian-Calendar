#!/usr/bin/env python3
"""Незалежний перерахунок історичного та виправленого кешів."""
import hashlib
import sys
from pathlib import Path

SHA = "77e7f30861a365317c36392767ed06feeef8e6b510441816750ffebda7711f30"
ORDER = [("X","A"),("X","A"),("X","B"),("X","C"),("X","D"),("X","D"),
         ("Y","B"),("Y","A"),("Y","B")]
MARKER = "STAGE_39_PATCH19_GREEN"
def check(condition,message):
    if not condition:
        raise ValueError(message)
def row(*parts):
    return "|".join(map(str,parts))
def expected(snapshot):
    check(hashlib.sha256(snapshot).hexdigest()==SHA,"Еталон змінено")
    values = {}
    rows = []
    for name,line in zip("ABCD",snapshot.decode().splitlines(),strict=True):
        parts = line.split("|")
        check(parts[:2]==["ORACLE",name] and len(parts)==8,"Некоректний еталон")
        values[name] = tuple(map(int,parts[2:]))
        rows.extend([line,line.replace("ORACLE|","ACTUAL|",1)])
    old,new = {},{}
    oldwrong=hitcount=replaced=cold=0
    for n,(bucket,name) in enumerate(ORDER,1):
        want=values[name]
        key=(bucket,want[1])
        oldhit=key in old
        prior=old.setdefault(key,want)
        bad=prior!=want
        oldwrong+=bad
        rows.append(row("LEGACY",n,bucket,name,int(oldhit),*prior,int(bad)))
        seen=new.get(key)
        flags=(0,0,0) if seen is None else (
            int(seen[0]!=want[0]),
            int((seen[2],seen[4])!=(want[2],want[4])),
            int((seen[3],seen[5])!=(want[3],want[5])))
        hit=seen is not None and not any(flags)
        hitcount+=hit
        cold+=seen is None
        replaced+=seen is not None and any(flags)
        new[key]=want
        rows.append(row("PATCH",n,bucket,name,int(hit),*flags,*want))
    check((oldwrong,cold,hitcount,replaced)==(3,3,2,4),"Некоректна модель")
    a=values["A"]
    for n,(pos,delta,flags) in enumerate([
        (0,1,(1,0,0)),(2,-1,(0,1,0)),(4,-1,(0,1,0)),(3,1,(0,0,1)),
        (5,1,(0,0,1)),(0,2**200,(1,0,0)),(0,-2**200,(1,0,0))],1):
        modified=list(a);modified[pos]+=delta
        rows.append(row("PROBE",n,*flags,*modified,1,1))
    return rows+[MARKER]
def audit(snapshot,actual):
    check(actual==expected(snapshot),"Неповний або неправильний нативний журнал")
def selftest(snapshot):
    good=expected(snapshot);audit(snapshot,good)
    muts=[good[:-1],good+["EXTRA"]]
    for i in (1,8,9,13,19,26,30):
        altered=good.copy();altered[i]+="|BAD";muts.append(altered)
    rejected=0
    for m in muts:
        try:audit(snapshot,m)
        except ValueError:rejected+=1
    check(rejected==len(muts)==9,"Не відхилено пошкодження")
    print("STAGE_39_PATCH19_AUDITOR_SELFTEST=PASS|rejected=9")
if __name__=="__main__":
    snapshot=Path(sys.argv[1]).read_bytes()
    if sys.argv[2]=="--self-test":selftest(snapshot)
    else:
        audit(snapshot,Path(sys.argv[2]).read_text().splitlines())
        print("STAGE_39_PATCH19_DIFFERENTIAL=PASS|baselines=4|legacy_wrong=3|patched_wrong=0|cold=3|hits=2|replacements=4|probes=7")
