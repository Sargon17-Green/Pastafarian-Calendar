# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ወሰነ ምርጫ ለበበp ወበኵሉ መፍለጢያ ወበሕብረ መስመራት።"""
from functools import lru_cache
from hashlib import sha256
from itertools import accumulate
from math import isqrt
from pathlib import Path
import json
import sys

from sm83_v32_crt_dual import GRID, LIMIT, dual, goal
from sm83_v32_crt_sweep import PROJECT, cases, check, powers
from sm83_v32_inverse_cost import parse, entry
from sm83_v32_join_plan import selection
from sm83_v32_join_qa import TRACE


def potential(a, b):
    x, y = max(a, b), min(a, b)
    return isqrt(4*x*x*y-1)+1


@lru_cache(None)
def exhaustive(a, b):
    # ኵሉ h ዘይፈቅድ ሥርዓት፡ ኅደግ ዋጋ ዘወላዲ።
    x, y = max(a, b), min(a, b)
    choices = [x*y+y+x+y-1]
    for h in range((x+1)//2, x):
        if y <= h:
            choices.append(exhaustive(h, y)+exhaustive(x-h, y))
        else:
            choices.append(2*exhaustive(h, h)+exhaustive(x-h, y-h))
    return min(choices)


def side(widths, d):
    # ይቀልል ምግዓዝ ሶበ ይመልእ ክፍል እምድኅሪት።
    return widths[-1]+2*sum(widths[-1-d::-d])


def small():
    counts = 0
    for x in range(1, 65):
        for y in range(1, x+1):
            check(exhaustive(x, y) >= potential(x, y), 'E_TREE')
            counts += 1
    blocks = 0
    for n in range(1, 48):
        widths = [1+i*(i+1) for i in range(n)]
        for d in range(1, n+1):
            dp = [0]
            for i in range(n):
                dp.append(2*widths[i]+min(dp[max(0, i+1-d):]))
            check(side(widths, d) == dp[-1]-widths[-1], 'E_GROUP')
            blocks += 1
    return dict(trees=counts, groups=blocks)


def prices(case, plan, d, arithmetic):
    s, L = case['S'], case['L']
    v = [a-1 for a in L]
    forward = list(accumulate(v, initial=s+1))
    reverse = list(accumulate(v[::-1], initial=1))
    kara, ntt = [], []
    for r in plan['rows']:
        u = r['cut']
        x, y = forward[:u], reverse[:len(L)-u]
        check((x[-1], y[-1]) == (r['a'], r['b']), 'E_SIZE')
        cells = r['cells']
        words = cells+side(x, d)+side(y, d)
        if d == 1:
            check(words == r['frontWords'], 'E_FRONT')
        k = potential(x[-1], y[-1])
        check(k <= r['karaWords'], 'E_POTENTIAL')
        base = 16*words
        if arithmetic:
            # በበሕዋስ አሐዱ ብዜት ወበበድምር እምድኅረ ቀዳሚ ክልኤ አኃዝ።
            base += 4*cells+8*(cells-x[-1]-y[-1]-(len(L)-2))
        kara.append((base+16*k, u))
        ntt.append((base, u))
    return min(kara), min(ntt)


def fallback(case, pp, lines):
    s, L = case['S'], case['L']
    m, n = len(L), len(pp)
    top = s+sum(L)-m
    table = {}
    for i, (p, e, q) in enumerate(pp):
        if p > 5778:
            break
        options = []
        for j, (rev, size) in enumerate(((True, 3), (True, 4), (False, 3), (False, 4))):
            a = parse(lines[j*n+i])
            check(a['invMax'] == 0 and a['r'] == a['stream'], 'E_SMALL')
            for tab in (True, False):
                span = top+1-(s if rev else 0)
                row = entry(a, p, e, q, 0, rev, size, m, top, span, tab)
                options.append(row['core'])
        table[q] = min(options)
    check(len(table) == 849, 'E_FALLBACK')
    return table


def examine(tag, case, pp, plan, radix, lines, weights):
    B, _, _, large = selection(case, pp)
    check(plan['tag'] == tag and plan['largeAtLeast'] == len(large), 'E_INPUT')
    direct = {r: w for r, n, w in radix['eligible']}
    minimum = min(direct.values())
    check(radix['pricePerStageElementT'] == 96 and minimum == 30625, 'E_RADIX')
    low = fallback(case, pp, lines)
    need, rows = goal(B), []
    for d in (1, 2, 3, 4, 8, 16, 47):
        for arith in (False, True):
            (k, cut), (f, other) = prices(case, plan, d, arith)
            groups = {}
            # ወስክ ውሑድ ዘክልኤ ረዳእት ወይ ኅረይ ቀጥተኛ ለp ዘይክል።
            for (p, e, q), w in zip(pp, weights, strict=True):
                price = low[q] if p <= 5778 else min(k, f+96*min(direct.get(p, 2*minimum), 2*minimum))
                groups.setdefault(p, []).append((w, price))
            proof = dual(need, list(groups.values()))
            total = proof['lowerT']+plan['crt']['lowerT']
            # ለካልእ ምስክር ንኡሳን በነጻ ወ91 ቀጥተኛ በውሑድ።
            exceptions = min(len(large), len(direct))
            loose = (exceptions*min(k, f+96*minimum)
                     +(len(large)-exceptions)*min(k, f+192*minimum))
            rows.append(dict(rowsAtMost=d, dense=arith, karaT=k, karaCut=cut, frontT=f,
                             frontCut=other, freeSmallBeforeCRT=loose, dual=proof,
                             withCRT=total, excessT=total-LIMIT))
    for i in range(2, len(rows)):
        check(rows[i]['withCRT'] <= rows[i-2]['withCRT'], 'E_MONOTONE')
    print(tag, [r['withCRT'] for r in rows])
    return dict(tag=tag, profiles=rows)


def main():
    base, skew, plan_path, radix_path, prior, output = map(Path, sys.argv[1:])
    plan, radix = [json.loads(path.read_bytes()) for path in (plan_path, radix_path)]
    for report, name in [(plan, 'plan'), (radix, 'radix')]:
        check(report['schema'] == 'sm83-v32-join-'+name+'-v1' and report['projectID'] == PROJECT
              and report['result'] == 'PASS', 'E_REPORT')
    raw = prior.read_bytes()
    pp, lines = powers(), raw.splitlines()
    check(sha256(raw).hexdigest() == TRACE and len(lines) == 8*len(pp), 'E_PRIOR')
    tiny = small()
    weights = [(q**GRID-1).bit_length() for p, e, q in pp]
    n = 4*len(pp)
    rows = [examine(tag, case, pp, plan['inputs'][j], radix, lines[n*j:n*(j+1)], weights)
            for j, (tag, case) in enumerate(cases(base, skew))]
    data = dict(projectID=PROJECT, schema='sm83-v32-join-mixed-v1', result='PASS', tiny=tiny,
                inverseSHA256=TRACE, grid=GRID, budgetT=LIMIT, inputs=rows,
                targetNativeExecuted=False, fullStageAccepted=False)
    output.write_text(json.dumps(data, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
