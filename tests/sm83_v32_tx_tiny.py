# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""አነጻጽር ትራፈ ለበበክፍል ምስለ ብዜት ቀጥታ ወለኵሉ ምስለ event_count።"""
import json
import sys
from collections import Counter
from hashlib import sha256
from itertools import accumulate, zip_longest
from math import comb, factorial
from pathlib import Path

from sm83_v32_crt_sweep import PROJECT, check
from sm83_v32_dot_collect import run
from sm83_v32_hierarchy_tiny import event_count
from sm83_v32_share_tiny import cases


CUTS = (1, 2, 4, 8)
FIELDS = 'P Q A reads writes peakWords leaves terms weightDiffs'.split()


def rows(s, lengths, p):
    # ቍጽር ምሉእ እስከ ምክፋለ ድኅራዊ ቃል በfactorial።
    last = [1]
    for t in lengths[:-1]:
        sums = accumulate(last+[0]*(s+1-len(last)))
        last = [v*comb(s-d+t-2, t-2) for d, v in enumerate(sums)]
        s += t-1
        yield [v*pow(factorial(s-d), -1, p) % p for d, v in enumerate(last)]


def measure(left, right, weights, k, p, coverage):
    count = Counter()

    def add(u, v, tag):
        total = (u+v) % p
        if u and v:
            count['A'] += 1
            if not total:
                coverage[tag+'Cancellation'] += 1
        return total

    def dot(terms):
        acc = 0
        for u, v in terms:
            if min(u, v) > 1:
                count['P'] += 1
                # ፍለጥ ጽምዳተ አኃዝ በበይኖሙ።
                count['Q'] += sum(a*b != 0 for a in divmod(u, 256) for b in divmod(v, 256))
                coverage['lowByteZero'] += int(not (u % 256 and v % 256))
            coverage['zeroProducts'] += int(not u*v)
            acc = add(acc, u*v % p, 'dot')
        return acc

    def walk(a, b, w, live):
        if len(a) < len(b):
            a, b = b, a
            coverage['swaps'] += 1
        x, y = len(a), len(b)
        check(len(w) == x+y-1 and y >= 1, 'E_SHAPE')
        h = (x+1)//2
        if y <= k:
            # ቈጽር ልዩ ልዩ መካናተ ንባብ በበክፍል ዘአርባዕቱ።
            outer = []
            for start in range(0, y, 4):
                block = b[start:start+4]
                inner, indices = set(), set()
                for j, value in enumerate(block, start):
                    terms = []
                    for i, t in enumerate(a):
                        inner.add(i)
                        indices.add(i+j)
                        terms.append((t, w[i+j]))
                    outer.append((value, dot(terms)))
                count['reads'] += len(inner)+len(indices)+len(block)
                count['peakWords'] = max(count['peakWords'], live+2*len(block))
            count['leaves'] += 1
            count['terms'] += x*y
            coverage['tail'+str(y % 4)] += 1
            coverage['multiBlock'] += int(y > 4)
            value = dot(outer)
        elif y <= h:
            coverage['split2'] += 1
            lo = walk(a[:h], b, w[:h+y-1], live)
            hi = walk(a[h:], b, w[h:], live)
            value = add(lo, hi, 'combine')
        else:
            coverage['split3'] += 1
            coverage['unequal3'] += int(x != y)

            def diff(aa, bb, offset):
                v = []
                for i in range(len(aa)+len(bb)-1):
                    v.append(add(w[i+offset], -w[i+h], 'weight'))
                    count['weightDiffs'] += 1
                    count['reads'] += 2
                    count['writes'] += 1
                return walk(aa, bb, v, live+len(v))

            def join(z):
                count['reads'] += len(z)
                count['writes'] += h
                return [add(t, u, 'input') for t, u in zip_longest(z[:h], z[h:], fillvalue=0)]

            lo = diff(a[:h], b[:h], 0)
            hi = diff(a[h:], b[h:], 2*h)
            mid = walk(join(a), join(b), w[h:3*h-1], live+2*h)
            value = add(add(lo, hi, 'combine'), mid, 'combine')
        plain = sum(u*v*w[i+j] for i, u in enumerate(a) for j, v in enumerate(b))
        check(value == plain % p, 'E_CHILD')
        coverage['checkedNodes'] += 1
        return value

    residue = walk(left, right, weights, 0)
    coverage['zeroResidues'] += int(not residue)
    return [residue, *(count[name] for name in FIELDS)]


