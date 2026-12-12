# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ምርመራ ዘV ለCRT በጉድለተ ብዜት ምስለ ምርጫ ዘበበp።"""
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from math import isqrt, prod
from pathlib import Path
import json
import sys


PROJECT = 'PC-BRANCH-SM83-ASSEMBLY-GEEZ'
BASE = '40f284f669928e0da9497762a1a97f6d7d4fa823daa3b3362b711abb9b039a94'
SKEW = 'd37d71a14d7d9ee97d693eac1c04dc0352c3a3298b42ce1cf9fb07dd16fa7dd0'
LIMIT = 8426880000
GRID = 64
MAXIMUM = 65535


def require(ok, code):
    if not ok:
        raise ValueError(code)


def read(path, digest):
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == digest, 'E_HASH')
    obj = json.loads(raw)
    require(obj['projectID'] == PROJECT, 'E_PROJECT')
    return obj


def pool():
    marks = bytearray([1]) * (MAXIMUM+1)
    for i in range(2, isqrt(MAXIMUM)+1):
        if marks[i]:
            for x in range(i*i, MAXIMUM+1, i):
                marks[x] = 0
    small, large = [], []
    for p in range(MAXIMUM, 1, -1):
        if not marks[p]:
            continue
        if p >= 257:
            require(p*p > MAXIMUM, 'E_EXP')
            large.append(p)
        else:
            power = p
            while power*p <= MAXIMUM:
                power *= p
            small.append(power)
    free = prod(small)
    require((len(large), len(small), free.bit_length()) == (6488, 54, 756), 'E_POOL')
    return free, large


def multinomial(s, lengths):
    # ወስክ አሐደ ምልክተ በየጊዜሁ።
    n, value = s, 1
    for length in lengths:
        for i in range(1, length+1):
            n += 1
            value, rem = divmod(value*n, i)
            require(rem == 0, 'E_BINOMIAL')
    return value


