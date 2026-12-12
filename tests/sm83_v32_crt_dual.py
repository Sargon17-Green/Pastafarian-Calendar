# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ምስክረ ወሰን ለበበp፡ በቍጽር ምሉእ ባሕቲቱ።"""
import json
from hashlib import sha256
from itertools import accumulate, product
from math import comb, prod
from pathlib import Path
import sys

from sm83_v32_crt_sweep import PROJECT, cases, check, powers


GRID = 4096
DEN = 16384
LIMIT = 8426880000


def goal(bound):
    # ቀዳምያን 32 አኃዝ። እመ M>B ውእቱ Σ⌈GRID log₂ q⌉ > GRID log₂ B።
    k = max(0, bound.bit_length()-32)
    return ((bound >> k)**GRID).bit_length()+k*GRID


def suffix(bound, maxima):
    # ቅድመ ድኅራውያን j ትራፋት ዘይተርፍ M ይዐቢ እምB/Q_j።
    b = bound
    lengths = [(b+1).bit_length()]
    for q in sorted(maxima, reverse=True):
        b //= q
        lengths.append((b+1).bit_length())
        if b == 0:
            break
    check(b == 0, 'E_CAPACITY')
    widths = [(t+7)//8 for t in lengths]
    count = sum(4*old+2*new for old, new in zip(widths[1:], widths[:-1]))
    trace = ''.join(f'{x}\n' for x in widths).encode('ascii')
    return dict(moduliAtLeast=len(widths)-1, widthsSHA256=sha256(trace).hexdigest(),
                ioBytes=count, lowerT=count*8)


def dual(required, groups):
    # max(0, λw−T) እምኵሉ e ለአሐዱ p፡ ኅረይ ዐቢየ።
    def inspect(num):
        discount = support = 0
        for options in groups:
            best = wbest = 0
            for w, price in options:
                diff = w*num-price*DEN
                if diff > best or (diff == best and w > wbest):
                    best, wbest = diff, w
            discount += best
            support += wbest
        lower = (num*required-discount+DEN-1)//DEN
        return lower, num, support, discount

    a, b = 0, max(1, max(c*DEN//w for group in groups for w, c in group)+1)
    while a+1 < b:
        mid = (a+b)//2
        if inspect(mid)[2] >= required:
            b = mid
        else:
            a = mid
    low, high = inspect(a), inspect(b)
    check(low[2] < required <= high[2], 'E_DUAL_RANGE')
    lower, num, support, discount = max(low, high)
    # ምርመራ በምልኡ ለነፍስ ወከፍ ምርጫ።
    offsets = [max([0]+[num*w-DEN*c for w, c in g]) for g in groups]
    check(sum(offsets) == discount and DEN*(lower-1) < required*num-discount <= DEN*lower,
          'E_INEQUALITY')
    return dict(need=required, numerator=num, denominator=DEN, discount=discount,
                support=support, lowerT=lower)


def tiny():
    mods = [(2, 4, 8, 16), (3, 9, 27), (5, 25), (7, 49), (11,), (13,)]
    costs = [[((q**GRID-1).bit_length(), 30+(q*127)%43) for q in g] for g in mods]
    samples = []
    for pick in product(*(range(-1, len(g)) for g in mods)):
        x = 1
        t = read = 0
        for i, k in enumerate(pick):
            if k == -1:
                continue
            old = (x.bit_length()+7)//8
            x *= mods[i][k]
            t += costs[i][k][1]
            read += 4*old+2*((x.bit_length()+7)//8)
        samples.append((x, t, 8*read))
    tests = 0
    for B in (1, 4, 7, 49, 127, 255, 256, 257, 65535, 65536, 99701, 2600000):
        a = dual(goal(B), costs)['lowerT']
        b = suffix(B, [max(g) for g in mods])['lowerT']
        feasible = [(t, s) for x, t, s in samples if x > B]
        check(feasible and all(a <= t and b <= s for t, s in feasible), 'E_SUBSET')
        tests += len(feasible)
    return dict(subsets=len(samples), feasibleChecks=tests)


def schedule(case, rev):
    v = [x-1 for x in case['L']]
    if rev:
        v.reverse()
    y = list(accumulate(v, initial=0 if rev else case['S']))
    # ጽሕፈት ዘR_m ወዘመነሻ c በዘይትለወጥ k።
    stores = y[-1]+1
    last = None
    for j in range(len(v)-1, -1, -1):
        if last != v[j]:
            stores += y[j]+1
            last = v[j]
    return sum(y[:-1])+len(v), stores, len(v)


def prices(values, shape, b):
    _, cells, zero, _, _, _, mult, _, add, *_ = values
    actual, stores, m = shape
    check(actual == cells and 0 <= add <= cells-zero <= cells, 'E_SCOPE')
    # ለነፍስ ወከፍ ምልክት አሐዱ ድምር በነጻ።
    free = b*(8*(stores+3*cells-zero)+4*max(0, add-m))
    return free, free+4*mult


def prove(tag, case, prior, raw, pp, weights, maxima):
    s = case['S']
    B = 1
    for length in case['L']:
        s += length
        B *= comb(s, length)
    check(sha256(format(B, 'x').encode()).hexdigest() == prior['boundSHA256'], 'E_B')
    shapes = [schedule(case, rev) for rev in (True, False)]
    groups = [{}, {}]
    n = len(pp)
    for i, ((p, e, q), w) in enumerate(zip(pp, weights, strict=True)):
        options = [prices(list(map(int, raw[i+k*n].split())), sh, 1 if q <= 256 else 2)
                   for k, sh in enumerate(shapes)]
        for j, table in enumerate(groups):
            table.setdefault(p, []).append((w, min(opt[j] for opt in options)))
    base, unit = [dual(goal(B), list(table.values())) for table in groups]
    cf = suffix(B, maxima)
    check(cf['lowerT'] <= prior['crt']['trafficT'] and cf['lowerT'] >= prior['crtFloor']['lowerT']
          and prior['costFloors']['freeMulT']['lowerT'] <= base['lowerT'] <= prior['sums']['freeMulT']
          and unit['lowerT'] <= prior['sums']['freeMulT']+4*prior['sums']['products'], 'E_RANGE')
    total = base['lowerT']+cf['lowerT']
    return dict(tag=tag, freeMul=base, oneOp=unit, crt=cf, lowerWithFreeMulT=total,
                excessT=total-LIMIT, oneOpWithoutCRTexcessT=unit['lowerT']-LIMIT)


def main():
    base, skew, profile, sweep, out = map(Path, sys.argv[1:])
    prior = json.loads(profile.read_bytes())
    raw = sweep.read_bytes()
    check(prior['projectID'] == PROJECT and prior['schema'] == 'sm83-v32-crt-profile-v1'
          and prior['transcriptSHA256'] == sha256(raw).hexdigest(), 'E_TRACE')
    pp = powers()
    maxima = list({p: q for p, e, q in pp}.values())
    weights = [(q**GRID-1).bit_length() for p, e, q in pp]
    lines = raw.splitlines()
    span = 2*len(pp)
    check(len(lines) == span*2, 'E_LENGTH')
    rows = [prove(tag, c, prior['rows'][i], lines[i*span:(i+1)*span], pp, weights, maxima)
            for i, (tag, c) in enumerate(cases(base, skew))]
    report = dict(projectID=PROJECT, schema='sm83-v32-crt-dual-v1', result='PASS',
                  budgetT=LIMIT, grid=GRID, small=tiny(), rows=rows,
                  targetNativeExecuted=False, fullStageAccepted=False)
    out.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    for r in rows:
        print(r['tag'], r['lowerWithFreeMulT'], r['excessT'], r['oneOpWithoutCRTexcessT'])


if __name__ == '__main__':
    main()
