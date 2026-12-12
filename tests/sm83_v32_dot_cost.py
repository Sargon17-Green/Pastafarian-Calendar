# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ዋጋ ዘክልኤቱ ወገን ወምሕባር ቅድመ ምርጫ ዘቀዳምያን ቍጽራት።"""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import json
import sys

from sm83_v32_crt_dual import GRID, LIMIT, dual, goal, suffix
from sm83_v32_crt_sweep import PROJECT, cases, check, powers
from sm83_v32_dot_collect import run
from sm83_v32_dot_floor import INVERSE, NZ
from sm83_v32_dot_plan import BLOCKS, reads
from sm83_v32_dot_qa import decode, inverse
from sm83_v32_join_plan import selection
from sm83_v32_reuse_audit import costs, certificate


def binary(n, pairs, adds):
    check(0 <= n <= pairs <= 4*n and adds >= 0, 'E_PAIRS')
    return 4*pairs+4*(pairs-n)+8*adds


def sides(s, L, prior, counts):
    base = 0
    for j, length in enumerate(L):
        n, pairs, adds, q, fresh, links = prior[6*j:6*j+6]
        h, scale, sq, inner, iq = counts[5*j:5*j+5]
        check(0 <= fresh <= n <= q <= pairs and adds <= links and max(1, n) <= h <= s+1
              and scale <= h and (j or h == s+1), 'E_ROW')
        base += binary(n, q, adds)+16*fresh
        # አሐዱ ንባብ ዘg ወጽሕፈት ዘድኅራዊ ወገን። ሕብረት ምስለ ድኅራዊ መስመር።
        yield s+1, base, binary(scale, sq, 0)+32*(s+1), h, inner, iq
        s += length-1


