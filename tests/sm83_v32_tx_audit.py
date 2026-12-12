# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ምርመራ ዘዋጋ ወቍጽረ ድምር ዘይትዐቀብ ማእከለ ክልኤ ንባብ።"""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import accumulate
import json
from math import isqrt
from pathlib import Path
import sys

from sm83_v32_crt_dual import GRID, LIMIT, dual, goal, suffix
from sm83_v32_crt_sweep import PROJECT, cases, check, powers, source
from sm83_v32_dot_floor import INVERSE, NZ
from sm83_v32_join_plan import selection
from sm83_v32_reuse_audit import certificate, costs
from sm83_v32_tx_plan import CUTS, levels
from sm83_v32_tx_relax import bound


def partitions():
    # በበመፍለጢያ ርዝመት s ዘይኅረይ በባሕቲቱ። ንባብ ባሕቲቱ ለድምር ዘኢተዐቀበ።
    n = total = 0
    digest = sha256()
    for r in (0, 1, 2, 3, 4, 5, 8, 9, 15, 16, 64):
        b = max(2, r)
        for x in range(1, 65):
            dp = [0]
            for y in range(1, 65):
                choices = []
                for s in range(1, y+1):
                    value = x+s+x+s-1+(x-1)*max(0, s-r)
                    check(b*value >= 2*x*s, 'E_SPILL')
                    choices.append(dp[y-s]+value)
                cost = min(choices)
                check(cost >= bound(x, y, b, False), 'E_FREE')
                dp.append(cost)
                digest.update(f'{r} {x} {y} {cost}\n'.encode('ascii'))
                total += y
                n += 1
    return dict(shapes=n, options=total, partitionSHA256=digest.hexdigest())


