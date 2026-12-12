# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ውሑድ ዋጋ ለዕፀ ድምር ወለምግዓዝ በክፍል በበይኑ።"""
from collections import Counter, defaultdict
from hashlib import sha256
from math import comb
from pathlib import Path
import json
import sys

from sm83_v32_crt_dual import GRID, LIMIT, dual, goal, suffix
from sm83_v32_crt_sweep import PROJECT, cases, check, powers
from sm83_v32_reuse_audit import certificate, costs


INVERSE = '7908736dde91268ad2e0d411990cf11a5dcbc501e8d8602af76238e3f8908bdd'
NZ = '4bcb37e7c489f4573ad78a11ffc480adde9387efa5f27f0b1c6b82b70e3c84d9'
BLOCKS = (1, 2, 4, 8, 16, 32)


def trees(p, stop):
    # እምኵሉ ዕፅ ዕቀብ ትራፈ ድምር፡ ቍጽረ ቈጽል ዘኢኮነ ዜሮ ወቍጽረ ድምር ዘተመዘነ።
    rows = [None, Counter((v, int(v != 0), 0) for v in range(p))]
    states = total = mixed = tight = 0
    for n in range(2, stop+1):
        row = Counter()
        for k in range(1, n):
            for (a, h, u), left in rows[k].items():
                for (b, g, v), right in rows[n-k].items():
                    row[(a+b) % p, h+g, u+v+int(a != 0 and b != 0)] += left*right
        rows.append(row)
        # ናድይ ኵሎ ቅርጸ ዕፅ ምስለ ኵሉ ምርጫ ዘቈጽል፡ ዜሮ ምስሌሆሙ።
        shapes = comb(2*n-2, n-1)//n
        check(sum(row.values()) == shapes*p**n, 'E_SHAPES')
        check(sum(count for (r, h, c), count in row.items() if not h) == shapes, 'E_ZEROS')
        for (r, h, paid), count in row.items():
            # አሐዱ ድምር በብዙኅ ያነእስ ክልኤ ቍጽራተ ዘኢኮኑ ዜሮ።
            check(2*paid >= h-int(r != 0) and paid >= h//2, 'E_ADD')
            states += 1
            total += count
            if 0 < h < n:
                mixed += count
            if paid == h//2:
                tight += count
    # በp=2 ኵሉ 1+1 ይከውን ዜሮ፡ ነፍስ ወከፍ ዕፅ ይመዓረይ ምስለ ወሰኑ።
    check(0 < mixed < total and (tight == total if p == 2 else 0 < tight < total), 'E_TREE_COVERAGE')
    return dict(p=p, minLeaves=2, maxLeaves=stop, states=states,
                labelledTrees=total, mixedZeroTrees=mixed, tightTrees=tight)


def side(initial, lengths, values):
    y = initial
    work = 0
    for j, (t, fields) in enumerate(zip(lengths, values, strict=True)):
        n, pairs, adds, nz, fresh, links = fields
        check(0 <= fresh <= n <= nz <= pairs <= 4*n and n <= y
              and 0 <= adds <= links <= (y-lengths[j-1]+1 if j else 0), 'E_NZ')
        work += 4*nz + 4*(nz-n) + 8*adds
        # በj=0 ኵሉ c ዘኢኮነ ዜሮ። ድኅረዚ d=0 ወብዜታት ዘተቈጽሩ ኢኮኑ ዜሮ።
        # እመ ተቈጽረ d=0 በብዜት ኢይትደገም። በfactorial ኢይትወለጥ ዜሮ።
        h = y+1 if j == 0 else max(1, n)
        yield work, y+1, h
        y += t-1


def words(x, y, block):
    return 2*y+(2*x-1)*((y+block-1)//block)


def analyze(tag, case, pp, weights, old, trace):
    s, L = case['S'], case['L']
    m = len(L)-1
    bound, top = 1, s
    for length in L:
        top += length
        bound *= comb(top, length)
    check(m == 46 and top <= 5778, 'E_INPUT')
    need = goal(bound)
    crt = suffix(bound, list({p: q for p, e, q in pp}.values()))
    small = defaultdict(list)
    for p, q, price in costs(s, L, pp, old):
        small[p].append((weights[q], price))
    check(len(small) == 757, 'E_SMALL')
    labels = ['add8', 'add4']+['block'+str(b) for b in BLOCKS]
    groups = {k: list(small.values()) for k in labels}
    hist = {k: Counter() for k in labels}
    stamps = {k: sha256() for k in labels}
    count = 0
    for p, e, q in pp:
        if p <= 5778:
            continue
        fields = list(map(int, next(trace).split()))
        check(fields[0] == p == q and e == 1 and len(fields) == 1+12*m, 'E_FIELDS')
        rows = [fields[i:i+6] for i in range(1, len(fields), 6)]
        left = side(s, L[:-1], rows[:m])
        right = list(side(0, L[:0:-1], rows[m:]))[::-1]
        best = {}
        for u, ((t, x, a), (v, y, b)) in enumerate(zip(left, right, strict=True), 1):
            # ለነፍስ ወከፍ ዘኢኮነ ዜሮ በአፍአ ሀሎ ዕፅ በውስጥ።
            # በበመፍለጢያ ኅረይ ዘይነእስ እምክልኤቱ ተራ ቅድመ ምርጫ ዘp።
            paid = min(a*(b//2), b*(a//2))
            io = [16*min(words(x, y, d), words(y, x, d)) for d in BLOCKS]
            for k, charge in zip(labels, [8*paid, 4*paid, *io], strict=True):
                item = t+v+charge, u, charge
                if k not in best or item < best[k]:
                    best[k] = item
        for k, (price, u, extra) in best.items():
            groups[k].append([(weights[p], price)])
            hist[k][u] += 1
            stamps[k].update(f'{p} {u} {price-extra} {extra} {price}\n'.encode('ascii'))
        count += 1
    check(count == 5785, 'E_PRIMES')
    profiles = {}
    for k in labels:
        proof = dual(need, groups[k])
        lower = certificate(need, groups[k], proof)
        total = lower+crt['lowerT']
        profiles[k] = dict(dual=proof, withCRT=total, excessT=total-LIMIT,
                           bestCuts=sorted(hist[k].items()), bestSHA256=stamps[k].hexdigest())
        print(tag, k, lower, total, total-LIMIT)
    check(profiles['add8']['withCRT'] >= profiles['add4']['withCRT'], 'E_RATE')
    traffic = [profiles['block'+str(b)]['withCRT'] for b in BLOCKS]
    check(traffic == sorted(traffic, reverse=True), 'E_BLOCKS')
    return dict(tag=tag, primes=count, cuts=m, ordersPerProfile=count*m*2,
                crtT=crt['lowerT'], profiles=profiles)


def main():
    base, skew, inv, nz, output = map(Path, sys.argv[1:])
    prev, raw = inv.read_bytes(), nz.read_bytes()
    check(sha256(prev).hexdigest() == INVERSE and sha256(raw).hexdigest() == NZ, 'E_TRACE')
    tiny = [trees(p, 8) for p in (2, 3, 5, 7)]
    print(sum(t['states'] for t in tiny), sum(t['labelledTrees'] for t in tiny))
    pp = powers()
    weights = {q: (q**GRID-1).bit_length() for p, e, q in pp}
    old, trace = prev.splitlines(), iter(raw.splitlines())
    n = 4*len(pp)
    check(len(old) == 2*n, 'E_INVERSE')
    results = [analyze(tag, c, pp, weights, old[i*n:(i+1)*n], trace)
               for i, (tag, c) in enumerate(cases(base, skew))]
    check(next(trace, None) is None, 'E_END')
    result = dict(projectID=PROJECT, schema='sm83-v32-dot-floor-v1', result='PASS',
                  budgetT=LIMIT, grid=GRID, inverseSHA256=INVERSE, nzSHA256=NZ,
                  tiny=tiny, bestFields='p cut binaryT chargeT totalT'.split(),
                  inputs=results, targetNativeExecuted=False, fullStageAccepted=False)
    output.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
