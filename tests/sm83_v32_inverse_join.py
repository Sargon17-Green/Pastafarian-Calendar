# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ምርመራ ዘምሕባር በክልኤ ወገን በብዜተ ክልኤ ብዙኃተ ክፍል።"""
import json
import sys
from hashlib import sha256
from itertools import accumulate
from math import comb
from pathlib import Path

from sm83_v32_crt_sweep import PROJECT, cases, check, powers
from sm83_v32_hierarchy_tiny import event_count
from sm83_v32_share_tiny import cases as tiny_cases


def tables(n, p):
    check(n < p, 'E_FACTOR')
    f = list(accumulate(range(1, n+1), lambda a, b: a*b % p, initial=1))
    g = [pow(t, -1, p) for t in f]
    return f, g


def frontier(s, v, p, f, g):
    y = s
    previous = [1]
    cells = 0
    for t in v:
        # ድምር እስከ d ይተርፍ እምድኅረ ፍጻሜ ዘቀዳሚ መስመር።
        pref = 0
        row = []
        for d in range(y+1):
            if d < len(previous):
                pref = (pref+previous[d]) % p
            x = y-d
            row.append(pref*f[x+t-1]*g[t-1]*g[x] % p)
        cells += len(row)
        previous, y = row, y+t
    return previous, y, cells


def convolution(a, b, p, direct):
    # መጠነ ነፍስ ወከፍ ክፍል ይዐቢ እምብዝኃተ ድምር ዘክልኤቱ ወገን።
    bound = min(len(a), len(b))*(p-1)**2
    size = (bound.bit_length()+7)//8
    check(bound < 1 << (8*size), 'E_CARRY')

    def pack(v):
        return int.from_bytes(b''.join(t.to_bytes(size, 'little') for t in v), 'little')

    n = len(a)+len(b)-1
    raw = (pack(a)*pack(b)).to_bytes(n*size, 'little')
    terms = [int.from_bytes(raw[i:i+size], 'little') for i in range(0, len(raw), size)]
    check(max(terms) <= bound, 'E_WIDTH')
    if direct:
        exact = [0]*n
        for i, x in enumerate(a):
            for j, y in enumerate(b):
                exact[i+j] += x*y
        check(terms == exact, 'E_CONVOLUTION')
    return terms, size


def join(s, v, cut, p, f, g, direct=False):
    a, y, left = frontier(s, v[:cut], p, f, g)
    b, z, right = frontier(0, v[cut:][::-1], p, f, g)
    check(y+z == len(f)-1 and len(a) == y-v[cut-1]+1 and len(b) == z-v[cut]+1, 'E_CUT')
    x = [u*g[y-i] % p for i, u in enumerate(a)]
    w = [u*g[z-i] % p for i, u in enumerate(b)]
    c, width = convolution(x, w, p, direct)
    r = sum(t*f[y+z-i] for i, t in enumerate(c)) % p
    if direct:
        check(r == sum(u*t*comb(y+z-i-j, y-i) for i, u in enumerate(a)
                       for j, t in enumerate(b)) % p, 'E_KERNEL')
    return r, [cut, left, right, len(a), len(b), len(c), width]


def small():
    tests = cuts = products = 0
    digest = sha256()
    for s, L in tiny_cases():
        if len(L) < 2:
            continue
        tests += 1
        v = [t-1 for t in L]
        n = event_count(s, L, s+sum(L))
        for p in (5779, 65521):
            f, g = tables(s+sum(v), p)
            for cut in range(1, len(L)):
                r, meta = join(s, v, cut, p, f, g, True)
                check(r == n % p, 'E_EVENT')
                cuts += 1
                products += meta[3]*meta[4]
                digest.update((' '.join(map(str, (p, r, *meta)))+'\n').encode())
    return dict(inputs=tests, cutPrimePairs=cuts, products=products, sha256=digest.hexdigest())


def full(tag, case, lines, pp):
    s, L = case['S'], case['L']
    v = [t-1 for t in L]
    m = len(v)
    y = list(accumulate(v, initial=s))
    z = list(accumulate(v[::-1], initial=0))
    profiles = [(sum(y[:k])+sum(z[:m-k])+m, k) for k in range(1, m)]
    minimum, mid = min(profiles)
    cuts = sorted({1, mid-1, mid, mid+1, m-1})
    check(1 <= cuts[0] < mid < cuts[-1] < m, 'E_MIDDLE')
    large = [p for p, e, q in pp if p > 5778]
    primes = sorted({large[i] for i in (0, 1, 97, 1024, 2048, 4096, -1)} | {40961})
    records = []
    digest = sha256()
    for p in primes:
        i = pp.index((p, 1, p))
        ref = int(lines[i].split()[0])
        f, g = tables(y[-1], p)
        for cut in cuts:
            r, meta = join(s, v, cut, p, f, g)
            check(r == ref and meta[1]+meta[2] == profiles[cut-1][0], 'E_LARGE')
            if p == primes[-1]:
                records.append(meta)
            digest.update((' '.join(map(str, [p, r, *meta]))+'\n').encode())
    # ለለውጥ በኃይለ 2 በበp ውስተ ምድረ p ባሕቲቱ።
    best, = [r for r in records if r[0] == mid]
    length = 1 << (best[5]-1).bit_length()
    roots = [p for p in large if (p-1) % length == 0]
    return dict(tag=tag, primes=primes, checks=len(cuts)*len(primes), cuts=records,
                bestCut=mid, bestCells=minimum, direct=sum(y[:-1])+m, mirror=sum(z[:-1])+m,
                powerOfTwo=length, rootPrimes=roots, sha256=digest.hexdigest())


def main():
    base, skew, source, trace, out = map(Path, sys.argv[1:])
    ref, raw = json.loads(source.read_bytes()), trace.read_bytes()
    check(ref['projectID'] == PROJECT and ref['schema'] == 'sm83-v32-inverse-sweep-v1' and
          ref['result'] == 'PASS' and ref['traceSHA256'] == sha256(raw).hexdigest(), 'E_DATA')
    pp = powers()
    lines = raw.splitlines()
    check(len(lines) == 8*len(pp), 'E_LENGTH')
    tiny = small()
    results = [full(tag, c, lines[4*j*len(pp):(4*j+1)*len(pp)], pp)
               for j, (tag, c) in enumerate(cases(base, skew))]
    report = dict(projectID=PROJECT, schema='sm83-v32-inverse-join-v1', result='PASS',
                  traceSHA256=ref['traceSHA256'], tiny=tiny,
                  fields=['cut', 'leftCells', 'rightCells', 'a', 'b', 'terms', 'bytes'],
                  rows=results, targetNativeExecuted=False, fullStageAccepted=False)
    out.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    print(tiny['cutPrimePairs'], [(r['tag'], r['checks'], r['bestCut'], r['bestCells'],
                                   r['powerOfTwo'], r['rootPrimes']) for r in results])


if __name__ == '__main__':
    main()
