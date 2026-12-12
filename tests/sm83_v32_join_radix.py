# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ውሑድ ምግዓዝ ለNTT ዘቀጥታ ወዘረዳእት ሶበ ይለያዩ ርዝመታት።"""
from bisect import bisect_right
from hashlib import sha256
from itertools import combinations
from math import comb, factorial, prod
from pathlib import Path
import json
import sys

from sm83_v32_crt_dual import GRID, LIMIT, dual, goal, suffix
from sm83_v32_crt_sweep import PROJECT, cases, check, powers


RADICES = (2, 3, 5, 7)
LOW = 5488
HIGH = 5726
# ክልኤ ለውጥ ወአሐዱ ምምላስ፡ ንባብ ወጽሕፈት ዘ2 B በበደረጃ።
PRICE = 3*2*2*8


def cuts(case):
    s, lengths = case['S'], case['L']
    check(s+sum(lengths) == 5778 and len(lengths) == 47, 'E_DOMAIN')
    v = [r-1 for r in lengths]
    sizes = []
    for u in range(1, len(v)):
        a = 1+s+sum(v[:u-1])
        b = 1+sum(v[u+1:])
        n = a+b-1
        check(n == s+sum(v)+1-v[u-1]-v[u], 'E_SEAM')
        check(LOW <= n <= HIGH and 1 <= min(a, b) <= (HIGH+1)//2, 'E_SIZE')
        sizes.append(n)
    check(len(sizes) == 46 and min(sizes) == LOW, 'E_CUTS')
    return sizes


def plans(primes):
    # ለነፍስ ወከፍ r ኅረይ ንኡሰ n·Ω(n) እምኵሉ n ዘይከፍል r−1።
    best = {}
    orders = set()
    for r in primes:
        for d in range(1, (r-1)//LOW+1):
            n, rem = divmod(r-1, d)
            if rem:
                continue
            t, stages = n, 0
            for k in RADICES:
                while t % k == 0:
                    t //= k
                    stages += 1
            if t == 1:
                orders.add((r, n, stages))
                item = (n*stages, n)
                best[r] = min(item, best.get(r, item))

    # ምርመራ እምርዝመት ኀበ ቀዳማዊ ቍጽር በዘይማእርግ ብዜት።
    def enumerate_orders(n, first, stages):
        if n >= LOW:
            for r in range(n+1, 65536, n):
                if r in primes:
                    yield r, n, stages
        for i in range(first, len(RADICES)):
            t = n*RADICES[i]
            if t <= 65534:
                yield from enumerate_orders(t, i, stages+1)

    check(orders == set(enumerate_orders(1, 0, 0)), 'E_ORDERS')
    return best, len(orders)


def auxiliary(best, largest):
    # እመ አሐዱ ረዳኢ ባሕቲቱ ኢይበቅዕ ለምምላሰ ምሉእ ብዜት።
    check(5778**2 > 65535, 'E_ONE')
    # ብዜተ ሠለስቱ ይበቅዕ ለኵሉ መፍለጢያ፡ ዋጋሁ ይነእስ እምዘአርባዕቱ።
    witness = (24697, 30871, 49393)
    cap = ((HIGH+1)//2)*(largest-1)**2
    upper = sum(best[r][0] for r in witness)
    lower = 4*min(best.values())[0]
    check(prod(witness) > cap and upper < lower, 'E_MANY')

    # ክልኤ ወሠለስቱ ረዳእት፡ ውሑደ ዋጋ ለነፍስ ወከፍ ወሰነ ብዜት።
    choices = sorted((prod(rs), sum(best[r][0] for r in rs), rs)
                     for k in (2, 3) for rs in combinations(sorted(best), k))
    check(len(choices) == comb(len(best), 2)+comb(len(best), 3), 'E_CHOICES')
    products = [x[0] for x in choices]
    mins = [None]*len(choices)
    opt = None
    for i in range(len(choices)-1, -1, -1):
        _, price, rs = choices[i]
        if opt is None or (price, rs) < opt:
            opt = price, rs
        mins[i] = opt

    def pick(p):
        # ኅደግ min(|a|,|b|) ወአጽንዕ ዘይዐቢ እም(p−1)² ባሕቲቱ።
        bound = (p-1)**2
        i = bisect_right(products, bound)
        check(i < len(products) and products[i] > bound and
              (i == 0 or products[i-1] <= bound), 'E_STRICT')
        cost, rs = mins[i]
        check(prod(rs) > bound and cost <= upper, 'E_MINIMUM')
        if p in best and best[p][0] <= cost:
            return best[p][0], (p,)
        return cost, rs

    return pick, dict(combinations=len(choices), triple=witness, product=prod(witness),
                      requiredMax=cap, triplePrice=upper, fourOrMoreMin=lower)


def costs(pp, best, pick):
    groups, digest = {}, sha256()
    counts = [0]*4
    for p, e, q in pp:
        if p <= 5778:
            price, primes = 0, ()
        else:
            price, primes = pick(p)
            check(e == 1 and all(LOW <= best[r][1] < r for r in primes), 'E_LARGE')
            check(len(primes) > 1 or primes == (p,), 'E_DIRECT')
        counts[len(primes)] += 1
        weight = (q**GRID-1).bit_length()
        groups.setdefault(p, []).append((weight, price*PRICE))
        digest.update((' '.join(map(str, [p, e, q, weight, price*PRICE, *primes]))+'\n').encode())
    check(counts[0] == 849 and sum(counts[1:]) == 5785, 'E_COUNT')
    check(all(c == 0 for p in groups if p <= 5778 for _, c in groups[p]), 'E_FREE')
    return list(groups.values()), dict(freePowers=counts[0], direct=counts[1],
                                      pairs=counts[2], triples=counts[3],
                                      traceSHA256=digest.hexdigest())


def main():
    base, skew, out = map(Path, sys.argv[1:])
    pp = powers()
    maxima = {p: q for p, e, q in pp}
    best, count = plans(set(maxima))
    pick, aux = auxiliary(best, max(maxima))
    groups, selections = costs(pp, best, pick)
    rows = []
    for tag, case in cases(base, skew):
        s, L = case['S'], case['L']
        sizes = cuts(case)
        B = factorial(s+sum(L))//(factorial(s)*prod(map(factorial, L)))
        proof = dual(goal(B), groups)
        crt = suffix(B, list(maxima.values()))
        lower = proof['lowerT']
        rows.append(dict(tag=tag, cuts=len(sizes), lengths=sizes, dual=proof,
                         crt=crt, excessBeforeCRT=lower-LIMIT, withCRT=lower+crt['lowerT']))
        print(tag, len(sizes), min(sizes), max(sizes), lower, lower+crt['lowerT'])
    report = dict(projectID=PROJECT, schema='sm83-v32-join-radix-v1', result='PASS',
                  radices=RADICES, minimumLength=LOW, maximumTerms=HIGH, grid=GRID,
                  pricePerStageElementT=PRICE, budgetT=LIMIT, allOrders=count,
                  eligiblePrimes=len(best), eligible=[[r, n, w] for r, (w, n) in sorted(best.items())],
                  auxiliary=aux, selections=selections, rows=rows,
                  targetNativeExecuted=False, fullStageAccepted=False)
    out.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
