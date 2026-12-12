# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""አነጻጽር ኵሎ ዘተከፍለ ምስለ ዘኢተከፍለ ቅድመ ምርጫ ዘp።"""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import sys

from sm83_v32_crt_dual import GRID, LIMIT, dual, goal, suffix
from sm83_v32_crt_sweep import PROJECT, cases, check, powers, source
from sm83_v32_join_plan import geometry, selection
from sm83_v32_reuse_audit import certificate, costs
from sm83_v32_tx_plan import CUTS, plan
from sm83_v32_dot_collect import run
from sm83_v32_tx_qa import binary, parse, price, recover

COST = '604750a556c0162e623ed6a4ad106ec674b04846c8a2af577fe2a25909f00874'


def sides(nz, counts, lengths):
    # ብዜት ወድምር ወቀዳሚ ንባብ ዘc። ለበበመፍለጢያ ወስክ ግልባጠ ዘድኅራዊ መስመር ባሕቲቱ።
    total = 0
    for j, length in enumerate(lengths):
        n, pairs, adds, q, first, links = nz[6*j:6*j+6]
        nonzero, scale, sq, ip, iq = counts[5*j:5*j+5]
        check(0 <= first <= n <= nonzero <= length and q <= pairs and adds <= links
              and scale <= nonzero and ip <= iq <= 4*ip, 'E_STATS')
        total += binary(n, q, adds)+16*first
        yield total, binary(scale, sq, 0)+32*length, ip, iq


def full(binpath, cache, extra, tag, c, pp, old, nz, counts, prior, lines, weights, stream):
    B, _, _, _ = selection(c, pp)
    need = goal(B)
    crt = suffix(B, list({p: q for p, e, q in pp}.values()))['lowerT']
    small = defaultdict(list)
    for p, q, t in costs(c['S'], c['L'], pp, old):
        small[p].append((weights[q], t))
    primes = [p for p, e, q in pp if p > 5778]
    check(len(primes) == 5785 and len(small) == 757 and tag == prior['tag'], 'E_P')
    profile, = [r for r in prior['profiles'] if r['block'] == 4]
    check(sha256(b''.join(lines)).hexdigest() == profile['pricesSHA256'], 'E_PRICE')
    m = len(c['L'])-1
    sizes = [geometry(c, u)[1:] for u in range(1, m+1)]
    left, right = zip(*sizes)
    fees = [(j, k, 16*sum(plan(x, y, k)[:2])) for j, (x, y) in enumerate(sizes)
            for k in CUTS if k < min(x, y)]
    check(m == 46 and all(plan(*sizes[j], k)[3] > 1 for j, k, _ in fees), 'E_SPLIT')
    groups = list(small.values())
    forced = groups.copy()
    digest, hist = sha256(), Counter()
    refs = recover(pp, old[:len(pp)])
    smallest = raw_min = None
    jobs, candidates, saved, kept = [], [], 0, Counter()
    for p, row in zip(primes, lines, strict=True):
        a = list(map(int, next(nz).split()))
        d = list(map(int, next(counts).split()))
        check(len(a) == 1+12*m and len(d) == 3+10*m and a[0] == p and d[:3] == [p, 0, 0], 'E_ORDER')
        l = list(sides(a[1:1+6*m], d[3:3+5*m], left))
        r = list(sides(a[1+6*m:], d[3+5*m:], right[::-1]))[::-1]
        base = [v[0]+v[1]+w[0]+w[1] for v, w in zip(l, r, strict=True)]
        label, *nums = row.split()
        b, q, best, u, rev, front, norm, inner, outer, vo, vi, vf = map(int, nums)
        check((label.decode(), b, q) == (tag, 4, p) and 1 <= u <= m and rev in (0, 1), 'E_DOT')
        x, y = sizes[u-1][::(-1 if rev else 1)]
        side = (l, r)[rev][u-1]
        check(y == 1 and (vo, vi, vf) == (1, x, x) and front == l[u-1][0]+r[u-1][0]
              and norm+front == base[u-1] and best == front+norm+inner+outer+16*(1+2*x)
              and binary(side[2], side[3], 0) <= inner <= binary(side[2], side[3], x-1)
              and 0 <= outer <= 28, 'E_WINNER')
        # ዋጋ ዘክፍል በውሑድ። ተው ብዜተ ወድምረ ምሕባር በነጻ ለዘተከፍለ።
        bounds = [(base[j]+io, j+1, k, io) for j, k, io in fees]
        lower, cut, k, move = min(bounds)
        witness = (lower-best, p, cut, k)
        raw_min = witness if raw_min is None else min(raw_min, witness)
        # እመ ኢበቅዐ ዋጋ ዘምግዓዝ አጽንዕ ብዜተ ወድምረ በግብር።
        pending = []
        spare = None
        for option in bounds:
            t, cut, k, move = option
            if t > best:
                spare = option if spare is None else min(spare, option)
            else:
                pending.append(option)
                kept[cut, k] += 1
                if (p, cut, k) not in cache:
                    jobs.append((c['S'], c['L'], p, cut, k))
                else:
                    saved += 1
        candidates.append((p, u, best, spare, pending))
        hist[u, rev] += 1
    for job, line in zip(jobs, run(binpath, jobs), strict=True):
        key = job[2:]
        check(key not in cache, 'E_DUP')
        cache[key] = line
        extra.write(line)
    for p, u, best, spare, pending in candidates:
        values = [(*spare, 0)] if spare is not None else []
        for t, cut, k, move in pending:
            data = parse(cache[p, cut, k], p, cut, k, *sizes[cut-1], refs[p])
            fee = price(data)-move
            check(fee >= 0, 'E_FEE')
            values.append((t+fee, cut, k, move, fee))
        lower, cut, k, move, fee = min(values)
        delta = lower-best
        check(delta > 0, ('E_SPLIT_WIN', tag, p, cut, k, delta))
        witness = (delta, p, cut, k)
        smallest = witness if smallest is None else min(smallest, witness)
        groups.append([(weights[p], best)])
        forced.append([(weights[p], lower)])
        other = lower-move-fee
        out = f'{tag} {p} {u} {best} {cut} {k} {other} {move} {fee} {delta}\n'.encode('ascii')
        stream.write(out)
        digest.update(out)
    proof = dual(need, groups)
    total = certificate(need, groups, proof)+crt
    fixed = dual(need, forced)
    forced_t = certificate(need, forced, fixed)+crt
    check(proof == profile['dual'] and total == profile['withCRT'] and forced_t >= total > LIMIT, 'E_PROOF')
    print(tag, len(fees)*len(primes), len(jobs), saved, *raw_min, *smallest, total, forced_t, flush=True)
    return dict(tag=tag, primes=len(primes), choices=m*len(CUTS)*len(primes),
                recursive=len(fees)*len(primes), direct=(m*len(CUTS)-len(fees))*len(primes),
                ioOnlyMin=raw_min, extraChecks=len(jobs), fromCache=saved,
                retained=[[u, k, num] for (u, k), num in sorted(kept.items())],
                minGapT=smallest[0], minGapPrime=smallest[1], minGapCut=smallest[2], minGapK=smallest[3],
                histogram=[[u, rev, num] for (u, rev), num in sorted(hist.items())],
                marginsSHA256=digest.hexdigest(), crtT=crt, dual=proof, withCRT=total,
                forceSplitDual=fixed, forceSplitWithCRT=forced_t)


