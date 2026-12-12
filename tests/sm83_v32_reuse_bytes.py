# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ምኅዳገ አኃዝ ዘዜሮ ወምሕባረ ክፍላተ ብዜት በጽምድ።"""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from itertools import accumulate
from math import comb
from pathlib import Path
import json
import subprocess
import sys

from sm83_v32_crt_dual import GRID, LIMIT, dual, goal
from sm83_v32_crt_sweep import PROJECT, cases, check, powers, source
from sm83_v32_join_mixed import fallback, potential
from sm83_v32_join_plan import selection
from sm83_v32_reuse_bound import kara
from sm83_v32_reuse_check import QA, ACTIVE


def collect(binary, inputs, primes, dest):
    jobs = []
    for tag, c in inputs:
        L = c['L']
        for start in range(0, len(primes), 512):
            jobs.append(''.join(' '.join(map(str, [c['S'], len(L), p, *L]))+'\n'
                                for p in primes[start:start+512]).encode('ascii'))

    def run(data):
        return subprocess.run([str(binary.resolve())], input=data, stdout=subprocess.PIPE,
                              check=True, timeout=100).stdout

    with ThreadPoolExecutor(2) as pool, dest.open('wb') as f:
        for data in pool.map(run, jobs):
            f.write(data)


def oracle(s, lengths, p):
    # በተራ j↑ ወd↑፡ C በምልኡ፡ ኵሉ አኃዝ ዘኢኮነ ዜሮ በበይኑ።
    seen, bank, last = set(), {}, []
    for t in lengths:
        sums = [a % p for a in accumulate(last)]
        links = len(sums)-1-sums[:-1].count(0) if sums else 0
        sums.extend([sums[-1] if sums else 1]*(s+1-len(sums)))
        k = t-2
        coeff = bank.setdefault(k, [])
        coeff.extend(comb(x+k, k) % p for x in range(len(coeff), s+1))
        start = len(seen)
        active = 0
        last = []
        for x, a in enumerate(reversed(sums)):
            b = coeff[x]
            if min(a, b) > 1:
                seen.add((k, x))
                active += (2-a.to_bytes(2, 'big').count(0))*(2-b.to_bytes(2, 'big').count(0))
            last.append(a*b % p)
        last.reverse()
        yield active, len(seen)-start, links
        s += t-1


def side(rows):
    mult = nz = adds = first = 0
    for n, pairs, a, count, fresh, links in rows:
        check(0 <= fresh <= n <= count <= pairs <= 4*n and 0 <= a <= links, 'E_COUNT')
        mult += n
        nz += count
        adds += a
        first += fresh
        yield mult, nz, adds, first


def analyze(tag, case, qa, plan, pp, direct, weights, ref, front, stream):
    check(tag == qa['tag'] == plan['tag'], 'E_TAG')
    B, _, _, _ = selection(case, pp)
    prices = fallback(case, pp, ref)
    small = {}
    L = case['L']
    m = len(L)-1
    levels = [(16*kara(r['a'], r['b']), 16*potential(r['a'], r['b'])) for r in plan['rows']]
    variants = ('first', 'free', 'binary', 'binaryWeak', 'binaryFirst')
    groups = {key: [] for key in variants}
    choices = {key: Counter() for key in variants}
    checks = sampled = skipped = active = products = 0
    for (p, e, q), w in zip(pp, weights, strict=True):
        if p <= 5778:
            small.setdefault(p, []).append((w, prices[q]))
            continue
        raw = list(map(int, next(stream).split()))
        row = list(map(int, next(front).split()))
        check(raw[0] == row[0] == p and len(raw) == 1+12*m and len(row) == 1+6*m, 'E_ORDER')
        data = [raw[j:j+6] for j in range(1, len(raw), 6)]
        check([x for values in data for x in values[:3]] == row[1:], 'E_PROFILE')
        checks += len(data)
        if p in qa['sampledPrimes']:
            expected = list(oracle(case['S'], L[:-1], p))+list(oracle(0, L[:0:-1], p))
            check(expected == [tuple(r[3:]) for r in data], ('E_ORACLE', p))
            sampled += len(expected)
        skipped += sum(r[1]-r[3] for r in data)
        active += sum(r[3] for r in data)
        products += sum(r[0] for r in data)
        right = list(side(data[m:]))[::-1]
        ntt = 96*min(direct.get(p, 61250), 61250)
        best = {}
        for u, (l, r, (k, weak)) in enumerate(zip(side(data[:m]), right, levels, strict=True), 1):
            mult, nz, adds, first = [a+b for a, b in zip(l, r, strict=True)]
            core = 4*nz+8*adds
            combine = 4*(nz-mult)
            join = min(k, ntt)
            costs = (core+join+16*first, core+join, core+join+combine,
                     core+min(weak, ntt)+combine, core+join+combine+16*first)
            for key, cost in zip(variants, costs, strict=True):
                if key not in best or cost < best[key][0]:
                    best[key] = cost, u
        for key, (t, u) in best.items():
            groups[key].append([(w, t)])
            choices[key][u] += 1
    check(skipped > 0 and active > products and sampled == 1012 and checks == 2*m*5785, 'E_SIZE')
    results = {}
    for key in variants:
        cert = dual(goal(B), list(small.values())+groups[key])
        total = cert['lowerT']+plan['crt']['lowerT']
        results[key] = dict(dual=cert, withCRT=total, excessT=total-LIMIT,
                            cuts=sorted(choices[key].items()))
        print(tag, key, cert['lowerT'], total, total-LIMIT)
    return dict(tag=tag, matchedRows=checks, oracleRows=sampled, allPrefixProducts=products,
                nonzeroPairs=active, removedPairs=skipped, profiles=results)


def main():
    binary, base, skew, qa, active, plan, radix, inv, front, trace, output = map(Path, sys.argv[1:])
    qa, active = source(qa, QA), source(active, ACTIVE)
    plan = source(plan, '0ed57e5ec22b22ac70812e1ecf34f3f6a94dcb62fd1a33ab061ac654438d3359')
    radix = source(radix, 'a9a539847eeea9249ba3406e607c23bbd38b6c084161699ef89e940639c469fd')
    raw, old = front.read_bytes(), inv.read_bytes()
    check(sha256(old).hexdigest() == active['inverseSHA256']
          and sha256(raw).hexdigest() == active['frontSHA256'], 'E_SHA')
    pp, inputs = powers(), cases(base, skew)
    weights = [(q**GRID-1).bit_length() for p, e, q in pp]
    direct = {p: w for p, n, w in radix['eligible']}
    if str(binary) != '-':
        collect(binary, inputs, [p for p, e, q in pp if p > 5778], trace)
    n = 4*len(pp)
    lines, prior = iter(raw.splitlines()), old.splitlines()
    with trace.open('rb') as stream:
        reports = [analyze(tag, case, qa['inputs'][j], plan['inputs'][j], pp, direct, weights,
                           prior[j*n:(j+1)*n], lines, stream)
                   for j, (tag, case) in enumerate(inputs)]
        check(not stream.read(1) and next(lines, None) is None and len(prior) == 2*n, 'E_END')
    result = dict(projectID=PROJECT, schema='sm83-v32-reuse-bytes-v1', result='PASS', budgetT=LIMIT,
                  fields='products pairs adds nonzeroPairs fresh links'.split(),
                  traceSHA256=sha256(trace.read_bytes()).hexdigest(), inputs=reports,
                  targetNativeExecuted=False, fullStageAccepted=False)
    output.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
