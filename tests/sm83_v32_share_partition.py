# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ወሰነ ጊዜ ለምክፋለ 1…4 መስመራት ወምክፋለ ዝክር በበd።"""
from functools import lru_cache
from hashlib import sha256
from itertools import accumulate
from math import comb, factorial, prod
from pathlib import Path
import json
import sys

from sm83_v32_crt_dual import GRID, LIMIT, dual, goal, suffix
from sm83_v32_crt_sweep import PROJECT, check, powers, source


SKEW = 'd37d71a14d7d9ee97d693eac1c04dc0352c3a3298b42ce1cf9fb07dd16fa7dd0'
PAIR = '8b9e4ce5b25a09a4e491ca897a873c65909dced1339884251ad32697caa3cc4e'
FIXED = [(a, k) for a in range(5) for k in range(4)]
# ለካልእ ምርጫ D መካናት ዘ16 bit ይትካፈሉ በበወሰን d።
FLEX = [(d, -1) for d in range(1, 5)]
POLICIES = FIXED+FLEX


def zeros(p, e, k, y):
    # ኃይለ p በC(x+k,k) ውእቱ ቍጽረ ርእሰ ድምር ዘx ወk በመሠረተ p።
    n = y+1
    if p*p > y+k:
        if e > 1:
            return 0
        h = k % p
        return n//p*h+max(0, n % p+h-p)
    # አኃዝ ዘx በhits[i] ይከውን 1 እመ በጽሐ ኃይል እስከ i።
    hits = [(1 << n)-1]+[0]*e
    a = p
    while a <= y+k:
        h = k % a
        if h:
            pattern = ((1 << h)-1) << (a-h)
            mask = pattern*(((1 << ((n+a-1)//a*a))-1)//((1 << a)-1))
            for i in range(e, 0, -1):
                hits[i] |= hits[i-1] & mask
        a *= p
    return hits[e].bit_count()


def interval(y, k, l, r, slots, kept):
    # በወሰነ d ይትዐቀብ ድምር ዘj እመ 1≤d≤y_j።
    # እመ ተከፍለ ንባብ ለእኩል k,x ይደሉ ዕቀት እስከ ይበጽሕ d ዘካልኡ።
    first = max(l, r+1-slots)
    moves = 2*sum(y[l:first])
    spare = kept*y[r] if kept >= 0 else slots*y[r]-sum(y[first:r+1])
    duplicates = 0
    gap = y[r]+1
    for j in range(l, r):
        for t in range(j+1, r+1):
            if k[t] == k[j]:
                duplicates += y[j]+1
                gap = min(gap, y[t]-y[j])
                break
    # ለምርጫ በበd፡ δ ምንሣአ ድምር ይወስክ 2δ ምግዓዘ።
    # gap·saved ≤ spare+δ፡ እንከ saved−2δ ≤ ⌊spare/gap⌋።
    credit = min(duplicates, spare//gap)
    return y[l]+1 + y[r]+1 + moves - credit


def prepare(y, k, a, keep):
    return [[(l, interval(y, k, l, r, a, keep))
             for l in range(max(0, r-3), r+1)] for r in range(len(y))]


def optimum(arcs, z):
    best = [0]
    for r, links in enumerate(arcs):
        best.append(min(best[l]+cost for l, cost in links)-z[r])
    return best[-1]


def small():
    # ምርመራ ዘዜሮት ወዘኵሉ ምክፋል በንኡሳን።
    checks = cost_checks = 0
    for k in (0, 1, 2, 7, 32, 121, 1252):
        for p, e in ((2, 1), (2, 3), (3, 2), (5, 1), (11, 2), (257, 1), (313, 1)):
            for last in (0, 1, 12, 39, 315):
                expected = sum(comb(x+k, k) % p**e == 0 for x in range(last+1))
                check(zeros(p, e, k, last) == expected, 'E_ZERO')
                checks += 1
    for k in ((2,)*8, (2, 4, 2, 4, 2, 2, 1, 1)):
        y = list(accumulate([u+1 for u in k], initial=3))[:-1]
        z = [zeros(2, 2, u, t) for u, t in zip(k, y, strict=True)]
        plans = []
        for pattern in range(1 << (len(y)-1)):
            ends = [i for i in range(1, len(y)) if pattern >> (i-1) & 1]
            blocks = list(zip([0]+ends, ends+[len(y)], strict=True))
            if max(b-a for a, b in blocks) <= 4:
                plans.append(blocks)
        for a, keep in POLICIES:
            arcs = prepare(y, k, a, keep)
            costs = [sum(interval(y, k, l, h-1, a, keep)-z[h-1] for l, h in blocks)
                     for blocks in plans]
            check(optimum(arcs, z) == min(costs), 'E_DP')
            cost_checks += len(plans)
    return dict(zeroChecks=checks, partitionChecks=cost_checks)


def mode(case, rev, pp, lines):
    lengths = case['L'][::-1] if rev else case['L']
    k = [n-2 for n in lengths]
    y = list(accumulate([t+1 for t in k], initial=0 if rev else case['S']))
    m = len(k)
    top = y.pop()
    rebuilt = [j for j in range(m) if j == m-1 or k[j] != k[j+1]]
    fill = top+1+sum(y[j]+1 for j in rebuilt)
    cells = sum(y)+m
    # ለp>5778 ኵሉ c≠0። ለx>0 ወk>0 ንባበ f[x+k] ወg[x] በበሥርዓተ c።
    fg = (top if rev else 0)+sum(y[j] for j in rebuilt if k[j])
    fact = case['S']+sum(lengths)-m+1
    setup = fill+2*fact
    pairs = list(range(m-1, -1, -2))
    plans = {param: prepare(y, k, *param) for param in
             FIXED+[(a, -1) for a in (1, 2, 3, 4, 6, 8)]}

    @lru_cache(maxsize=2048)
    def best(z, b):
        return [optimum(plans[(a*2//b if keep < 0 else a, keep)], z)
                for a, keep in POLICIES]

    data, trace = [], sha256()
    for (p, e, q), line in zip(pp, lines, strict=True):
        r, count, skipped, empty, unit, mult, cost, adds, built, reads, writes = map(int, line.split())
        check(count == cells and skipped+empty+unit+mult == count and 0 <= r < q
              and mult <= cost <= 4*mult and 0 <= adds <= unit+mult and fill == built, 'E_PAIR')
        z = tuple(zeros(p, e, u, t) for u, t in zip(k, y, strict=True))
        check(sum(z) == skipped and reads == sum(y[j]+1-z[j] for j in pairs)
              and writes == sum(y[max(0, j-1)]+1 for j in pairs), 'E_COUNTS')
        b = 1 if q <= 256 else 2
        paid = best(z, b)
        check(paid[FIXED.index((2, 0))] <= reads+writes, 'E_FIXED')
        base = 8*b*(cells+setup)+4*b*max(0, adds-m)+4*cost
        data.append(([base+8*b*t for t in paid], 16*b*fg if p > 5778 else 0))
        trace.update((' '.join(map(str, (p, e, *z, *paid)))+'\n').encode('ascii'))
    results = dict(cells=cells, fill=fill, withFGStores=setup, indexedReads=2*fg,
                   traceSHA256=trace.hexdigest(), zeroVectors=best.cache_info().misses)
    return data, results


def main():
    skew, old, pair, out = map(Path, sys.argv[1:])
    case = source(skew, SKEW)
    prior = source(old, PAIR)
    raw = pair.read_bytes()
    check(prior['schema'] == 'sm83-v32-crt-pair-v1' and prior['result'] == 'PASS'
          and sha256(raw).hexdigest() == prior['pairSHA256'], 'E_HASH')
    pp, lines = powers(), raw.splitlines()
    n = len(pp)
    check(len(lines) == 4*n and case['S'] == 1252 and len(case['L']) == 47
          and sum(case['L'])+case['S'] == 5778, 'E_INPUT')
    B = factorial(5778)//(factorial(case['S'])*prod(map(factorial, case['L'])))
    need = goal(B)
    cf = suffix(B, list({p: q for p, e, q in pp}.values()))['lowerT']
    reference, = [x for x in prior['rows'] if x['tag'] == 'S1252']
    check(reference['crtLowerT'] == cf, 'E_CRT')
    weights = [(q**GRID-1).bit_length() for p, e, q in pp]
    mirror, reverse = mode(case, True, pp, lines[:n])
    direct, forward = mode(case, False, pp, lines[n:2*n])
    results = []
    for j, (a, k) in enumerate(POLICIES):
        row = dict(accumulators=a, retained=k) if k >= 0 else dict(sharedWords=a)
        for charge, key in enumerate(('withFG', 'indexedFG')):
            groups = {}
            for (p, e, q), w, (left, f), (right, g) in zip(pp, weights, direct, mirror, strict=True):
                cheapest = min(left[j]+charge*f, right[j]+charge*g)
                groups.setdefault(p, []).append((w, cheapest))
            cert = dual(need, list(groups.values()))
            row[key] = dict(**cert, withCRT=cert['lowerT']+cf, excess=cert['lowerT']+cf-LIMIT)
        check(row['indexedFG']['withCRT'] >= row['withFG']['withCRT'], 'E_INDEXED')
        results.append(row)
    for j, (a, k) in enumerate(FIXED):
        if 1 <= a+k <= 4:
            for key in ('withFG', 'indexedFG'):
                check(results[len(FIXED)+a+k-1][key]['withCRT'] <= results[j][key]['withCRT'],
                      'E_RELAX')
    counts = [1]
    for _ in case['L']:
        counts.append(sum(counts[-4:]))
    report = dict(schema='sm83-v32-share-partition-v1', projectID=PROJECT, result='PASS',
                  tag='S1252', budgetT=LIMIT, grid=GRID, crtLowerT=cf, partitionCount=counts[-1],
                  pairSHA256=prior['pairSHA256'], direct=forward, mirror=reverse,
                  small=small(), results=results, targetNativeExecuted=False, fullStageAccepted=False)
    out.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    for row in results:
        if 'sharedWords' in row:
            print(row['sharedWords'], row['withFG']['withCRT'], row['indexedFG']['withCRT'])


if __name__ == '__main__':
    main()
