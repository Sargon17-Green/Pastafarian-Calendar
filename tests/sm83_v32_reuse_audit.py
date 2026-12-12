# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ምርመራ ለማኅተማተ ዋጋ ወለውሑድ ዘምሕባረ ክፍላት በካልእ ፍኖት።"""
from collections import defaultdict
from hashlib import sha256
from math import comb, isqrt
from pathlib import Path
import json
import sys

from sm83_v32_crt_sweep import PROJECT, cases, check, powers
from sm83_v32_crt_dual import LIMIT, dual


def costs(s, lengths, rows, lines):
    top = s+sum(lengths)-len(lengths)
    totals = []
    for i, (prime, exp, q) in enumerate(rows):
        if prime > 5778:
            break
        b = 1+(q > 256)
        opts = []
        for j in range(4):
            fields = list(map(int, lines[j*len(rows)+i].split()))
            (a, a2, cells, _, _, _, _, pairs, adds, reads, writes, inv,
             _, _, _, fill, _, init_pairs, _, init_bytes, tab_pairs,
             _, tab_bytes, step_pairs, _, step_bytes) = fields
            check(a == a2 and inv == 0, 'E_SMALL')
            common = init_pairs+pairs+b*max(0, adds-len(lengths))+2*(init_bytes+b*(reads+writes))
            span = top+1-(s if j < 2 else 0)
            opts.extend((common+tab_pairs+2*(tab_bytes+b*(fill+cells)),
                         common+step_pairs+2*(step_bytes+b*span)))
        totals.append((prime, q, 4*min(opts)))
    return totals


