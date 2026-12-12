# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ምርመራ ዘምሥራዐ ሠንጠረዥ ወዋጋ ዘክፍለት በበቃል።"""
import json
import sys
from hashlib import sha256
from itertools import accumulate
from math import factorial, prod
from pathlib import Path

from sm83_v32_crt_dual import LIMIT
from sm83_v32_crt_sweep import PROJECT, cases, check, powers
from sm83_v32_inverse_sweep import COLUMNS


def pair(a, b, q):
    if min(a, b) < 2:
        return 0, 0
    return ((a.bit_length()+7)//8)*((b.bit_length()+7)//8), int(a*b >= q)


def base(p, e, q, top, last):
    # ምግልባጥ በበx በርእሱ ወኃይለ p በድምረ ክፍላት።
    if p > 5778:
        inv = [0]+[pow(i, -1, p) for i in range(1, last+1)]
        pairs = [pair(p//i, pow(p % i, -1, p), p) for i in range(2, last+1)]
        return (sum(t[0] for t in pairs), sum(t[1] for t in pairs),
                2*(last+max(0, last-1))), (inv, None, None)
    b = 1 if q <= 256 else 2
    powers_p = []
    a = p
    while a <= top:
        powers_p.append(a)
        a *= p
    v = [sum(i//a for a in powers_p) for i in range(top+1)]
    units = [(i//p**(v[i]-v[i-1])) % q for i in range(1, top+1)]
    f = list(accumulate(units, lambda x, y: x*y % q, initial=1))
    g = [pow(x, -1, q) for x in f]
    pairs = [pair(p**i, p, q) for i in range(e-1)]
    for j, u in enumerate(units):
        pairs.extend([pair(f[j], u, q), pair(g[j+1], u, q)])
    power = q-q//p-1
    for i in range(power.bit_length()):
        v_i = pow(f[top], 1 << i, q)
        if i+1 < power.bit_length():
            pairs.append(pair(v_i, v_i, q))
        if (power >> i) & 1:
            pairs.append(pair(pow(f[top], power % (1 << i), q), v_i, q))
    return (sum(t[0] for t in pairs), sum(t[1] for t in pairs),
            (2*b+2)*(top+1)+b*e), (f, g, v)


def oracle(p, e, q, case, rev, size):
    # አስተዳሉ መዝገበ ዘኵሉ ግብር በርዝመተ መስመር።
    L = case['L'][::-1] if rev else case['L']
    s, m = case['S'], len(L)
    k = [a-2 for a in L]
    y = list(accumulate((a-1 for a in L), initial=0 if rev else s))
    bank, prefix = {}, {}
    for a, t in zip(k, y[:-1], strict=True):
        bank[a] = t
        prefix.setdefault(a, set()).add(t)
    check(len(bank) == 1+sum(a != b for a, b in zip(k, k[1:])), 'E_RUNS')
    h = s if rev else 0
    if h:
        prefix.setdefault(h, set()).add(y[m])
    last = max(max(v) for v in prefix.values())
    init, (f, g, val) = base(p, e, q, sum(L)+s-m, last)
    b = 1 if q <= 256 else 2
    work = {(0, y[m]): (0, 0, 0)}
    for a, stops in prefix.items():
        count = reduced = io = 0
        exact = 1
        # c(0)=1 ዘእንበለ ንባብ ወብዜት።
        work[a, 0] = (0, 0, 0)
        for i in range(1, max(stops)+1):
            before = exact % q
            exact = exact*(i+a)//i
            if p > 5778:
                operands = [(before, i+a), (before*(i+a) % q, f[i])]
                io += b
            else:
                z = val[i+a]-val[i]-val[a]
                io += 6
                check((z >= e) == (exact % q == 0), 'E_ZERO')
                operands = []
                if z < e:
                    io += b*(3+int(z > 0))
                    t = f[i+a]*g[a] % q
                    operands = [(f[i+a], g[a]), (t, g[i])]
                    if z:
                        operands.append((t*g[i] % q, p**z))
            if operands:
                check(prod(operands[-1]) % q == exact % q, 'E_COMB')
            for u, w in operands:
                x, r = pair(u, w, q)
                count += x
                reduced += r
            if i in stops:
                work[a, i] = count, reduced, io

    def totals(jobs):
        parts = [work[h, y[m]]] + [work[key] for key in jobs]
        return [sum(row) for row in zip(*parts, strict=True)]

    peak = max(sum(bank[a]+1 for a in set(k[max(0, r-size+1):r+1]))
               for r in range(m-1, -1, -size))
    return [y[m]+1+sum(t+1 for t in bank.values()), peak, *init,
            *totals(bank.items()), *totals(zip(k, y[:-1], strict=True))]


def envelope(case, pp, cost):
    s, L = case['S'], case['L']
    bound = factorial(s+sum(L))//(factorial(s)*prod(map(factorial, L)))
    maxima = {p: q for p, e, q in pp}
    M = prod(q for p, q in maxima.items() if p <= 5778)
    large = sorted((p for p in maxima if p > 5778), reverse=True)
    for n, p in enumerate(large, 1):
        M *= p
        if M > bound:
            break
    check(M//p <= bound < M, 'E_PREFIX')
    # ለኵሉ ቀዳማዊ ዐቢይ ይገብእ ዕቀተ inv እስከ x ዘይዐቢ።
    last = []
    for rev in (False, True):
        k = [i-2 for i in (L[::-1] if rev else L)]+[s if rev else 0]
        y = list(accumulate((i+1 for i in k[:-1]), initial=0 if rev else s))
        last.append(max(i for i, a in zip(y, k, strict=True) if a > 0))
    divisions = n*max(0, min(last)-1)
    cert = cost['results']['either']['flexible']['core']
    price = cert['withCRT']
    check(price == cert['lowerT']+cost['crt']['lowerT'] and divisions > 0, 'E_CORE')
    threshold = max(0, (LIMIT-price)//divisions+1)
    return dict(tag=cost['tag'], largeAtLeast=n, last=last, divmodAtLeast=divisions,
                coreT=price, perDivisionToExcludeT=threshold,
                withDivmodT=price+4*divisions, withDivmodSubT=price+8*divisions,
                excessT=price+8*divisions-LIMIT)


def main():
    base_path, skew, trace, costs, out = map(Path, sys.argv[1:])
    raw, prior = trace.read_bytes(), json.loads(costs.read_bytes())
    check(prior['projectID'] == PROJECT and prior['schema'] == 'sm83-v32-inverse-cost-v1'
          and prior['result'] == 'PASS' and prior['traceSHA256'] == sha256(raw).hexdigest(),
          'E_SOURCE')
    pp, lines = powers(), raw.splitlines()
    tests = [(2, 1), (2, 8), (2, 15), (3, 5), (7, 3), (251, 2),
             (257, 1), (5749, 1), (5779, 1), (65521, 1)]
    check(len(lines) == 8*len(pp), 'E_SIZE')
    digest, count, rows = sha256(), 0, []
    for j, (tag, case) in enumerate(cases(base_path, skew)):
        check(prior['rows'][j]['tag'] == tag, 'E_TAG')
        for rev in (True, False):
            for size in (3, 4):
                group = 4*j+2*int(not rev)+size-3
                for p, e in tests:
                    q = p**e
                    i = pp.index((p, e, q))
                    expected = oracle(p, e, q, case, rev, size)
                    actual = list(map(int, lines[group*len(pp)+i].split()))
                    check(actual[15:] == expected, ('E_PROFILE', tag, rev, size, p, e))
                    digest.update((' '.join(map(str, [group, p, e, *expected]))+'\n').encode())
                    count += 1
        row = envelope(case, pp, prior['rows'][j])
        rows.append(row)
        print(tag, row['largeAtLeast'], row['divmodAtLeast'], row['withDivmodSubT'],
              row['excessT'])
    report = dict(projectID=PROJECT, schema='sm83-v32-inverse-check-v1', result='PASS',
                  traceSHA256=prior['traceSHA256'], samples=tests, fields=COLUMNS[15:],
                  records=count, checks=count*len(COLUMNS[15:]), oracleSHA256=digest.hexdigest(),
                  budgetT=LIMIT, rows=rows, targetNativeExecuted=False, fullStageAccepted=False)
    out.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
