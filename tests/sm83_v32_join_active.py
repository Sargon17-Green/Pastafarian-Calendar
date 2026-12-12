# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ምግዓዘ ድምር በነጻ ወሚዛነ ምግዓዘ c ሶበ ይተርፍ ብዜት።"""
import json
import sys
from hashlib import sha256
from itertools import accumulate
from math import comb
from pathlib import Path

from sm83_v32_crt_dual import GRID, LIMIT, dual, goal
from sm83_v32_crt_sweep import PROJECT, cases, check, powers
from sm83_v32_join_mixed import fallback, potential
from sm83_v32_join_plan import selection
from sm83_v32_join_qa import TRACE


def reference(s, lengths, p):
    # በC ምሉእ ወድምር ዘቀደመ ቅድመ ምንሣአ ትራፍ።
    bank, previous = {}, []
    y = s
    for t in lengths[:-1]:
        k = t-2
        values = bank.setdefault(k, [])
        values.extend(comb(x+k, k) % p for x in range(len(values), y+1))
        sums = list(accumulate(previous))
        adds = sum(a % p != 0 and b != 0 for a, b in zip(sums, previous[1:]))
        prefixes = [u % p for u in sums]+[(sums[-1] % p) if sums else 1]*(y+1-len(sums))
        previous = []
        mult = pairs = 0
        for u, c in zip(prefixes, reversed(values), strict=True):
            if min(u, c) > 1:
                mult += 1
                pairs += ((u.bit_length()+7)//8)*((c.bit_length()+7)//8)
            previous.append(u*c % p)
        yield mult, pairs, adds
        y += t-1


def side(lengths, s, fields):
    total = count = 0
    for i, length in enumerate(lengths[:-1]):
        mult, pairs, adds = fields[i]
        check(0 <= mult <= s+1 and mult <= pairs <= 4*mult
              and 0 <= adds <= (s-lengths[i-1]+1 if i else 0), 'E_COUNTS')
        total += 4*pairs+8*adds
        count += mult
        yield total, count
        s += length-1


def evaluate(tag, case, plan, sample, pp, fields, whole, inverse, direct):
    B, _, _, large = selection(case, pp)
    s, L = case['S'], case['L']
    m = len(L)-1
    small = fallback(case, pp, inverse)
    expected = [(r['cut'], 16*potential(r['a'], r['b'])) for r in plan['rows']]
    minimum = min(direct.values())
    proof_rows, checked = {}, 0
    for p in fields:
        raw = list(map(int, next(whole).split()))
        check(len(raw) == 6*m+1 and raw[0] == p, 'E_PROFILE')
        stats = list(zip(raw[1::3], raw[2::3], raw[3::3], strict=True))
        if p in sample:
            check(stats == list(reference(s, L, p))+list(reference(0, L[::-1], p)), 'E_ORACLE')
            checked += len(stats)
        left = list(side(L, s, stats[:m]))
        right = list(side(L[::-1], 0, stats[m:]))
        ntt = 96*min(direct.get(p, 2*minimum), 2*minimum)
        proof_rows[p] = [(min(k, ntt)+left[u-1][0]+right[m-u][0], left[u-1][1]+right[m-u][1])
                         for u, k in expected]
    check(checked == 2*m*len(sample) and len(large) <= len(proof_rows), 'E_SIZE')
    weights = [(q**GRID-1).bit_length() for p, e, q in pp]
    target, crt = goal(B), plan['crt']['lowerT']
    scans = {}

    def scan(charge):
        if charge not in scans:
            groups = {}
            for w, (p, e, q) in zip(weights, pp, strict=True):
                price = small[q] if p <= 5778 else min(t+charge*n for t, n in proof_rows[p])
                groups.setdefault(p, []).append((w, price))
            cert = dual(target, list(groups.values()))
            total = cert['lowerT']+crt
            scans[charge] = dict(readT=charge, dual=cert, withCRT=total, excessT=total-LIMIT)
        return scans[charge]['excessT']

    low, high = 0, 16
    scan(8)
    scan(low)
    scan(high)
    while high-low > 1:
        middle = (low+high)//2
        if scan(middle) > 0:
            high = middle
        else:
            low = middle
    rows = [scans[t] for t in sorted(scans)]
    check(all(a['withCRT'] <= b['withCRT'] for a, b in zip(rows, rows[1:])), 'E_ORDER')
    print(tag, checked, [(r['readT'], r['withCRT']) for r in rows])
    return dict(tag=tag, verifiedRows=checked, cuts=len(expected), primes=len(fields),
                combinations=len(fields)*len(expected), profiles=rows)


def main():
    base, skew, plan_path, radix_path, qa_path, prior, trace, out = map(Path, sys.argv[1:])
    plan, radix, qa = [json.loads(path.read_bytes()) for path in (plan_path, radix_path, qa_path)]
    for data, name in [(plan, 'plan'), (radix, 'radix'), (qa, 'qa')]:
        check(data['projectID'] == PROJECT and data['schema'] == 'sm83-v32-join-'+name+'-v1'
              and data['result'] == 'PASS', 'E_INPUT')
    raw, old = trace.read_bytes(), prior.read_bytes()
    check(sha256(old).hexdigest() == TRACE, 'E_INVERSE')
    prev, rows = old.splitlines(), iter(raw.splitlines())
    pp = powers()
    n = 4*len(pp)
    primes = [p for p, e, q in pp if p > 5778]
    direct = {r: w for r, length, w in radix['eligible']}
    check(len(prev) == 2*n and min(direct.values()) == 30625, 'E_REF')
    results = [evaluate(tag, case, plan['inputs'][i], qa['inputs'][i]['sampledPrimes'], pp,
                        primes, rows, prev[i*n:(i+1)*n], direct)
               for i, (tag, case) in enumerate(cases(base, skew))]
    check(next(rows, None) is None, 'E_END')
    report = dict(projectID=PROJECT, schema='sm83-v32-join-active-v1', result='PASS',
                  frontSHA256=sha256(raw).hexdigest(), inverseSHA256=TRACE,
                  budgetT=LIMIT, inputs=results, targetNativeExecuted=False, fullStageAccepted=False)
    out.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
