#!/usr/bin/env python3
"""Independent closed-form oracle; never imports candidate or derives cases from output."""
import csv
import pathlib
import sys
M = 2**127-1
def keys():
    result=set()
    for n in (1,2,3,5,7,M-1,M):
        limit=M-M%n
        result.update((n,x,s) for x in (1,limit-1,limit,limit+1,M) if 1<=x<=M for s in (-1,1))
    n=(M+1)//2
    result.update((n,x,s) for x in (1,n-1,n) for s in (-1,1))
    for d in (1,2,3,17):
        result.add((n,n+d,-1))
        result.add((n,M-d+1,1))
    return result
def expected(n,x,s):
    limit=M-M%n
    if x<=limit: y,off=x,0
    elif s<0: y,off=limit,x-limit
    else: y,off=1,M-x+1
    return y, y-n*((y-1)//n),off+1,x,x-n*((x-1)//n),1
def main():
    out=pathlib.Path(sys.argv[1])
    seen=set()
    rejected=red=maxreads=0
    with (out/'patch13_actual.csv').open(newline='') as f:
        for row in csv.DictReader(f):
            key=tuple(int(row[k]) for k in ('n','x','step'))
            assert key not in seen
            seen.add(key)
            actual=tuple(int(row[k]) for k in ('accepted_x','selected_id','ring_reads','legacy_x','legacy_id','legacy_reads'))
            assert actual==expected(*key),(key,actual,expected(*key))
            rejected+=actual[2]>1
            red+=actual[1]!=actual[4]
            maxreads=max(maxreads,actual[2])
    assert seen==keys() and len(seen)==68
    assert (rejected,red,maxreads)==(20,15,18)
    print(f'PATCH13_CASES={len(seen)} REJECTION_REQUIRED={rejected} LEGACY_ID_RED={red} MAX_READS={maxreads}')
    print('PATCH13_INDEPENDENT_PYTHON_AUDIT=PASS')
if __name__=='__main__':
    main()
