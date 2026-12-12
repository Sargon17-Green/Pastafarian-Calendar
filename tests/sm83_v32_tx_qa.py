# PROJECT_ID: PC-BRANCH-SM83-ASSEMBLY-GEEZ
"""ምምላሰ ቍጽር በተራ ዘይመለስ ወምርመራ ዘቍጽረ ግብር በክፍል።"""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

from sm83_v32_crt_sweep import PROJECT, cases, check, powers, source
from sm83_v32_dot_collect import run
from sm83_v32_join_plan import geometry, selection
from sm83_v32_tx_plan import CUTS, plan

DOT_QA = '2c4ab095713555c7c6380740076826ddb4b3899b0c14515a17032d231e3fa696'
FIELDS = 'p u k left right residue P Q A reads writes peakWords leaves terms weightDiffs'.split()


def binary(n, pairs, adds):
    check(0 <= n <= pairs <= 4*n and adds >= 0, 'E_PAIRS')
    return 4*pairs+4*(pairs-n)+8*adds


def price(t):
    return binary(t['P'], t['Q'], t['A'])+16*(t['reads']+t['writes'])


def parse(line, p, u, k, left, right, residue):
    t = dict(zip(FIELDS, map(int, line.split()), strict=True))
    check(list(t.values())[:6] == [p, u, k, left, right, residue], ('E_TX', p, u, k))
    g = plan(left, right, k)
    check(tuple(list(t.values())[9:]) == g[:6], ('E_TRACE', p, u, k))
    check(t['P'] <= 2*g[4] and t['A'] <= g[4]+sum(g[5:]) and price(t) > 0, 'E_OPS')
    return t


def recover(pp, old):
    values = {}
    for (p, e, q), line in zip(pp, old, strict=True):
        a, b, _ = line.split(maxsplit=2)
        check(int(a) == int(b) and 0 <= int(a) < q, 'E_INVERSE')
        values[q] = int(a)
    return values


def analyze(binary_path, tag, c, pp, old, prior, dots, stream):
    B, M, small, large = selection(c, pp)
    ref = recover(pp, old)
    jobs, expected, unique = [], [], set()
    check(sha256(b''.join(dots)).hexdigest() == prior['rowsSHA256'] and tag == prior['tag'], 'E_DOT')
    geom = {u: geometry(c, u)[1:] for u in range(1, len(c['L']))}
    for line in dots:
        p, u, rev, x, y, r, iv, fv, i, j, l, a, b, d = map(int, line.split())
        check(rev in (0, 1) and geom[u] == ((y, x) if rev else (x, y))
              and x >= y and ref[p] == r and p > 5778 and (p, u) not in unique, 'E_ORDER')
        unique.add((p, u))
        direct = binary(i, j, l)+binary(a, b, d)+16*(y+iv+fv)
        for k in CUTS if p == 65521 else (4,):
            jobs.append((c['S'], c['L'], p, u, k))
            expected.append((r, direct, (i+a, j+b, l+d)))
    check(len(jobs) == len(dots)+46*(len(CUTS)-1), 'E_GRID')
    sums, grid, selected, hist = Counter(), {}, {}, Counter()
    digest = sha256()
    for job, info, row in zip(jobs, expected, run(binary_path, jobs), strict=True):
        _, _, p, u, k = job
        r, direct, ops = info
        left, right = geom[u]
        data = parse(row, p, u, k, left, right, r)
        digest.update(row)
        stream.write(row)
        if data['leaves'] == 1:
            check(price(data) == direct and tuple(data[s] for s in 'PQA') == ops, 'E_LEAF')
        if k == 4:
            for f in FIELDS[6:]:
                if f != 'peakWords':
                    sums[f] += data[f]
            sums['txT'] += price(data)
            sums['dotT'] += direct
            sums['cheaper'] += int(price(data) < direct)
            sums['equal'] += int(price(data) == direct)
            sums['dearer'] += int(price(data) > direct)
            if p in selected:
                check(selected[p] == r, 'E_CUT')
            selected[p] = data['residue']
        if p == 65521:
            grid.setdefault(u, []).append((price(data), k))
    for u, options in grid.items():
        check(tuple(k for t, k in options) == CUTS, 'E_K')
        hist[min(options)[1]] += 1
    check(len(grid) == 46, 'E_P')
    # እምዐቢይ ኀበ ንኡስ። ወስክ አሐደ አኃዘ በበጊዜው።
    moduli = [(p, selected[p]) for p in large]+[(q, ref[q]) for _, _, q in reversed(small)]
    N, mult = 0, 1
    for q, r in moduli:
        v = (r-N)*pow(mult, -1, q) % q
        N += v*mult
        mult *= q
        check(N % q == r and 0 <= N < mult, 'E_STEP')
    stamp = sha256(format(N, 'x').encode('ascii')).hexdigest()
    check(mult == M and 0 < N <= B < M and stamp == c['countSHA256'] == prior['countSHA256']
          and all(N % q == r for q, r in ref.items()), 'E_CRT')
    print(tag, len(jobs), len(dots), sums['terms'], sums['txT'], sums['dotT'], stamp, flush=True)
    return dict(tag=tag, rows=len(jobs), directChecks=len(dots), countsK4=dict(sums),
                rowsSHA256=digest.hexdigest(), gridPrime=65521, bestK=sorted(hist.items()),
                fromTX=len(large), smallPowers=len(small), moduli=len(moduli), allPowers=len(ref),
                Bbits=B.bit_length(), Mbits=M.bit_length(), Nbits=N.bit_length(), countSHA256=stamp)


def main():
    binary_path, base, skew, qa, inv, dot, tx, output = map(Path, sys.argv[1:])
    prior = source(qa, DOT_QA)
    raw, rows = inv.read_bytes(), dot.read_bytes()
    check(prior['result'] == 'PASS' and sha256(raw).hexdigest() == prior['inverseSHA256']
          and sha256(rows).hexdigest() == prior['dotSHA256'], 'E_SOURCE')
    old, dots, pp = raw.splitlines(), rows.splitlines(keepends=True), powers()
    n, pos, results = len(pp), 0, []
    with tx.open('wb') as stream:
        for i, (tag, c) in enumerate(cases(base, skew)):
            item = prior['inputs'][i]
            end = pos+item['matchedCuts']
            results.append(analyze(binary_path, tag, c, pp, old[4*i*n:(4*i+1)*n],
                                   item, dots[pos:end], stream))
            pos = end
    check(len(old) == 8*n and pos == len(dots) == 3715, 'E_SIZE')
    report = dict(projectID=PROJECT, schema='sm83-v32-tx-qa-v1', result='PASS',
                  fields=FIELDS, inverseSHA256=prior['inverseSHA256'], dotSHA256=prior['dotSHA256'],
                  txSHA256=sha256(tx.read_bytes()).hexdigest(), inputs=results,
                  targetNativeExecuted=False, fullStageAccepted=False)
    output.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