def certificate(need, groups, cert):
    num, den = cert['numerator'], cert['denominator']
    check(den > 0 and num >= 0 and cert['need'] == need, 'E_TARGET')
    credit = sum(min([0]+[den*price-num*weight for weight, price in g]) for g in groups)
    lower = -((-(num*need+credit))//den)
    check(-credit == cert['discount'] and cert['lowerT'] == lower, 'E_CERT')
    return lower


def inspect(tag, case, pp, w, old, stream, radix, result, swept, trace):
    L, s = case['L'], case['S']
    k = len(L)-1
    a, y = 1, s
    for t in L:
        a *= comb(y+t, t)
        y += t
    shift = a.bit_length()-32
    need = ((a >> shift)**4096).bit_length()+4096*shift
    small = defaultdict(list)
    for p, q, price in costs(s, L, pp, old):
        small[p].append((w[q], price))
    check(len(small) == 757 and len(pp) == 6634, 'E_GROUPS')
    base = list(small.values())
    large = [p for p, e, q in pp if p > 5778]
    digest = sha256()
    # መዝገብ በተራ ፍለጋ፡ ፍሬ በተራ መጠን። አሐብር በ(R, extra)።
    pending = {(z['words'], z['extraT']): z for z in swept['profiles']}
    check(len(pending) == len(swept['profiles']), 'E_DUPLICATE')
    for _ in swept['profiles']:
        part = sha256()
        bins = base.copy()
        for p in large:
            line = next(trace)
            part.update(line)
            digest.update(line)
            name, *fields = line.split()
            r, extra, prime, cut, mult, reads, spills, work, join, total = map(int, fields)
            if p == large[0]:
                check((r, extra) in pending, 'E_PROFILE')
                profile = pending.pop((r, extra))
            bins.append([(w[p], total)])
            check(name.decode() == tag and (r, extra, prime) == (profile['words'], profile['extraT'], p)
                  and 1 <= cut <= k and 0 <= reads <= mult and spills >= 0
                  and total == work+join+extra*mult+16*(reads+2*spills), 'E_PRICE')
        check(part.hexdigest() == profile['pricesSHA256'], 'E_DIGEST')
        value = certificate(need, bins, profile['dual'])+swept['crtT']
        check(value == profile['withCRT'] == profile['excessT']+LIMIT, 'E_COST')
    check(not pending, 'E_UNSEEN')
    # እምርዝመተ ሠንጠረዥ ባሕቲቱ፡ ዘእንበለ ስሌተ ዕፅ።
    sizes = [(1+s+sum(L[:u-1])-(u-1), 1+sum(L[u+1:])-(k-u)) for u in range(1, k+1)]
    factors = [16*(isqrt(4*max(x, y)**2*min(x, y)-1)+1) for x, y in sizes]
    weak, unpriced = [], []
    for p in large:
        row = list(map(int, next(stream).split()))
        check(row[0] == p and len(row) == 1+12*k, 'E_NZ')
        costs_by_row = [4*(2*row[i+3]-row[i]+2*row[i+2]) for i in range(1, len(row), 6)]
        left, right = costs_by_row[:k], costs_by_row[k:]
        current = left[0]+sum(right)
        work = [current]
        for j in range(1, k):
            current += left[j]-right[-j]
            work.append(current)
        low = min(c+min(f, 96*min(61250, radix.get(p, 61250)))
                  for c, f in zip(work, factors, strict=True))
        weak.append([(w[p], low)])
        unpriced.append(work)
    cert = result['profiles']['binaryWeak']['dual']
    lower = certificate(need, base+weak, cert)
    check(lower > LIMIT and len(large) == 5785, 'E_BINARY')
    # ለስሌት ዘይሰጥ አሐደ ቍጽረ፡ በn=x+y−1 ልክዕ ዋጋሁ።
    scans = {}

    def price(h):
        if h not in scans:
            tax = [16*h*(x+y-1) for x, y in sizes]
            groups = base+[[(w[p], min(a+b for a, b in zip(work, tax, strict=True)))]
                           for p, work in zip(large, unpriced, strict=True)]
            proof = dual(need, groups)
            total = certificate(need, groups, proof)+swept['crtT']
            scans[h] = dict(units=h, dual=proof, withCRT=total, excessT=total-LIMIT)
        return scans[h]['excessT']

    lo, hi = 0, 1
    check(price(0) <= 0, 'E_ZERO')
    while price(hi) <= 0:
        hi *= 2
        check(hi <= 1024, 'E_MAX')
    while hi-lo > 1:
        mid = (hi+lo)//2
        if price(mid) > 0:
            hi = mid
        else:
            lo = mid
    print(tag, lower, [(i, scans[i]['withCRT']) for i in (0, lo, hi)])
    return dict(tag=tag, binaryWeakBeforeCRT=lower, priceProfiles=len(swept['profiles']),
                priceRows=len(swept['profiles'])*len(large), partitionSHA256=digest.hexdigest(),
                lastUnresolved=lo, firstExcluded=hi, costs=[scans[i] for i in sorted(scans)])


def main():
    base, skew, inv, radix, sweep, byte, prices, nz, out = map(Path, sys.argv[1:])
    radix, sweep, byte = [json.loads(p.read_bytes()) for p in (radix, sweep, byte)]
    for path, report in ((prices, sweep), (nz, byte)):
        check(sha256(path.read_bytes()).hexdigest() == report['traceSHA256']
              and report['result'] == 'PASS' and report['projectID'] == PROJECT, 'E_HASH')
    pp, lines = powers(), inv.read_bytes().splitlines()
    w = {q: (q**4096-1).bit_length() for p, e, q in pp}
    n = 4*len(pp)
    direct = {p: weight for p, length, weight in radix['eligible']}
    with nz.open('rb') as stream, prices.open('rb') as trace:
        data = [inspect(tag, c, pp, w, lines[i*n:(i+1)*n], stream, direct,
                        byte['inputs'][i], sweep['inputs'][i], trace)
                for i, (tag, c) in enumerate(cases(base, skew))]
        check(len(lines) == 2*n and not trace.read(1) and not stream.read(1), 'E_END')
    result = dict(projectID=PROJECT, schema='sm83-v32-reuse-audit-v1', result='PASS',
                  budgetT=LIMIT, inputs=data, targetNativeExecuted=False, fullStageAccepted=False)
    out.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
