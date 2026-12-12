# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ወሰነ ዋጋ ለክልኤቱ ስሌት ወለምርጫ በበq።"""
from collections import defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import accumulate
from math import factorial, prod
from pathlib import Path
import json
import sys

from sm83_v32_crt_sweep import PROJECT, cases, check, powers
from sm83_v32_crt_profile import reconstruct
from sm83_v32_crt_dual import GRID, LIMIT, dual, goal, suffix
from sm83_v32_inverse_sweep import COLUMNS, ORIGIN
from sm83_v32_share_partition import optimum, prepare, zeros


def parse(line):
    values = list(map(int, line.split()))
    return dict(zip(COLUMNS, values, strict=True))


def shape(case, rev):
    L = case['L'][::-1] if rev else case['L']
    k = [t-2 for t in L]
    y = list(accumulate((t-1 for t in L), initial=0 if rev else case['S']))
    ends = [j for j in range(len(k)) if j+1 == len(k) or k[j] != k[j+1]]
    # በክልኤቱ ምእትዋት ኵሉ k ዘይደገም ተከታታይ ውእቱ።
    check(len(set(k)) == len(ends) and min(k) > 0, 'E_CONTIGUOUS')
    span = y.pop()+1
    return k, y, span, span+sum(y[j]+1 for j in ends)


def amounts(a, b, span, tab):
    key = 'table' if tab else 'step'
    io = b*(a['fill']+a['cells'] if tab else span)
    return dict(setupIO=8*a['initBytes'], setupMul=4*a['initPairs'],
                coefficientIO=8*(a[key+'Bytes']+io), coefficientMul=4*a[key+'Pairs'],
                boundaryIO=8*b*(a['reads']+a['writes']), mainMul=4*a['pairs'],
                mainAdd=4*b*a['adds'])


def entry(a, p, e, q, w, rev, size, m, top, span, tab):
    b = 1 if q <= 256 else 2
    prices = amounts(a, b, span, tab)
    core = sum(prices.values())
    credit = 4*b*min(m, a['adds'])
    # ለሥርዓተ ዘተፈለጠ ምንሣአ ትራፍ በበይኑ።
    extra = 4*(a['initRed']+a['tableRed' if tab else 'stepRed']+a['termRed']
               +a['wrap']+2*a['div'])
    arrays = 2*(a['invMax']+1) if p > 5778 else 6*(top+1)+2*e
    arrays += 2*(span+2*m+1+size+(a['peak'] if tab else size))
    return dict(p=p, e=e, q=q, w=w, r=a['r'], rev=rev, size=size, table=tab,
                arrays=arrays, prices=prices, credit=credit, extra=extra,
                core=core-credit, split=core-credit+extra)


def certificate(groups, key, target, crt):
    values = [[(a['w'], a[key]) for a in options] for options in groups]
    result = dual(target, values)
    result['withCRT'] = result['lowerT']+crt
    result['excessT'] = result['withCRT']-LIMIT
    return result


def witness(case, B, groups, key, cert):
    def merit(a):
        return cert['numerator']*a['w']-cert['denominator']*a[key], a['q']

    best = [max(options, key=merit) for options in groups]
    chosen = []
    product = 1
    for a in sorted(best, key=merit, reverse=True):
        chosen.append(a)
        product *= a['q']
        if product > B:
            break
    chosen.sort(key=lambda a: a['q'])
    _, crt = reconstruct(B, chosen, case)
    costs = {k: sum(a['prices'][k] for a in chosen) for k in chosen[0]['prices']}
    costs['distinctOps'] = sum(a['extra'] for a in chosen) if key == 'split' else 0
    costs['crtIO'] = crt['trafficT']
    total = sum(costs.values())
    check(total >= cert['withCRT'], 'E_WITNESS')
    return dict(totalT=total, componentsT=costs, moduli=len(chosen),
                small=sum(a['p'] <= 5778 for a in chosen),
                mirror=sum(a['rev'] for a in chosen),
                blocks4=sum(a['size'] == 4 for a in chosen),
                table=sum(a['table'] for a in chosen),
                arraysB=max(a['arrays'] for a in chosen)+crt['buffersBytes'], crt=crt)