def examine(tag, c, pp, weights, old, nz, stats, margins, bank, out, orders):
    B = selection(c, pp)[0]
    need = goal(B)
    crt = suffix(B, list({p: q for p, e, q in pp}.values()))['lowerT']
    small = defaultdict(list)
    for p, q, t in costs(c['S'], c['L'], pp, old):
        small[p].append((weights[q], t))
    primes = [p for p, e, q in pp if p > 5778]
    # እምርዝመተ ወገን በበይኑ። አስተጋብእ እምቈጽል በበደረጃ ዘዕፅ።
    v = [z-1 for z in c['L']]
    dims = [(1+c['S']+sum(v[:u-1]), 1+sum(v[u+1:])) for u in range(1, len(v))]
    m = len(dims)
    check(m == 46 and len(primes) == 5785 and crt == out['crtT'], 'E_SHAPE')
    fees = []
    for i, (l, r) in enumerate(dims):
        x, y = max(l, r), min(l, r)
        for k in CUTS:
            if y > k:
                rec = levels(x, y, k)
                fees.append((i, k, 16*(rec[0]+rec[1]), rec[:6]))
    check(len(fees)*len(primes) == out['recursive'], 'E_CHOICES')
    used, digest, inputs = set(), sha256(), []
    groups, forced = list(small.values()), list(small.values())
    kara = [16*(1+isqrt(4*max(x, y)**2*min(x, y)-1)) for x, y in dims]
    for p in primes:
        line = next(margins)
        digest.update(line)
        label, *rest = line.split()
        q, u, direct, cut, size, base, move, arith, gap = map(int, rest)
        check(tag == label.decode() and p == q and min(dims[u-1]) == 1, 'E_ID')
        z = list(map(int, next(nz).split()))
        f = list(map(int, next(stats).split()))
        check(z[0] == f[0] == p and len(z) == 553 and len(f) == 463, 'E_PREFIX')
        rows = [z[j:j+6] for j in range(1, len(z), 6)]
        # እምኵሉ ወስድ እስከ መፍለጢያ።
        prefix = [(0, 0, 0, 0)]
        for n, pairs, adds, nzpairs, first, links in rows:
            a, b, d, e = prefix[-1]
            prefix.append((a+n, b+nzpairs, d+adds, e+first))
        shared, choices = [], []
        ntt = 64*min(orders.get(p, 61250), 61250)
        for j, (x, y) in enumerate(dims):
            n, pairs, adds, first = [a+b-d for a, b, d in zip(prefix[j+1], prefix[2*m-j], prefix[m])]
            ln, rn = 3+5*j, 3+5*(2*m-j-1)
            scale = 32*(x+y)+8*(f[ln+2]+f[rn+2])-4*(f[ln+1]+f[rn+1])
            shared.append(8*(pairs+adds)-4*n+16*first+scale)
            a = x if not j else max(1, rows[j][0])
            b = y if j == m-1 else max(1, rows[2*m-1-j][0])
            fee, which = min((4*min(a*(b//2), b*(a//2)), 0), (kara[j], 1), (ntt, 2))
            choices.append((4*pairs+8*adds, n, 4*(pairs-n), fee, which))
        inputs.append(choices)
        closest = None
        for j, k, io, counts in fees:
            fee = 0
            if shared[j]+io <= direct:
                key = (p, j+1, k)
                a, b, res, P, Q, A, *seen = bank[key]
                check(tuple(seen) == counts and (a, b) == dims[j] and key not in used, 'E_USED')
                fee = 8*(Q+A)-4*P
                used.add(key)
            option = (shared[j]+io+fee-direct, j+1, k, shared[j], io, fee)
            closest = option if closest is None else min(closest, option)
        check(closest == (gap, cut, size, base, move, arith) and gap > 0, 'E_MARGIN')
        groups.append([(weights[p], direct)])
        forced.append([(weights[p], direct+gap)])
    check(digest.hexdigest() == out['marginsSHA256'] and
          certificate(need, groups, out['dual'])+crt == out['withCRT'] and
          certificate(need, forced, out['forceSplitDual'])+crt == out['forceSplitWithCRT']
          and len(used) == out['fromCache']+out['extraChecks'], 'E_AUDIT')
    cache = {}

    def mixed(r, t):
        if (r, t) in cache:
            return cache[r, t]['withCRT']
        tx = [16*bound(x, y, max(2, r), False) for x, y in dims]
        bins, hist = list(small.values()), Counter()
        for p, options in zip(primes, inputs, strict=True):
            price, count = min((a+(d if t < 0 else n*t)+min(f, g), which if f <= g else 3)
                               for (a, n, d, f, which), g in zip(options, tx, strict=True))
            hist[count] += 1
            bins.append([(weights[p], price)])
        cert = dual(need, bins)
        value = certificate(need, bins, cert)+crt
        cache[r, t] = dict(resident=r, frontExtraT=t, methodCounts=[hist[i] for i in range(4)],
                           dual=cert, withCRT=value, excessT=value-LIMIT)
        return value

    # t=−1 ይእቲ binary። ለብዜት ዘተሐብረ ወስክ tP በህየንተ 4(Q−P)።
    for r in (4, 8):
        lo, hi = 0, 16
        mixed(r, -1)
        while hi-lo > 1:
            mid = (lo+hi)//2
            if mixed(r, mid) > LIMIT:
                hi = mid
            else:
                lo = mid
        check(mixed(r, lo) <= LIMIT < mixed(r, hi), 'E_EXTRA')
    lo, hi = 2, 5778
    check(mixed(lo, -1) > LIMIT >= mixed(hi, -1), 'E_RANGE')
    while hi-lo > 1:
        mid = (hi+lo)//2
        if mixed(mid, -1) > LIMIT:
            lo = mid
        else:
            hi = mid
    print(tag, len(primes), len(used), lo, hi, mixed(4, -1), mixed(8, -1), flush=True)
    return dict(tag=tag, marginRows=len(primes), pricedJoins=len(used), crtT=crt,
                lastExcludedR=lo, firstUnresolvedR=hi, profiles=[cache[t] for t in sorted(cache)])


def main():
    base, skew, inv, nz, counts, tx, extra, margins, radix, cost, output = map(Path, sys.argv[1:])
    prior = source(cost, '3a10e210054a0a9f545610088abbe59916bc9721d05c7425ec314ef30bf8be1d')
    info = source(radix, 'a9a539847eeea9249ba3406e607c23bbd38b6c084161699ef89e940639c469fd')
    orders = {p: w for p, n, w in info['eligible']}
    check(len(orders) == 91 and min(orders.values()) == 30625, 'E_NTT')
    for path, value in [(inv, INVERSE), (nz, NZ), (extra, prior['extraSHA256']),
                        (margins, prior['marginsSHA256']),
                        (counts, 'abc486044d8b73f9e370dcc59b3cc84b7dadb6f0d227949aa848f00e97a4835f'),
                        (tx, '9a91fd270fa8cac623dd54c6e2e52edfe82c2e785f513e66c2f3a78bc1f95808')]:
        check(sha256(path.read_bytes()).hexdigest() == value, 'E_HASH')
    test = partitions()
    pp = powers()
    weights = {q: (q**GRID-1).bit_length() for p, e, q in pp}
    old, n = inv.read_bytes().splitlines(), 4*len(pp)
    cache = tx.read_bytes().splitlines()
    more = extra.read_bytes().splitlines()
    check(len(more) == sum(r['extraChecks'] for r in prior['inputs']), 'E_EXTRA_SIZE')
    start, results = 0, []
    with nz.open('rb') as z, counts.open('rb') as c, margins.open('rb') as f:
        for i, (tag, case) in enumerate(cases(base, skew)):
            item = prior['inputs'][i]
            end = start+item['extraChecks']
            bank = {}
            for line in (cache[:2289] if not i else cache[2289:])+more[start:end]:
                p, u, k, *values = map(int, line.split())
                check((p, u, k) not in bank, 'E_DUPLICATE')
                bank[p, u, k] = values
            results.append(examine(tag, case, pp, weights, old[n*i:n*(i+1)], z, c, f, bank, item, orders))
            start = end
        check(not z.read(1) and not c.read(1) and not f.read(1), 'E_END')
    data = dict(projectID=PROJECT, schema='sm83-v32-tx-audit-v1', result='PASS', tiny=test,
                methods=['DOT', 'Karatsuba', 'NTT', 'TX'], binaryMode=-1, budgetT=LIMIT,
                inputs=results, targetNativeExecuted=False, fullStageAccepted=False)
    output.write_text(json.dumps(data, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
