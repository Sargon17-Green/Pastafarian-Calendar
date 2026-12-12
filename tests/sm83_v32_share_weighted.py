# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ለL5778 ወሰነ ምክፋለ ንባብ በሚዛነ በበq።"""
from functools import lru_cache
from hashlib import sha256
from itertools import accumulate
from math import factorial, prod
from pathlib import Path
import json
import sys

from sm83_v32_crt_dual import GRID, LIMIT, dual, goal, suffix
from sm83_v32_crt_sweep import PROJECT, check, powers, source
from sm83_v32_share_window import BASE, PAIR, projection, greedy, sweep, intervals


def main():
    base, prior, trace, window, out = map(Path, sys.argv[1:])
    case, = [c for c in source(base, BASE)['full'] if c['tag'] == 'L5778']
    ref = source(prior, PAIR)
    raw = trace.read_bytes()
    check(sha256(raw).hexdigest() == ref['pairSHA256'], 'E_TRACE')
    data = json.loads(window.read_bytes())
    check(data['projectID'] == PROJECT and data['result'] == 'PASS'
          and data['schema'] == 'sm83-v32-share-window-v1', 'E_WINDOW')
    pp = powers()
    weights = [(q**GRID-1).bit_length() for p, e, q in pp]
    n = len(pp)
    lines = raw.splitlines()
    check(len(lines) == 4*n, 'E_SIZE')
    L = case['L']
    check(case['S'] == 0 and L == [123]*46+[120], 'E_DOMAIN')
    B = factorial(sum(L))//prod(map(factorial, L))
    target = goal(B)
    cf = suffix(B, list({p: q for p, e, q in pp}.values()))['lowerT']
    check(cf == data['crtLowerT'], 'E_CRT')
    geometries, costs = [], []
    for mode, offset in [('direct', 3*n), ('mirror', 2*n)]:
        v = [a-1 for a in (L if mode == 'direct' else L[::-1])]
        y = list(accumulate(v, initial=0))
        edges = intervals(v, y, sweep(y))
        profile, = [r for r in data['modes'] if r['mode'] == mode]
        check(len(edges) == profile['possibleHits'] and
              all(a[0] < b[0] for a, b in zip(edges, edges[1:])), 'E_ORDER')
        geometries.append((v, y, edges))
        prices = []
        for (_, _, q), line in zip(pp, lines[offset:offset+n], strict=True):
            _, cells, _, _, _, _, pairs, adds, fill, _, _ = map(int, line.split())
            b = 1 if q <= 256 else 2
            check(cells == profile['cells'] and fill == profile['fill'], 'E_SCOPE')
            prices.append(8*b*(cells+fill)+4*b*max(0, adds-len(L))+4*pairs)
        costs.append(prices)

    @lru_cache(None)
    def hits(order, count):
        if order == 'any':
            return [projection(v, y, count) for v, y, _ in geometries]
        return [greedy(edges, count)[0] for _, _, edges in geometries]

    # ናጻ ይኹን ኵሉ ምግዓዘ R። ለq≤256 ይትዐቀቡ ክልኤ ትራፋት በአሐዱ መካን።
    @lru_cache(None)
    def assess(order, d):
        credits = {b: hits(order, 2*d//b) for b in (1, 2)}
        table = {}
        for i, (p, e, q) in enumerate(pp):
            b = 1 if q <= 256 else 2
            best = min(costs[j][i]-8*b*credits[b][j] for j in (0, 1))
            check(best >= 0, 'E_SIGN')
            table.setdefault(p, []).append((weights[i], best))
        bound = dual(target, list(table.values()))
        return dict(words=d, hits1B=credits[1], hits2B=credits[2], **bound,
                    withCRT=cf+bound['lowerT'], excessT=cf+bound['lowerT']-LIMIT)

    results = {}
    for order, high in [('any', 123), ('sweep', max(m['peakSlots'] for m in data['modes']))]:
        low = 0
        check(assess(order, low)['lowerT'] == data['noR'], 'E_BASE')
        check(assess(order, high)['excessT'] <= 0, 'E_HIGH')
        while high-low > 1:
            mid = (high+low)//2
            if assess(order, mid)['excessT'] > 0:
                low = mid
            else:
                high = mid
        sample = [assess(order, i) for i in sorted({0, 1, 2, 3, 4, 8, 16, 32, 64, low, high})]
        check(all(x['withCRT'] >= y['withCRT'] for x, y in zip(sample, sample[1:])), 'E_MONO')
        results[order] = dict(lastExcluded=assess(order, low), firstUnresolved=assess(order, high),
                              sensitivity=[[c['words'], c['withCRT']] for c in sample])
        print(order, low, assess(order, low)['withCRT'], high, assess(order, high)['withCRT'])
    result = dict(projectID=PROJECT, schema='sm83-v32-share-weighted-v1', result='PASS',
                  tag='L5778', budgetT=LIMIT, grid=GRID, crtLowerT=cf, cases=results,
                  targetNativeExecuted=False, fullStageAccepted=False)
    out.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