def flexible(case, rev, groups, pp, weights, lines3, lines4):
    k, y, span, fill = shape(case, rev)
    m = len(k)
    plans = {d: prepare(y, k, d, -1) for d in (4, 8)}

    @lru_cache(None)
    def minimum(z, b):
        return optimum(plans[8//b], z)

    for (p, e, q), w, a, c in zip(pp, weights, lines3, lines4, strict=True):
        check(all(a[key] == c[key] for key in COLUMNS if key not in ('reads','writes','peak'))
              and a['fill'] == fill and a['cells'] == sum(y)+m, 'E_SHARED')
        b = 1 if q <= 256 else 2
        z = tuple(zeros(p, e, u, t) for u, t in zip(k, y, strict=True))
        check(sum(z) == a['zero'], 'E_ZERO')
        for size, row in ((3, a), (4, c)):
            ends = range(m-1, -1, -size)
            check(sum(y[r]+1-z[r] for r in ends) == row['reads'] and
                  sum(y[max(0, r+1-size)]+1 for r in ends) == row['writes'], 'E_BOUNDARY')
        # ዋጋ ዘወሰነ ክፍል ወዘምግዓዝ ወምኅዳገ ንባብ በ4 ቃላት።
        move = minimum(z, b)
        for tab in (True, False):
            item = entry(a, p, e, q, w, rev, 3, m, case['S']+sum(case['L'])-m, span, tab)
            # ለስሌት በበመስመር ምግዓዘ ወሰን በነጻ።
            delta = 8*b*move if tab else 0
            core = item['core']-item['prices']['boundaryIO']+delta
            # ተው ንባበ f,g,val ወብዜተ መነሻ ዘንኡሳን ከመ ይጸንዕ ውሑድ።
            relaxed = core
            if p <= 5778:
                relaxed -= 8*(a['initBytes']-2*b*(case['S']+sum(case['L'])-m+1))
                relaxed -= 8*a['tableBytes' if tab else 'stepBytes']
                relaxed -= 4*(a['initPairs']+a['tablePairs' if tab else 'stepPairs'])
            check(0 < relaxed <= core <= item['core'], 'E_RELAX')
            groups[p].append(dict(w=w, table=tab, core=core, relaxed=relaxed,
                                  split=core+item['extra'],
                                  termsOnly=relaxed+4*a['termRed']))


def process(tag, case, rows, pp, weights):
    m, s, L = len(case['L']), case['S'], case['L']
    top = s+sum(L)-m
    B = factorial(s+sum(L))//(factorial(s)*prod(map(factorial, L)))
    target = goal(B)
    crt = suffix(B, list({p: q for p, e, q in pp}.values()))
    normal, flex = defaultdict(list), defaultdict(list)
    for rev in (True, False):
        _, _, span, _ = shape(case, rev)
        modes = {}
        for size in (3, 4):
            data = modes[size] = [parse(next(rows)) for _ in pp]
            for (p, e, q), w, a in zip(pp, weights, data, strict=True):
                for tab in (True, False):
                    normal[p].append(entry(a, p, e, q, w, rev, size, m, top, span, tab))
        flexible(case, rev, flex, pp, weights, modes[3], modes[4])

    costs = {}
    for name, tab in [('table', True), ('stream', False), ('either', None)]:
        groups = [[a for a in g if tab is None or a['table'] == tab] for g in normal.values()]
        bounds = {}
        for key in ('core', 'split'):
            cert = certificate(groups, key, target, crt['lowerT'])
            bounds[key] = dict(bound=cert, witness=witness(case, B, groups, key, cert))
        sizes = {}
        for size in (3, 4):
            selected = [[a for a in g if a['size'] == size] for g in groups]
            sizes[str(size)] = certificate(selected, 'core', target, crt['lowerT'])
        allowed = [[a for a in g if tab is None or a['table'] == tab] for g in flex.values()]
        loose = {key: certificate(allowed, key, target, crt['lowerT'])
                 for key in ('relaxed', 'termsOnly', 'core', 'split')}
        for key in ('core', 'split'):
            check(loose[key]['withCRT'] <= bounds[key]['bound']['withCRT'], 'E_ORDER')
        costs[name] = dict(sizes=sizes, fixed=bounds, flexible=loose)
        print(tag, name, [v['withCRT'] for v in sizes.values()],
              [v['bound']['withCRT'] for v in bounds.values()],
              [v['withCRT'] for v in loose.values()])
    return dict(tag=tag, crt=crt, results=costs)


def main():
    base, skew, source, trace, out = map(Path, sys.argv[1:])
    src = json.loads(source.read_bytes())
    raw = trace.read_bytes()
    check(src['projectID'] == PROJECT and src['schema'] == 'sm83-v32-inverse-sweep-v1'
          and src['result'] == 'PASS' and src['columns'] == COLUMNS and src['shareSHA256'] == ORIGIN
          and src['traceSHA256'] == sha256(raw).hexdigest(), 'E_SOURCE')
    rows, pp = iter(raw.splitlines()), powers()
    weights = [(q**GRID-1).bit_length() for _, _, q in pp]
    results = [process(tag, case, rows, pp, weights) for tag, case in cases(base, skew)]
    check(next(rows, None) is None, 'E_END')
    report = dict(projectID=PROJECT, schema='sm83-v32-inverse-cost-v1', result='PASS',
                  traceSHA256=src['traceSHA256'], grid=GRID, budgetT=LIMIT, budgetB=98134,
                  rows=results, targetNativeExecuted=False, fullStageAccepted=False)
    out.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