def main():
    binpath, base, skew, cost, inv, nz, counts, prices, tx, extra, margins, output = map(Path, sys.argv[1:])
    prior = source(cost, COST)
    raw, front, norm, dot = [x.read_bytes() for x in (inv, nz, counts, prices)]
    check(prior['result'] == 'PASS' and sha256(front).hexdigest() == prior['nzSHA256']
          and sha256(norm).hexdigest() == prior['countsSHA256']
          and sha256(dot).hexdigest() == prior['pricesSHA256']
          and sha256(raw).hexdigest() == '7908736dde91268ad2e0d411990cf11a5dcbc501e8d8602af76238e3f8908bdd',
          'E_SOURCE')
    pp = powers()
    weights = {q: (q**GRID-1).bit_length() for p, e, q in pp}
    old, prev, stats = raw.splitlines(), iter(front.splitlines()), iter(norm.splitlines())
    prior_rows = defaultdict(list)
    for line in dot.splitlines(keepends=True):
        name, b, _ = line.split(maxsplit=2)
        if int(b) == 4:
            prior_rows[name.decode()].append(line)
    n = len(pp)*4
    raw_tx = tx.read_bytes()
    check(sha256(raw_tx).hexdigest() == '9a91fd270fa8cac623dd54c6e2e52edfe82c2e785f513e66c2f3a78bc1f95808',
          'E_QA')
    rows = raw_tx.splitlines(keepends=True)
    caches = [{tuple(map(int, r.split()[:3])): r for r in part} for part in (rows[:2289], rows[2289:])]
    check(list(map(len, caches)) == [2289, 2530], 'E_CACHE')
    with margins.open('wb') as stream, extra.open('wb') as target:
        data = [full(binpath, caches[i], target, tag, c, pp, old[i*n:(i+1)*n], prev, stats, prior['inputs'][i],
                     prior_rows[tag], weights, stream) for i, (tag, c) in enumerate(cases(base, skew))]
    check(len(old) == 2*n and next(prev, None) is None and next(stats, None) is None, 'E_END')
    result = dict(projectID=PROJECT, schema='sm83-v32-tx-cost-v1', result='PASS',
                  budgetT=LIMIT, grid=GRID, thresholds=CUTS, dotCostSHA256=COST,
                  fields='tag p directCut directT splitCut k frontAndScaleT ioT arithmeticT gapT'.split(),
                  extraSHA256=sha256(extra.read_bytes()).hexdigest(),
                  marginsSHA256=sha256(margins.read_bytes()).hexdigest(), inputs=data,
                  targetNativeExecuted=False, fullStageAccepted=False)
    output.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