def frontier(B, free, large):
    M = free
    for n, q in enumerate(large, 1):
        M *= q
        if M > B:
            require(M//q <= B, 'E_MIN_COUNT')
            return n, q, M
    raise ValueError('E_POOL_SHORT')


def floor_sum(y, p):
    # Σ_(0≤x<y) ⌊x/p⌋።
    turns, rest = divmod(y, p)
    return turns*(turns-1)//2*p + turns*rest


def zeros(y, k, p):
    # 0≤x<y፡ አኃዝ ዘx=0 ኢይከውን ዜሮ።
    require(0 < k < p and y+k <= p*p, 'E_ORDER')
    z = floor_sum(y+k, p) - floor_sum(k, p) - floor_sum(y, p)
    # ድግም p አኃዘ ዘውስቴቶሙ k ድኅራውያን 1 ውእቶሙ።
    word = ((1 << k)-1) << (p-k)
    width = (1+(y-1)//p)*p
    bits = word * (((1 << width)-1)//((1 << p)-1))
    count = (bits & ((1 << y)-1)).bit_count()
    require(count == z == (y//p)*k + max(0, y%p+k-p), 'E_CARRY')
    return z


def profile(s, lengths, reverse, large):
    order = lengths[::-1] if reverse else lengths
    y = 0 if reverse else s
    t = checks = 0
    saved = {}
    for j, length in enumerate(order):
        k = length-2
        # ለ1≤j≤m−2፡ 1≤x<y_j ባሕቲቱ።
        if 0 < j < len(order)-1:
            require(y >= 1, 'E_Y')
            t += y-1
            if k:
                for p in reversed(large):
                    if p >= y+k:
                        break
                    saved[p] = saved.get(p, 0) + zeros(y, k, p)
                    checks += 1
        y += length-1
    require(all(0 < z <= t for z in saved.values()), 'E_VISITS')
    return t, saved, checks


def certificate(B, n, q, M, t, saved):
    # ወሰን ለኵሉ ምርጫ ዘn+m ቍጽራት።
    # B < M q^m ∏_(p ዘተኀርየ፡ z_p>0) (p/q)።
    require(M//q <= B < M and saved and max(saved) < q, 'E_DOMAIN')
    # ለክፍለት ግበር ግራ እምታሕት፡ የማን እምላዕል።
    top = q**GRID
    weights = {p: (top//p**GRID).bit_length()-1 for p in saved}
    require(min(weights.values()) > 0, 'E_WEIGHT')
    scale = ((M << 32) + B-1)//B
    c0 = (scale**GRID-1).bit_length()-32*GRID
    c = (top-1).bit_length()
    # ኵሉ ዘዐቢይ ዋጋ ምስለ ልዋጠ q በአሐዱ p እመ ተከህለ።
    z0, p0 = max([(0, q)] + [(z, p) for p, z in saved.items() if M//q*p > B])
    require(M//q*p0 > B, 'E_WITNESS')
    # ስእነት ኢይኃልፍ መጠነ ወሰን በዘይዓቢ z_p/w_p።
    best = max(saved, key=lambda p: Fraction(saved[p], weights[p]))
    a, b = saved[best], weights[best]
    gap = b*t - a*c
    require(gap > 0, 'E_DUAL')
    tail = max(0, (a*c0-b*z0+gap-1)//gap)
    require(a*(c0+tail*c) <= b*(z0+tail*t), 'E_TAIL')
    # ለm≥tail ትርፍ ኢይኃልፍ z0። ለካልኣን m ቁጽር በአሐዱ ሰንጠረዥ።
    scores = []
    if tail:
        last = c0+(tail-1)*c
        dp = [0]*(last+1)
        for p, z in saved.items():
            w = weights[p]
            for i in range(last, w-1, -1):
                if dp[i-w]+z > dp[i]:
                    dp[i] = dp[i-w]+z
        scores = [dp[c0+m*c]-m*t for m in range(tail)]
    lower = n*t-max([z0]+scores)
    upper = n*t-z0
    require(0 < lower <= upper, 'E_INTERVAL')
    digest = sha256(''.join(f'{p} {saved[p]} {weights[p]}\n'
                            for p in sorted(saved)).encode()).hexdigest()
    return dict(cells=t, savingPrimes=len(saved), traceSHA256=digest,
                looseV=n*t-sum(saved.values()), c0=c0, c=c, maxRatioPrime=best,
                numerator=a, denominator=b, tail=tail, netUpper=scores,
                replaceQBy=p0, savedByWitness=z0, lowerV=lower, witnessV=upper,
                exact=lower == upper, lower40T=40*lower, lower64T=64*lower,
                firstIntegerTOverBudget=LIMIT//lower+1)


def small():
    large = [53, 47, 43, 41, 37, 19, 17, 13, 11, 7]
    saved = {19: 20, 17: 19, 13: 21, 11: 23, 7: 25}
    choices = [(prod(ps), sum(100-saved.get(p, 0) for p in ps))
               for size in range(len(large)+1) for ps in combinations(large, size)]
    for p in range(1, 43):
        B = 53*47*p
        target = min(cost for x, cost in choices if x > B)
        box = certificate(B, *frontier(B, 1, large), 100, saved)
        require(box['lowerV'] <= target <= box['witnessV'], 'E_SUBSETS')
    return dict(subsets=len(choices), bounds=42)


def examine(data, free, large, expected):
    s, lengths = data['S'], data['L']
    require(0 <= s and len(lengths) == 47 and s+sum(lengths) <= 5778
            and all(2 <= x <= 123 for x in lengths), 'E_SCOPE')
    B = multinomial(s, lengths)
    n, q, M = frontier(B, free, large)
    cases = {}
    profiles = [profile(s, lengths, rev, large) for rev in (False, True)]
    for mode, (t, saved, checks), prior in zip(('direct', 'mirror'), profiles, expected):
        row = certificate(B, n, q, M, t, saved)
        require(row['looseV'] == prior < row['lowerV'], 'E_PRIOR')
        cases[mode] = dict(**row, zeroChecks=checks)
    # እመ ተከህለ ምርጫ ዘተራ በነፍስ ወከፍ p።
    t = min(x[0] for x in profiles)
    ps = sorted(set(profiles[0][1]) | set(profiles[1][1]))
    saved = {p: t-min(cells-z.get(p, 0) for cells, z, _ in profiles) for p in ps}
    cases['perPrime'] = certificate(B, n, q, M, t, {p: z for p, z in saved.items() if z})
    return dict(S=s, Bbits=B.bit_length(), n=n, q=q, Mbits=M.bit_length(), cases=cases)


def main():
    base, skew, out = map(Path, sys.argv[1:])
    full, = [x for x in read(base, BASE)['full'] if x['tag'] == 'L5778']
    edge = read(skew, SKEW)
    subset = small()
    free, large = pool()
    rows = [examine(full, free, large, (244768806, 244508020)),
            examine(edge, free, large, (303112504, 129015711))]
    report = dict(schema='sm83-v32-crt-floor-v1', projectID=PROJECT,
                  result='PASS', sourceSHA256=[BASE, SKEW], grid=GRID, budgetT=LIMIT,
                  freeBits=free.bit_length(), small=subset, rows=rows,
                  targetNativeExecuted=False, fullStageAccepted=False)
    out.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    for row in rows:
        print(row['S'], row['n'], row['q'], [(m, v['lowerV'], v['witnessV'], v['tail'],
                                               v['lower64T']) for m, v in row['cases'].items()])


if __name__ == '__main__':
    main()
