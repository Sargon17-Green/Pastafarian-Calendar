# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ምርመራ ዘወሰነ ብዜት ወዕቀት በቍጽር ምሉእ።"""
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
import sys

from sm83_v32_crt_sweep import PROJECT, check
from sm83_v32_join_mixed import exhaustive
from sm83_v32_reuse_bound import Space, charge, kara, trace
from sm83_v32_reuse_flow import savings


def tree():
    # f(2r)=3f(r)/2፡ f(2r+1) እኩለ ድምረ ወሰናት። ምልክት ዘፍልጠት በአሐዱ መክፈሊ።
    stop = 5778
    scale = 4**((2*stop).bit_length()-1)
    f = [0, 2*scale]
    for n in range(2, 2*stop+1):
        a, b = n//2, (n+1)//2
        value, rem = divmod(3*(f[a]+f[b]), 4)
        check(rem == 0, 'E_FRACTION')
        f.append(value)
    for n in range(1, stop+1):
        check(0 < f[n+1]-f[n] <= f[n]-f[n-1], 'E_SLOPE')
        check(2*f[2*n] == 3*f[n] and f[n] <= (n+1)*scale, 'E_DOUBLE')
        check(f[n]**2 >= 4*n*scale**2, 'E_SQRT')
        check(kara(scale, n) == f[n], 'E_UNIT')
        for x in (n, stop):
            lower = (x*f[n]+scale-1)//scale
            check(kara(x, n) == kara(n, x) == lower, 'E_ROUND')

    def cost(x, y):
        return max(x, y)*f[min(x, y)]

    shapes = two = three = tight = 0
    for x in range(1, 129):
        for y in range(1, x+1):
            lower = cost(x, y)
            bound = kara(x, y)
            optimum = exhaustive(x, y)
            check((bound-1)*scale < lower <= bound*scale and bound <= optimum,
                  ('E_MIN', x, y))
            tight += bound == optimum
            shapes += 1
            for h in range((x+1)//2, x):
                if y <= h:
                    parts = cost(h, y)+cost(x-h, y)
                    two += 1
                else:
                    parts = 2*cost(h, h)+cost(x-h, y-h)
                    three += 1
                check(lower <= parts, ('E_STEP', x, y, h))
    check(shapes == 8256 and two and three, 'E_TREES')
    return dict(limit=stop, denominator=scale, slopeChecks=stop, doublingChecks=stop,
                throughX=128, shapes=shapes, equalToMinimum=tight,
                twoChildren=two, threeChildren=three)


def schedules():
    # ክልኤ k ዘይደገሙ፡ ይከውኑ ዘይትላለፉ ወዘይትከታተሉ።
    for s in (0, 4):
        for rows in sorted(set(permutations((3, 3, 4, 4)))):
            yield s, (2, *rows, 3, 4)
    yield 0, (2, 3, 3, 123, 123)
    yield 1, (4, 5, 3, 2, 5, 6, 3, 5)


def profile(s, lengths, mask):
    # ለፍትነተ ልክዕ ባሕቲቱ፡ ዕቀት ዘይትኀደግ በምርጫ ዘርእሱ ለብዜት ወለድምር።
    y = [s+sum(t-1 for t in lengths[:j]) for j in range(len(lengths))]
    rows = [[0, 0, 0] for _ in lengths]
    intervals, last, ids = [], {}, {}
    for d in range(y[-1]+1):
        for j, end in enumerate(y):
            if d > end:
                continue
            pos = len(ids)
            ids[d, j] = pos
            k, x = lengths[j]-2, end-d
            product, carry = (
                (True, True), (True, False), (False, True),
                (j % 3 != 0, d % 2 == 0), ((x+j) % 4 != 0, (j+d) % 3 != 1),
                (x % 3 == 1, d == 1 or d == y[j-1]),
                (d < 3 or x < 3, j % 2 == 1),
            )[mask]
            if j and k and x and product:
                rows[j][0] += 1
                rows[j][1] += 1 << ((x+2*j) % 3)
                key = k, x
                if key in last:
                    intervals.append((last[key], pos, 16))
                last[key] = pos
            if j and 0 < d <= y[j-1] and carry:
                rows[j][2] += 1
                intervals.append((ids[d-1, j], pos, 32))
    return len(ids), rows, intervals


def sharing():
    digest = sha256()
    tests = shapes = patterns = equal = gap = 0
    seen = set()
    for s, lengths in schedules():
        space = Space(s, lengths)
        check(len(space.buckets) == 2, 'E_BUCKETS')
        shapes += 1
        for mask in range(7):
            n, rows, intervals = profile(s, lengths, mask)
            key = n, tuple(map(tuple, rows)), tuple(intervals)
            if key in seen:
                continue
            seen.add(key)
            patterns += 1
            machine = list(trace(s, lengths, rows))[-1]
            reads, pairs, links = map(sum, zip(*rows, strict=True))
            arithmetic = 4*pairs+8*links
            check(machine[:3] == (arithmetic, reads, links), 'E_ARITHMETIC')
            base = arithmetic+16*reads+32*links
            prior = last = base
            for r in range(9):
                exact = base-savings(n, intervals, r)
                estimate = charge(machine, space.at(r))
                check(arithmetic <= estimate <= exact <= last and estimate <= prior, ('E_ROOM', s, lengths, mask, r))
                check(r or estimate == base, 'E_EMPTY')
                prior, last = estimate, exact
                gap = max(gap, exact-estimate)
                tests += 1
                equal += exact == estimate
                digest.update(f'{s} {lengths} {mask} {r} {estimate} {exact}\n'.encode('ascii'))
    check(0 < equal < tests and patterns == len(seen), 'E_BOUNDS')
    return dict(shapes=shapes, masks=7, uniqueProfiles=patterns, words=list(range(9)),
                capacityChecks=tests, equal=equal, strict=tests-equal, maxGapT=gap,
                comparisonsSHA256=digest.hexdigest())


def main():
    output, = map(Path, sys.argv[1:])
    trees = tree()
    space = sharing()
    report = dict(projectID=PROJECT, schema='sm83-v32-reuse-proof-v1', result='PASS',
                  kara=trees, synthetic=space, targetNativeExecuted=False, fullStageAccepted=False)
    output.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    print(trees['shapes'], trees['twoChildren']+trees['threeChildren'],
          space['capacityChecks'], space['equal'], space['strict'])


if __name__ == '__main__':
    main()
