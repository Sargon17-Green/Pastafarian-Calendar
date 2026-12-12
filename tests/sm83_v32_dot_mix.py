# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ምርመራ ዘዋጋ ወሕብረ ምርጫ በበመፍለጢያ ወበበp።"""
from collections import Counter, defaultdict
from hashlib import sha256
from math import isqrt
from pathlib import Path
import json
import sys

from sm83_v32_crt_dual import GRID, LIMIT, dual, goal, suffix
from sm83_v32_crt_sweep import PROJECT, cases, check, powers, source
from sm83_v32_dot_floor import BLOCKS, INVERSE, NZ
from sm83_v32_join_plan import geometry, selection
from sm83_v32_reuse_audit import certificate, costs


RADIX = 'a9a539847eeea9249ba3406e607c23bbd38b6c084161699ef89e940639c469fd'


def check_prices(tag, report, prices, need, small, primes, weights, crt, sizes):
    total = 0
    for b, profile in zip(BLOCKS, report['profiles'], strict=True):
        digest, groups = sha256(), small.copy()
        check(profile['block'] == b, 'E_BLOCK')
        for p in primes:
            line = next(prices)
            digest.update(line)
            label, *fields = line.split()
            size, prime, t, u, rev, f, g, v, z, a, i, j = map(int, fields)
            check(label.decode() == tag and prime == p and size == b and 1 <= u <= len(sizes)
                  and rev in (0, 1), 'E_ORDER')
            x, y = sizes[u-1][::(-1 if rev else 1)]
            rounds = (y+b-1)//b
            check(a == y and i == x*rounds and j == (x-1)*rounds+y
                  and t == f+g+v+z+16*(a+i+j), 'E_IO')
            groups.append([(weights[p], t)])
            total += 1
        check(digest.hexdigest() == profile['pricesSHA256'] and
              certificate(need, groups, profile['dual'])+crt == profile['withCRT'], 'E_PROFILE')
    return total


def analyze(tag, case, pp, weights, old, prior, prices, report, orders):
    bound, _, _, _ = selection(case, pp)
    need = goal(bound)
    crt = suffix(bound, list({p: q for p, e, q in pp}.values()))['lowerT']
    rows = defaultdict(list)
    for p, q, cost in costs(case['S'], case['L'], pp, old):
        rows[p].append((weights[q], cost))
    small = list(rows.values())
    primes = [p for p, e, q in pp if p > 5778]
    sizes = [geometry(case, j)[1:] for j in range(1, len(case['L']))]
    checked = check_prices(tag, report, prices, need, small, primes, weights, crt, sizes)
    # ለKaratsuba ቀዳሚ ውሑድ። ለNTT ክልኤ ለውጥ ባሕቲቱ፡ ተው ምምላሰ ለውጥ።
    kara = [16*(1+isqrt(4*max(x, y)**2*min(x, y)-1)) for x, y in sizes]
    all_rows = []
    for p in primes:
        data = list(map(int, next(prior).split()))
        check(data[0] == p and len(data) == 553, 'E_DATA')
        ntt = 64*min(orders.get(p, 61250), 61250)
        prefix = [(0, 0, 0)]
        for i in range(1, len(data), 6):
            n, _, a, q = data[i:i+4]
            last = prefix[-1]
            prefix.append((last[0]+n, last[1]+q, last[2]+a))
        values = []
        for u, (x, y) in enumerate(sizes, 1):
            n, q, a = [l+r-v for l, r, v in zip(prefix[u], prefix[93-u], prefix[46], strict=True)]
            left = x if u == 1 else max(1, data[1+6*(u-1)])
            right = y if u == 46 else max(1, data[1+6*(92-u)])
            check(left <= x and right <= y, 'E_SPAN')
            add = 4*min(left*(right//2), right*(left//2))
            join, which = min((add, 0), (kara[u-1], 1), (ntt, 2))
            values.append((4*q+8*a+join, n, 4*(q-n), which))
        all_rows.append(values)
    tests = {}

    def examine(extra):
        if extra in tests:
            return tests[extra]['excessT']
        hist, groups = Counter(), small.copy()
        for p, options in zip(primes, all_rows, strict=True):
            best, which = min((work+(merge if extra == -1 else extra*n), k)
                              for work, n, merge, k in options)
            hist[which] += 1
            groups.append([(weights[p], best)])
        cert = dual(need, groups)
        total = certificate(need, groups, cert)+crt
        tests[extra] = dict(mode='binary' if extra == -1 else 'fixed',
                            extraT=0 if extra == -1 else extra, direct=hist[0],
                            kara=hist[1], ntt=hist[2], dual=cert, withCRT=total, excessT=total-LIMIT)
        print(tag, extra, hist[0], hist[1], hist[2], cert['lowerT'], total, flush=True)
        return total-LIMIT

    examine(-1)
    for t in (0, 4, 8, 12, 16):
        examine(t)
    first = next((t for t in range(0, 17, 4) if examine(t) > 0), None)
    if first:
        lo = first-4
        while first-lo > 1:
            mid = (lo+first)//2
            if examine(mid) > 0:
                first = mid
            else:
                lo = mid
    fixed = [tests[t]['withCRT'] for t in sorted(tests) if t >= 0]
    check(fixed == sorted(fixed), 'E_MONOTONE')
    return dict(tag=tag, pricesVerified=checked, crtT=crt, firstFixedExcluded=first,
                profiles=[tests[t] for t in sorted(tests)])


def main():
    base, skew, inv, nz, prices, cost, radix, output = map(Path, sys.argv[1:])
    report = json.loads(cost.read_bytes())
    table = source(radix, RADIX)
    orders = {p: w for p, n, w in table['eligible']}
    check(len(orders) == 91 and min(orders.values()) == 30625 and table['result'] == 'PASS', 'E_NTT')
    old, trace = inv.read_bytes(), nz.read_bytes()
    check(sha256(old).hexdigest() == INVERSE and sha256(trace).hexdigest() == NZ
          and report['projectID'] == PROJECT and report['result'] == 'PASS'
          and report['schema'] == 'sm83-v32-dot-cost-v1'
          and sha256(prices.read_bytes()).hexdigest() == report['pricesSHA256'], 'E_INPUT')
    pp = powers()
    weights = {q: (q**GRID-1).bit_length() for p, e, q in pp}
    n = 4*len(pp)
    lines, prior = old.splitlines(), iter(trace.splitlines())
    with prices.open('rb') as f:
        data = [analyze(tag, c, pp, weights, lines[i*n:(i+1)*n], prior, f, report['inputs'][i], orders)
                for i, (tag, c) in enumerate(cases(base, skew))]
        check(len(lines) == 2*n and next(prior, None) is None and not f.read(1), 'E_END')
    result = dict(projectID=PROJECT, schema='sm83-v32-dot-mix-v1', result='PASS',
                  budgetT=LIMIT, grid=GRID, inputs=data, targetNativeExecuted=False, fullStageAccepted=False)
    output.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
