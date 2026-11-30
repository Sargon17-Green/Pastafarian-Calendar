#!/usr/bin/env python3
"""Independent Stage12 exact integer vectors and strict native output audit."""
import sys
import csv
from pathlib import Path

F = -15055671
M = (1 << 127) - 1
DAYS = (F-1,F,F+1,F-500,F+500,-278522,0,1,F-M,F+M,F-(1<<255),F+(1<<255))
COEFF = ((3,5,7,11),(5,7,11,13),(7,11,13,17),(11,13,17,19),(13,17,19,23),(17,19,23,29),(19,23,29,31),(23,29,31,37),(29,31,37,41),(31,37,41,43),(37,41,43,47))
HEADER = ["c","t","i","back","previous","normative","seeded"]
OBS = ["c","t","i","back","actual"]
def save(x):
    return (x-1) % M + 1
def tag(x):
    return 2*(x-F)+1 if x >= F else 2*(F-x)
def stones():
    out = [(17,29,43,71,101)]
    for i in range(2,47):
        a,b,c,d,e = out[-1]
        out.append(tuple(map(save,(a*a+3*b+i,b*b+5*c+a,c*c+7*d+b,d*d+11*e+c,e*e+13*a+d))))
    return out
def vectors():
    stone = stones()
    for c in DAYS:
        for t in DAYS:
            a,b,d,s,q=tag(c),tag(t),abs(c-t)+1,tag(c)+tag(t),1 if t<c else 2 if t==c else 3
            hidden=[]
            for k, st in enumerate(stone[:7],1):
                x=save(a+(2*k+1)*b+(3*k+1)*d+(4*k+2)*s+(4*k+4)*q+sum(st))
                for r in range(7):
                    x=save(x*x+3*x+st[r%5]+r+1)
                hidden.append(x)
            if c==F and t==F:
                if hidden[:2] != [119390830530032782664128530203002080344,11877236279154673426874867061566696749]:
                    raise ValueError("canonical anchor mismatch")
            if hidden[0]==hidden[1]:
                raise ValueError("seed collision")
            # Seven-value sliding queue: no signed-index implementation shared with Pascal.
            queue=list(reversed(hidden))
            previous=0
            for i,st in enumerate(stone,1):
                prior=(queue[-1],queue[-3],queue[-7])
                for back,value in zip((1,3,7),prior):
                    yield [str(v) for v in (c,t,i,back,previous,value,hidden[1] if i==back else value)]
                x=save(i+sum(u*v for u,v in zip(st,(a,b,d,s,q)))+prior[0]+3*prior[1]+5*prior[2])
                for r,(aa,bb,cc,dd) in enumerate(COEFF):
                    x=save(x*x+aa*x+bb*prior[0]+cc*prior[1]+dd*prior[2]+st[r%5])
                queue=queue[1:]+[x]
                previous=x
            if c==F and t==F and previous!=141872771689426650819909896585756512282:
                raise ValueError("canonical final visible anchor mismatch")
def read(p):
    with open(p,encoding="utf-8",newline="") as f:
        return list(csv.reader(f,delimiter="\t"))
def generate(p):
    rows=list(vectors())
    if len(rows)!=19872 or sum(r[-1]!=r[-2] for r in rows)!=432:
        raise ValueError("unexpected corpus shape")
    with open(p,"w",encoding="utf-8",newline="") as f:
        w=csv.writer(f,delimiter="\t",lineterminator="\n")
        w.writerow(HEADER)
        w.writerows(rows)
def verify(expected, observed):
    rows=list(vectors())
    if read(expected)!=[HEADER]+rows:
        raise ValueError("expected corpus differs from independent regeneration")
    obs=read(observed)
    if not obs or obs[0]!=OBS or len(obs)!=len(rows)+1:
        raise ValueError("native TSV header/count")
    seen=set()
    red=match=0
    print("c\tt\ti\tback\tnormative\tactual\tclassification")
    for e,o in zip(rows,obs[1:]):
        key=tuple(e[:4])
        if len(o)!=5 or o[:4]!=e[:4] or key in seen or o[4]!=e[6]:
            raise ValueError(f"unexpected native row {e!r} {o!r}")
        seen.add(key)
        boundary=e[2]==e[3]
        differs=o[4]!=e[5]
        if boundary!=differs:
            raise ValueError("classification mismatch")
        red+=differs
        match+=not differs
        print("\t".join(e[:4]+[e[5],o[4],"SEEDED_RED" if differs else "MATCH"]))
    if (red,match)!=(432,19440):
        raise ValueError("wrong RED/MATCH counts")
    print("144 pairs; 432 SEEDED_RED; 19440 MATCH; 0 unexpected",file=sys.stderr)
if __name__=="__main__":
    if len(sys.argv)==3 and sys.argv[1]=="generate":
        generate(Path(sys.argv[2]))
    elif len(sys.argv)==4 and sys.argv[1]=="verify":
        verify(Path(sys.argv[2]),Path(sys.argv[3]))
    else:
        raise SystemExit(2)
