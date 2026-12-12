# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ቀዳሚ ፍትነተ ምልክተ ኃይል ዘቀዳማዊ ሥር በክልኤ ወገን።"""
from functools import lru_cache
from hashlib import sha256
import json
from math import isqrt
from pathlib import Path
import sys

from sm83_v32_crt_sweep import PROJECT, cases, check
from sm83_v32_hierarchy_tiny import event_count
from sm83_v32_tx_tiny import samples


@lru_cache(None)
def tables(p):
    n = p-1
    check(p > 5778 and all(p % t for t in range(2, isqrt(p)+1)), 'E_FIELD')
    # አጽንዕ ተራ ዘሥር በኵሉ ኃይል። n ምልክተ ዜሮ።
    for g in range(2, p):
        seq, x = [], 1
        while True:
            seq.append(x)
            x = x*g % p
            if x == 1:
                break
        if len(seq) == n:
            break
    check(len(seq) == n and len(set(seq)) == n, 'E_ROOT')
    seq.append(0)
    log = [n]*p
    for e, value in enumerate(seq):
        log[value] = e
    z = [log[(1+x) % p] for x in seq[:n//2]]
    check(n not in z and seq[n//2] == n and log[0] == n, 'E_HALF')

    def add(a, b):
        if a == n:
            return b
        if b == n:
            return a
        d = (b-a) % n
        if d == n//2:
            return n
        if d > n//2:
            a, d = b, n-d
        return (a+z[d]) % n

    for d in range(n):
        a = (d*d+7) % n
        b = (a+d) % n
        check(seq[add(a, b)] == (seq[a]+seq[b]) % p and add(d, n) == add(n, d) == d, 'E_ZECH')
    check(add(n, n) == n, 'E_BOTH')
    return g, seq, log, add


def oracle(s, lengths, p):
    n = p-1
    _, seq, log, add = tables(p)
    top = s+sum(lengths)-len(lengths)
    f = [0]
    for i in range(1, top+1):
        f.append((f[-1]+log[i]) % n)

    def sides(y, order):
        prev = []
        for j, size in enumerate(order[:-1]):
            total = n if j else 0
            row, k = [], size-2
            for i in range(y+1):
                if i < len(prev):
                    total = add(total, prev[i])
                x = y-i
                row.append(n if total == n else (total+f[x+k]-f[k]-f[x]) % n)
            y += size-1
            yield [0 if a == n else seq[(a-f[y-i]) % n] for i, a in enumerate(row)]
            prev = row

    # ለአነጻጽሮ ባሕቲቱ አብዝኅ በቍጽር ምሉእ በመሠረት 2^48።
    def pack(row):
        return int.from_bytes(b''.join(v.to_bytes(6, 'little') for v in row), 'little')

    weights = [seq[i] for i in reversed(f)]
    left, right = sides(s, lengths), list(sides(0, lengths[::-1]))
    for u, (a, b) in enumerate(zip(left, reversed(right), strict=True), 1):
        size = len(a)+len(b)-1
        check(size <= top+1 and min(len(a), len(b))*n*n < 1 << 48, 'E_WIDTH')
        data = (pack(a)*pack(b)).to_bytes(6*size, 'little')
        total = sum(w*int.from_bytes(data[i:i+6], 'little')
                    for i, w in zip(range(0, len(data), 6), weights))
        yield u, total % p


def main():
    base, skew, dot, out = map(Path, sys.argv[1:])
    raw = dot.read_bytes()
    check(sha256(raw).hexdigest() == '3123fd66dbcbdf02b43602dd9360bc26f8ec19e5a8e0ef3ee4346e84a522fbc0',
          'E_DOT')
    primes = set()
    digest = sha256()
    tiny = zero = 0
    for s, lengths, ps in samples():
        ref = event_count(s, lengths, s+sum(lengths))
        for p in ps:
            primes.add(p)
            for u, r in oracle(s, lengths, p):
                check(ref % p == r, 'E_SMALL')
                digest.update(f'{s} {lengths} {p} {u} {r}\n'.encode('ascii'))
                zero += r == 0
                tiny += 1
    check(tiny == 2656 and zero > 0, 'E_TINY')
    rows = raw.splitlines()
    groups = []
    for (tag, c), block in zip(cases(base, skew), (rows[:1737], rows[1737:]), strict=True):
        targets = {(int(f[0]), int(f[1])): int(f[5]) for f in (row.split() for row in block)}
        common = sorted(p for p, u in targets if u == 1)
        check(len(common) == 11, 'E_SAMPLE')
        count = 0
        for p in common:
            primes.add(p)
            for u, r in oracle(c['S'], c['L'], p):
                check(targets[p, u] == r, 'E_LARGE')
                digest.update(f'{tag} {p} {u} {r}\n'.encode('ascii'))
                count += 1
        check(count == 506, 'E_GRID')
        groups.append(dict(tag=tag, primes=common, compared=count))
    tables_used = [(p, tables(p)[0], (p-1)//2) for p in sorted(primes)]
    shifts = sum(p-1 for p in primes)
    report = dict(projectID=PROJECT, schema='sm83-v32-tx-zech-v1', result='PASS',
                  tiny=tiny, zero=zero, tables=tables_used, shifts=shifts,
                  inputs=groups, residuesSHA256=digest.hexdigest(), costMeasured=False,
                  targetNativeExecuted=False, fullStageAccepted=False)
    out.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    print(tiny, zero, len(primes), shifts, sum(g['compared'] for g in groups), digest.hexdigest())


if __name__ == '__main__':
    main()