def samples():
    for s, lengths in cases():
        if len(lengths) >= 2:
            yield s, lengths, (5779, 65521)
    yield 3, (2, 2, 5, 4, 3, 2), (47051,)
    yield 2, (3, 3, 3, 3, 3, 2), (5779,)
    yield 1, (4, 4, 5), (13627,)
    yield 33, (4, 4, 34), (5779, 65521)
    # ለu=1 ይትረከብ ዜሮ በW₀−W₃ ወበa₀+a₄ በተራ።
    yield 4, (10, 4, 4), (5813,)
    yield 7, (9, 4, 5), (12611,)


def build(s, lengths, p, n, coverage):
    top = s+sum(lengths)-len(lengths)
    a = rows(s, lengths, p)
    b = reversed(list(rows(0, lengths[::-1], p)))
    for u, (x, y) in enumerate(zip(a, b, strict=True), 1):
        w = [factorial(top-i) % p for i in range(len(x)+len(y)-1)]
        if u == 1 and p == 5813:
            check(w[0] == w[3] != 0, 'E_WEIGHT')
        if u == 1 and p == 12611:
            check(x[0] and (x[0]+x[4]) % p == 0, 'E_INPUT')
        for k in CUTS:
            data = measure(x, y, w, k, p, coverage)
            check(data[0] == n % p, 'E_EVENT')
            yield (s, lengths, p, u, k), [p, u, k, len(x), len(y), *data]


def main():
    binary, output = map(Path, sys.argv[1:])
    inputs, outputs = sha256(), sha256()
    coverage, tests = Counter(), []
    cases_seen = list(samples())
    for s, lengths, primes in cases_seen:
        n = event_count(s, lengths, s+sum(lengths))
        for p in primes:
            tests.extend(build(s, lengths, p, n, coverage))
    jobs = [case for case, _ in tests]
    check(len(cases_seen) == 492 and len(jobs) == len(set(jobs)) == 2656*len(CUTS), 'E_CASES')
    check(all(coverage[key] for key in ('tail0', 'tail1', 'tail2', 'tail3', 'multiBlock',
          'swaps', 'split2', 'split3', 'unequal3', 'lowByteZero', 'zeroProducts', 'zeroResidues',
          'inputCancellation', 'weightCancellation', 'combineCancellation')), 'E_COVERAGE')
    profiles = {k: Counter() for k in CUTS}
    for (case, ref), raw in zip(tests, run(binary, jobs), strict=True):
        got = list(map(int, raw.split()))
        check(got == ref, ('E_COMPARE', case, ref, got))
        s, lengths, p, u, k = case
        inputs.update((' '.join(map(str, (s, len(lengths), p, u, k, *lengths)))+'\n').encode('ascii'))
        outputs.update(raw)
        summary = profiles[k]
        for name, value in zip(FIELDS, got[6:], strict=True):
            if name == 'peakWords':
                summary[name] = max(summary[name], value)
            else:
                summary[name] += value
    for z in profiles.values():
        z['joinT'] = 4*z['Q']+4*(z['Q']-z['P'])+8*z['A']+16*(z['reads']+z['writes'])
    check(coverage['checkedNodes'] == coverage['split2']+coverage['split3']+
          sum(z['leaves'] for z in profiles.values()), 'E_NODES')
    report = dict(projectID=PROJECT, schema='sm83-v32-tx-tiny-v1', result='PASS',
                  inputs=len(cases_seen), dotInputs=490, cutPrimePairs=len(tests)//len(CUTS),
                  comparisons=len(tests), profiles=profiles, coverage=dict(sorted(coverage.items())),
                  inputSHA256=inputs.hexdigest(), outputSHA256=outputs.hexdigest(),
                  targetNativeExecuted=False, fullStageAccepted=False)
    output.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    print(len(cases_seen), len(tests), coverage['checkedNodes'], coverage['zeroResidues'])


if __name__ == '__main__':
    main()
