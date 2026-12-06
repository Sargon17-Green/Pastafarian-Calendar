#!/usr/bin/env python3
"""Independent exact oracle: no candidate code or outputs used to derive expectations."""
import csv
import pathlib
import sys

M = (1 << 127) - 1
Ns = (1, 2, 3, 5, M-1, M)
def expected():
    for n in Ns:
        q, r = divmod(M, n)
        limit = q*n
        for x in sorted(v for v in {1, limit-1, limit, limit+1, M} if 1 <= v <= M):
            for step in (-1, 1):
                y, offset = x, 0
                while y > limit:
                    y += step
                    if y == 0:
                        y = M
                    elif y == M+1:
                        y = 1
                    offset += 1
                    assert offset <= 10
                legacy = x - n*((x-1)//n)
                normative = y - n*((y-1)//n)
                yield (n,x,step), (x,legacy,1), (y,normative,offset,q,r)

def main():
    out = pathlib.Path(sys.argv[1])
    expected_rows = {key:(old,new) for key,old,new in expected()}
    actual = {}
    with (out/'discovery13_actual.csv').open(newline='') as f:
        for row in csv.DictReader(f):
            key = tuple(int(row[k]) for k in ('n','x','step'))
            assert key not in actual
            actual[key] = tuple(int(row[k]) for k in ('first_used','selected_id','ring_reads'))
    assert actual.keys() == expected_rows.keys()
    red = rejected = 0
    with (out/'discovery13_comparison.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(('n','x','step','legacy','accepted_x','normative','offset','q','r','semantic_red'))
        for key,(old,new) in sorted(expected_rows.items()):
            assert actual[key] == old, (key,actual[key],old)
            y,correct,offset,q,r = new
            mismatch = actual[key][1] != correct
            red += mismatch
            rejected += offset > 0
            w.writerow((*key,actual[key][1],y,correct,offset,q,r,int(mismatch)))
    assert len(actual)==46 and red==6 and rejected==10
    # Exact bucket multiplicities across the entire ring, not a statistical sample.
    with (out/'discovery13_bias_counts.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(('n','q','r','heavy_buckets','heavy_count','light_buckets','light_count'))
        for n in Ns:
            q,r=divmod(M,n)
            assert r*(q+1)+(n-r)*q==M
            w.writerow((n,q,r,r,q+1,n-r,q))
    print(f'DISCOVERY13_CASES={len(actual)} RED={red} REJECTION_REQUIRED={rejected}')
    print('DISCOVERY13_INDEPENDENT_PYTHON_AUDIT=PASS')
if __name__=='__main__':
    main()