def possibilities(p, c, prior, counts, cache):
    m = len(c['L'])-1
    a, b = list(map(int, next(prior).split())), list(map(int, next(counts).split()))
    check(a[0] == p and len(a) == 1+12*m and b[:3] == [p, 0, 0] and len(b) == 3+10*m, 'E_INPUT')
    left = sides(c['S'], c['L'][:-1], a[1:1+6*m], b[3:3+5*m])
    right = list(sides(0, c['L'][:0:-1], a[1+6*m:], b[3+5*m:]))[::-1]
    for u, (l, r) in enumerate(zip(left, right, strict=True), 1):
        for rev, (i, o) in enumerate(((l, r), (r, l))):
            x, front, scale, h, n, q = i
            y = o[0]
            front += o[1]
            scale += o[2]
            key = p, u, rev
            # ለበበድምር በውስጥ h ዘኢኮኑ ዜሮ። ድምር አሐዱ ያነእስ በብዙኅ ክልኤ።
            low = binary(n, q, (h//2)*y)
            high = binary(n, q, (h-1)*y)+28*y+8*(y-1)
            check(n <= h*y and low <= high, 'E_BOUNDS')
            details = (key, l[0], r[0], front, scale, n, q, low, high)
            if key in cache:
                check_record(details, cache[key])
            yield details


def check_record(info, data):
    key, a, b, front, scale, n, q, lo, hi = info
    check((n, q) == (data['inP'], data['inQ']), ('E_RANGE', key))
    inner = binary(n, q, data['inA'])
    outer = binary(data['outP'], data['outQ'], data['outA'])
    check(lo <= inner+outer <= hi and inner >= lo, ('E_MEASURE', key))
    return inner, outer


def shortlist(items):
    # ኢይትኀደግ ዘይክል ይመዓረይ። ሕሳበ ዘተርፈ ዕቀብ አሐተ ጊዜ ለኵሉ መጠን።
    candidates = []
    for item in items:
        key, a, b, front, scale, _, _, low, high = item
        x, y = (b, a) if key[2] else (a, b)
        totals = [front+scale+16*(2*y+(2*x-1)*((y+t-1)//t)) for t in BLOCKS]
        candidates.append((item, totals))
    ceilings = [min(z[k]+item[-1] for item, z in candidates) for k in range(len(BLOCKS))]
    return [(item, totals) for item, totals in candidates
            if any(value+item[-2] <= cap for value, cap in zip(totals, ceilings, strict=True))]


def evaluate(binary_path, tag, c, pp, weights, old, prior, counts, dots, out, results):
    B, _, _, _ = selection(c, pp)
    refs = inverse(old[:len(pp)], pp)
    crt = suffix(B, list({p: q for p, e, q in pp}.values()))
    small = defaultdict(list)
    for p, q, t in costs(c['S'], c['L'], pp, old):
        small[p].append((weights[q], t))
    cache = {}
    for line in dots:
        p, u, rev, x, y, *_ = map(int, line.split())
        a, b = (y, x) if rev else (x, y)
        check((p, u, rev) not in cache, 'E_DUP')
        cache[p, u, rev] = decode(line, p, u, rev, a, b, refs[p])
    primes = [p for p, e, q in pp if p > 5778]
    groups = {}
    needed = []
    for p in primes:
        items = list(possibilities(p, c, prior, counts, cache))
        check(len(items) == 92, 'E_CUTS')
        groups[p] = shortlist(items)
        needed.extend(item for item, totals in groups[p] if item[0] not in cache)
    jobs = [(c['S'], c['L'], p, u, rev) for (p, u, rev), *_ in needed]
    for item, line in zip(needed, run(binary_path, jobs), strict=True):
        key, a, b, *_ = item
        check(key not in cache, 'E_DUP')
        cache[key] = decode(line, *key, a, b, refs[key[0]])
        out.write(line)
    profiles = []
    for k, block in enumerate(BLOCKS):
        choices = list(small.values())
        hist, digest = Counter(), sha256()
        for p, options in groups.items():
            best = None
            for item, totals in options:
                key, a, b, front, scale, *_ = item
                data = cache[key]
                inside, outside = check_record(item, data)
                io = reads(data['x'], data['y'], block)
                total = front+scale+inside+outside+16*sum(io)
                check(totals[k]+inside+outside == total, 'E_SUM')
                candidate = (total, key[1], key[2], front, scale, inside, outside, *io)
                if best is None or candidate < best:
                    best = candidate
            hist[best[1:3]] += 1
            line = (' '.join(map(str, [tag, block, p, *best]))+'\n').encode('ascii')
            results.write(line)
            digest.update(line)
            choices.append([(weights[p], best[0])])
        need = goal(B)
        proof = dual(need, choices)
        total = certificate(need, choices, proof)+crt['lowerT']
        profiles.append(dict(block=block, dual=proof, withCRT=total, excessT=total-LIMIT,
                             histogram=[[u, rev, count] for (u, rev), count in sorted(hist.items())],
                             pricesSHA256=digest.hexdigest()))
    check(all(x['withCRT'] >= y['withCRT'] for x, y in zip(profiles, profiles[1:])), 'E_ORDER')
    kept = sum(map(len, groups.values()))
    print(tag, kept, len(needed), [r['withCRT'] for r in profiles], flush=True)
    return dict(tag=tag, primes=len(primes), candidates=92*len(primes),
                retained=kept, extraChecks=len(needed), fromCache=kept-len(needed),
                pruned=92*len(primes)-kept, matchedTotal=len(cache),
                crtT=crt['lowerT'], profiles=profiles)


def main():
    binary_path, base, skew, inv, nz, qa, dot, counts, extra, prices, out = map(Path, sys.argv[1:])
    raw, prior, dots, profiles = [p.read_bytes() for p in (inv, nz, dot, counts)]
    q = json.loads(qa.read_bytes())
    check(q['projectID'] == PROJECT and q['schema'] == 'sm83-v32-dot-qa-v1'
          and q['result'] == 'PASS' and sha256(dots).hexdigest() == q['dotSHA256']
          and sha256(raw).hexdigest() == INVERSE and sha256(prior).hexdigest() == NZ, 'E_TRACE')
    pp = powers()
    weights = {q: (q**GRID-1).bit_length() for p, e, q in pp}
    old, data = raw.splitlines(), dots.splitlines(keepends=True)
    prev, stats = iter(prior.splitlines()), iter(profiles.splitlines())
    n, start = 4*len(pp), 0
    reports = []
    with extra.open('wb') as stream, prices.open('wb') as output:
        for i, (tag, case) in enumerate(cases(base, skew)):
            info = q['inputs'][i]
            end = start+info['matchedCuts']
            check(info['tag'] == tag and sha256(b''.join(data[start:end])).hexdigest()
                  == info['rowsSHA256'], 'E_RANGE')
            reports.append(evaluate(binary_path, tag, case, pp, weights, old[i*n:(i+1)*n],
                                    prev, stats, data[start:end], stream, output))
            start = end
    check(len(old) == 2*n and start == len(data) and next(prev, None) is None
          and next(stats, None) is None, 'E_END')
    result = dict(projectID=PROJECT, schema='sm83-v32-dot-cost-v1', result='PASS',
                  budgetT=LIMIT, grid=GRID, nzSHA256=NZ, countsSHA256=sha256(profiles).hexdigest(),
                  extraSHA256=sha256(extra.read_bytes()).hexdigest(), pricesSHA256=sha256(prices.read_bytes()).hexdigest(),
                  countsFields='nonzero scaleP scaleQ innerP innerQ'.split(),
                  priceFields='tag block p totalT u reverse frontT scaleT innerT outerT outerReads innerReads factorialReads'.split(),
                  inputs=reports, targetNativeExecuted=False, fullStageAccepted=False)
    out.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
