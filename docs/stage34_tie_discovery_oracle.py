"""Independent exact-integer oracle for Stage34; no production algorithm imports."""
from itertools import groupby
from pathlib import Path
import sys

F = -15055671
def gaps(f, k):
    return {1: 420, 2: 42 if k % 2 == 0 else 963,
            3: 300 if k % 2 == 0 else 420, 4: 963}[f]

def expected(f, off):
    g = {0: F}
    for k in range(1, 151):
        g[k] = g[k-1] + gaps(f, k)
    for k in range(-1, -151, -1):
        g[k] = g[k+1] - gaps(f, k+1)
    c = F + off
    # Exhaustive Cartesian enumeration rather than the DUT's bounded scanning.
    pairs = [(i,j,g[i],g[j]) for i in range(-150,151)
             for j in range(i+6,151)
             if g[i] < c <= g[j] and 252 <= g[j]-g[i] <= 5778]
    key = lambda p: (p[3]-p[2],p[2])
    return sorted(pairs,key=key)

def length(p):
    return p[3]-p[2]

def inspect(f, off, actual):
    want = expected(f, off)
    runs = [list(run) for _,run in groupby(want,key=length)]
    ties = [run for run in runs if len(run)>1]
    # Positive sensitivity control: reverse an equal-length run in a MODEL
    # list. This is not a historical defect or a DUT execution.
    assert ties, (f,off,"no tie witness")
    mutated = [p for run in runs for p in (list(reversed(run)) if len(run)>1 else run)]
    assert mutated != want
    assert sorted(mutated,key=lambda p:(length(p),p[2])) == want
    assert sorted(mutated,key=length) == mutated
    assert len(set(want)) == len(want)
    assert len(actual)==len(want) and set(actual)==set(want), (f,off,"candidate set")
    assert [length(p) for p in actual]==sorted(map(length,actual)), (f,off,"length order")
    diff = sum(a!=b for a,b in zip(actual,want))
    print("CASE",f,off,len(want),len(ties),sum(map(len,ties)),diff,sep="\t")
    return len(want),len(ties),diff

def main():
    cases = [(f,o) for f in range(1,5) for o in (-1,0,1)]
    if len(sys.argv)==2 and sys.argv[1]=="--model-only":
        totals=[inspect(f,o,expected(f,o)) for f,o in cases]
        print("MODEL_ONLY",len(cases),*(sum(x[i] for x in totals) for i in range(3)),sep="\t")
        return
    if len(sys.argv)!=2:
        raise SystemExit("usage: oracle.py actual.tsv | --model-only")
    summaries, rows = {}, {}
    for line in Path(sys.argv[1]).read_text(encoding="utf-8",errors="strict").splitlines():
        tag,*values=line.split("\t")
        nums=list(map(int,values)); k=tuple(nums[:2])
        assert k in cases
        if tag=="S":
            assert len(nums)==6 and k not in summaries
            summaries[k]=tuple(nums[2:]); rows[k]=[]
        elif tag=="P":
            assert len(nums)==7 and k in rows and nums[2]==len(rows[k])+1
            rows[k].append(tuple(nums[3:]))
        else: raise AssertionError(tag)
    assert set(summaries)==set(rows)==set(cases)
    totals=[]
    for f,o in cases:
        actual=rows[f,o]; count,rank,i,j=summaries[f,o]
        assert count==len(actual) and 1<=rank<=count
        assert actual[rank-1][:2]==(i,j)
        totals.append(inspect(f,o,actual))
    print("NATIVE_DISCOVERY",len(cases),*(sum(x[i] for x in totals) for i in range(3)),sep="\t")
    print("OBSERVED_DIVERGENCE" if any(x[2] for x in totals) else "NO_DUT_DIVERGENCE")
    print("NOT_STAGE34_ACCEPTANCE; NO_HISTORICAL_RED_CLAIM")
if __name__=="__main__":
    main()
