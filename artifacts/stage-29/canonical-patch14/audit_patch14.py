"""Branch-local independent integer Horner oracle, Stage29 PATCH14."""
import csv, sys
from pathlib import Path
M = (1 << 127) - 1
NS = (1,M-1,M,M+1,M+2,M*M-1,M*M,M*M+1,M**3+1)
XS = (1,2,M-1,M)
EXTRA = M*M//2+1
KEYS = {(n,x,s) for n in NS for x in XS for s in (-1,1)} | {(EXTRA,M,-1),(EXTRA,M-1,1)}
FIELDS = ('places','space','initial_wide','accepted_x','selected_id','digit_reads','advances','short_ring_reads')
def reference(n,x,s):
    p, size = 1, M
    while size < n:
        size *= M
        p += 1
    w = 0
    for j in reversed(range(p)):
        w = w*M + (x-1+s*j)%M
    w += 1
    limit = size - size%n
    a = w if w<=limit else (limit if s<0 else 1)
    k = ((a-w)*s)%size
    assert 1<=a<=limit
    ident = (a-1)%n+1
    return (p,size,w,a,ident,None,None,k+1) if n<=M else (p,size,w,a,ident,p,k,None)
def main():
    sys.set_int_max_str_digits(0)
    assert len(str(M**3428))==131056 and len(str(M**3429))==131094
    root = Path(sys.argv[1])
    seen=set()
    wide_reject=set()
    with (root/'patch14_actual.csv').open(newline='') as inp, (root/'patch14_expected.csv').open('w',newline='') as out:
        writer=csv.writer(out)
        writer.writerow(('n','x','step',*FIELDS))
        for row in csv.DictReader(inp):
            key=tuple(int(row[k]) for k in ('n','x','step'))
            assert key in KEYS and key not in seen,key
            seen.add(key)
            exp=reference(*key)
            got=tuple(int(row[k]) if row[k] else None for k in FIELDS)
            assert got==exp,(key,got,exp)
            if exp[6]: wide_reject.add(key[2])
            writer.writerow((*key,*exp))
    assert seen==KEYS and len(seen)==74 and wide_reject=={-1,1}
    assert reference(EXTRA,M-1,1)[6]==2 and reference(EXTRA,M,-1)[6]>M
    print('PATCH14_CASES=74 SHORT=24 WIDE=50 BOTH_WIDE_REJECTION_DIRECTIONS=PASS')
    print('PATCH14_INDEPENDENT_PYTHON_AUDIT=PASS')
if __name__=='__main__':
    main()
