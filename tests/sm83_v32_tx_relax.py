# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ምርጫ ዘቈጽል ወዘመፍለጢያ በበክፍል፡ ውሑድ ዋጋ ዘምግዓዝ ባሕቲቱ።

ለx≥y ወ⌈x/2⌉≤h<x ይኹን f(t)=1+t ለ0≤t≤2 ወf(t)=3f(t/2)/2 ለt>2።
ለfree ይኹን g(t)=f(t/b)፡ ለprep ይኹን g(t)=6f(t/(3b))−6።
ለበበቈጽል በክልኤቱ ተራ ይደሉ በውሑድ 2(x+y)−1 ወ2xy/b ቃላት።
ስለዚ ይበቅዕ xg(y) ለቈጽል፡ እስመ f(t)≤1+t ወ1+t≤2·max(1,t)።
ለልደት ውሑድ 2(x+y)−1 ይጸንዕ እምድምረ ውሑድ ዘውሉድ።
ለy≤h ይበቅዕ hg(y)+(x−h)g(y)፡ እመ x−h<y ገና yg(x−h)≥(x−h)g(y)
እስመ መጠነ ውሳኬ ዘg ይነእስ ወg(0)≥0።
ለh<y ይኹን F=g ለfree ወF=g+6 ለprep። ይደሉ 2hF(h)+(x−h)F(y−h)≥xF(y)።
ይበቅዕ x=2h እስመ F(y)≥F(y−h)። ውሑድ ዘF(h)+F(y−h)/2 እምy/2 እስከ y
በአሐዱ እምክልኤቱ ወሰናት ውእቱ እስመ መጠነ ውሳኬ ይነእስ። በክልኤቱ
ይመዓረይ ወይ ይዐቢ እምF(y) እስመ F(0)≥0 ወ3F(y/2)≥2F(y)።
ለprep ዘተርፈ 6h ይረክብ እም6(x+y−h−1) ዘምስናየ ሚዛን ወድምር።
ለhalf ኅረይ ቈጽለ ወይ ልደተ በh=⌈x/2⌉ በበክፍል ምስለ ዋጋ ዘprep።
"""
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
import json
import sys

from sm83_v32_crt_dual import GRID, LIMIT, dual, goal, suffix
from sm83_v32_crt_sweep import PROJECT, cases, check, powers
from sm83_v32_dot_floor import INVERSE, NZ
from sm83_v32_join_plan import geometry, selection
from sm83_v32_reuse_audit import certificate, costs


def leaf(x, y, b):
    # በክልኤቱ ተራ ይትፈቀድ ምርጫ። ለበበክፍል ቃላት ዘመስኮት ውስተ ዝክር።
    return min(2*y+(2*x-1)*((y+b-1)//b), 2*x+(2*y-1)*((x+b-1)//b))


@lru_cache(None)
def half(x, y, b):
    if x < y:
        return half(y, x, b)
    direct = leaf(x, y, b)
    if y <= b:
        return direct
    h = (x+1)//2
    if y <= h:
        split = half(h, y, b)+half(x-h, y, b)
    else:
        # ለክልኤ ልዩነት ዘሚዛን ወለድምረ ክልኤ ቃል 3 ምግዓዛት። ተው ግልባጠ ብሕቱ በነጻ።
        prep = 3*((2*h-1)+(x+y-2*h-1)+(x-h)+(y-h))
        split = prep+2*half(h, h, b)+half(x-h, y-h, b)
    return min(direct, split)


def bound(x, y, b, prep):
    # f(t)=1+t ለ0≤t≤2፡ እምድኅሬሁ f(t)=3f(t/2)/2። ለኵሉ h≥⌈x/2⌉።
    x, y = max(x, y), min(x, y)
    divisor = 3*b if prep else b
    k = 0
    while y > (divisor << (k+1)):
        k += 1
    den = divisor*4**k
    num = 3**k*((divisor << k)+y)
    if prep:
        num = 6*(num-den)
    return max(2*(x+y)-1, (x*num+den-1)//den)


def audit():
    # በተራ ዘርዝመት ፈትን ኵሎ h። ነፍስ ወከፍ ወልድ ይኅረይ በባሕቲቱ።
    limit = 64
    labels = [1, 2, 3, 4, 8, 16, 65]
    tested = splits = strict = 0
    digest = sha256()
    for b in labels:
        for prep in (False, True):
            dp = {}
            for x in range(1, limit+1):
                for y in range(1, x+1):
                    price = min(sum(d+2*q+d-1 for d in (min(b, s-i) for i in range(0, s, b)))
                                for q, s in ((x, y), (y, x)))
                    check(price == leaf(x, y, b), 'E_LEAF')
                    first = price
                    for h in range((x+1)//2, x):
                        if h >= y:
                            pieces = [(h, y), (x-h, y)]
                            words = 0
                        else:
                            pieces = [(h, h), (h, h), (x-h, y-h)]
                            words = 6*(x+y-h-1) if prep else 0
                        cost = words+sum(dp[max(i, j), min(i, j)] for i, j in pieces)
                        price = min(price, cost)
                        if h == (x+1)//2:
                            first = min(first, cost)
                        splits += 1
                    dp[x, y] = price
                    floor = bound(x, y, b, prep)
                    check(floor <= price <= first <= half(x, y, b), 'E_RELAX')
                    strict += price < first
                    tested += 1
                    digest.update(f'{b} {int(prep)} {x} {y} {floor} {price}\n'.encode('ascii'))
    check(strict > 0, 'E_NO_ALTERNATE')
    return dict(through=limit, blocks=labels, shapes=tested, splits=splits,
                alternateBetterAtRoot=strict, resultsSHA256=digest.hexdigest())


def examine(tag, case, pp, weights, old, trace):
    top, _, _, _ = selection(case, pp)
    need = goal(top)
    crt = suffix(top, list({p: q for p, e, q in pp}.values()))['lowerT']
    small = defaultdict(list)
    for p, q, t in costs(case['S'], case['L'], pp, old):
        small[p].append((weights[q], t))
    large = [p for p, e, q in pp if p > 5778]
    m = len(case['L'])-1
    sizes = [geometry(case, j)[1:] for j in range(1, m+1)]
    check(m == 46 and len(small) == 757 and len(large) == 5785, 'E_SIZE')
    fronts = []
    for p in large:
        data = list(map(int, next(trace).split()))
        check(len(data) == 1+12*m and data[0] == p, 'E_TRACE')
        costs_row = []
        for i in range(1, len(data), 6):
            n, pairs, a, q, fresh, links = data[i:i+6]
            check(fresh <= n <= q <= pairs <= 4*n and a <= links, 'E_ROW')
            costs_row.append(4*q+4*(q-n)+8*a)
        left = list(accumulate(costs_row[:m]))
        right = list(accumulate(costs_row[m:]))
        fronts.append([a+b for a, b in zip(left, reversed(right), strict=True)])
    results = {}

    def evaluate(mode, b, rate=16):
        key = mode, b, rate
        if key in results:
            return results[key]['excessT']
        fees = []
        for x, y in sizes:
            free = bound(x, y, b, False)
            paid = bound(x, y, b, True)
            dp = half(x, y, b)
            check(free <= paid <= dp <= leaf(x, y, b), 'E_ORDER')
            fees.append(rate*dict(free=free, prep=paid, half=dp)[mode])
        hist, digest = Counter(), sha256()
        groups = list(small.values())
        for p, options in zip(large, fronts, strict=True):
            price, u = min((a+c, u) for u, (a, c) in enumerate(zip(options, fees, strict=True)))
            hist[u+1] += 1
            digest.update(f'{p} {u+1} {options[u]} {fees[u]} {price}\n'.encode('ascii'))
            groups.append([(weights[p], price)])
        cert = dual(need, groups)
        total = certificate(need, groups, cert)+crt
        results[key] = dict(mode=mode, block=b, wordT=rate, dual=cert, withCRT=total,
                            excessT=total-LIMIT, cuts=sorted(hist.items()), priceSHA256=digest.hexdigest())
        return total-LIMIT

    # ለአሐዱ መጠን ዘይዐቢ እምኵሉ ርዝመት ኵሉ ቈጽል ይትገበር በአሐዱ ክፍል።
    any_b = 5778
    unlimited = evaluate('half', any_b)
    check(all(half(x, y, any_b) == 2*(x+y)-1 for x, y in sizes) and unlimited <= 0, 'E_ANY')
    evaluate('free', 4)
    evaluate('prep', 4)
    evaluate('half', 4)
    thresholds = []
    for mode in ('free', 'prep', 'half'):
        # ዋጋ እም b ዘይዐቢ ይነእስ ወይ ይመዓረይ።
        if evaluate(mode, 4) > 0:
            lo, hi = 4, 8
            while hi < any_b and evaluate(mode, hi) > 0:
                lo, hi = hi, min(2*hi, any_b)
            while hi-lo > 1:
                mid = (lo+hi)//2
                if evaluate(mode, mid) > 0:
                    lo = mid
                else:
                    hi = mid
            check(evaluate(mode, lo) > 0 >= evaluate(mode, hi), 'E_BLOCK')
            thresholds.append(dict(mode=mode, lastExcludedBlock=lo, firstUnresolvedBlock=hi))
    lo, hi = 0, 16
    check(evaluate('half', 4, lo) <= 0 < evaluate('half', 4, hi), 'E_RATE')
    while hi-lo > 1:
        mid = (lo+hi)//2
        if evaluate('half', 4, mid) > 0:
            hi = mid
        else:
            lo = mid
    check(evaluate('half', 4, lo) <= 0 < evaluate('half', 4, hi), 'E_RATE')
    for key, item in sorted(results.items()):
        print(tag, *key, item['withCRT'])
    return dict(tag=tag, primes=len(large), cuts=m, crtT=crt, thresholds=thresholds,
                half4FirstExcludedWordT=hi, profiles=[results[key] for key in sorted(results)])


def main():
    base, skew, inv, nz, output = map(Path, sys.argv[1:])
    tiny = audit()
    old, prior = inv.read_bytes(), nz.read_bytes()
    check(sha256(old).hexdigest() == INVERSE and sha256(prior).hexdigest() == NZ, 'E_INPUT')
    pp = powers()
    weights = {q: (q**GRID-1).bit_length() for p, e, q in pp}
    records, trace = old.splitlines(), iter(prior.splitlines())
    n = len(pp)*4
    rows = [examine(tag, c, pp, weights, records[i*n:(i+1)*n], trace)
            for i, (tag, c) in enumerate(cases(base, skew))]
    check(len(records) == 2*n and next(trace, None) is None, 'E_END')
    result = dict(projectID=PROJECT, schema='sm83-v32-tx-relax-v1', result='PASS',
                  budgetT=LIMIT, grid=GRID, inverseSHA256=INVERSE, nzSHA256=NZ,
                  tiny=tiny, inputs=rows, targetNativeExecuted=False, fullStageAccepted=False)
    output.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
