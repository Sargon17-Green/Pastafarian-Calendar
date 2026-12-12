# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ለነፍስ ወከፍ መፍለጢያ አነጻጽር ክልኤ ተራ ምስለ ብዜተ ቀጥታ ወቍጽረ ግብራት።"""
import json
import sys
from collections import Counter
from hashlib import sha256
from math import comb, factorial
from pathlib import Path

from sm83_v32_crt_sweep import PROJECT, check
from sm83_v32_dot_collect import run
from sm83_v32_hierarchy_tiny import event_count
from sm83_v32_share_tiny import cases


def pairs(a, b):
    # ቈጽር በበይኑ ነፍስ ወከፈ ጽምድ ዘኢኮነ ዜሮ።
    if min(a, b) < 2:
        return 0
    return sum(x*y != 0 for x in a.to_bytes(2, 'little') for y in b.to_bytes(2, 'little'))


def sides(s, lengths, p):
    # ግበር ኵሎ ድምር ወC በቍጽር ምሉእ። ንሣእ ትራፈ በመፍለጢያ ባሕቲቱ።
    row = [1]
    for t in lengths[:-1]:
        row = [sum(row[:d+1])*comb(s+t-2-d, t-2) for d in range(s+1)]
        s += t-1
        inv = [pow(factorial(s-d), -1, p) for d in range(len(row))]
        norm = [pairs(a % p, v) for a, v in zip(row, inv, strict=True)]
        values = [a*v % p for a, v in zip(row, inv, strict=True)]
        yield values, (len(values)-values.count(0), sum(map(bool, norm)), sum(norm))


def weighted(terms, p, stats, coverage):
    # አሐዱ ድምር በተራ ቀጥታ። ፍለጥ ዜሮ ዘመነሻ ወዜሮ ዘይምጻእ እምክልኤ ቍጽር።
    total = 0
    for a, b in terms:
        q = pairs(a, b)
        stats[0] += int(q > 0)
        stats[1] += q
        stats[2] += int(total % p != 0 and a*b != 0)
        coverage['zeroTerms'] += int(a*b == 0)
        coverage['lowByteZero'] += int(q > 0 and a*b % 256 == 0 and not (a % 256 and b % 256))
        total += a*b
        coverage['cancelled'] += int(a*b != 0 and total % p == 0)
    return total % p


def direct(inner, outer, f, p, expected, coverage):
    x, y = len(inner), len(outer)
    si, so = [0]*3, [0]*3
    # ኢይጠቀም በመስኮት። ለበበክፍል ቈጽር ልዩ መለያተ ንባብ።
    sums, rows, weights = [], set(), set()
    for j in range(y):
        terms = []
        for i, value in enumerate(inner):
            rows.add((j//4, i))
            weights.add((j//4, i+j))
            terms.append((value, f[i+j]))
        sums.append(weighted(terms, p, si, coverage))
    residue = weighted(zip(sums, outer, strict=True), p, so, coverage)
    check(residue == expected % p, 'E_EVENT')
    coverage['zeroResidues'] += int(not residue)
    coverage['zeroCells'] += inner.count(0)
    coverage['tail'+str(y % 4)] += 1
    coverage['many'] += int(y > 8)
    coverage['terms'] += x*y
    return [x, y, residue, len(rows), len(weights), *si, *so]


def build(s, lengths, p, expected, coverage):
    top = s+sum(lengths)-len(lengths)
    f = [factorial(top-i) % p for i in range(top+1)]
    a = list(sides(s, lengths, p))
    b = list(sides(0, lengths[::-1], p))[::-1]
    left, right, tasks = [], [], []
    for u, ((x, norm_x), (y, norm_y)) in enumerate(zip(a, b, strict=True), 1):
        for rev, (inner, outer, norm, prices) in enumerate(((x, y, norm_x, left), (y, x, norm_y, right))):
            values = direct(inner, outer, f, p, expected, coverage)
            prices.append([*norm, *values[5:7]])
            tasks.append(((s, lengths, p, u, rev), [p, u, rev, *values]))
    summary = [v for row in left+right[::-1] for v in row]
    yield (s, lengths, p, 0, 0), [p, 0, 0, *summary]
    yield from tasks


def main():
    binary, output = map(Path, sys.argv[1:])
    samples = [(s, L, (5779, 65521)) for s, L in cases() if len(L) >= 2]
    base = sum((len(L)-1)*len(primes) for s, L, primes in samples)
    check(len(samples) == 486 and base == 2636, 'E_BASE')
    # ዘREUSE ወዜሮ ዘN ወንኡሳን ክፍላት ብዙኃን በክልኤ ወገን።
    samples.extend([(3, (2, 2, 5, 4, 3, 2), (47051,)),
                    (2, (3, 3, 3, 3, 3, 2), (5779,)),
                    (1, (4, 4, 5), (13627,)),
                    (33, (4, 4, 34), (5779, 65521))])
    tests, coverage = [], Counter()
    for s, lengths, primes in samples:
        n = event_count(s, lengths, s+sum(lengths))
        for p in primes:
            tests.extend(build(s, lengths, p, n, coverage))
    jobs = [case for case, _ in tests]
    check(len(jobs) == len(set(jobs)), 'E_DUPLICATE')
    inputs, outputs = sha256(), sha256()
    price_rows = dots = scans = 0
    for (case, ref), raw in zip(tests, run(binary, jobs), strict=True):
        values = list(map(int, raw.split()))
        check(values == ref, ('E_COMPARE', case, ref, values))
        inputs.update((' '.join(map(str, (case[0], len(case[1]), *case[2:], *case[1])))+'\n').encode('ascii'))
        outputs.update(raw)
        if case[3]:
            dots += 1
        else:
            scans += 1
            price_rows += 2*(len(case[1])-1)
    check(price_rows == dots and dots > 2*base, 'E_ROWS')
    check(all(coverage[key] for key in ('tail0', 'tail1', 'tail2', 'tail3', 'many',
                                       'zeroResidues', 'zeroCells', 'cancelled', 'lowByteZero')),
          'E_COVERAGE')
    data = dict(projectID=PROJECT, schema='sm83-v32-dot-tiny-v1', result='PASS',
                inputs=len(samples), joinInputs=486, joinCutPrimePairs=base, cutPrimePairs=dots//2,
                bothOrders=dots, priceScans=scans, priceRows=price_rows, priceFields=5*price_rows,
                comparisons=len(tests), coverage=dict(sorted(coverage.items())),
                inputSHA256=inputs.hexdigest(), outputSHA256=outputs.hexdigest(),
                targetNativeExecuted=False, fullStageAccepted=False)
    output.write_text(json.dumps(data, indent=2)+'\n', encoding='utf-8')
    print(len(samples), dots, scans, price_rows, coverage['terms'], coverage['zeroResidues'])


if __name__ == '__main__':
    main()
