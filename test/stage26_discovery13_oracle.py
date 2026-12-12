#!/usr/bin/env python3
"""Independent integer oracle for Discovery13. No production correction is implemented."""
import collections
import json
import pathlib
import sys

M = 2**127 - 1


def cases():
    for m in range(1, 21):
        for n in range(1, m + 1):
            for x in range(1, m + 1):
                for step in (-1, 1):
                    yield m, n, x, step
    for n in sorted({1, 2, 3, 6, 7, 10, M//2, M//2+1, M-1, M}):
        limit = (M//n)*n
        xs = {1, n, M, M-1, limit, limit-1, limit+1, limit+2}
        for x in sorted(v for v in xs if 1 <= v <= M):
            for step in (-1, 1):
                yield M, n, x, step


def expected(m, n, x, step):
    # Independently derive the raw residue with integer division.
    raw = x - ((x-1)//n)*n
    limit = (m//n)*n
    if x <= limit:
        return raw, raw, 0
    # Closed-form consequence of the specified ring, not an implementation of Patch13.
    if step == 1:
        return raw, 1, m-x+1
    return raw, n, x-limit


def audit(lines):
    vectors = list(cases())
    if len(lines) != len(vectors)+1 or lines[-1] != f'END {len(vectors)}':
        raise ValueError('wrong cardinality/completion marker')
    counters = collections.Counter()
    hist = collections.defaultdict(collections.Counter)
    for vector, line in zip(vectors, lines[:-1], strict=True):
        m,n,x,step = vector
        actual = tuple(map(int,line.split()))
        raw, reference, offsets = expected(*vector)
        if actual != (*vector,raw):
            raise ValueError(f'raw mismatch: {vector}: {actual}')
        label = 'real' if m == M else 'small'
        counters[label+'_rows'] += 1
        counters[label+'_divergences'] += raw != reference
        counters[label+'_rejected_starts'] += offsets != 0
        if label == 'small':
            # Independent exhaustive step-by-step oracle validates closed form.
            y=x
            count=0
            while y > (m//n)*n:
                y = 1 if step == 1 and y == m else m if step == -1 and y == 1 else y+step
                count+=1
                if count > m:
                    raise ValueError('ring did not reach accepted interval')
            if (count,y-((y-1)//n)*n)!=(offsets,reference):
                raise ValueError('reference cross-check failed')
            if step == 1:
                hist[m,n][raw] += 1
    for (m,n), distribution in hist.items():
        q,r=divmod(m,n)
        target={i:q+(i<=r) for i in range(1,n+1)}
        if distribution != target:
            raise ValueError('legacy histogram mismatch')
        counters['histograms']+=1
        counters['biased_histograms']+=r!=0
    if not counters['small_divergences'] or not counters['real_divergences']:
        raise ValueError('no observed expected-red divergences')
    return dict(counters)


def main():
    mode=sys.argv[1]
    if mode=='fixtures':
        for v in cases():
            print(*v)
    elif mode=='audit':
        lines=pathlib.Path(sys.argv[2]).read_text().splitlines()
        report=audit(lines)
        # Negative controls must fail independently.
        mutations=[lines[:-1], [lines[0].rsplit(' ',1)[0]+' 0',*lines[1:]], [*lines[1:2],lines[0],*lines[2:]]]
        for bad in mutations:
            try:
                audit(bad)
            except ValueError:
                pass
            else:
                raise ValueError('corruption was accepted')
        report['corrupt_stream_rejections']=len(mutations)
        report['status']='EXPECTED_RED_OBSERVED_LOCAL_DISCOVERY_ONLY'
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        raise ValueError('unknown mode')

if __name__=='__main__':
    main()
