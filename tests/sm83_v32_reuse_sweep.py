# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ምርጫ በበp ወበበመፍለጢያ ድኅረ ምልካዐ ምግዓዝ።"""
import json
import sys
from collections import Counter
from hashlib import sha256
from pathlib import Path

from sm83_v32_crt_dual import GRID, LIMIT, dual, goal
from sm83_v32_crt_sweep import PROJECT, cases, check, powers
from sm83_v32_join_mixed import fallback, potential
from sm83_v32_join_plan import CAP, geometry, selection
from sm83_v32_reuse_bound import Space, charge, kara, trace, transfers


def evaluate(tag, case, pp, weights, direct, plan, old, front, sink):
    s, L = case['S'], case['L']
    m = len(L)-1
    check(plan['tag'] == tag and m == 46, 'E_CASE')
    B, _, _, large = selection(case, pp)
    target, crt = goal(B), plan['crt']['lowerT']
    small = fallback(case, pp, old)
    groups = {}
    for w, (p, e, q) in zip(weights, pp, strict=True):
        if p <= 5778:
            groups.setdefault(p, []).append((w, small[q]))
    # ለክልኤቱ ወገን ወሰን R በበይኑ እስመ በተራ ይገብሩ።
    spaces, joins = [], []
    for u, row in enumerate(plan['rows'], 1):
        cells, x, y = geometry(case, u)
        check((u, cells, x, y) == tuple(row[k] for k in ('cut', 'cells', 'a', 'b')), 'E_PLAN')
        words = kara(x, y)
        check(potential(x, y) <= words <= row['karaWords'], 'E_TREE')
        spaces.append((Space(s, L[:u]), Space(0, L[u:][::-1])))
        joins.append(16*words)
    data = []
    for w, (p, e, q) in zip(weights, pp, strict=True):
        if p <= 5778:
            continue
        line = list(map(int, next(front).split()))
        check(e == 1 and q == p and line[0] == p and len(line) == 1+6*m, 'E_FRONT')
        values = list(zip(line[1::3], line[2::3], line[3::3], strict=True))
        left = list(trace(s, L[:-1], values[:m]))
        right = list(trace(0, L[:0:-1], values[m:]))[::-1]
        ntt = 96*min(direct.get(p, 61250), 61250)
        data.append((p, w, ntt, left, right))
    check(len(data) == 5785 and len(groups) == 757 and len(spaces) == m, 'E_SIZE')
    points = {}

    def scan(r, extra=0):
        if (r, extra) in points:
            return points[r, extra]['excessT']
        room = [(l.at(r), t.at(r)) for l, t in spaces]
        bins, cuts, digest = list(groups.values()), Counter(), sha256()
        for p, w, ntt, left, right in data:
            # ገና ኢተኀርየ p። ለነፍስ ወከፍ u መዝን ክልኤቱ ወገን ወምሕባር።
            best = None
            for i, ((a, b), l, t, k) in enumerate(zip(room, left, right, joins, strict=True)):
                price = charge(l, a)+charge(t, b)+min(k, ntt)+extra*(l[1]+t[1])
                if best is None or price < best:
                    best, pos = price, i
            u = pos+1
            cuts[u] += 1
            l, t = left[pos], right[pos]
            a, b = room[pos]
            rl, sl = transfers(l, a)
            rt, st = transfers(t, b)
            reads, spills = rl+rt, sl+st
            ops, mult = l[0]+t[0], l[1]+t[1]
            join = min(joins[pos], ntt)
            check(best == ops+16*reads+32*spills+join+extra*mult, 'E_COST')
            line = f'{tag} {r} {extra} {p} {u} {mult} {reads} {spills} {ops} {join} {best}\n'.encode('ascii')
            digest.update(line)
            sink.write(line)
            bins.append([(w, best)])
        proof = dual(target, bins)
        total = proof['lowerT']+crt
        points[r, extra] = dict(words=r, extraT=extra, dual=proof, withCRT=total,
                                excessT=total-LIMIT, bestCuts=sorted(cuts.items()),
                                pricesSHA256=digest.hexdigest())
        print(tag, r, extra, total, total-LIMIT, flush=True)
        return total-LIMIT

    high = CAP//2
    for r in (0, 1, 2, 3, 4, 16, 46, 128, 512, 1024, 2048, 4096, high):
        scan(r)
    low = 0
    check(scan(low) > 0, 'E_RANGE')
    if scan(high) <= 0:
        while high-low > 1:
            mid = (low+high)//2
            if scan(mid) > 0:
                low = mid
            else:
                high = mid
        last, unresolved = low, high
    else:
        last, unresolved = high, None
    # ፍትነተ ዋጋ ዘይትወሰክ በበብዜት ሶበ ተወህበ ኵሉ ዝክር ለዕቀት።
    for extra in (4, 8, 12, 16):
        scan(CAP//2, extra)
    rows = [points[k] for k in sorted(points)]
    core = [z['withCRT'] for z in rows if not z['extraT']]
    variant = [z['withCRT'] for z in rows if z['words'] == CAP//2]
    check(core == sorted(core, reverse=True) and variant == sorted(variant), 'E_ORDER')
    return dict(tag=tag, primes=len(data), cuts=m, perProfile=m*len(data), largeAtLeast=len(large),
                crtT=crt, lastExcluded=last, firstUnresolved=unresolved, profiles=rows)


def main():
    base, skew, plan, radix, active, old, front, prices, out = map(Path, sys.argv[1:])
    plan, radix, active = [json.loads(x.read_bytes()) for x in (plan, radix, active)]
    for x, key in ((plan, 'plan'), (radix, 'radix'), (active, 'active')):
        check(x['projectID'] == PROJECT and x['schema'] == 'sm83-v32-join-'+key+'-v1'
              and x['result'] == 'PASS', 'E_SOURCE')
    pp = powers()
    weights = [(q**GRID-1).bit_length() for p, e, q in pp]
    direct = {p: w for p, n, w in radix['eligible']}
    check(len(direct) == 91 and min(direct.values()) == 30625 and radix['pricePerStageElementT'] == 96,
          'E_RADIX')
    prev, raw = old.read_bytes(), front.read_bytes()
    check(sha256(prev).hexdigest() == active['inverseSHA256']
          and sha256(raw).hexdigest() == active['frontSHA256'], 'E_HASH')
    lines, rows = prev.splitlines(), iter(raw.splitlines())
    n = 4*len(pp)
    check(len(lines) == 2*n, 'E_LENGTH')
    with prices.open('wb') as sink:
        reports = [evaluate(tag, case, pp, weights, direct, plan['inputs'][i],
                            lines[i*n:(i+1)*n], rows, sink)
                   for i, (tag, case) in enumerate(cases(base, skew))]
    check(next(rows, None) is None, 'E_END')
    raw = prices.read_bytes()
    size = sum(len(t['profiles'])*t['primes'] for t in reports)
    check(raw.count(b'\n') == size, 'E_ROWS')
    result = dict(projectID=PROJECT, schema='sm83-v32-reuse-sweep-v1', result='PASS',
                  budgetT=LIMIT, budgetB=CAP, grid=GRID, inputs=reports,
                  traceFields='tag R extraT p cut activeProducts billedReads spills arithmeticT joinT totalT'.split(),
                  traceRows=size, traceSHA256=sha256(raw).hexdigest(),
                  targetNativeExecuted=False, fullStageAccepted=False)
    out.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
